/* Disarray Runtime ABI v1.3 — explicit-root tracing heap with opt-in auto GC.
 * Stable value record; object representation stays opaque to generated code.
 * C11. This ABI is introduced alongside (not yet replacing) the legacy CRT.
 */
#ifndef DISARRAY_ABI_H
#define DISARRAY_ABI_H

#include <float.h>
#include <stddef.h>
#include <stdint.h>

#if DBL_MANT_DIG != 53 || DBL_MAX_EXP != 1024
#error "Disarray Runtime ABI v1 requires IEEE-754 binary64 double"
#endif

#ifdef __cplusplus
extern "C" {
#endif

#define DISARRAY_RUNTIME_ABI_MAJOR 1u
#define DISARRAY_RUNTIME_ABI_MINOR 3u
#define DISARRAY_RUNTIME_ABI_VERSION ((DISARRAY_RUNTIME_ABI_MAJOR << 16) | DISARRAY_RUNTIME_ABI_MINOR)

/* Fixed IDs reserved by ABI v1. Payload layouts are owned by runtime modules. */
typedef enum DisObjectType {
    DIS_OBJ_STRING   = 1u,
    DIS_OBJ_LIST     = 2u,
    DIS_OBJ_MAP      = 3u,
    DIS_OBJ_CLOSURE  = 4u,
    DIS_OBJ_ITERATOR = 5u,
    DIS_OBJ_ERROR    = 6u,
    DIS_OBJ_USER_MIN = 0x1000u
} DisObjectType;

typedef enum DisValueTag {
    DIS_VALUE_NULL   = 0u,
    DIS_VALUE_BOOL   = 1u,
    DIS_VALUE_INT    = 2u, /* signed 64-bit payload */
    DIS_VALUE_FLOAT  = 3u, /* IEEE-754 binary64 payload */
    DIS_VALUE_OBJECT = 4u  /* pointer to a heap-owned opaque object */
} DisValueTag;

/* Exactly 16 bytes on every supported ABI: two u32 header words + u64 payload. */
typedef struct DisValue {
    uint32_t tag;
    uint32_t flags; /* reserved; must be zero in ABI v1 */
    uint64_t payload;
} DisValue;

typedef struct DisGC DisGC;
typedef struct DisObject DisObject;

typedef void (*DisVisitValueFn)(DisValue value, void *context);
typedef void (*DisObjectTraceFn)(const void *payload,
                                 DisVisitValueFn visit,
                                 void *context);
typedef void (*DisObjectFinalizerFn)(void *payload);

/* Root frames are caller-owned and must be pushed/popped in strict LIFO order.
 * A rooted slot must remain address-stable until its frame is popped.
 */
typedef struct DisRootFrame {
    struct DisRootFrame *previous;
    DisGC *owner;
    DisValue *slots;
    size_t slot_count;
    const char *label; /* optional, diagnostic only; caller owns the string */
} DisRootFrame;

typedef struct DisRootMap {
    uint32_t frame_size;
    const uint32_t *slot_offsets;
    size_t slot_count;
} DisRootMap;

#define DIS_ROOT_FRAME_INIT { NULL, NULL, NULL, 0u, NULL }

typedef enum DisGCStatus {
    DIS_GC_OK = 0,
    DIS_GC_INVALID_ARGUMENT = 1,
    DIS_GC_ROOT_ORDER = 2,
    DIS_GC_OUT_OF_MEMORY = 3,
    DIS_GC_FOREIGN_OBJECT = 4,
    DIS_GC_REENTRANT = 5,
    DIS_GC_INVALID_ROOT_MAP = 6
} DisGCStatus;

typedef struct DisGCStats {
    uint64_t collections;
    uint64_t allocations;
    uint64_t frees;
    uint64_t live_objects;
    uint64_t live_bytes;
    uint64_t peak_live_bytes;
} DisGCStats;

/* Value constructors/accessors. Invalid tag access returns 0/NULL and reports
 * false through the optional ok pointer. No pointer tagging is used.
 */
DisValue dis_value_null(void);
DisValue dis_value_bool(int value);
DisValue dis_value_int(int64_t value);
DisValue dis_value_float(double value);
DisValue dis_value_object(DisObject *object);
DisValueTag dis_value_tag(DisValue value);
int dis_value_as_bool(DisValue value, int *ok);
int64_t dis_value_as_int(DisValue value, int *ok);
double dis_value_as_float(DisValue value, int *ok);
DisObject *dis_value_as_object(DisValue value);

/* Heap lifecycle and object access. Collection is explicit: automatic GC is
 * intentionally disabled until all generated-code roots are registered.
 */
DisGC *dis_gc_create(void);
void dis_gc_destroy(DisGC *gc);
/* ABI v1.3: opt-in allocation-triggered collection. A zero threshold disables
 * automatic collection (the default). Every managed value needed across an
 * allocation must already be present in a registered root frame. Collection
 * happens before allocating the new object; on marking failure allocation is
 * aborted and NULL is returned. */
DisGCStatus dis_gc_set_auto_threshold(DisGC *gc, uint64_t threshold_bytes);
uint64_t dis_gc_get_auto_threshold(const DisGC *gc);
uint64_t dis_gc_get_auto_collections(const DisGC *gc);
DisObject *dis_gc_alloc(DisGC *gc, uint32_t type_id, size_t payload_size,
                        DisObjectTraceFn trace,
                        DisObjectFinalizerFn finalizer);
void *dis_object_payload(DisObject *object);
const void *dis_object_payload_const(const DisObject *object);
uint32_t dis_object_type(const DisObject *object);
uint64_t dis_object_id(const DisObject *object);
size_t dis_object_payload_size(const DisObject *object);
int dis_gc_is_alive(const DisGC *gc, const DisObject *object);
/* Account for out-of-line buffers owned by an object payload. The GC subtracts
 * this amount when the object is swept, so live_bytes includes object buffers.
 */
DisGCStatus dis_gc_set_external_bytes(DisGC *gc, DisObject *object,
                                      uint64_t external_bytes);

DisGCStatus dis_gc_root_push(DisGC *gc, DisRootFrame *frame,
                             DisValue *slots, size_t slot_count,
                             const char *label);
DisGCStatus dis_gc_root_pop(DisGC *gc, DisRootFrame *frame);
/* Register roots embedded in a stable C activation record. Offsets must be
 * aligned to _Alignof(DisValue) and fit completely within frame_size.
 */
DisGCStatus dis_gc_root_push_map(DisGC *gc, DisRootFrame *frame,
                                 const void *frame_base,
                                 const DisRootMap *map,
                                 const char *label);
/* ABI v1.2: change the active safepoint map for an already-registered top
 * frame. The frame base and frame size remain stable; the descriptor and
 * offset array must remain valid until updated again or the frame is popped.
 */
DisGCStatus dis_gc_root_update_map(DisGC *gc, DisRootFrame *frame,
                                   const DisRootMap *map);
DisGCStatus dis_gc_collect(DisGC *gc);
void dis_gc_get_stats(const DisGC *gc, DisGCStats *out_stats);
const char *dis_gc_status_name(DisGCStatus status);

#ifdef __cplusplus
}
#endif

#if defined(__STDC_VERSION__) && __STDC_VERSION__ >= 201112L
_Static_assert(sizeof(DisValue) == 16, "DisValue ABI v1 must be 16 bytes");
_Static_assert(offsetof(DisValue, tag) == 0, "DisValue.tag ABI offset changed");
_Static_assert(offsetof(DisValue, flags) == 4, "DisValue.flags ABI offset changed");
_Static_assert(offsetof(DisValue, payload) == 8, "DisValue.payload ABI offset changed");
#endif

#endif /* DISARRAY_ABI_H */