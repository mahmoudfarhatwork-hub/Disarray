/* Disarray Runtime ABI v1 — explicit-root, non-moving mark/sweep collector. */
#include "disarray_abi.h"

#include <limits.h>
#include <stdlib.h>
#include <string.h>

#define DIS_OBJECT_MARKED 0x1u

typedef struct DisRootMapNode {
    DisRootFrame *frame;
    const unsigned char *frame_base;
    const uint32_t *slot_offsets;
    uint32_t frame_size;
    size_t slot_count;
    struct DisRootMapNode *next;
} DisRootMapNode;

struct DisObject {
    uint32_t type_id;
    uint32_t flags;
    uint64_t payload_size;
    uint64_t external_bytes;
    uint64_t object_id;
    struct DisObject *next;
    DisObjectTraceFn trace;
    DisObjectFinalizerFn finalizer;
    max_align_t payload_alignment;
};

struct DisGC {
    DisObject *objects;
    DisRootFrame *roots;
    DisRootMapNode *root_maps;
    uint64_t next_object_id;
    DisGCStats stats;
    uint64_t auto_threshold;
    uint64_t auto_collections;
    int collecting;
};

typedef struct MarkContext {
    DisGC *gc;
    DisObject **stack;
    size_t length;
    size_t capacity;
    DisGCStatus status;
} MarkContext;

static uint64_t bits_from_i64(int64_t value) {
    uint64_t bits;
    memcpy(&bits, &value, sizeof(bits));
    return bits;
}

static int64_t i64_from_bits(uint64_t bits) {
    int64_t value;
    memcpy(&value, &bits, sizeof(value));
    return value;
}

static uint64_t bits_from_double(double value) {
    uint64_t bits = 0;
    memcpy(&bits, &value, sizeof(bits));
    return bits;
}

static double double_from_bits(uint64_t bits) {
    double value;
    memcpy(&value, &bits, sizeof(value));
    return value;
}

DisValue dis_value_null(void) {
    DisValue value = { DIS_VALUE_NULL, 0u, 0u };
    return value;
}

DisValue dis_value_bool(int input) {
    DisValue value = { DIS_VALUE_BOOL, 0u, input ? 1u : 0u };
    return value;
}

DisValue dis_value_int(int64_t input) {
    DisValue value = { DIS_VALUE_INT, 0u, bits_from_i64(input) };
    return value;
}

DisValue dis_value_float(double input) {
    DisValue value = { DIS_VALUE_FLOAT, 0u, bits_from_double(input) };
    return value;
}

DisValue dis_value_object(DisObject *object) {
    if (!object) return dis_value_null();
    DisValue value = { DIS_VALUE_OBJECT, 0u, (uint64_t)(uintptr_t)object };
    return value;
}

DisValueTag dis_value_tag(DisValue value) {
    if (value.tag > DIS_VALUE_OBJECT || value.flags != 0u) return (DisValueTag)UINT32_MAX;
    return (DisValueTag)value.tag;
}

int dis_value_as_bool(DisValue value, int *ok) {
    int valid = value.tag == DIS_VALUE_BOOL && value.flags == 0u && value.payload <= 1u;
    if (ok) *ok = valid;
    return valid ? (int)value.payload : 0;
}

int64_t dis_value_as_int(DisValue value, int *ok) {
    int valid = value.tag == DIS_VALUE_INT && value.flags == 0u;
    if (ok) *ok = valid;
    return valid ? i64_from_bits(value.payload) : 0;
}

double dis_value_as_float(DisValue value, int *ok) {
    int valid = value.tag == DIS_VALUE_FLOAT && value.flags == 0u;
    if (ok) *ok = valid;
    return valid ? double_from_bits(value.payload) : 0.0;
}

DisObject *dis_value_as_object(DisValue value) {
    if (value.tag != DIS_VALUE_OBJECT || value.flags != 0u) return NULL;
    return (DisObject *)(uintptr_t)value.payload;
}

