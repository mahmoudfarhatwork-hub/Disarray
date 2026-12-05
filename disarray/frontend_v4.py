"""Disarray v4 front-end entry points.

v4 HIR is opt-in at this alpha stage. The v3 parser/VM/backend APIs remain
available while the compiler and backends are migrated behind this boundary.
"""
from __future__ import annotations

from .builtins import builtin_names
from .ir import IRModule, to_legacy_ast, validate_ir
from .lexer import tokenize
from .lowering import lower_ast
from .parser import Parser
from .typecheck import AnalysisResult, analyze_module_with_imports
from .resolution import resolve_module


def parse_to_ir(source: str, filename: str = "<stdin>") -> IRModule:
    parser = Parser(tokenize(source, filename), filename)
    tree = parser.parse_program()
    module = lower_ast(tree, filename=filename, source_lines=parser.lines, source_spans=parser.spans)
    validate_ir(module)
    imported_names = _direct_import_exports(tree, filename)
    return resolve_module(module, builtin_names(), imported_names)


def analyze_source(source: str, filename: str = "<stdin>") -> tuple[IRModule, AnalysisResult]:
    module = parse_to_ir(source, filename)
    return module, analyze_module_with_imports(module, builtin_names=builtin_names())


def adapt_ir_to_legacy_ast(module: IRModule):
    """Temporary compatibility bridge; not yet used as a codegen backend."""
    return to_legacy_ast(module)


def _direct_import_exports(tree, filename):
    """Collect direct imported exports for HIR name binding without executing code."""
    import os
    from .modules import resolve_path, collect_exports
    from .parser import Parser

    specs = []
    def walk(value):
        if isinstance(value, tuple):
            if value and value[0] == "import":
                specs.append(value[1])
                return
            for child in value:
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)
    walk(tree)
    exported = set()
    for spec in specs:
        try:
            path = resolve_path(filename, spec)
            if not os.path.isfile(path):
                continue
            with open(path, encoding="utf-8") as handle:
                imported_source = handle.read()
            imported_parser = Parser(tokenize(imported_source, path), path)
            imported_tree = imported_parser.parse_program()
            exported.update(collect_exports(imported_tree))
        except (OSError, ValueError):
            # Unavailable imports remain unresolved and dynamic in Alpha.
            continue
    return exported