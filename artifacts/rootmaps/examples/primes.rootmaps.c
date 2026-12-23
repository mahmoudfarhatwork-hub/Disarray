/* Generated conservatively from Disarray MIR liveness. */
#include "disarray_abi.h"
#include <stddef.h>

/* Function <main>: stable 224-byte root spill area. */
typedef struct disarray_fn0_frame {
    DisValue slots[14];
} disarray_fn0_frame;
_Static_assert(offsetof(disarray_fn0_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn0_frame slots must be DisValue-aligned");
#define DISARRAY_FN0_SLOT_0 0u /* %v0 */
#define DISARRAY_FN0_SLOT_1 1u /* %s0 */
#define DISARRAY_FN0_SLOT_2 2u /* %v2 */
#define DISARRAY_FN0_SLOT_3 3u /* %s2 */
#define DISARRAY_FN0_SLOT_4 4u /* %p0 */
#define DISARRAY_FN0_SLOT_5 5u /* %v18 */
#define DISARRAY_FN0_SLOT_6 6u /* %v20 */
#define DISARRAY_FN0_SLOT_7 7u /* %v21 */
#define DISARRAY_FN0_SLOT_8 8u /* %v24 */
#define DISARRAY_FN0_SLOT_9 9u /* %v26 */
#define DISARRAY_FN0_SLOT_10 10u /* %v29 */
#define DISARRAY_FN0_SLOT_11 11u /* %v30 */
#define DISARRAY_FN0_SLOT_12 12u /* %v16 */
#define DISARRAY_FN0_SLOT_13 13u /* %v13 */

static const DisRootMap disarray_fn0_entry_map = { 224u, NULL, 0u };
/* _main__b0_instruction_0: b0 instruction copy at examples/primes.dis:5; roots=1 */
static const uint32_t disarray_fn0_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn0_sp0 = { 224u, disarray_fn0_sp0_offsets, 1u };
/* _main__b0_instruction_1: b0 instruction copy at examples/primes.dis:15; roots=1 */
static const uint32_t disarray_fn0_sp1_offsets[] = { 16u };
static const DisRootMap disarray_fn0_sp1 = { 224u, disarray_fn0_sp1_offsets, 1u };
/* _main__b0_instruction_2: b0 instruction make_list at examples/primes.dis:16; roots=1 */
static const uint32_t disarray_fn0_sp2_offsets[] = { 16u };
static const DisRootMap disarray_fn0_sp2 = { 224u, disarray_fn0_sp2_offsets, 1u };
/* _main__b0_instruction_3: b0 instruction copy at examples/primes.dis:16; roots=2 */
static const uint32_t disarray_fn0_sp3_offsets[] = { 16u, 32u };
static const DisRootMap disarray_fn0_sp3 = { 224u, disarray_fn0_sp3_offsets, 2u };
/* _main__b0_instruction_4: b0 instruction copy at examples/primes.dis:17; roots=2 */
static const uint32_t disarray_fn0_sp4_offsets[] = { 16u, 48u };
static const DisRootMap disarray_fn0_sp4 = { 224u, disarray_fn0_sp4_offsets, 2u };
/* _main__b1_instruction_5: b1 instruction binary at examples/primes.dis:18; roots=3 */
static const uint32_t disarray_fn0_sp5_offsets[] = { 16u, 48u, 64u };
static const DisRootMap disarray_fn0_sp5 = { 224u, disarray_fn0_sp5_offsets, 3u };
/* _main__b2_instruction_6: b2 instruction call at examples/primes.dis:19; roots=3 */
static const uint32_t disarray_fn0_sp6_offsets[] = { 16u, 48u, 64u };
static const DisRootMap disarray_fn0_sp6 = { 224u, disarray_fn0_sp6_offsets, 3u };
/* _main__b3_instruction_7: b3 instruction call at examples/primes.dis:24; roots=3 */
static const uint32_t disarray_fn0_sp7_offsets[] = { 48u, 80u, 96u };
static const DisRootMap disarray_fn0_sp7 = { 224u, disarray_fn0_sp7_offsets, 3u };
/* _main__b3_instruction_8: b3 instruction discard at examples/primes.dis:24; roots=2 */
static const uint32_t disarray_fn0_sp8_offsets[] = { 48u, 112u };
static const DisRootMap disarray_fn0_sp8 = { 224u, disarray_fn0_sp8_offsets, 2u };
/* _main__b3_instruction_9: b3 instruction call at examples/primes.dis:25; roots=1 */
static const uint32_t disarray_fn0_sp9_offsets[] = { 48u };
static const DisRootMap disarray_fn0_sp9 = { 224u, disarray_fn0_sp9_offsets, 1u };
/* _main__b3_instruction_10: b3 instruction discard at examples/primes.dis:25; roots=2 */
static const uint32_t disarray_fn0_sp10_offsets[] = { 48u, 128u };
static const DisRootMap disarray_fn0_sp10 = { 224u, disarray_fn0_sp10_offsets, 2u };
/* _main__b3_instruction_11: b3 instruction call at examples/primes.dis:26; roots=2 */
static const uint32_t disarray_fn0_sp11_offsets[] = { 48u, 144u };
static const DisRootMap disarray_fn0_sp11 = { 224u, disarray_fn0_sp11_offsets, 2u };
/* _main__b3_instruction_12: b3 instruction call at examples/primes.dis:26; roots=2 */
static const uint32_t disarray_fn0_sp12_offsets[] = { 144u, 160u };
static const DisRootMap disarray_fn0_sp12 = { 224u, disarray_fn0_sp12_offsets, 2u };
/* _main__b3_instruction_13: b3 instruction discard at examples/primes.dis:26; roots=1 */
static const uint32_t disarray_fn0_sp13_offsets[] = { 176u };
static const DisRootMap disarray_fn0_sp13 = { 224u, disarray_fn0_sp13_offsets, 1u };
/* _main__b4_instruction_14: b4 instruction binary at examples/primes.dis:22; roots=3 */
static const uint32_t disarray_fn0_sp14_offsets[] = { 16u, 48u, 64u };
static const DisRootMap disarray_fn0_sp14 = { 224u, disarray_fn0_sp14_offsets, 3u };
/* _main__b4_instruction_15: b4 instruction copy at examples/primes.dis:22; roots=3 */
static const uint32_t disarray_fn0_sp15_offsets[] = { 16u, 48u, 192u };
static const DisRootMap disarray_fn0_sp15 = { 224u, disarray_fn0_sp15_offsets, 3u };
/* _main__b5_instruction_16: b5 instruction call at examples/primes.dis:20; roots=3 */
static const uint32_t disarray_fn0_sp16_offsets[] = { 16u, 48u, 64u };
static const DisRootMap disarray_fn0_sp16 = { 224u, disarray_fn0_sp16_offsets, 3u };
/* _main__b5_instruction_17: b5 instruction discard at examples/primes.dis:20; roots=4 */
static const uint32_t disarray_fn0_sp17_offsets[] = { 16u, 48u, 64u, 208u };
static const DisRootMap disarray_fn0_sp17 = { 224u, disarray_fn0_sp17_offsets, 4u };

static inline void disarray_fn0_frame_init(disarray_fn0_frame *storage) {
    if (!storage) return;
    for (size_t i = 0; i < 14u; ++i)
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
static inline DisGCStatus disarray_fn0_spill_sp2(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp2);
}
static inline DisGCStatus disarray_fn0_spill_sp3(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_2 /* SSA %v2 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[2u] = spill_slot_2;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp3);
}
static inline DisGCStatus disarray_fn0_spill_sp4(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_3 /* SSA %s2 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[3u] = spill_slot_3;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp4);
}
static inline DisGCStatus disarray_fn0_spill_sp5(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_3 /* SSA %s2 */, DisValue spill_slot_4 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[3u] = spill_slot_3;
    storage->slots[4u] = spill_slot_4;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp5);
}
static inline DisGCStatus disarray_fn0_spill_sp6(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_3 /* SSA %s2 */, DisValue spill_slot_4 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[3u] = spill_slot_3;
    storage->slots[4u] = spill_slot_4;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp6);
}
static inline DisGCStatus disarray_fn0_spill_sp7(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s2 */, DisValue spill_slot_5 /* SSA %v18 */, DisValue spill_slot_6 /* SSA %v20 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[5u] = spill_slot_5;
    storage->slots[6u] = spill_slot_6;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp7);
}
static inline DisGCStatus disarray_fn0_spill_sp8(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s2 */, DisValue spill_slot_7 /* SSA %v21 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[7u] = spill_slot_7;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp8);
}
static inline DisGCStatus disarray_fn0_spill_sp9(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s2 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp9);
}
static inline DisGCStatus disarray_fn0_spill_sp10(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s2 */, DisValue spill_slot_8 /* SSA %v24 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[8u] = spill_slot_8;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp10);
}
static inline DisGCStatus disarray_fn0_spill_sp11(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_3 /* SSA %s2 */, DisValue spill_slot_9 /* SSA %v26 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[3u] = spill_slot_3;
    storage->slots[9u] = spill_slot_9;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp11);
}
static inline DisGCStatus disarray_fn0_spill_sp12(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_9 /* SSA %v26 */, DisValue spill_slot_10 /* SSA %v29 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[9u] = spill_slot_9;
    storage->slots[10u] = spill_slot_10;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp12);
}
static inline DisGCStatus disarray_fn0_spill_sp13(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_11 /* SSA %v30 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[11u] = spill_slot_11;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp13);
}
static inline DisGCStatus disarray_fn0_spill_sp14(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_3 /* SSA %s2 */, DisValue spill_slot_4 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[3u] = spill_slot_3;
    storage->slots[4u] = spill_slot_4;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp14);
}
static inline DisGCStatus disarray_fn0_spill_sp15(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_3 /* SSA %s2 */, DisValue spill_slot_12 /* SSA %v16 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[3u] = spill_slot_3;
    storage->slots[12u] = spill_slot_12;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp15);
}
static inline DisGCStatus disarray_fn0_spill_sp16(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_3 /* SSA %s2 */, DisValue spill_slot_4 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[3u] = spill_slot_3;
    storage->slots[4u] = spill_slot_4;
    return dis_gc_root_update_map(gc, frame, &disarray_fn0_sp16);
}
static inline DisGCStatus disarray_fn0_spill_sp17(DisGC *gc, DisRootFrame *frame, disarray_fn0_frame *storage, DisValue spill_slot_1 /* SSA %s0 */, DisValue spill_slot_3 /* SSA %s2 */, DisValue spill_slot_4 /* SSA %p0 */, DisValue spill_slot_13 /* SSA %v13 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[1u] = spill_slot_1;
    storage->slots[3u] = spill_slot_3;
    storage->slots[4u] = spill_slot_4;
    storage->slots[13u] = spill_slot_13;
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

/* Function is_prime: stable 80-byte root spill area. */
typedef struct disarray_fn1_frame {
    DisValue slots[5];
} disarray_fn1_frame;
_Static_assert(offsetof(disarray_fn1_frame, slots) % _Alignof(DisValue) == 0,
               "disarray_fn1_frame slots must be DisValue-aligned");
#define DISARRAY_FN1_SLOT_0 0u /* %arg:n */
#define DISARRAY_FN1_SLOT_1 1u /* %p0 */
#define DISARRAY_FN1_SLOT_2 2u /* %v7 */
#define DISARRAY_FN1_SLOT_3 3u /* %v12 */
#define DISARRAY_FN1_SLOT_4 4u /* %v18 */

static const DisRootMap disarray_fn1_entry_map = { 80u, NULL, 0u };
/* is_prime_b0_instruction_0: b0 instruction binary at examples/primes.dis:6; roots=1 */
static const uint32_t disarray_fn1_sp0_offsets[] = { 0u };
static const DisRootMap disarray_fn1_sp0 = { 80u, disarray_fn1_sp0_offsets, 1u };
/* is_prime_b1_instruction_1: b1 instruction copy at examples/primes.dis:7; roots=1 */
static const uint32_t disarray_fn1_sp1_offsets[] = { 0u };
static const DisRootMap disarray_fn1_sp1 = { 80u, disarray_fn1_sp1_offsets, 1u };
/* is_prime_b3_instruction_2: b3 instruction binary at examples/primes.dis:8; roots=2 */
static const uint32_t disarray_fn1_sp2_offsets[] = { 0u, 16u };
static const DisRootMap disarray_fn1_sp2 = { 80u, disarray_fn1_sp2_offsets, 2u };
/* is_prime_b3_instruction_3: b3 instruction binary at examples/primes.dis:8; roots=3 */
static const uint32_t disarray_fn1_sp3_offsets[] = { 0u, 16u, 32u };
static const DisRootMap disarray_fn1_sp3 = { 80u, disarray_fn1_sp3_offsets, 3u };
/* is_prime_b4_instruction_4: b4 instruction binary at examples/primes.dis:9; roots=2 */
static const uint32_t disarray_fn1_sp4_offsets[] = { 0u, 16u };
static const DisRootMap disarray_fn1_sp4 = { 80u, disarray_fn1_sp4_offsets, 2u };
/* is_prime_b4_instruction_5: b4 instruction binary at examples/primes.dis:9; roots=3 */
static const uint32_t disarray_fn1_sp5_offsets[] = { 0u, 16u, 48u };
static const DisRootMap disarray_fn1_sp5 = { 80u, disarray_fn1_sp5_offsets, 3u };
/* is_prime_b6_instruction_6: b6 instruction binary at examples/primes.dis:10; roots=2 */
static const uint32_t disarray_fn1_sp6_offsets[] = { 0u, 16u };
static const DisRootMap disarray_fn1_sp6 = { 80u, disarray_fn1_sp6_offsets, 2u };
/* is_prime_b6_instruction_7: b6 instruction copy at examples/primes.dis:10; roots=2 */
static const uint32_t disarray_fn1_sp7_offsets[] = { 0u, 64u };
static const DisRootMap disarray_fn1_sp7 = { 80u, disarray_fn1_sp7_offsets, 2u };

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
                                "is_prime");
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
        case 6u: return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp6);
        case 7u: return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp7);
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
static inline DisGCStatus disarray_fn1_spill_sp2(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:n */, DisValue spill_slot_1 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp2);
}
static inline DisGCStatus disarray_fn1_spill_sp3(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:n */, DisValue spill_slot_1 /* SSA %p0 */, DisValue spill_slot_2 /* SSA %v7 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[1u] = spill_slot_1;
    storage->slots[2u] = spill_slot_2;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp3);
}
static inline DisGCStatus disarray_fn1_spill_sp4(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:n */, DisValue spill_slot_1 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp4);
}
static inline DisGCStatus disarray_fn1_spill_sp5(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:n */, DisValue spill_slot_1 /* SSA %p0 */, DisValue spill_slot_3 /* SSA %v12 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[1u] = spill_slot_1;
    storage->slots[3u] = spill_slot_3;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp5);
}
static inline DisGCStatus disarray_fn1_spill_sp6(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:n */, DisValue spill_slot_1 /* SSA %p0 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[1u] = spill_slot_1;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp6);
}
static inline DisGCStatus disarray_fn1_spill_sp7(DisGC *gc, DisRootFrame *frame, disarray_fn1_frame *storage, DisValue spill_slot_0 /* SSA %arg:n */, DisValue spill_slot_4 /* SSA %v18 */) {
    if (!gc || !frame || !storage) return DIS_GC_INVALID_ARGUMENT;
    storage->slots[0u] = spill_slot_0;
    storage->slots[4u] = spill_slot_4;
    return dis_gc_root_update_map(gc, frame, &disarray_fn1_sp7);
}

/* Required for every return/trap exit listed in the JSON plan. */
static inline DisGCStatus disarray_fn1_pop(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Use when an exception escapes this function. Catch edges inside this function do not pop. */
static inline DisGCStatus disarray_fn1_unwind(DisGC *gc, DisRootFrame *frame) {
    return dis_gc_root_pop(gc, frame);
}
/* Exit cleanup: block b2, normal_return; call disarray_fn1_pop(gc, frame) before leaving the activation. */
/* Exit cleanup: block b5, normal_return; call disarray_fn1_pop(gc, frame) before leaving the activation. */
/* Exit cleanup: block b7, normal_return; call disarray_fn1_pop(gc, frame) before leaving the activation. */