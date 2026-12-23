"""Versioned, source-aware, backend-neutral Disarray HIR.

HIR v3 adds first-class typed declarations and function signatures to the HIR v2 structure, while keeping structured control flow and named operands.
operation-specific immutable records. Tuple-style indexing remains temporarily
available as a compatibility view for the v3 analyzer and AST adapter.
"""
from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
from typing import Any, Iterable

IR_VERSION = 3


@dataclass(frozen=True, slots=True)
class SourceLocation:
    file: str = "<stdin>"
    line: int = 0
    column: int = 0
    end_line: int = 0
    end_column: int = 0
    start_offset: int = 0
    end_offset: int = 0

    def to_dict(self):
        return {
            "file": self.file, "line": self.line, "column": self.column,
            "end_line": self.end_line, "end_column": self.end_column,
            "start_offset": self.start_offset, "end_offset": self.end_offset,
        }


class OperandRecord:
    """Base for named, immutable operation operands with tuple compatibility."""
    __slots__ = ()

    def _values(self):
        return tuple(getattr(self, field.name) for field in fields(self))

    def __iter__(self):
        return iter(self._values())

    def __len__(self):
        return len(fields(self))

    def __getitem__(self, index):
        return self._values()[index]

    def to_dict(self):
        return {field.name: _json_value(getattr(self, field.name)) for field in fields(self)}


@dataclass(frozen=True, slots=True)
class LiteralOperands(OperandRecord): kind: str; value: Any
@dataclass(frozen=True, slots=True)
class NameOperands(OperandRecord): name: str
@dataclass(frozen=True, slots=True)
class SequenceOperands(OperandRecord): items: tuple
@dataclass(frozen=True, slots=True)
class MapOperands(OperandRecord): entries: tuple
@dataclass(frozen=True, slots=True)
class BinaryOperands(OperandRecord): operator: str; left: Any; right: Any
@dataclass(frozen=True, slots=True)
class UnaryOperands(OperandRecord): operator: str; value: Any
@dataclass(frozen=True, slots=True)
class SingleOperands(OperandRecord): value: Any
@dataclass(frozen=True, slots=True)
class PairOperands(OperandRecord): left: Any; right: Any
@dataclass(frozen=True, slots=True)
class CallOperands(OperandRecord): callee: Any; arguments: tuple
@dataclass(frozen=True, slots=True)
class SliceOperands(OperandRecord): value: Any; start: Any; end: Any
@dataclass(frozen=True, slots=True)
class LetOperands(OperandRecord): name: str; value: Any
@dataclass(frozen=True, slots=True)
class TypedLetOperands(OperandRecord): name: str; annotation: str; value: Any
@dataclass(frozen=True, slots=True)
class IfOperands(OperandRecord): branches: tuple; else_body: Any
@dataclass(frozen=True, slots=True)
class WhileOperands(OperandRecord): condition: Any; body: tuple
@dataclass(frozen=True, slots=True)
class ForOperands(OperandRecord): name: str; iterable: Any; body: tuple
@dataclass(frozen=True, slots=True)
class FunctionOperands(OperandRecord): name: Any; params: tuple; body: tuple
@dataclass(frozen=True, slots=True)
class TypedFunctionOperands(OperandRecord): name: str; type_params: tuple; params: tuple; return_type: Any; body: tuple
@dataclass(frozen=True, slots=True)
class ReturnOperands(OperandRecord): value: Any
@dataclass(frozen=True, slots=True)
class TryOperands(OperandRecord): body: tuple; error_name: str; handler: tuple
@dataclass(frozen=True, slots=True)
class ImportOperands(OperandRecord): path: str
@dataclass(frozen=True, slots=True)
class EmptyOperands(OperandRecord): pass

_OPERAND_TYPES = {
    "literal": LiteralOperands, "name": NameOperands,
    "list": SequenceOperands, "map": MapOperands,
    "binop": BinaryOperands, "unop": UnaryOperands,
    "not": SingleOperands, "expr": SingleOperands,
    "and": PairOperands, "or": PairOperands, "index": PairOperands,
    "assign": PairOperands, "call": CallOperands, "slice": SliceOperands,
    "let": LetOperands, "typed_let": TypedLetOperands, "if": IfOperands, "while": WhileOperands,
    "for": ForOperands, "fn": FunctionOperands, "typed_fn": TypedFunctionOperands, "return": ReturnOperands,
    "try": TryOperands, "import": ImportOperands,
    "break": EmptyOperands, "continue": EmptyOperands,
}


