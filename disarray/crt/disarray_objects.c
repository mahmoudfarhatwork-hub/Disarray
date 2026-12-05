/* Concrete, traced object layouts for Disarray Runtime ABI v1.1. */
#include "disarray_objects.h"

#include <stdlib.h>
#include <string.h>

#define DIS_STRING_MAGIC 0x44535452u
#define DIS_LIST_MAGIC   0x444C5354u
#define DIS_MAP_MAGIC    0x444D4150u
#define DIS_CLOSURE_MAGIC 0x44434C53u
#define DIS_ITER_MAGIC   0x44495452u
#define DIS_ERROR_MAGIC  0x44455252u

typedef struct DisStringPayload {
    uint32_t magic;
    uint32_t reserved;
    size_t length;
    char *bytes;
} DisStringPayload;

typedef struct DisListPayload {
    uint32_t magic;
    uint32_t reserved;
    size_t length;
    size_t capacity;
    DisValue *items;
} DisListPayload;

typedef struct DisMapEntry {
    char *key;
    size_t key_length;
    DisValue value;
} DisMapEntry;

typedef struct DisMapPayload {
    uint32_t magic;
    uint32_t reserved;
    size_t length;
    size_t capacity;
    DisMapEntry *entries;
} DisMapPayload;

typedef struct DisClosurePayload {
    uint32_t magic;
    uint32_t reserved;
    uint64_t function_id;
    size_t capture_count;
    DisValue *captures;
} DisClosurePayload;

typedef struct DisIteratorPayload {
    uint32_t magic;
    uint32_t reserved;
    DisValue source;
    size_t index;
} DisIteratorPayload;

typedef struct DisErrorPayload {
    uint32_t magic;
    uint32_t code;
    size_t message_length;
    char *message;
    DisValue cause;
} DisErrorPayload;

static int utf8_valid(const unsigned char *s, size_t n) {
    size_t i = 0u;
    if (n && !s) return 0;
    while (i < n) {
        unsigned char c = s[i++];
        if (c <= 0x7Fu) continue;
        if (c >= 0xC2u && c <= 0xDFu) {
            if (i >= n || (s[i++] & 0xC0u) != 0x80u) return 0;
        } else if (c >= 0xE0u && c <= 0xEFu) {
            if (i + 1u >= n) return 0;
            unsigned char c1 = s[i++], c2 = s[i++];
            if ((c1 & 0xC0u) != 0x80u || (c2 & 0xC0u) != 0x80u) return 0;
            if ((c == 0xE0u && c1 < 0xA0u) || (c == 0xEDu && c1 >= 0xA0u)) return 0;
        } else if (c >= 0xF0u && c <= 0xF4u) {
            if (i + 2u >= n) return 0;
            unsigned char c1 = s[i++], c2 = s[i++], c3 = s[i++];
            if ((c1 & 0xC0u) != 0x80u || (c2 & 0xC0u) != 0x80u ||
                (c3 & 0xC0u) != 0x80u) return 0;
            if ((c == 0xF0u && c1 < 0x90u) || (c == 0xF4u && c1 >= 0x90u)) return 0;
        } else return 0;
    }
    return 1;
}

static int value_valid_for_heap(const DisGC *gc, DisValue value) {
    if (value.flags != 0u || value.tag > DIS_VALUE_OBJECT) return 0;
    switch (value.tag) {
        case DIS_VALUE_NULL: return value.payload == 0u;
        case DIS_VALUE_BOOL: return value.payload <= 1u;
        case DIS_VALUE_INT:
        case DIS_VALUE_FLOAT: return 1;
        case DIS_VALUE_OBJECT:
            return value.payload != 0u &&
                   dis_gc_is_alive(gc, (const DisObject *)(uintptr_t)value.payload);
        default: return 0;
    }
}

static int get_payload(const DisGC *gc, const DisObject *object,
                       uint32_t expected_type, size_t expected_size,
                       void **out_payload) {
    if (!gc || !object || !out_payload || !dis_gc_is_alive(gc, object) ||
        dis_object_type(object) != expected_type ||
        dis_object_payload_size(object) != expected_size) return 0;
    *out_payload = (void *)dis_object_payload_const(object);
    return 1;
}

