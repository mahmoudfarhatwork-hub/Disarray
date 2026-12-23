## [4.0.0a5.post13] — 2026-12-06

### Added — experimental native MIR managed List slice
- Add MIR-to-C lowering for managed List construction (make_list), indexed reads (get_index), and indexed writes (set_index).
- Normalize negative list indexes, reject bool/non-integer indexes, and report out-of-range access with a distinct runtime status.
- Keep source values live through list allocation using the existing Root Map spill protocol.
- Add a C11 native regression harness with allocation-triggered GC stress for managed list elements.

### Validation
- Full extracted workspace: 229 pytest tests passed in one run.
- Targeted MIR C backend, managed strings, Root Maps and MIR runtime group: 42 passed.
- Native harness compiled with -std=c11 -Wall -Wextra -Werror -pedantic.

### Scope boundary
- List builtins, iterators, Map operations, slicing, VM/JS MIR migration, module entry and full backend parity remain incomplete.
- This is an experimental alpha slice, not a production-ready native backend.

# سجل التغييرات — Disarray

## [4.0.0a5.post12] — 2026-11-10

### Added — P5 native MIR Unicode string indexing and slicing
- Add native MIR `get_index` for managed strings; negative indices are normalized against Unicode code-point count, not UTF-8 byte length.
- Add native MIR `slice` for managed strings with omitted (`null`) bounds, negative bounds, and Python-compatible clamping of out-of-range boundaries.
- Preserve embedded NUL bytes and produce new managed UTF-8 string objects for indexed code points and slices.
- Add defensive UTF-8 boundary scanning; invalid sequences fail closed even though the managed-string constructor already validates UTF-8.
- Keep `bool` invalid for ordinary string indexing; allow bool slice bounds to match the Python reference interpreter's slice semantics.
- Treat `get_index` and `slice` as allocation safepoints. Generated spills and active root maps protect source values before allocation-triggered collection.
- Add differential checks against the MIR reference interpreter and native auto-GC stress tests covering Arabic, supplementary-plane emoji, negative indices, NUL bytes, clamped/empty slices, and error cases.

### Validation
- Focused managed-string/MIR C backend/root-map tests: **25 passed**.
- All tests excluding `tests/test_native.py`: **225 passed**.
- Legacy native test module, separate invocation: **3 passed**; partitioned total **228/228**.
- Generated native C compiles under strict C11: `-std=c11 -Wall -Wextra -Werror -pedantic`.
- Unicode indexing/slicing auto-GC harness: **PASS** under AddressSanitizer + UndefinedBehaviorSanitizer + Leak Detection.
- Automatic GC remains disabled by default. Evidence covers supported MIR string operations only; it does not make the MIR backend production-ready.

### Semantics and phase boundary
- String indices count Unicode code points, not bytes and not grapheme clusters. A combining sequence may therefore occupy more than one index.
- String slicing is half-open `[start:end]`, uses negative-bound normalization and clamps to `[0, length]`; omitted bounds map to the beginning/end.
- This increment does not add string formatting, grapheme segmentation, normalization, managed List/Map operations, function calls, closures, globals, exception/unwind emission, module entry, or MIR VM/JS backends.

## [4.0.0a5.post11] — 2026-11-10

### Added — P5 native MIR managed string allocation
- Lower MIR UTF-8 string constants to `dis_string_new()` calls and `DisValue` object carriers in generated C.
- Implement managed string concatenation (`+`), content equality (`==`/`!=`), lexicographic ordering (`<`, `<=`, `>`, `>=`), and repetition (`string * int` / `int * string`).
- Treat string materialization and binary string operations as safepoints; publish live SSA/argument roots before entering any allocating Runtime path.
- Encode UTF-8 bytes with fixed-width C octal escapes and pass the explicit byte length, preserving embedded NUL bytes.
- Require a valid `DisGC *` for managed string operations; fail closed with MIR status 31 when no heap is supplied or allocation fails; size overflow returns status 32.
- Add native integration tests for UTF-8/embedded-NUL round trips, string operations/parity, managed argument survival during allocation-triggered GC, and fail-closed no-GC behavior.
- Silence dead-SSA C warnings so strict `-Werror` builds remain deterministic for functions containing dead values.

### Validation
- Focused MIR C backend + Root Maps + managed strings/operations: **24 passed**.
- All tests excluding `tests/test_native.py`: **224 passed**.
- Legacy native C corpus in a separate invocation: **3 passed**; partitioned total **227/227**.
- Generated native C built under strict C11 flags: `-std=c11 -Wall -Wextra -Werror -pedantic`.
- Managed-string allocation/rooting harness: **PASS** under AddressSanitizer + UndefinedBehaviorSanitizer + Leak Detection.
- Built the `post11` wheel, installed it into a fresh virtual environment, passed `pip check`, and ran the packaged CLI against `examples/fibonacci.dis`.
- Auto-GC remains disabled by default. Stress evidence covers only the implemented generated string paths; it does not complete the full string API or make the overall backend production-ready.

