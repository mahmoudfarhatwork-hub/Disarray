"""قيم Disarray وأنواع البيانات.

أنواع اللغة:
    int, float, bool, str, null, list, map, function, builtin
"""


class Env:
    """بيئة نطاق (scope). الدوال تلتقط البيئة وقت التعريف."""

    __slots__ = ("vars", "parent")

    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def lookup(self, name):
        e = self
        while e is not None:
            v = e.vars
            if name in v:
                return v[name]
            e = e.parent
        return _MISSING

    def get(self, name):
        v = self.lookup(name)
        if v is _MISSING:
            raise KeyError(name)
        return v

    def define(self, name, value):
        self.vars[name] = value

    def assign(self, name, value):
        e = self
        while e is not None:
            if name in e.vars:
                e.vars[name] = value
                return True
            e = e.parent
        return False


_MISSING = object()


class CodeUnit:
    """كود دالة بعد الترجمة: تعليمات + ثوابت."""

    __slots__ = ("name", "params", "instrs", "consts", "handlers", "filename")

    def __init__(self, name, params):
        self.name = name
        self.params = list(params)
        self.instrs = []
        self.consts = []
        self.handlers = []
        self.filename = None   # (start, end, handler_pc, stack_depth)


class FunctionProto:
    """دالة وقت الترجمة (قبل ما تاخد بيئتها وقت التشغيل)."""

    __slots__ = ("name", "code")

    def __init__(self, name, code):
        self.name = name
        self.code = code


class Closure:
    """دالة وقت التشغيل = كود + بيئة مغلقة."""

    __slots__ = ("proto", "env")

    def __init__(self, proto, env):
        self.proto = proto
        self.env = env

    @property
    def name(self):
        return self.proto.name


class Builtin:
    """دالة أصلية مكتوبة بايثون (من المكتبة القياسية)."""

    __slots__ = ("name", "fn", "min_args", "max_args", "unsafe")

    def __init__(self, name, fn, min_args=0, max_args=None, unsafe=False):
        self.name = name
        self.fn = fn
        self.min_args = min_args
        self.max_args = max_args
        self.unsafe = unsafe


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def truthy(v):
    """قواعدTruthiness: 0/""/[]/{}/false/null = false."""
    if v is None or v is False:
        return False
    if v is True:
        return True
    t = type(v)
    if t is int or t is float:
        return v != 0
    if t is str:
        return len(v) > 0
    if t is list or t is dict:
        return len(v) > 0
    return True


def type_name(v):
    if v is None:
        return "null"
    if v is True or v is False:
        return "bool"
    t = type(v)
    if t is int:
        return "int"
    if t is float:
        return "float"
    if t is str:
        return "str"
    if t is list:
        return "list"
    if t is dict:
        return "map"
    if t is Closure:
        return "function"
    if t is Builtin:
        return "builtin"
    return t.__name__


def show(v):
    """تمثيل مقروء للقيم (للطباعة و رسائل الأخطاء).

    النصوص على المستوى الأعلى تُطبع زي ما هي، لكن النصوص جوه القوايم
    بتطلع بين علامتي اقتباس (زي Python).
    """
    if isinstance(v, str):
        return v
    if v is None:
        return "null"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, list):
        return "[" + ", ".join(repr_value(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ", ".join(f"{repr_value(k)}: {repr_value(x)}"
                               for k, x in v.items()) + "}"
    if isinstance(v, Closure):
        return f"<fn {v.proto.name}>"
    if isinstance(v, Builtin):
        return f"<builtin {v.name}>"
    return str(v)


def repr_value(v):
    """تمثيل على طريقة repr (زي Python: علامات اقتباس مفردة)."""
    if isinstance(v, str):
        return "'" + v.replace("\\", "\\\\").replace("'", "\\'") + "'"
    if isinstance(v, list):
        return "[" + ", ".join(repr_value(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ", ".join(f"{repr_value(k)}: {repr_value(x)}"
                               for k, x in v.items()) + "}"
    return show(v)