static void finalize_string(void *raw) {
    DisStringPayload *string = (DisStringPayload *)raw;
    if (string->magic == DIS_STRING_MAGIC) free(string->bytes);
    string->bytes = NULL;
    string->length = 0u;
    string->magic = 0u;
}

static void trace_list(const void *raw, DisVisitValueFn visit, void *context) {
    const DisListPayload *list = (const DisListPayload *)raw;
    if (list->magic != DIS_LIST_MAGIC) return;
    for (size_t i = 0u; i < list->length; ++i) visit(list->items[i], context);
}

static void finalize_list(void *raw) {
    DisListPayload *list = (DisListPayload *)raw;
    if (list->magic == DIS_LIST_MAGIC) free(list->items);
    list->items = NULL;
    list->length = list->capacity = 0u;
    list->magic = 0u;
}

static void trace_map(const void *raw, DisVisitValueFn visit, void *context) {
    const DisMapPayload *map = (const DisMapPayload *)raw;
    if (map->magic != DIS_MAP_MAGIC) return;
    for (size_t i = 0u; i < map->length; ++i) visit(map->entries[i].value, context);
}

static void finalize_map(void *raw) {
    DisMapPayload *map = (DisMapPayload *)raw;
    if (map->magic == DIS_MAP_MAGIC) {
        for (size_t i = 0u; i < map->length; ++i) free(map->entries[i].key);
        free(map->entries);
    }
    map->entries = NULL;
    map->length = map->capacity = 0u;
    map->magic = 0u;
}

static void trace_closure(const void *raw, DisVisitValueFn visit, void *context) {
    const DisClosurePayload *closure = (const DisClosurePayload *)raw;
    if (closure->magic != DIS_CLOSURE_MAGIC) return;
    for (size_t i = 0u; i < closure->capture_count; ++i)
        visit(closure->captures[i], context);
}

static void finalize_closure(void *raw) {
    DisClosurePayload *closure = (DisClosurePayload *)raw;
    if (closure->magic == DIS_CLOSURE_MAGIC) free(closure->captures);
    closure->captures = NULL;
    closure->capture_count = 0u;
    closure->magic = 0u;
}

static void trace_iterator(const void *raw, DisVisitValueFn visit, void *context) {
    const DisIteratorPayload *iterator = (const DisIteratorPayload *)raw;
    if (iterator->magic == DIS_ITER_MAGIC) visit(iterator->source, context);
}

static void trace_error(const void *raw, DisVisitValueFn visit, void *context) {
    const DisErrorPayload *error = (const DisErrorPayload *)raw;
    if (error->magic == DIS_ERROR_MAGIC) visit(error->cause, context);
}

static void finalize_error(void *raw) {
    DisErrorPayload *error = (DisErrorPayload *)raw;
    if (error->magic == DIS_ERROR_MAGIC) free(error->message);
    error->message = NULL;
    error->message_length = 0u;
    error->magic = 0u;
}

static int set_external(DisGC *gc, DisObject *object, size_t bytes) {
    return dis_gc_set_external_bytes(gc, object, (uint64_t)bytes) == DIS_GC_OK;
}

static int size_multiply(size_t a, size_t b, size_t *out) {
    if (a && b > SIZE_MAX / a) return 0;
    *out = a * b;
    return 1;
}

static int size_add(size_t a, size_t b, size_t *out) {
    if (b > SIZE_MAX - a) return 0;
    *out = a + b;
    return 1;
}

DisObject *dis_string_new(DisGC *gc, const char *utf8, size_t length) {
    if (!gc || (length && !utf8) || !utf8_valid((const unsigned char *)utf8, length) ||
        length == SIZE_MAX) return NULL;
    DisObject *object = dis_gc_alloc(gc, DIS_OBJ_STRING, sizeof(DisStringPayload), NULL, finalize_string);
    if (!object) return NULL;
    DisStringPayload *string = (DisStringPayload *)dis_object_payload(object);
    string->bytes = (char *)malloc(length + 1u);
    if (!string->bytes) return NULL;
    if (length) memcpy(string->bytes, utf8, length);
    string->bytes[length] = '\0';
    string->length = length;
    string->magic = DIS_STRING_MAGIC;
    if (!set_external(gc, object, length + 1u)) { free(string->bytes); string->bytes = NULL; return NULL; }
    return object;
}

