/* Generated conservatively from Disarray MIR liveness. */
#include "disarray_abi.h"
#include <stddef.h>

/* Function <main>: stable 208-byte root spill area. */
typedef struct disarray_fn0_frame {
    DisValue slots[13];
} disarray_fn0_frame;
_Static_assert(offsetof(disarray_fn0_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn0_frame slots must be DisValue-aligned");
#define DISARRAY_FN0_SLOT_0 0u /* %v0 */
#define DISARRAY_FN0_SLOT_1 1u /* %s0 */
#define DISARRAY_FN0_SLOT_2 2u /* %v1 */
#define DISARRAY_FN0_SLOT_3 3u /* %v2 */
#define DISARRAY_FN0_SLOT_4 4u /* %v3 */
#define DISARRAY_FN0_SLOT_5 5u /* %v4 */
#define DISARRAY_FN0_SLOT_6 6u /* %s1 */
#define DISARRAY_FN0_SLOT_7 7u /* %v7 */
#define DISARRAY_FN0_SLOT_8 8u /* %s2 */
#define DISARRAY_FN0_SLOT_9 9u /* %v10 */
#define DISARRAY_FN0_SLOT_10 10u /* %v16 */
#define DISARRAY_FN0_SLOT_11 11u /* %v19 */
#define DISARRAY_FN0_SLOT_12 12u /* %v22 */

static const DisRootMap disarray_fn0_entry_map = { 208u, NULL, 0u };
/* _main__b0_instruction_0: b0 instruction copy at examples/typed_generic.dis:2; roots=1 */
static const uint32_t disarray_fn0_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp0 = { 208u, disarray_fn0_sp0_offsets, 1u };
/* _main__b0_instruction_1: b0 instruction make_list at examples/typed_generic.dis:6; roots=4 */
static const uint32_t disarray_fn0_sp1_offsets[] = { 16u, 32u, 48u, 64u };
static const DisRootMap disarray_fn0_sp1 = { 208u, disarray_fn0_sp1_offsets, 4u };
/* _main__b0_instruction_2: b0 instruction copy at examples/typed_generic.dis:6; roots=2 */
static const uint32_t disarray_fn0_sp2_offsets[] = { 16u, 80u };
static const DisRootMap disarray_fn0_sp2 = { 208u, disarray_fn0_sp2_offsets, 2u };
/* _main__b0_instruction_3: b0 instruction call at examples/typed_generic.dis:7; roots=2 */
static const uint32_t disarray_fn0_sp3_offsets[] = { 16u, 96u };
static const DisRootMap disarray_fn0_sp3 = { 208u, disarray_fn0_sp3_offsets, 2u };
/* _main__b0_instruction_4: b0 instruction copy at examples/typed_generic.dis:7; roots=1 */
static const uint32_t disarray_fn0_sp4_offsets[] = { 112u };
static const DisRootMap disarray_fn0_sp4 = { 208u, disarray_fn0_sp4_offsets, 1u };
/* _main__b0_instruction_5: b0 instruction call at examples/typed_generic.dis:8; roots=1 */
static const uint32_t disarray_fn0_sp5_offsets[] = { 128u };
static const DisRootMap disarray_fn0_sp5 = { 208u, disarray_fn0_sp5_offsets, 1u };
/* _main__b0_instruction_6: b0 instruction discard at examples/typed_generic.dis:8; roots=1 */
static const uint32_t disarray_fn0_sp6_offsets[] = { 144u };
static const DisRootMap disarray_fn0_sp6 = { 208u, disarray_fn0_sp6_offsets, 1u };
/* _main__b0_instruction_7: b0 instruction copy at examples/typed_generic.dis:10; roots=0 */
static const DisRootMap disarray_fn0_sp7 = { 208u, NULL, 0u };
/* _main__b0_instruction_8: b0 instruction copy at examples/typed_generic.dis:11; roots=0 */
static const DisRootMap disarray_fn0_sp8 = { 208u, NULL, 0u };
/* _main__b0_instruction_9: b0 instruction copy at examples/typed_generic.dis:12; roots=0 */
static const DisRootMap disarray_fn0_sp9 = { 208u, NULL, 0u };
/* _main__b0_instruction_10: b0 instruction call at examples/typed_generic.dis:13; roots=0 */
static const DisRootMap disarray_fn0_sp10 = { 208u, NULL, 0u };
/* _main__b0_instruction_11: b0 instruction discard at examples/typed_generic.dis:13; roots=1 */
static const uint32_t disarray_fn0_sp11_offsets[] = { 160u };
static const DisRootMap disarray_fn0_sp11 = { 208u, disarray_fn0_sp11_offsets, 1u };
/* _main__b0_instruction_12: b0 instruction call at examples/typed_generic.dis:14; roots=0 */
static const DisRootMap disarray_fn0_sp12 = { 208u, NULL, 0u };
/* _main__b0_instruction_13: b0 instruction discard at examples/typed_generic.dis:14; roots=1 */
static const uint32_t disarray_fn0_sp13_offsets[] = { 176u };
static const DisRootMap disarray_fn0_sp13 = { 208u, disarray_fn0_sp13_offsets, 1u };
/* _main__b0_instruction_14: b0 instruction call at examples/typed_generic.dis:15; roots=0 */
static const DisRootMap disarray_fn0_sp14 = { 208u, NULL, 0u };
/* _main__b0_instruction_15: b0 instruction discard at examples/typed_generic.dis:15; roots=1 */
static const uint32_t disarray_fn0_sp15_offsets[] = { 192u };
static const DisRootMap disarray_fn0_sp15 = { 208u, disarray_fn0_sp15_offsets, 1u };

static inline void disarray_fn0_frame_init(disarray_fn0_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 13u; ++i)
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
        case 11u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp11);
        case 12u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp12);
        case 13u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp13);
        case 14u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp14);
        case 15u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp15);
        default: return DIS_GC_INVALID_ROOT_MAP;
    }
}
static inline DisGCStatus disarray_fn0_spill_sp0(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %v0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp0);
}
static inline DisGCStatus disarray_fn0_spill_sp1(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_2 /* SSA %v1 */, DisValue spill_slot_3 /* SSA %v2 */, DisValue spill_slot_4 /* SSA %v3 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[2u] = spill_slot_2;
    storage->slots[3u] = spill_slot_3;
    storage->slots[4u] = spill_slot_4;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp1);
}
static inline DisGCStatus disarray_fn0_spill_sp2(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_5 /* SSA %v4 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[5u] = spill_slot_5;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp2);
}
static inline DisGCStatus disarray_fn0_spill_sp3(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_6 /* SSA %s1 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[6u] = spill_slot_6;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp3);
}
static inline DisGCStatus disarray_fn0_spill_sp4(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_7 /* SSA %v7 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[7u] = spill_slot_7;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp4);
}
static inline DisGCStatus disarray_fn0_spill_sp5(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_8 /* SSA %s2 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[8u] = spill_slot_8;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp5);
}
static inline DisGCStatus disarray_fn0_spill_sp6(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_9 /* SSA %v10 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[9u] = spill_slot_9;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp6);
}
static inline DisGCStatus disarray_fn0_spill_sp7(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp7);
}
static inline DisGCStatus disarray_fn0_spill_sp8(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp8);
}
static inline DisGCStatus disarray_fn0_spill_sp9(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp9);
}
static inline DisGCStatus disarray_fn0_spill_sp10(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp10);
}
static inline DisGCStatus disarray_fn0_spill_sp11(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_10 /* SSA %v16 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[10u] = spill_slot_10;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp11);
}
static inline DisGCStatus disarray_fn0_spill_sp12(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp12);
}
static inline DisGCStatus disarray_fn0_spill_sp13(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_11 /* SSA %v19 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[11u] = spill_slot_11;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp13);
}
static inline DisGCStatus disarray_fn0_spill_sp14(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp14);
}
static inline DisGCStatus disarray_fn0_spill_sp15(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_12 /* SSA %v22 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[12u] = spill_slot_12;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp15);
}

/* Required for every return/trap exit listed in the JSON plan. */
static inline DisGCStatus disarray_fn0_pop(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Use when an exception escapes this function. Catch edges inside this function do not pop. */
static inline DisGCStatus disarray_fn0_unwind(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Exit cleanup: block b0, normal_return; call disarray_fn0_pop(gc, frame) before leaving the activation. */

/* Function first: stable 16-byte root spill area. */
typedef struct disarray_fn1_frame {
    DisValue slots[1];
} disarray_fn1_frame;
_Static_assert(offsetof(disarray_fn1_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn1_frame slots must be DisValue-aligned");
#define DISARRAY_FN1_SLOT_0 0u /* %arg:items */

static const DisRootMap disarray_fn1_entry_map = { 16u, NULL, 0u };
/* first_b0_instruction_0: b0 instruction get_index at examples/typed_generic.dis:3; roots=1 */
static const uint32_t disarray_fn1_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn1_sp0 = { 16u, disarray_fn1_sp0_offsets, 1u };

static inline void disarray_fn1_frame_init(disarray_fn1_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 1u; ++i)
        storage->slots[i] = dis_value_null();
}
static inline DisGCStatus disarray_fn1_push(DisGC *gc, DisRootFrame *frame,
                                                  disarray_fn1_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    disarray_fn1_frame_init(storage);
    return dis_gc_root_push_map(gc, frame, storage->slots, &disarray_fn1_entry_map,
                                "first");
}
static inline DisGCStatus disarray_fn1_set_safepoint(DisGC *gc,
                                                               DisRootFrame *frame,
                                                               size_t safepoint_index) {
    switch (safepoint_index) {
        case 0u: return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp0);
        default: return DIS_GC_INVALID_ROOT_MAP;
    }
}
static inline DisGCStatus disarray_fn1_spill_sp0(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:items */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp0);
}

/* Required for every return/trap exit listed in the JSON plan. */
static inline DisGCStatus disarray_fn1_pop(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Use when an exception escapes this function. Catch edges inside this function do not pop. */
static inline DisGCStatus disarray_fn1_unwind(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Exit cleanup: block b0, normal_return; call disarray_fn1_pop(gc, frame) before leaving the activation. */