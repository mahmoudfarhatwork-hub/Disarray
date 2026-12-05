"""Lower the v3 parser AST into the canonical structured Disarray v4 HIR."""
from __future__ import annotations

from .ir import IRModule, IRNode, SourceLocation, validate_ir


class LoweringError(ValueError): pass


def lower_ast(tree, filename="<stdin>", source_lines=None, source_spans=None, module_name=None):
    source_lines = source_lines or {}
    source_spans = source_spans or {}
    body = tuple(_lower(node, filename, source_lines, source_spans) for node in tree)
    name = module_name or _module_name(filename)
    module = IRModule(name=name, filename=filename, body=body)
    validate_ir(module)
    return module


def _module_name(filename):
    import os
    stem = os.path.splitext(os.path.basename(filename))[0]
    return stem if stem and stem not in ("<stdin>", "<repl>") else "main"


def _lower(value, filename, source_lines, source_spans, fallback_line=0, fallback_location=None):
    if value is None: return None
    if not isinstance(value, tuple) or not value: raise LoweringError(f"Unsupported AST node: {value!r}")
    op = value[0]
    line = source_lines.get(id(value), fallback_line)
    span = source_spans.get(id(value))
    if span:
        line, column, end_line, end_column, start_offset, end_offset = span
        loc = SourceLocation(filename, line, column, end_line, end_column, start_offset, end_offset)
    elif fallback_location is not None:
        loc = fallback_location
    else:
        loc = SourceLocation(filename, line, 1, line, 1, 0, 0)
    cv = lambda child: _lower(child, filename, source_lines, source_spans, line, loc)
    block = lambda items: tuple(cv(item) for item in items)

    if op in ("num", "str", "bool"): return IRNode("literal", (op, value[1]), loc)
    if op == "null": return IRNode("literal", ("null", None), loc)
    if op == "name": return IRNode("name", (value[1],), loc)
    if op == "list": return IRNode("list", (block(value[1]),), loc)
    if op == "map": return IRNode("map", (tuple((cv(k), cv(v)) for k, v in value[1]),), loc)
    if op == "binop": return IRNode("binop", (value[1], cv(value[2]), cv(value[3])), loc)
    if op == "unop": return IRNode("unop", (value[1], cv(value[2])), loc)
    if op in ("not", "and", "or"): return IRNode(op, tuple(cv(x) for x in value[1:]), loc)
    if op == "call": return IRNode("call", (cv(value[1]), block(value[2])), loc)
    if op == "index": return IRNode("index", (cv(value[1]), cv(value[2])), loc)
    if op == "slice": return IRNode("slice", (cv(value[1]), cv(value[2]) if value[2] else None, cv(value[3]) if value[3] else None), loc)
    if op == "assign": return IRNode("assign", (cv(value[1]), cv(value[2])), loc)
    if op == "let": return IRNode("let", (value[1], cv(value[2])), loc)
    if op == "typed_let": return IRNode("typed_let", (value[1], value[2], cv(value[3])), loc)
    if op == "if":
        branches = tuple((cv(cond), block(body)) for cond, body in value[1])
        return IRNode("if", (branches, None if value[2] is None else block(value[2])), loc)
    if op == "while": return IRNode("while", (cv(value[1]), block(value[2])), loc)
    if op == "for": return IRNode("for", (value[1], cv(value[2]), block(value[3])), loc)
    if op == "fn": return IRNode("fn", (value[1], tuple(value[2]), block(value[3])), loc)
    if op == "typed_fn": return IRNode("typed_fn", (value[1], tuple(value[2]), tuple(value[3]), value[4], block(value[5])), loc)
    if op == "return": return IRNode("return", (cv(value[1]) if value[1] is not None else None,), loc)
    if op in ("break", "continue"): return IRNode(op, (), loc)
    if op == "try": return IRNode("try", (block(value[1]), value[2], block(value[3])), loc)
    if op == "expr": return IRNode("expr", (cv(value[1]),), loc)
    if op == "import": return IRNode("import", (value[1],), loc)
    raise LoweringError(f"Unsupported AST operation: {op}")