int dis_string_view(const DisGC *gc, const DisObject *object, DisStringView *out_view) {
    void *raw = NULL;
    if (!out_view || !get_payload(gc, object, DIS_OBJ_STRING, sizeof(DisStringPayload), &raw)) return 0;
    const DisStringPayload *string = (const DisStringPayload *)raw;
    if (string->magic != DIS_STRING_MAGIC || !string->bytes) return 0;
    out_view->data = string->bytes;
    out_view->length = string->length;
    return 1;
}

DisObject *dis_list_new(DisGC *gc, size_t initial_capacity) {
    size_t bytes = 0u;
    if (!gc || !size_multiply(initial_capacity, sizeof(DisValue), &bytes)) return NULL;
    DisObject *object = dis_gc_alloc(gc, DIS_OBJ_LIST, sizeof(DisListPayload), trace_list, finalize_list);
    if (!object) return NULL;
    DisListPayload *list = (DisListPayload *)dis_object_payload(object);
    list->magic = DIS_LIST_MAGIC;
    if (initial_capacity) {
        list->items = (DisValue *)calloc(initial_capacity, sizeof(DisValue));
        if (!list->items || !set_external(gc, object, bytes)) { free(list->items); list->items = NULL; return NULL; }
    }
    list->capacity = initial_capacity;
    return object;
}

int dis_list_length(const DisGC *gc, const DisObject *object, size_t *out_length) {
    void *raw = NULL;
    if (!out_length || !get_payload(gc, object, DIS_OBJ_LIST, sizeof(DisListPayload), &raw)) return 0;
    const DisListPayload *list = (const DisListPayload *)raw;
    if (list->magic != DIS_LIST_MAGIC) return 0;
    *out_length = list->length;
    return 1;
}

int dis_list_get(const DisGC *gc, const DisObject *object, size_t index, DisValue *out_value) {
    void *raw = NULL;
    if (!out_value || !get_payload(gc, object, DIS_OBJ_LIST, sizeof(DisListPayload), &raw)) return 0;
    const DisListPayload *list = (const DisListPayload *)raw;
    if (list->magic != DIS_LIST_MAGIC || index >= list->length) return 0;
    *out_value = list->items[index];
    return 1;
}

static int list_reserve(DisGC *gc, DisObject *object, DisListPayload *list, size_t needed) {
    if (needed <= list->capacity) return 1;
    size_t capacity = list->capacity ? list->capacity : 4u;
    while (capacity < needed) {
        if (capacity > SIZE_MAX / 2u) { capacity = needed; break; }
        capacity *= 2u;
    }
    size_t bytes = 0u;
    if (!size_multiply(capacity, sizeof(DisValue), &bytes)) return 0;
    DisValue *items = (DisValue *)realloc(list->items, bytes);
    if (!items) return 0;
    if (capacity > list->capacity)
        memset(items + list->capacity, 0, (capacity - list->capacity) * sizeof(DisValue));
    list->items = items;
    list->capacity = capacity;
    return set_external(gc, object, bytes);
}

int dis_list_set(DisGC *gc, DisObject *object, size_t index, DisValue value) {
    void *raw = NULL;
    if (!get_payload(gc, object, DIS_OBJ_LIST, sizeof(DisListPayload), &raw) ||
        !value_valid_for_heap(gc, value)) return 0;
    DisListPayload *list = (DisListPayload *)raw;
    if (list->magic != DIS_LIST_MAGIC || index >= list->length) return 0;
    list->items[index] = value;
    return 1;
}

int dis_list_append(DisGC *gc, DisObject *object, DisValue value) {
    void *raw = NULL;
    if (!get_payload(gc, object, DIS_OBJ_LIST, sizeof(DisListPayload), &raw) ||
        !value_valid_for_heap(gc, value)) return 0;
    DisListPayload *list = (DisListPayload *)raw;
    if (list->magic != DIS_LIST_MAGIC || list->length == SIZE_MAX ||
        !list_reserve(gc, object, list, list->length + 1u)) return 0;
    list->items[list->length++] = value;
    return 1;
}