@dataclass(frozen=True, slots=True)
class IRNode:
    op: str
    operands: Any = ()
    location: SourceLocation = SourceLocation()
    symbol_id: str | None = None
    scope_id: str | None = None

    def __post_init__(self):
        expected = _OPERAND_TYPES.get(self.op)
        if expected is not None and not isinstance(self.operands, expected):
            try:
                object.__setattr__(self, "operands", expected(*self.operands))
            except (TypeError, ValueError):
                # Preserve malformed raw values so validate_ir reports a stable IR error.
                pass

    def to_dict(self) -> dict[str, Any]:
        operands = self.operands.to_dict() if isinstance(self.operands, OperandRecord) else _json_value(self.operands)
        result = {"op": self.op, "operands": operands, "location": self.location.to_dict()}
        if self.symbol_id is not None: result["symbol_id"] = self.symbol_id
        if self.scope_id is not None: result["scope_id"] = self.scope_id
        return result


@dataclass(frozen=True, slots=True)
class SymbolInfo:
    id: str
    name: str
    kind: str
    scope_id: str
    declaration_path: tuple[int, ...]
    location: SourceLocation

    def to_dict(self):
        return {"id": self.id, "name": self.name, "kind": self.kind,
                "scope_id": self.scope_id, "declaration_path": list(self.declaration_path),
                "location": self.location.to_dict()}


@dataclass(frozen=True, slots=True)
class ScopeInfo:
    id: str
    parent_id: str | None
    kind: str
    owner_path: tuple[int, ...]

    def to_dict(self):
        return {"id": self.id, "parent_id": self.parent_id, "kind": self.kind,
                "owner_path": list(self.owner_path)}


@dataclass(frozen=True, slots=True)
class BindingInfo:
    node_path: tuple[int, ...]
    name: str
    symbol_id: str | None
    resolution: str

    def to_dict(self):
        return {"node_path": list(self.node_path), "name": self.name,
                "symbol_id": self.symbol_id, "resolution": self.resolution}


@dataclass(frozen=True, slots=True)
class ImportInfo:
    path: str
    node_path: tuple[int, ...]
    location: SourceLocation

    def to_dict(self):
        return {"path": self.path, "node_path": list(self.node_path),
                "location": self.location.to_dict()}


@dataclass(frozen=True)
class IRModule:
    name: str
    filename: str
    body: tuple[IRNode, ...]
    version: int = IR_VERSION
    symbols: tuple[SymbolInfo, ...] = ()
    scopes: tuple[ScopeInfo, ...] = ()
    bindings: tuple[BindingInfo, ...] = ()
    imports: tuple[ImportInfo, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "ir_version": self.version, "module": self.name, "filename": self.filename,
            "body": [node.to_dict() for node in self.body],
            "symbols": [item.to_dict() for item in self.symbols],
            "scopes": [item.to_dict() for item in self.scopes],
            "bindings": [item.to_dict() for item in self.bindings],
            "imports": [item.to_dict() for item in self.imports],
        }


def _json_value(value: Any) -> Any:
    if isinstance(value, IRNode): return value.to_dict()
    if isinstance(value, OperandRecord): return value.to_dict()
    if isinstance(value, SourceLocation): return value.to_dict()
    if isinstance(value, tuple): return [_json_value(v) for v in value]
    if isinstance(value, list): return [_json_value(v) for v in value]
    if isinstance(value, dict): return {str(k): _json_value(v) for k, v in value.items()}
    return value


ARITIES: dict[str, tuple[int, int | None]] = {
    "literal": (2, 2), "name": (1, 1), "list": (1, 1), "map": (1, 1),
    "binop": (3, 3), "unop": (2, 2), "not": (1, 1),
    "and": (2, 2), "or": (2, 2), "call": (2, 2), "index": (2, 2),
    "slice": (3, 3), "assign": (2, 2), "let": (2, 2), "typed_let": (3, 3),
    "if": (2, 2), "while": (2, 2), "for": (3, 3), "fn": (3, 3),
    "return": (1, 1), "break": (0, 0), "continue": (0, 0),
    "typed_fn": (5, 5), "try": (3, 3), "expr": (1, 1), "import": (1, 1),
}


class IRValidationError(ValueError): pass


def _iter_nodes(value: Any) -> Iterable[IRNode]:
    if isinstance(value, IRNode):
        yield value
    elif isinstance(value, OperandRecord):
        for item in value:
            yield from _iter_nodes(item)
    elif isinstance(value, (tuple, list)):
        for item in value: yield from _iter_nodes(item)