static size_t object_allocation_size(const DisObject *object) {
    size_t payload = object->payload_size ? (size_t)object->payload_size : 1u;
    return sizeof(*object) + payload;
}

static DisObject *find_object(const DisGC *gc, const DisObject *needle) {
    if (!gc || !needle) return NULL;
    for (DisObject *item = gc->objects; item; item = item->next) {
        if (item == needle) return item;
    }
    return NULL;
}

DisGC *dis_gc_create(void) {
    DisGC *gc = (DisGC *)calloc(1, sizeof(*gc));
    if (!gc) return NULL;
    gc->next_object_id = 1u;
    return gc;
}

DisGCStatus dis_gc_set_auto_threshold(DisGC *gc, uint64_t threshold_bytes) {
    if (!gc || gc->collecting) return DIS_GC_INVALID_ARGUMENT;
    gc->auto_threshold = threshold_bytes;
    return DIS_GC_OK;
}

uint64_t dis_gc_get_auto_threshold(const DisGC *gc) {
    return gc ? gc->auto_threshold : 0u;
}

uint64_t dis_gc_get_auto_collections(const DisGC *gc) {
    return gc ? gc->auto_collections : 0u;
}

void dis_gc_destroy(DisGC *gc) {
    if (!gc) return;
    DisObject *object = gc->objects;
    while (object) {
        DisObject *next = object->next;
        if (object->finalizer) object->finalizer((void *)(object + 1));
        free(object);
        object = next;
    }
    DisRootMapNode *map_node = gc->root_maps;
    while (map_node) {
        DisRootMapNode *next = map_node->next;
        free(map_node);
        map_node = next;
    }
    free(gc);
}

DisObject *dis_gc_alloc(DisGC *gc, uint32_t type_id, size_t payload_size,
                        DisObjectTraceFn trace,
                        DisObjectFinalizerFn finalizer) {
    if (!gc || gc->collecting || type_id == 0u ||
        payload_size > SIZE_MAX - sizeof(DisObject) ||
        gc->next_object_id == 0u) return NULL;
    size_t total = sizeof(DisObject) + (payload_size ? payload_size : 1u);
    if (gc->auto_threshold &&
        ((uint64_t)total > gc->auto_threshold ||
         gc->stats.live_bytes > gc->auto_threshold - (uint64_t)total)) {
        uint64_t before = gc->stats.collections;
        DisGCStatus status = dis_gc_collect(gc);
        if (status != DIS_GC_OK) return NULL;
        if (gc->stats.collections != before) gc->auto_collections++;
    }
    if (gc->stats.live_bytes > UINT64_MAX - (uint64_t)total ||
        gc->stats.live_objects == UINT64_MAX || gc->stats.allocations == UINT64_MAX)
        return NULL;
    DisObject *object = (DisObject *)calloc(1, total);
    if (!object) return NULL;
    object->type_id = type_id;
    object->payload_size = (uint64_t)payload_size;
    object->object_id = gc->next_object_id++;
    object->trace = trace;
    object->finalizer = finalizer;
    object->next = gc->objects;
    gc->objects = object;
    gc->stats.allocations++;
    gc->stats.live_objects++;
    gc->stats.live_bytes += (uint64_t)total;
    if (gc->stats.live_bytes > gc->stats.peak_live_bytes)
        gc->stats.peak_live_bytes = gc->stats.live_bytes;
    return object;
}

void *dis_object_payload(DisObject *object) {
    return object ? (void *)(object + 1) : NULL;
}

const void *dis_object_payload_const(const DisObject *object) {
    return object ? (const void *)(object + 1) : NULL;
}

uint32_t dis_object_type(const DisObject *object) {
    return object ? object->type_id : 0u;
}

uint64_t dis_object_id(const DisObject *object) {
    return object ? object->object_id : 0u;
}

