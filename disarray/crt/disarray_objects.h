/* Disarray managed object layouts — Runtime ABI v1.1 experimental API. */
#ifndef DISARRAY_OBJECTS_H
#define DISARRAY_OBJECTS_H

#include "disarray_abi.h"

#ifdef __cplusplus
extern "C" {
#endif

typedef struct DisStringView {
    const char *data;
    size_t length;
} DisStringView;

/* Strings are immutable, length-delimited UTF-8 (embedded NUL is permitted). */
DisObject *dis_string_new(DisGC *gc, const char *utf8, size_t length);
int dis_string_view(const DisGC *gc, const DisObject *string,
                    DisStringView *out_view);

/* Lists own a growable array of DisValue slots and trace every live element. */
DisObject *dis_list_new(DisGC *gc, size_t initial_capacity);
int dis_list_length(const DisGC *gc, const DisObject *list, size_t *out_length);
int dis_list_get(const DisGC *gc, const DisObject *list, size_t index,
                 DisValue *out_value);
int dis_list_set(DisGC *gc, DisObject *list, size_t index, DisValue value);
int dis_list_append(DisGC *gc, DisObject *list, DisValue value);

/* Maps use immutable UTF-8 byte strings as keys; insertion order is retained. */
DisObject *dis_map_new(DisGC *gc, size_t initial_capacity);
int dis_map_length(const DisGC *gc, const DisObject *map, size_t *out_length);
int dis_map_set(DisGC *gc, DisObject *map, const char *key, size_t key_length,
                DisValue value);
int dis_map_get(const DisGC *gc, const DisObject *map,
                const char *key, size_t key_length,
                DisValue *out_value, int *out_found);

/* A closure stores a stable compiler-assigned function ID and traced captures. */
DisObject *dis_closure_new(DisGC *gc, uint64_t function_id,
                           const DisValue *captures, size_t capture_count);
int dis_closure_function_id(const DisGC *gc, const DisObject *closure,
                            uint64_t *out_function_id);
int dis_closure_capture_count(const DisGC *gc, const DisObject *closure,
                              size_t *out_count);
int dis_closure_capture_get(const DisGC *gc, const DisObject *closure,
                            size_t index, DisValue *out_value);
int dis_closure_capture_set(DisGC *gc, DisObject *closure,
                            size_t index, DisValue value);

/* List iterator: retains its source list; appends before exhaustion are visible. */
DisObject *dis_iterator_new(DisGC *gc, DisObject *list);
int dis_iterator_next(DisGC *gc, DisObject *iterator,
                      DisValue *out_value, int *out_has_value);

/* Errors trace an optional cause and own a UTF-8 message buffer. */
DisObject *dis_error_new(DisGC *gc, uint32_t code,
                         const char *message, size_t message_length);
int dis_error_code(const DisGC *gc, const DisObject *error, uint32_t *out_code);
int dis_error_message(const DisGC *gc, const DisObject *error,
                      DisStringView *out_message);
int dis_error_set_cause(DisGC *gc, DisObject *error, DisValue cause);
int dis_error_cause(const DisGC *gc, const DisObject *error,
                    DisValue *out_cause);

#ifdef __cplusplus
}
#endif

#endif /* DISARRAY_OBJECTS_H */