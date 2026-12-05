# Disarray 4.0.0a5.post13 — Validation Report

Date: 2026-11-10

## Automated tests

- Focused managed-string/MIR C backend/root-map tests: **25 passed**.
- `python -m pytest -q --ignore=tests/test_native.py`: **225 passed**.
- `python -m pytest -q tests/test_native.py`: **3 passed** (separate invocation).
- Partitioned total: **228/228 passed**. This is not a single-process full-suite claim.

## Native C checks

- Generated indexing/slicing harness compiled using `-std=c11 -Wall -Wextra -Werror -pedantic`.
- The same harness passed AddressSanitizer, UndefinedBehaviorSanitizer, and Leak Detection with Auto-GC explicitly enabled at a low threshold.
- Tested Arabic code points, a supplementary-plane emoji, negative indices, NUL-containing strings, omitted/negative/clamped slice bounds, empty slices, invalid operand types, out-of-range indexing, and source-root survival.

## Package checks

Package build/install checks are recorded here after the post12 wheel is built and installed in a clean virtual environment.

## Scope limitations

This release only extends the experimental non-entry, capture-free native MIR-to-C slice. Lists/maps, calls, closures, globals/imports, exceptions/unwind, module entry, and production MIR VM/JS backends are not delivered. Auto-GC remains disabled by default.
- Wheel built: `disarray_lang-4.0.0a5.post12-py3-none-any.whl`.
- Installed wheel in a fresh Python virtual environment; package metadata and `disarray version` reported `4.0.0a5.post12`.
- `pip check`: no broken requirements.
- Packaged CLI ran `examples/fibonacci.dis` and printed Fibonacci values through F(14) as expected.
## post13 — Native MIR managed List slice

- Added managed List construction, indexed reads and indexed writes to the experimental MIR-to-C backend.
- Added negative-index, invalid-index-type and out-of-range checks.
- Added a native C11 Auto-GC stress harness verifying that a managed string element remains live while a List is constructed and accessed.
- Targeted tests: 42 passed. Full extracted workspace: 229 passed in one run.
- This does not complete List builtins/iterators, Map, module entry, or MIR VM/JS parity.