### Phase boundary
- P5 now covers scalar operations, root-frame registration/spill/map/pop, managed UTF-8 string constants, concatenation, comparisons, and repetition. String indexing/slicing/formatting, lists/maps, calls, closures, globals, exceptions/unwind, module entry, and VM/JS MIR backend migration remain open.

## [4.0.0a5.post10] — 2026-11-10

### Added — P5 native MIR root-frame integration (supported slice)
- Integrate `RootMapPlan` into `generate_mir_c()`; the generated translation unit now carries the stable frame layouts and per-safepoint spill helpers from the MIR liveness plan.
- Register a per-function root frame when a `DisGC` is supplied, spill each live managed-capable SSA/argument value before publishing its safepoint map, and route all generated return/trap/unreachable and runtime-error exits through one LIFO cleanup path.
- Keep `gc == NULL` behavior compatible with the previous scalar emitter; root-frame push/map/pop failures have dedicated native status values 28–30.
- Harden zero-slot generated C frames so strict C11 builds do not emit zero-iteration unsigned loops or unused-parameter warnings.
- Add a native C integration test for managed argument forwarding, nested-frame LIFO cleanup, collection after the caller drops its root, and cleanup after a fail-closed runtime type error.

### Validation
- Focused MIR C backend + Root Maps tests: **20 passed**.
- All tests excluding the legacy native C corpus: **220 passed**.
- Legacy native C corpus in its separate pytest invocation: **3 passed**.
- Partitioned total: **223/223 passed**. The native corpus is still run separately; no single-process 223-test claim is made.
- Generated native C compiled with C11 strict flags: `-std=c11 -Wall -Wextra -Werror -pedantic`.
- Automatic GC remains disabled by default. This increment does not add managed allocations, strings/collections, calls, closures, or production-backend parity.

### Phase boundary
- Root-frame registration, SSA spill, safepoint-map switching, and LIFO cleanup are now wired into the current supported MIR-to-C slice only. P5 still needs managed operations and allocation/GC stress before auto-GC can be enabled in generated programs.

## [4.0.0a5.post9] — 2026-11-10

### Added — Phase 5, first native MIR-to-C slice
- Add `disarray.mir_cbackend.generate_mir_c()` and `mir_function_symbols()`.
- Emit capture-free non-entry SSA functions using Runtime ABI `DisValue` carriers.
- Support scalar constants, SSA copies, integer/float arithmetic, comparisons, unary operations, scalar truthiness, CFG branches/jumps/returns, and loop-carried `phi` values.
- Reject unsupported operations, managed constants, closure captures, exception edges, globals and calls during generation rather than silently changing behavior.
- Guard signed 64-bit overflow and division by zero with explicit runtime status values.
- Keep the AST C backend and module entry path unchanged; no automatic GC or managed-object support is enabled by this slice.

### Validation
- New native MIR backend tests: **6 passed** (pytest and dependency-free runner).
- Targeted MIR structural/runtime group: **41 passed**.
- Partitioned full pytest coverage: **219 passed** excluding the legacy C corpus, plus **3 passed** in the separate legacy Native C test module (**222/222 combined**).
- Strict C11 compilation with `-Wall -Wextra -Werror -pedantic`: **PASS**; generated arithmetic/CFG slice also passed ASan + UBSan + leak detection.
- A one-process full pytest invocation timed out at the legacy `test_native_matches_vm_for_all_programs`; that module passed when run separately. No single-process full-suite pass is claimed.

### Phase boundary
- P5 has started, but remains in progress. The current emitter handles only scalar non-entry SSA functions. VM bytecode migration, native managed values and GC-root integration, builtins, exceptions, closures, JS codegen and whole-program parity remain open.

## [4.0.0a5.post8] — 2026-11-10

### Added — Runtime ABI v1.3 opt-in allocation-triggered GC
- Add `dis_gc_set_auto_threshold(gc, bytes)`; zero disables automatic collection and is the default.
- Add threshold and automatic collection-count accessors.
- Run a complete mark/sweep before allocation when projected managed live bytes exceed the configured threshold.
- Abort the pending allocation and return `NULL` if root tracing fails; no partial sweep is allowed.
- Preserve public `DisValue` and `DisRootFrame` layouts; verify the archived ABI v1.0 client.

### Validation
- Full pytest: **216 passed, 0 failed**.
- Dependency-free standalone runner: **216 passed, 0 failed**.
- Strict C11 ABI harness: **PASS**.
- ASan + UBSan + Leak Detection: **PASS**.
- Auto-GC tested with root-map frames, cyclic references, dead-root reclamation, and fail-closed foreign-reference handling.

### Phase boundary
- P4 is closed for Runtime ABI/heap/GC APIs. Compiler activation and MIR SSA root spilling in a production backend are P5 responsibilities; automatic GC remains disabled by default.


<div dir="rtl">

