"""Experimental MIR-to-C backend for a conservative Phase 5 native slice.

The backend compiles standalone, capture-free SSA functions with scalar
operations and managed UTF-8 string constants. String allocations are preceded
by generated root-map spills. It does not replace the AST C backend and rejects
every unsupported operation rather than silently changing semantics. Calls,
mutable containers, globals, exceptions and module entry remain unsupported.
"""
from __future__ import annotations

import math
import re
from typing import Any

from .mir import MIRFunction, MIRModule, reachable_blocks, verify_mir
from .rootmaps import FunctionRootPlan, RootMapError, RootMapPlan, build_root_maps


class MIRCBackendError(ValueError):
    """The requested MIR function is outside the supported native subset."""


def _ident(value: str) -> str:
    result = re.sub(r"[^A-Za-z0-9_]", "_", value)
    if not result or result[0].isdigit():
        result = "_" + result
    return result


def mir_function_symbols(module: MIRModule) -> dict[str, str]:
    """Return native C symbols for non-entry functions in module order."""
    return {
        function.name: f"dis_mir_fn_{index}_{_ident(function.name)}"
        for index, function in enumerate(module.functions)
        if not function.is_main
    }


def _unsupported(function: MIRFunction, block: str, what: str) -> MIRCBackendError:
    return MIRCBackendError(
        f"MIR C backend: {function.name} / {block}: unsupported {what}"
    )


def _const_expr(value: Any, function: MIRFunction, block: str) -> str:
    if value is None:
        return "dis_value_null()"
    if type(value) is bool:
        return f"dis_value_bool({1 if value else 0})"
    if type(value) is int:
        if not -(1 << 63) <= value < (1 << 63):
            raise _unsupported(function, block, "integer constant outside signed 64-bit ABI range")
        if value == -(1 << 63):
            return "dis_value_int(INT64_MIN)"
        return f"dis_value_int(INT64_C({value}))"
    if type(value) is float:
        if not math.isfinite(value):
            raise _unsupported(function, block, "non-finite float constant")
        literal = repr(value)
        if "." not in literal and "e" not in literal.lower():
            literal += ".0"
        return f"dis_value_float({literal})"
    raise _unsupported(function, block, f"constant type {type(value).__name__}")


def _c_utf8_literal(value: str) -> str:
    """Encode UTF-8 bytes with fixed-width octal escapes for C11 literals."""
    encoded = value.encode("utf-8")
    return '"' + "".join(f"\\{byte:03o}" for byte in encoded) + '"'


def _all_result_names(function: MIRFunction) -> set[str]:
    names = set()
    for block in function.blocks:
        for instruction in block.instructions:
            if instruction.result is not None:
                names.add(instruction.result)
    return names


def _validate_function(function: MIRFunction) -> None:
    if function.is_main:
        raise MIRCBackendError("MIR C backend: module entry function is not emitted in this slice")
    if function.captures:
        raise _unsupported(function, function.entry, "captured closure")
    if not function.ssa:
        raise _unsupported(function, function.entry, "non-SSA function")
    for block in function.blocks:
        if block.exception_target is not None:
            raise _unsupported(function, block.id, "exception edge")
        for instruction in block.instructions:
            op = instruction.op
            if op not in {"const", "copy", "binary", "unary", "logical_not", "phi", "value_phi", "discard", "make_list", "get_index", "set_index", "slice"}:
                raise _unsupported(function, block.id, f"instruction {op}")
            if op == "const":
                if len(instruction.args) != 2:
                    raise _unsupported(function, block.id, "malformed const operands")
                literal, literal_kind = instruction.args
                if literal_kind == "str":
                    if not isinstance(literal, str):
                        raise _unsupported(function, block.id, "malformed string constant")
                else:
                    _const_expr(literal, function, block.id)
            elif op == "copy":
                if len(instruction.args) != 1:
                    raise _unsupported(function, block.id, "malformed copy operands")
            elif op == "logical_not":
                if len(instruction.args) != 1:
                    raise _unsupported(function, block.id, "malformed logical-not operands")
            elif op == "discard":
                if len(instruction.args) != 1:
                    raise _unsupported(function, block.id, "malformed discard operands")
            elif op == "make_list":
                if not isinstance(instruction.args, tuple):
                    raise _unsupported(function, block.id, "malformed make-list operands")
            elif op in {"get_index", "set_index"}:
                expected = 2 if op == "get_index" else 3
                if len(instruction.args) != expected:
                    raise _unsupported(function, block.id, f"malformed {op.replace('_', '-')} operands")
            elif op == "slice":
                if len(instruction.args) != 3:
                    raise _unsupported(function, block.id, "malformed slice operands")
            elif op == "binary":
                if len(instruction.args) != 3 or instruction.args[0] not in {
                    "+", "-", "*", "/", "%", "**", "==", "!=", "<", "<=", ">", ">="
                }:
                    raise _unsupported(function, block.id, "binary operator")
            elif op == "unary":
                if len(instruction.args) < 2 or instruction.args[0] != "-":
                    raise _unsupported(function, block.id, "unary operator")
            elif op in {"phi", "value_phi"}:
                if not isinstance(instruction.args, tuple) or any(
                    not isinstance(pair, tuple) or len(pair) != 2 or not isinstance(pair[0], str)
                    for pair in instruction.args
                ):
                    raise _unsupported(function, block.id, "malformed phi")
        term = block.terminator
        if term.op not in {"jump", "branch", "return", "unreachable", "trap"}:
            raise _unsupported(function, block.id, f"terminator {term.op}")
        if term.op == "jump" and (len(term.targets) != 1 or term.args):
            raise _unsupported(function, block.id, "malformed jump terminator")
        if term.op == "branch" and (len(term.targets) != 2 or len(term.args) != 1):
            raise _unsupported(function, block.id, "malformed branch terminator")