def validate_ir(module: IRModule) -> None:
    if not isinstance(module, IRModule): raise IRValidationError("Expected IRModule")
    if not isinstance(module.name, str) or not isinstance(module.filename, str):
        raise IRValidationError("IR module name and filename must be text")
    if module.version != IR_VERSION:
        raise IRValidationError(f"Unsupported IR version {module.version}; expected {IR_VERSION}")
    if not isinstance(module.body, tuple): raise IRValidationError("IR module body must be a tuple")
    for node in module.body: _validate_node(node)
    symbol_ids = [s.id for s in module.symbols]
    scope_ids = [s.id for s in module.scopes]
    if len(symbol_ids) != len(set(symbol_ids)): raise IRValidationError("Duplicate symbol id")
    if len(scope_ids) != len(set(scope_ids)): raise IRValidationError("Duplicate scope id")
    known_symbols, known_scopes = set(symbol_ids), set(scope_ids)
    for symbol in module.symbols:
        if symbol.scope_id not in known_scopes: raise IRValidationError(f"Unknown symbol scope: {symbol.scope_id}")
    for scope in module.scopes:
        if scope.parent_id is not None and scope.parent_id not in known_scopes:
            raise IRValidationError(f"Unknown parent scope: {scope.parent_id}")
    for binding in module.bindings:
        if binding.symbol_id is not None and binding.symbol_id not in known_symbols:
            raise IRValidationError(f"Unknown binding symbol: {binding.symbol_id}")
    if module.scopes:
        def walk_tree(node):
            yield node
            for child in _iter_nodes(node.operands):
                yield from walk_tree(child)
        for top_level in module.body:
            for current in walk_tree(top_level):
                if current.scope_id is not None and current.scope_id not in known_scopes:
                    raise IRValidationError(f"Unknown node scope: {current.scope_id}")
                if current.symbol_id is not None and current.symbol_id not in known_symbols:
                    raise IRValidationError(f"Unknown node symbol: {current.symbol_id}")


