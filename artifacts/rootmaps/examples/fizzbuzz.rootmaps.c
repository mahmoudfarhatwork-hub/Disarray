/* Generated conservatively from Disarray MIR liveness. */
#include "disarray_abi.h"
#include <stddef.h>

/* Function <main>: stable 192-byte root spill area. */
typedef struct disarray_fn0_frame {
    DisValue slots[12];
} disarray_fn0_frame;
_Static_assert(offsetof(disarray_fn0_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn0_frame slots must be DisValue-aligned");
#define DISARRAY_FN0_SLOT_0 0u /* %p0 */
#define DISARRAY_FN0_SLOT_1 1u /* %v6 */
#define DISARRAY_FN0_SLOT_2 2u /* %v33 */
#define DISARRAY_FN0_SLOT_3 3u /* %v10 */
#define DISARRAY_FN0_SLOT_4 4u /* %v11 */
#define DISARRAY_FN0_SLOT_5 5u /* %v14 */
#define DISARRAY_FN0_SLOT_6 6u /* %v18 */
#define DISARRAY_FN0_SLOT_7 7u /* %v19 */
#define DISARRAY_FN0_SLOT_8 8u /* %v22 */
#define DISARRAY_FN0_SLOT_9 9u /* %v26 */
#define DISARRAY_FN0_SLOT_10 10u /* %v27 */
#define DISARRAY_FN0_SLOT_11 11u /* %v30 */

static const DisRootMap disarray_fn0_entry_map = { 192u, NULL, 0u };
/* _main__b0_instruction_0: b0 instruction copy at examples/fizzbuzz.dis:5; roots=0 */
static const DisRootMap disarray_fn0_sp0 = { 192u, NULL, 0u };
/* _main__b1_instruction_1: b1 instruction binary at examples/fizzbuzz.dis:6; roots=1 */
static const uint32_t disarray_fn0_sp1_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp1 = { 192u, disarray_fn0_sp1_offsets, 1u };
/* _main__b2_instruction_2: b2 instruction binary at examples/fizzbuzz.dis:7; roots=1 */
static const uint32_t disarray_fn0_sp2_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp2 = { 192u, disarray_fn0_sp2_offsets, 1u };
/* _main__b2_instruction_3: b2 instruction binary at examples/fizzbuzz.dis:7; roots=2 */
static const uint32_t disarray_fn0_sp3_offsets[] = { 0u, 16u };
static const DisRootMap disarray_fn0_sp3 = { 192u, disarray_fn0_sp3_offsets, 2u };
/* _main__b4_instruction_4: b4 instruction binary at examples/fizzbuzz.dis:16; roots=1 */
static const uint32_t disarray_fn0_sp4_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp4 = { 192u, disarray_fn0_sp4_offsets, 1u };
/* _main__b4_instruction_5: b4 instruction copy at examples/fizzbuzz.dis:16; roots=1 */
static const uint32_t disarray_fn0_sp5_offsets[] = { 32u };
static const DisRootMap disarray_fn0_sp5 = { 192u, disarray_fn0_sp5_offsets, 1u };
/* _main__b5_instruction_6: b5 instruction call at examples/fizzbuzz.dis:8; roots=2 */
static const uint32_t disarray_fn0_sp6_offsets[] = { 0u, 48u };
static const DisRootMap disarray_fn0_sp6 = { 192u, disarray_fn0_sp6_offsets, 2u };
/* _main__b5_instruction_7: b5 instruction discard at examples/fizzbuzz.dis:8; roots=2 */
static const uint32_t disarray_fn0_sp7_offsets[] = { 0u, 64u };
static const DisRootMap disarray_fn0_sp7 = { 192u, disarray_fn0_sp7_offsets, 2u };
/* _main__b6_instruction_8: b6 instruction binary at examples/fizzbuzz.dis:9; roots=1 */
static const uint32_t disarray_fn0_sp8_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp8 = { 192u, disarray_fn0_sp8_offsets, 1u };
/* _main__b6_instruction_9: b6 instruction binary at examples/fizzbuzz.dis:9; roots=2 */
static const uint32_t disarray_fn0_sp9_offsets[] = { 0u, 80u };
static const DisRootMap disarray_fn0_sp9 = { 192u, disarray_fn0_sp9_offsets, 2u };
/* _main__b7_instruction_10: b7 instruction call at examples/fizzbuzz.dis:10; roots=2 */
static const uint32_t disarray_fn0_sp10_offsets[] = { 0u, 96u };
static const DisRootMap disarray_fn0_sp10 = { 192u, disarray_fn0_sp10_offsets, 2u };
/* _main__b7_instruction_11: b7 instruction discard at examples/fizzbuzz.dis:10; roots=2 */
static const uint32_t disarray_fn0_sp11_offsets[] = { 0u, 112u };
static const DisRootMap disarray_fn0_sp11 = { 192u, disarray_fn0_sp11_offsets, 2u };
/* _main__b8_instruction_12: b8 instruction binary at examples/fizzbuzz.dis:11; roots=1 */
static const uint32_t disarray_fn0_sp12_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp12 = { 192u, disarray_fn0_sp12_offsets, 1u };
/* _main__b8_instruction_13: b8 instruction binary at examples/fizzbuzz.dis:11; roots=2 */
static const uint32_t disarray_fn0_sp13_offsets[] = { 0u, 128u };
static const DisRootMap disarray_fn0_sp13 = { 192u, disarray_fn0_sp13_offsets, 2u };
/* _main__b9_instruction_14: b9 instruction call at examples/fizzbuzz.dis:12; roots=2 */
static const uint32_t disarray_fn0_sp14_offsets[] = { 0u, 144u };
static const DisRootMap disarray_fn0_sp14 = { 192u, disarray_fn0_sp14_offsets, 2u };
/* _main__b9_instruction_15: b9 instruction discard at examples/fizzbuzz.dis:12; roots=2 */
static const uint32_t disarray_fn0_sp15_offsets[] = { 0u, 160u };
static const DisRootMap disarray_fn0_sp15 = { 192u, disarray_fn0_sp15_offsets, 2u };
/* _main__b10_instruction_16: b10 instruction call at examples/fizzbuzz.dis:14; roots=1 */
static const uint32_t disarray_fn0_sp16_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp16 = { 192u, disarray_fn0_sp16_offsets, 1u };
/* _main__b10_instruction_17: b10 instruction discard at examples/fizzbuzz.dis:14; roots=2 */
static const uint32_t disarray_fn0_sp17_offsets[] = { 0u, 176u };
static const DisRootMap disarray_fn0_sp17 = { 192u, disarray_fn0_sp17_offsets, 2u };

static inline void disarray_fn0_frame_init(disarray_fn0_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 12u; ++i)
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
        case 16u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp16);
        case 17u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp17);
        default: return DIS_GC_INVALID_ROOT_MAP;
    }
}
static inline DisGCStatus disarray_fn0_spill_sp0(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp0);
}
static inline DisGCStatus disarray_fn0_spill_sp1(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp1);
}
static inline DisGCStatus disarray_fn0_spill_sp2(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp2);
}
static inline DisGCStatus disarray_fn0_spill_sp3(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */, DisValue spill_slot_1 /* SSA %v6 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp3);
}
static inline DisGCStatus disarray_fn0_spill_sp4(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp4);
}
static inline DisGCStatus disarray_fn0_spill_sp5(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_2 /* SSA %v33 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[2u] = spill_slot_2;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp5);
}
static inline DisGCStatus disarray_fn0_spill_sp6(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */, DisValue spill_slot_3 /* SSA %v10 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[3u] = spill_slot_3;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp6);
}
static inline DisGCStatus disarray_fn0_spill_sp7(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */, DisValue spill_slot_4 /* SSA %v11 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[4u] = spill_slot_4;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp7);
}
static inline DisGCStatus disarray_fn0_spill_sp8(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp8);
}
static inline DisGCStatus disarray_fn0_spill_sp9(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */, DisValue spill_slot_5 /* SSA %v14 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[5u] = spill_slot_5;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp9);
}
static inline DisGCStatus disarray_fn0_spill_sp10(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */, DisValue spill_slot_6 /* SSA %v18 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[6u] = spill_slot_6;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp10);
}
static inline DisGCStatus disarray_fn0_spill_sp11(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */, DisValue spill_slot_7 /* SSA %v19 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[7u] = spill_slot_7;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp11);
}
static inline DisGCStatus disarray_fn0_spill_sp12(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp12);
}
static inline DisGCStatus disarray_fn0_spill_sp13(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */, DisValue spill_slot_8 /* SSA %v22 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[8u] = spill_slot_8;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp13);
}
static inline DisGCStatus disarray_fn0_spill_sp14(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */, DisValue spill_slot_9 /* SSA %v26 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[9u] = spill_slot_9;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp14);
}
static inline DisGCStatus disarray_fn0_spill_sp15(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */, DisValue spill_slot_10 /* SSA %v27 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[10u] = spill_slot_10;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp15);
}
static inline DisGCStatus disarray_fn0_spill_sp16(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp16);
}
static inline DisGCStatus disarray_fn0_spill_sp17(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_0 /* SSA %p0 */, DisValue spill_slot_11 /* SSA %v30 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[11u] = spill_slot_11;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp17);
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