def _value_ref(value: Any, function: MIRFunction, block: str, args: dict[str, str]) -> str:
    if value is None:
        return "dis_value_null()"
    if isinstance(value, str) and value.startswith("%"):
        if value in args:
            return args[value]
        if value.startswith("%global:") or value.startswith("%capture:"):
            raise _unsupported(function, block, f"non-local value {value}")
        raise _unsupported(function, block, f"unresolved SSA value {value}")
    raise _unsupported(function, block, f"non-SSA operand {value!r}")


def _generate_function(
    function: MIRFunction,
    symbol: str,
    root_function_index: int,
    root_plan: FunctionRootPlan,
) -> str:
    _validate_function(function)
    result_names = _all_result_names(function)
    value_map = {name: _ident(name) for name in result_names}
    arg_map = {f"%arg:{name}": f"_p_arg_{index}" for index, name in enumerate(function.params)}
    value_map.update(arg_map)
    live_blocks = [block for block in function.blocks if block.id in reachable_blocks(function)]
    block_ids = {block.id: index for index, block in enumerate(live_blocks)}
    if function.entry not in block_ids:
        raise MIRCBackendError(f"MIR C backend: {function.name}: missing entry block")

    root_symbol = f"disarray_fn{root_function_index}"
    instruction_points: dict[tuple[str, int], tuple[int, Any]] = {}
    terminator_points: dict[str, tuple[int, Any]] = {}
    for point_index, point in enumerate(root_plan.safepoints):
        if point.position == "instruction" and point.instruction_index is not None:
            instruction_points[(point.block, point.instruction_index)] = (point_index, point)
        elif point.position == "terminator":
            terminator_points[point.block] = (point_index, point)

    lines = [
        f"DisValue {symbol}(DisGC *gc, const DisValue *args, size_t argc, int *status) {{",
        "    int _local_status = 0; if (!status) status = &_local_status;",
        "    *status = 0;",
        f"    if (argc != {len(function.params)}u || (argc && !args)) {{ *status = 10; return dis_value_null(); }}",
    ]
    declared = set()
    for variable in value_map.values():
        if variable not in declared:
            lines.append(f"    DisValue {variable} = dis_value_null();")
            declared.add(variable)
    # MIR may contain dead SSA definitions; keep strict C11/-Werror builds
    # warning-free even when a generated value is assigned but never consumed.
    for variable in sorted(declared):
        lines.append(f"    (void){variable};")
    for index, _ in enumerate(function.params):
        lines.append(f"    if (dis_value_tag(args[{index}]) == (DisValueTag)UINT32_MAX || (dis_value_tag(args[{index}]) == DIS_VALUE_OBJECT && args[{index}].payload == 0u)) {{ *status = 27; return dis_value_null(); }}")
        lines.append(f"    _p_arg_{index} = args[{index}];")
    lines += [
        "    DisValue _return_value = dis_value_null();",
        "    DisRootFrame _root_frame = DIS_ROOT_FRAME_INIT;",
        f"    {root_symbol}_frame _root_storage;",
        "    int _root_active = 0;",
        "    if (gc) {",
        f"        DisGCStatus _root_push_status = {root_symbol}_push(gc, &_root_frame, &_root_storage);",
        "        if (_root_push_status != DIS_GC_OK) { *status = DIS_MIR_STATUS_ROOT_PUSH; return dis_value_null(); }",
        "        _root_active = 1;",
        "    }",
        "    int _pred = -1;",
        f"    goto _bb_{block_ids[function.entry]};",
    ]

    lines.append("    (void)_pred;")
    for block in live_blocks:
        bidx = block_ids[block.id]
        lines.append(f"_bb_{bidx}: ;")
        phi_insts = [i for i in block.instructions if i.op in ("phi", "value_phi")]
        if phi_insts:
            phi_temps = []
            for pidx, inst in enumerate(phi_insts):
                temp = f"_phi_{bidx}_{pidx}"
                phi_temps.append((inst, temp))
                lines.append(f"    DisValue {temp} = dis_value_null();")
                lines.append("    switch (_pred) {")
                for pred, incoming in inst.args:
                    if pred not in block_ids:
                        continue  # an unreachable predecessor cannot enter this block
                    expr = _value_ref(incoming, function, block.id, value_map)
                    lines.append(f"        case {block_ids[pred]}: {temp} = {expr}; break;")
                lines.append("        default: if (status) *status = 11; return dis_value_null();")
                lines.append("    }")
            for inst, temp in phi_temps:
                lines.append(f"    {value_map[inst.result]} = {temp};")

        for inst_index, inst in enumerate(block.instructions):
            if inst.op in ("phi", "value_phi"):
                continue
            point_entry = instruction_points.get((block.id, inst_index))
            if point_entry is not None:
                point_index, point = point_entry
                spill_args = []
                for value in point.live_values:
                    if value not in value_map:
                        raise _unsupported(function, block.id, f"root-map value {value}")
                    spill_args.append(value_map[value])
                call_args = ["gc", "&_root_frame", "&_root_storage", *spill_args]
                lines.append("    if (_root_active) {")
                lines.append(
                    f"        DisGCStatus _root_map_status = {root_symbol}_spill_sp{point_index}("
                    + ", ".join(call_args) + ");"
                )
                lines.append(
                    "        if (_root_map_status != DIS_GC_OK) { *status = DIS_MIR_STATUS_ROOT_MAP; goto _dis_mir_cleanup; }"
                )
                lines.append("    }")
            op, a = inst.op, inst.args
            result = value_map.get(inst.result) if inst.result is not None else None
            if op == "const":
                literal = a[0] if a else None
                literal_kind = a[1] if len(a) > 1 else None
                if literal_kind == "str":
                    if not isinstance(literal, str):
                        raise _unsupported(function, block.id, "malformed string constant")
                    literal_name = f"_mir_string_{bidx}_{inst_index}"
                    lines.append(f"    static const char {literal_name}[] = {_c_utf8_literal(literal)};")
                    lines.append(
                        f"    {result} = dis_mir_string(gc, {literal_name}, "
                        f"sizeof({literal_name}) - 1u, status);"
                    )
                    lines.append("    if (*status) goto _dis_mir_cleanup;")
                else:
                    expr = _const_expr(literal, function, block.id)
                    lines.append(f"    {result} = {expr};")
            elif op == "copy":
                expr = _value_ref(a[0], function, block.id, value_map)
                lines.append(f"    {result} = {expr};")
            elif op == "binary":
                left = _value_ref(a[1], function, block.id, value_map)
                right = _value_ref(a[2], function, block.id, value_map)
                op_id = {
                    "+": 1, "-": 2, "*": 3, "/": 4, "%": 5, "**": 6,
                    "==": 7, "!=": 8, "<": 9, "<=": 10, ">": 11, ">=": 12,
                }[a[0]]
                lines.append(f"    {result} = dis_mir_binary(gc, {op_id}, {left}, {right}, status);")
                lines.append("    if (*status) goto _dis_mir_cleanup;")
            elif op == "unary":
                operand = _value_ref(a[1], function, block.id, value_map)
                lines.append(f"    {result} = dis_mir_negate({operand}, status);")
                lines.append("    if (*status) goto _dis_mir_cleanup;")
            elif op == "logical_not":
                operand = _value_ref(a[0], function, block.id, value_map)
                lines.append(f"    {result} = dis_value_bool(!dis_mir_truthy({operand}, status));")
                lines.append("    if (*status) goto _dis_mir_cleanup;")
            elif op == "discard":
                operand = _value_ref(a[0], function, block.id, value_map)
                lines.append(f"    (void){operand};")
            elif op == "make_list":
                items = [_value_ref(value, function, block.id, value_map) for value in a]
                if items:
                    item_array = f"_mir_list_items_{bidx}_{inst_index}"
                    lines.append(f"    DisValue {item_array}[{len(items)}] = {{ {', '.join(items)} }};")
                    item_pointer = item_array
                else:
                    item_pointer = "NULL"
                lines.append(f"    {result} = dis_mir_list_new(gc, {item_pointer}, {len(items)}u, status);")
                lines.append("    if (*status) goto _dis_mir_cleanup;")
            elif op == "get_index":
                obj = _value_ref(a[0], function, block.id, value_map)
                index = _value_ref(a[1], function, block.id, value_map)
                lines.append(f"    {result} = dis_mir_get_index(gc, {obj}, {index}, status);")
                lines.append("    if (*status) goto _dis_mir_cleanup;")
            elif op == "set_index":
                obj = _value_ref(a[0], function, block.id, value_map)
                index = _value_ref(a[1], function, block.id, value_map)
                value = _value_ref(a[2], function, block.id, value_map)
                lines.append(f"    dis_mir_list_set_index(gc, {obj}, {index}, {value}, status);")
                lines.append("    if (*status) goto _dis_mir_cleanup;")
            elif op == "slice":
                obj = _value_ref(a[0], function, block.id, value_map)
                start = _value_ref(a[1], function, block.id, value_map)
                end = _value_ref(a[2], function, block.id, value_map)
                lines.append(f"    {result} = dis_mir_string_slice(gc, {obj}, {start}, {end}, status);")
                lines.append("    if (*status) goto _dis_mir_cleanup;")

        term = block.terminator
        term_point = terminator_points.get(block.id)
        if term_point is not None:
            point_index, point = term_point
            spill_args = []
            for value in point.live_values:
                if value not in value_map:
                    raise _unsupported(function, block.id, f"root-map value {value}")
                spill_args.append(value_map[value])
            call_args = ["gc", "&_root_frame", "&_root_storage", *spill_args]
            lines.append("    if (_root_active) {")
            lines.append(
                f"        DisGCStatus _root_map_status = {root_symbol}_spill_sp{point_index}("
                + ", ".join(call_args) + ");"
            )
            lines.append(
                "        if (_root_map_status != DIS_GC_OK) { *status = DIS_MIR_STATUS_ROOT_MAP; goto _dis_mir_cleanup; }"
            )
            lines.append("    }")
        if term.op == "jump":
            target = term.targets[0]
            lines.append(f"    _pred = {bidx}; goto _bb_{block_ids[target]};")
        elif term.op == "branch":
            condition = _value_ref(term.args[0], function, block.id, value_map)
            yes, no = term.targets
            lines.append(f"    int _branch_{bidx} = dis_mir_truthy({condition}, status);")
            lines.append("    if (*status) goto _dis_mir_cleanup;")
            lines.append(f"    if (_branch_{bidx}) {{ _pred = {bidx}; goto _bb_{block_ids[yes]}; }}")
            lines.append(f"    _pred = {bidx}; goto _bb_{block_ids[no]};")
        elif term.op == "return":
            value = _value_ref(term.args[0], function, block.id, value_map) if term.args and term.args[0] is not None else "dis_value_null()"
            lines.append(f"    _return_value = {value}; goto _dis_mir_cleanup;")
        elif term.op == "trap":
            lines.append("    *status = 12; goto _dis_mir_cleanup;")
        else:  # unreachable
            lines.append("    *status = 13; goto _dis_mir_cleanup;")
    lines.extend([
        "_dis_mir_cleanup: ;",
        "    if (_root_active) {",
        f"        DisGCStatus _root_pop_status = {root_symbol}_pop(gc, &_root_frame);",
        "        _root_active = 0;",
        "        if (_root_pop_status != DIS_GC_OK && !*status) *status = DIS_MIR_STATUS_ROOT_POP;",
        "    }",
        "    return *status ? dis_value_null() : _return_value;",
        "}",
    ])
    return "\n".join(lines)


