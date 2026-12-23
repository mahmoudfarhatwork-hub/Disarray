# Disarray v4 HIR — Design 3

## Purpose

HIR v3 is the canonical, immutable, source-aware frontend representation for
Disarray v4. It retains the HIR v2 structured control-flow and binding model,
and adds typed declaration/function-signature nodes without coupling the IR to
one source syntax or code-generation backend.

## Versioned module envelope

Serialized modules contain:

- `ir_version`: `3` for the current schema.
- `module` and `filename`.
- `body`: ordered HIR nodes.
- `symbols`: deterministic symbol IDs, kinds, lexical scope IDs and declaration paths.
- `scopes`: deterministic lexical scope IDs and parent relationships.
- `bindings`: name-use paths and their `local`, `builtin`, `imported` or `unresolved` resolution.
- `imports`: import paths, node paths and source locations.

The loader accepts serialized HIR v1 and v2 and migrates them into v3. New
serialization always emits v3. Unsupported future versions are rejected.

## Node and operand model

Each operation uses an immutable operation-specific operand record, including
`TypedLetOperands` and `TypedFunctionOperands`. A typed declaration stores its
source type expression as a normalized string at analysis time. A typed function
stores generic type parameter names, `(parameter, annotation)` pairs, an
optional return annotation, and its structured body.

The legacy positional indexing view remains temporarily available internally.
Malformed records are rejected by `validate_ir` before consumers use them.

## Source spans and name resolution

Every node carries file, start line/column, end line/column and character offsets.
The resolver creates deterministic module/function scopes, symbol IDs and
binding records. Function declarations are predeclared within a lexical block.
Parameters, variables, loop variables, catch variables and builtins receive
symbol records. Direct local imports are parsed without execution so their
module-level exports can be represented as `imported` bindings. Unavailable
imports and unknown dynamic names remain `unresolved`.

## Diagnostics and compatibility

Parser syntax failures continue to use `SyntaxErr`. HIR construction and schema
failures use `LoweringError` / `IRValidationError`. Type diagnostics are emitted
by `disarray analyze` and are separate from parser/runtime errors.

The AST adapter remains a compatibility boundary for the V3 VM and code
servers. It erases type annotations and generic signatures to ordinary `let`
and `fn` AST nodes. Therefore, type annotations are not runtime-enforced by the
current VM/C/JS execution paths. Those backends do not yet consume HIR directly.

## Invariants

1. Every parser construct represented by the current language has a documented HIR node.
2. Every valid node has source-span and lexical-scope metadata after frontend resolution.
3. Every binding references a known symbol or is explicitly `unresolved`.
4. Symbol and scope IDs are deterministic for unchanged source/module identity.
5. Unknown operations, malformed operand records, invalid references and unsupported IR versions are rejected.
6. Serialized HIR v1/v2 can be loaded and migrated to v3; serialization emits v3.
7. `to_legacy_ast` preserves runtime-compatible V3 AST shapes and erases annotations intentionally.