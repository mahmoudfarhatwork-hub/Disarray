"""Disarray v4 MIR, CFG construction and SSA conversion.

This is an analysis/code-generation representation, not an execution engine.
It deliberately keeps dynamic/global operations explicit while promoting
function-local variables into SSA values.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any
import json

from .ir import IRModule, IRNode, SourceLocation, validate_ir

MIR_VERSION = 1


@dataclass(frozen=True, slots=True)
class MIRInstruction:
    op: str
    result: str | None = None
    args: tuple[Any, ...] = ()
    location: SourceLocation = SourceLocation()
    variable: str | None = None
    type_hint: str | None = None
    symbol_id: str | None = None
    scope_id: str | None = None

    def to_dict(self):
        return {
            "op": self.op, "result": self.result,
            "args": _json_value(self.args), "variable": self.variable,
            "type_hint": self.type_hint, "symbol_id": self.symbol_id,
            "scope_id": self.scope_id, "location": self.location.to_dict(),
        }


@dataclass(frozen=True, slots=True)
class MIRTerminator:
    op: str
    args: tuple[Any, ...] = ()
    targets: tuple[str, ...] = ()
    location: SourceLocation = SourceLocation()

    def to_dict(self):
        return {"op": self.op, "args": _json_value(self.args),
                "targets": list(self.targets), "location": self.location.to_dict()}


@dataclass(frozen=True, slots=True)
class MIRBlock:
    id: str
    instructions: tuple[MIRInstruction, ...]
    terminator: MIRTerminator
    exception_target: str | None = None

    @property
    def successors(self):
        result = list(self.terminator.targets)
        if self.exception_target is not None and self.exception_target not in result:
            result.append(self.exception_target)
        return tuple(result)

    def to_dict(self):
        return {"id": self.id, "instructions": [i.to_dict() for i in self.instructions],
                "terminator": self.terminator.to_dict(),
                "exception_target": self.exception_target,
                "successors": list(self.successors)}


@dataclass(frozen=True, slots=True)
class MIRFunction:
    name: str
    params: tuple[str, ...]
    blocks: tuple[MIRBlock, ...]
    entry: str
    is_main: bool = False
    type_params: tuple[str, ...] = ()
    return_type: str | None = None
    param_types: tuple[tuple[str, str | None], ...] = ()
    captures: tuple[str, ...] = ()
    symbol_id: str | None = None
    scope_id: str | None = None
    location: SourceLocation = SourceLocation()
    param_symbol_ids: tuple[str | None, ...] = ()
    ssa: bool = False

    def to_dict(self):
        return {"name": self.name, "params": list(self.params),
                "type_params": list(self.type_params), "return_type": self.return_type,
                "param_types": [list(item) for item in self.param_types],
                "captures": list(self.captures), "symbol_id": self.symbol_id,
                "scope_id": self.scope_id, "location": self.location.to_dict(),
                "param_symbol_ids": list(self.param_symbol_ids),
                "entry": self.entry, "is_main": self.is_main, "ssa": self.ssa,
                "blocks": [b.to_dict() for b in self.blocks]}


@dataclass(frozen=True, slots=True)
class MIRModule:
    name: str
    filename: str
    functions: tuple[MIRFunction, ...]
    version: int = MIR_VERSION
    source_ir_version: int = 0
    symbols: tuple[Any, ...] = ()
    scopes: tuple[Any, ...] = ()
    bindings: tuple[Any, ...] = ()
    imports: tuple[Any, ...] = ()

    def to_dict(self):
        return {"mir_version": self.version, "source_ir_version": self.source_ir_version,
                "module": self.name, "filename": self.filename,
                "symbols": [item.to_dict() for item in self.symbols],
                "scopes": [item.to_dict() for item in self.scopes],
                "bindings": [item.to_dict() for item in self.bindings],
                "imports": [item.to_dict() for item in self.imports],
                "functions": [f.to_dict() for f in self.functions]}

    def to_json(self, *, indent=2):
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


@dataclass
class _Block:
    id: str
    instructions: list[MIRInstruction]
    terminator: MIRTerminator | None = None
    exception_target: str | None = None


class MIRValidationError(ValueError):
    pass


def _json_value(value):
    if isinstance(value, SourceLocation):
        return value.to_dict()
    if isinstance(value, tuple):
        return [_json_value(x) for x in value]
    if isinstance(value, list):
        return [_json_value(x) for x in value]
    if isinstance(value, dict):
        return {str(k): _json_value(v) for k, v in value.items()}
    return value


def _iter_hir_nodes(value):
    if isinstance(value, IRNode):
        yield value
        yield from _iter_hir_nodes(value.operands)
    elif isinstance(value, (tuple, list)):
        for item in value:
            yield from _iter_hir_nodes(item)
    elif hasattr(value, "__iter__") and value.__class__.__name__.endswith("Operands"):
        for item in value:
            yield from _iter_hir_nodes(item)


def _referenced_names(body):
    return {node.operands[0] for node in _iter_hir_nodes(body) if node.op == "name"}


def _declared_scope_names(body):
    """Collect names declared in one function scope without entering nested fn bodies."""
    names = set()
    def visit(value):
        if isinstance(value, IRNode):
            op, a = value.op, value.operands
            if op in ("fn", "typed_fn"):
                if a[0]: names.add(a[0])
                return
            if op in ("let", "typed_let"):
                names.add(a[0])
            elif op == "for":
                names.add(a[0])
            elif op == "try":
                names.add(a[1])
            visit(a)
        elif isinstance(value, (tuple, list)):
            for item in value: visit(item)
        elif hasattr(value, "__iter__") and value.__class__.__name__.endswith("Operands"):
            for item in value: visit(item)
    visit(body)
    return names


class _ModuleLowerer:
    def __init__(self, module: IRModule):
        self.module = module
        self.functions: list[MIRFunction] = []
        self.function_names: set[str] = set()
        self.nested_counter = 0

    def add_function(self, node: IRNode, parent: str | None = None,
                     parent_visible: set[str] | None = None) -> tuple[str, tuple[str, ...]]:
        a = node.operands
        if node.op == "typed_fn":
            name, type_params, params, return_type, body = a
            param_names = tuple(p[0] for p in params)
            param_types = tuple((p[0], p[1]) for p in params)
        else:
            name, params, body = a
            type_params, return_type = (), None
            param_names = tuple(params)
            param_types = tuple((p, None) for p in params)
        base = name or "<lambda>"
        if parent:
            base = f"{parent}::{base}"
        if base in self.function_names:
            self.nested_counter += 1
            base = f"{base}#{self.nested_counter}"
        self.function_names.add(base)
        child_locals = _declared_scope_names(body) | set(param_names)
        # A named function has an implicit self binding for recursion; do not
        # incorrectly model it as a closure capture from the parent scope.
        if name:
            child_locals.add(name)
        child_reads = _referenced_names(body)
        captures = tuple(sorted((child_reads - child_locals) & (parent_visible or set())))
        function_symbol = next((item for item in self.module.symbols if item.id == node.symbol_id), None)
        param_symbol_ids = []
        for index, param_name in enumerate(param_names):
            expected_path = (function_symbol.declaration_path + ("param", index)) if function_symbol else None
            param_symbol = next((item for item in self.module.symbols
                                 if item.kind == "parameter" and item.name == param_name
                                 and item.declaration_path == expected_path), None)
            param_symbol_ids.append(param_symbol.id if param_symbol else None)
        builder = _FunctionLowerer(self, base, param_names, body,
                                   type_params=tuple(type_params), return_type=return_type,
                                   param_types=param_types, captures=captures,
                                   symbol_id=node.symbol_id, scope_id=node.scope_id,
                                   location=node.location, param_symbol_ids=tuple(param_symbol_ids),
                                   is_main=False)
        self.functions.append(builder.build())
        return base, captures

    def lower(self) -> MIRModule:
        main = _FunctionLowerer(self, "<main>", (), self.module.body,
                                param_types=(), is_main=True).build()
        # main is first; nested functions are appended when encountered.
        functions = (main, *self.functions)
        return MIRModule(self.module.name, self.module.filename, tuple(functions),
                         source_ir_version=self.module.version, symbols=self.module.symbols,
                         scopes=self.module.scopes, bindings=self.module.bindings,
                         imports=self.module.imports)


class _FunctionLowerer:
    def __init__(self, owner: _ModuleLowerer, name: str, params: tuple[str, ...],
                 body: tuple[IRNode, ...], *, type_params=(), return_type=None,
                 param_types=(), captures=(), symbol_id=None, scope_id=None,
                 location=None, param_symbol_ids=(), is_main=False):
        self.owner, self.name, self.params, self.body = owner, name, params, body
        self.type_params, self.return_type = type_params, return_type
        self.param_types, self.captures = tuple(param_types), tuple(captures)
        self.symbol_id, self.scope_id = symbol_id, scope_id
        self.location = location or SourceLocation(owner.module.filename)
        self.param_symbol_ids = tuple(param_symbol_ids)
        self.visible_names = set(self.params) | _declared_scope_names(body) | set(self.captures)
        self.is_main = is_main
        self.blocks: list[_Block] = []
        self.current: str | None = None
        self.next_block = 0
        self.next_value = 0
        self.loop_stack: list[tuple[str, str]] = []  # continue target, break target
        self.exception_target: str | None = None
        self._new_block()  # entry

    @property
    def block(self) -> _Block | None:
        if self.current is None:
            return None
        return self._by_id(self.current)

    def _by_id(self, ident):
        return next(b for b in self.blocks if b.id == ident)

    def _new_block(self) -> str:
        ident = f"b{self.next_block}"
        self.next_block += 1
        self.blocks.append(_Block(ident, [], exception_target=self.exception_target))
        self.current = ident
        return ident

    def _temp(self) -> str:
        result = f"%v{self.next_value}"
        self.next_value += 1
        return result

    def _emit(self, op, args=(), location=None, *, result=True, variable=None,
              symbol_id=None, scope_id=None):
        if self.block is None:
            return None
        dest = self._temp() if result else None
        self.block.instructions.append(MIRInstruction(
            op, dest, tuple(args), location or SourceLocation(), variable, None,
            symbol_id, scope_id))
        return dest

    def _terminate(self, op, args=(), targets=(), location=None):
        if self.block is None:
            return
        if self.block.terminator is not None:
            raise MIRValidationError(f"Block {self.current} already terminated")
        self.block.terminator = MIRTerminator(op, tuple(args), tuple(targets),
                                              location or SourceLocation())
        self.current = None

    def _jump(self, target, location=None):
        self._terminate("jump", (), (target,), location)

    def _write(self, name, value, location, annotation=None, symbol_id=None, scope_id=None):
        args = (name, value) if annotation is None else (name, value, annotation)
        self._emit("write_var", args, location, result=False, variable=name,
                   symbol_id=symbol_id, scope_id=scope_id)

    def build(self) -> MIRFunction:
        for statement in self.body:
            if self.current is None:
                break
            self._statement(statement)
        if self.current is not None:
            self._terminate("return", (None,), (),
                            self._by_id(self.current).instructions[-1].location
                            if self._by_id(self.current).instructions else SourceLocation(self.owner.module.filename))
        blocks = []
        for block in self.blocks:
            term = block.terminator or MIRTerminator("unreachable")
            blocks.append(MIRBlock(block.id, tuple(block.instructions), term, block.exception_target))
        return MIRFunction(self.name, self.params, tuple(blocks), "b0", self.is_main,
                           self.type_params, self.return_type, self.param_types, self.captures,
                           self.symbol_id, self.scope_id, self.location, self.param_symbol_ids, False)

    def _statement(self, node: IRNode):
        op, a, loc = node.op, node.operands, node.location
        if op == "expr":
            value = self._expr(a[0])
            self._emit("discard", (value,), loc, result=False)
        elif op in ("let", "typed_let"):
            if op == "let": name, expr = a; annotation = None
            else: name, annotation, expr = a
            value = self._expr(expr)
            self._write(name, value, loc, annotation, node.symbol_id, node.scope_id)
        elif op == "assign":
            target, expr = a
            if target.op == "name":
                value = self._expr(expr)
                self._write(target.operands[0], value, loc, symbol_id=target.symbol_id, scope_id=target.scope_id)
            elif target.op == "index":
                collection = self._expr(target.operands[0])
                index = self._expr(target.operands[1])
                value = self._expr(expr)
                self._emit("set_index", (collection, index, value), loc, result=False)
            else:
                target_value = self._expr(target)
                value = self._expr(expr)
                self._emit("dynamic_assign", (target_value, value), loc, result=False)
        elif op == "if":
            self._if(a[0], a[1], loc)
        elif op == "while":
            self._while(a[0], a[1], loc)
        elif op == "for":
            self._for(a[0], a[1], a[2], loc, node.symbol_id, node.scope_id)
        elif op in ("fn", "typed_fn"):
            function_name, captures = self.owner.add_function(
                node, None if self.is_main else self.name,
                None if self.is_main else self.visible_names)
            if captures:
                capture_values = tuple(self._emit("read_var", (name,), loc, variable=name)
                                       for name in captures)
                function_ref = self._emit("make_closure", ("@" + function_name, *capture_values), loc,
                                          symbol_id=node.symbol_id, scope_id=node.scope_id)
            else:
                function_ref = self._emit("function_ref", ("@" + function_name,), loc,
                                          symbol_id=node.symbol_id, scope_id=node.scope_id)
            if a[0]:
                self._write(a[0], function_ref, loc, symbol_id=node.symbol_id, scope_id=node.scope_id)
        elif op == "return":
            value = self._expr(a[0]) if a[0] is not None else None
            self._terminate("return", (value,), (), loc)
        elif op == "break":
            if not self.loop_stack:
                self._terminate("trap", ("break_outside_loop",), (), loc)
            else:
                self._jump(self.loop_stack[-1][1], loc)
        elif op == "continue":
            if not self.loop_stack:
                self._terminate("trap", ("continue_outside_loop",), (), loc)
            else:
                self._jump(self.loop_stack[-1][0], loc)
        elif op == "try":
            self._try(a[0], a[1], a[2], loc)
        elif op == "import":
            self._emit("import", (a[0],), loc, result=False)
        else:
            self._emit("unsupported", (op,), loc, result=False)

    def _if(self, branches, else_body, loc):
        # Save the actual insertion block: loop exits and join blocks need not be
        # the most recently allocated block.
        prior = self.current
        merge_id = self._new_block()
        self.current = None
        if prior is None or self._by_id(prior).terminator is not None:
            self.current = merge_id
            return
        test_id = prior
        for index, (condition, body) in enumerate(branches):
            self.current = test_id
            cond_value = self._expr(condition)
            branch_block = self.current
            then_id = self._new_block()
            next_id = self._new_block() if (index < len(branches) - 1 or else_body is not None) else merge_id
            self.current = branch_block
            self._terminate("branch", (cond_value,), (then_id, next_id), condition.location)
            self.current = then_id
            self._block(body)
            if self.current is not None:
                self._jump(merge_id, loc)
            test_id = next_id
        if else_body is not None:
            self.current = test_id
            self._block(else_body)
            if self.current is not None:
                self._jump(merge_id, loc)
        preds = self._predecessors(merge_id)
        self.current = merge_id if preds else None

    def _block(self, nodes):
        for statement in nodes:
            if self.current is None:
                break
            self._statement(statement)

    def _while(self, condition, body, loc):
        preheader = self.current
        header = self._new_block()
        body_block = self._new_block()
        exit_block = self._new_block()
        self.current = preheader
        self._jump(header, loc)
        self.current = header
        cond = self._expr(condition)
        self._terminate("branch", (cond,), (body_block, exit_block), condition.location)
        self.loop_stack.append((header, exit_block))
        self.current = body_block
        self._block(body)
        if self.current is not None:
            self._jump(header, loc)
        self.loop_stack.pop()
        self.current = exit_block

    def _for(self, name, iterable, body, loc, symbol_id=None, scope_id=None):
        iterable_value = self._expr(iterable)
        iterator = self._emit("iter_init", (iterable_value,), loc)
        preheader = self.current
        header = self._new_block()
        body_block = self._new_block()
        exit_block = self._new_block()
        self.current = preheader
        self._jump(header, loc)
        self.current = header
        has_value = self._emit("iter_next", (iterator,), loc)
        self._terminate("branch", (has_value,), (body_block, exit_block), loc)
        self.loop_stack.append((header, exit_block))
        self.current = body_block
        item = self._emit("iter_current", (iterator,), loc)
        self._write(name, item, loc, symbol_id=symbol_id, scope_id=scope_id)
        self._block(body)
        if self.current is not None:
            self._jump(header, loc)
        self.loop_stack.pop()
        self.current = exit_block

    def _try(self, body, error_name, handler, loc):
        outer_target = self.exception_target
        # Split the incoming block so pre-try instructions aren't covered by the handler.
        incoming = self.current
        handler_id = self._new_block()
        body_entry = self._new_block()
        if incoming is not None and self._by_id(incoming).terminator is None:
            self.current = incoming
            self._jump(body_entry, loc)
        merge = self._new_block()
        self.exception_target = handler_id
        self._by_id(body_entry).exception_target = handler_id
        self.current = body_entry
        self._block(body)
        if self.current is not None:
            self._jump(merge, loc)
        self.exception_target = outer_target
        self.current = handler_id
        caught = self._emit("catch_value", (), loc)
        self._write(error_name, caught, loc)
        self._block(handler)
        if self.current is not None:
            self._jump(merge, loc)
        self.current = merge if self._predecessors(merge) else None

    def _predecessors(self, block_id):
        result = []
        for block in self.blocks:
            targets = list(block.terminator.targets) if block.terminator else []
            if block.exception_target:
                targets.append(block.exception_target)
            if block_id in targets:
                result.append(block.id)
        return result

    def _logical(self, op, left_node, right_node, loc):
        """Lower operand-returning and/or with short-circuit CFG semantics."""
        left_value = self._expr(left_node)
        source_block = self.current
        short_block = self._new_block()
        rhs_block = self._new_block()
        merge_block = self._new_block()
        self.current = source_block
        if op == "and":
            self._terminate("branch", (left_value,), (rhs_block, short_block), loc)
        else:
            self._terminate("branch", (left_value,), (short_block, rhs_block), loc)

        self.current = short_block
        short_pred = self.current
        self._jump(merge_block, loc)

        self.current = rhs_block
        right_value = self._expr(right_node)
        rhs_pred = self.current
        if rhs_pred is not None:
            self._jump(merge_block, loc)

        self.current = merge_block
        result = self._temp()
        incoming = [(short_pred, left_value)]
        if rhs_pred is not None:
            incoming.append((rhs_pred, right_value))
        self.block.instructions.append(MIRInstruction("value_phi", result, tuple(incoming), loc))
        return result

    def _expr(self, node: IRNode):
        op, a, loc = node.op, node.operands, node.location
        if op == "literal": return self._emit("const", (a[1], a[0]), loc)
        if op == "name":
            return self._emit("read_var", (a[0],), loc, variable=a[0],
                              symbol_id=node.symbol_id, scope_id=node.scope_id)
        if op == "list": return self._emit("make_list", tuple(self._expr(x) for x in a[0]), loc)
        if op == "map":
            pairs = tuple((self._expr(k), self._expr(v)) for k, v in a[0])
            return self._emit("make_map", pairs, loc)
        if op == "binop":
            operator, left, right = a
            return self._emit("binary", (operator, self._expr(left), self._expr(right)), loc)
        if op == "unop": return self._emit("unary", (a[0], self._expr(a[1])), loc)
        if op == "not": return self._emit("logical_not", (self._expr(a[0]),), loc)
        if op in ("and", "or"):
            return self._logical(op, a[0], a[1], loc)
        if op == "call":
            callee = self._expr(a[0]); arguments = tuple(self._expr(x) for x in a[1])
            return self._emit("call", (callee, *arguments), loc)
        if op == "index": return self._emit("get_index", (self._expr(a[0]), self._expr(a[1])), loc)
        if op == "slice":
            return self._emit("slice", (self._expr(a[0]),
                self._expr(a[1]) if a[1] is not None else None,
                self._expr(a[2]) if a[2] is not None else None), loc)
        if op == "expr": return self._expr(a[0])
        if op in ("fn", "typed_fn"):
            function_name, captures = self.owner.add_function(node, self.name, self.visible_names)
            if captures:
                capture_values = tuple(self._emit("read_var", (name,), loc, variable=name)
                                       for name in captures)
                return self._emit("make_closure", ("@" + function_name, *capture_values), loc,
                                  symbol_id=node.symbol_id, scope_id=node.scope_id)
            return self._emit("function_ref", ("@" + function_name,), loc,
                              symbol_id=node.symbol_id, scope_id=node.scope_id)
        return self._emit("unsupported_expr", (op,), loc)


def _successors(function: MIRFunction):
    ids = {block.id for block in function.blocks}
    return {block.id: tuple(s for s in block.successors if s in ids) for block in function.blocks}


def _predecessors(function: MIRFunction):
    preds = {block.id: [] for block in function.blocks}
    for source, targets in _successors(function).items():
        for target in targets:
            preds[target].append(source)
    return preds


def reachable_blocks(function: MIRFunction) -> set[str]:
    successors = _successors(function)
    seen, stack = set(), [function.entry]
    while stack:
        current = stack.pop()
        if current in seen or current not in successors:
            continue
        seen.add(current)
        stack.extend(successors[current])
    return seen


def compute_dominators(function: MIRFunction) -> dict[str, set[str]]:
    """Iterative classic dominator solution over reachable CFG nodes."""
    preds = _predecessors(function)
    reachable = reachable_blocks(function)
    dom = {b.id: ({b.id} if b.id not in reachable else set(reachable)) for b in function.blocks}
    dom[function.entry] = {function.entry}
    changed = True
    while changed:
        changed = False
        for block in function.blocks:
            ident = block.id
            if ident == function.entry or ident not in reachable:
                continue
            incoming = [p for p in preds[ident] if p in reachable]
            common = set.intersection(*(dom[p] for p in incoming)) if incoming else set()
            updated = {ident} | common
            if updated != dom[ident]:
                dom[ident] = updated
                changed = True
    return dom


def compute_immediate_dominators(function: MIRFunction) -> dict[str, str | None]:
    dom = compute_dominators(function)
    result: dict[str, str | None] = {function.entry: None}
    reachable = reachable_blocks(function)
    for block in function.blocks:
        if block.id == function.entry or block.id not in reachable:
            result[block.id] = None
            continue
        strict = dom[block.id] - {block.id}
        result[block.id] = max(strict, key=lambda item: len(dom[item])) if strict else None
    return result


def compute_dominance_frontiers(function: MIRFunction) -> dict[str, set[str]]:
    preds = _predecessors(function)
    idom = compute_immediate_dominators(function)
    frontier = {b.id: set() for b in function.blocks}
    for block in function.blocks:
        if len(preds[block.id]) < 2:
            continue
        for predecessor in preds[block.id]:
            runner = predecessor
            while runner is not None and runner != idom[block.id]:
                frontier[runner].add(block.id)
                runner = idom.get(runner)
    return frontier


def _replace_values(value, aliases):
    if isinstance(value, str) and value.startswith("%"):
        seen = set()
        while value in aliases and value not in seen:
            seen.add(value)
            value = aliases[value]
        return value
    if isinstance(value, tuple):
        return tuple(_replace_values(x, aliases) for x in value)
    if isinstance(value, list):
        return [_replace_values(x, aliases) for x in value]
    if isinstance(value, dict):
        return {k: _replace_values(v, aliases) for k, v in value.items()}
    return value


def convert_function_to_ssa(function: MIRFunction) -> MIRFunction:
    """Promote local variables using dominance-frontier phi placement + renaming."""
    if function.ssa:
        return function
    blocks = {block.id: block for block in function.blocks}
    preds = _predecessors(function)
    succs = _successors(function)
    frontier = compute_dominance_frontiers(function)
    idom = compute_immediate_dominators(function)

    defsites: dict[str, set[str]] = {name: {function.entry} for name in function.params}
    for block in function.blocks:
        for inst in block.instructions:
            if inst.op == "write_var":
                defsites.setdefault(inst.args[0], set()).add(block.id)

    phi_vars: dict[str, set[str]] = {block.id: set() for block in function.blocks}
    for variable, sites in defsites.items():
        work = list(sites)
        visited = set(sites)
        while work:
            current = work.pop()
            for target in frontier.get(current, ()):
                if variable not in phi_vars[target]:
                    phi_vars[target].add(variable)
                    if target not in visited:
                        visited.add(target)
                        work.append(target)

    # Construct the dominator tree.
    children = {block.id: [] for block in function.blocks}
    for block_id, parent in idom.items():
        if parent is not None:
            children[parent].append(block_id)
    for child_list in children.values():
        child_list.sort(key=lambda value: int(value[1:]) if value[1:].isdigit() else value)

    stacks: dict[str, list[str]] = {name: [f"%arg:{name}" if name in function.params else f"%undef:{name}"]
                                   for name in defsites}
    aliases: dict[str, str] = {}
    # Names not locally defined remain explicit dynamic globals/captures.
    new_instructions: dict[str, list[MIRInstruction]] = {}
    new_terminators: dict[str, MIRTerminator] = {}
    phi_results: dict[tuple[str, str], str] = {}
    next_phi = 0
    next_ssa = 0

    for block in function.blocks:
        generated = []
        for variable in sorted(phi_vars[block.id]):
            result = f"%p{next_phi}"
            next_phi += 1
            phi_results[(block.id, variable)] = result
            generated.append(MIRInstruction("phi", result, (), block.instructions[0].location
                                             if block.instructions else block.terminator.location,
                                             variable))
        new_instructions[block.id] = generated

    def fresh(variable):
        nonlocal next_ssa
        result = f"%s{next_ssa}"
        next_ssa += 1
        return result

    def current(variable):
        if variable not in stacks:
            prefix = "%capture:" if variable in function.captures else "%global:"
            stacks[variable] = [f"{prefix}{variable}"]
        return stacks[variable][-1]

    # Phi definitions are pushed before ordinary instructions in a block.
    def rename(block_id):
        block = blocks[block_id]
        pushed: list[str] = []
        for variable in sorted(phi_vars[block_id]):
            value = phi_results[(block_id, variable)]
            stacks.setdefault(variable, [f"%undef:{variable}"]).append(value)
            pushed.append(variable)

        output = new_instructions[block_id]
        for inst in block.instructions:
            if inst.op == "read_var":
                aliases[inst.result] = current(inst.args[0])
            elif inst.op == "value_phi":
                output.append(inst)
            elif inst.op == "write_var":
                variable, old_value = inst.args[0], inst.args[1]
                value = _replace_values(old_value, aliases)
                dest = fresh(variable)
                annotation = inst.args[2] if len(inst.args) > 2 else None
                output.append(MIRInstruction("copy", dest, (value,), inst.location, variable,
                                             annotation, inst.symbol_id, inst.scope_id))
                stacks.setdefault(variable, [f"%undef:{variable}"]).append(dest)
                pushed.append(variable)
            else:
                output.append(replace(inst, args=_replace_values(inst.args, aliases)))

        term = block.terminator
        new_terminators[block_id] = replace(term, args=_replace_values(term.args, aliases))
        for successor in succs[block_id]:
            for variable in phi_vars[successor]:
                # Phi incoming values are patched into the instruction after renaming.
                pass
        for child in children[block_id]:
            rename(child)
        for variable in reversed(pushed):
            stacks[variable].pop()

    # Entry arguments are external SSA definitions and are seeded above.
    if function.entry in blocks:
        rename(function.entry)
    # Preserve unreachable code as isolated blocks with undef initial state.
    for block in function.blocks:
        if block.id not in new_terminators:
            rename(block.id)

    # Fill phi operands on each incoming edge using the predecessor's exit state.
    # Re-run a lightweight dataflow over edge snapshots captured with dominator rename.
    # For each phi input, ordinary SSA out-values are recovered from predecessor defs.
    out_state: dict[str, dict[str, str]] = {}
    # Reconstruct by replaying each renamed block from its dominating entry state.
    # A block's phi values are definitions; local writes (copies marked variable) update it.
    dom = compute_dominators(function)
    ordered = sorted(function.blocks, key=lambda b: (len(dom[b.id]), b.id))
    for block in ordered:
        state = {}
        parent = idom.get(block.id)
        if parent is not None:
            state.update(out_state.get(parent, {}))
        for variable in phi_vars[block.id]:
            state[variable] = phi_results[(block.id, variable)]
        for inst in new_instructions[block.id]:
            if inst.op == "copy" and inst.variable:
                state[inst.variable] = inst.result
        out_state[block.id] = state

    final_blocks = []
    for block in function.blocks:
        insts = []
        for inst in new_instructions[block.id]:
            if inst.op == "value_phi":
                insts.append(replace(inst, args=_replace_values(inst.args, aliases)))
            elif inst.op == "phi":
                incoming = tuple((pred, out_state.get(pred, {}).get(
                    inst.variable, f"%arg:{inst.variable}" if inst.variable in function.params
                    else f"%undef:{inst.variable}")) for pred in preds[block.id])
                insts.append(replace(inst, args=incoming))
            else:
                insts.append(inst)
        final_blocks.append(MIRBlock(block.id, tuple(insts), new_terminators[block.id], block.exception_target))
    result = replace(function, blocks=tuple(final_blocks), ssa=True)
    verify_function(result, require_ssa=True)
    return result


_MAY_RAISE_MIR_OPS = {
    "binary", "unary", "logical_not", "make_list", "make_map",
    "get_index", "set_index", "slice", "iter_init", "iter_next",
    "iter_current", "call", "make_closure", "import", "unsupported",
    "unsupported_expr", "dynamic_assign",
}


def _contains_unresolved_value(value) -> bool:
    if isinstance(value, str):
        return value.startswith(("%global:", "%undef:"))
    if isinstance(value, (tuple, list)):
        return any(_contains_unresolved_value(item) for item in value)
    if isinstance(value, dict):
        return any(_contains_unresolved_value(item) for item in value.values())
    return False


def _instruction_may_raise(instruction: MIRInstruction, *, ssa: bool) -> bool:
    if instruction.op in _MAY_RAISE_MIR_OPS:
        return True
    if instruction.op == "read_var":
        return not ssa  # SSA resolves reads to operands; the consuming op owns the edge.
    if instruction.op == "write_var":
        # A write's value may have become an unresolved global/undef operand
        # after SSA alias replacement; preserve a conservative exceptional edge.
        return ssa
    if instruction.op in ("copy", "discard"):
        return _contains_unresolved_value(instruction.args) or (ssa and instruction.op == "copy")
    if instruction.op == "catch_value":
        return True
    return False


def _iter_ssa_refs(value):
    if isinstance(value, str) and value.startswith("%"):
        yield value
    elif isinstance(value, (tuple, list)):
        for item in value:
            yield from _iter_ssa_refs(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _iter_ssa_refs(item)


def _terminator_may_raise(block: MIRBlock, *, ssa: bool) -> bool:
    """A bare name used directly by branch/return can still be unresolved
    after SSA aliasing; keep an exceptional edge on that terminator block.
    """
    if block.terminator.op not in ("branch", "return") or not block.terminator.args:
        return False
    refs = tuple(_iter_ssa_refs(block.terminator.args))
    if any(ref.startswith(("%global:", "%undef:")) for ref in refs):
        return True
    # Exception splitting happens before SSA conversion, so a direct operand
    # produced by read_var becomes an unresolved external reference afterward.
    producers = {instruction.result: instruction.op for instruction in block.instructions
                 if instruction.result is not None}
    return any(producers.get(ref) == "read_var" for ref in refs)


def split_exception_edges(function: MIRFunction, *, ssa=False) -> MIRFunction:
    """Split protected blocks so each potentially-raising operation owns
    its own exceptional CFG edge. In SSA form, reads are aliases and only a
    copy/discard that consumes an unresolved external/undef value can fail.
    """
    numeric_ids = [int(block.id[1:]) for block in function.blocks
                   if block.id.startswith("b") and block.id[1:].isdigit()]
    next_id = max(numeric_ids, default=-1) + 1
    output: list[MIRBlock] = []

    for block in function.blocks:
        if block.exception_target is None:
            output.append(block)
            continue

        segments: list[list[MIRInstruction]] = []
        current: list[MIRInstruction] = []
        for instruction in block.instructions:
            current.append(instruction)
            if _instruction_may_raise(instruction, ssa=ssa):
                segments.append(current)
                current = []
        if current:
            segments.append(current)

        if not segments:
            output.append(replace(block, exception_target=(
                block.exception_target if _terminator_may_raise(block, ssa=ssa) else None)))
            continue

        segment_ids = [block.id]
        for _ in range(1, len(segments)):
            segment_ids.append(f"b{next_id}")
            next_id += 1

        for index, instructions in enumerate(segments):
            is_last = index == len(segments) - 1
            may_raise = (_instruction_may_raise(instructions[-1], ssa=ssa)
                         or (is_last and _terminator_may_raise(block, ssa=ssa)))
            terminator = (block.terminator if is_last else
                          MIRTerminator("jump", (), (segment_ids[index + 1],),
                                        instructions[-1].location))
            output.append(MIRBlock(
                segment_ids[index], tuple(instructions), terminator,
                block.exception_target if may_raise else None,
            ))

    return replace(function, blocks=tuple(output))


def lower_to_mir(module: IRModule, *, to_ssa=True) -> MIRModule:
    validate_ir(module)
    lowered = _ModuleLowerer(module).lower()
    # Exception regions are normalized before SSA so exceptional predecessors
    # participate in dominance and phi placement just like normal CFG edges.
    lowered_functions = tuple(split_exception_edges(fn, ssa=to_ssa) for fn in lowered.functions)
    functions = tuple(convert_function_to_ssa(fn) if to_ssa else fn
                      for fn in lowered_functions)
    result = replace(lowered, functions=functions)
    verify_mir(result, require_ssa=to_ssa)
    return result


def verify_cfg(function: MIRFunction) -> None:
    block_ids = [block.id for block in function.blocks]
    if len(block_ids) != len(set(block_ids)):
        raise MIRValidationError(f"Duplicate block ID in {function.name}")
    known = set(block_ids)
    if function.entry not in known:
        raise MIRValidationError(f"Missing entry block in {function.name}")
    for block in function.blocks:
        if block.terminator is None:
            raise MIRValidationError(f"Block {block.id} has no terminator")
        if block.terminator.op not in {"jump", "branch", "return", "trap", "unreachable"}:
            raise MIRValidationError(f"Unknown terminator {block.terminator.op}")
        expected = {"jump": 1, "branch": 2, "return": 0, "trap": 0, "unreachable": 0}[block.terminator.op]
        if len(block.terminator.targets) != expected:
            raise MIRValidationError(f"Invalid target count for {block.terminator.op} in {block.id}")
        for target in block.successors:
            if target not in known:
                raise MIRValidationError(f"Unknown CFG target {target} from {block.id}")
        for inst in block.instructions:
            if not isinstance(inst, MIRInstruction):
                raise MIRValidationError(f"Invalid instruction in {block.id}")
            if not isinstance(inst.args, tuple):
                raise MIRValidationError(f"MIR args must be tuple in {block.id}")


def verify_function(function: MIRFunction, *, require_ssa=None) -> None:
    verify_cfg(function)
    if require_ssa is None:
        require_ssa = function.ssa
    if not require_ssa:
        return
    if not function.ssa:
        raise MIRValidationError(f"Function {function.name} is not in SSA form")
    definitions: dict[str, tuple[str, int]] = {}
    allowed_args = {f"%arg:{param}" for param in function.params}
    allowed_captures = {f"%capture:{name}" for name in function.captures}
    for block in function.blocks:
        for index, inst in enumerate(block.instructions):
            results = inst.result if isinstance(inst.result, tuple) else (inst.result,)
            for result in results:
                if result is None:
                    continue
                if result in definitions:
                    raise MIRValidationError(f"SSA value defined twice: {result}")
                definitions[result] = (block.id, index)
    dom = compute_dominators(function)

    def values(value):
        if isinstance(value, str) and value.startswith("%"):
            yield value
        elif isinstance(value, (tuple, list)):
            for item in value:
                yield from values(item)
        elif isinstance(value, dict):
            for item in value.values():
                yield from values(item)

    predecessors = _predecessors(function)
    blocks_by_id = {block.id: block for block in function.blocks}

    def check_use(reference, use_block, use_index):
        if reference in allowed_args or reference in allowed_captures:
            return
        if reference.startswith(("%global:", "%undef:")):
            return
        definition = definitions.get(reference)
        if definition is None:
            raise MIRValidationError(
                f"Use of undefined SSA value {reference} in {function.name}:{use_block}"
            )
        definition_block, definition_index = definition
        if definition_block not in dom.get(use_block, {use_block}):
            raise MIRValidationError(
                f"SSA value {reference} does not dominate use in {function.name}:{use_block}"
            )
        if definition_block == use_block and definition_index >= use_index:
            raise MIRValidationError(
                f"SSA value {reference} is used before its definition in {function.name}:{use_block}"
            )

    for block in function.blocks:
        saw_non_phi = False
        for index, instruction in enumerate(block.instructions):
            if instruction.op == "phi":
                if saw_non_phi:
                    raise MIRValidationError(f"Phi instruction appears after a non-phi instruction in {block.id}")
                incoming_predecessors = []
                for incoming in instruction.args:
                    if not isinstance(incoming, tuple) or len(incoming) != 2:
                        raise MIRValidationError(f"Malformed phi input in {block.id}")
                    predecessor, incoming_value = incoming
                    if not isinstance(predecessor, str) or predecessor not in predecessors[block.id]:
                        raise MIRValidationError(f"Invalid phi predecessor {predecessor!r} in {block.id}")
                    if predecessor in incoming_predecessors:
                        raise MIRValidationError(f"Duplicate phi predecessor {predecessor} in {block.id}")
                    incoming_predecessors.append(predecessor)
                    predecessor_block = blocks_by_id[predecessor]
                    for reference in values(incoming_value):
                        check_use(reference, predecessor, len(predecessor_block.instructions))
                if set(incoming_predecessors) != set(predecessors[block.id]):
                    raise MIRValidationError(f"Phi inputs do not match CFG predecessors in {block.id}")
            else:
                saw_non_phi = True
                for reference in values(instruction.args):
                    check_use(reference, block.id, index)

        for reference in values(block.terminator.args):
            check_use(reference, block.id, len(block.instructions))


def verify_mir(module: MIRModule, *, require_ssa=None) -> None:
    if not isinstance(module, MIRModule):
        raise MIRValidationError("Expected a MIRModule")
    if module.version != MIR_VERSION:
        raise MIRValidationError(
            f"Unsupported MIR version {module.version}; expected {MIR_VERSION}"
        )
    seen_names = set()
    for function in module.functions:
        if function.name in seen_names:
            raise MIRValidationError(f"Duplicate function name: {function.name}")
        seen_names.add(function.name)
        verify_function(function, require_ssa=require_ssa)
