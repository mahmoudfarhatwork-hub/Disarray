# List semantics and MIR-to-C design — v1

This document records behavior observed in the v4 alpha source, principally the
VM helpers in vm.py, builtins.py, and the MIR reference interpreter. It separates
existing language semantics from the subset currently emitted by native MIR-to-C.

## 1. Existing language behavior

| Operation | Current behavior in the reference implementation |
|---|---|
| List literal | Creates a mutable ordered list; elements are evaluated left-to-right and may have mixed types. |
| list() | No argument creates an empty list. A list argument is shallow-copied. A string becomes a list of its characters. A map becomes a list of its keys in insertion order. |
| len(list) | Returns element count. len also accepts strings and maps. |
| list[index] | Index must be int and bool is explicitly rejected. Negative indices count from the end. Out-of-range access raises IndexErr. |
| list[index] = value | Uses the same integer/bool/negative-index checks. The index must already exist; assignment does not grow the list. |
| list[start:end] | Half-open slice. Missing bounds mean beginning/end; negative bounds count from the end; both bounds are clamped; end before start produces an empty list. A new shallow list is returned. The current helper does not explicitly validate bound types before applying Python slicing. |
| append(list, value) | Mutates the same list by adding one item at the end; returns null. |
| insert(list, index, value) | Negative index is offset by length, then clamped to [0, length]; mutates in place and returns null. The current wrapper accepts a numeric value but delegates to Python list.insert, so non-integral floats are not a documented valid index. |
| pop(list[, index]) | Defaults to -1. Negative indices count from the end. Returns and removes the selected element. Empty list or out-of-range index raises IndexErr; bool/non-int raises TypeErr. |
| sorted(list) | Returns a new ascending list; mixed incomparable element types raise TypeErr. |
| sum(list) | Adds numeric elements only; a non-number element raises TypeErr. |
| min/max | Require a non-empty list in the current implementation; mixed incomparable types raise TypeErr. |
| map(fn, list) | Returns a new list containing each function result. |
| filter(fn, list) | Returns a new list containing elements whose callback result is truthy under the implementation's filter rule. |
| reduce(fn, list, initial) | Left-folds the list from the supplied initial accumulator. |
| contains(list, value) | Tests membership without mutating the list. |
| join(list, separator) | Requires every element to be a string and returns one joined string. |
| for item in list | The VM and MIR reference iterator traverse elements in order. The MIR reference runtime accepts list, string and map as iterables; map iteration yields keys. |

## 2. Aliasing and copying

- Assignment aliases the same mutable list object.
- Indexed assignment, append, insert and pop mutate that object.
- list(existing_list) and list slicing create shallow copies; nested objects remain shared.
- List elements may themselves be managed objects and must be traced by the GC.

## 3. Runtime ABI layout already present

The experimental Runtime ABI v1.1 object layer already defines:
- a managed List object with a growable array of 16-byte DisValue elements;
- length/capacity metadata and tracing of every live element;
- dis_list_new, dis_list_length, dis_list_get, dis_list_set and dis_list_append;
- a finalizer for the out-of-line element buffer and external-byte accounting.

This increment does not change the ABI layout. It consumes the existing APIs.

## 4. Root-map contract for native construction

List construction allocates a managed object and is therefore a safepoint.
Before dis_list_new can trigger collection:
1. all list element SSA values that remain live must be spilled to stable DisValue root slots;
2. the matching root map must be published;
3. only then may allocation begin.

After dis_list_new returns, appending the initial elements currently uses the ABI list buffer operations and does not invoke a second GC allocation. The newly created list result is assigned to its SSA destination before another safepoint. Later safepoints root the list itself while it remains live.

Indexed reads/writes validate the List object and integer index, normalize negative indices, then call the ABI accessors. Bool is not an integer index. Reads/writes outside the existing length fail; set does not resize.

## 5. Native MIR-to-C implementation status

Implemented in the post13 experimental slice:
- make_list construction;
- get_index for managed String or managed List;
- set_index for managed List;
- negative List indices, invalid index type and bounds statuses;
- Root Map integration for list allocation;
- a C11 test that enables low-threshold Auto-GC and checks that a managed string element remains alive.

Not implemented in this slice:
- append/insert/pop/len/sorted/sum/min/max/map/filter/reduce builtins through MIR calls;
- List slicing and iteration in MIR-to-C;
- Map construction and access;
- MIR VM and MIR JavaScript backend migration;
- module entry and whole-program native emission.

## 6. Next gates

1. Add append/insert/pop and length operations with explicit semantics and GC tests.
2. Add iterator creation/next/current and test mutation visibility.
3. Add List slicing with explicit index-bound validation rather than relying on host-language exceptions.
4. Run native tests under ASan/UBSan and compare all supported operations against MIRExecutionEngine.
5. Only then close the List parity gate.
