"""واجهة تشغيل Disarray — نقطة الدخول عالية المستوى للـ API."""

from .builtins import builtin_names, install
from .compiler import compile_program
from .encoder import letters_to_unit, unit_to_letters
from .errors import DisarrayError
from .vm import VM

__all__ = [
    "compile_source", "make_vm", "run_source", "run_unit", "compile_to_letters",
    "load_letters", "builtin_names", "DisarrayError", "VM",
]


def compile_source(text, filename="<stdin>", echo_top=False):
    """يحلّل عبر v4 HIR ثم يمر عبر جسر التوافق إلى VM الحالي."""
    from .frontend_v4 import parse_to_ir
    from .ir import to_legacy_ast
    module = parse_to_ir(text, filename)
    source_map = {}
    tree = to_legacy_ast(module, source_map=source_map)
    return compile_program(tree, filename, builtin_names(), echo_top, source_map)


def make_vm(safe=False, out=None, inp=None, policy=None):
    """ينشئ آلة تنفيذ مع تسجيل كل الدوال الأصلية."""
    vm = VM(safe=safe, out=out, inp=inp, policy=policy)
    install(vm)
    return vm


def run_source(text, filename="<stdin>", safe=False, out=None, inp=None,
               echo_top=False, policy=None):
    """يترجم وينفّذ نص مصدر كامل."""
    code = compile_source(text, filename, echo_top)
    vm = make_vm(safe, out, inp, policy=policy)
    vm.run_unit(code)
    return vm


def run_unit(code, vm=None, safe=False, out=None, inp=None, policy=None):
    """ينفّذ CodeUnit جاهز."""
    vm = vm or make_vm(safe, out, inp, policy=policy)
    vm.run_unit(code)
    return vm


def compile_to_letters(text, filename="<stdin>"):
    """يترجم نص المصدر إلى نص الحروف (البرنامج المُترجم)."""
    return unit_to_letters(compile_source(text, filename))


def load_letters(text):
    """يحوّل نص الحروف إلى CodeUnit قابل للتنفيذ."""
    return letters_to_unit(text)