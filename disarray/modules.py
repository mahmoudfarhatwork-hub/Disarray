"""نظام الوحدات: تحميل وتحليل ملفات Disarray كوحدات مستقلة.

كل ملف = وحدة بنطاق خاص. `import "file.dis"` بيشغّل الوحدة وبيربط
أسماؤها المصدَّرة (الدوال والمتغيرات على المستوى الأعلى) في النطاق الحالي.

الوحدات بتتشترك في نفس الـ VM بس بنطاقات (Env) منفصلة — زي بايثون.
"""

import os

from .errors import SyntaxErr


class ModuleInfo:
    """معلومات وحدة واحدة بعد التحليل."""

    def __init__(self, path, tree, prefix, mod_id):
        self.path = path
        self.tree = tree
        self.prefix = prefix
        self.mod_id = mod_id
        self.exports = collect_exports(tree)

    def gname(self, name):
        """الاسم الداخلي (المُسبَّق) للمتغير العام في هذه الوحدة."""
        return f"{self.prefix}{name}"

    def __repr__(self):
        return f"<Module {os.path.basename(self.path)} prefix={self.prefix!r}>"


def collect_exports(tree):
    """أسماء الوحدة المصدَّرة: الدوال والمتغيرات على المستوى الأعلى."""
    names = []
    for stmt in tree:
        kind = stmt[0]
        if kind in ("let", "typed_let"):
            names.append(stmt[1])
        elif kind in ("fn", "typed_fn") and stmt[1]:
            names.append(stmt[1])
        elif kind == "for":
            names.append(stmt[1])
        elif kind == "try":
            names.append(stmt[2])
    return names


def find_imports(tree):
    """كل جمل `import` في الشجرة (بأي عمق)."""
    out = []

    def walk(node):
        if isinstance(node, tuple):
            if node and node[0] == "import":
                out.append(node[1])
                return
            for part in node:
                walk(part)
        elif isinstance(node, list):
            for part in node:
                walk(part)

    walk(tree)
    return out


def parse_file(path):
    """تحليل الوحدة عبر HIR v4 ثم التوافق مع واجهات backend الحالية."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    from .frontend_v4 import parse_to_ir
    from .ir import to_legacy_ast
    return to_legacy_ast(parse_to_ir(text, path))


def resolve_path(base_file, spec):
    """يحوّل مسار الاستيراد لمسار مطلق.

    يدعم:
      import "utils/math.dis"   مسار نسبي/مطلق
      import "math"            اسم حزمة من .disarray/packages
    """
    if os.path.isabs(spec):
        return os.path.normpath(spec)

    # مسار نسبي فيه فاصل أو امتداد → ملف عادي
    if os.sep in spec or "/" in spec or spec.endswith(".dis"):
        base = os.path.dirname(os.path.abspath(base_file))
        return os.path.normpath(os.path.join(base, spec))

    # اسم حزمة
    from .packages import find_package_upwards
    found = find_package_upwards(spec, base_file)
    if found:
        return found

    base = os.path.dirname(os.path.abspath(base_file))
    return os.path.normpath(os.path.join(base, spec))


def _rewrite_imports(tree, base_file):
    """يبدّل مسارات الاستيراد بالمسارات المطلقة (قبل الترجمة)."""
    if isinstance(tree, tuple):
        if tree and tree[0] == "import":
            return ("import", resolve_path(base_file, tree[1]))
        return tuple(_rewrite_imports(x, base_file) for x in tree)
    if isinstance(tree, list):
        return [_rewrite_imports(x, base_file) for x in tree]
    return tree


def load_modules(main_path):
    """يحمّل كل الوحدات (الرئيسية + المستوردة) بشكل تعاودي.

    يرجع قائمة ModuleInfo: الأولى هي الرئيسية (بدون prefix).
    """
    main_path = os.path.abspath(main_path)
    paths = []

    def walk_paths(path):
        if path in paths:
            return
        if not os.path.exists(path):
            raise SyntaxErr(f"الوحدة مش موجودة: {path}")
        paths.append(path)
        tree = parse_file(path)
        for spec in find_imports(tree):
            walk_paths(resolve_path(path, spec))

    walk_paths(main_path)

    prefixes = {main_path: ""}
    for i, p in enumerate(paths):
        if p not in prefixes:
            prefixes[p] = f"m{i}_"

    modules = []
    for i, p in enumerate(paths):
        tree = _rewrite_imports(parse_file(p), p)
        modules.append(ModuleInfo(p, tree, prefixes[p], i))
    return modules


def module_map(modules):
    """خريطة: مسار مطلق → ModuleInfo."""
    return {m.path: m for m in modules}