size_t dis_object_payload_size(const DisObject *object) {
    if (!object || object->payload_size > (uint64_t)SIZE_MAX) return 0u;
    return (size_t)object->payload_size;
}

int dis_gc_is_alive(const DisGC *gc, const DisObject *object) {
    return find_object(gc, object) != NULL;
}

DisGCStatus dis_gc_set_external_bytes(DisGC *gc, DisObject *object,
                                      uint64_t external_bytes) {
    if (!gc || !object || gc->collecting) return DIS_GC_INVALID_ARGUMENT;
    DisObject *owned = find_object(gc, object);
    if (!owned) return DIS_GC_FOREIGN_OBJECT;
    uint64_t old_bytes = owned->external_bytes;
    if (external_bytes > old_bytes &&
        gc->stats.live_bytes > UINT64_MAX - (external_bytes - old_bytes))
        return DIS_GC_OUT_OF_MEMORY;
    if (external_bytes < old_bytes &&
        gc->stats.live_bytes < old_bytes - external_bytes)
        return DIS_GC_INVALID_ARGUMENT;
    if (external_bytes >= old_bytes)
        gc->stats.live_bytes += external_bytes - old_bytes;
    else
        gc->stats.live_bytes -= old_bytes - external_bytes;
    owned->external_bytes = external_bytes;
    if (gc->stats.live_bytes > gc->stats.peak_live_bytes)
        gc->stats.peak_live_bytes = gc->stats.live_bytes;
    return DIS_GC_OK;
}

DisGCStatus dis_gc_root_push(DisGC *gc, DisRootFrame *frame,
                             DisValue *slots, size_t slot_count,
                             const char *label) {
    if (!gc || !frame || (slot_count && !slots) || frame->owner || gc->collecting)
        return DIS_GC_INVALID_ARGUMENT;
    frame->previous = gc->roots;
    frame->owner = gc;
    frame->slots = slots;
    frame->slot_count = slot_count;
    frame->label = label;
    gc->roots = frame;
    return DIS_GC_OK;
}

static DisGCStatus validate_root_map(const void *frame_base,
                                     const DisRootMap *map) {
    if (!frame_base || !map || (map->slot_count && !map->slot_offsets) ||
        ((uintptr_t)frame_base % (uintptr_t)_Alignof(DisValue)) != 0u)
        return DIS_GC_INVALID_ROOT_MAP;
    if (map->frame_size > UINTPTR_MAX - (uintptr_t)frame_base)
        return DIS_GC_INVALID_ROOT_MAP;
    for (size_t i = 0; i < map->slot_count; ++i) {
        uint32_t offset = map->slot_offsets[i];
        if ((offset % (uint32_t)_Alignof(DisValue)) != 0u ||
            offset > map->frame_size ||
            (uint64_t)offset + (uint64_t)sizeof(DisValue) > map->frame_size)
            return DIS_GC_INVALID_ROOT_MAP;
        for (size_t j = 0; j < i; ++j) {
            if (map->slot_offsets[j] == offset)
                return DIS_GC_INVALID_ROOT_MAP;
        }
    }
    return DIS_GC_OK;
}

DisGCStatus dis_gc_root_push_map(DisGC *gc, DisRootFrame *frame,
                                 const void *frame_base,
                                 const DisRootMap *map,
                                 const char *label) {
    if (!gc || !frame || !frame_base || !map || frame->owner || gc->collecting)
        return DIS_GC_INVALID_ARGUMENT;
    DisGCStatus validation = validate_root_map(frame_base, map);
    if (validation != DIS_GC_OK) return validation;
    DisRootMapNode *node = (DisRootMapNode *)calloc(1, sizeof(*node));
    if (!node) return DIS_GC_OUT_OF_MEMORY;
    node->frame = frame;
    node->frame_base = (const unsigned char *)frame_base;
    node->slot_offsets = map->slot_offsets;
    node->frame_size = map->frame_size;
    node->slot_count = map->slot_count;
    node->next = gc->root_maps;
    gc->root_maps = node;

    frame->previous = gc->roots;
    frame->owner = gc;
    frame->slots = NULL;
    frame->slot_count = map->slot_count;
    frame->label = label;
    gc->roots = frame;
    return DIS_GC_OK;
}

