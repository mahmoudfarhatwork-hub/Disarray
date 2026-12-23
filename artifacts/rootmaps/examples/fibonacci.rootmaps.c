/* Generated conservatively from Disarray MIR liveness. */
#include "disarray_abi.h"
#include <stddef.h>

/* Function <main>: stable 144-byte root spill area. */
typedef struct disarray_fn0_frame {
    DisValue slots[9];
} disarray_fn0_frame;
_Static_assert(offsetof(disarray_fn0_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn0_frame slots must be DisValue-aligned");
#define DISARRAY_FN0_SLOT_0 0u /* %v0 */
#define DISARRAY_FN0_SLOT_1 1u /* %s0 */
#define DISARRAY_FN0_SLOT_2 2u /* %v3 */
#define DISARRAY_FN0_SLOT_3 3u /* %v5 */
#define DISARRAY_FN0_SLOT_4 4u /* %v6 */
#define DISARRAY_FN0_SLOT_5 5u /* %p0 */
#define DISARRAY_FN0_SLOT_6 6u /* %v14 */
#define DISARRAY_FN0_SLOT_7 7u /* %v15 */
#define DISARRAY_FN0_SLOT_8 8u /* %v18 */

static const DisRootMap disarray_fn0_entry_map = { 144u, NULL, 0u };
/* _main__b0_instruction_0: b0 instruction copy at examples/fibonacci.dis:6; roots=1 */
static const uint32_t disarray_fn0_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp0 = { 144u, disarray_fn0_sp0_offsets, 1u };
/* _main__b0_instruction_1: b0 instruction copy at examples/fibonacci.dis:11; roots=1 */
static const uint32_t disarray_fn0_sp1_offsets[] = { 16u };
static const DisRootMap disarray_fn0_sp1 = { 144u, disarray_fn0_sp1_offsets, 1u };
/* _main__b0_instruction_2: b0 instruction call at examples/fibonacci.dis:12; roots=3 */
static const uint32_t disarray_fn0_sp2_offsets[] = { 16u, 32u, 48u };
static const DisRootMap disarray_fn0_sp2 = { 144u, disarray_fn0_sp2_offsets, 3u };
/* _main__b0_instruction_3: b0 instruction discard at examples/fibonacci.dis:12; roots=2 */
static const uint32_t disarray_fn0_sp3_offsets[] = { 16u, 64u };
static const DisRootMap disarray_fn0_sp3 = { 144u, disarray_fn0_sp3_offsets, 2u };
/* _main__b0_instruction_4: b0 instruction copy at examples/fibonacci.dis:13; roots=1 */
static const uint32_t disarray_fn0_sp4_offsets[] = { 16u };
static const DisRootMap disarray_fn0_sp4 = { 144u, disarray_fn0_sp4_offsets, 1u };
/* _main__b1_instruction_5: b1 instruction binary at examples/fibonacci.dis:14; roots=2 */
static const uint32_t disarray_fn0_sp5_offsets[] = { 16u, 80u };
static const DisRootMap disarray_fn0_sp5 = { 144u, disarray_fn0_sp5_offsets, 2u };
/* _main__b2_instruction_6: b2 instruction call at examples/fibonacci.dis:15; roots=2 */
static const uint32_t disarray_fn0_sp6_offsets[] = { 16u, 80u };
static const DisRootMap disarray_fn0_sp6 = { 144u, disarray_fn0_sp6_offsets, 2u };
/* _main__b2_instruction_7: b2 instruction call at examples/fibonacci.dis:15; roots=3 */
static const uint32_t disarray_fn0_sp7_offsets[] = { 16u, 80u, 96u };
static const DisRootMap disarray_fn0_sp7 = { 144u, disarray_fn0_sp7_offsets, 3u };
/* _main__b2_instruction_8: b2 instruction discard at examples/fibonacci.dis:15; roots=3 */
static const uint32_t disarray_fn0_sp8_offsets[] = { 16u, 80u, 112u };
static const DisRootMap disarray_fn0_sp8 = { 144u, disarray_fn0_sp8_offsets, 3u };
/* _main__b2_instruction_9: b2 instruction binary at examples/fibonacci.dis:16; roots=2 */
static const uint32_t disarray_fn0_sp9_offsets[] = { 16u, 80u };
static const DisRootMap disarray_fn0_sp9 = { 144u, disarray_fn0_sp9_offsets, 2u };
/* _main__b2_instruction_10: b2 instruction copy at examples/fibonacci.dis:16; roots=2 */
static const uint32_t disarray_fn0_sp10_offsets[] = { 16u, 128u };
static const DisRootMap disarray_fn0_sp10 = { 144u, disarray_fn0_sp10_offsets, 2u };

static inline void disarray_fn0_frame_init(disarray_fn0_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 9u; ++i)
        storage->slots[i] = dis_value_null();
}
static inline DisGCStatus disarray_fn0_push(DisGC *gc, DisRootFrame *frame,
                                                  disarray_fn0_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    disarray_fn0_frame_init(storage);
    return dis_gc_root_push_map(gc, frame, storage->slots, &disarray_fn0_entry_map,
                                "<main>");
}
static inline DisGCStatus disarray_fn0_set_safepoint(DisGC *gc,
                                                               DisRootFrame *frame,
                                                               size_t safepoint_index) {
    switch (safepoint_index) {
        case 0u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp0);
        case 1u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp1);
        case 2u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp2);
        case 3u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp3);
        case 4u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp4);
        case 5u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp5);
        case 6u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp6);
        case 7u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp7);
        case 8u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp8);
        case 9u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp9);
        case 10u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp10);
        default: return DIS_GC_INVALID_ROOT_MAP;
    }
}
static inline DisGCStatus disarray_fn0_spill_sp0(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %v0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp0);
}
static inline DisGCStatus disarray_fn0_spill_sp1(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp1);
}
static inline DisGCStatus disarray_fn0_spill_sp2(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_2 /* SSA %v3 */, DisValue spill_slot_3 /* SSA %v5 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[2u] = spill_slot_2;
    storage->slots[3u] = spill_slot_3;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp2);
}
static inline DisGCStatus disarray_fn0_spill_sp3(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_4 /* SSA %v6 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[4u] = spill_slot_4;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp3);
}
static inline DisGCStatus disarray_fn0_spill_sp4(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp4);
}
static inline DisGCStatus disarray_fn0_spill_sp5(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_5 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[5u] = spill_slot_5;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp5);
}
static inline DisGCStatus disarray_fn0_spill_sp6(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_5 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[5u] = spill_slot_5;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp6);
}
static inline DisGCStatus disarray_fn0_spill_sp7(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_5 /* SSA %p0 */, DisValue spill_slot_6 /* SSA %v14 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[5u] = spill_slot_5;
    storage->slots[6u] = spill_slot_6;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp7);
}
static inline DisGCStatus disarray_fn0_spill_sp8(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_5 /* SSA %p0 */, DisValue spill_slot_7 /* SSA %v15 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[5u] = spill_slot_5;
    storage->slots[7u] = spill_slot_7;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp8);
}
static inline DisGCStatus disarray_fn0_spill_sp9(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_5 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[5u] = spill_slot_5;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp9);
}
static inline DisGCStatus disarray_fn0_spill_sp10(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_8 /* SSA %v18 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[8u] = spill_slot_8;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp10);
}

/* Required for every return/trap exit listed in the JSON plan. */
static inline DisGCStatus disarray_fn0_pop(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Use when an exception escapes this function. Catch edges inside this function do not pop. */
static inline DisGCStatus disarray_fn0_unwind(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Exit cleanup: block b3, normal_return; call disarray_fn0_pop(gc, frame) before leaving the activation. */

/* Function fib: stable 80-byte root spill area. */
typedef struct disarray_fn1_frame {
    DisValue slots[5];
} disarray_fn1_frame;
_Static_assert(offsetof(disarray_fn1_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn1_frame slots must be DisValue-aligned");
#define DISARRAY_FN1_SLOT_0 0u /* %arg:n */
#define DISARRAY_FN1_SLOT_1 1u /* %v7 */
#define DISARRAY_FN1_SLOT_2 2u /* %v8 */
#define DISARRAY_FN1_SLOT_3 3u /* %v12 */
#define DISARRAY_FN1_SLOT_4 4u /* %v13 */

static const DisRootMap disarray_fn1_entry_map = { 80u, NULL, 0u };
/* fib_b0_instruction_0: b0 instruction binary at examples/fibonacci.dis:7; roots=1 */
static const uint32_t disarray_fn1_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn1_sp0 = { 80u, disarray_fn1_sp0_offsets, 1u };
/* fib_b1_instruction_1: b1 instruction binary at examples/fibonacci.dis:8; roots=1 */
static const uint32_t disarray_fn1_sp1_offsets[] = { 0u };
static const DisRootMap disarray_fn1_sp1 = { 80u, disarray_fn1_sp1_offsets, 1u };
/* fib_b1_instruction_2: b1 instruction call at examples/fibonacci.dis:8; roots=2 */
static const uint32_t disarray_fn1_sp2_offsets[] = { 0u, 16u };
static const DisRootMap disarray_fn1_sp2 = { 80u, disarray_fn1_sp2_offsets, 2u };
/* fib_b1_instruction_3: b1 instruction binary at examples/fibonacci.dis:8; roots=2 */
static const uint32_t disarray_fn1_sp3_offsets[] = { 0u, 32u };
static const DisRootMap disarray_fn1_sp3 = { 80u, disarray_fn1_sp3_offsets, 2u };
/* fib_b1_instruction_4: b1 instruction call at examples/fibonacci.dis:8; roots=2 */
static const uint32_t disarray_fn1_sp4_offsets[] = { 32u, 48u };
static const DisRootMap disarray_fn1_sp4 = { 80u, disarray_fn1_sp4_offsets, 2u };
/* fib_b1_instruction_5: b1 instruction binary at examples/fibonacci.dis:8; roots=2 */
static const uint32_t disarray_fn1_sp5_offsets[] = { 32u, 64u };
static const DisRootMap disarray_fn1_sp5 = { 80u, disarray_fn1_sp5_offsets, 2u };

static inline void disarray_fn1_frame_init(disarray_fn1_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 5u; ++i)
        storage->slots[i] = dis_value_null();
}
static inline DisGCStatus disarray_fn1_push(DisGC *gc, DisRootFrame *frame,
                                                  disarray_fn1_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    disarray_fn1_frame_init(storage);
    return dis_gc_root_push_map(gc, frame, storage->slots, &disarray_fn1_entry_map,
                                "fib");
}
static inline DisGCStatus disarray_fn1_set_safepoint(DisGC *gc,
                                                               DisRootFrame *frame,
                                                               size_t safepoint_index) {
    switch (safepoint_index) {
        case 0u: return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp0);
        case 1u: return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp1);
        case 2u: return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp2);
        case 3u: return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp3);
        case 4u: return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp4);
        case 5u: return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp5);
        default: return DIS_GC_INVALID_ROOT_MAP;
    }
}
static inline DisGCStatus disarray_fn1_spill_sp0(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:n */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp0);
}
static inline DisGCStatus disarray_fn1_spill_sp1(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:n */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp1);
}
static inline DisGCStatus disarray_fn1_spill_sp2(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:n */, DisValue spill_slot_1 /* SSA %v7 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp2);
}
static inline DisGCStatus disarray_fn1_spill_sp3(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:n */, DisValue spill_slot_2 /* SSA %v8 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[2u] = spill_slot_2;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp3);
}
static inline DisGCStatus disarray_fn1_spill_sp4(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_2 /* SSA %v8 */, DisValue spill_slot_3 /* SSA %v12 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[2u] = spill_slot_2;
    storage->slots[3u] = spill_slot_3;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp4);
}
static inline DisGCStatus disarray_fn1_spill_sp5(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_2 /* SSA %v8 */, DisValue spill_slot_4 /* SSA %v13 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[2u] = spill_slot_2;
    storage->slots[4u] = spill_slot_4;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp5);
}

/* Required for every return/trap exit listed in the JSON plan. */
static inline DisGCStatus disarray_fn1_pop(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Use when an exception escapes this function. Catch edges inside this function do not pop. */
static inline DisGCStatus disarray_fn1_unwind(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Exit cleanup: block b1, normal_return; call disarray_fn1_pop(gc, frame) before leaving the activation. */
/* Exit cleanup: block b2, normal_return; call disarray_fn1_pop(gc, frame) before leaving the activation. */