_RUNTIME_HELPERS = r'''#include "disarray_abi.h"
#include "disarray_objects.h"
#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

enum {
    DIS_MIR_STATUS_ROOT_PUSH = 28,
    DIS_MIR_STATUS_ROOT_MAP = 29,
    DIS_MIR_STATUS_ROOT_POP = 30,
    DIS_MIR_STATUS_MANAGED_ALLOCATION = 31
};

static inline DisValue dis_mir_string(DisGC *gc, const char *bytes, size_t length, int *status) {
    if (!gc) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    DisObject *object = dis_string_new(gc, bytes, length);
    if (!object) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    return dis_value_object(object);
}

static inline int dis_mir_string_view(DisGC *gc, DisValue value, DisStringView *view) {
    if (!gc || dis_value_tag(value) != DIS_VALUE_OBJECT) return 0;
    return dis_string_view(gc, dis_value_as_object(value), view);
}

static inline DisValue dis_mir_string_index(DisGC *gc, DisValue text,
                                             DisValue index_value, int *status);

static inline DisValue dis_mir_list_new(DisGC *gc, const DisValue *items,
                                         size_t count, int *status) {
    if (!gc) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    if (count && !items) {
        if (status) *status = 22;
        return dis_value_null();
    }
    DisObject *list = dis_list_new(gc, count);
    if (!list) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    for (size_t i = 0u; i < count; ++i) {
        if (!dis_list_append(gc, list, items[i])) {
            if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
            return dis_value_null();
        }
    }
    return dis_value_object(list);
}

static inline int dis_mir_list_index(DisGC *gc, DisValue list_value,
                                     DisValue index_value, size_t *out_index,
                                     DisObject **out_list, int *status) {
    if (!gc || dis_value_tag(list_value) != DIS_VALUE_OBJECT ||
        dis_object_type(dis_value_as_object(list_value)) != DIS_OBJ_LIST) {
        if (status) *status = 22;
        return 0;
    }
    if (dis_value_tag(index_value) != DIS_VALUE_INT) {
        if (status) *status = 22;
        return 0;
    }
    int ok = 0;
    int64_t index = dis_value_as_int(index_value, &ok);
    size_t length = 0u;
    DisObject *list = dis_value_as_object(list_value);
    if (!ok || !dis_list_length(gc, list, &length) || length > (size_t)INT64_MAX) {
        if (status) *status = 22;
        return 0;
    }
    if (index < 0) index += (int64_t)length;
    if (index < 0 || (uint64_t)index >= (uint64_t)length) {
        if (status) *status = 33;
        return 0;
    }
    *out_index = (size_t)index;
    if (out_list) *out_list = list;
    return 1;
}

static inline DisValue dis_mir_get_index(DisGC *gc, DisValue object,
                                          DisValue index, int *status) {
    if (dis_value_tag(object) == DIS_VALUE_OBJECT &&
        dis_object_type(dis_value_as_object(object)) == DIS_OBJ_STRING)
        return dis_mir_string_index(gc, object, index, status);
    size_t position = 0u;
    DisObject *list = NULL;
    DisValue result = dis_value_null();
    if (!dis_mir_list_index(gc, object, index, &position, &list, status)) return result;
    if (!dis_list_get(gc, list, position, &result)) {
        if (status) *status = 22;
        return dis_value_null();
    }
    return result;
}

static inline void dis_mir_list_set_index(DisGC *gc, DisValue object,
                                           DisValue index, DisValue value,
                                           int *status) {
    size_t position = 0u;
    DisObject *list = NULL;
    if (!dis_mir_list_index(gc, object, index, &position, &list, status)) return;
    if (!dis_list_set(gc, list, position, value)) {
        if (status) *status = 22;
    }
}

static inline DisValue dis_mir_string_concat(DisGC *gc, DisValue left,
                                              DisValue right, int *status) {
    DisStringView a, b;
    if (!gc) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    if (!dis_mir_string_view(gc, left, &a) || !dis_mir_string_view(gc, right, &b)) {
        if (status) *status = 22;
        return dis_value_null();
    }
    if (a.length > SIZE_MAX - b.length) {
        if (status) *status = 32;
        return dis_value_null();
    }
    size_t length = a.length + b.length;
    char *buffer = (char *)malloc(length ? length : 1u);
    if (!buffer) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    if (a.length) memcpy(buffer, a.data, a.length);
    if (b.length) memcpy(buffer + a.length, b.data, b.length);
    DisValue result = dis_mir_string(gc, buffer, length, status);
    free(buffer);
    return result;
}

static inline int dis_mir_string_compare(const DisStringView *a, const DisStringView *b) {
    size_t common = a->length < b->length ? a->length : b->length;
    int order = common ? memcmp(a->data, b->data, common) : 0;
    if (order) return order < 0 ? -1 : 1;
    return a->length < b->length ? -1 : (a->length > b->length ? 1 : 0);
}

static inline DisValue dis_mir_string_repeat(DisGC *gc, DisValue text,
                                              int64_t count, int *status) {
    DisStringView view;
    if (!gc) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    if (!dis_mir_string_view(gc, text, &view)) {
        if (status) *status = 22;
        return dis_value_null();
    }
    if (count > 0 && (uint64_t)count > (uint64_t)SIZE_MAX) {
        if (status) *status = 32;
        return dis_value_null();
    }
    size_t repetitions = count > 0 ? (size_t)count : 0u;
    if (repetitions && view.length > SIZE_MAX / repetitions) {
        if (status) *status = 32;
        return dis_value_null();
    }
    size_t length = view.length * repetitions;
    char *buffer = (char *)malloc(length ? length : 1u);
    if (!buffer) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    for (size_t index = 0; index < repetitions; ++index) {
        if (view.length) memcpy(buffer + index * view.length, view.data, view.length);
    }
    DisValue result = dis_mir_string(gc, buffer, length, status);
    free(buffer);
    return result;
}

/* UTF-8 indexing is defined in Unicode code points, not byte offsets or
 * grapheme clusters. Managed strings have already passed ABI UTF-8 validation,
 * but these helpers still reject malformed sequences defensively. */
static inline int dis_mir_utf8_width(const unsigned char *bytes, size_t length,
                                     size_t offset, size_t *out_width) {
    if (!bytes || !out_width || offset >= length) return 0;
    unsigned char lead = bytes[offset];
    size_t width = lead < 0x80u ? 1u :
                   (lead >= 0xC2u && lead <= 0xDFu) ? 2u :
                   (lead >= 0xE0u && lead <= 0xEFu) ? 3u :
                   (lead >= 0xF0u && lead <= 0xF4u) ? 4u : 0u;
    if (!width || width > length - offset) return 0;
    for (size_t i = 1u; i < width; ++i) {
        if ((bytes[offset + i] & 0xC0u) != 0x80u) return 0;
    }
    if (width == 3u && lead == 0xE0u && bytes[offset + 1u] < 0xA0u) return 0;
    if (width == 3u && lead == 0xEDu && bytes[offset + 1u] >= 0xA0u) return 0;
    if (width == 4u && lead == 0xF0u && bytes[offset + 1u] < 0x90u) return 0;
    if (width == 4u && lead == 0xF4u && bytes[offset + 1u] >= 0x90u) return 0;
    *out_width = width;
    return 1;
}

static inline int dis_mir_utf8_count(const DisStringView *view, size_t *out_count) {
    if (!view || !out_count || (view->length && !view->data)) return 0;
    size_t offset = 0u, count = 0u;
    while (offset < view->length) {
        size_t width = 0u;
        if (!dis_mir_utf8_width((const unsigned char *)view->data,
                                view->length, offset, &width)) return 0;
        offset += width;
        ++count;
    }
    *out_count = count;
    return 1;
}

static inline int dis_mir_utf8_offset(const DisStringView *view, size_t index,
                                      size_t *out_offset) {
    if (!view || !out_offset) return 0;
    size_t offset = 0u, count = 0u;
    while (offset < view->length && count < index) {
        size_t width = 0u;
        if (!dis_mir_utf8_width((const unsigned char *)view->data,
                                view->length, offset, &width)) return 0;
        offset += width;
        ++count;
    }
    if (count != index) return 0;
    *out_offset = offset;
    return 1;
}

static inline DisValue dis_mir_string_index(DisGC *gc, DisValue text,
                                             DisValue index_value, int *status) {
    if (!gc) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    int ok = 0;
    if (dis_value_tag(index_value) != DIS_VALUE_INT) {
        if (status) *status = 22;
        return dis_value_null();
    }
    int64_t index = dis_value_as_int(index_value, &ok);
    DisStringView view;
    size_t count = 0u;
    if (!ok || !dis_mir_string_view(gc, text, &view) ||
        !dis_mir_utf8_count(&view, &count) || count > (size_t)INT64_MAX) {
        if (status) *status = 22;
        return dis_value_null();
    }
    if (index < 0) index += (int64_t)count;
    if (index < 0 || (uint64_t)index >= (uint64_t)count) {
        if (status) *status = 33;
        return dis_value_null();
    }
    size_t begin = 0u, end = 0u;
    if (!dis_mir_utf8_offset(&view, (size_t)index, &begin) ||
        !dis_mir_utf8_offset(&view, (size_t)index + 1u, &end) || end < begin) {
        if (status) *status = 22;
        return dis_value_null();
    }
    size_t length = end - begin;
    char *copy = (char *)malloc(length ? length : 1u);
    if (!copy) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    if (length) memcpy(copy, view.data + begin, length);
    DisValue result = dis_mir_string(gc, copy, length, status);
    free(copy);
    return result;
}

static inline int dis_mir_slice_bound(DisValue value, int64_t fallback,
                                      int64_t *out_value) {
    if (!out_value) return 0;
    DisValueTag tag = dis_value_tag(value);
    if (tag == DIS_VALUE_NULL) {
        *out_value = fallback;
        return 1;
    }
    if (tag == DIS_VALUE_INT) {
        int ok = 0;
        *out_value = dis_value_as_int(value, &ok);
        return ok;
    }
    /* The reference interpreter follows Python slicing, where bool is an
       integer index even though bool is rejected by ordinary string indexing. */
    if (tag == DIS_VALUE_BOOL) {
        int ok = 0;
        *out_value = dis_value_as_bool(value, &ok);
        return ok;
    }
    return 0;
}

static inline int64_t dis_mir_clamp_slice_bound(int64_t value, int64_t length) {
    if (value < 0) value += length;
    if (value < 0) return 0;
    if (value > length) return length;
    return value;
}

static inline DisValue dis_mir_string_slice(DisGC *gc, DisValue text,
                                             DisValue start_value,
                                             DisValue end_value, int *status) {
    if (!gc) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    DisStringView view;
    size_t count = 0u;
    int64_t start = 0, end = 0;
    if (!dis_mir_string_view(gc, text, &view) ||
        !dis_mir_utf8_count(&view, &count) || count > (size_t)INT64_MAX ||
        !dis_mir_slice_bound(start_value, 0, &start) ||
        !dis_mir_slice_bound(end_value, (int64_t)count, &end)) {
        if (status) *status = 22;
        return dis_value_null();
    }
    int64_t length = (int64_t)count;
    start = dis_mir_clamp_slice_bound(start, length);
    end = dis_mir_clamp_slice_bound(end, length);
    if (end < start) end = start;
    size_t byte_start = 0u, byte_end = 0u;
    if (!dis_mir_utf8_offset(&view, (size_t)start, &byte_start) ||
        !dis_mir_utf8_offset(&view, (size_t)end, &byte_end) || byte_end < byte_start) {
        if (status) *status = 22;
        return dis_value_null();
    }
    size_t bytes = byte_end - byte_start;
    char *copy = (char *)malloc(bytes ? bytes : 1u);
    if (!copy) {
        if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
        return dis_value_null();
    }
    if (bytes) memcpy(copy, view.data + byte_start, bytes);
    DisValue result = dis_mir_string(gc, copy, bytes, status);
    free(copy);
    return result;
}

static inline int dis_mir_truthy(DisValue value, int *status) {
    int ok = 0;
    switch (dis_value_tag(value)) {
        case DIS_VALUE_NULL: return 0;
        case DIS_VALUE_BOOL: return dis_value_as_bool(value, &ok) != 0;
        case DIS_VALUE_INT: return dis_value_as_int(value, &ok) != 0;
        case DIS_VALUE_FLOAT: return dis_value_as_float(value, &ok) != 0.0;
        default: if (status) *status = 20; return 0;
    }
}
static inline int dis_mir_num(DisValue value, long double *number, int64_t *integer, int *is_int) {
    int ok = 0;
    if (dis_value_tag(value) == DIS_VALUE_INT) {
        *integer = dis_value_as_int(value, &ok); *number = (long double)*integer; *is_int = 1; return ok;
    }
    if (dis_value_tag(value) == DIS_VALUE_FLOAT) {
        double v = dis_value_as_float(value, &ok); *number = (long double)v; *integer = 0; *is_int = 0; return ok;
    }
    return 0;
}
static inline DisValue dis_mir_negate(DisValue value, int *status) {
    int ok = 0;
    if (dis_value_tag(value) == DIS_VALUE_INT) {
        int64_t v = dis_value_as_int(value, &ok);
        if (!ok || v == INT64_MIN) { if (status) *status = 21; return dis_value_null(); }
        return dis_value_int(-v);
    }
    if (dis_value_tag(value) == DIS_VALUE_FLOAT) {
        double v = dis_value_as_float(value, &ok); if (!ok) { if (status) *status = 21; return dis_value_null(); }
        return dis_value_float(-v);
    }
    if (status) { *status = 21; }
    return dis_value_null();
}
static inline DisValue dis_mir_binary(DisGC *gc, int op, DisValue a, DisValue b, int *status) {
    int ai = 0, bi = 0; int64_t av = 0, bv = 0; long double x = 0, y = 0;
    int numeric_a = dis_mir_num(a, &x, &av, &ai), numeric_b = dis_mir_num(b, &y, &bv, &bi);
    if (op == 1 && dis_value_tag(a) == DIS_VALUE_OBJECT &&
        dis_value_tag(b) == DIS_VALUE_OBJECT) {
        return dis_mir_string_concat(gc, a, b, status);
    }
    if (op == 3 && dis_value_tag(a) == DIS_VALUE_OBJECT && bi) {
        return dis_mir_string_repeat(gc, a, bv, status);
    }
    if (op == 3 && ai && dis_value_tag(b) == DIS_VALUE_OBJECT) {
        return dis_mir_string_repeat(gc, b, av, status);
    }
    if (op >= 1 && op <= 6) {
        if (!numeric_a || !numeric_b) { if (status) *status = 22; return dis_value_null(); }
        if (op == 4 && y == 0.0L) { if (status) *status = 23; return dis_value_null(); }
        if (op == 5 && y == 0.0L) { if (status) *status = 23; return dis_value_null(); }
        if (op == 1 || op == 2 || op == 3) {
            long double r = op == 1 ? x + y : (op == 2 ? x - y : x * y);
            if (ai && bi) {
                if (r < (long double)INT64_MIN || r > (long double)INT64_MAX) { if (status) *status = 24; return dis_value_null(); }
                return dis_value_int((int64_t)r);
            }
            return dis_value_float((double)r);
        }
        if (op == 4) return dis_value_float((double)(x / y));
        if (op == 5) {
            if (ai && bi) {
                if (av == INT64_MIN && bv == -1) return dis_value_int(0);
                int64_t r = av % bv;
                if (r != 0 && ((r < 0) != (bv < 0))) r += bv;
                return dis_value_int(r);
            }
            long double r = fmodl(x, y);
            if (r != 0.0L && ((r < 0.0L) != (y < 0.0L))) r += y;
            if (!isfinite((double)r)) { if (status) *status = 25; return dis_value_null(); }
            return dis_value_float((double)r);
        }
        long double r = powl(x, y);
        if (!isfinite((double)r)) { if (status) *status = 25; return dis_value_null(); }
        if (ai && bi && bv >= 0 && floorl(r) == r && r >= (long double)INT64_MIN && r <= (long double)INT64_MAX)
            return dis_value_int((int64_t)r);
        return dis_value_float((double)r);
    }
    if (op == 7 || op == 8) {
        int equal = 0;
        if (numeric_a && numeric_b) equal = x == y;
        else if (dis_value_tag(a) == DIS_VALUE_NULL && dis_value_tag(b) == DIS_VALUE_NULL) equal = 1;
        else if (dis_value_tag(a) == DIS_VALUE_BOOL && dis_value_tag(b) == DIS_VALUE_BOOL) {
            int oka = 0, okb = 0; equal = dis_value_as_bool(a, &oka) == dis_value_as_bool(b, &okb) && oka && okb;
        } else if (dis_value_tag(a) == DIS_VALUE_OBJECT && dis_value_tag(b) == DIS_VALUE_OBJECT) {
            if (!gc) {
                if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
                return dis_value_null();
            }
            DisStringView sa, sb;
            if (!dis_mir_string_view(gc, a, &sa) || !dis_mir_string_view(gc, b, &sb)) {
                if (status) *status = 22;
                return dis_value_null();
            }
            equal = sa.length == sb.length &&
                    (!sa.length || memcmp(sa.data, sb.data, sa.length) == 0);
        }
        return dis_value_bool(op == 7 ? equal : !equal);
    }
    if (op >= 9 && op <= 12) {
        if (!numeric_a || !numeric_b) {
            if (dis_value_tag(a) == DIS_VALUE_OBJECT && dis_value_tag(b) == DIS_VALUE_OBJECT) {
                if (!gc) {
                    if (status) *status = DIS_MIR_STATUS_MANAGED_ALLOCATION;
                    return dis_value_null();
                }
                DisStringView sa, sb;
                if (!dis_mir_string_view(gc, a, &sa) || !dis_mir_string_view(gc, b, &sb)) {
                    if (status) *status = 22;
                    return dis_value_null();
                }
                int order = dis_mir_string_compare(&sa, &sb);
                int result = op == 9 ? order < 0 :
                             (op == 10 ? order <= 0 : (op == 11 ? order > 0 : order >= 0));
                return dis_value_bool(result);
            }
            if (status) *status = 22;
            return dis_value_null();
        }
        int result = op == 9 ? x < y : (op == 10 ? x <= y : (op == 11 ? x > y : x >= y));
        return dis_value_bool(result);
    }
    if (status) { *status = 26; }
    return dis_value_null();
}
'''


