# Disarray MIR v1 — Reference Runtime (Alpha 5)

**Package:** `4.0.0a5`  
**Status:** Experimental reference interpreter; not the production VM.

## Purpose

The reference interpreter gives MIR v1 an executable semantics. It is used to validate MIR lowering, exercise CFG/SSA behavior, and run differential tests against the legacy AST-based VM. It is deliberately separate from the production compiler backends.

## Public API

```python
from disarray import execute_mir, lower_to_mir, parse_to_ir

source = open("program.dis", encoding="utf-8").read()
hir = parse_to_ir(source, "program.dis")
mir = lower_to_mir(hir)
result = execute_mir(mir, max_steps=1_000_000)
print(result.return_value, result.steps)
```

`MIRExecutionEngine` and `MIRExecutionResult` are also exported from `disarray`.

## CLI

```bash
disarray mir program.dis             # inspect MIR/CFG/SSA JSON
disarray mir program.dis --no-ssa    # inspect CFG before SSA promotion
disarray run-mir program.dis         # execute MIR with safe policy by default
disarray run-mir program.dis --max-steps 250000
```

`run-mir` accepts the shared policy flags (`--policy`, `--safe`, allowlists, and audit options). The default is `safe`; selecting `full` must be explicit. `--max-steps` defaults to 1,000,000. The API additionally accepts a `SecurityPolicy`, an output stream and an input stream, and has a configurable call-depth limit.

## Execution model

1. Verify the MIR module before execution.
2. Start at the main function's entry block.
3. Resolve Phi operands simultaneously using the actual predecessor block.
4. Execute ordinary instructions in order, then execute the block terminator.
5. On a Disarray runtime error, follow the block's exceptional successor when one exists; `catch_value` consumes the pending exception in the handler.
6. Enforce instruction/terminator step limits and function call-depth limits.

The engine supports the current MIR lowering surface: constants and copies, arithmetic/comparison and unary operations, list/map construction, indexing/slicing and mutation, branches/jumps/returns, loops and iterator operations, function references/calls, recursion, nested closures, `map`/`filter`/`reduce`, short-circuit control flow, relative imports and installed package imports, and `try/catch` error routing. Unknown MIR operations fail closed with a diagnostic.

## Exceptional CFG normalization

Protected regions are split before SSA conversion at operations which may raise. Each potentially raising operation is isolated so its basic block has an explicit exceptional successor. This makes exceptional edges visible to dominator and Phi placement calculations. Some edges are intentionally conservative because a source-level variable read may become an SSA alias or unresolved value after promotion; CFG verification is structural, not a proof that every exceptional edge will be taken at runtime.

## Safety and isolation limits

- The CLI defaults to the existing `safe` policy and applies the same policy object to MIR builtins.
- The interpreter's step and call-depth budgets limit runaway execution; they are not an OS sandbox.
- This interpreter is in-process Python code and inherits the limitations of the current policy/builtin implementation. Do not treat it as a hardened boundary for hostile multi-tenant workloads.
- For untrusted workloads, use OS-level isolation (separate user/container/VM, filesystem and network restrictions, resource limits) in addition to language policy.
- Authorized endpoint/device management is a separate future product surface and must remain explicitly enrolled, authenticated, scoped, auditable and revocable.

## Known limitations

- MIR execution is a reference semantics implementation, not the production bytecode VM.
- The VM, C and JavaScript backends still use the AST compatibility path. Direct MIR-to-bytecode/C/JS generation is Phase 5.
- Runtime values are Python objects. No stable Runtime ABI, native object layout, ownership/lifetime model or garbage collector is defined yet; those are Phase 4.
- Static type annotations are analysis metadata and are not enforced by this interpreter.
- The exception CFG is conservatively normalized; there is no full language-wide effect system or typed exception model yet.
- Differential coverage is limited to bundled examples that are runnable in both engines; optional external package examples are tested through package-resolution-specific tests.

## Validation in Alpha 5

The Alpha 5 validation report records the reproducible test commands and results. At release validation, the project suite has 192 passing tests in both pytest and the dependency-free runner. This proves the current regression suite passes; it does not prove production performance, complete semantic equivalence, sandbox security, or readiness to replace Python/Java.