DisObject *dis_map_new(DisGC *gc, size_t initial_capacity) {
    size_t bytes = 0u;
    if (!gc || !size_multiply(initial_capacity, sizeof(DisMapEntry), &bytes)) return NULL;
    DisObject *object = dis_gc_alloc(gc, DIS_OBJ_MAP, sizeof(DisMapPayload), trace_map, finalize_map);
    if (!object) return NULL;
    DisMapPayload *map = (DisMapPayload *)dis_object_payload(object);
    map->magic = DIS_MAP_MAGIC;
    if (initial_capacity) {
        map->entries = (DisMapEntry *)calloc(initial_capacity, sizeof(DisMapEntry));
        if (!map->entries || !set_external(gc, object, bytes)) { free(map->entries); map->entries = NULL; return NULL; }
    }
    map->capacity = initial_capacity;
    return object;
}

int dis_map_length(const DisGC *gc, const DisObject *object, size_t *out_length) {
    void *raw = NULL;
    if (!out_length || !get_payload(gc, object, DIS_OBJ_MAP, sizeof(DisMapPayload), &raw)) return 0;
    const DisMapPayload *map = (const DisMapPayload *)raw;
    if (map->magic != DIS_MAP_MAGIC) return 0;
    *out_length = map->length;
    return 1;
}

static size_t map_find(const DisMapPayload *map, const char *key, size_t length) {
    for (size_t i = 0u; i < map->length; ++i)
        if (map->entries[i].key_length == length &&
            (length == 0u || memcmp(map->entries[i].key, key, length) == 0)) return i;
    return SIZE_MAX;
}

static int map_reserve(DisGC *gc, DisObject *object, DisMapPayload *map, size_t needed) {
    if (needed <= map->capacity) return 1;
    size_t capacity = map->capacity ? map->capacity : 4u;
    while (capacity < needed) {
        if (capacity > SIZE_MAX / 2u) { capacity = needed; break; }
        capacity *= 2u;
    }
    size_t bytes = 0u, key_bytes = 0u, total_bytes = 0u;
    if (!size_multiply(capacity, sizeof(DisMapEntry), &bytes)) return 0;
    for (size_t i = 0u; i < map->length; ++i) {
        size_t one_key = 0u;
        if (!size_add(map->entries[i].key_length, 1u, &one_key) ||
            !size_add(key_bytes, one_key, &key_bytes)) return 0;
    }
    if (!size_add(bytes, key_bytes, &total_bytes)) return 0;
    DisMapEntry *entries = (DisMapEntry *)realloc(map->entries, bytes);
    if (!entries) return 0;
    memset(entries + map->capacity, 0, (capacity - map->capacity) * sizeof(DisMapEntry));
    map->entries = entries;
    map->capacity = capacity;
    return set_external(gc, object, total_bytes);
}

int dis_map_set(DisGC *gc, DisObject *object, const char *key, size_t key_length, DisValue value) {
    void *raw = NULL;
    if ((key_length && !key) || key_length == SIZE_MAX ||
        !utf8_valid((const unsigned char *)key, key_length) ||
        !value_valid_for_heap(gc, value) ||
        !get_payload(gc, object, DIS_OBJ_MAP, sizeof(DisMapPayload), &raw)) return 0;
    DisMapPayload *map = (DisMapPayload *)raw;
    if (map->magic != DIS_MAP_MAGIC) return 0;
    size_t found = map_find(map, key, key_length);
    if (found != SIZE_MAX) { map->entries[found].value = value; return 1; }
    if (map->length == SIZE_MAX || !map_reserve(gc, object, map, map->length + 1u)) return 0;
    char *copy = (char *)malloc(key_length + 1u);
    if (!copy) return 0;
    if (key_length) memcpy(copy, key, key_length);
    copy[key_length] = '\0';
    size_t prior_external = 0u, entries_bytes = 0u, new_external = 0u, one_key = 0u;
    if (!size_multiply(map->capacity, sizeof(DisMapEntry), &entries_bytes)) { free(copy); return 0; }
    for (size_t i = 0u; i < map->length; ++i) {
        if (!size_add(map->entries[i].key_length, 1u, &one_key) ||
            !size_add(prior_external, one_key, &prior_external)) { free(copy); return 0; }
    }
    if (!size_add(key_length, 1u, &one_key) ||
        !size_add(entries_bytes, prior_external, &new_external) ||
        !size_add(new_external, one_key, &new_external) ||
        !set_external(gc, object, new_external)) { free(copy); return 0; }
    map->entries[map->length].key = copy;
    map->entries[map->length].key_length = key_length;
    map->entries[map->length].value = value;
    map->length++;
    return 1;
}

