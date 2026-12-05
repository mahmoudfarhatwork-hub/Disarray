# Contributing to Disarray

Disarray is an experimental programming language and compiler. The current
published source snapshot is `4.0.0a5.post12`; it is an alpha baseline, not a
stable release.

## Development setup

```bash
python -m venv .venv
. .venv/bin/activate            # Windows: .venv\\Scripts\\activate
python -m pip install -e '.[dev]'
python -m pytest -q
```

Native backend tests require a C11 compiler such as GCC or Clang. The test suite
uses strict compiler flags for generated C where applicable.

## Change workflow

1. Open an issue or describe the bug/feature and its expected semantics.
2. Work on a focused branch; do not push feature work directly to `main`.
3. Add regression tests before or with implementation changes.
4. Run the focused tests, then `python -m pytest -q`.
5. Update the language/backend documentation whenever semantics or supported
   operations change.
6. Open a pull request with scope, compatibility impact, test evidence, and
   known limitations.

## Compiler change principles

- Preserve language semantics across the VM, MIR reference interpreter, native
  C backend, and JavaScript backend; do not claim parity until tested.
- Reject unsupported backend operations explicitly rather than silently
  changing behavior.
- Treat allocation points as GC safepoints and maintain root-map invariants.
- Keep ABI compatibility tests for the archived Runtime ABI versions.
- Keep security-sensitive features opt-in, auditable, and restricted to
  authorized defensive use. Never add stealth, bypass, or unauthorized remote
  execution behavior.

## Test commands

```bash
python -m pytest -q
python tools/run_tests.py -v
```

The standalone runner is useful as an additional check, but pytest is the
canonical CI command because it supports fixtures and native test setup.