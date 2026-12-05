"""Conservative static analysis for Disarray v4 structured IR.

The language remains dynamically executable. This analyzer reports only
provable mismatches and known builtin arity/type errors; unresolved dynamic
calls stay `any` instead of producing noisy false positives.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .ir import IRModule, IRNode, validate_ir
from .typesystem import (normalize_type, is_assignable, unify_types,
                         infer_type_variables, substitute_type, split_top_level)

ANY = "any"
NUMERIC = {"int", "float"}


@dataclass(frozen=True, slots=True)
class Diagnostic:
    code: str
    severity: str
    message: str
    file: str
    line: int

    def to_dict(self):
        return {
            "code": self.code, "severity": self.severity,
            "message": self.message, "file": self.file, "line": self.line,
        }


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    diagnostics: tuple[Diagnostic, ...]
    inferred_types: dict[str, str]
    function_signatures: dict[str, dict] = field(default_factory=dict)

    @property
    def errors(self):
        return tuple(d for d in self.diagnostics if d.severity == "error")

    @property
    def warnings(self):
        return tuple(d for d in self.diagnostics if d.severity == "warning")


class _Scope:
    def __init__(self, parent=None):
        self.parent = parent
        self.values: dict[str, str] = {}

    def get(self, name):
        if name in self.values:
            return self.values[name]
        return self.parent.get(name) if self.parent else None

    def set(self, name, typ):
        self.values[name] = typ


# (minimum arity, maximum arity, positional type constraints)
_BUILTIN_RULES = {
    "len": (1, 1, {0: {"str", "list", "map"}}),
    "upper": (1, 1, {0: {"str"}}), "lower": (1, 1, {0: {"str"}}),
    "trim": (1, 1, {0: {"str"}}), "split": (1, 2, {0: {"str"}, 1: {"str"}}),
    "join": (2, 2, {0: {"list"}, 1: {"str"}}),
    "contains": (2, 2, {0: {"str", "list", "map"}}),
    "starts": (2, 2, {0: {"str"}, 1: {"str"}}),
    "ends": (2, 2, {0: {"str"}, 1: {"str"}}),
    "find": (2, 2, {0: {"str"}, 1: {"str"}}),
    "repeat": (2, 2, {0: {"str"}, 1: NUMERIC}),
    "abs": (1, 1, {0: NUMERIC}), "sqrt": (1, 1, {0: NUMERIC}),
    "floor": (1, 1, {0: NUMERIC}), "ceil": (1, 1, {0: NUMERIC}),
    "round": (1, 2, {0: NUMERIC, 1: NUMERIC}),
    "pow": (2, 2, {0: NUMERIC, 1: NUMERIC}),
    "range": (1, 3, {0: NUMERIC, 1: NUMERIC, 2: NUMERIC}),
    "append": (2, 2, {0: {"list"}}), "insert": (3, 3, {0: {"list"}, 1: NUMERIC}),
    "pop": (1, 2, {0: {"list"}, 1: NUMERIC}),
    "keys": (1, 1, {0: {"map"}}), "values": (1, 1, {0: {"map"}}),
    "items": (1, 1, {0: {"map"}}), "has": (2, 2, {0: {"map"}}),
    "get": (2, 3, {0: {"map"}}), "set": (3, 3, {0: {"map"}}),
    "remove": (2, 2, {0: {"map"}}),
    "file_read": (1, 1, {0: {"str"}}), "file_write": (2, 2, {0: {"str"}, 1: {"str"}}),
    "file_append": (2, 2, {0: {"str"}, 1: {"str"}}),
    "file_exists": (1, 1, {0: {"str"}}), "file_list": (1, 1, {0: {"str"}}),
    "json_parse": (1, 1, {0: {"str"}}), "json_stringify": (1, 1, {}),
    "http_get": (1, 2, {0: {"str"}}), "http_post": (2, 3, {0: {"str"}, 1: {"str"}}),
    "sleep": (1, 1, {0: NUMERIC}), "assert": (1, 2, {}),
}


class TypeAnalyzer:
    def __init__(self, module: IRModule, builtin_names=(), imported_values=None, imported_functions=None):
        self.module = module
        self.imported_values = dict(imported_values or {})
        self.imported_functions = dict(imported_functions or {})
        self.builtins = set(builtin_names)
        self.diagnostics: list[Diagnostic] = []
        self.inferred: dict[str, str] = {}
        self.functions: dict[str, int] = {}
        self.function_signatures: dict[str, dict] = {}
        self.function_depth = 0
        self.loop_depth = 0
        self.return_stack: list[dict] = []

    def analyze(self) -> AnalysisResult:
        validate_ir(self.module)
        scope = _Scope()
        for name, typ in self.imported_values.items():
            scope.set(name, typ)
            self.inferred[name] = typ
        for name, signature in self.imported_functions.items():
            self.function_signatures[name] = signature
            self.functions[name] = len(signature.get("params", ()))
            scope.set(name, "function")
        for name in self.builtins:
            scope.set(name, "function")
        for node in self.module.body:
            if node.op == "fn" and node.operands[0]:
                name, params, _ = node.operands
                self.functions[name] = len(params)
                self.function_signatures[name] = {
                    "params": tuple((param, ANY) for param in params),
                    "generics": (), "return": ANY,
                }
                scope.set(name, "function")
            elif node.op == "typed_fn" and node.operands[0]:
                name, type_params, params, return_type, _ = node.operands
                self.functions[name] = len(params)
                self.function_signatures[name] = {
                    "params": tuple((param, normalize_type(annotation)) for param, annotation in params),
                    "generics": tuple(type_params),
                    "return": normalize_type(return_type) if return_type else ANY,
                }
                scope.set(name, "function")
        self._block(self.module.body, scope)
        return AnalysisResult(tuple(self.diagnostics), dict(self.inferred),
                              {name: dict(signature) for name, signature in self.function_signatures.items()})

    def _diag(self, node, code, message, severity="error"):
        loc = node.location
        self.diagnostics.append(Diagnostic(
            code, severity, message, loc.file or self.module.filename, loc.line
        ))

    @staticmethod
    def _base_type(typ):
        if typ.startswith("list["): return "list"
        if typ.startswith("map["): return "map"
        if typ.startswith("union["): return "union"
        return typ

    @staticmethod
    def _is_any(typ):
        return typ == ANY or not typ

    def _accepts(self, actual, expected):
        if self._is_any(actual): return True
        if actual.startswith("union["):
            raw_parts = actual[6:-1].split("|")
            actual_parts = {self._base_type(part) for part in raw_parts}
        else:
            actual_parts = {self._base_type(actual)}
        expected_set = set(expected)
        return all(p in expected_set or (p == "int" and "float" in expected_set)
                   for p in actual_parts)

    def _unify(self, a, b):
        return unify_types(a, b)

    def _block(self, nodes, scope):
        for node in nodes:
            self._statement(node, scope)

    @staticmethod
    def _fork_scope(scope):
        branch = _Scope(scope.parent)
        branch.values = dict(scope.values)
        return branch

    def _merge_scopes(self, target, alternatives):
        """Join branch-local flow states; missing paths retain the incoming type."""
        base = dict(target.values)
        names = set(base)
        for alternative in alternatives:
            names.update(alternative.values)
        for name in names:
            # A name introduced on only some paths is not definitely assigned.
            if name not in base and any(name not in alternative.values for alternative in alternatives):
                merged = ANY
            else:
                candidates = [alternative.values.get(name, base.get(name, ANY)) for alternative in alternatives]
                if not candidates:
                    continue
                merged = candidates[0]
                for candidate in candidates[1:]:
                    merged = self._unify(merged, candidate)
            target.set(name, merged)
            self.inferred[name] = merged

    def _statement(self, node, scope):
        op, a = node.op, node.operands
        if op == "let":
            name, expr = a
            typ = self._expr(expr, scope)
            prior = scope.get(name)
            if prior and prior != "function" and not self._compatible(prior, typ):
                self._diag(node, "D4T001", f"تغيير نوع المتغير {name}: {prior} إلى {typ}")
            scope.set(name, self._unify(prior, typ) if prior else typ)
            self.inferred[name] = scope.get(name)
        elif op == "typed_let":
            name, annotation, expr = a
            expected = normalize_type(annotation)
            actual = self._expr(expr, scope)
            if not self._compatible(expected, actual):
                self._diag(node, "D4T030", f"المتغير {name} معلن بالنوع {expected} لكن القيمة من النوع {actual}")
            prior = scope.get(name)
            if prior and prior != "function" and not self._compatible(expected, prior):
                self._diag(node, "D4T001", f"إعادة تعريف {name} بنوع غير متوافق: {prior} إلى {expected}")
            scope.set(name, expected)
            self.inferred[name] = expected
        elif op == "assign":
            target, expr = a
            value_type = self._expr(expr, scope)
            if target.op == "name":
                name = target.operands[0]
                prior = scope.get(name)
                if prior is None:
                    self._diag(node, "D4T002", f"المتغير {name} غير معرّف قبل الإسناد")
                elif not self._compatible(prior, value_type):
                    self._diag(node, "D4T003", f"إسناد قيمة من النوع {value_type} إلى {name} من النوع {prior}")
                else:
                    scope.set(name, self._unify(prior, value_type))
                    self.inferred[name] = scope.get(name)
            elif target.op == "index":
                container_type = self._expr(target.operands[0], scope)
                index_type = self._expr(target.operands[1], scope)
                base = self._base_type(container_type)
                if base in ("list", "str") and not self._accepts(index_type, NUMERIC):
                    self._diag(node, "D4T023", f"فهرس {base} يجب أن يكون رقمًا وليس {index_type}")
                if base == "str":
                    self._diag(node, "D4T024", "النصوص غير قابلة للتعديل بالفهرسة")
                if container_type.startswith("list["):
                    item_type = container_type[5:-1]
                    if not self._compatible(item_type, value_type):
                        self._diag(node, "D4T025", f"لا يمكن إسناد {value_type} إلى عنصر قائمة من النوع {item_type}")
                elif container_type.startswith("map["):
                    pair_types = container_type[4:-1].split(",", 1)
                    if len(pair_types) == 2 and not self._compatible(pair_types[1], value_type):
                        self._diag(node, "D4T026", f"لا يمكن إسناد {value_type} إلى قيمة خريطة من النوع {pair_types[1]}")
            else:
                self._expr(target, scope)
        elif op == "expr":
            self._expr(a[0], scope)
        elif op == "if":
            branches, otherwise = a
            alternatives = []
            for cond, body in branches:
                self._expr(cond, scope)
                branch_scope = self._fork_scope(scope)
                self._block(body, branch_scope)
                alternatives.append(branch_scope)
            if otherwise is not None:
                else_scope = self._fork_scope(scope)
                self._block(otherwise, else_scope)
                alternatives.append(else_scope)
            else:
                alternatives.append(self._fork_scope(scope))
            self._merge_scopes(scope, alternatives)
        elif op == "while":
            self._expr(a[0], scope)
            body_scope = self._fork_scope(scope)
            self.loop_depth += 1
            self._block(a[1], body_scope)
            self.loop_depth -= 1
            self._merge_scopes(scope, [self._fork_scope(scope), body_scope])
        elif op == "for":
            name, iterable, body = a
            iter_type = self._expr(iterable, scope)
            base = self._base_type(iter_type)
            elem = iter_type[5:-1] if iter_type.startswith("list[") else (
                "str" if base == "str" else "any"
            )
            body_scope = self._fork_scope(scope)
            # v3 function locals are function-scoped, including loop declarations.
            body_scope.set(name, elem)
            self.loop_depth += 1
            self._block(body, body_scope)
            self.loop_depth -= 1
            self._merge_scopes(scope, [self._fork_scope(scope), body_scope])
        elif op == "fn":
            name, params, body = a
            child = _Scope(scope)
            for param in params:
                child.set(param, ANY)
            frame = {"expected": ANY, "returns": []}
            self.return_stack.append(frame)
            self.function_depth += 1
            self._block(body, child)
            self.function_depth -= 1
            self.return_stack.pop()
            inferred_return = self._return_union(frame["returns"])
            if name and name in self.function_signatures and self.function_signatures[name]["return"] == ANY:
                self.function_signatures[name]["return"] = inferred_return
            if name:
                scope.set(name, "function")
        elif op == "typed_fn":
            name, type_params, params, return_type, body = a
            generic_names = set(type_params)
            child = _Scope(scope)
            for param, annotation in params:
                child.set(param, normalize_type(annotation) if annotation else ANY)
            expected_return = normalize_type(return_type) if return_type else ANY
            frame = {"expected": expected_return, "returns": []}
            self.return_stack.append(frame)
            self.function_depth += 1
            self._block(body, child)
            self.function_depth -= 1
            self.return_stack.pop()
            inferred_return = self._return_union(frame["returns"])
            final_return = expected_return if return_type else inferred_return
            if name:
                self.function_signatures[name] = {
                    "params": tuple((param, normalize_type(annotation) if annotation else ANY) for param, annotation in params),
                    "generics": tuple(type_params), "return": final_return,
                }
                scope.set(name, "function")
        elif op == "return":
            if self.function_depth == 0:
                self._diag(node, "D4T004", "return خارج دالة", "warning")
            return_type = self._expr(a[0], scope) if a[0] is not None else "void"
            if self.return_stack:
                frame = self.return_stack[-1]
                frame["returns"].append(return_type)
                expected = frame["expected"]
                if expected != ANY and not self._compatible(expected, return_type):
                    self._diag(node, "D4T032", f"قيمة return من النوع {return_type} لا تطابق النوع المعلن {expected}")
        elif op in ("break", "continue"):
            if self.loop_depth == 0:
                self._diag(node, "D4T005", f"{op} خارج حلقة", "warning")
        elif op == "try":
            body, error_name, handler = a
            body_scope = self._fork_scope(scope)
            handler_scope = self._fork_scope(scope)
            handler_scope.set(error_name, "map[str,any]")
            self._block(body, body_scope)
            self._block(handler, handler_scope)
            self._merge_scopes(scope, [body_scope, handler_scope])
        elif op == "import":
            return

    def _compatible(self, target, value):
        return is_assignable(target, value)

    @staticmethod
    def _return_union(values):
        if not values:
            return "null"
        result = values[0]
        for value in values[1:]:
            result = unify_types(result, value)
        return result

    def _expr(self, node, scope):
        op, a = node.op, node.operands
        if op == "literal":
            typ = {"num": "float" if isinstance(a[1], float) else "int",
                   "str": "str", "bool": "bool", "null": "null"}.get(a[0], ANY)
        elif op == "name":
            typ = scope.get(a[0]) or ("function" if a[0] in self.functions else ANY)
        elif op == "list":
            items = [self._expr(x, scope) for x in a[0]]
            item_type = "any"
            for item in items: item_type = self._unify(item_type, item)
            typ = f"list[{item_type}]"
        elif op == "map":
            keys, vals = [], []
            for key, value in a[0]:
                keys.append(self._expr(key, scope)); vals.append(self._expr(value, scope))
            kt = "any"; vt = "any"
            for item in keys: kt = self._unify(kt, item)
            for item in vals: vt = self._unify(vt, item)
            typ = f"map[{kt},{vt}]"
        elif op == "binop":
            operator, left_node, right_node = a
            left, right = self._expr(left_node, scope), self._expr(right_node, scope)
            lb, rb = self._base_type(left), self._base_type(right)
            if operator in ("==", "!=", "<", "<=", ">", ">="):
                if operator not in ("==", "!=") and not (
                    (lb in NUMERIC and rb in NUMERIC) or (lb == rb == "str")
                    or "any" in (lb, rb)
                ):
                    self._diag(node, "D4T010", f"مقارنة ترتيبية غير صالحة بين {left} و{right}")
                typ = "bool"
            elif operator == "+":
                if lb == rb and lb in ("str", "list"):
                    typ = left if lb == "str" else f"list[{self._unify(left[5:-1], right[5:-1])}]"
                elif lb in NUMERIC and rb in NUMERIC:
                    typ = "float" if "float" in (left, right) else "int"
                elif "any" in (lb, rb): typ = ANY
                else:
                    self._diag(node, "D4T011", f"لا يمكن جمع {left} و{right}"); typ = ANY
            elif operator in ("-", "*", "/", "%", "**"):
                if (lb in NUMERIC and rb in NUMERIC) or "any" in (lb, rb):
                    typ = "float" if operator == "/" or "float" in (left, right) else "int"
                else:
                    self._diag(node, "D4T012", f"العملية {operator} تتطلب أرقامًا وليس {left} و{right}"); typ = ANY
            else: typ = ANY
        elif op == "unop":
            typ = self._expr(a[1], scope)
            if self._base_type(typ) not in NUMERIC and not self._is_any(typ):
                self._diag(node, "D4T013", f"الإشارة {a[0]} تتطلب رقمًا وليس {typ}")
                typ = ANY
        elif op == "not":
            self._expr(a[0], scope); typ = "bool"
        elif op in ("and", "or"):
            typ = self._unify(self._expr(a[0], scope), self._expr(a[1], scope))
        elif op == "call":
            callee, args = a
            callee_name = callee.operands[0] if callee.op == "name" else None
            arg_types = [self._expr(x, scope) for x in args]
            if callee_name:
                typ = self._check_call(callee_name, arg_types, node)
            else:
                self._expr(callee, scope); typ = ANY
        elif op == "index":
            obj, idx = self._expr(a[0], scope), self._expr(a[1], scope)
            base = self._base_type(obj)
            if base == "list": typ = obj[5:-1] if obj.startswith("list[") else ANY
            elif base == "str": typ = "str"
            elif base == "map": typ = obj.split(",", 1)[1][:-1] if obj.startswith("map[") else ANY
            else: typ = ANY
        elif op == "slice":
            obj = self._expr(a[0], scope)
            if a[1] is not None: self._expr(a[1], scope)
            if a[2] is not None: self._expr(a[2], scope)
            typ = obj if self._base_type(obj) in ("list", "str") else ANY
        elif op == "fn":
            typ = "function"
        else:
            typ = ANY
        return typ

    def _check_call(self, name, arg_types, node):
        if name in _BUILTIN_RULES:
            minimum, maximum, constraints = _BUILTIN_RULES[name]
            if not minimum <= len(arg_types) <= maximum:
                self._diag(node, "D4T020", f"الدالة {name} تتوقع من {minimum} إلى {maximum} معاملات، وصل {len(arg_types)}")
            for index, allowed in constraints.items():
                if index < len(arg_types) and not self._accepts(arg_types[index], allowed):
                    expected = " أو ".join(sorted(allowed))
                    self._diag(node, "D4T021", f"المعامل {index + 1} في {name} يجب أن يكون {expected} وليس {arg_types[index]}")
            if name in ("len", "type", "str", "repr", "upper", "lower", "trim", "join", "find", "starts", "ends", "contains", "repeat", "json_stringify"):
                return "int" if name == "len" or name == "find" else ("bool" if name in ("contains", "starts", "ends") else "str")
            if name == "round":
                return "float" if len(arg_types) > 1 else "union[float|int]"
            if name in ("sqrt", "pow", "float"):
                return "float"
            if name in ("int", "ord", "floor", "ceil"):
                return "int"
            if name in ("bool", "has", "file_exists", "assert"):
                return "bool"
            if name in ("range", "list", "keys", "values", "items", "split", "sorted", "map", "filter", "reduce"):
                return "list[any]"
            if name in ("json_parse", "get", "pop", "remove"):
                return ANY
            return ANY
        if name in self.functions:
            signature = self.function_signatures.get(name, {})
            parameters = signature.get("params", ())
            expected_count = self.functions[name]
            if len(arg_types) != expected_count:
                self._diag(node, "D4T022", f"الدالة {name} تتوقع {expected_count} معاملات، وصل {len(arg_types)}")
            substitutions = {}
            generic_names = set(signature.get("generics", ()))
            for index, actual in enumerate(arg_types):
                if index >= len(parameters):
                    break
                _param_name, expected_type = parameters[index]
                if expected_type == ANY:
                    continue
                if generic_names:
                    matched = infer_type_variables(expected_type, actual, generic_names, substitutions)
                else:
                    matched = self._compatible(expected_type, actual)
                if not matched:
                    self._diag(node, "D4T031", f"المعامل {index + 1} في {name} يجب أن يكون {expected_type} وليس {actual}")
            return substitute_type(signature.get("return", ANY), substitutions)
        # Calls through imports/dynamic values cannot be resolved statically.
        return ANY


def analyze_module(module: IRModule, builtin_names=(), imported_values=None, imported_functions=None) -> AnalysisResult:
    return TypeAnalyzer(module, builtin_names=builtin_names,
                        imported_values=imported_values,
                        imported_functions=imported_functions).analyze()


def analyze_module_with_imports(module: IRModule, builtin_names=(), _seen=None) -> AnalysisResult:
    """Analyze a module with type signatures from its direct/transitive imports.

    Import files are parsed, never executed. Missing imports stay dynamic in Alpha.
    """
    import os
    from .modules import resolve_path
    from .frontend_v4 import parse_to_ir

    seen = set(_seen or ())
    identity = os.path.realpath(module.filename) if module.filename and not module.filename.startswith("<") else module.filename
    if identity in seen:
        return analyze_module(module, builtin_names)
    seen.add(identity)
    imported_values: dict[str, str] = {}
    imported_functions: dict[str, dict] = {}
    for item in module.imports:
        try:
            path = resolve_path(module.filename, item.path)
            path = os.path.realpath(path)
            if path in seen or not os.path.isfile(path):
                continue
            with open(path, encoding="utf-8") as handle:
                imported_module = parse_to_ir(handle.read(), path)
            child_result = analyze_module_with_imports(imported_module, builtin_names, seen)
            for declaration in imported_module.body:
                if declaration.op in ("let", "typed_let"):
                    name = declaration.operands[0]
                    imported_values[name] = child_result.inferred_types.get(
                        name, normalize_type(declaration.operands[1]) if declaration.op == "typed_let" else ANY
                    )
                elif declaration.op in ("fn", "typed_fn"):
                    name = declaration.operands[0]
                    if name in child_result.function_signatures:
                        imported_functions[name] = child_result.function_signatures[name]
        except (OSError, ValueError, SyntaxError):
            continue
    return analyze_module(module, builtin_names, imported_values, imported_functions)