# Phase 5 — Native MIR-to-C backend, Slice 2: managed string constants

**Release:** `4.0.0a5.post11`  
**Status:** experimental, narrow native slice; not a production backend replacement.

## Implemented

- Continue to emit capture-free, non-entry MIR SSA functions supported by Slice 1.
- Lower MIR `const` instructions whose literal kind is `str` to immutable managed UTF-8 objects using Runtime ABI `dis_string_new()`.
- Treat each string materialization as an allocation safepoint in `disarray.rootmaps`; live managed-capable SSA values and arguments are spilled before entering the allocator.
- Support string concatenation with `+`, content equality/inequality, lexicographic comparisons, and repetition by an integer in either operand order. These binary operations use existing MIR safepoints; the allocating paths spill operands before calling the allocator.
- Encode string bytes as fixed-width C octal escapes and pass the exact UTF-8 byte length. Embedded NUL bytes are preserved.
- Return objects through `dis_value_object()`. A valid `DisGC *` is required; when it is absent or allocation fails, generated code returns `DIS_MIR_STATUS_MANAGED_ALLOCATION` (31) through the shared cleanup path. Result-size overflow returns status 32.
- Preserve the Runtime default: allocation-triggered GC remains disabled unless a host explicitly configures a threshold.

## Validation evidence

- UTF-8 plus embedded-NUL string round-trip through generated native C.
- Auto-GC stress: typed managed string arguments remain alive through literal allocation, concatenation, and repetition; a later explicit collection reclaims temporary strings after their lifetimes end.
- Differential checks against the MIR reference interpreter for concatenation, equality, ordering, and repetition.
- Fail-closed test for `gc == NULL`.
- Strict C11 compile: `-std=c11 -Wall -Wextra -Werror -pedantic`.
- AddressSanitizer, UndefinedBehaviorSanitizer and Leak Detection pass on the generated auto-GC stress harness.
- Full validation is recorded in `VALIDATION_REPORT.md` and `docs/PHASE5_POST11_MANAGED_STRINGS_REPORT_AR.md`.

## Explicit exclusions

This slice supports string literal materialization, concatenation, equality, ordering, and repetition. It does not implement string indexing, slicing, formatting, conversion, or Unicode-aware character extraction. Managed lists/maps, closure/call emission, globals/imports, exception edges/unwind, and module entry remain unsupported. The legacy AST C backend remains in place; VM and JavaScript MIR backends are not delivered. No production-readiness or cross-backend parity claim is made.

## C link requirements

Link generated C with both `disarray/crt/disarray_abi.c` and `disarray/crt/disarray_objects.c`, include `disarray/crt`, and link the platform math library:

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