# P0 Security Review — V3 Base Protection

**Review type:** internal source and regression review  
**Scope:** Python VM policy checks, package path resolution/installation, project root discovery, existing native/JS test surface  
**Not a certification:** this is not an external audit, an OS sandbox assessment or a proof against concurrent local attackers.

## Findings fixed in this pass

### 1. Installed package directory could be a symlink

**Risk:** package lookup/listing followed a package-directory symlink and could inspect/import content outside `.disarray/packages`.

**Fix:** package directory lookup now rejects symlinks and verifies the resolved directory remains inside the package root. Listing also rejects symlink entries rather than following them.

### 2. `package.json` could be a symlink after installation

**Risk:** a modified installed package could make metadata loading read an external file.

**Fix:** metadata symlinks are rejected. Metadata must be a JSON object, package names must match their directory, and `main` must be a relative in-package reference.

### 3. Installed `main` path could be changed to escape the package

**Risk:** trusting metadata after installation could redirect module entry resolution outside the package directory.

**Fix:** `main` references are revalidated at lookup time, including path components and symlink checks. Fallback `.dis` entry files are also checked before use.

### 4. Symlinks introduced after installation

**Risk:** an attacker able to modify a package after installation could add symlinked content that a later import follows.

**Fix:** package metadata/read paths reject symlink entries throughout the package tree.

### 5. Explicit package-manager `start` path could be discarded

**Risk:** when no `.disarray` directory existed between `start` and filesystem root, project-root discovery could fall back to the process working directory instead of the explicit start path.

**Fix:** project-root discovery now falls back to the normalized starting directory. A regression test covers this case.

## Regression evidence

- Frozen V3 baseline: 122/122 tests pass under pytest and the dependency-free runner.
- V4 suite after these changes: 196/196 tests pass under pytest and the dependency-free runner.
- All 122 V3 test functions are present in the V4 test tree and their ASTs are identical to the frozen baseline tests.
- C and JavaScript backend test cases ran in this environment with `gcc` and `node` available.

## Remaining risks — not fixed by P0

1. `full` is still the compatibility default; it is unrestricted by design.
2. `safe` is not a read sandbox; allowed reads and filesystem metadata operations are not scoped to approved roots.
3. `network` hostname allowlisting does not validate DNS answers against private/link-local ranges and is not sufficient by itself to prevent DNS rebinding or SSRF.
4. Path checks followed by ordinary file opens remain susceptible to TOCTOU races against a concurrent local path swap.
5. VM policy checks are not a security boundary for generated C or JavaScript artifacts; those backends do not share a unified capability enforcement layer.
6. There is no OS-level sandbox, resource isolation boundary or independent third-party security review in this P0 pass.

## Release rule

Do not advertise Disarray policy modes as secure sandboxing. Before a production/stable release or execution of untrusted code, require a separate security phase covering capability enforcement across backends, safe filesystem handles, DNS/IP policy, process/resource isolation and an independent security review.


## Follow-up finding fixed in 4.0.0a5.post2 — import resolver package-root symlinks

**Finding:** `find_package_upwards()` validated the selected package directory but did not validate the `.disarray` metadata directory or the `packages` parent directory before traversing them. A symlink at either parent could therefore redirect package imports outside the project. The explicit `DISARRAY_PATH` root also lacked a final-component symlink rejection in this lookup path.

**Fix:** the upward resolver now checks the `.disarray` and `packages` path components without creating them, rejects symlink roots, verifies containment, canonicalizes the importer path, and validates the resolved package entry stays within the real package directory. An explicit `DISARRAY_PATH` entry must be a real directory rather than a symlink.

**Regression coverage:** tests cover each rejected root and an end-to-end `load_modules()` import attempt. The tests assert rejection before external source can enter the module graph.

**Residual limitation:** these checks still use path-based filesystem operations and are not race-free against a concurrent local attacker swapping path components between validation and open. A future safe-filesystem-handle design belongs in Phase 7. This is not OS-level isolation or a third-party security certification.