## [4.0.0a5.post7] — 2026-11-10

### Added — generated SSA spill helpers and exit metadata
- Extend `RootMapPlan.to_c()` with one `*_spill_spN` helper per safepoint.
- Helpers accept the live managed-capable `DisValue` operands, copy them to fixed frame slots, then publish the matching active root map. The store-before-map-update order is explicit and tested under the C runtime.
- Add per-function `exit_cleanups` metadata for `return`, `trap`, and `unreachable`, plus generated `*_unwind` cleanup helper for exceptions leaving the function.
- Record internal exception-to-catch edges separately and state that the current frame must remain registered when entering a catch block in the same function.
- Add C integration tests proving spill retention and collection after a value becomes dead, plus cleanup metadata tests.

### Safety boundary
- These are generated spill helpers and compiler integration metadata. The existing legacy C backend is not a MIR-native backend and does not yet pass every actual SSA temporary to these helpers automatically.
- The runtime/VM/MIR reference interpreter remain separate; all return/trap/unhandled unwind paths in production backend code are not yet wired to the new cleanup helpers.
- Automatic GC remains disabled.

### Validation
- Full pytest: **216 passed, 0 failed**.
- Standalone runner: **216 passed, 0 failed**.
- Strict C11 compilation of generated code for bundled examples: **8/8 passed**.
- Generated spill and map-switch C harnesses under ASan + UBSan + leak detection: **3 passed**.
- Clean no-index Wheel installation, `disarray roots` JSON/C generation, and strict compile against installed CRT headers: **PASS**.
- Scoped P1/P2/P3 core SHA comparison against post6: **14/14 MATCH**.


