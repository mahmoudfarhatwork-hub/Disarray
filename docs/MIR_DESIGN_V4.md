# Disarray V4 — MIR / CFG / SSA Design (Alpha 4)

## Status

MIR v1 is implemented as a verified structural representation for the Classic Source frontend. It is a compiler-analysis and future-code-generation IR; it is **not an execution engine** and is not yet consumed by the VM, Native C, or JavaScript backends.

## Pipeline

```text
Source -> Lexer/Parser -> AST -> Name Resolution -> Typed HIR v3
      -> MIR v1 -> CFG -> Dominators / Dominance Frontiers -> SSA v1
      -> (future) Optimization -> (future) VM / C / JS / WASM codegen
```

## Core records

- `MIRModule`: source module, source-HIR version, functions, retained symbols/scopes/bindings/imports.
- `MIRFunction`: name, parameters, generic parameters, return annotation, parameter annotations and symbol IDs, captures, source symbol/scope/location, blocks, entry block and SSA flag.
- `MIRBlock`: ordered instructions, one terminator, optional conservative exceptional successor.
- `MIRInstruction`: operation, optional result, operands, source location, source variable, optional type hint, symbol ID and scope ID.
- `MIRTerminator`: `jump`, `branch`, `return`, `trap` or `unreachable`.

Values are represented as `%vN` before SSA and `%sN` / `%pN` after promotion. External inputs are explicit: `%arg:name`, `%capture:name`, `%global:name`; `%undef:name` marks a local whose value is not definitely available on a given incoming path.

## Lowering coverage

- Literals, names, lists/maps, arithmetic/comparison, unary operations, calls, indexing and slicing.
- Variable declarations and updates, including type annotations.
- Named and anonymous functions, generic function metadata, and statically identified nested closure captures.
- `if/elif/else`, `while`, `for`, `break`, `continue`, `return`, imports and `try/catch`.
- `and` / `or` use branch blocks and a value-phi so the right operand is short-circuited rather than eagerly evaluated.

## CFG and SSA

1. Structured control flow is split into basic blocks and explicit terminators.
2. Successor/predecessor maps include normal edges and the recorded exceptional edge.
3. Dominators are computed with an iterative fixed-point algorithm.
4. Immediate dominators and dominance frontiers are derived from the dominator sets.
5. Phi insertion uses iterated dominance frontiers over local variable definition sites.
6. A dominator-tree rename pass converts reads/writes into SSA values and `copy` definitions.
7. Explicit value-phis preserve short-circuit expression results.
8. Verification checks targets, terminators, unique SSA definitions, use-before-definition, dominance, phi predecessor sets and source symbol/scope references.

## API and CLI

```python
from disarray import parse_to_ir, lower_to_mir

hir = parse_to_ir(source, "example.dis")
mir = lower_to_mir(hir)                 # SSA enabled by default
raw_cfg = lower_to_mir(hir, to_ssa=False)
print(mir.to_json())
```

```bash
disarray mir example.dis                 # MIR + SSA JSON and CFG statistics
disarray mir example.dis --no-ssa        # pre-SSA CFG / mutable-variable MIR
```

Python helpers include `verify_mir`, `verify_cfg`, `compute_dominators`, `compute_immediate_dominators`, `compute_dominance_frontiers`, `cfg_statistics` and `cfg_to_dot`.

## Explicit limitations

- MIR is not executed. There is no MIR interpreter and no bytecode/C/JS backend generated from MIR yet.
- No optimization passes are included (constant folding, DCE, CSE, inlining and loop transformations remain future work).
- Exceptional control flow is represented conservatively at basic-block granularity, not as instruction-precise exception edges. This must be refined before optimization or code generation may rely on it.
- Closure captures are represented in function metadata and `make_closure` instructions; capture environment layout, lifetime and runtime ABI remain unimplemented.
- Dynamic globals remain explicit and unresolved calls are not rejected by MIR lowering.
- The initial verifier validates SSA structure and dominance; it is not a complete type verifier or proof of runtime semantic equivalence.
- The Classic Source frontend is covered. A formally equivalent Letters Source grammar has not been specified.

## Validation in Alpha 4

- 19 dedicated MIR/CFG/SSA tests.
- All bundled `.dis` examples lower to verified MIR.
- Full repository suite: 176 pytest tests and 176 standalone-runner tests pass.
- These checks validate structural compiler representation, not output equivalence of an unimplemented MIR runtime/backend.