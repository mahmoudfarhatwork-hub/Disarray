# Disarray — Software Readiness Review

**Snapshot:** 24 December 2026  
**Candidate:** `bootstrap/disarray-v4-alpha5-post12`  
**Status:** Alpha only; not ready for a stable language release.

## Version-selection rule

The best Disarray implementation is the version with the strongest semantic correctness, runtime consistency, compiler coverage, memory-safety evidence, tests, documentation and maintainability—not the newest commit date or largest source tree.

## What exists in the candidate

- HIR v3 frontend and an initial type system.
- MIR v1 reference interpreter and lowering pipeline.
- Legacy VM and C/JavaScript backends still retain AST/compatibility paths.
- Experimental direct MIR-to-C backend with a limited supported subset.
- Runtime ABI and tracing heap/GC infrastructure, with automatic collection integration still constrained and not enabled by the compiler as a completed end-to-end feature.
- Unicode string indexing/slicing and a first managed-list construction/get/set slice in MIR-to-C.
- Arabic diagnostic direction and English syntax.
- Package/path policy work, but not an OS security boundary.

## Test evidence gap

The committed branch tree currently contains:
- `tests/test_bootstrap_smoke.py`: two test functions.
- `tests/test_mir_cbackend_lists.py`: one test function.

That is **three committed pytest test functions across two files**. Historical reports mention 228–229 successful local tests, but those test cases are not present as a reproducible complete suite in this branch. The current CI workflow only runs `pytest -q`; therefore its result cannot validate the undocumented local suite.

Before the branch can be promoted:
1. Recover and commit the complete historical test suite or recreate tests from the language and runtime specifications.
2. Test lexer/parser, AST compiler, interpreter/VM, C backend, JS backend, MIR lowering/interpreter, native MIR-to-C and runtime ABI independently.
3. Add property-based, differential and regression tests for numeric semantics, Unicode, collections, errors, modules, packages and memory management.
4. Add GC/root-map stress and failure tests, including negative cases and nested calls.
5. Run the suite on all supported Python, C compiler and operating-system combinations and retain the exact CI artifacts.
6. Make the CI matrix fail on missing compilers/backends rather than silently skipping required production coverage.

## Functional gaps

- The MIR C backend supports only a restricted slice; function calls, closures, globals, module entry, exceptions, many collection operations and broad builtin coverage are not complete.
- VM and JavaScript backends still rely on legacy compatibility paths; parity with MIR is not established.
- Type enforcement is conservative and not a complete runtime/static type model.
- Automatic garbage collection is not fully integrated across all compiled paths.
- The language specification and implementation need a systematic feature-by-feature traceability matrix.

## Security and release gates

- `full` policy mode is unrestricted by design; `safe` is not a filesystem sandbox.
- Hostname allowlisting alone does not prevent private-IP access, DNS rebinding or SSRF.
- Filesystem path validation still has TOCTOU limitations.
- VM policy checks do not create a common security boundary for generated native C or JavaScript.
- There is no OS-level process/resource sandbox or independent security audit.

Do not describe language policy modes as sandboxing. Do not execute untrusted programs as a production security feature until filesystem, network, native backend and process isolation are independently addressed.

## Promotion decision

Keep the candidate Draft/Alpha until:
- the complete tests are committed and pass in CI;
- supported semantics are documented and cross-backend parity is tested;
- memory/GC invariants pass automated stress and failure tests;
- package and capability policies are accurately described;
- security limitations are resolved or explicitly fenced off from untrusted execution.

The current Alpha is the strongest source candidate available in the canonical repository, but it is not yet a stable, production-ready language implementation.