DisGCStatus dis_gc_root_update_map(DisGC *gc, DisRootFrame *frame,
                                   const DisRootMap *map) {
    if (!gc || !frame || !map || frame->owner != gc || gc->collecting)
        return DIS_GC_INVALID_ARGUMENT;
    /* Only the currently executing frame may change its live map. Caller
     * frames remain frozen while a nested callee is active.
     */
    if (gc->roots != frame) return DIS_GC_ROOT_ORDER;
    DisRootMapNode *node = gc->root_maps;
    while (node && node->frame != frame) node = node->next;
    if (!node) return DIS_GC_INVALID_ROOT_MAP;
    if (map->frame_size != node->frame_size)
        return DIS_GC_INVALID_ROOT_MAP;
    DisGCStatus validation = validate_root_map(node->frame_base, map);
    if (validation != DIS_GC_OK) return validation;
    /* Publish all descriptor fields only after complete validation. */
    node->slot_offsets = map->slot_offsets;
    node->slot_count = map->slot_count;
    frame->slot_count = map->slot_count;
    return DIS_GC_OK;
}

DisGCStatus dis_gc_root_pop(DisGC *gc, DisRootFrame *frame) {
    if (!gc || !frame || frame->owner != gc) return DIS_GC_INVALID_ARGUMENT;
    if (gc->roots != frame) return DIS_GC_ROOT_ORDER;
    gc->roots = frame->previous;
    DisRootMapNode **map_cursor = &gc->root_maps;
    while (*map_cursor) {
        if ((*map_cursor)->frame == frame) {
            DisRootMapNode *removed = *map_cursor;
            *map_cursor = removed->next;
            free(removed);
            break;
        }
        map_cursor = &(*map_cursor)->next;
    }
    frame->previous = NULL;
    frame->owner = NULL;
    frame->slots = NULL;
    frame->slot_count = 0u;
    frame->label = NULL;
    return DIS_GC_OK;
}

static int mark_stack_push(MarkContext *context, DisObject *object) {
    if (context->length == context->capacity) {
        size_t capacity = context->capacity ? context->capacity * 2u : 32u;
        if (capacity < context->capacity || capacity > SIZE_MAX / sizeof(DisObject *)) {
            context->status = DIS_GC_OUT_OF_MEMORY;
            return 0;
        }
        DisObject **stack = (DisObject **)realloc(context->stack, capacity * sizeof(*stack));
        if (!stack) {
            context->status = DIS_GC_OUT_OF_MEMORY;
            return 0;
        }
        context->stack = stack;
        context->capacity = capacity;
    }
    context->stack[context->length++] = object;
    return 1;
}

static void mark_value(DisValue value, void *opaque) {
    MarkContext *context = (MarkContext *)opaque;
    if (context->status != DIS_GC_OK) return;
    if (value.tag > DIS_VALUE_OBJECT || value.flags != 0u ||
        (value.tag == DIS_VALUE_NULL && value.payload != 0u) ||
        (value.tag == DIS_VALUE_BOOL && value.payload > 1u)) {
        context->status = DIS_GC_INVALID_ARGUMENT;
        return;
    }
    if (value.tag != DIS_VALUE_OBJECT) return;
    DisObject *candidate = (DisObject *)(uintptr_t)value.payload;
    if (!candidate) {
        context->status = DIS_GC_INVALID_ARGUMENT;
        return;
    }
    DisObject *object = find_object(context->gc, candidate);
    if (!object) {
        context->status = DIS_GC_FOREIGN_OBJECT;
        return;
    }
    if (object->flags & DIS_OBJECT_MARKED) return;
    object->flags |= DIS_OBJECT_MARKED;
    (void)mark_stack_push(context, object);
}

