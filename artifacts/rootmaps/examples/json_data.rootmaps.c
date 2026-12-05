/* Generated conservatively from Disarray MIR liveness. */
#include "disarray_abi.h"
#include <stddef.h>

/* Function <main>: stable 704-byte root spill area. */
typedef struct disarray_fn0_frame {
    DisValue slots[44];
} disarray_fn0_frame;
_Static_assert(offsetof(disarray_fn0_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn0_frame slots must be DisValue-aligned");
#define DISARRAY_FN0_SLOT_0 0u /* %v0 */
#define DISARRAY_FN0_SLOT_1 1u /* %s0 */
#define DISARRAY_FN0_SLOT_2 2u /* %v3 */
#define DISARRAY_FN0_SLOT_3 3u /* %s1 */
#define DISARRAY_FN0_SLOT_4 4u /* %v5 */
#define DISARRAY_FN0_SLOT_5 5u /* %v8 */
#define DISARRAY_FN0_SLOT_6 6u /* %v9 */
#define DISARRAY_FN0_SLOT_7 7u /* %v10 */
#define DISARRAY_FN0_SLOT_8 8u /* %v11 */
#define DISARRAY_FN0_SLOT_9 9u /* %v13 */
#define DISARRAY_FN0_SLOT_10 10u /* %v14 */
#define DISARRAY_FN0_SLOT_11 11u /* %v15 */
#define DISARRAY_FN0_SLOT_12 12u /* %p0 */
#define DISARRAY_FN0_SLOT_13 13u /* %v17 */
#define DISARRAY_FN0_SLOT_14 14u /* %s2 */
#define DISARRAY_FN0_SLOT_15 15u /* %v20 */
#define DISARRAY_FN0_SLOT_16 16u /* %v21 */
#define DISARRAY_FN0_SLOT_17 17u /* %v22 */
#define DISARRAY_FN0_SLOT_18 18u /* %v24 */
#define DISARRAY_FN0_SLOT_19 19u /* %v25 */
#define DISARRAY_FN0_SLOT_20 20u /* %v26 */
#define DISARRAY_FN0_SLOT_21 21u /* %v27 */
#define DISARRAY_FN0_SLOT_22 22u /* %v28 */
#define DISARRAY_FN0_SLOT_23 23u /* %s3 */
#define DISARRAY_FN0_SLOT_24 24u /* %v30 */
#define DISARRAY_FN0_SLOT_25 25u /* %v31 */
#define DISARRAY_FN0_SLOT_26 26u /* %v32 */
#define DISARRAY_FN0_SLOT_27 27u /* %v34 */
#define DISARRAY_FN0_SLOT_28 28u /* %s4 */
#define DISARRAY_FN0_SLOT_29 29u /* %v38 */
#define DISARRAY_FN0_SLOT_30 30u /* %v39 */
#define DISARRAY_FN0_SLOT_31 31u /* %v40 */
#define DISARRAY_FN0_SLOT_32 32u /* %v42 */
#define DISARRAY_FN0_SLOT_33 33u /* %v45 */
#define DISARRAY_FN0_SLOT_34 34u /* %v46 */
#define DISARRAY_FN0_SLOT_35 35u /* %v47 */
#define DISARRAY_FN0_SLOT_36 36u /* %v48 */
#define DISARRAY_FN0_SLOT_37 37u /* %v51 */
#define DISARRAY_FN0_SLOT_38 38u /* %v52 */
#define DISARRAY_FN0_SLOT_39 39u /* %v54 */
#define DISARRAY_FN0_SLOT_40 40u /* %s5 */
#define DISARRAY_FN0_SLOT_41 41u /* %v56 */
#define DISARRAY_FN0_SLOT_42 42u /* %v59 */
#define DISARRAY_FN0_SLOT_43 43u /* %v60 */

static const DisRootMap disarray_fn0_entry_map = { 704u, NULL, 0u };
/* _main__b0_instruction_0: b0 instruction copy at examples/json_data.dis:5; roots=1 */
static const uint32_t disarray_fn0_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp0 = { 704u, disarray_fn0_sp0_offsets, 1u };
/* _main__b0_instruction_1: b0 instruction call at examples/json_data.dis:6; roots=1 */
static const uint32_t disarray_fn0_sp1_offsets[] = { 16u };
static const DisRootMap disarray_fn0_sp1 = { 704u, disarray_fn0_sp1_offsets, 1u };
/* _main__b0_instruction_2: b0 instruction copy at examples/json_data.dis:6; roots=1 */
static const uint32_t disarray_fn0_sp2_offsets[] = { 32u };
static const DisRootMap disarray_fn0_sp2 = { 704u, disarray_fn0_sp2_offsets, 1u };
/* _main__b0_instruction_3: b0 instruction get_index at examples/json_data.dis:8; roots=3 */
static const uint32_t disarray_fn0_sp3_offsets[] = { 48u, 64u, 80u };
static const DisRootMap disarray_fn0_sp3 = { 704u, disarray_fn0_sp3_offsets, 3u };
/* _main__b0_instruction_4: b0 instruction call at examples/json_data.dis:8; roots=3 */
static const uint32_t disarray_fn0_sp4_offsets[] = { 48u, 64u, 96u };
static const DisRootMap disarray_fn0_sp4 = { 704u, disarray_fn0_sp4_offsets, 3u };
/* _main__b0_instruction_5: b0 instruction call at examples/json_data.dis:8; roots=3 */
static const uint32_t disarray_fn0_sp5_offsets[] = { 48u, 64u, 112u };
static const DisRootMap disarray_fn0_sp5 = { 704u, disarray_fn0_sp5_offsets, 3u };
/* _main__b0_instruction_6: b0 instruction discard at examples/json_data.dis:8; roots=2 */
static const uint32_t disarray_fn0_sp6_offsets[] = { 48u, 128u };
static const DisRootMap disarray_fn0_sp6 = { 704u, disarray_fn0_sp6_offsets, 2u };
/* _main__b0_instruction_7: b0 instruction get_index at examples/json_data.dis:9; roots=2 */
static const uint32_t disarray_fn0_sp7_offsets[] = { 48u, 144u };
static const DisRootMap disarray_fn0_sp7 = { 704u, disarray_fn0_sp7_offsets, 2u };
/* _main__b0_instruction_8: b0 instruction iter_init at examples/json_data.dis:9; roots=2 */
static const uint32_t disarray_fn0_sp8_offsets[] = { 48u, 160u };
static const DisRootMap disarray_fn0_sp8 = { 704u, disarray_fn0_sp8_offsets, 2u };
/* _main__b1_instruction_9: b1 instruction iter_next at examples/json_data.dis:9; roots=3 */
static const uint32_t disarray_fn0_sp9_offsets[] = { 48u, 176u, 192u };
static const DisRootMap disarray_fn0_sp9 = { 704u, disarray_fn0_sp9_offsets, 3u };
/* _main__b2_instruction_10: b2 instruction iter_current at examples/json_data.dis:9; roots=2 */
static const uint32_t disarray_fn0_sp10_offsets[] = { 48u, 176u };
static const DisRootMap disarray_fn0_sp10 = { 704u, disarray_fn0_sp10_offsets, 2u };
/* _main__b2_instruction_11: b2 instruction copy at examples/json_data.dis:9; roots=3 */
static const uint32_t disarray_fn0_sp11_offsets[] = { 48u, 176u, 208u };
static const DisRootMap disarray_fn0_sp11 = { 704u, disarray_fn0_sp11_offsets, 3u };
/* _main__b2_instruction_12: b2 instruction get_index at examples/json_data.dis:10; roots=4 */
static const uint32_t disarray_fn0_sp12_offsets[] = { 48u, 176u, 224u, 240u };
static const DisRootMap disarray_fn0_sp12 = { 704u, disarray_fn0_sp12_offsets, 4u };
/* _main__b2_instruction_13: b2 instruction get_index at examples/json_data.dis:10; roots=6 */
static const uint32_t disarray_fn0_sp13_offsets[] = { 48u, 176u, 224u, 256u, 272u, 288u };
static const DisRootMap disarray_fn0_sp13 = { 704u, disarray_fn0_sp13_offsets, 6u };
/* _main__b2_instruction_14: b2 instruction call at examples/json_data.dis:10; roots=7 */
static const uint32_t disarray_fn0_sp14_offsets[] = { 48u, 176u, 224u, 256u, 272u, 304u, 320u };
static const DisRootMap disarray_fn0_sp14 = { 704u, disarray_fn0_sp14_offsets, 7u };
/* _main__b2_instruction_15: b2 instruction discard at examples/json_data.dis:10; roots=4 */
static const uint32_t disarray_fn0_sp15_offsets[] = { 48u, 176u, 224u, 336u };
static const DisRootMap disarray_fn0_sp15 = { 704u, disarray_fn0_sp15_offsets, 4u };
/* _main__b3_instruction_16: b3 instruction make_list at examples/json_data.dis:13; roots=2 */
static const uint32_t disarray_fn0_sp16_offsets[] = { 48u, 192u };
static const DisRootMap disarray_fn0_sp16 = { 704u, disarray_fn0_sp16_offsets, 2u };
/* _main__b3_instruction_17: b3 instruction copy at examples/json_data.dis:13; roots=3 */
static const uint32_t disarray_fn0_sp17_offsets[] = { 48u, 192u, 352u };
static const DisRootMap disarray_fn0_sp17 = { 704u, disarray_fn0_sp17_offsets, 3u };
/* _main__b3_instruction_18: b3 instruction get_index at examples/json_data.dis:14; roots=4 */
static const uint32_t disarray_fn0_sp18_offsets[] = { 48u, 192u, 368u, 384u };
static const DisRootMap disarray_fn0_sp18 = { 704u, disarray_fn0_sp18_offsets, 4u };
/* _main__b3_instruction_19: b3 instruction iter_init at examples/json_data.dis:14; roots=3 */
static const uint32_t disarray_fn0_sp19_offsets[] = { 192u, 368u, 400u };
static const DisRootMap disarray_fn0_sp19 = { 704u, disarray_fn0_sp19_offsets, 3u };
/* _main__b4_instruction_20: b4 instruction iter_next at examples/json_data.dis:14; roots=2 */
static const uint32_t disarray_fn0_sp20_offsets[] = { 368u, 416u };
static const DisRootMap disarray_fn0_sp20 = { 704u, disarray_fn0_sp20_offsets, 2u };
/* _main__b5_instruction_21: b5 instruction iter_current at examples/json_data.dis:14; roots=2 */
static const uint32_t disarray_fn0_sp21_offsets[] = { 368u, 416u };
static const DisRootMap disarray_fn0_sp21 = { 704u, disarray_fn0_sp21_offsets, 2u };
/* _main__b5_instruction_22: b5 instruction copy at examples/json_data.dis:14; roots=3 */
static const uint32_t disarray_fn0_sp22_offsets[] = { 368u, 416u, 432u };
static const DisRootMap disarray_fn0_sp22 = { 704u, disarray_fn0_sp22_offsets, 3u };
/* _main__b5_instruction_23: b5 instruction get_index at examples/json_data.dis:15; roots=4 */
static const uint32_t disarray_fn0_sp23_offsets[] = { 368u, 416u, 448u, 464u };
static const DisRootMap disarray_fn0_sp23 = { 704u, disarray_fn0_sp23_offsets, 4u };
/* _main__b5_instruction_24: b5 instruction call at examples/json_data.dis:15; roots=4 */
static const uint32_t disarray_fn0_sp24_offsets[] = { 368u, 416u, 448u, 480u };
static const DisRootMap disarray_fn0_sp24 = { 704u, disarray_fn0_sp24_offsets, 4u };
/* _main__b5_instruction_25: b5 instruction discard at examples/json_data.dis:15; roots=4 */
static const uint32_t disarray_fn0_sp25_offsets[] = { 368u, 416u, 448u, 496u };
static const DisRootMap disarray_fn0_sp25 = { 704u, disarray_fn0_sp25_offsets, 4u };
/* _main__b6_instruction_26: b6 instruction call at examples/json_data.dis:17; roots=3 */
static const uint32_t disarray_fn0_sp26_offsets[] = { 368u, 512u, 528u };
static const DisRootMap disarray_fn0_sp26 = { 704u, disarray_fn0_sp26_offsets, 3u };
/* _main__b6_instruction_27: b6 instruction call at examples/json_data.dis:17; roots=3 */
static const uint32_t disarray_fn0_sp27_offsets[] = { 368u, 512u, 544u };
static const DisRootMap disarray_fn0_sp27 = { 704u, disarray_fn0_sp27_offsets, 3u };
/* _main__b6_instruction_28: b6 instruction discard at examples/json_data.dis:17; roots=2 */
static const uint32_t disarray_fn0_sp28_offsets[] = { 368u, 560u };
static const DisRootMap disarray_fn0_sp28 = { 704u, disarray_fn0_sp28_offsets, 2u };
/* _main__b6_instruction_29: b6 instruction call at examples/json_data.dis:19; roots=2 */
static const uint32_t disarray_fn0_sp29_offsets[] = { 368u, 576u };
static const DisRootMap disarray_fn0_sp29 = { 704u, disarray_fn0_sp29_offsets, 2u };
/* _main__b6_instruction_30: b6 instruction make_map at examples/json_data.dis:19; roots=4 */
static const uint32_t disarray_fn0_sp30_offsets[] = { 368u, 576u, 592u, 608u };
static const DisRootMap disarray_fn0_sp30 = { 704u, disarray_fn0_sp30_offsets, 4u };
/* _main__b6_instruction_31: b6 instruction copy at examples/json_data.dis:19; roots=1 */
static const uint32_t disarray_fn0_sp31_offsets[] = { 624u };
static const DisRootMap disarray_fn0_sp31 = { 704u, disarray_fn0_sp31_offsets, 1u };
/* _main__b6_instruction_32: b6 instruction call at examples/json_data.dis:20; roots=2 */
static const uint32_t disarray_fn0_sp32_offsets[] = { 640u, 656u };
static const DisRootMap disarray_fn0_sp32 = { 704u, disarray_fn0_sp32_offsets, 2u };
/* _main__b6_instruction_33: b6 instruction call at examples/json_data.dis:20; roots=2 */
static const uint32_t disarray_fn0_sp33_offsets[] = { 656u, 672u };
static const DisRootMap disarray_fn0_sp33 = { 704u, disarray_fn0_sp33_offsets, 2u };
/* _main__b6_instruction_34: b6 instruction discard at examples/json_data.dis:20; roots=1 */
static const uint32_t disarray_fn0_sp34_offsets[] = { 688u };
static const DisRootMap disarray_fn0_sp34 = { 704u, disarray_fn0_sp34_offsets, 1u };

static inline void disarray_fn0_frame_init(disarray_fn0_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 44u; ++i)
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
        case 29u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp29);
        case 30u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp30);
        case 31u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp31);
        case 32u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp32);
        case 33u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp33);
        case 34u: return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp34);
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
static inline DisGCStatus disarray_fn0_spill_sp2(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_2 /* SSA %v3 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[2u] = spill_slot_2;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp2);
}
static inline DisGCStatus disarray_fn0_spill_sp3(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_4 /* SSA %v5 */, DisValue spill_slot_5 /* SSA %v8 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[4u] = spill_slot_4;
    storage->slots[5u] = spill_slot_5;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp3);
}
static inline DisGCStatus disarray_fn0_spill_sp4(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_4 /* SSA %v5 */, DisValue spill_slot_6 /* SSA %v9 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[4u] = spill_slot_4;
    storage->slots[6u] = spill_slot_6;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp4);
}
static inline DisGCStatus disarray_fn0_spill_sp5(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_4 /* SSA %v5 */, DisValue spill_slot_7 /* SSA %v10 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[4u] = spill_slot_4;
    storage->slots[7u] = spill_slot_7;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp5);
}
static inline DisGCStatus disarray_fn0_spill_sp6(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_8 /* SSA %v11 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[8u] = spill_slot_8;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp6);
}
static inline DisGCStatus disarray_fn0_spill_sp7(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_9 /* SSA %v13 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[9u] = spill_slot_9;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp7);
}
static inline DisGCStatus disarray_fn0_spill_sp8(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_10 /* SSA %v14 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[10u] = spill_slot_10;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp8);
}
static inline DisGCStatus disarray_fn0_spill_sp9(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_11 /* SSA %v15 */, DisValue spill_slot_12 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[11u] = spill_slot_11;
    storage->slots[12u] = spill_slot_12;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp9);
}
static inline DisGCStatus disarray_fn0_spill_sp10(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_11 /* SSA %v15 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[11u] = spill_slot_11;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp10);
}
static inline DisGCStatus disarray_fn0_spill_sp11(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_11 /* SSA %v15 */, DisValue spill_slot_13 /* SSA %v17 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[11u] = spill_slot_11;
    storage->slots[13u] = spill_slot_13;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp11);
}
static inline DisGCStatus disarray_fn0_spill_sp12(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_11 /* SSA %v15 */, DisValue spill_slot_14 /* SSA %s2 */, DisValue spill_slot_15 /* SSA %v20 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[11u] = spill_slot_11;
    storage->slots[14u] = spill_slot_14;
    storage->slots[15u] = spill_slot_15;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp12);
}
static inline DisGCStatus disarray_fn0_spill_sp13(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_11 /* SSA %v15 */, DisValue spill_slot_14 /* SSA %s2 */, DisValue spill_slot_16 /* SSA %v21 */, DisValue spill_slot_17 /* SSA %v22 */, DisValue spill_slot_18 /* SSA %v24 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[11u] = spill_slot_11;
    storage->slots[14u] = spill_slot_14;
    storage->slots[16u] = spill_slot_16;
    storage->slots[17u] = spill_slot_17;
    storage->slots[18u] = spill_slot_18;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp13);
}
static inline DisGCStatus disarray_fn0_spill_sp14(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_11 /* SSA %v15 */, DisValue spill_slot_14 /* SSA %s2 */, DisValue spill_slot_16 /* SSA %v21 */, DisValue spill_slot_17 /* SSA %v22 */, DisValue spill_slot_19 /* SSA %v25 */, DisValue spill_slot_20 /* SSA %v26 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[11u] = spill_slot_11;
    storage->slots[14u] = spill_slot_14;
    storage->slots[16u] = spill_slot_16;
    storage->slots[17u] = spill_slot_17;
    storage->slots[19u] = spill_slot_19;
    storage->slots[20u] = spill_slot_20;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp14);
}
static inline DisGCStatus disarray_fn0_spill_sp15(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_11 /* SSA %v15 */, DisValue spill_slot_14 /* SSA %s2 */, DisValue spill_slot_21 /* SSA %v27 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[11u] = spill_slot_11;
    storage->slots[14u] = spill_slot_14;
    storage->slots[21u] = spill_slot_21;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp15);
}
static inline DisGCStatus disarray_fn0_spill_sp16(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_12 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[12u] = spill_slot_12;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp16);
}
static inline DisGCStatus disarray_fn0_spill_sp17(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_12 /* SSA %p0 */, DisValue spill_slot_22 /* SSA %v28 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[12u] = spill_slot_12;
    storage->slots[22u] = spill_slot_22;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp17);
}
static inline DisGCStatus disarray_fn0_spill_sp18(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s1 */, DisValue spill_slot_12 /* SSA %p0 */, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_24 /* SSA %v30 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[12u] = spill_slot_12;
    storage->slots[23u] = spill_slot_23;
    storage->slots[24u] = spill_slot_24;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp18);
}
static inline DisGCStatus disarray_fn0_spill_sp19(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_12 /* SSA %p0 */, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_25 /* SSA %v31 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[12u] = spill_slot_12;
    storage->slots[23u] = spill_slot_23;
    storage->slots[25u] = spill_slot_25;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp19);
}
static inline DisGCStatus disarray_fn0_spill_sp20(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_26 /* SSA %v32 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[23u] = spill_slot_23;
    storage->slots[26u] = spill_slot_26;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp20);
}
static inline DisGCStatus disarray_fn0_spill_sp21(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_26 /* SSA %v32 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[23u] = spill_slot_23;
    storage->slots[26u] = spill_slot_26;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp21);
}
static inline DisGCStatus disarray_fn0_spill_sp22(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_26 /* SSA %v32 */, DisValue spill_slot_27 /* SSA %v34 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[23u] = spill_slot_23;
    storage->slots[26u] = spill_slot_26;
    storage->slots[27u] = spill_slot_27;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp22);
}
static inline DisGCStatus disarray_fn0_spill_sp23(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_26 /* SSA %v32 */, DisValue spill_slot_28 /* SSA %s4 */, DisValue spill_slot_29 /* SSA %v38 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[23u] = spill_slot_23;
    storage->slots[26u] = spill_slot_26;
    storage->slots[28u] = spill_slot_28;
    storage->slots[29u] = spill_slot_29;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp23);
}
static inline DisGCStatus disarray_fn0_spill_sp24(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_26 /* SSA %v32 */, DisValue spill_slot_28 /* SSA %s4 */, DisValue spill_slot_30 /* SSA %v39 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[23u] = spill_slot_23;
    storage->slots[26u] = spill_slot_26;
    storage->slots[28u] = spill_slot_28;
    storage->slots[30u] = spill_slot_30;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp24);
}
static inline DisGCStatus disarray_fn0_spill_sp25(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_26 /* SSA %v32 */, DisValue spill_slot_28 /* SSA %s4 */, DisValue spill_slot_31 /* SSA %v40 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[23u] = spill_slot_23;
    storage->slots[26u] = spill_slot_26;
    storage->slots[28u] = spill_slot_28;
    storage->slots[31u] = spill_slot_31;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp25);
}
static inline DisGCStatus disarray_fn0_spill_sp26(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_32 /* SSA %v42 */, DisValue spill_slot_33 /* SSA %v45 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[23u] = spill_slot_23;
    storage->slots[32u] = spill_slot_32;
    storage->slots[33u] = spill_slot_33;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp26);
}
static inline DisGCStatus disarray_fn0_spill_sp27(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_32 /* SSA %v42 */, DisValue spill_slot_34 /* SSA %v46 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[23u] = spill_slot_23;
    storage->slots[32u] = spill_slot_32;
    storage->slots[34u] = spill_slot_34;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp27);
}
static inline DisGCStatus disarray_fn0_spill_sp28(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_35 /* SSA %v47 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[23u] = spill_slot_23;
    storage->slots[35u] = spill_slot_35;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp28);
}
static inline DisGCStatus disarray_fn0_spill_sp29(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_36 /* SSA %v48 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[23u] = spill_slot_23;
    storage->slots[36u] = spill_slot_36;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp29);
}
static inline DisGCStatus disarray_fn0_spill_sp30(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_23 /* SSA %s3 */, DisValue spill_slot_36 /* SSA %v48 */, DisValue spill_slot_37 /* SSA %v51 */, DisValue spill_slot_38 /* SSA %v52 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[23u] = spill_slot_23;
    storage->slots[36u] = spill_slot_36;
    storage->slots[37u] = spill_slot_37;
    storage->slots[38u] = spill_slot_38;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp30);
}
static inline DisGCStatus disarray_fn0_spill_sp31(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_39 /* SSA %v54 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[39u] = spill_slot_39;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp31);
}
static inline DisGCStatus disarray_fn0_spill_sp32(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_40 /* SSA %s5 */, DisValue spill_slot_41 /* SSA %v56 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[40u] = spill_slot_40;
    storage->slots[41u] = spill_slot_41;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp32);
}
static inline DisGCStatus disarray_fn0_spill_sp33(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_41 /* SSA %v56 */, DisValue spill_slot_42 /* SSA %v59 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[41u] = spill_slot_41;
    storage->slots[42u] = spill_slot_42;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp33);
}
static inline DisGCStatus disarray_fn0_spill_sp34(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_43 /* SSA %v60 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[43u] = spill_slot_43;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp34);
}

/* Required for every return/trap exit listed in the JSON plan. */
static inline DisGCStatus disarray_fn0_pop(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Use when an exception escapes this function. Catch edges inside this function do not pop. */
static inline DisGCStatus disarray_fn0_unwind(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Exit cleanup: block b6, normal_return; call disarray_fn0_pop(gc, frame) before leaving the activation. */