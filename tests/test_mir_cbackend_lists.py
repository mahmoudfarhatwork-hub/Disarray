"""Native MIR List construction and indexing tests."""
from pathlib import Path
import shutil
import subprocess
import tempfile

import pytest

from disarray.frontend_v4 import parse_to_ir
from disarray.mir import lower_to_mir
from disarray.mir_cbackend import generate_mir_c, mir_function_symbols
from disarray.mir_runtime import MIRExecutionEngine

ROOT = Path(__file__).resolve().parents[1]


def _module_and_harness(tmp_path, source):
    compiler = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
    if compiler is None:
        pytest.skip("A C11 compiler is required for MIR C backend tests")
    module = lower_to_mir(parse_to_ir(source, "mir_list_test.dis"), to_ssa=True)
    symbols = mir_function_symbols(module)
    (tmp_path / "generated.c").write_text(generate_mir_c(module), encoding="utf-8")
    prototypes = "\n".join(
        f"DisValue {symbol}(DisGC *, const DisValue *, size_t, int *);"
        for symbol in symbols.values()
    )
    prefix = "#include <stdint.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n#include \"disarray_abi.h\"\n#include \"disarray_objects.h\"\n"
    prefix += prototypes + "\n"
    command = [
        compiler, "-std=c11", "-Wall", "-Wextra", "-Werror", "-pedantic",
        "-I", str(ROOT / "disarray" / "crt"), str(tmp_path / "harness.c"),
        str(tmp_path / "generated.c"), str(ROOT / "disarray" / "crt" / "disarray_abi.c"),
        str(ROOT / "disarray" / "crt" / "disarray_objects.c"), "-lm", "-o", str(tmp_path / "native_test"),
    ]
    return module, symbols, prefix, command


def _reference(module, name, args):
    engine = MIRExecutionEngine()
    engine.functions = {fn.name: fn for fn in module.functions}
    return engine._invoke(engine.functions[name], tuple(args), {})


def test_native_mir_list_construction_get_set_and_gc_roots(tmp_path=None):
    if tmp_path is None:
        with tempfile.TemporaryDirectory(prefix="disarray-mir-list-") as temp:
            return test_native_mir_list_construction_get_set_and_gc_roots(Path(temp))
    tmp_path = Path(tmp_path)
    source = """
fn make(text) { return [10, text, 30] }
fn at(items, index) { return items[index] }
fn put(items, index, value) { items[index] = value return items[index] }
"""
    module, symbols, prefix, command = _module_and_harness(tmp_path, source)
    body = f\''' 
    DisGC *gc = dis_gc_create();
    if (!gc) return 1;
    DisValue roots[3] = {{ dis_value_null(), dis_value_null(), dis_value_null() }};
    DisRootFrame caller = DIS_ROOT_FRAME_INIT;
    if (dis_gc_root_push(gc, &caller, roots, 3u, NULL) != DIS_GC_OK) return 2;
    DisObject *text = dis_string_new(gc, "rooted", 6u);
    if (!text) return 3;
    roots[0] = dis_value_object(text);
    if (dis_gc_set_auto_threshold(gc, 1u) != DIS_GC_OK) return 4;
    DisValue args[3]; int status = 0, ok = 0;
    args[0] = roots[0];
    roots[1] = {symbols['make']}(gc, args, 1u, &status);
    if (status || dis_value_tag(roots[1]) != DIS_VALUE_OBJECT ||
        dis_object_type(dis_value_as_object(roots[1])) != DIS_OBJ_LIST) return 5;
    size_t length = 0u;
    if (!dis_list_length(gc, dis_value_as_object(roots[1]), &length) || length != 3u) return 6;
    args[0] = roots[1]; args[1] = dis_value_int(-2);
    roots[2] = {symbols['at']}(gc, args, 2u, &status);
    DisStringView view;
    if (status || !dis_string_view(gc, dis_value_as_object(roots[2]), &view) ||
        view.length != 6u || memcmp(view.data, "rooted", 6u) != 0) return 7;
    if (!dis_gc_is_alive(gc, text) || dis_gc_get_auto_collections(gc) == 0u) return 8;
    args[0] = roots[1]; args[1] = dis_value_int(-1); args[2] = dis_value_int(99);
    roots[2] = {symbols['put']}(gc, args, 3u, &status);
    if (status || dis_value_as_int(roots[2], &ok) != 99 || !ok) return 9;
    args[0] = roots[1]; args[1] = dis_value_bool(1);
    (void){symbols['at']}(gc, args, 2u, &status);
    if (status != 22) return 10;
    status = 0; args[1] = dis_value_int(9);
    (void){symbols['at']}(gc, args, 2u, &status);
    if (status != 33) return 11;
    if (dis_gc_root_pop(gc, &caller) != DIS_GC_OK) return 12;
    dis_gc_destroy(gc);
    puts("native-mir-list: ok"); return 0;
    \'''
    (tmp_path / "harness.c").write_text(prefix + "int main(void) {\n" + body + "\n}\n", encoding="utf-8")
    built = subprocess.run(command, capture_output=True, text=True, check=False)
    assert built.returncode == 0, built.stderr
    ran = subprocess.run([str(tmp_path / "native_test")], capture_output=True, text=True, check=False)
    assert ran.returncode == 0, ran.stderr
    assert ran.stdout == "native-mir-list: ok\n"

    assert _reference(module, "make", ["rooted"]) == [10, "rooted", 30]
    assert _reference(module, "at", [[10, "rooted", 30], -2]) == "rooted"
    assert _reference(module, "put", [[10, "rooted", 30], -1, 99]) == 99
