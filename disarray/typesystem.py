"""Shared type utilities for the Disarray v4 semantic analyzer.

The first v4 type-system slice is intentionally structural and conservative:
primitive types, unions/optionals, list/map generics, and function type variables.
Unknown user-defined types remain opaque rather than being guessed.
"""
from __future__ import annotations

PRIMITIVES = {"any", "void", "null", "bool", "int", "float", "str", "function"}


def split_top_level(text: str, delimiter: str) -> list[str]:
    parts, depth, start = [], 0, 0
    for index, char in enumerate(text):
        if char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
        elif char == delimiter and depth == 0:
            parts.append(text[start:index].strip())
            start = index + 1
    parts.append(text[start:].strip())
    return [part for part in parts if part]


def normalize_type(text: str | None) -> str:
    if text is None or not str(text).strip():
        return "any"
    value = str(text).strip().replace(" ", "")
    if value.endswith("?"):
        value = f"union[{value[:-1]}|null]"
    if "|" in value and not value.startswith("union["):
        members = [normalize_type(item) for item in split_top_level(value, "|")]
        flat = set()
        for member in members:
            flat.update(union_members(member))
        return "union[" + "|".join(sorted(flat)) + "]"
    if value.startswith("Optional[") and value.endswith("]"):
        inner = normalize_type(value[9:-1])
        return normalize_type(f"{inner}|null")
    if value.startswith("list[") and value.endswith("]"):
        return f"list[{normalize_type(value[5:-1])}]"
    if value.startswith(("map[", "dict[")) and value.endswith("]"):
        inside = value[value.index("[") + 1:-1]
        args = split_top_level(inside, ",")
        if len(args) == 2:
            return f"map[{normalize_type(args[0])},{normalize_type(args[1])}]"
        return "map[any,any]"
    if value.startswith("union[") and value.endswith("]"):
        members = set()
        for item in split_top_level(value[6:-1], "|"):
            members.update(union_members(normalize_type(item)))
        return "union[" + "|".join(sorted(members)) + "]"
    aliases = {"integer": "int", "number": "float", "string": "str", "boolean": "bool", "Object": "any"}
    return aliases.get(value, value)


def union_members(value: str) -> set[str]:
    value = normalize_type(value) if not value.startswith("union[") else value
    if value.startswith("union[") and value.endswith("]"):
        return set(split_top_level(value[6:-1], "|"))
    return {value}


def is_assignable(target: str, source: str) -> bool:
    target, source = normalize_type(target), normalize_type(source)
    if target == "any" or source == "any" or target == source:
        return True
    if target == "float" and source == "int":
        return True
    target_members = union_members(target)
    source_members = union_members(source)
    if len(target_members) > 1:
        return all(any(is_assignable(t, s) for t in target_members) for s in source_members)
    if len(source_members) > 1:
        return all(is_assignable(target, s) for s in source_members)
    if target.startswith("list[") and source.startswith("list["):
        return is_assignable(target[5:-1], source[5:-1])
    if target.startswith("map[") and source.startswith("map["):
        targs = split_top_level(target[4:-1], ",")
        sargs = split_top_level(source[4:-1], ",")
        return len(targs) == len(sargs) == 2 and all(is_assignable(t, s) for t, s in zip(targs, sargs))
    return False


def unify_types(left: str, right: str) -> str:
    left, right = normalize_type(left), normalize_type(right)
    if left == right:
        return left
    if left == "any":
        return right
    if right == "any":
        return left
    if {left, right} <= {"int", "float"}:
        return "float"
    if left.startswith("list[") and right.startswith("list["):
        return f"list[{unify_types(left[5:-1], right[5:-1])}]"
    members = union_members(left) | union_members(right)
    return "union[" + "|".join(sorted(members)) + "]"


def substitute_type(value: str, substitutions: dict[str, str]) -> str:
    value = normalize_type(value)
    if value in substitutions:
        return normalize_type(substitutions[value])
    if value.startswith("list["):
        return f"list[{substitute_type(value[5:-1], substitutions)}]"
    if value.startswith("map["):
        args = split_top_level(value[4:-1], ",")
        return "map[" + ",".join(substitute_type(arg, substitutions) for arg in args) + "]"
    if value.startswith("union["):
        args = split_top_level(value[6:-1], "|")
        return normalize_type("|".join(substitute_type(arg, substitutions) for arg in args))
    return value


def infer_type_variables(pattern: str, actual: str, generic_names: set[str], substitutions: dict[str, str]) -> bool:
    """Unify a generic parameter pattern with an actual argument type."""
    pattern, actual = normalize_type(pattern), normalize_type(actual)
    if pattern in generic_names:
        prior = substitutions.get(pattern)
        if prior is None:
            substitutions[pattern] = actual
            return True
        return is_assignable(prior, actual) or is_assignable(actual, prior)
    if pattern.startswith("list[") and actual.startswith("list["):
        return infer_type_variables(pattern[5:-1], actual[5:-1], generic_names, substitutions)
    if pattern.startswith("map[") and actual.startswith("map["):
        p = split_top_level(pattern[4:-1], ",")
        a = split_top_level(actual[4:-1], ",")
        return len(p) == len(a) and all(infer_type_variables(x, y, generic_names, substitutions) for x, y in zip(p, a))
    return is_assignable(pattern, actual)