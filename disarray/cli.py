"""أداة سطر الأوامر لـ Disarray.

    disarray run prog.dis          تشغيل ملف مصدر
    disarray compile prog.dis      ترجمة إلى ملف حروف (.disb)
    disarray runb prog.disb        تشغيل ملف حروف مُترجم
    disarray repl                  بيئة تفاعلية
    disarray check prog.dis        فحص بدون تشغيل
    disarray install <path>        تثبيت حزمة محلية
    disarray list                  عرض الحزم المثبتة
    disarray uninstall <name>      حذف حزمة
    disarray show <name>           تفاصيل حزمة
    disarray bench                 مقارنة أداء مع Python
    disarray version
"""

import argparse
import os
import sys

from . import __version__
from .builtins import builtin_names
from .errors import DisarrayError
from .lint import lint
from .runtime import (compile_source, compile_to_letters, load_letters,
                      make_vm, run_source)
from .cbackend import generate_c, generate_modules


BANNER = r"""
   ___  _                        _
  |   \(_)_ __   __ _ _ __  ___ | |__  ___
  | |\/| | '_ \ / _` | '_ \/ _ \| '_ \/ _ \
  | |  | | | | | (_| | | | | (_) | | |  __/
  |_|  |_|_| |_|\__, |_| |_|\___/|_| |_|
                |___/
  Disarray Language v%s — لغة مُصرَّفة، programs as letters
"""


def _read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _policy_from_args(args):
    from .policy import SecurityPolicy
    hosts = getattr(args, "allow_host", None) or []
    writes = getattr(args, "allow_write", None) or []
    return SecurityPolicy.from_args(
        safe=getattr(args, "safe", False),
        policy=getattr(args, "policy", None),
        allow_hosts=hosts,
        allow_write=writes,
        audit=getattr(args, "audit", False),
    )


def cmd_run(args):
    text = _read(args.file)
    policy = _policy_from_args(args)
    vm = run_source(text, args.file, safe=args.safe, policy=policy)
    if policy.audit_enabled and policy.audit:
        print("--- audit ---", file=sys.stderr)
        for line in policy.audit:
            print(line, file=sys.stderr)
    return 0


def cmd_run_mir(args):
    """Build and execute the v4 MIR reference implementation."""
    from .frontend_v4 import parse_to_ir
    from .mir import lower_to_mir
    from .mir_runtime import execute_mir
    try:
        module = lower_to_mir(parse_to_ir(_read(args.file), args.file))
        policy = _policy_from_args(args)
        execute_mir(module, out=sys.stdout, inp=sys.stdin, policy=policy,
                    max_steps=args.max_steps)
        if policy.audit_enabled and policy.audit:
            print("--- audit ---", file=sys.stderr)
            for line in policy.audit:
                print(line, file=sys.stderr)
        return 0
    except (DisarrayError, OSError) as error:
        print(f"خطأ: {error}", file=sys.stderr)
        return 1


def cmd_trace(args):
    """يشغّل البرنامج خطوة بخطوة ويطبع حالة المكدس."""
    text = _read(args.file)
    code = compile_source(text, args.file)
    vm = make_vm(safe=args.safe, policy=_policy_from_args(args))
    vm.trace = True
    try:
        vm.run_unit(code)
    except DisarrayError as e:
        print(f"\nخطأ: {e}", file=sys.stderr)
        return 1
    return 0


def cmd_compile(args):
    text = _read(args.file)
    letters = compile_to_letters(text, args.file)
    out = args.output
    if out is None:
        base = os.path.splitext(args.file)[0]
        out = base + ".disb"
    with open(out, "w", encoding="utf-8") as f:
        f.write(letters)
    src_bytes = len(text.encode("utf-8"))
    out_bytes = len(letters.encode("utf-8"))
    print(f"✅ كُتب {out}")
    print(f"   المصدر: {src_bytes} بايت | الحروف: {out_bytes} بايت "
          f"({out_bytes / max(1, src_bytes):.2f}×)")
    return 0