def generate_mir_c(module: MIRModule, *, filename: str = "<mir>") -> str:
    """Generate C for supported capture-free SSA functions (not module entry).

    Scalar operations, managed UTF-8 strings, managed List construction and
    indexed reads/writes are supported in this experimental native slice.
    The generated translation unit requires the CRT include path, `disarray_abi.c`,
    `disarray_objects.c`, and the platform math library.
    """
    verify_mir(module, require_ssa=True)
    symbols = mir_function_symbols(module)
    try:
        root_plan = build_root_maps(module)
    except RootMapError as exc:
        raise MIRCBackendError(f"MIR C backend: root-map planning failed: {exc}") from exc
    root_functions = {
        function.function: (index, function)
        for index, function in enumerate(root_plan.functions)
    }
    functions = []
    for function in module.functions:
        if function.is_main:
            continue
        if function.name not in root_functions:
            raise MIRCBackendError(f"MIR C backend: missing root plan for {function.name}")
        root_index, function_root_plan = root_functions[function.name]
        functions.append(
            _generate_function(function, symbols[function.name], root_index, function_root_plan)
        )
    if not functions:
        raise MIRCBackendError("MIR C backend: no non-entry functions to emit")
    source_banner = f"/* Generated from MIR v{module.version}; source: {_ident(filename)}. */"
    return (
        source_banner + "\n" + root_plan.to_c() + "\n" + _RUNTIME_HELPERS
        + "\n\n" + "\n\n".join(functions) + "\n"
    )