int dis_map_get(const DisGC *gc, const DisObject *object, const char *key, size_t key_length,
                DisValue *out_value, int *out_found) {
    void *raw = NULL;
    if (!out_value || !out_found || (key_length && !key) ||
        !utf8_valid((const unsigned char *)key, key_length) ||
        !get_payload(gc, object, DIS_OBJ_MAP, sizeof(DisMapPayload), &raw)) return 0;
    const DisMapPayload *map = (const DisMapPayload *)raw;
    if (map->magic != DIS_MAP_MAGIC) return 0;
    size_t found = map_find(map, key, key_length);
    *out_found = found != SIZE_MAX;
    *out_value = found == SIZE_MAX ? dis_value_null() : map->entries[found].value;
    return 1;
}

DisObject *dis_closure_new(DisGC *gc, uint64_t function_id,
                           const DisValue *captures, size_t capture_count) {
    size_t bytes = 0u;
    if (!gc || (capture_count && !captures) ||
        !size_multiply(capture_count, sizeof(DisValue), &bytes)) return NULL;
    for (size_t i = 0u; i < capture_count; ++i)
        if (!value_valid_for_heap(gc, captures[i])) return NULL;
    DisObject *object = dis_gc_alloc(gc, DIS_OBJ_CLOSURE, sizeof(DisClosurePayload), trace_closure, finalize_closure);
    if (!object) return NULL;
    DisClosurePayload *closure = (DisClosurePayload *)dis_object_payload(object);
    closure->magic = DIS_CLOSURE_MAGIC;
    closure->function_id = function_id;
    if (capture_count) {
        closure->captures = (DisValue *)malloc(bytes);
        if (!closure->captures) return NULL;
        memcpy(closure->captures, captures, bytes);
        if (!set_external(gc, object, bytes)) { free(closure->captures); closure->captures = NULL; return NULL; }
    }
    closure->capture_count = capture_count;
    return object;
}

int dis_closure_function_id(const DisGC *gc, const DisObject *object, uint64_t *out_id) {
    void *raw = NULL;
    if (!out_id || !get_payload(gc, object, DIS_OBJ_CLOSURE, sizeof(DisClosurePayload), &raw)) return 0;
    const DisClosurePayload *closure = (const DisClosurePayload *)raw;
    if (closure->magic != DIS_CLOSURE_MAGIC) return 0;
    *out_id = closure->function_id;
    return 1;
}

int dis_closure_capture_count(const DisGC *gc, const DisObject *object, size_t *out_count) {
    void *raw = NULL;
    if (!out_count || !get_payload(gc, object, DIS_OBJ_CLOSURE, sizeof(DisClosurePayload), &raw)) return 0;
    const DisClosurePayload *closure = (const DisClosurePayload *)raw;
    if (closure->magic != DIS_CLOSURE_MAGIC) return 0;
    *out_count = closure->capture_count;
    return 1;
}

int dis_closure_capture_get(const DisGC *gc, const DisObject *object, size_t index, DisValue *out_value) {
    void *raw = NULL;
    if (!out_value || !get_payload(gc, object, DIS_OBJ_CLOSURE, sizeof(DisClosurePayload), &raw)) return 0;
    const DisClosurePayload *closure = (const DisClosurePayload *)raw;
    if (closure->magic != DIS_CLOSURE_MAGIC || index >= closure->capture_count) return 0;
    *out_value = closure->captures[index];
    return 1;
}

int dis_closure_capture_set(DisGC *gc, DisObject *object, size_t index, DisValue value) {
    void *raw = NULL;
    if (!value_valid_for_heap(gc, value) ||
        !get_payload(gc, object, DIS_OBJ_CLOSURE, sizeof(DisClosurePayload), &raw)) return 0;
    DisClosurePayload *closure = (DisClosurePayload *)raw;
    if (closure->magic != DIS_CLOSURE_MAGIC || index >= closure->capture_count) return 0;
    closure->captures[index] = value;
    return 1;
}