def _validate_node(node: IRNode) -> None:
    if not isinstance(node, IRNode): raise IRValidationError(f"Expected IRNode, got {type(node).__name__}")
    if node.op not in ARITIES: raise IRValidationError(f"Unknown IR operation: {node.op}")
    expected = _OPERAND_TYPES[node.op]
    if not isinstance(node.operands, expected):
        raise IRValidationError(f"{node.op} operands must use {expected.__name__}")
    low, high = ARITIES[node.op]
    count = len(node.operands)
    if count < low or (high is not None and count > high):
        raise IRValidationError(f"Invalid operand count for {node.op}: {count} (expected {low}..{high})")
    loc = node.location
    if loc.line < 0 or loc.column < 0 or loc.end_line < 0 or loc.end_column < 0:
        raise IRValidationError("Source coordinates cannot be negative")
    if loc.line and loc.end_line and (loc.end_line < loc.line or (loc.end_line == loc.line and loc.end_column < loc.column)):
        raise IRValidationError("Source span end precedes start")

    def require_node(value, label):
        if not isinstance(value, IRNode): raise IRValidationError(f"{node.op}.{label} must be an IRNode")
    def require_block(value, label):
        if not isinstance(value, tuple) or any(not isinstance(x, IRNode) for x in value):
            raise IRValidationError(f"{node.op}.{label} must be a tuple of IRNode")

    a, op = node.operands, node.op
    if op == "literal":
        if a[0] not in ("num", "str", "bool", "null"): raise IRValidationError("invalid literal kind")
        value = a[1]
        if a[0] == "null" and value is not None: raise IRValidationError("null literal value must be None")
        if a[0] == "num" and (isinstance(value, bool) or not isinstance(value, (int, float))): raise IRValidationError("numeric literal must be int or float")
        if a[0] == "str" and not isinstance(value, str): raise IRValidationError("string literal must be text")
        if a[0] == "bool" and not isinstance(value, bool): raise IRValidationError("boolean literal must be bool")
    elif op == "name":
        if not isinstance(a[0], str) or not a[0]: raise IRValidationError("name must be non-empty text")
    elif op == "list": require_block(a[0], "items")
    elif op == "map":
        if not isinstance(a[0], tuple): raise IRValidationError("map entries must be a tuple")
        for pair in a[0]:
            if not isinstance(pair, tuple) or len(pair) != 2: raise IRValidationError("map entries must be key/value pairs")
            require_node(pair[0], "key"); require_node(pair[1], "value")
    elif op == "binop":
        if a[0] not in ("+", "-", "*", "/", "%", "**", "==", "!=", "<", "<=", ">", ">="): raise IRValidationError("unsupported binary operator")
        require_node(a[1], "left"); require_node(a[2], "right")
    elif op == "unop":
        if a[0] not in ("+", "-"): raise IRValidationError("unsupported unary operator")
        require_node(a[1], "value")
    elif op in ("not", "expr"): require_node(a[0], "value")
    elif op in ("and", "or", "index", "assign"):
        require_node(a[0], "left"); require_node(a[1], "right")
    elif op == "call": require_node(a[0], "callee"); require_block(a[1], "arguments")
    elif op == "slice":
        require_node(a[0], "value")
        if a[1] is not None: require_node(a[1], "start")
        if a[2] is not None: require_node(a[2], "end")
    elif op == "let":
        if not isinstance(a[0], str) or not a[0]: raise IRValidationError("let name must be text")
        require_node(a[1], "value")
    elif op == "typed_let":
        if not isinstance(a[0], str) or not a[0]: raise IRValidationError("typed let name must be text")
        if not isinstance(a[1], str) or not a[1]: raise IRValidationError("typed let annotation must be text")
        require_node(a[2], "value")
    elif op == "if":
        if not isinstance(a[0], tuple): raise IRValidationError("if branches must be a tuple")
        for branch in a[0]:
            if not isinstance(branch, tuple) or len(branch) != 2: raise IRValidationError("if branch must contain condition and body")
            require_node(branch[0], "condition"); require_block(branch[1], "body")
        if a[1] is not None: require_block(a[1], "else_body")
    elif op == "while": require_node(a[0], "condition"); require_block(a[1], "body")
    elif op == "for":
        if not isinstance(a[0], str) or not a[0]: raise IRValidationError("for variable must be text")
        require_node(a[1], "iterable"); require_block(a[2], "body")
    elif op == "fn":
        if a[0] is not None and not isinstance(a[0], str): raise IRValidationError("function name must be text or None")
        if not isinstance(a[1], tuple) or any(not isinstance(p, str) for p in a[1]): raise IRValidationError("function params must be tuple of names")
        require_block(a[2], "body")
    elif op == "typed_fn":
        if not isinstance(a[0], str) or not a[0]: raise IRValidationError("typed function name must be text")
        if not isinstance(a[1], tuple) or any(not isinstance(p, str) for p in a[1]): raise IRValidationError("generic parameter names must be text")
        if not isinstance(a[2], tuple) or any(not isinstance(p, tuple) or len(p) != 2 or not isinstance(p[0], str) or (p[1] is not None and not isinstance(p[1], str)) for p in a[2]): raise IRValidationError("typed function parameters must be (name, annotation) pairs")
        if a[3] is not None and not isinstance(a[3], str): raise IRValidationError("return annotation must be text")
        require_block(a[4], "body")
    elif op == "return":
        if a[0] is not None: require_node(a[0], "value")
    elif op == "try":
        require_block(a[0], "body")
        if not isinstance(a[1], str) or not a[1]: raise IRValidationError("catch variable must be text")
        require_block(a[2], "handler")
    elif op == "import":
        if not isinstance(a[0], str) or not a[0]: raise IRValidationError("import path must be text")

    for child in _iter_nodes(node.operands): _validate_node(child)


def to_legacy_ast(module: IRModule, source_map: dict | None = None) -> list[tuple]:
    validate_ir(module)
    return [_node_to_ast(node, source_map) for node in module.body]


