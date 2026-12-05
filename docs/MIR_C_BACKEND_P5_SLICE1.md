> **Historical note:** This document records the original post9 scalar-only slice. The current post11 backend also emits managed UTF-8 string constants, concatenation, equality/order, and repetition. Use `MIR_C_BACKEND_P5_SLICE2.md` for the current scope and link requirements (including `disarray_objects.c`).

# Phase 5 — Native MIR-to-C backend, Slice 1

**Status:** experimental / scalar-only / not a production backend replacement.

## What is implemented

`disarray.mir_cbackend.generate_mir_c(module)` emits a C translation unit for
capture-free, non-entry MIR functions in SSA form. `mir_function_symbols(module)`
returns the generated C symbol for each eligible non-entry function.

The first slice supports:

- signed 64-bit integer, binary64 float, boolean, and null constants;
- SSA copies and scalar unary negation / logical-not;
- numeric `+`, `-`, `*`, `/`, `%`, `**` and numeric comparisons;
- scalar equality / inequality;
- CFG `jump`, `branch`, and `return`;
- SSA `phi` and `value_phi`, including loop-carried values;
- `unreachable` and `trap` terminators fail closed with a non-zero status.

Generated C uses `DisValue` constructors/accessors from Runtime ABI v1.3. The
current slice does not allocate managed objects, so it does not yet activate
root maps or automatic GC.

## Explicit exclusions

The module entry function is not emitted. This slice also rejects function and
builtin calls, globals, closure captures, strings, lists, maps, indexing,
iterators, imports, exception edges, mutable non-SSA functions, and unsupported
MIR instructions. These are rejected during generation, before C compilation.

Native integer values are limited to signed 64-bit. Overflow returns status 24
rather than invoking undefined signed-overflow behavior in C. Division by zero
returns status 23; signed 64-bit overflow returns status 24; malformed ABI argument
carriers return status 27. Other non-zero statuses indicate invalid values, unsupported
operations, arity errors, invalid phi entry, or trap/unreachable paths.

## Build and use

```python
from disarray import parse_to_ir, lower_to_mir, generate_mir_c

module = lower_to_mir(parse_to_ir(source, "example.dis"), to_ssa=True)
with open("example.mir.c", "w", encoding="utf-8") as output:
    output.write(generate_mir_c(module, filename="example.dis"))
```

Compile generated C with the CRT include directory, `disarray_abi.c`, and the
platform math library, for example:

```sh
cc -std=c11 -Wall -Wextra -Werror -pedantic \
  -I disarray/crt harness.c example.mir.c \
  disarray/crt/disarray_abi.c -lm -o example-native
```

Each emitted function has this ABI:

```c
DisValue symbol(DisGC *gc, const DisValue *args, size_t argc, int *status);
```

The current slice does not use `gc`; it remains in the signature to preserve a
single ABI for subsequent managed-value slices. A null `status` pointer is
accepted; failures then use an internal status slot.

## Validation boundary

The source-level validation compares native calls against the MIR reference
engine for arithmetic, branch selection, loop-carried Phi values, and signed
remainder behavior. C is compiled under C11 with `-Wall -Wextra -Werror
-pedantic`. This validates only the supported scalar function slice; it does
not establish full language parity or readiness to replace the AST C backend.