DisObject *dis_iterator_new(DisGC *gc, DisObject *list_object) {
    size_t length = 0u;
    if (!dis_list_length(gc, list_object, &length)) return NULL;
    (void)length;
    DisObject *object = dis_gc_alloc(gc, DIS_OBJ_ITERATOR, sizeof(DisIteratorPayload), trace_iterator, NULL);
    if (!object) return NULL;
    DisIteratorPayload *iterator = (DisIteratorPayload *)dis_object_payload(object);
    iterator->magic = DIS_ITER_MAGIC;
    iterator->source = dis_value_object(list_object);
    return object;
}

int dis_iterator_next(DisGC *gc, DisObject *object, DisValue *out_value, int *out_has_value) {
    void *raw = NULL;
    if (!out_value || !out_has_value ||
        !get_payload(gc, object, DIS_OBJ_ITERATOR, sizeof(DisIteratorPayload), &raw)) return 0;
    DisIteratorPayload *iterator = (DisIteratorPayload *)raw;
    if (iterator->magic != DIS_ITER_MAGIC) return 0;
    DisObject *source = dis_value_as_object(iterator->source);
    size_t length = 0u;
    if (!dis_list_length(gc, source, &length)) return 0;
    if (iterator->index >= length) {
        *out_value = dis_value_null();
        *out_has_value = 0;
        return 1;
    }
    if (!dis_list_get(gc, source, iterator->index, out_value)) return 0;
    iterator->index++;
    *out_has_value = 1;
    return 1;
}

DisObject *dis_error_new(DisGC *gc, uint32_t code, const char *message, size_t message_length) {
    if (!gc || (message_length && !message) ||
        !utf8_valid((const unsigned char *)message, message_length) || message_length == SIZE_MAX) return NULL;
    DisObject *object = dis_gc_alloc(gc, DIS_OBJ_ERROR, sizeof(DisErrorPayload), trace_error, finalize_error);
    if (!object) return NULL;
    DisErrorPayload *error = (DisErrorPayload *)dis_object_payload(object);
    error->message = (char *)malloc(message_length + 1u);
    if (!error->message) return NULL;
    if (message_length) memcpy(error->message, message, message_length);
    error->message[message_length] = '\0';
    error->message_length = message_length;
    error->code = code;
    error->cause = dis_value_null();
    error->magic = DIS_ERROR_MAGIC;
    if (!set_external(gc, object, message_length + 1u)) { free(error->message); error->message = NULL; return NULL; }
    return object;
}

int dis_error_code(const DisGC *gc, const DisObject *object, uint32_t *out_code) {
    void *raw = NULL;
    if (!out_code || !get_payload(gc, object, DIS_OBJ_ERROR, sizeof(DisErrorPayload), &raw)) return 0;
    const DisErrorPayload *error = (const DisErrorPayload *)raw;
    if (error->magic != DIS_ERROR_MAGIC) return 0;
    *out_code = error->code;
    return 1;
}

int dis_error_message(const DisGC *gc, const DisObject *object, DisStringView *out_message) {
    void *raw = NULL;
    if (!out_message || !get_payload(gc, object, DIS_OBJ_ERROR, sizeof(DisErrorPayload), &raw)) return 0;
    const DisErrorPayload *error = (const DisErrorPayload *)raw;
    if (error->magic != DIS_ERROR_MAGIC || !error->message) return 0;
    out_message->data = error->message;
    out_message->length = error->message_length;
    return 1;
}

int dis_error_set_cause(DisGC *gc, DisObject *object, DisValue cause) {
    void *raw = NULL;
    if (!value_valid_for_heap(gc, cause) ||
        !get_payload(gc, object, DIS_OBJ_ERROR, sizeof(DisErrorPayload), &raw)) return 0;
    DisErrorPayload *error = (DisErrorPayload *)raw;
    if (error->magic != DIS_ERROR_MAGIC ||
        (cause.tag == DIS_VALUE_OBJECT &&
         dis_object_type(dis_value_as_object(cause)) != DIS_OBJ_ERROR)) return 0;
    error->cause = cause;
    return 1;
}

int dis_error_cause(const DisGC *gc, const DisObject *object, DisValue *out_cause) {
    void *raw = NULL;
    if (!out_cause || !get_payload(gc, object, DIS_OBJ_ERROR, sizeof(DisErrorPayload), &raw)) return 0;
    const DisErrorPayload *error = (const DisErrorPayload *)raw;
    if (error->magic != DIS_ERROR_MAGIC) return 0;
    *out_cause = error->cause;
    return 1;
}