def cmd_runb(args):
    letters = _read(args.file)
    code = load_letters(letters)
    vm = make_vm(safe=args.safe, policy=_policy_from_args(args))
    vm.run_unit(code)
    return 0


def cmd_build(args):
    """يترجم البرنامج لـ C أصلي ويبنيه بـ gcc."""
    import shutil
    import subprocess
    import tempfile
    from .lexer import tokenize
    from .parser import Parser

    if not shutil.which(args.cc):
        print(f"خطأ: مش لاقي مترجم C ({args.cc}). "
              f"ثبّت gcc/clang أو استخدم --emit-c.", file=sys.stderr)
        return 1

    from .modules import load_modules
    modules = load_modules(args.file)
    c_code = generate_modules(modules, args.file)

    crt = os.path.join(os.path.dirname(os.path.abspath(__file__)), "crt")
    tmp = tempfile.mkdtemp(prefix="disarray-build-")
    c_path = os.path.join(tmp, "prog.c")
    with open(c_path, "w", encoding="utf-8") as f:
        f.write(c_code)
    if args.emit_c:
        out = args.emit_c
        shutil.copy(c_path, out)
        print(f"✅ كُتبت الشيفرة C في {out}")
        return 0

    exe = args.output or os.path.splitext(args.file)[0]
    cmd = [args.cc, "-O2", "-o", exe, c_path,
           os.path.join(crt, "disarray_rt.c"),
           os.path.join(crt, "disarray_rt_builtins.c"),
           os.path.join(crt, "disarray_rt_io.c"),
           "-I", crt, "-lm"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("❌ فشل البناء:", file=sys.stderr)
        print(res.stderr, file=sys.stderr)
        return 1
    print(f"✅ بُني البرنامج الأصلي: {exe}")
    print(f"   الحجم: {os.path.getsize(exe)} بايت | "
          f"الشيفرة C: {len(c_code)} بايت")
    return 0


def cmd_build_js(args):
    """يترجم البرنامج لـ JavaScript (للمتصفح أو Node)."""
    from .modules import load_modules
    from .jsbackend import generate_js

    modules = load_modules(args.file)
    js = generate_js(modules, args.file)
    out = args.output or os.path.splitext(args.file)[0] + ".js"
    with open(out, "w", encoding="utf-8") as f:
        f.write(js)
    print(f"✅ كُتب {out} ({len(js.encode('utf-8'))} بايت)")
    if args.run:
        import subprocess
        res = subprocess.run(["node", out], capture_output=True, text=True)
        sys.stdout.write(res.stdout)
        if res.returncode != 0:
            sys.stderr.write(res.stderr)
            return res.returncode
    return 0


def cmd_fmt(args):
    """ينسّق ملف كود (أو يطبع تحذير لو مش منسّق)."""
    from .formatter import format_source
    text = _read(args.file)
    try:
        formatted = format_source(text, args.file)
    except DisarrayError as e:
        print(f"خطأ: {e}", file=sys.stderr)
        return 1
    if args.check:
        if formatted != text:
            print(f"⚠️  {args.file}: مش منسّق — شغّل: disarray fmt {args.file}")
            return 1
        print(f"✅ {args.file}: منسّق")
        return 0
    if formatted == text:
        print(f"✅ {args.file}: كان منسّق خلاص")
        return 0
    out = args.output or args.file
    with open(out, "w", encoding="utf-8") as f:
        f.write(formatted)
    print(f"✅ اتنسّق {out}")
    return 0


def cmd_check(args):
    text = _read(args.file)
    warnings = lint(text, args.file)
    if not warnings:
        print(f"✅ {args.file}: سليم، مفيش تحذيرات")
        return 0
    for w in warnings:
        loc = f"{args.file}:{w.line}" if w.line else args.file
        print(f"⚠️  {loc}: {w.message}")
    return 1



def cmd_ir(args):
    """اعرض التمثيل الوسيط المنظم (HIR) الخاص بـ Disarray v4."""
    import json
    from .frontend_v4 import parse_to_ir
    module = parse_to_ir(_read(args.file), args.file)
    rendered = json.dumps(module.to_dict(), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(rendered)
        print(f"✅ كُتب v4 HIR في {args.output}")
    else:
        sys.stdout.write(rendered)
    return 0



def cmd_mir(args):
    """اعرض MIR/CFG، مع تحويل SSA افتراضيًا."""
    import json
    from .frontend_v4 import parse_to_ir
    from .mir import lower_to_mir, cfg_statistics
    module = lower_to_mir(parse_to_ir(_read(args.file), args.file), to_ssa=not args.no_ssa)
    payload = module.to_dict()
    payload["statistics"] = {fn.name: cfg_statistics(fn) for fn in module.functions}
    rendered = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(rendered)
        print(f"✅ كُتب MIR v{module.version} في {args.output}")
    else:
        sys.stdout.write(rendered)
    return 0

def cmd_roots(args):
    """Generate conservative GC root maps from MIR SSA liveness."""
    from .frontend_v4 import parse_to_ir
    from .mir import lower_to_mir
    from .rootmaps import build_root_maps
    import json

    module = lower_to_mir(parse_to_ir(_read(args.file), args.file), to_ssa=True)
    plan = build_root_maps(module)
    if args.emit_c:
        rendered = plan.to_c(symbol_prefix=args.symbol_prefix)
        with open(args.emit_c, "w", encoding="utf-8") as handle:
            handle.write(rendered)
        print(f"✅ كُتبت Root Maps بصيغة C في {args.emit_c}")
        return 0
    rendered = plan.to_json()
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(rendered)
        print(f"✅ كُتبت Root Maps في {args.output}")
    else:
        sys.stdout.write(rendered)
    return 0


def cmd_analyze(args):
    """تحليل أنواع محافظ؛ لا يغيّر طريقة تشغيل برامج v3."""
    import json
    from .frontend_v4 import analyze_source
    module, result = analyze_source(_read(args.file), args.file)
    if args.json:
        payload = {
            "module": module.name,
            "errors": len(result.errors),
            "warnings": len(result.warnings),
            "inferred_types": result.inferred_types,
            "function_signatures": result.function_signatures,
            "diagnostics": [d.to_dict() for d in result.diagnostics],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for diagnostic in result.diagnostics:
            location = f"{diagnostic.file}:{diagnostic.line}" if diagnostic.line else diagnostic.file
            level = "خطأ" if diagnostic.severity == "error" else "تحذير"
            print(f"{location}: {level} {diagnostic.code}: {diagnostic.message}")
        print(f"\nنتيجة تحليل v4: {len(result.errors)} أخطاء، {len(result.warnings)} تحذيرات")
        if result.inferred_types:
            print("الأنواع المستنتجة:")
            for name, typ in sorted(result.inferred_types.items()):
                print(f"  {name}: {typ}")
        for name, signature in sorted(result.function_signatures.items()):
            params = ", ".join(f"{param}: {typ}" for param, typ in signature.get("params", ()))
            generics = "<" + ", ".join(signature.get("generics", ())) + ">" if signature.get("generics") else ""
            print(f"  fn {name}{generics}({params}) -> {signature.get('return', 'any')}")
    return 1 if result.errors else 0


def cmd_repl(args):
    vm = make_vm(safe=args.safe, policy=_policy_from_args(args))
    print(BANNER % __version__)
    print("اكتب كود Disarray، أو :quit للخروج")
    buffer = []
    while True:
        prompt = "... " if buffer else "disarray> "
        try:
            line = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not buffer and line.strip() in (":q", ":quit", "exit"):
            break
        buffer.append(line)
        src = "\n".join(buffer)
        try:
            code = compile_source(src, "<repl>", echo_top=True)
        except DisarrayError as e:
            if e.kind == "SyntaxError":
                # على الأرجح الجملة لسه ناقصة: نكمّل
                if _incomplete(src):
                    continue
            print(f"خطأ: {e}", file=sys.stderr)
            buffer = []
            continue
        buffer = []
        try:
            vm.run_unit(code)
        except DisarrayError as e:
            print(f"خطأ: {e}", file=sys.stderr)
            continue
        if vm.last_result is not None:
            from .values import show
            print(show(vm.last_result))
    return 0


def _incomplete(src):
    depth = 0
    for ch in src:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
    return depth > 0


def cmd_bench(args):
    from .bench import run_benchmarks
    return run_benchmarks(quick=args.quick)


def cmd_version(args):
    print(f"Disarray {__version__}")
    print(f"دوال أصلية: {len(builtin_names())}")
    return 0


def cmd_install(args):
    from .packages import install_from_path
    try:
        pkg = install_from_path(args.path)
    except FileNotFoundError:
        print(f"خطأ: المجلد مش موجود: {args.path}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"خطأ: {e}", file=sys.stderr)
        return 1
    print(f"✅ اتشبّتت {pkg.name}@{pkg.version}")
    print(f"   الدخول: {pkg.main}")
    print(f"   المسار: {pkg.path}")
    return 0


def cmd_uninstall(args):
    from .packages import uninstall
    if uninstall(args.name):
        print(f"✅ اتشالت الحزمة: {args.name}")
        return 0
    print(f"خطأ: الحزمة مش مثبتة: {args.name}", file=sys.stderr)
    return 1


def cmd_list(args):
    from .packages import list_installed
    pkgs = list_installed()
    if not pkgs:
        print("(مفيش حزم مثبتة)")
        return 0
    for p in pkgs:
        desc = f" — {p.description}" if p.description else ""
        print(f"{p.name}@{p.version}{desc}")
    return 0


def cmd_show(args):
    from .packages import get_package
    pkg = get_package(args.name)
    if pkg is None:
        print(f"خطأ: الحزمة مش مثبتة: {args.name}", file=sys.stderr)
        return 1
    print(f"الاسم:     {pkg.name}")
    print(f"الإصدار:   {pkg.version}")
    print(f"الدخول:    {pkg.main}")
    print(f"الوصف:     {pkg.description or '(فارغ)'}")
    print(f"المسار:    {pkg.path}")
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="disarray", description="لغة Disarray")
    p.add_argument("--version", action="version", version=f"Disarray {__version__}")
    sub = p.add_subparsers(dest="cmd")

    def _add_policy_flags(sp):
        sp.add_argument("--safe", action="store_true",
                        help="اختصار لـ --policy safe")
        sp.add_argument("--policy", choices=["full", "safe", "readonly", "strict", "network"],
                        help="مستوى العزل")
        sp.add_argument("--allow-host", action="append", default=[],
                        help="دومين مسموح لـ HTTP (يتكرر)")
        sp.add_argument("--allow-write", action="append", default=[],
                        help="جذر مسموح للكتابة (يتكرر)")
        sp.add_argument("--audit", action="store_true",
                        help="سجّل العمليات الحساسة على stderr")

    r = sub.add_parser("run", help="تشغيل ملف مصدر")
    r.add_argument("file")
    _add_policy_flags(r)
    r.set_defaults(func=cmd_run)

    c = sub.add_parser("compile", help="ترجمة ملف إلى حروف (.disb)")
    c.add_argument("file")
    c.add_argument("-o", "--output")
    c.set_defaults(func=cmd_compile)

    b = sub.add_parser("runb", help="تشغيل ملف حروف مُترجم")
    b.add_argument("file")
    _add_policy_flags(b)
    b.set_defaults(func=cmd_runb)

    fm = sub.add_parser("fmt", help="تنسيق كود الملف")
    fm.add_argument("file")
    fm.add_argument("-o", "--output")
    fm.add_argument("--check", action="store_true", help="افحص بس بدون تعديل")
    fm.set_defaults(func=cmd_fmt)

    tr = sub.add_parser("trace", help="تشغيل مع عرض كل تعليمة (debugger)")
    tr.add_argument("file")
    _add_policy_flags(tr)
    tr.set_defaults(func=cmd_trace)

    k = sub.add_parser("check", help="فحص الملف بدون تشغيل")
    k.add_argument("file")
    k.set_defaults(func=cmd_check)

    v4ir = sub.add_parser("ir", help="عرض v4 HIR بصيغة JSON")
    v4ir.add_argument("file")
    v4ir.add_argument("-o", "--output", help="حفظ التمثيل الوسيط في ملف")
    v4ir.set_defaults(func=cmd_ir)

    v4mir = sub.add_parser("mir", help="بناء MIR وCFG وSSA لبرنامج v4")
    v4mir.add_argument("file")
    v4mir.add_argument("-o", "--output", help="حفظ MIR بصيغة JSON")
    v4mir.add_argument("--no-ssa", action="store_true", help="عرض CFG قبل تحويل SSA")
    v4mir.set_defaults(func=cmd_mir)

    v4roots = sub.add_parser("roots", help="توليد GC Root Maps من liveness في MIR SSA")
    v4roots.add_argument("file")
    v4roots.add_argument("-o", "--output", help="حفظ Root Maps بصيغة JSON")
    v4roots.add_argument("--emit-c", help="إخراج تعريفات DisRootMap بصيغة C")
    v4roots.add_argument("--symbol-prefix", default="disarray")
    v4roots.set_defaults(func=cmd_roots)

    v4run = sub.add_parser("run-mir", help="تشغيل برنامج v4 على MIR Interpreter المرجعي")
    v4run.add_argument("file")
    _add_policy_flags(v4run)
    v4run.set_defaults(policy="safe", func=cmd_run_mir)
    v4run.add_argument("--max-steps", type=int, default=1_000_000,
                       help="أقصى عدد خطوات تنفيذ MIR")

    v4an = sub.add_parser("analyze", help="تحليل الأنواع الساكن لـ v4")
    v4an.add_argument("file")
    v4an.add_argument("--json", action="store_true", help="إخراج النتائج بصيغة JSON")
    v4an.set_defaults(func=cmd_analyze)

    rp = sub.add_parser("repl", help="بيئة تفاعلية")
    _add_policy_flags(rp)
    rp.set_defaults(func=cmd_repl)

    bld = sub.add_parser("build", help="ترجمة البرنامج لـ C أصلي وبناؤه")
    bld.add_argument("file")
    bld.add_argument("-o", "--output")
    bld.add_argument("--cc", default=os.environ.get("CC", "cc"))
    bld.add_argument("--emit-c", help="اكتب شيفرة C فقط بدون بناء")
    bld.set_defaults(func=cmd_build)

    jsb = sub.add_parser("build-js", help="ترجمة البرنامج لـ JavaScript")
    jsb.add_argument("file")
    jsb.add_argument("-o", "--output")
    jsb.add_argument("--run", action="store_true", help="شغّله بـ node بعد الترجمة")
    jsb.set_defaults(func=cmd_build_js)

    bn = sub.add_parser("bench", help="مقارنة أداء مع Python")
    bn.add_argument("--quick", action="store_true")
    bn.set_defaults(func=cmd_bench)

    inst = sub.add_parser("install", help="تثبيت حزمة من مجلد محلي")
    inst.add_argument("path", help="مسار مجلد الحزمة")
    inst.set_defaults(func=cmd_install)

    un = sub.add_parser("uninstall", help="حذف حزمة مثبتة")
    un.add_argument("name")
    un.set_defaults(func=cmd_uninstall)

    ls = sub.add_parser("list", help="عرض الحزم المثبتة")
    ls.set_defaults(func=cmd_list)

    sh = sub.add_parser("show", help="تفاصيل حزمة مثبتة")
    sh.add_argument("name")
    sh.set_defaults(func=cmd_show)

    v = sub.add_parser("version", help="رقم الإصدار")
    v.set_defaults(func=cmd_version)
    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        return args.func(args) or 0
    except DisarrayError as e:
        print(f"خطأ: {e}", file=sys.stderr)
        return 1
    except FileNotFoundError as e:
        print(f"خطأ: مش لاقي الملف: {e.filename}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"خطأ: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n(أُوقف)", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())