"""Conservative MIR liveness analysis and automatic GC root-map planning.

The plans are compiler metadata, not a claim that existing native backends have
already spilled every SSA value into these slots.  A backend may consume the
plan only after it materializes each listed virtual value at its assigned
16-byte DisValue frame slot and registers the matching DisRootMap at the
safepoint.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any

from .mir import MIRFunction, MIRModule, MIRValidationError, verify_mir

ROOT_MAP_SCHEMA = "disarray-rootmaps-v1"
DIS_VALUE_SIZE = 16
DIS_VALUE_ALIGNMENT = 8

# Conservative set: any one of these operations may allocate, invoke user code,
# materialize a dynamic/global value, or enter a protected exceptional path where
# error construction may allocate. False positives cost roots; false negatives
# could free a live object, so this list intentionally errs high.
SAFEPOINT_OPS = frozenset({
    "binary", "unary", "logical_not", "make_list", "make_map",
    "get_index", "set_index", "slice", "iter_init", "iter_next",
    "iter_current", "call", "make_closure", "import", "unsupported",
    "unsupported_expr", "dynamic_assign", "catch_value", "copy", "discard",
})

_COMPARISON_OPS = frozenset({"==", "!=", "<", "<=", ">", ">=", "is", "and", "or"})
_SCALAR_TYPES = frozenset({
    "int", "int8", "int16", "int32", "int64", "uint", "uint8", "uint16",
    "uint32", "uint64", "float", "float32", "float64", "double", "bool",
    "boolean", "void", "null", "none", "unit",
})


class RootMapError(ValueError):
    """Raised when MIR cannot safely be converted into a root-map plan."""


@dataclass(frozen=True, slots=True)
class RootSlot:
    index: int
    value: str
    offset: int
    kind: str
    source_type: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "value": self.value,
            "offset": self.offset,
            "kind": self.kind,
            "source_type": self.source_type,
        }


@dataclass(frozen=True, slots=True)
class SafePointMap:
    id: str
    block: str
    position: str
    instruction_index: int | None
    operation: str
    live_values: tuple[str, ...]
    root_slots: tuple[int, ...]
    slot_offsets: tuple[int, ...]
    frame_size: int
    exceptional_successor: str | None
    source_location: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "block": self.block,
            "position": self.position,
            "instruction_index": self.instruction_index,
            "operation": self.operation,
            "live_values": list(self.live_values),
            "root_slots": list(self.root_slots),
            "slot_offsets": list(self.slot_offsets),
            "frame_size": self.frame_size,
            "exceptional_successor": self.exceptional_successor,
            "source_location": self.source_location,
        }


@dataclass(frozen=True, slots=True)
class ExitCleanup:
    block: str
    kind: str
    terminator: str
    source_location: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "block": self.block,
            "kind": self.kind,
            "terminator": self.terminator,
            "source_location": self.source_location,
            "required_action": "pop the current DisRootFrame before leaving this native activation",
        }


@dataclass(frozen=True, slots=True)
class FunctionRootPlan:
    function: str
    entry: str
    frame_size: int
    slots: tuple[RootSlot, ...]
    safepoints: tuple[SafePointMap, ...]
    live_in: tuple[tuple[str, tuple[str, ...]], ...]
    live_out: tuple[tuple[str, tuple[str, ...]], ...]
    exit_cleanups: tuple[ExitCleanup, ...]
    internal_exception_edges: tuple[tuple[str, str], ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "function": self.function,
            "entry": self.entry,
            "frame_size": self.frame_size,
            "slot_count": len(self.slots),
            "slots": [slot.to_dict() for slot in self.slots],
            "safepoint_count": len(self.safepoints),
            "safepoints": [point.to_dict() for point in self.safepoints],
            "exit_cleanups": [item.to_dict() for item in self.exit_cleanups],
            "internal_exception_edges": [
                {"from": source, "catch": target,
                 "required_action": "keep this function's root frame registered"}
                for source, target in self.internal_exception_edges
            ],
            "live_in": {block: list(values) for block, values in self.live_in},
            "live_out": {block: list(values) for block, values in self.live_out},
        }


@dataclass(frozen=True, slots=True)
class RootMapPlan:
    module: str
    mir_version: int
    schema: str
    functions: tuple[FunctionRootPlan, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "module": self.module,
            "mir_version": self.mir_version,
            "value_size": DIS_VALUE_SIZE,
            "value_alignment": DIS_VALUE_ALIGNMENT,
            "root_map_semantics": "live managed-capable SSA values at each conservative safepoint",
            "backend_contract": (
                "to_c emits stable DisValue frames and one spill helper per safepoint. "
                "Each helper copies its DisValue arguments into the assigned slots BEFORE "
                "publishing the corresponding root map. Native lowering must pass the exact "
                "SSA values in the documented slot order. Every return/trap/unwind exit must "
                "call the generated pop helper; intra-function catch edges keep the frame. "
                "This emits spill glue, not a complete MIR-to-native instruction backend."
            ),
            "functions": [function.to_dict() for function in self.functions],
        }

    def to_json(self, *, indent: int = 2) -> str:
        import json
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent) + "\n"

    def to_c(self, *, symbol_prefix: str = "disarray") -> str:
        """Render C frame layouts and helpers for installing per-safepoint maps.

        The generated helpers initialize a stable DisValue spill area, register
        an empty entry map, switch the active map at each safepoint, and pop the
        frame on exit. The native backend must still emit assignments from each
        MIR SSA value into the matching generated slot before selecting a map.
        """
        prefix = _c_identifier(symbol_prefix)
        upper_prefix = prefix.upper()
        lines = [
            "/* Generated conservatively from Disarray MIR liveness. */",
            '#include "disarray_abi.h"',
            "#include <stddef.h>",
            "",
        ]
        for fn_index, function in enumerate(self.functions):
            fn_symbol = f"{prefix}_fn{fn_index}"
            frame_type = f"{fn_symbol}_frame"
            storage_count = max(1, len(function.slots))
            lines.extend([
                f"/* Function {function.function}: stable {function.frame_size}-byte root spill area. */",
                f"typedef struct {frame_type} {{",
                f"    DisValue slots[{storage_count}];",
                f"}} {frame_type};",
                f"_Static_assert(offsetof({frame_type}, slots) % _Alignof(DisValue) == 0,",
                f"               \"{frame_type} slots must be DisValue-aligned\");",
            ])
            for slot in function.slots:
                macro = f"{upper_prefix}_FN{fn_index}_SLOT_{slot.index}"
                value_comment = slot.value.replace("*/", "* /")
                lines.append(f"#define {macro} {slot.index}u /* {value_comment} */")
            lines.append("")
            entry_symbol = f"{fn_symbol}_entry_map"
            lines.append(
                f"static const DisRootMap {entry_symbol} = "
                f"{{ {function.frame_size}u, NULL, 0u }};"
            )
            for point_index, point in enumerate(function.safepoints):
                symbol = f"{fn_symbol}_sp{point_index}"
                location = point.source_location
                source = f"{location.get('file', '')}:{location.get('line', 0)}"
                point_comment = point.id.replace("*/", "* /")
                source_comment = source.replace("*/", "* /")
                lines.append(
                    f"/* {point_comment}: {point.block} {point.position} {point.operation} "
                    f"at {source_comment}; roots={len(point.slot_offsets)} */"
                )
                if point.slot_offsets:
                    offsets = ", ".join(f"{offset}u" for offset in point.slot_offsets)
                    lines.append(f"static const uint32_t {symbol}_offsets[] = {{ {offsets} }};")
                    offsets_ptr = f"{symbol}_offsets"
                else:
                    offsets_ptr = "NULL"
                lines.append(
                    f"static const DisRootMap {symbol} = "
                    f"{{ {point.frame_size}u, {offsets_ptr}, {len(point.slot_offsets)}u }};"
                )
            lines.extend([
                "",
                f"static inline void {fn_symbol}_frame_init({frame_type} *storage) {{",
                "    if (!storage) return;",
            ])
            if function.slots:
                lines.extend([
                    f"    for (size_t i = 0; i < {len(function.slots)}u; ++i)",
                    "        storage->slots[i] = dis_value_null();",
                ])
            else:
                lines.append("    (void)storage;")
            lines.extend([
                "}",
                f"static inline DisGCStatus {fn_symbol}_push(DisGC *gc, DisRootFrame *frame,",
                f"                                                  {frame_type} *storage) {{",
                "    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;",
                f"    {fn_symbol}_frame_init(storage);",
                f"    return dis_gc_root_push_map(gc, frame, storage->slots, &{entry_symbol},",
                f"                                \"{function.function.replace(chr(34), chr(39))}\");",
                "}",
                f"static inline DisGCStatus {fn_symbol}_set_safepoint(DisGC *gc,",
                "                                                               DisRootFrame *frame,",
                "                                                               size_t safepoint_index) {",
                "    (void)gc; (void)frame;",
                "    switch (safepoint_index) {",
            ])
            for point_index, _point in enumerate(function.safepoints):
                lines.append(
                    f"        case {point_index}u: return dis_gc_root_update_map(" 
                    f"gc, frame, &{fn_symbol}_sp{point_index});"
                )
            lines.extend([
                "        default: return DIS_GC_INVALID_ROOT_MAP;",
                "    }",
                "}",
            ])
            # The generated spill helper makes the required ordering explicit:
            # materialize all live SSA values first, then publish the matching map.
            for point_index, point in enumerate(function.safepoints):
                symbol = f"{fn_symbol}_sp{point_index}"
                spill_parameters = [
                    f"DisValue spill_slot_{slot_index} /* SSA {point.live_values[position]} */"
                    for position, slot_index in enumerate(point.root_slots)
                ]
                parameters = ["DisGC *gc", "DisRootFrame *frame", f"{frame_type} *storage"]
                parameters.extend(spill_parameters)
                lines.append(
                    f"static inline DisGCStatus {fn_symbol}_spill_sp{point_index}("
                    + ", ".join(parameters) + ") {"
                )
                lines.extend([
                    "    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;",
                ])
                for position, slot_index in enumerate(point.root_slots):
                    lines.append(
                        f"    storage->slots[{slot_index}u] = spill_slot_{slot_index};"
                    )
                lines.extend([
                    f"    return dis_gc_root_update_map(gc, frame, &{symbol});",
                    "}",
                ])
            lines.extend([
                "",
                f"/* Required for every return/trap exit listed in the JSON plan. */",
                f"static inline DisGCStatus {fn_symbol}_pop(DisGC *gc, DisRootFrame *frame) {{",
                "    return dis_gc_root_pop(gc, frame);",
                "}",
                f"/* Use when an exception escapes this function. Catch edges inside this function do not pop. */",
                f"static inline DisGCStatus {fn_symbol}_unwind(DisGC *gc, DisRootFrame *frame) {{",
                "    return dis_gc_root_pop(gc, frame);",
                "}",
            ])
            for cleanup in function.exit_cleanups:
                lines.append(
                    f"/* Exit cleanup: block {cleanup.block}, {cleanup.kind}; call "
                    f"{fn_symbol}_pop(gc, frame) before leaving the activation. */"
                )
            for source, target in function.internal_exception_edges:
                lines.append(
                    f"/* Internal catch edge {source} -> {target}: retain the current frame. */"
                )
            lines.append("")
        return "\n".join(lines).rstrip() + "\n"


def _c_identifier(value: str) -> str:
    result = re.sub(r"[^A-Za-z0-9_]", "_", value)
    if not result or result[0].isdigit():
        result = "_" + result
    return result


def _walk_refs(value: Any):
    if isinstance(value, str):
        if value.startswith("%"):
            yield value
    elif isinstance(value, (tuple, list)):
        for item in value:
            yield from _walk_refs(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _walk_refs(item)


def _instruction_uses(instruction) -> tuple[str, ...]:
    if instruction.op in ("phi", "value_phi", "const", "function_ref", "import", "catch_value"):
        return ()
    args = instruction.args
    if instruction.op in ("binary", "unary"):
        # The first operand is an operator token, not an SSA value (notably "%").
        args = args[1:]
    return tuple(dict.fromkeys(_walk_refs(args)))


def _phi_edge_uses(function: MIRFunction):
    edges: dict[tuple[str, str], set[str]] = {}
    for block in function.blocks:
        for instruction in block.instructions:
            if instruction.op not in ("phi", "value_phi"):
                continue
            for incoming in instruction.args:
                if not (isinstance(incoming, (tuple, list)) and len(incoming) == 2):
                    raise RootMapError(
                        f"Malformed {instruction.op} incoming operand in {function.name}:{block.id}"
                    )
                predecessor, value = incoming
                if not isinstance(predecessor, str) or not isinstance(value, str):
                    raise RootMapError(
                        f"Malformed {instruction.op} incoming pair in {function.name}:{block.id}"
                    )
                if value.startswith("%"):
                    edges.setdefault((predecessor, block.id), set()).add(value)
    return edges


def _block_liveness(function: MIRFunction):
    blocks = {block.id: block for block in function.blocks}
    successors = {block.id: tuple(s for s in block.successors if s in blocks)
                  for block in function.blocks}
    edge_uses = _phi_edge_uses(function)
    uses: dict[str, set[str]] = {}
    defs: dict[str, set[str]] = {}
    phi_defs: dict[str, set[str]] = {}
    term_uses: dict[str, set[str]] = {}

    for block in function.blocks:
        block_uses: set[str] = set()
        block_defs: set[str] = set()
        block_phi_defs: set[str] = set()
        for instruction in block.instructions:
            if instruction.op in ("phi", "value_phi"):
                if instruction.result:
                    block_defs.add(instruction.result)
                    block_phi_defs.add(instruction.result)
                continue
            for value in _instruction_uses(instruction):
                if value not in block_defs:
                    block_uses.add(value)
            if instruction.result:
                block_defs.add(instruction.result)
        tuses = set(_walk_refs(block.terminator.args))
        block_uses.update(value for value in tuses if value not in block_defs)
        uses[block.id] = block_uses
        defs[block.id] = block_defs
        phi_defs[block.id] = block_phi_defs
        term_uses[block.id] = tuses

    live_in = {block.id: set() for block in function.blocks}
    live_out = {block.id: set() for block in function.blocks}
    changed = True
    while changed:
        changed = False
        for block in reversed(function.blocks):
            ident = block.id
            out: set[str] = set()
            for successor in successors[ident]:
                out.update(live_in[successor])
                out.update(edge_uses.get((ident, successor), ()))
            incoming = uses[ident] | (out - defs[ident])
            if out != live_out[ident] or incoming != live_in[ident]:
                live_out[ident] = out
                live_in[ident] = incoming
                changed = True
    return live_in, live_out, successors, edge_uses, term_uses


def _ordered_definitions(function: MIRFunction) -> tuple[str, ...]:
    ordered: list[str] = []
    seen: set[str] = set()
    for name in function.params:
        value = f"%arg:{name}"
        if value not in seen:
            ordered.append(value)
            seen.add(value)
    for name in function.captures:
        value = f"%capture:{name}"
        if value not in seen:
            ordered.append(value)
            seen.add(value)
    for block in function.blocks:
        for instruction in block.instructions:
            if instruction.result and instruction.result not in seen:
                ordered.append(instruction.result)
                seen.add(instruction.result)
    return tuple(ordered)


def _type_is_scalar(type_name: str | None) -> bool:
    if not type_name:
        return False
    normalized = type_name.strip().lower()
    return normalized in _SCALAR_TYPES


def _managed_value_analysis(function: MIRFunction) -> dict[str, bool]:
    """Return may-be-managed-reference for each SSA value, conservatively."""
    definitions: dict[str, Any] = {}
    for block in function.blocks:
        for instruction in block.instructions:
            if instruction.result:
                definitions[instruction.result] = instruction

    parameter_types = {f"%arg:{name}": type_name for name, type_name in function.param_types}
    may_be_managed: dict[str, bool] = {}
    for value in _ordered_definitions(function):
        if value.startswith("%arg:"):
            may_be_managed[value] = not _type_is_scalar(parameter_types.get(value))
        elif value.startswith("%capture:"):
            may_be_managed[value] = True
        else:
            instruction = definitions[value]
            op = instruction.op
            if op == "const":
                literal_kind = instruction.args[1] if len(instruction.args) > 1 else None
                may_be_managed[value] = literal_kind == "str"
            elif op in ("logical_not", "iter_next"):
                may_be_managed[value] = False
            elif op == "binary" and instruction.args and instruction.args[0] in _COMPARISON_OPS:
                may_be_managed[value] = False
            elif op in ("copy", "phi", "value_phi"):
                may_be_managed[value] = False  # solved to a fixed point below
            else:
                may_be_managed[value] = True

    def source_may_be_managed(value: str) -> bool:
        if value.startswith("%undef:"):
            return False
        if value.startswith("%global:"):
            return True
        if value in may_be_managed:
            return may_be_managed[value]
        # An unknown external SSA-like value must be treated as a possible object.
        return value.startswith(("%arg:", "%capture:"))

    # Copy and phi definitions can carry managed values. A monotone fixed point
    # handles loops and cyclic phi graphs without assuming primitive types.
    changed = True
    while changed:
        changed = False
        for value, instruction in definitions.items():
            if instruction.op not in ("copy", "phi", "value_phi"):
                continue
            references = tuple(_walk_refs(instruction.args))
            updated = any(source_may_be_managed(ref) for ref in references)
            if updated and not may_be_managed[value]:
                may_be_managed[value] = True
                changed = True
    return may_be_managed


def _is_safepoint_instruction(instruction) -> bool:
    # A UTF-8 string literal is materialized as a managed heap object by the
    # native backend. Its allocation must therefore publish the current root
    # map before entering the runtime allocator.
    if instruction.op == "const":
        return len(instruction.args) >= 2 and instruction.args[1] == "str"
    return instruction.op in SAFEPOINT_OPS


def _is_safepoint_terminator(block) -> bool:
    if block.terminator.op not in ("branch", "return"):
        return False
    return any(value.startswith(("%global:", "%undef:"))
               for value in _walk_refs(block.terminator.args))


def analyze_function_roots(function: MIRFunction) -> FunctionRootPlan:
    if not function.ssa:
        raise RootMapError(f"Root-map analysis requires SSA MIR: {function.name}")

    live_in, live_out, successors, edge_uses, term_uses = _block_liveness(function)
    may_be_managed = _managed_value_analysis(function)
    order = {value: index for index, value in enumerate(_ordered_definitions(function))}

    raw_points: list[dict[str, Any]] = []
    used_roots: set[str] = set()

    def candidate_roots(values):
        roots = [value for value in values if may_be_managed.get(value, False)]
        # External global references are resolved/materialized by the consuming
        # operation; undef has no runtime object. Both are deliberately absent.
        return tuple(sorted(set(roots), key=lambda value: (order.get(value, 1 << 30), value)))

    for block in function.blocks:
        live = set(live_out[block.id]) | set(term_uses[block.id])
        if _is_safepoint_terminator(block):
            roots = candidate_roots(live)
            used_roots.update(roots)
            raw_points.append({
                "block": block.id,
                "position": "terminator",
                "instruction_index": None,
                "operation": block.terminator.op,
                "roots": roots,
                "exceptional_successor": block.exception_target,
                "source_location": block.terminator.location.to_dict(),
            })

        for index in range(len(block.instructions) - 1, -1, -1):
            instruction = block.instructions[index]
            after = set(live)
            uses = set(_instruction_uses(instruction))
            # The instruction result does not exist while the instruction is
            # executing.  It becomes rootable only after the call/allocation
            # returns, so exclude it from this safepoint's map.
            before_result = after - ({instruction.result} if instruction.result else set())
            if _is_safepoint_instruction(instruction):
                during = before_result | uses
                roots = candidate_roots(during)
                used_roots.update(roots)
                raw_points.append({
                    "block": block.id,
                    "position": "instruction",
                    "instruction_index": index,
                    "operation": instruction.op,
                    "roots": roots,
                    "exceptional_successor": block.exception_target,
                    "source_location": instruction.location.to_dict(),
                })
            live = before_result
            if instruction.op not in ("phi", "value_phi"):
                live.update(uses)

    block_order = {block.id: index for index, block in enumerate(function.blocks)}
    raw_points.sort(key=lambda point: (
        block_order[point["block"]],
        len(function.blocks[block_order[point["block"]]].instructions)
        if point["position"] == "terminator" else point["instruction_index"],
        1 if point["position"] == "terminator" else 0,
    ))
    ordered_roots = sorted(used_roots, key=lambda value: (order.get(value, 1 << 30), value))
    slots: list[RootSlot] = []
    value_to_slot: dict[str, int] = {}
    arg_types = {f"%arg:{name}": type_name for name, type_name in function.param_types}
    for index, value in enumerate(ordered_roots):
        if value.startswith("%arg:"):
            kind = "argument"
            source_type = arg_types.get(value)
        elif value.startswith("%capture:"):
            kind = "capture"
            source_type = None
        else:
            kind = "ssa"
            source_type = None
        offset = index * DIS_VALUE_SIZE
        if offset > 0xFFFFFFFF - DIS_VALUE_SIZE:
            raise RootMapError(f"Root frame for {function.name} exceeds ABI v1 uint32 frame size")
        value_to_slot[value] = index
        slots.append(RootSlot(index, value, offset, kind, source_type))

    frame_size = len(slots) * DIS_VALUE_SIZE
    safepoints: list[SafePointMap] = []
    for index, point in enumerate(raw_points):
        roots = point["roots"]
        root_slots = tuple(value_to_slot[value] for value in roots)
        slot_offsets = tuple(slots[slot].offset for slot in root_slots)
        safepoints.append(SafePointMap(
            id=f"{_c_identifier(function.name)}_{point['block']}_{point['position']}_{index}",
            block=point["block"],
            position=point["position"],
            instruction_index=point["instruction_index"],
            operation=point["operation"],
            live_values=tuple(roots),
            root_slots=root_slots,
            slot_offsets=slot_offsets,
            frame_size=frame_size,
            exceptional_successor=point["exceptional_successor"],
            source_location=point["source_location"],
        ))

    exit_cleanups = tuple(
        ExitCleanup(
            block=block.id,
            kind={"return": "normal_return", "trap": "terminal_trap",
                  "unreachable": "unreachable_exit"}[block.terminator.op],
            terminator=block.terminator.op,
            source_location=block.terminator.location.to_dict(),
        )
        for block in function.blocks
        if block.terminator.op in {"return", "trap", "unreachable"}
    )
    internal_exception_edges = tuple(
        (block.id, block.exception_target)
        for block in function.blocks if block.exception_target is not None
    )
    plan = FunctionRootPlan(
        function=function.name,
        entry=function.entry,
        frame_size=frame_size,
        slots=tuple(slots),
        safepoints=tuple(safepoints),
        live_in=tuple((block, tuple(sorted(values))) for block, values in sorted(live_in.items())),
        live_out=tuple((block, tuple(sorted(values))) for block, values in sorted(live_out.items())),
        exit_cleanups=exit_cleanups,
        internal_exception_edges=internal_exception_edges,
    )
    verify_function_root_plan(function, plan)
    return plan


def verify_function_root_plan(function: MIRFunction, plan: FunctionRootPlan) -> None:
    """Validate slot geometry, safepoint references and exceptional liveness."""
    if plan.function != function.name:
        raise RootMapError("Root plan/function mismatch")
    if plan.frame_size != len(plan.slots) * DIS_VALUE_SIZE:
        raise RootMapError(f"Invalid frame size in root plan for {function.name}")
    slot_values = [slot.value for slot in plan.slots]
    if len(slot_values) != len(set(slot_values)):
        raise RootMapError(f"Duplicate root slot in {function.name}")
    value_to_slot = {slot.value: slot for slot in plan.slots}
    for slot in plan.slots:
        if slot.offset % DIS_VALUE_ALIGNMENT:
            raise RootMapError(f"Unaligned root slot for {slot.value}")
        if slot.offset + DIS_VALUE_SIZE > plan.frame_size:
            raise RootMapError(f"Root slot outside frame for {slot.value}")
    for point in plan.safepoints:
        if len(point.live_values) != len(point.root_slots) or len(point.root_slots) != len(point.slot_offsets):
            raise RootMapError(f"Root map cardinality mismatch at {point.id}")
        if point.frame_size != plan.frame_size:
            raise RootMapError(f"Root map frame-size mismatch at {point.id}")
        if point.exceptional_successor:
            blocks = {block.id for block in function.blocks}
            if point.exceptional_successor not in blocks:
                raise RootMapError(f"Unknown exceptional successor at {point.id}")
        for value, slot_index, offset in zip(point.live_values, point.root_slots, point.slot_offsets):
            if value not in value_to_slot:
                raise RootMapError(f"Missing slot for live managed value {value} at {point.id}")
            slot = value_to_slot[value]
            if slot.index != slot_index or slot.offset != offset:
                raise RootMapError(f"Incorrect slot mapping for {value} at {point.id}")
            if not value.startswith(("%v", "%s", "%p", "%arg:", "%capture:")):
                raise RootMapError(f"Non-materialized value included in root map: {value}")


def build_root_maps(module: MIRModule) -> RootMapPlan:
    if not isinstance(module, MIRModule):
        raise RootMapError("Expected MIRModule")
    if any(not function.ssa for function in module.functions):
        raise RootMapError("Root-map generation requires an SSA MIR module")
    verify_mir(module, require_ssa=True)
    plans = tuple(analyze_function_roots(function) for function in module.functions)
    return RootMapPlan(module.name, module.version, ROOT_MAP_SCHEMA, plans)