"""قياس أداء Disarray مقابل Python — بثلاثة مسارات:

  * Native : backend C (مُصرَّف + gcc)  ← ده مسار الإنتاج
  * VM     : مفسّر bytecode داخل بايثون  ← للتجربة والتطوير
  * Python : CPython كمرجع

الهدف من القياس: نعرف فين إحنا بالظبط قدام CPython.
"""

import io
import os
import shutil
import subprocess
import sys
import tempfile
import time

from .runtime import compile_source, make_vm

CRT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "crt")

# (الاسم, كود Disarray, كود Python مكافئ)
BENCHMARKS = [
    (
        "جمع حلقة",
        """
let total = 0
let i = 0
while i < 2000000 {
  total = total + i
  i = i + 1
}
""",
        """
total = 0
i = 0
while i < 2000000:
    total = total + i
    i = i + 1
""",
    ),
    (
        "فيبوناتشي متكرر (fib 24)",
        """
fn fib(n) {
  if n < 2 { return n }
  return fib(n - 1) + fib(n - 2)
}
let r = fib(24)
""",
        """
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)
r = fib(24)
""",
    ),
    (
        "بناء قائمة (100k)",
        """
let a = []
let i = 0
while i < 100000 {
  append(a, i)
  i = i + 1
}
""",
        """
a = []
i = 0
while i < 100000:
    a.append(i)
    i = i + 1
""",
    ),
    (
        "معالجة نصوص (20k)",
        """
let s = "hello world foo bar baz "
let out = ""
let i = 0
while i < 20000 {
  out += upper(s)
  i = i + 1
}
""",
        """
def bench():
    s = "hello world foo bar baz "
    out = ""
    i = 0
    while i < 20000:
        out += s.upper()
        i += 1
bench()
""",
    ),
]


def _time_vm(src, repeats):
    best = float("inf")
    for _ in range(repeats):
        out = io.StringIO()
        vm = make_vm(safe=True, out=out, inp=io.StringIO(""))
        code = compile_source(src, "bench.dis")
        t0 = time.perf_counter()
        vm.run_unit(code)
        best = min(best, time.perf_counter() - t0)
    return best


def _time_python(src, repeats):
    """قياس تشغيل CPython كعملية مستقلة، بما يشمل startup/compile."""
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        result = subprocess.run(
            [sys.executable, "-S", "-c", src],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        elapsed = time.perf_counter() - t0
        if result.returncode != 0:
            raise RuntimeError(f"فشل برنامج Python في benchmark: {result.stderr}")
        best = min(best, elapsed)
    return best


def _build_native(src, name, workdir):
    """يبني البرنامج أصليًا ويحرج زمن تنفيذه (أو None)."""
    from .cbackend import generate_c
    from .frontend_v4 import parse_to_ir
    from .ir import to_legacy_ast

    cc = shutil.which(os.environ.get("CC", "cc"))
    if not cc:
        return None
    tree = to_legacy_ast(parse_to_ir(src, "bench.dis"))
    c_code = generate_c(tree, "bench.dis")
    c_path = os.path.join(workdir, f"{name}.c")
    exe = os.path.join(workdir, f"{name}.bin")
    with open(c_path, "w", encoding="utf-8") as f:
        f.write(c_code)
    cmd = [cc, "-O2", "-o", exe, c_path,
           os.path.join(CRT, "disarray_rt.c"),
           os.path.join(CRT, "disarray_rt_builtins.c"),
           os.path.join(CRT, "disarray_rt_io.c"),
           "-I", CRT, "-lm"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return None
    return exe


def _time_native(exe, repeats):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        result = subprocess.run([exe], capture_output=True, text=True)
        elapsed = time.perf_counter() - t0
        if result.returncode != 0:
            raise RuntimeError(f"فشل البرنامج الأصلي في benchmark: {result.stderr}")
        best = min(best, elapsed)
    return best


def _selected_benchmarks(quick):
    if not quick:
        return BENCHMARKS
    selected = []
    for idx, (name, dsrc, psrc) in enumerate(BENCHMARKS):
        if idx == 0:
            dsrc, psrc = dsrc.replace("2000000", "100000"), psrc.replace("2000000", "100000")
        elif idx == 1:
            dsrc, psrc = dsrc.replace("fib(24)", "fib(20)"), psrc.replace("fib(24)", "fib(20)")
        elif idx == 2:
            dsrc, psrc = dsrc.replace("100000", "5000"), psrc.replace("100000", "5000")
        elif idx == 3:
            dsrc, psrc = dsrc.replace("20000", "1000"), psrc.replace("20000", "1000")
        selected.append((name + " (quick)", dsrc, psrc))
    return selected


def run_benchmarks(quick=False, repeats=None, stream=None):
    """يشغّل مقارنة end-to-end؛ البناء مستبعد، وبدء العملية محسوب للطرفين."""
    out = stream or io.StringIO()
    if repeats is None:
        repeats = 1 if quick else 3

    workdir = tempfile.mkdtemp(prefix="disarray-bench-")
    try:
        print("⏱  قياس الأداء: Disarray (Native / VM) مقابل Python", file=out)
        print("ℹ️  Native وPython: زمن تشغيل عملية مستقلة، يشمل startup؛ Python يعمل بـ -S، ووقت بناء C مستبعد.", file=out)
        print("ℹ️  VM: زمن التنفيذ داخل العملية، بعد التحليل والترجمة.", file=out)
        if quick:
            print("ℹ️  وضع quick يستخدم أحجامًا مصغّرة ولا يصلح لإعلان تفوق تنافسي.", file=out)
        header = f"{'الاختبار':<28} {'Native':>10} {'Python':>10} {'VM':>10} {'Py/Native':>10}"
        print(header, file=out)
        print("─" * 80, file=out)

        tot = {"native": 0.0, "python": 0.0, "vm": 0.0}
        for idx, (name, dsrc, psrc) in enumerate(_selected_benchmarks(quick)):
            exe = _build_native(dsrc, f"b{idx}", workdir)
            tn = _time_native(exe, repeats) if exe else None
            tp = _time_python(psrc, repeats)
            tv = _time_vm(dsrc, 1)
            if tn is not None:
                tot["native"] += tn
            tot["python"] += tp
            tot["vm"] += tv
            n_txt = f"{tn * 1000:>8.1f}ms" if tn is not None else f"{'—':>10}"
            ratio = f"{tp / tn:>9.2f}×" if tn is not None and tn > 0 else f"{'—':>10}"
            print(f"{name:<28} {n_txt} {tp * 1000:>8.1f}ms {tv * 1000:>8.1f}ms {ratio}",
                  file=out)

        print("─" * 80, file=out)
        print(f"{'الإجمالي':<28} {tot['native'] * 1000:>8.1f}ms "
              f"{tot['python'] * 1000:>8.1f}ms {tot['vm'] * 1000:>8.1f}ms "
              f"{(tot['python'] / tot['native'] if tot['native'] else 0):>9.2f}×", file=out)
        if tot["native"] and tot["native"] <= tot["python"]:
            print(f"✅ Native كان أسرع في هذه المجموعة ({tot['python'] / tot['native']:.2f}×).", file=out)
        else:
            print("⚠️  Native لم يتفوق في هذه المجموعة.", file=out)
        print("ℹ️  النتيجة مؤشر محلي وليست إثباتًا عامًا للتفوق على Python.", file=out)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    if stream is None:
        print(out.getvalue())
    return 0
