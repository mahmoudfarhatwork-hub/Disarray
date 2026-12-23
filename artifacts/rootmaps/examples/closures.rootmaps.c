/* Generated conservatively from Disarray MIR liveness. */
#include "disarray_abi.h"
#include <stddef.h>

/* Function <main>: stable 512-byte root spill area. */
typedef struct disarray_fn0_frame {
    DisValue slots[32];
} disarray_fn0_frame;
_Static_assert(offsetof(disarray_fn0_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn0_frame slots must be DisValue-aligned");
#define DISARRAY_FN0_SLOT_0 0u /* %v0 */
#define DISARRAY_FN0_SLOT_1 1u /* %s0 */
#define DISARRAY_FN0_SLOT_2 2u /* %v3 */
#define DISARRAY_FN0_SLOT_3 3u /* %s1 */
#define DISARRAY_FN0_SLOT_4 4u /* %v6 */
#define DISARRAY_FN0_SLOT_5 5u /* %s2 */
#define DISARRAY_FN0_SLOT_6 6u /* %v10 */
#define DISARRAY_FN0_SLOT_7 7u /* %v11 */
#define DISARRAY_FN0_SLOT_8 8u /* %v15 */
#define DISARRAY_FN0_SLOT_9 9u /* %v16 */
#define DISARRAY_FN0_SLOT_10 10u /* %v17 */
#define DISARRAY_FN0_SLOT_11 11u /* %s3 */
#define DISARRAY_FN0_SLOT_12 12u /* %v18 */
#define DISARRAY_FN0_SLOT_13 13u /* %s4 */
#define DISARRAY_FN0_SLOT_14 14u /* %v24 */
#define DISARRAY_FN0_SLOT_15 15u /* %s5 */
#define DISARRAY_FN0_SLOT_16 16u /* %v26 */
#define DISARRAY_FN0_SLOT_17 17u /* %v30 */
#define DISARRAY_FN0_SLOT_18 18u /* %v31 */
#define DISARRAY_FN0_SLOT_19 19u /* %v33 */
#define DISARRAY_FN0_SLOT_20 20u /* %v37 */
#define DISARRAY_FN0_SLOT_21 21u /* %v38 */
#define DISARRAY_FN0_SLOT_22 22u /* %v39 */
#define DISARRAY_FN0_SLOT_23 23u /* %s6 */
#define DISARRAY_FN0_SLOT_24 24u /* %v41 */
#define DISARRAY_FN0_SLOT_25 25u /* %v45 */
#define DISARRAY_FN0_SLOT_26 26u /* %v46 */
#define DISARRAY_FN0_SLOT_27 27u /* %v47 */
#define DISARRAY_FN0_SLOT_28 28u /* %s7 */
#define DISARRAY_FN0_SLOT_29 29u /* %v49 */
#define DISARRAY_FN0_SLOT_30 30u /* %v54 */
#define DISARRAY_FN0_SLOT_31 31u /* %v55 */

static const DisRootMap disarray_fn0_entry_map = { 512u, NULL, 0u };
/* _main__b0_instruction_0: b0 instruction copy at examples/closures.dis:5; roots=1 */
static const uint32_t disarray_fn0_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp0 = { 512u, disarray_fn0_sp0_offsets, 1u };
/* _main__b0_instruction_1: b0 instruction call at examples/closures.dis:10; roots=1 */
static const uint32_t disarray_fn0_sp1_offsets[] = { 16u };
static const DisRootMap disarray_fn0_sp1 = { 512u, disarray_fn0_sp1_offsets, 1u };
/* _main__b0_instruction_2: b0 instruction copy at examples/closures.dis:10; roots=2 */
static const uint32_t disarray_fn0_sp2_offsets[] = { 16u, 32u };
static const DisRootMap disarray_fn0_sp2 = { 512u, disarray_fn0_sp2_offsets, 2u };
/* _main__b0_instruction_3: b0 instruction call at examples/closures.dis:11; roots=2 */
static const uint32_t disarray_fn0_sp3_offsets[] = { 16u, 48u };
static const DisRootMap disarray_fn0_sp3 = { 512u, disarray_fn0_sp3_offsets, 2u };
/* _main__b0_instruction_4: b0 instruction copy at examples/closures.dis:11; roots=2 */
static const uint32_t disarray_fn0_sp4_offsets[] = { 48u, 64u };
static const DisRootMap disarray_fn0_sp4 = { 512u, disarray_fn0_sp4_offsets, 2u };
/* _main__b0_instruction_5: b0 instruction call at examples/closures.dis:12; roots=2 */
static const uint32_t disarray_fn0_sp5_offsets[] = { 48u, 80u };
static const DisRootMap disarray_fn0_sp5 = { 512u, disarray_fn0_sp5_offsets, 2u };
/* _main__b0_instruction_6: b0 instruction call at examples/closures.dis:12; roots=2 */
static const uint32_t disarray_fn0_sp6_offsets[] = { 80u, 96u };
static const DisRootMap disarray_fn0_sp6 = { 512u, disarray_fn0_sp6_offsets, 2u };
/* _main__b0_instruction_7: b0 instruction discard at examples/closures.dis:12; roots=2 */
static const uint32_t disarray_fn0_sp7_offsets[] = { 80u, 112u };
static const DisRootMap disarray_fn0_sp7 = { 512u, disarray_fn0_sp7_offsets, 2u };
/* _main__b0_instruction_8: b0 instruction call at examples/closures.dis:13; roots=1 */
static const uint32_t disarray_fn0_sp8_offsets[] = { 80u };
static const DisRootMap disarray_fn0_sp8 = { 512u, disarray_fn0_sp8_offsets, 1u };
/* _main__b0_instruction_9: b0 instruction call at examples/closures.dis:13; roots=1 */
static const uint32_t disarray_fn0_sp9_offsets[] = { 128u };
static const DisRootMap disarray_fn0_sp9 = { 512u, disarray_fn0_sp9_offsets, 1u };
/* _main__b0_instruction_10: b0 instruction discard at examples/closures.dis:13; roots=1 */
static const uint32_t disarray_fn0_sp10_offsets[] = { 144u };
static const DisRootMap disarray_fn0_sp10 = { 512u, disarray_fn0_sp10_offsets, 1u };
/* _main__b0_instruction_11: b0 instruction copy at examples/closures.dis:15; roots=1 */
static const uint32_t disarray_fn0_sp11_offsets[] = { 160u };
static const DisRootMap disarray_fn0_sp11 = { 512u, disarray_fn0_sp11_offsets, 1u };
/* _main__b0_instruction_12: b0 instruction copy at examples/closures.dis:16; roots=2 */
static const uint32_t disarray_fn0_sp12_offsets[] = { 176u, 192u };
static const DisRootMap disarray_fn0_sp12 = { 512u, disarray_fn0_sp12_offsets, 2u };
/* _main__b0_instruction_13: b0 instruction make_list at examples/closures.dis:18; roots=2 */
static const uint32_t disarray_fn0_sp13_offsets[] = { 176u, 208u };
static const DisRootMap disarray_fn0_sp13 = { 512u, disarray_fn0_sp13_offsets, 2u };
/* _main__b0_instruction_14: b0 instruction copy at examples/closures.dis:18; roots=3 */
static const uint32_t disarray_fn0_sp14_offsets[] = { 176u, 208u, 224u };
static const DisRootMap disarray_fn0_sp14 = { 512u, disarray_fn0_sp14_offsets, 3u };
/* _main__b0_instruction_15: b0 instruction call at examples/closures.dis:19; roots=4 */
static const uint32_t disarray_fn0_sp15_offsets[] = { 176u, 208u, 240u, 256u };
static const DisRootMap disarray_fn0_sp15 = { 512u, disarray_fn0_sp15_offsets, 4u };
/* _main__b0_instruction_16: b0 instruction call at examples/closures.dis:19; roots=4 */
static const uint32_t disarray_fn0_sp16_offsets[] = { 208u, 240u, 256u, 272u };
static const DisRootMap disarray_fn0_sp16 = { 512u, disarray_fn0_sp16_offsets, 4u };
/* _main__b0_instruction_17: b0 instruction discard at examples/closures.dis:19; roots=3 */
static const uint32_t disarray_fn0_sp17_offsets[] = { 208u, 240u, 288u };
static const DisRootMap disarray_fn0_sp17 = { 512u, disarray_fn0_sp17_offsets, 3u };
/* _main__b0_instruction_18: b0 instruction call at examples/closures.dis:20; roots=3 */
static const uint32_t disarray_fn0_sp18_offsets[] = { 208u, 240u, 304u };
static const DisRootMap disarray_fn0_sp18 = { 512u, disarray_fn0_sp18_offsets, 3u };
/* _main__b0_instruction_19: b0 instruction call at examples/closures.dis:20; roots=3 */
static const uint32_t disarray_fn0_sp19_offsets[] = { 240u, 304u, 320u };
static const DisRootMap disarray_fn0_sp19 = { 512u, disarray_fn0_sp19_offsets, 3u };
/* _main__b0_instruction_20: b0 instruction discard at examples/closures.dis:20; roots=2 */
static const uint32_t disarray_fn0_sp20_offsets[] = { 240u, 336u };
static const DisRootMap disarray_fn0_sp20 = { 512u, disarray_fn0_sp20_offsets, 2u };
/* _main__b0_instruction_21: b0 instruction copy at examples/closures.dis:22; roots=2 */
static const uint32_t disarray_fn0_sp21_offsets[] = { 240u, 352u };
static const DisRootMap disarray_fn0_sp21 = { 512u, disarray_fn0_sp21_offsets, 2u };
/* _main__b0_instruction_22: b0 instruction call at examples/closures.dis:23; roots=3 */
static const uint32_t disarray_fn0_sp22_offsets[] = { 240u, 368u, 384u };
static const DisRootMap disarray_fn0_sp22 = { 512u, disarray_fn0_sp22_offsets, 3u };
/* _main__b0_instruction_23: b0 instruction call at examples/closures.dis:23; roots=3 */
static const uint32_t disarray_fn0_sp23_offsets[] = { 240u, 384u, 400u };
static const DisRootMap disarray_fn0_sp23 = { 512u, disarray_fn0_sp23_offsets, 3u };
/* _main__b0_instruction_24: b0 instruction discard at examples/closures.dis:23; roots=2 */
static const uint32_t disarray_fn0_sp24_offsets[] = { 240u, 416u };
static const DisRootMap disarray_fn0_sp24 = { 512u, disarray_fn0_sp24_offsets, 2u };
/* _main__b0_instruction_25: b0 instruction copy at examples/closures.dis:25; roots=2 */
static const uint32_t disarray_fn0_sp25_offsets[] = { 240u, 432u };
static const DisRootMap disarray_fn0_sp25 = { 512u, disarray_fn0_sp25_offsets, 2u };
/* _main__b0_instruction_26: b0 instruction call at examples/closures.dis:26; roots=3 */
static const uint32_t disarray_fn0_sp26_offsets[] = { 240u, 448u, 464u };
static const DisRootMap disarray_fn0_sp26 = { 512u, disarray_fn0_sp26_offsets, 3u };
/* _main__b0_instruction_27: b0 instruction call at examples/closures.dis:26; roots=2 */
static const uint32_t disarray_fn0_sp27_offsets[] = { 464u, 480u };
static const DisRootMap disarray_fn0_sp27 = { 512u, disarray_fn0_sp27_offsets, 2u };
/* _main__b0_instruction_28: b0 instruction discard at examples/closures.dis:26; roots=1 */
static const uint32_t disarray_fn0_sp28_offsets[] = { 496u };
static const DisRootMap disarray_fn0_sp28 = { 512u, disarray_fn0_sp28_offsets, 1u };

static inline void disarray_fn0_frame_init(disarray_fn0_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 32u; ++i)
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
        case 18u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp18);
        case 19u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp19);
        case 20u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp20);
        case 21u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp21);
        case 22u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp22);
        case 23u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp23);
        case 24u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp24);
        case 25u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp25);
        case 26u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp26);
        case 27u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp27);
        case 28u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp28);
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
static inline DisGCStatus disarray_fn0_spill_sp2(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_2 /* SSA %v3 */) {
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
static inline DisGCStatus disarray_fn0_spill_sp4(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_4 /* SSA %v6 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[4u] = spill_slot_4;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp4);
}
static inline DisGCStatus disarray_fn0_spill_sp5(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_5 /* SSA %s2 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[5u] = spill_slot_5;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp5);
}
static inline DisGCStatus disarray_fn0_spill_sp6(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_5 /* SSA %s2 */, DisValue spill_slot_6 /* SSA %v10 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[5u] = spill_slot_5;
    storage->slots[6u] = spill_slot_6;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp6);
}
static inline DisGCStatus disarray_fn0_spill_sp7(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_5 /* SSA %s2 */, DisValue spill_slot_7 /* SSA %v11 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[5u] = spill_slot_5;
    storage->slots[7u] = spill_slot_7;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp7);
}
static inline DisGCStatus disarray_fn0_spill_sp8(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_5 /* SSA %s2 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[5u] = spill_slot_5;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp8);
}
static inline DisGCStatus disarray_fn0_spill_sp9(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_8 /* SSA %v15 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[8u] = spill_slot_8;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp9);
}
static inline DisGCStatus disarray_fn0_spill_sp10(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_9 /* SSA %v16 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[9u] = spill_slot_9;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp10);
}
static inline DisGCStatus disarray_fn0_spill_sp11(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_10 /* SSA %v17 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[10u] = spill_slot_10;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp11);
}
static inline DisGCStatus disarray_fn0_spill_sp12(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_11 /* SSA %s3 */, DisValue spill_slot_12 /* SSA %v18 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[11u] = spill_slot_11;
    storage->slots[12u] = spill_slot_12;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp12);
}
static inline DisGCStatus disarray_fn0_spill_sp13(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_11 /* SSA %s3 */, DisValue spill_slot_13 /* SSA %s4 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[11u] = spill_slot_11;
    storage->slots[13u] = spill_slot_13;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp13);
}
static inline DisGCStatus disarray_fn0_spill_sp14(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_11 /* SSA %s3 */, DisValue spill_slot_13 /* SSA %s4 */, DisValue spill_slot_14 /* SSA %v24 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[11u] = spill_slot_11;
    storage->slots[13u] = spill_slot_13;
    storage->slots[14u] = spill_slot_14;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp14);
}
static inline DisGCStatus disarray_fn0_spill_sp15(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_11 /* SSA %s3 */, DisValue spill_slot_13 /* SSA %s4 */, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_16 /* SSA %v26 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[11u] = spill_slot_11;
    storage->slots[13u] = spill_slot_13;
    storage->slots[15u] = spill_slot_15;
    storage->slots[16u] = spill_slot_16;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp15);
}
static inline DisGCStatus disarray_fn0_spill_sp16(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_13 /* SSA %s4 */, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_16 /* SSA %v26 */, DisValue spill_slot_17 /* SSA %v30 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[13u] = spill_slot_13;
    storage->slots[15u] = spill_slot_15;
    storage->slots[16u] = spill_slot_16;
    storage->slots[17u] = spill_slot_17;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp16);
}
static inline DisGCStatus disarray_fn0_spill_sp17(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_13 /* SSA %s4 */, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_18 /* SSA %v31 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[13u] = spill_slot_13;
    storage->slots[15u] = spill_slot_15;
    storage->slots[18u] = spill_slot_18;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp17);
}
static inline DisGCStatus disarray_fn0_spill_sp18(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_13 /* SSA %s4 */, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_19 /* SSA %v33 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[13u] = spill_slot_13;
    storage->slots[15u] = spill_slot_15;
    storage->slots[19u] = spill_slot_19;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp18);
}
static inline DisGCStatus disarray_fn0_spill_sp19(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_19 /* SSA %v33 */, DisValue spill_slot_20 /* SSA %v37 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[15u] = spill_slot_15;
    storage->slots[19u] = spill_slot_19;
    storage->slots[20u] = spill_slot_20;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp19);
}
static inline DisGCStatus disarray_fn0_spill_sp20(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_21 /* SSA %v38 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[15u] = spill_slot_15;
    storage->slots[21u] = spill_slot_21;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp20);
}
static inline DisGCStatus disarray_fn0_spill_sp21(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_22 /* SSA %v39 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[15u] = spill_slot_15;
    storage->slots[22u] = spill_slot_22;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp21);
}
static inline DisGCStatus disarray_fn0_spill_sp22(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_23 /* SSA %s6 */, DisValue spill_slot_24 /* SSA %v41 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[15u] = spill_slot_15;
    storage->slots[23u] = spill_slot_23;
    storage->slots[24u] = spill_slot_24;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp22);
}
static inline DisGCStatus disarray_fn0_spill_sp23(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_24 /* SSA %v41 */, DisValue spill_slot_25 /* SSA %v45 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[15u] = spill_slot_15;
    storage->slots[24u] = spill_slot_24;
    storage->slots[25u] = spill_slot_25;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp23);
}
static inline DisGCStatus disarray_fn0_spill_sp24(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_26 /* SSA %v46 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[15u] = spill_slot_15;
    storage->slots[26u] = spill_slot_26;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp24);
}
static inline DisGCStatus disarray_fn0_spill_sp25(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_27 /* SSA %v47 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[15u] = spill_slot_15;
    storage->slots[27u] = spill_slot_27;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp25);
}
static inline DisGCStatus disarray_fn0_spill_sp26(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_15 /* SSA %s5 */, DisValue spill_slot_28 /* SSA %s7 */, DisValue spill_slot_29 /* SSA %v49 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[15u] = spill_slot_15;
    storage->slots[28u] = spill_slot_28;
    storage->slots[29u] = spill_slot_29;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp26);
}
static inline DisGCStatus disarray_fn0_spill_sp27(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_29 /* SSA %v49 */, DisValue spill_slot_30 /* SSA %v54 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[29u] = spill_slot_29;
    storage->slots[30u] = spill_slot_30;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp27);
}
static inline DisGCStatus disarray_fn0_spill_sp28(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_31 /* SSA %v55 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[31u] = spill_slot_31;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp28);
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

/* Function make_adder::add: stable 32-byte root spill area. */
typedef struct disarray_fn1_frame {
    DisValue slots[2];
} disarray_fn1_frame;
_Static_assert(offsetof(disarray_fn1_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn1_frame slots must be DisValue-aligned");
#define DISARRAY_FN1_SLOT_0 0u /* %arg:x */
#define DISARRAY_FN1_SLOT_1 1u /* %capture:n */

static const DisRootMap disarray_fn1_entry_map = { 32u, NULL, 0u };
/* make_adder__add_b0_instruction_0: b0 instruction binary at examples/closures.dis:6; roots=2 */
static const uint32_t disarray_fn1_sp0_offsets[] = { 0u, 16u };
static const DisRootMap disarray_fn1_sp0 = { 32u, disarray_fn1_sp0_offsets, 2u };

static inline void disarray_fn1_frame_init(disarray_fn1_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 2u; ++i)
        storage->slots[i] = dis_value_null();
}
static inline DisGCStatus disarray_fn1_push(DisGC *gc, DisRootFrame *frame,
                                                  disarray_fn1_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    disarray_fn1_frame_init(storage);
    return dis_gc_root_push_map(gc, frame, storage->slots, &disarray_fn1_entry_map,
                                "make_adder::add");
}
static inline DisGCStatus disarray_fn1_set_safepoint(DisGC *gc,
                                                               DisRootFrame *frame,
                                                               size_t safepoint_index) {
    switch (safepoint_index) {
        case 0u: return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp0);
        default: return DIS_GC_INVALID_ROOT_MAP;
    }
}
static inline DisGCStatus disarray_fn1_spill_sp0(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:x */, DisValue spill_slot_1 /* SSA %capture:n */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[1u] = spill_slot_1;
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

/* Function make_adder: stable 32-byte root spill area. */
typedef struct disarray_fn2_frame {
    DisValue slots[2];
} disarray_fn2_frame;
_Static_assert(offsetof(disarray_fn2_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn2_frame slots must be DisValue-aligned");
#define DISARRAY_FN2_SLOT_0 0u /* %arg:n */
#define DISARRAY_FN2_SLOT_1 1u /* %v1 */

static const DisRootMap disarray_fn2_entry_map = { 32u, NULL, 0u };
/* make_adder_b0_instruction_0: b0 instruction make_closure at examples/closures.dis:6; roots=1 */
static const uint32_t disarray_fn2_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn2_sp0 = { 32u, disarray_fn2_sp0_offsets, 1u };
/* make_adder_b0_instruction_1: b0 instruction copy at examples/closures.dis:6; roots=1 */
static const uint32_t disarray_fn2_sp1_offsets[] = { 16u };
static const DisRootMap disarray_fn2_sp1 = { 32u, disarray_fn2_sp1_offsets, 1u };

static inline void disarray_fn2_frame_init(disarray_fn2_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 2u; ++i)
        storage->slots[i] = dis_value_null();
}
static inline DisGCStatus disarray_fn2_push(DisGC *gc, DisRootFrame *frame,
                                                  disarray_fn2_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    disarray_fn2_frame_init(storage);
    return dis_gc_root_push_map(gc, frame, storage->slots, &disarray_fn2_entry_map,
                                "make_adder");
}
static inline DisGCStatus disarray_fn2_set_safepoint(DisGC *gc,
                                                               DisRootFrame *frame,
                                                               size_t safepoint_index) {
    switch (safepoint_index) {
        case 0u: return dis_gc_root_update_map(gc, frame, &disarray_fn2_sp0);
        case 1u: return dis_gc_root_update_map(gc, frame, &disarray_fn2_sp1);
        default: return DIS_GC_INVALID_ROOT_MAP;
    }
}
static inline DisGCStatus disarray_fn2_spill_sp0(DisGC *gc, DisRootFrame *frame, disarray_fn2_frame *storage, DisValue spill_slot_0 /* SSA %arg:n */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn2_sp0);
}
static inline DisGCStatus disarray_fn2_spill_sp1(DisGC *gc, DisRootFrame *frame, disarray_fn2_frame *storage, DisValue spill_slot_1 /* SSA %v1 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn2_sp1);
}

/* Required for every return/trap exit listed in the JSON plan. */
static inline DisGCStatus disarray_fn2_pop(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Use when an exception escapes this function. Catch edges inside this function do not pop. */
static inline DisGCStatus disarray_fn2_unwind(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Exit cleanup: block b0, normal_return; call disarray_fn2_pop(gc, frame) before leaving the activation. */

/* Function square: stable 16-byte root spill area. */
typedef struct disarray_fn3_frame {
    DisValue slots[1];
} disarray_fn3_frame;
_Static_assert(offsetof(disarray_fn3_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn3_frame slots must be DisValue-aligned");
#define DISARRAY_FN3_SLOT_0 0u /* %arg:x */

static const DisRootMap disarray_fn3_entry_map = { 16u, NULL, 0u };
/* square_b0_instruction_0: b0 instruction binary at examples/closures.dis:15; roots=1 */
static const uint32_t disarray_fn3_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn3_sp0 = { 16u, disarray_fn3_sp0_offsets, 1u };

static inline void disarray_fn3_frame_init(disarray_fn3_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 1u; ++i)
        storage->slots[i] = dis_value_null();
}
static inline DisGCStatus disarray_fn3_push(DisGC *gc, DisRootFrame *frame,
                                                  disarray_fn3_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    disarray_fn3_frame_init(storage);
    return dis_gc_root_push_map(gc, frame, storage->slots, &disarray_fn3_entry_map,
                                "square");
}
static inline DisGCStatus disarray_fn3_set_safepoint(DisGC *gc,
                                                               DisRootFrame *frame,
                                                               size_t safepoint_index) {
    switch (safepoint_index) {
        case 0u: return dis_gc_root_update_map(gc, frame, &disarray_fn3_sp0);
        default: return DIS_GC_INVALID_ROOT_MAP;
    }
}
static inline DisGCStatus disarray_fn3_spill_sp0(DisGC *gc, DisRootFrame *frame, disarray_fn3_frame *storage, DisValue spill_slot_0 /* SSA %arg:x */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn3_sp0);
}

/* Required for every return/trap exit listed in the JSON plan. */
static inline DisGCStatus disarray_fn3_pop(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Use when an exception escapes this function. Catch edges inside this function do not pop. */
static inline DisGCStatus disarray_fn3_unwind(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Exit cleanup: block b0, normal_return; call disarray_fn3_pop(gc, frame) before leaving the activation. */

/* Function cube: stable 32-byte root spill area. */
typedef struct disarray_fn4_frame {
    DisValue slots[2];
} disarray_fn4_frame;
_Static_assert(offsetof(disarray_fn4_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn4_frame slots must be DisValue-aligned");
#define DISARRAY_FN4_SLOT_0 0u /* %arg:x */
#define DISARRAY_FN4_SLOT_1 1u /* %v2 */

static const DisRootMap disarray_fn4_entry_map = { 32u, NULL, 0u };
/* cube_b0_instruction_0: b0 instruction binary at examples/closures.dis:16; roots=1 */
static const uint32_t disarray_fn4_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn4_sp0 = { 32u, disarray_fn4_sp0_offsets, 1u };
/* cube_b0_instruction_1: b0 instruction binary at examples/closures.dis:16; roots=2 */
static const uint32_t disarray_fn4_sp1_offsets[] = { 0u, 16u };
static const DisRootMap disarray_fn4_sp1 = { 32u, disarray_fn4_sp1_offsets, 2u };

static inline void disarray_fn4_frame_init(disarray_fn4_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 2u; ++i)
        storage->slots[i] = dis_value_null();
}
static inline DisGCStatus disarray_fn4_push(DisGC *gc, DisRootFrame *frame,
                                                  disarray_fn4_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    disarray_fn4_frame_init(storage);
    return dis_gc_root_push_map(gc, frame, storage->slots, &disarray_fn4_entry_map,
                                "cube");
}
static inline DisGCStatus disarray_fn4_set_safepoint(DisGC *gc,
                                                               DisRootFrame *frame,
                                                               size_t safepoint_index) {
    switch (safepoint_index) {
        case 0u: return dis_gc_root_update_map(gc, frame, &disarray_fn4_sp0);
        case 1u: return dis_gc_root_update_map(gc, frame, &disarray_fn4_sp1);
        default: return DIS_GC_INVALID_ROOT_MAP;
    }
}
static inline DisGCStatus disarray_fn4_spill_sp0(DisGC *gc, DisRootFrame *frame, disarray_fn4_frame *storage, DisValue spill_slot_0 /* SSA %arg:x */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn4_sp0);
}
static inline DisGCStatus disarray_fn4_spill_sp1(DisGC *gc, DisRootFrame *frame, disarray_fn4_frame *storage, DisValue spill_slot_0 /* SSA %arg:x */, DisValue spill_slot_1 /* SSA %v2 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn4_sp1);
}

/* Required for every return/trap exit listed in the JSON plan. */
static inline DisGCStatus disarray_fn4_pop(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Use when an exception escapes this function. Catch edges inside this function do not pop. */
static inline DisGCStatus disarray_fn4_unwind(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Exit cleanup: block b0, normal_return; call disarray_fn4_pop(gc, frame) before leaving the activation. */

/* Function is_even: stable 32-byte root spill area. */
typedef struct disarray_fn5_frame {
    DisValue slots[2];
} disarray_fn5_frame;
_Static_assert(offsetof(disarray_fn5_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn5_frame slots must be DisValue-aligned");
#define DISARRAY_FN5_SLOT_0 0u /* %arg:x */
#define DISARRAY_FN5_SLOT_1 1u /* %v2 */

static const DisRootMap disarray_fn5_entry_map = { 32u, NULL, 0u };
/* is_even_b0_instruction_0: b0 instruction binary at examples/closures.dis:22; roots=1 */
static const uint32_t disarray_fn5_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn5_sp0 = { 32u, disarray_fn5_sp0_offsets, 1u };
/* is_even_b0_instruction_1: b0 instruction binary at examples/closures.dis:22; roots=1 */
static const uint32_t disarray_fn5_sp1_offsets[] = { 16u };
static const DisRootMap disarray_fn5_sp1 = { 32u, disarray_fn5_sp1_offsets, 1u };

static inline void disarray_fn5_frame_init(disarray_fn5_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 2u; ++i)
        storage->slots[i] = dis_value_null();
}
static inline DisGCStatus disarray_fn5_push(DisGC *gc, DisRootFrame *frame,
                                                  disarray_fn5_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    disarray_fn5_frame_init(storage);
    return dis_gc_root_push_map(gc, frame, storage->slots, &disarray_fn5_entry_map,
                                "is_even");
}
static inline DisGCStatus disarray_fn5_set_safepoint(DisGC *gc,
                                                               DisRootFrame *frame,
                                                               size_t safepoint_index) {
    switch (safepoint_index) {
        case 0u: return dis_gc_root_update_map(gc, frame, &disarray_fn5_sp0);
        case 1u: return dis_gc_root_update_map(gc, frame, &disarray_fn5_sp1);
        default: return DIS_GC_INVALID_ROOT_MAP;
    }
}
static inline DisGCStatus disarray_fn5_spill_sp0(DisGC *gc, DisRootFrame *frame, disarray_fn5_frame *storage, DisValue spill_slot_0 /* SSA %arg:x */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    return dis_gc_root_update_map(gc, frame, &disarray_fn5_sp0);
}
static inline DisGCStatus disarray_fn5_spill_sp1(DisGC *gc, DisRootFrame *frame, disarray_fn5_frame *storage, DisValue spill_slot_1 /* SSA %v2 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn5_sp1);
}

/* Required for every return/trap exit listed in the JSON plan. */
static inline DisGCStatus disarray_fn5_pop(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Use when an exception escapes this function. Catch edges inside this function do not pop. */
static inline DisGCStatus disarray_fn5_unwind(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Exit cleanup: block b0, normal_return; call disarray_fn5_pop(gc, frame) before leaving the activation. */

/* Function add: stable 32-byte root spill area. */
typedef struct disarray_fn6_frame {
    DisValue slots[2];
} disarray_fn6_frame;
_Static_assert(offsetof(disarray_fn6_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn6_frame slots must be DisValue-aligned");
#define DISARRAY_FN6_SLOT_0 0u /* %arg:a */
#define DISARRAY_FN6_SLOT_1 1u /* %arg:b */

static const DisRootMap disarray_fn6_entry_map = { 32u, NULL, 0u };
/* add_b0_instruction_0: b0 instruction binary at examples/closures.dis:25; roots=2 */
static const uint32_t disarray_fn6_sp0_offsets[] = { 0u, 16u };
static const DisRootMap disarray_fn6_sp0 = { 32u, disarray_fn6_sp0_offsets, 2u };

static inline void disarray_fn6_frame_init(disarray_fn6_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 2u; ++i)
        storage->slots[i] = dis_value_null();
}
static inline DisGCStatus disarray_fn6_push(DisGC *gc, DisRootFrame *frame,
                                                  disarray_fn6_frame *storage) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    disarray_fn6_frame_init(storage);
    return dis_gc_root_push_map(gc, frame, storage->slots, &disarray_fn6_entry_map,
                                "add");
}
static inline DisGCStatus disarray_fn6_set_safepoint(DisGC *gc,
                                                               DisRootFrame *frame,
                                                               size_t safepoint_index) {
    switch (safepoint_index) {
        case 0u: return dis_gc_root_update_map(gc, frame, &disarray_fn6_sp0);
        default: return DIS_GC_INVALID_ROOT_MAP;
    }
}
static inline DisGCStatus disarray_fn6_spill_sp0(DisGC *gc, DisRootFrame *frame, disarray_fn6_frame *storage, DisValue spill_slot_0 /* SSA %arg:a */, DisValue spill_slot_1 /* SSA %arg:b */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn6_sp0);
}

/* Required for every return/trap exit listed in the JSON plan. */
static inline DisGCStatus disarray_fn6_pop(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Use when an exception escapes this function. Catch edges inside this function do not pop. */
static inline DisGCStatus disarray_fn6_unwind(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Exit cleanup: block b0, normal_return; call disarray_fn6_pop(gc, frame) before leaving the activation. */