def _node_to_ast(node: IRNode, source_map: dict | None = None) -> tuple:
    a, op = node.operands, node.op
    cv = lambda child: _node_to_ast(child, source_map)
    if op == "literal":
        kind, value = a; result = (kind, value) if kind != "null" else ("null",)
    elif op == "name": result = ("name", a[0])
    elif op == "list": result = ("list", [cv(x) for x in a[0]])
    elif op == "map": result = ("map", [(cv(k), cv(v)) for k, v in a[0]])
    elif op == "binop": result = ("binop", a[0], cv(a[1]), cv(a[2]))
    elif op == "unop": result = ("unop", a[0], cv(a[1]))
    elif op in ("not", "and", "or"): result = (op, *[cv(x) for x in a])
    elif op == "call": result = ("call", cv(a[0]), [cv(x) for x in a[1]])
    elif op == "index": result = ("index", cv(a[0]), cv(a[1]))
    elif op == "slice": result = ("slice", cv(a[0]), cv(a[1]) if a[1] is not None else None, cv(a[2]) if a[2] is not None else None)
    elif op == "assign": result = ("assign", cv(a[0]), cv(a[1]))
    elif op == "let": result = ("let", a[0], cv(a[1]))
    elif op == "typed_let": result = ("let", a[0], cv(a[2]))
    elif op == "if": result = ("if", [(cv(c), [cv(s) for s in body]) for c, body in a[0]], None if a[1] is None else [cv(s) for s in a[1]])
    elif op == "while": result = ("while", cv(a[0]), [cv(s) for s in a[1]])
    elif op == "for": result = ("for", a[0], cv(a[1]), [cv(s) for s in a[2]])
    elif op == "fn": result = ("fn", a[0], list(a[1]), [cv(s) for s in a[2]])
    elif op == "typed_fn": result = ("fn", a[0], [name for name, _ in a[2]], [cv(s) for s in a[4]])
    elif op == "return": result = ("return", cv(a[0]) if a[0] is not None else None)
    elif op in ("break", "continue"): result = (op,)
    elif op == "try": result = ("try", [cv(s) for s in a[0]], a[1], [cv(s) for s in a[2]])
    elif op == "expr": result = ("expr", cv(a[0]))
    elif op == "import": result = ("import", a[0])
    else: raise IRValidationError(f"No AST adapter for IR operation: {op}")
    if source_map is not None: source_map[id(result)] = node.location.line
    return result


def from_dict(data: dict[str, Any]) -> IRModule:
    """Load serialized HIR v1/v2/v3, migrating legacy schemas into v3."""
    if not isinstance(data, dict): raise IRValidationError("Serialized IR must be an object")
    version = data.get("ir_version")
    if version not in (1, 2, 3): raise IRValidationError(f"Unsupported serialized IR version: {version}")
    def node_from(item):
        if not isinstance(item, dict): raise IRValidationError("Serialized node must be an object")
        loc = item.get("location") or {}
        location = SourceLocation(loc.get("file", data.get("filename", "<stdin>")),
            int(loc.get("line", 0)), int(loc.get("column", 0)),
            int(loc.get("end_line", loc.get("line", 0))), int(loc.get("end_column", loc.get("column", 0))),
            int(loc.get("start_offset", 0)), int(loc.get("end_offset", 0)))
        raw = item.get("operands")
        if isinstance(raw, dict):
            typ = _OPERAND_TYPES.get(item.get("op"))
            if typ is None: raise IRValidationError(f"Unknown serialized operation: {item.get('op')}")
            vals = []
            for field in fields(typ):
                value = raw.get(field.name)
                vals.append(decode(value))
            operands = typ(*vals)
        else:
            operands = tuple(decode(v) for v in (raw or []))
        return IRNode(item.get("op"), operands, location, item.get("symbol_id"), item.get("scope_id"))
    def decode(value):
        if isinstance(value, dict) and "op" in value: return node_from(value)
        if isinstance(value, list): return tuple(decode(x) for x in value)
        if isinstance(value, dict): return {k: decode(v) for k, v in value.items()}
        return value
    filename = str(data.get("filename", "<stdin>"))
    symbols = tuple(SymbolInfo(
        str(item["id"]), str(item["name"]), str(item["kind"]), str(item["scope_id"]),
        tuple(item.get("declaration_path", ())),
        SourceLocation(**{k: item.get("location", {}).get(k, (filename if k == "file" else 0)) for k in ("file", "line", "column", "end_line", "end_column", "start_offset", "end_offset")}),
    ) for item in data.get("symbols", []))
    scopes = tuple(ScopeInfo(str(item["id"]), item.get("parent_id"), str(item["kind"]), tuple(item.get("owner_path", ()))) for item in data.get("scopes", []))
    bindings = tuple(BindingInfo(tuple(item.get("node_path", ())), str(item["name"]), item.get("symbol_id"), str(item.get("resolution", "unresolved"))) for item in data.get("bindings", []))
    imports = tuple(ImportInfo(str(item["path"]), tuple(item.get("node_path", ())),
        SourceLocation(**{k: item.get("location", {}).get(k, (filename if k == "file" else 0)) for k in ("file", "line", "column", "end_line", "end_column", "start_offset", "end_offset")})) for item in data.get("imports", []))
    module = IRModule(str(data.get("module", "main")), filename,
        tuple(node_from(x) for x in data.get("body", [])), IR_VERSION,
        symbols, scopes, bindings, imports)
    validate_ir(module)
    return module