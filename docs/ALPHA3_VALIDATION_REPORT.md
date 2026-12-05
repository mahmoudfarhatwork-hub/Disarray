# Disarray 4.0.0a3 Alpha 3 — Validation Report

Date: 2026-11-09

## Completed scope

Phase 2 (Semantic Analysis & Type System) is implemented within the explicitly stated Alpha scope:

- Variable annotations: `let count: int = 3`.
- Function parameter and return annotations: `fn echo(value: str) -> str`.
- Generic function parameters and type inference: `fn first<T>(items: list[T]) -> T`.
- Primitive, `list[T]`, `map[K,V]`, union (`A | B`) and optional (`T?`, `Optional[T]`) type syntax.
- Initializer, assignment, function argument and return-type diagnostics.
- Function return inference when the function has no declared return annotation.
- Conservative branch/loop/try-catch type-state joins.
- Local import export binding and source-only imported function/variable type summaries; analysis does not execute imported programs.
- HIR v3 typed nodes, with deserialization migration from HIR v1 and v2.
- Formatter, `disarray analyze`, JSON diagnostics and legacy AST compatibility.

## Verification results

| Check | Result |
|---|---|
| `python -m compileall -q disarray tests` | Passed |
| `python -m pytest -q` | **157 passed** |
| `python tools/run_tests.py` | **157 passed, 0 failed** (full run) |
| `python tools/run_tests.py type_system_v4` | 13 passed |
| `disarray analyze examples/typed_generic.dis` | 0 errors, 0 warnings |
| `disarray run examples/typed_generic.dis` | Passed |
| VM / Node JavaScript / native C output for `typed_generic.dis` | Identical |
| C compilation with installed C compiler | Passed |
| Node execution | Passed |
| Wheel build | Passed |
| Install wheel into isolated target and import/run smoke test | Passed |

The cross-backend sample output was:

```text
Ada
3
null
200
```

The isolated installed wheel reported package version `4.0.0a3`, HIR version `3`, and successfully analyzed and executed a generic function example.

## Artifacts

- Source archive: `disarray-v4.0.0a3-alpha3.zip`
- Wheel: `disarray_lang-4.0.0a3-py3-none-any.whl`
- Wheel SHA-256: `5e81987e23d32fb2698b83d518cb82c779c22cb4cf2018e9c1c3ca1ffd42bc3e`

## Important boundaries

- Type annotations are analyzed statically but intentionally erased by the current AST compatibility adapter. They are **not** enforced at runtime.
- C and JavaScript still consume the legacy AST adapter; they do not lower from HIR/MIR directly.
- No MIR, CFG, SSA, production GC, WASM backend, classes/interfaces/traits, generic bounds/variance, or full predicate-based type narrowing is included in this phase.
- Builtin type signatures are not yet generated from a single shared registry used by the VM, C, JavaScript and analyzer.
- Import-aware analysis requires local source files. Missing or dynamic imports remain unresolved/`any` in Alpha.
- A clean static analysis is not a proof of runtime safety or complete backend equivalence.

## Next milestone

Phase 3: HIR-to-MIR lowering, CFG construction, SSA values/phi nodes and MIR verification. The VM remains the semantic reference until a MIR execution path is verified against it.