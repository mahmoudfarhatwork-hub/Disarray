/* Generated conservatively from Disarray MIR liveness. */
#include "disarray_abi.h"
#include <stddef.h>

/* Function <main>: stable 160-byte root spill area. */
typedef struct disarray_fn0_frame {
    DisValue slots[10];
} disarray_fn0_frame;
_Static_assert(offsetof(disarray_fn0_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn0_frame slots must be DisValue-aligned");
#define DISARRAY_FN0_SLOT_0 0u /* %v0 */
#define DISARRAY_FN0_SLOT_1 1u /* %s0 */
#define DISARRAY_FN0_SLOT_2 2u /* %v4 */
#define DISARRAY_FN0_SLOT_3 3u /* %s1 */
#define DISARRAY_FN0_SLOT_4 4u /* %v7 */
#define DISARRAY_FN0_SLOT_5 5u /* %v10 */
#define DISARRAY_FN0_SLOT_6 6u /* %v11 */
#define DISARRAY_FN0_SLOT_7 7u /* %v12 */
#define DISARRAY_FN0_SLOT_8 8u /* %v2 */
#define DISARRAY_FN0_SLOT_9 9u /* %v3 */

static const DisRootMap disarray_fn0_entry_map = { 160u, NULL, 0u };
/* _main__b0_instruction_0: b0 instruction copy at examples/rootmap_exception.dis:1; roots=1 */
static const uint32_t disarray_fn0_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp0 = { 160u, disarray_fn0_sp0_offsets, 1u };
/* _main__b1_instruction_1: b1 instruction catch_value at examples/rootmap_exception.dis:2; roots=1 */
static const uint32_t disarray_fn0_sp1_offsets[] = { 16u };
static const DisRootMap disarray_fn0_sp1 = { 160u, disarray_fn0_sp1_offsets, 1u };
/* _main__b1_instruction_2: b1 instruction copy at examples/rootmap_exception.dis:2; roots=2 */
static const uint32_t disarray_fn0_sp2_offsets[] = { 16u, 32u };
static const DisRootMap disarray_fn0_sp2 = { 160u, disarray_fn0_sp2_offsets, 2u };
/* _main__b1_instruction_3: b1 instruction call at examples/rootmap_exception.dis:5; roots=2 */
static const uint32_t disarray_fn0_sp3_offsets[] = { 16u, 48u };
static const DisRootMap disarray_fn0_sp3 = { 160u, disarray_fn0_sp3_offsets, 2u };
/* _main__b1_instruction_4: b1 instruction discard at examples/rootmap_exception.dis:5; roots=2 */
static const uint32_t disarray_fn0_sp4_offsets[] = { 48u, 64u };
static const DisRootMap disarray_fn0_sp4 = { 160u, disarray_fn0_sp4_offsets, 2u };
/* _main__b1_instruction_5: b1 instruction get_index at examples/rootmap_exception.dis:6; roots=2 */
static const uint32_t disarray_fn0_sp5_offsets[] = { 48u, 80u };
static const DisRootMap disarray_fn0_sp5 = { 160u, disarray_fn0_sp5_offsets, 2u };
/* _main__b1_instruction_6: b1 instruction call at examples/rootmap_exception.dis:6; roots=2 */
static const uint32_t disarray_fn0_sp6_offsets[] = { 48u, 96u };
static const DisRootMap disarray_fn0_sp6 = { 160u, disarray_fn0_sp6_offsets, 2u };
/* _main__b1_instruction_7: b1 instruction discard at examples/rootmap_exception.dis:6; roots=2 */
static const uint32_t disarray_fn0_sp7_offsets[] = { 48u, 112u };
static const DisRootMap disarray_fn0_sp7 = { 160u, disarray_fn0_sp7_offsets, 2u };
/* _main__b2_instruction_8: b2 instruction call at examples/rootmap_exception.dis:3; roots=2 */
static const uint32_t disarray_fn0_sp8_offsets[] = { 16u, 128u };
static const DisRootMap disarray_fn0_sp8 = { 160u, disarray_fn0_sp8_offsets, 2u };
/* _main__b4_instruction_9: b4 instruction discard at examples/rootmap_exception.dis:3; roots=1 */
static const uint32_t disarray_fn0_sp9_offsets[] = { 144u };
static const DisRootMap disarray_fn0_sp9 = { 160u, disarray_fn0_sp9_offsets, 1u };

static inline void disarray_fn0_frame_init(disarray_fn0_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 10u; ++i)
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
static inline DisGCStatus disarray_fn0_spill_sp2(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_2 /* SSA %v4 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[2u] = spill_slot_2;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp2);
}
static inline DisGCStatus disarray_fn0_spill_sp3(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_3 /* SSA %s1 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[3u] = spill_slot_3;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp3);
}
static inline DisGCStatus disarray_fn0_spill_sp4(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_4 /* SSA %v7 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[4u] = spill_slot_4;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp4);
}
static inline DisGCStatus disarray_fn0_spill_sp5(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_5 /* SSA %v10 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[5u] = spill_slot_5;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp5);
}
static inline DisGCStatus disarray_fn0_spill_sp6(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_6 /* SSA %v11 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[6u] = spill_slot_6;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp6);
}
static inline DisGCStatus disarray_fn0_spill_sp7(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_7 /* SSA %v12 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[7u] = spill_slot_7;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp7);
}
static inline DisGCStatus disarray_fn0_spill_sp8(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_8 /* SSA %v2 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[8u] = spill_slot_8;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp8);
}
static inline DisGCStatus disarray_fn0_spill_sp9(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_9 /* SSA %v3 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[9u] = spill_slot_9;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp9);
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
/* Internal catch edge b2 -> b1: retain the current frame. */