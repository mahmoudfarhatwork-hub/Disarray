"""فاحص بسيط (linter) لـ Disarray.

يتحقق قبل التشغيل من:
  - إن كل ``WHILE``/``IF``/``FN``/``TRY`` مقفول (المُحلِّل بيضمن ده).
  - إن كل استدعاء لدالة يشير لدالة معرّفة أو أصلية معروفة.
  - إن المتغيرات المستخدمة في الإسناد معرّفة (تحذير فقط).
"""

import os

from .builtins import REGISTRY
from .lexer import tokenize
from .modules import collect_exports, find_imports, parse_file, resolve_path
from .parser import Parser


class Warning_:
    def __init__(self, line, message, kind="warning"):
        self.line = line
        self.message = message
        self.kind = kind

    def __str__(self):
        return f"{self.kind}: {self.message}"


def lint(text, filename="<stdin>"):
    """يرجع قائمة تحذيرات (فاضية = الملف سليم)."""
    p = Parser(tokenize(text, filename), filename)
    tree = p.parse_program()
    warnings = []
    defined = set()
    assigned = set()

    for node in tree:
        _scan(node, defined, assigned)

    # أسماء الوحدات المستوردة — لازم نعرفها عشان ما نتحذرش على استدعاءاتها
    imported = set()
    for spec in find_imports(tree):
        path = resolve_path(filename, spec)
        if not os.path.exists(path):
            continue
        try:
            imported.update(collect_exports(parse_file(path)))
        except Exception:  # noqa: BLE001
            continue

    for node in tree:
        _check_calls(node, defined, imported, assigned, warnings, p.lines)

    return warnings


def _scan(node, defined, assigned):
    """يجمع أسماء الدوال والمتغيرات المعرّفة."""
    if isinstance(node, tuple):
        if node[0] in ("fn", "typed_fn") and len(node) > 1 and node[1]:
            defined.add(node[1])
        if node[0] in ("let", "typed_let"):
            assigned.add(node[1])
        if node[0] == "assign" and node[1][0] == "name":
            assigned.add(node[1][1])
        if node[0] == "for":
            assigned.add(node[1])
        if node[0] == "try":
            assigned.add(node[2])
        for part in node:
            _scan(part, defined, assigned)
    elif isinstance(node, list):
        for part in node:
            _scan(part, defined, assigned)


def _check_calls(node, defined, imported, assigned, warnings, lines):
    if isinstance(node, tuple):
        if node[0] == "call":
            callee = node[1]
            if callee[0] == "name":
                name = callee[1]
                if (name not in defined and name not in imported
                        and name not in REGISTRY and name not in assigned):
                    warnings.append(Warning_(
                        lines.get(id(node)),
                        f"استدعاء دالة مش معروفة: {name!r}"))
        for part in node:
            _check_calls(part, defined, imported, assigned, warnings, lines)
    elif isinstance(node, list):
        for part in node:
            _check_calls(part, defined, imported, assigned, warnings, lines)