"""Deterministic lexical name/scope resolution for Disarray HIR v3.

Resolution is intentionally non-fatal for unknown names in dynamic V3 mode.
Those references are retained as `unresolved` bindings for later strict
semantic analysis instead of being rejected during frontend construction.
"""
from __future__ import annotations

from dataclasses import replace
from hashlib import sha256

from .ir import (BindingInfo, IRModule, IRNode, ImportInfo, ScopeInfo,
                 SymbolInfo, validate_ir)


class _Scope:
    def __init__(self, info: ScopeInfo):
        self.info = info
        self.symbols: dict[str, SymbolInfo] = {}


class Resolver:
    def __init__(self, module: IRModule, builtins=(), imported_names=()):
        self.module = module
        self.scopes: list[ScopeInfo] = []
        self.symbols: list[SymbolInfo] = []
        self.bindings: list[BindingInfo] = []
        self.imports: list[ImportInfo] = []
        self.scope_by_id: dict[str, _Scope] = {}
        root = ScopeInfo("scope:root", None, "module", ())
        self.root = self._new_scope(root)
        for name in sorted(set(builtins)):
            self._declare(self.root, name, "builtin", (), self._builtin_loc())
        for name in sorted(set(imported_names) - set(builtins)):
            self._declare(self.root, name, "imported", ("import", name), self._empty_loc())

    def _empty_loc(self):
        from .ir import SourceLocation
        return SourceLocation(self.module.filename)

    @staticmethod
    def _builtin_loc():
        from .ir import SourceLocation
        return SourceLocation("<builtin>")

    def _new_scope(self, info):
        scope = _Scope(info)
        self.scopes.append(info)
        self.scope_by_id[info.id] = scope
        return scope

    def _scope_id(self, parent, kind, path, node):
        loc = node.location
        raw = f"{self.module.filename}|{parent.info.id}|{kind}|{path}|{loc.line}:{loc.column}:{loc.end_line}:{loc.end_column}"
        return "scope:" + sha256(raw.encode("utf-8")).hexdigest()[:16]

    def _child_scope(self, parent, kind, path, node):
        sid = self._scope_id(parent, kind, path, node)
        return self._new_scope(ScopeInfo(sid, parent.info.id, kind, path))

    def _declare(self, scope, name, kind, path, location):
        # V3 bindings are function/module scoped; repeated let declarations
        # reuse the same lexical slot, preserving its stable identity.
        existing = scope.symbols.get(name)
        if existing is not None:
            if existing.kind == "imported" and kind != "imported":
                scope.symbols.pop(name, None)
                self.symbols = [item for item in self.symbols if item.id != existing.id]
            else:
                return existing
        raw = f"{scope.info.id}|{kind}|{name}"
        sid = "sym:" + sha256(raw.encode("utf-8")).hexdigest()[:20]
        symbol = SymbolInfo(sid, name, kind, scope.info.id, path, location)
        scope.symbols[name] = symbol
        self.symbols.append(symbol)
        return symbol

    def _lookup_chain(self, scope, name):
        current = scope
        while current is not None:
            if name in current.symbols: return current.symbols[name]
            current = self.scope_by_id.get(current.info.parent_id) if current.info.parent_id else None
        return None

    def resolve(self):
        # Function names are hoisted within each lexical block, as in V3's
        # compiler, so mutual/forward function references bind consistently.
        self._predeclare_functions(self.module.body, self.root, ())
        body = self._block(self.module.body, self.root, ())
        resolved = replace(self.module, body=body, symbols=tuple(self.symbols),
                           scopes=tuple(self.scopes), bindings=tuple(self.bindings),
                           imports=tuple(self.imports))
        validate_ir(resolved)
        return resolved

    def _predeclare_functions(self, nodes, scope, base_path):
        for index, node in enumerate(nodes):
            if node.op in ("fn", "typed_fn") and node.operands[0]:
                path = base_path + (index,)
                self._declare(scope, node.operands[0], "function", path, node.location)

    def _block(self, nodes, scope, base_path):
        self._predeclare_functions(nodes, scope, base_path)
        result = []
        for index, node in enumerate(nodes):
            result.append(self._node(node, scope, base_path + (index,)))
        return tuple(result)

    def _node(self, node, scope, path):
        op, a = node.op, node.operands
        sid = scope.info.id
        if op == "name":
            name = a[0]
            symbol = self._lookup_chain(scope, name)
            resolution = ("builtin" if symbol and symbol.kind == "builtin" else
                          ("imported" if symbol and symbol.kind == "imported" else
                           ("local" if symbol else "unresolved")))
            self.bindings.append(BindingInfo(path, name, symbol.id if symbol else None, resolution))
            return replace(node, symbol_id=symbol.id if symbol else None, scope_id=sid)
        if op == "let":
            value = self._node(a[1], scope, path + (1,))
            symbol = self._declare(scope, a[0], "variable", path, node.location)
            return replace(node, operands=(a[0], value), symbol_id=symbol.id, scope_id=sid)
        if op == "typed_let":
            value = self._node(a[2], scope, path + (2,))
            symbol = self._declare(scope, a[0], "variable", path, node.location)
            return replace(node, operands=(a[0], a[1], value), symbol_id=symbol.id, scope_id=sid)
        if op == "fn":
            name, params, body = a
            symbol = self._lookup_chain(scope, name) if name else None
            child = self._child_scope(scope, "function", path, node)
            for p_index, param in enumerate(params):
                self._declare(child, param, "parameter", path + ("param", p_index), node.location)
            lowered_body = self._block(body, child, path + ("body",))
            return replace(node, operands=(name, params, lowered_body),
                           symbol_id=symbol.id if symbol else None, scope_id=sid)
        if op == "typed_fn":
            name, type_params, params, return_type, body = a
            symbol = self._lookup_chain(scope, name)
            child = self._child_scope(scope, "function", path, node)
            for p_index, (param, _annotation) in enumerate(params):
                self._declare(child, param, "parameter", path + ("param", p_index), node.location)
            lowered_body = self._block(body, child, path + ("body",))
            return replace(node, operands=(name, type_params, params, return_type, lowered_body),
                           symbol_id=symbol.id if symbol else None, scope_id=sid)
        if op == "if":
            branches = tuple((self._node(cond, scope, path + ("branch", bi, "condition")),
                              self._block(body, scope, path + ("branch", bi, "body")))
                             for bi, (cond, body) in enumerate(a[0]))
            otherwise = None if a[1] is None else self._block(a[1], scope, path + ("else",))
            return replace(node, operands=(branches, otherwise), scope_id=sid)
        if op == "while":
            return replace(node, operands=(self._node(a[0], scope, path + (0,)),
                                           self._block(a[1], scope, path + (1,))), scope_id=sid)
        if op == "for":
            iterable = self._node(a[1], scope, path + (1,))
            symbol = self._declare(scope, a[0], "loop_variable", path, node.location)
            body = self._block(a[2], scope, path + (2,))
            return replace(node, operands=(a[0], iterable, body), symbol_id=symbol.id, scope_id=sid)
        if op == "try":
            body = self._block(a[0], scope, path + (0,))
            symbol = self._declare(scope, a[1], "exception", path, node.location)
            handler = self._block(a[2], scope, path + (2,))
            return replace(node, operands=(body, a[1], handler), symbol_id=symbol.id, scope_id=sid)
        if op == "import":
            self.imports.append(ImportInfo(a[0], path, node.location))
            return replace(node, scope_id=sid)
        # Generic expression/statement recursion. Every child path is stable
        # within this serialized HIR tree and carries the owning lexical scope.
        def visit(value, child_path):
            if isinstance(value, IRNode): return self._node(value, scope, child_path)
            if isinstance(value, tuple):
                return tuple(visit(v, child_path + (i,)) for i, v in enumerate(value))
            return value
        new_operands = tuple(visit(value, path + (i,)) for i, value in enumerate(a))
        return replace(node, operands=new_operands, scope_id=sid)


def resolve_module(module: IRModule, builtins=(), imported_names=()) -> IRModule:
    validate_ir(module)
    return Resolver(module, builtins, imported_names).resolve()