# Phase 5 — Native MIR-to-C backend, Slice 3: Unicode string indexing and slicing

**Release:** `4.0.0a5.post12`  
**Status:** experimental, narrow native slice; not a production backend replacement.

## Implemented

- Continue to emit capture-free, non-entry MIR SSA functions supported by prior slices.
- Lower MIR `get_index` on managed strings into a newly allocated managed string containing exactly one Unicode code point.
- Lower MIR `slice` on managed strings into a new managed UTF-8 object using half-open `[start:end]` bounds.
- Count code points by scanning validated UTF-8 sequences; never use byte offsets as source-language string indices.
- Support negative indexing, negative slice bounds, omitted (`null`) slice bounds, Python-compatible clamping, and empty slices.
- Preserve embedded NUL bytes through explicit lengths.
- Treat both operations as allocation safepoints. Generated spill helpers publish live SSA roots before entering the allocator.
- Use temporary owned buffers before managed allocation so the helper does not rely on a view pointer across a collection.

## Semantics

- Ordinary string indexing accepts signed integer indices only; bool is rejected.
- Negative indices are translated relative to the code-point count. An out-of-range index returns internal MIR status 33.
- Slices are half-open. Null start/end mean 0/string length. Negative bounds are translated relative to length, then clamped to `[0, length]`. If end precedes start, the result is empty.
- Bool is accepted as a slice bound to match the current Python-based MIR reference interpreter, but not as a direct index.
- Unicode indexing is by code point, not grapheme cluster. Combining marks remain separately indexable. No normalization or grapheme segmentation is provided.

## Validation

- Native C integration tests cover Arabic, a supplementary-plane emoji, negative indexing, embedded NUL, negative and omitted slice bounds, clamping, empty slices, invalid types, and out-of-range access.
- The MIR reference interpreter is used for differential checks of representative string index/slice results.
- Auto-GC is explicitly enabled with a low threshold in the harness; live source strings survive allocation.
- Strict C11 compile: `-std=c11 -Wall -Wextra -Werror -pedantic`.
- AddressSanitizer, UndefinedBehaviorSanitizer and Leak Detection pass on the generated indexing/slicing auto-GC harness.

## Explicit exclusions

String formatting, normalization, grapheme segmentation, managed list/map access, list/map allocation and mutation, function calls, closures, globals/imports, exception edges/unwind, module entry, production VM/JS MIR backends, and whole-program parity remain unsupported by this slice. The legacy AST C backend remains present. No production-readiness claim is made.

## C link requirements

```sh
cc -std=c11 -Wall -Wextra -Werror -pedantic \
  -I disarray/crt harness.c generated.mir.c \
  disarray/crt/disarray_abi.c disarray/crt/disarray_objects.c \
  -lm -o native-program
```

Generated function ABI remains:

```c
DisValue symbol(DisGC *gc, const DisValue *args, size_t argc, int *status);
```