static void clear_marks(DisGC *gc) {
    for (DisObject *object = gc->objects; object; object = object->next)
        object->flags &= ~DIS_OBJECT_MARKED;
}

DisGCStatus dis_gc_collect(DisGC *gc) {
    if (!gc) return DIS_GC_INVALID_ARGUMENT;
    if (gc->collecting) return DIS_GC_REENTRANT;
    gc->collecting = 1;

    MarkContext context = { gc, NULL, 0u, 0u, DIS_GC_OK };
    clear_marks(gc);
    for (DisRootFrame *frame = gc->roots; frame && context.status == DIS_GC_OK;
         frame = frame->previous) {
        DisRootMapNode *map_node = gc->root_maps;
        while (map_node && map_node->frame != frame) map_node = map_node->next;
        for (size_t i = 0; i < frame->slot_count; i++) {
            DisValue value;
            if (map_node) {
                uint32_t offset = map_node->slot_offsets[i];
                if (!map_node->frame_base || offset > map_node->frame_size ||
                    (uint64_t)offset + (uint64_t)sizeof(value) > map_node->frame_size) {
                    context.status = DIS_GC_INVALID_ROOT_MAP;
                    break;
                }
                memcpy(&value, map_node->frame_base + offset, sizeof(value));
            } else if (frame->slots) {
                value = frame->slots[i];
            } else {
                context.status = DIS_GC_INVALID_ROOT_MAP;
                break;
            }
            mark_value(value, &context);
        }
    }

    while (context.length && context.status == DIS_GC_OK) {
        DisObject *object = context.stack[--context.length];
        if (object->trace)
            object->trace((const void *)(object + 1), mark_value, &context);
    }
    free(context.stack);

    if (context.status != DIS_GC_OK) {
        clear_marks(gc);
        gc->collecting = 0;
        return context.status; /* fail closed: no sweep after incomplete marking */
    }

    DisObject **cursor = &gc->objects;
    while (*cursor) {
        DisObject *object = *cursor;
        if (object->flags & DIS_OBJECT_MARKED) {
            object->flags &= ~DIS_OBJECT_MARKED;
            cursor = &object->next;
            continue;
        }
        *cursor = object->next;
        uint64_t base_bytes = (uint64_t)object_allocation_size(object);
        uint64_t bytes = base_bytes;
        if (object->external_bytes > UINT64_MAX - bytes) bytes = UINT64_MAX;
        else bytes += object->external_bytes;
        if (object->finalizer) object->finalizer((void *)(object + 1));
        free(object);
        gc->stats.frees++;
        gc->stats.live_objects--;
        gc->stats.live_bytes = gc->stats.live_bytes >= bytes ? gc->stats.live_bytes - bytes : 0u;
    }
    gc->stats.collections++;
    gc->collecting = 0;
    return DIS_GC_OK;
}

void dis_gc_get_stats(const DisGC *gc, DisGCStats *out_stats) {
    if (!out_stats) return;
    if (!gc) {
        memset(out_stats, 0, sizeof(*out_stats));
        return;
    }
    *out_stats = gc->stats;
}

const char *dis_gc_status_name(DisGCStatus status) {
    switch (status) {
        case DIS_GC_OK: return "ok";
        case DIS_GC_INVALID_ARGUMENT: return "invalid_argument";
        case DIS_GC_ROOT_ORDER: return "root_order";
        case DIS_GC_OUT_OF_MEMORY: return "out_of_memory";
        case DIS_GC_FOREIGN_OBJECT: return "foreign_object";
        case DIS_GC_REENTRANT: return "reentrant";
        case DIS_GC_INVALID_ROOT_MAP: return "invalid_root_map";
        default: return "unknown";
    }
}