كل التغييرات الجوهرية موثّقة هنا. الصيغة مستوحاة من [Keep a Changelog](https://keepachangelog.com/).

---

## [4.0.0a5.post6] — 2026-11-10

### Added — native root-frame layouts and safepoint map switching
- Add ABI v1.2 `dis_gc_root_update_map` to switch the active map of an already registered top frame without changing the public `DisRootFrame` or `DisValue` layouts.
- Validate updated maps for frame-size equality, base-address overflow, slot alignment, bounds, and duplicate offsets before publishing; reject updates to non-top frames and preserve the old map after invalid updates.
- Extend `RootMapPlan.to_c()` to emit per-function stable `DisValue` frame structs, slot-index macros, null initialization, entry-map push helpers, safepoint map-switch helpers, and LIFO pop helpers.
- Add an end-to-end C test proving that a managed object survives while its SSA value is live and becomes collectible after the generated active map drops that value.
- Add native tests for invalid descriptors, nested-frame ordering, map updates, and ABI version reporting.

### Safety boundary
- Generated frame helpers implement registration and map switching, not SSA spill assignments. Native production backends still need to materialize each listed MIR value in its generated slot and call the helpers at every safe point and unwind edge.
- Automatic GC remains disabled in the existing VM, MIR interpreter, and legacy C runtime.

### Validation
- Full pytest and standalone runner results will be recorded after final release verification.
- The archived v1.0 C client remains a required compatibility gate against the v1.2 implementation.

## [4.0.0a5.post5] — 2026-11-10

### Added — automatic MIR root-map analysis (experimental)
- Add `disarray.rootmaps`: backwards SSA liveness over normal CFG edges, loops, phi/value-phi predecessor-edge operands, and exceptional successors.
- Add conservative managed-reference propagation for copy/phi values, typed scalar parameter exclusion, per-function 16-byte `DisValue` spill-slot plans, and safepoint-specific root offsets.
- Add JSON and C `DisRootMap` descriptor emission plus `disarray roots` CLI.
- Add validation for root-plan geometry, safepoint slot mappings, exceptional successors, and non-SSA rejection.
- Add nine tests covering dead/live values, phi edges, exception-handler liveness, arguments/captures, scalar exclusion, strict C descriptor compilation, CLI output, and bundled examples.

### Safety boundary
- Root maps are analysis metadata and C descriptors only. No production backend spills virtual values into these slots yet; no backend pushes/pops the maps around calls/unwinds. Automatic GC remains disabled in the VM, MIR interpreter and legacy C runtime.
- Safepoint classification and managed-value typing are deliberately conservative and must be reconciled with final backend lowering and canonical runtime type semantics before collection can be enabled.

### Validation
- Full pytest suite: **212 passed, 0 failed**.
- Dependency-free runner: **212 passed, 0 failed**.
- C descriptors compile with C11 strict warnings through the dedicated test.
- P1/P2/P3 core implementation SHA comparison against post4: pending final release packaging.

## [4.0.0a5.post4] — 2026-11-10

### Added — Phase 4 managed object layouts and root maps (experimental)
- Add Runtime ABI v1.1 while preserving the v1.0 `DisRootFrame` binary layout; root-map descriptors and backing metadata are additive, with map nodes owned internally by the GC.
- Add concrete managed C APIs for UTF-8 strings, dynamic lists, insertion-ordered string-keyed maps, closure function IDs/captures, list iterators and errors with traced causes.
- Add tracing/finalization for container references and owned buffers; heap `live_bytes` now accounts for out-of-line object storage through `dis_gc_set_external_bytes`.
- Add validation of malformed scalar roots, UTF-8, heap ownership, root-map offset alignment/bounds, and legacy-v1.0-client compatibility.

### Compatibility and limits
- `DisValue` remains 16 bytes; `DisRootFrame` retains its v1.0 field layout and is tested with a client compiled against the original v1.0 header.
- The production `Value`/`v_alloc` CRT and VM/C/JS backends remain unchanged. Root maps are an explicit runtime API, not yet emitted by the compiler.
- Automatic GC remains disabled; safepoints, generated maps covering every temporary/argument/exception/capture, full backend conformance and integration with production allocation are still required.
- Map keys are UTF-8 strings with insertion order and linear lookup in this prototype; Unicode normalization/index semantics and common language equality/hash rules remain open.

### Tests
- Full pytest suite: **203 passed, 0 failed**.
- Dependency-free runner: **203 passed, 0 failed**.
- Native ABI, object-layout and old-v1.0-client compatibility harnesses passed with C11 strict warnings.
- Object-layout and ABI harnesses passed under AddressSanitizer + UndefinedBehaviorSanitizer with leak detection.

## [4.0.0a5.post3] — 2026-11-10

### Added — Phase 4 foundation (experimental)
- Introduce Runtime ABI v1.0 with a fixed 16-byte `DisValue` record, scalar constructors/accessors, reserved object type IDs, and opaque heap object handles.
- Add a standalone non-moving tracing mark/sweep heap with explicit LIFO root frames, trace callbacks, finalizers, heap statistics, cycle support and fail-closed foreign-reference handling.
- Add a C11 integration harness and pytest test for ABI layout, roots, cycles, sweep, finalization, payload alignment and heap-boundary validation.
- Document ABI layout, ownership/rooting contract, collector boundaries, and the remaining P4 conformance gates in `docs/RUNTIME_ABI_V1.md`.

### Compatibility and limitations
- Keep the current production `Value`/`v_alloc` C runtime and VM/MIR representations unchanged; ABI v1 is an experimental side-by-side foundation, not yet wired to backends.
- Automatic collection is disabled until generated-code root maps cover stack slots, captures, temporaries, builtin arguments and exception values.
- Signed 64-bit carrier width is defined, but language-wide overflow semantics and cross-backend migration remain open.

### Tests
- Full pytest suite: **201 passed, 0 failed**.
- Dependency-free runner: **201 passed, 0 failed**.
- Native ABI harness compiled with C11 + `-Wall -Wextra -Werror -pedantic`: passed.
- Native ABI harness under AddressSanitizer + UndefinedBehaviorSanitizer with leak detection: passed.

### Tests
- `tests/test_runtime_abi_v1.py`: compile with C11, `-Wall -Wextra -Werror -pedantic`, then execute a native root/cycle/sweep harness.

## [4.0.0a5.post2] — 2026-11-10

### Security
- Close the package-import lookup gap: upward package resolution now rejects a symlinked `.disarray` metadata directory and a symlinked `packages` root before looking up package names.
- Reject a symlink used as an explicit `DISARRAY_PATH` package root.
- Canonicalize the importer path before walking parent project directories and validate the package entry path remains within its resolved package directory.

### Regression coverage
- Add four regression tests for `.disarray` root symlinks, `packages` root symlinks, symlinked `DISARRAY_PATH`, and the end-to-end module loader import path.
- P1/P2/P3 compiler implementation files remain unchanged; this release modifies package resolution and its tests/docs only.
- Full pytest, standalone runner, V3 compatibility, wheel installation and backend checks are recorded in the release validation report.

### Known limitations
- The fix narrows package import path resolution; it is not an OS sandbox and does not eliminate TOCTOU races against concurrent filesystem mutation.

---

## [4.0.0a5.post1] — 2026-11-10

### Security
- Reject installed package-directory symlinks and package metadata symlinks during listing and lookup.
- Revalidate package names, package entry paths and symlink-free package contents when reading installed metadata.
- Prevent package `main` metadata and fallback `.dis` entry resolution from escaping the package root.
- Fix explicit package-manager `start` path fallback so it does not unexpectedly use the process working directory.

### Compatibility and validation
- Freeze and document the V3.2.1-dev compatibility contract in `docs/V3_COMPATIBILITY_V4.md`.
- Record the scoped internal P0 security review and unresolved production risks in `docs/P0_SECURITY_REVIEW.md`.
- Preserve all 122 V3 baseline test functions unchanged in the V4 test tree; add four package-security regression tests.
- Frozen V3 baseline: 122/122 pytest and 122/122 dependency-free runner.
- V4 suite: 196/196 pytest and 196/196 dependency-free runner.

### Known limitations
- This is internal hardening, not an independent security audit or OS sandbox certification.
- `full` remains the V3 compatibility default; security modes do not isolate generated C/JS artifacts.
- DNS rebinding, TOCTOU path races and production-grade cross-backend capability enforcement remain open for the security phase.

---

## [4.0.0a5] — 2026-11-09

### Added
- Executable MIR v1 reference interpreter exposed through `execute_mir`, `MIRExecutionEngine` and `MIRExecutionResult`.
- CLI command `disarray run-mir file.dis` with a safe-by-default policy, explicit policy flags and a configurable execution-step budget.
- MIR execution for constants, arithmetic, collections, indexing/slicing, branches, loops, break/continue, functions, recursion, nested closures, calls and higher-order builtins (`map`, `filter`, `reduce`).
- Runtime exception routing through the MIR exceptional CFG, including catch payloads and source locations.
- Relative-file and installed-package imports in the MIR reference engine.
- Protected-block splitting so each potentially raising instruction forms a distinct exceptional CFG edge before SSA conversion.
- Differential regression coverage comparing MIR output with the legacy VM on bundled runnable examples.
- `docs/MIR_RUNTIME_V4.md` describing interpreter semantics, supported operations, policy defaults and limitations.

### Changed
- Package version advanced to `4.0.0a5`.
- MIR CFG exceptional successors now participate in dominance and SSA phi placement after protected-block normalization.
- Standard-library higher-order function validation accepts both legacy VM closures and explicitly marked MIR closures.
- The README and roadmap now identify the MIR engine as a reference interpreter, not as the production VM or a replacement for C/JavaScript backends.

### Tests
- Added 16 MIR runtime tests covering expressions, mutation, control flow, loops, recursion, closures, higher-order builtins, short-circuit behavior, try/catch, imports, package resolution, CLI policy and step limits, pre-SSA execution, undefined reads and exception edge splitting.
- Pytest: **192 passed, 0 failed**.
- Dependency-free runner `python tools/run_tests.py`: **192 passed, 0 failed**.
- All runnable bundled `.dis` examples produce matching output in the legacy VM and MIR reference interpreter under the safe policy; the package demo requiring an optional installed dependency is verified separately by package-import tests.

### Known limitations
- MIR execution is a reference implementation for validation and experimentation; it is not yet the production bytecode VM.
- VM/C/JS still compile through the AST compatibility path; direct MIR-to-bytecode/C/JS generation is Phase 5.
- The interpreter uses Python objects and does not define the final Runtime ABI, ownership model or garbage collector.
- Dynamic assignment and any unknown MIR operation fail closed with a runtime diagnostic.
- Type annotations remain static-analysis metadata and are not enforced at runtime.

---

## [4.0.0a4] — 2026-11-09

### Added
- MIR v1 as a backend-neutral representation, separate from AST and HIR.
- Per-function CFG construction with basic blocks, explicit terminators, branches, loops, returns and conservative exceptional successors.
- Dominators, immediate dominators and dominance frontiers.
- SSA variable promotion with iterated phi placement, dominator-tree renaming and SSA verification.
- Explicit value-phi CFGs for short-circuit `and` / `or` semantics.
- Closure capture metadata and `make_closure` instructions for nested functions.
- Preservation of source locations, symbol/scope IDs, function/parameter signatures, generic metadata and local type annotations.
- CLI command `disarray mir file.dis` plus `--no-ssa` for pre-SSA CFG inspection.
- MIR design document and refreshed project pipeline/status ledger.

### Changed
- Package version advanced to `4.0.0a4`.
- Exported `lower_to_mir`, `MIRModule`, `MIRValidationError` and `verify_mir` from the package API.

### Tests
- Added 19 dedicated MIR/CFG/SSA tests, including branch and loop phis, short-circuit control flow, nested closures, exception edges, type/source metadata, malformed CFG/SSA and CLI output.
- Every bundled `.dis` example lowers to MIR and passes structural verification.
- Full suite: **176 passed, 0 failed** with both pytest and the standalone runner.

### Known limitations
- MIR is not executable yet; no MIR interpreter and no VM/C/JS backend consumes MIR.
- No MIR optimization passes yet.
- Exception edges are conservative at basic-block granularity, not instruction-precise.
- Closure capture metadata exists, but closure environment layout, lifetime and Runtime ABI are not implemented.
- Structural SSA verification is not a proof of runtime semantic equivalence or complete type safety.

---

## [4.0.0a3] — 2026-11-09

### Added
- Source annotations for variables and function parameters/returns (`let value: int`, `fn f(x: str) -> str`).
- Generic function type parameters and inference, including nested `list[T]` and `map[K,V]` patterns.
- Union and optional types (`A | B`, `T?`, `Optional[T]`) plus aliases for common primitive type names.
- Import-aware HIR name binding and local source-only import type summaries; imported code is parsed but never executed by analysis.
- Conservative flow-state joins across conditional branches, loops and try/catch blocks.
- HIR v3 typed declaration/signature records and v1/v2-to-v3 serialized migration.
- Formatter and CLI support for displaying typed declarations and function signatures.

### Changed
- Package version advanced to `4.0.0a3`.
- Runtime compatibility adapter intentionally erases annotations/generics into existing V3 `let`/`fn` AST shapes; no runtime type enforcement is claimed.
- `disarray analyze --json` now includes function signatures.

### Tests
- Added 13 type-system regression tests for annotations, return/argument checks, generic inference, unions/optionals, flow joins, import-aware analysis, serialization, formatting and runtime compatibility.
- Full standalone suite: 157 passed, 0 failed (`python tools/run_tests.py`).

### Known limitations
- No classes/interfaces/traits, generic bounds/variance, full type narrowing or complete definite-assignment proof.
- Builtin signatures are not yet generated from a single registry shared by VM/C/JS/analyzer.
- C/JS still use the AST compatibility bridge; MIR/CFG/SSA and GC remain future work.

---

## [4.0.0a2] — 2026-11-09

### Added
- HIR v2 with operation-specific immutable operand records, complete source spans, deterministic symbol/scope IDs, binding metadata and import metadata.
- Serialized HIR v1-to-v2 migration loader; all new serialization emits v2.
- Recursive IR validation for nested scope/symbol references.

### Changed
- Lexer tokens now expose start/end coordinates and offsets while retaining the historical three-item token iteration interface.
- Parser productions capture expression and statement spans; HIR lowering carries those spans through nested and synthetic nodes.
- Frontend now performs lexical name resolution while preserving unresolved names for dynamic compatibility.
- Package version advanced to `4.0.0a2`.

### Tests
- Added source-span, symbol determinism, scope/binding, import metadata, serialized migration and malformed-reference tests.
- Full suite: 143 tests pass (pytest and standalone runner).

### Compatibility
- V3 AST adapter remains available. C and JavaScript code generators still do not consume HIR directly; that is a later backend-migration phase.

---

## [4.0.0a1] — 2026-11-09

### Added
- HIR v1 immutable structured IR with source locations, recursive validation and JSON serialization.
- AST compatibility adapter with source-line map reconstruction.
- Conservative static type analysis for primitives, lists, maps, assignments, arithmetic and selected builtin signatures.
- CLI commands `disarray ir` and `disarray analyze` (including JSON diagnostics).
- v4 language, IR and type-analysis design documents.

### Changed
- VM source compilation and module loading now enter through the v4 HIR front-end before adapting to the existing v3 compiler/backends.
- Package version is now `4.0.0a1` to mark the start of the v4 alpha line.

### Tests
- Added HIR round-trip, malformed-IR validation, source location, type diagnostic and CLI tests.
- All bundled `.dis` examples pass the conservative static analyzer.
- Current suite: 135 tests pass with pytest and the standalone test runner.

### Known limitations
- HIR is still structured/high-level; no CFG/SSA or optimization passes yet.
- The existing VM, C and JS code generators are still reached through a legacy AST adapter; they do not consume HIR directly.
- Static analysis is incomplete and does not prove type safety.
- No source-level type annotations, GC, WASM backend or production capability sandbox yet.

---

## [3.2.1.dev0] — دفعة تثبيت v3.2.x السابقة

### Fixed
- إصلاح إغلاق فروع `elif` في مولّدي C وJavaScript.
- توحيد طول وفهرسة وتقطيع Unicode code points في Native C وJavaScript.
- منع Path Traversal في اسم الحزمة وملف الدخول.
- رفض الروابط الرمزية داخل الحزمة، والتحقق من مجلد وجهة التثبيت.
- جعل تحديث lockfile ذريًا ورفضه إذا كان رابطًا رمزيًا.
- إعادة تطبيق Allowlist على وجهة كل HTTP redirect.
- منع تسريب معلومات البيئة وفحص مسارات الملفات في مستوى `strict`.
- التقاط أخطاء إدخال الحزم غير الصالحة في CLI بدل إظهار traceback.

### Tests
- إضافة اختبارات رجعية لـ `elif` وUnicode وPath Traversal وSymlink وHTTP redirects.
- إضافة نموذج أولي `disarray.management` للتسجيل الصريح ومهام إدارة typed موقعة، دون نقل شبكي أو تنفيذ أوامر عامة.
- مجموعة الاختبارات الحالية: 122 اختبارًا ناجحًا.
- أمثلة FizzBuzz وFibonacci وClosures وPrimes وJSON تطابق مخرجات VM/C/JS.

### Changed
- إصلاح `bench --quick` ليستخدم أحجامًا مصغرة فعلًا.
- جعل مقارنة Native/Python تستخدم تشغيل عملية مستقلة للطرفين، وإظهار منهجية القياس وحدودها.
- إضافة وثائق الرؤية وخارطة طريق v4.0 ومنهجية benchmark.

> هذه تغييرات تطويرية موروثة في خط v4 Alpha وليست إصدار PyPI مستقرًا.

## [3.2.0] — 2026-11-09

### ✨ سياسات عزل متعددة

```bash
disarray run --policy strict prog.dis
disarray run --policy network --allow-host example.com prog.dis
```

- مستويات: `full` · `safe` · `readonly` · `strict` · `network`
- `--allow-host` / `--allow-write` / `--audit`
- `--safe` اختصار لـ `safe`

### ✨ توسيع المكتبة القياسية

- مسارات: `path_join` `path_basename` `path_dirname` `path_abs` `path_exists` `path_is_file` `path_is_dir`
- ملفات: `mkdir` `file_remove` `file_copy`
- بيانات: `csv_parse` `csv_stringify`
- وقت: `format_time`

### ✨ مدير الحزم (`disarray install`)

```bash
disarray install ./my-pkg
disarray list
disarray show my-pkg
disarray uninstall my-pkg
```

```disarray
import "my-pkg"   # يحلّ الاسم من .disarray/packages/
```

- تثبيت من مجلد محلي (ينسخ تحت `.disarray/packages/<name>/`).
- ملف `package.json`: `name`, `version`, `main`, `description`.
- `lock.json` داخل `.disarray/` يتحدّث بعد كل تثبيت/حذف.
- `import "اسم"` يبحث صعودًا عن `.disarray/packages` ويدعم `DISARRAY_PATH`.
- مثال: `examples/pkg-mathutil` + `examples/use_pkg.dis`.

---

## [3.1.0] — 2026-11-09

### ✨ نظام الوحدات (import)

```disarray
import "utils/math.dis"
print(square(5))
```

- كل ملف = وحدة بنطاق مستقل (زي بايثون) — التصدير = كل الدوال
  والمتغيرات على المستوى الأعلى.
- المسارات نسبية لمجلد الملف المستورد، والمسار المطلق مقبول.
- الاستيراد الدائري بيترمي `RuntimeError` واضح.
- شغّال في **الثلاثة مسارات**: VM، backend C، backend JS.

### ✨ backend جافاسكريبت (`disarray build-js`)

مُصرِّف جديد من AST إلى JS + runtime مصغّر (16KB):

```bash
disarray build-js prog.dis -o prog.js
node prog.js
```

- بيدعم: القوايم، الخرائط (Map)، closures، try/catch، الوحدات، JSON،
  ملفات (في Node).
- **ليه مهم**: ده مسار "التفوق على HTML/JS" — كود بلا runtime ضخم وبلا
  Pyodide، وبيشتغل في المتصفح بنفس الملف.
- فروق معروفة: الأرقام كلها float64 (زي JS) فـ `4.0` بيطبع `4`.

### ✨ backend أصلي: ملفات و JSON وبيئة النظام

- `file_read` / `file_write` / `file_append` / `file_exists` / `file_list`
  بقت شغالة في البرنامج الأصلي (كانت VM بس).
- `json_parse` / `json_stringify` بقت شغالة في البرنامج الأصلي.
- `getenv` للقراءة من متغيرات البيئة.

### ✨ الشُراح (slicing)

`a[1:3]`، `a[:2]`، `a[2:]`، `a[-2:]` — شغّالة على القوايم والنصوص في
المسارات التلاتة (VM / C / JS)، بنفس دلالة بايثون.

### ✨ خرائط بـ hash في backend C

كان البحث في الخرائط خطي `O(n)` — بقى **hash table** بسلسلة (chaining)
وبحث `O(1)` مع نفس دلالة `v_eq`.

### ✨ أدوات المطوّر

- `disarray fmt prog.dis` — مُنسّق كود (بادئة 4، جملة في سطر، أقواس موحّدة).
  مع `--check` للفحص بدون تعديل.
- `disarray trace prog.dis` — وضع تتبع: يطبع كل تعليمة وحالة المكدس
  (أساس debugger بسيط).

### ✅ اختبارات

من 80 → **95 اختبار**:新增 وحدات (7)، backend JS (3)، منسّق/تتبع (5)،
وزيادة تغطية backend الأصلي (ملفات/JSON/خرائط).

## [3.0.0] — 2026-11-08

### ✨ المُصرِّف الأصلي (Backend C) — الجديد الأهم

أضفنا **مُصرِّف من AST إلى C** مع مكتبة تشغيل أصلية (`disarray/crt/`).
برنامج `.dis` بيتحوّل لملف تنفيذي أصلي بحجم بضعة كيلوبايت، **بدون** ما يلمس
بايثون وقت التشغيل.

```bash
disarray build prog.dis -o prog
```

المميزات:
- تحليل أسماء كامل: `locals` / `upvalues` / `globals`.
- الإصدارات (upvalues) على شكل مؤشرات → تعديل المتغيرات المغلَقة بيشتغل صح.
- `try/catch` عبر `setjmp/longjmp` (مع استرجاع هدف الـ exception).
- تحسين `s = s + x` → دمج في المكان ( amortized O(1) بدل O(n²)).
- خانات على مكدس C لما الدالة ما تاخدش closures (سرعة استدعاء أعلى).

**النتيجة المقيسة**: أسرع من CPython بـ **2.4×–2.7×** على مجموعة الاختبارات
(`python3 -m disarray.cli bench`).

### ✨ نظام أنواع حقيقي

كانت القيم "رقم أو نص بس". دلوقتي:
`int` · `float` · `bool` · `null` · `str` · `list` · `map` · `function` —
بنظام كتابة صارم (النص + الرقم = خطأ صريح).

### ✨ لغة مُصرَّفة (bytecode + VM)

- `lexer.py` → `parser.py` → `compiler.py` → `vm.py` (stack machine بإطارات).
- `try/catch` على مستوى اللغة.
- Closures وتكرار (recursion) و`break`/`continue`.
- أخطاء برقم السطر واسم الملف: `prog.dis:12: TypeError: ...`.

### ✨ compiler مُجمِّد + مرجع كامل

- `REFERENCE.md` — مرجع كل القواعد والدوال (Syntax Freeze لـ 3.0.0).
- `CHANGELOG.md` — الملف ده.
- `lint.py` + `disarray check` — تحذير على استدعاء دالة مش معروفة.

### ✨ مكتبة قياسية

نصوص (`upper` `lower` `trim` `replace` `split` `join` `contains` `starts` `ends`
`find` `repeat`)، رياضيات (`abs` `round` `sqrt` `floor` `ceil` `pow`)،
قوايم وخرائط، دوال عليا (`map` `filter` `reduce`)، JSON (`json_parse`
`json_stringify`)، وقت (`now` `clock` `sleep`)، ملفات (`file_read` `file_write`
`file_append` `file_exists` `file_list`)، شبكة (`http_get` `http_post`).

### ✨ الأمان الدفاعي

- `--safe` بيقفل: `shell`، `exec_py`، `http_get`، `http_post`، الكتابة على القرص.
- `docs/SECURITY.md` بيوضح بالظبط إيه اللي مقفول وإيه المتاح.
- `shell`/`exec_py` بقيوا **عامة الغرض** فقط — مفيش طبقة C2 ولا قدرة مصمَّمة
  للتحكم الخبيث (قرار تصميمي دائم مش هيتناقش تاني).

### ✨ طبقة الحروف (`.disb`)

- `disarray compile prog.dis` بيصدّر **البرنامج المُترجم** كنص حروف عربي/إنجليزي.
- الحيلة الأصلية محفوظة: الرقم `n` = `n` مصفوفة فاضية.
- `disarray runb prog.disb` بيشغّل الملف مباشرة.
- تنسيق الأرقام العشرية في الـ C بيطابق Python بالظبط (`6.0` مش `6`).

### ✨ أدوات

- `disarray run` / `build` / `compile` / `runb` / `repl` / `check` / `bench`.
- REPL تفاعلي بيشتغل على نفس الـ VM.
- `playground/index.html` — نسخة في المتصفح عبر Pyodide (بدون تثبيت).
- `tools/run_tests.py` — مشغّل اختبارات بدون تبعيات.
- `tools/bundle.py` — تجميع المحرك في ملف واحد.

### ✅ اختبارات

**77 اختبار** تغطي: اللغة الأساسية، الأخطاء (كل نوع ورسالة وسطر)، المكتبة
القياسية، طبقة الحروف، الـ CLI، وضع الأمان، و**تكافؤ الـ backend الأصلي مع
الـ VM** (نفس المخرجات بالظبط).

---

## [2.0.0] — النسخة السابقة (disarray.py)

مفسّر بايثون واحد: lexer → parser → analyze → run. أنواع "رقم أو نص بس"،
حلقات وشروط، دوال، `STR` كماكرو. **صفر اختبارات، صفر توثيق، صفر أدوات.**

### القيود المعروفة في 2.0.0 (اتحلّت في 3.0.0)
- مفيش قوائم ولا خرائط ولا bool مستقل.
- تفسير مباشر من الشجرة (بطيء جدًا).
- أخطاء من غير رقم سطر ولا اسم ملف.
- `SHELL`/`EXEC`/الشبكة مفتوحة من غير أي آلية قفل.

</div>

## 4.0.0a5.post8 — Runtime ABI v1.3 (2026-11-10)

- Added opt-in allocation-triggered mark/sweep collection through
  `dis_gc_set_auto_threshold`.
- Added read-only accessors for the configured threshold and automatic
  collection count.
- Automatic collection remains disabled by default. Callers must publish all
  live managed references in registered root frames before any allocation.
- Allocation fails closed (`NULL`) when root tracing fails; no object is
  allocated after an incomplete/invalid mark phase.
- Preserved the public `DisValue` and `DisRootFrame` layouts; the v1.3 API is
  additive and old v1.0 clients remain source/binary-layout compatible.