"""Reference executor for Disarray MIR v1.

This intentionally small, deterministic interpreter establishes executable
semantics for MIR before native/bytecode backends migrate to it.  It supports
all currently lowered MIR instructions and fails closed for unknown opcodes.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import sys
from typing import Any

from .errors import (DisarrayError, IndexErr, IOErr, NameErr, RuntimeErr,
                     TypeErr, ValueErr)
from .mir import MIRFunction, MIRInstruction, MIRModule, MIRValidationError, verify_mir
from .policy import SecurityPolicy
from .values import Builtin, is_number, truthy
from . import builtins as _builtins
from .vm import bin_op, do_slice, get_index, set_index


@dataclass(frozen=True, slots=True)
class MIRExecutionResult:
    return_value: Any
    steps: int
    globals: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class _MIRClosure:
    function_name: str
    captures: dict[str, Any]
    __disarray_closure__ = True


@dataclass(slots=True)
class _MIRIterator:
    iterator: Any
    current: Any = None
    has_current: bool = False


_UNDEFINED = object()


class MIRExecutionEngine:
    """Execute verified MIR with a bounded step/call budget."""

    def __init__(self, *, out=None, inp=None, policy: SecurityPolicy | None = None,
                 safe: bool = True, max_steps: int = 1_000_000,
                 max_call_depth: int = 1_000):
        self.out = out if out is not None else sys.stdout
        self.inp = inp if inp is not None else sys.stdin
        self.policy = policy or SecurityPolicy(level="safe" if safe else "full")
        self.safe = self.policy.level != "full"
        self.max_steps = max_steps
        self.max_call_depth = max_call_depth
        self.steps = 0
        self.call_depth = 0
        self.functions: dict[str, MIRFunction] = {}
        self.builtins: dict[str, Builtin] = {}
        self.globals: dict[str, Any] = {}
        self._active_functions: list[tuple[MIRFunction, dict[str, Any]]] = []
        self._modules: dict[str, dict[str, Any]] = {}
        self._loading_modules: set[str] = set()
        _builtins.install(self)

    def execute(self, module: MIRModule) -> MIRExecutionResult:
        verify_mir(module, require_ssa=None)
        self.functions = {function.name: function for function in module.functions}
        main = next((function for function in module.functions if function.is_main), None)
        if main is None:
            raise MIRValidationError("MIR module has no main function")
        value, main_locals = self._invoke(main, (), {}, capture_locals=True)
        self.globals.update(main_locals)
        return MIRExecutionResult(value, self.steps, dict(self.globals))

    def call_function(self, function, args):
        """Adapter used by higher-order standard-library builtins."""
        if not isinstance(function, _MIRClosure):
            raise TypeErr("المعامل لازم يكون دالة")
        return self._invoke(self._function(function.function_name), args, function.captures)

    def _function(self, name: str) -> MIRFunction:
        try:
            return self.functions[name]
        except KeyError:
            raise NameErr(f"دالة MIR مش موجودة: {name}")

    def _tick(self, location=None):
        self.steps += 1
        if self.steps > self.max_steps:
            raise RuntimeErr("تجاوز حد خطوات تنفيذ MIR", line=getattr(location, "line", None),
                             file=getattr(location, "file", None))

    def _invoke(self, function: MIRFunction, args, captures: dict[str, Any], *, capture_locals=False):
        if len(args) != len(function.params):
            raise TypeErr(
                f"دالة {function.name!r} بتاخد {len(function.params)} وسائط، والمُمرَّر {len(args)}",
                line=function.location.line, file=function.location.file)
        self.call_depth += 1
        if self.call_depth > self.max_call_depth:
            self.call_depth -= 1
            raise RuntimeErr("تجاوز حد عمق استدعاء MIR")
        values: dict[str, Any] = {}
        locals_: dict[str, Any] = {}
        for name, value in zip(function.params, args):
            values[f"%arg:{name}"] = value
            locals_[name] = value
        for name in function.captures:
            if name not in captures:
                self.call_depth -= 1
                raise NameErr(f"المتغير الملتقط {name!r} مش موجود")
            values[f"%capture:{name}"] = captures[name]
            locals_[name] = captures[name]

        block_map = {block.id: block for block in function.blocks}
        current = function.entry
        predecessor: str | None = None
        pending_exception: DisarrayError | None = None
        self._active_functions.append((function, dict(captures)))
        try:
            while True:
                block = block_map.get(current)
                if block is None:
                    raise MIRValidationError(f"Unknown execution block {current}")

                current_location = block.terminator.location
                try:
                    # Phi operands are selected simultaneously on entry to a block.
                    phi_values: list[tuple[str, Any]] = []
                    for instruction in block.instructions:
                        if instruction.op not in ("phi", "value_phi"):
                            continue
                        if predecessor is None:
                            if instruction.args:
                                raise MIRValidationError(
                                    f"Phi in entry block {current} has incoming edges")
                            continue
                        incoming = dict(instruction.args)
                        if predecessor not in incoming:
                            raise MIRValidationError(
                                f"Phi in {current} has no value for predecessor {predecessor}")
                        phi_values.append((instruction.result,
                                           self._value(incoming[predecessor], values, locals_, allow_undef=True)))
                    for result, value in phi_values:
                        values[result] = value
                        phi_inst = next((item for item in block.instructions if item.result == result), None)
                        if phi_inst is not None and phi_inst.variable:
                            locals_[phi_inst.variable] = value

                    for instruction in block.instructions:
                        current_location = instruction.location
                        if instruction.op in ("phi", "value_phi"):
                            continue
                        self._tick(instruction.location)
                        self._execute_instruction(instruction, values, locals_, pending_exception)
                        if instruction.op == "catch_value":
                            pending_exception = None

                    term = block.terminator
                    current_location = term.location
                    self._tick(term.location)
                    if term.op == "jump":
                        predecessor, current = current, term.targets[0]
                        continue
                    if term.op == "branch":
                        condition = self._value(term.args[0], values, locals_)
                        predecessor, current = current, term.targets[0 if truthy(condition) else 1]
                        continue
                    if term.op == "return":
                        returned = self._value(term.args[0], values, locals_) if term.args and term.args[0] is not None else None
                        return (returned, dict(locals_)) if capture_locals else returned
                    if term.op == "trap":
                        message = term.args[0] if term.args else "MIR trap"
                        raise RuntimeErr(str(message), line=term.location.line, file=term.location.file)
                    if term.op == "unreachable":
                        raise RuntimeErr(f"وصل التنفيذ إلى كتلة unreachable: {current}",
                                          line=term.location.line, file=term.location.file)
                    raise MIRValidationError(f"Unknown MIR terminator: {term.op}")
                except DisarrayError as exc:
                    exc.locate(line=current_location.line, file=current_location.file)
                    if block.exception_target is None:
                        raise
                    pending_exception = exc
                    predecessor, current = current, block.exception_target
                    continue
                except ZeroDivisionError:
                    exc = RuntimeErr("قسمة على صفر")
                    if block.exception_target is None:
                        raise exc
                    pending_exception = exc
                    predecessor, current = current, block.exception_target
                    continue
                except (TypeError, ValueError, KeyError, IndexError) as error:
                    exc = TypeErr(f"خطأ وقت تنفيذ MIR: {error}")
                    if block.exception_target is None:
                        raise exc
                    pending_exception = exc
                    predecessor, current = current, block.exception_target
                    continue
        finally:
            self._active_functions.pop()
            self.call_depth -= 1

    def _value(self, value, values, locals_, *, allow_undef=False):
        if isinstance(value, str) and value.startswith("%"):
            if value in values:
                resolved = values[value]
                if resolved is _UNDEFINED and not allow_undef:
                    raise NameErr("استخدام قيمة غير معرّفة في MIR")
                return resolved
            if value.startswith("%global:"):
                name = value[len("%global:"):]
                if name in self.builtins:
                    return self.builtins[name]
                if name in self.globals:
                    return self.globals[name]
                # Resolve top-level functions and the active function's implicit
                # self-binding, including nested recursive closures.
                if self._active_functions:
                    active_function, active_captures = self._active_functions[-1]
                    short_name = active_function.name.split("::")[-1].split("#", 1)[0]
                    if name == short_name:
                        return _MIRClosure(active_function.name, dict(active_captures))
                candidate = self.functions.get(name)
                if candidate is not None and not candidate.captures:
                    return _MIRClosure(candidate.name, {})
                raise NameErr(f"المتغير {name!r} مش معرّف")
            if value.startswith("%undef:"):
                if allow_undef:
                    return _UNDEFINED
                raise NameErr(f"المتغير {value[len('%undef:'):]!r} مستخدم قبل تعريفه")
            raise MIRValidationError(f"قيمة MIR غير معرفة وقت التشغيل: {value}")
        if isinstance(value, tuple):
            return tuple(self._value(item, values, locals_, allow_undef=allow_undef) for item in value)
        if isinstance(value, list):
            return [self._value(item, values, locals_, allow_undef=allow_undef) for item in value]
        if isinstance(value, dict):
            return {key: self._value(item, values, locals_, allow_undef=allow_undef) for key, item in value.items()}
        return value

    def _store(self, instruction, value, values, locals_):
        if instruction.result is not None:
            values[instruction.result] = value
        if instruction.variable:
            locals_[instruction.variable] = value

    def _execute_instruction(self, inst: MIRInstruction, values, locals_, pending_exception):
        op, args = inst.op, inst.args
        loc = inst.location
        if op == "const":
            value = args[0] if args else None
        elif op == "copy":
            value = self._value(args[0], values, locals_)
        elif op in ("read_var", "write_var"):
            name = args[0]
            if op == "read_var":
                if name in locals_:
                    value = locals_[name]
                elif name in self.builtins:
                    value = self.builtins[name]
                elif name in self.globals:
                    value = self.globals[name]
                else:
                    raise NameErr(f"المتغير {name!r} مش معرّف", line=loc.line, file=loc.file)
            else:
                value = self._value(args[1], values, locals_)
                locals_[name] = value
                return
        elif op == "binary":
            left = self._value(args[1], values, locals_)
            right = self._value(args[2], values, locals_)
            value = bin_op(args[0], left, right, loc.line)
        elif op == "unary":
            operand = self._value(args[1], values, locals_)
            if args[0] == "-" and is_number(operand):
                value = -operand
            else:
                raise TypeErr(f"عملية أحادية غير صالحة: {args[0]}", line=loc.line, file=loc.file)
        elif op == "logical_not":
            value = not truthy(self._value(args[0], values, locals_))
        elif op == "make_list":
            value = [self._value(item, values, locals_) for item in args]
        elif op == "make_map":
            value = {self._value(pair[0], values, locals_): self._value(pair[1], values, locals_)
                     for pair in args}
        elif op == "get_index":
            value = get_index(self._value(args[0], values, locals_),
                              self._value(args[1], values, locals_), loc.line)
        elif op == "set_index":
            set_index(self._value(args[0], values, locals_),
                      self._value(args[1], values, locals_),
                      self._value(args[2], values, locals_), loc.line)
            return
        elif op == "slice":
            value = do_slice(self._value(args[0], values, locals_),
                             self._value(args[1], values, locals_) if args[1] is not None else None,
                             self._value(args[2], values, locals_) if args[2] is not None else None,
                             loc.line)
        elif op == "iter_init":
            iterable = self._value(args[0], values, locals_)
            if not isinstance(iterable, (str, list, dict)):
                raise TypeErr("القيمة غير قابلة للتكرار", line=loc.line, file=loc.file)
            value = _MIRIterator(iter(iterable))
        elif op == "iter_next":
            iterator = self._value(args[0], values, locals_)
            try:
                iterator.current = next(iterator.iterator)
                iterator.has_current = True
                value = True
            except StopIteration:
                iterator.current = None
                iterator.has_current = False
                value = False
        elif op == "iter_current":
            iterator = self._value(args[0], values, locals_)
            if not iterator.has_current:
                raise RuntimeErr("محاولة قراءة عنصر iterator غير صالح", line=loc.line, file=loc.file)
            value = iterator.current
        elif op in ("phi", "value_phi"):
            return
        elif op == "call":
            callee = self._value(args[0], values, locals_)
            call_args = [self._value(item, values, locals_) for item in args[1:]]
            value = self._call(callee, call_args, loc.line, loc.file)
        elif op == "function_ref":
            value = _MIRClosure(str(args[0]).lstrip("@"), {})
        elif op == "make_closure":
            target = str(args[0]).lstrip("@")
            function = self._function(target)
            capture_values = [self._value(item, values, locals_) for item in args[1:]]
            if len(capture_values) != len(function.captures):
                raise MIRValidationError(f"Capture count mismatch for {target}")
            value = _MIRClosure(target, dict(zip(function.captures, capture_values)))
        elif op == "discard":
            self._value(args[0], values, locals_)
            return
        elif op == "catch_value":
            if pending_exception is None:
                raise RuntimeErr("catch_value بدون استثناء", line=loc.line, file=loc.file)
            value = {"type": pending_exception.kind, "message": pending_exception.message,
                     "line": pending_exception.line, "file": pending_exception.file}
        elif op == "import":
            self._import(str(args[0]), loc.file)
            return
        elif op in ("unsupported", "unsupported_expr", "dynamic_assign"):
            raise RuntimeErr(f"تعليمة MIR غير مدعومة بعد: {op} {args!r}",
                             line=loc.line, file=loc.file)
        else:
            raise MIRValidationError(f"Unknown MIR instruction: {op}")
        self._store(inst, value, values, locals_)

    def _call(self, callee, args, line=None, filename=None):
        if isinstance(callee, _MIRClosure):
            return self._invoke(self._function(callee.function_name), args, callee.captures)
        if isinstance(callee, Builtin):
            if len(args) < callee.min_args or (callee.max_args is not None and len(args) > callee.max_args):
                raise TypeErr(
                    f"{callee.name} بتاخد {callee.min_args}"
                    + (f"..{callee.max_args}" if callee.max_args is not None else " أو أكتر")
                    + f" وسائط، والمُمرَّر {len(args)}", line=line, file=filename)
            try:
                return callee.fn(self, args)
            except DisarrayError as exc:
                raise exc.locate(line=line, file=filename)
            except TypeError as exc:
                raise TypeErr(f"{callee.name}: {exc}", line=line, file=filename)
            except ValueError as exc:
                raise ValueErr(f"{callee.name}: {exc}", line=line, file=filename)
        raise TypeErr("القيمة المستدعاة مش دالة", line=line, file=filename)

    def _import(self, import_path: str, from_file: str | None):
        import os
        from .modules import resolve_path

        base_file = from_file if from_file and not from_file.startswith("<") else os.path.join(os.getcwd(), "_")
        path = os.path.realpath(resolve_path(base_file, import_path))
        if path in self._modules:
            self.globals.update(self._modules[path])
            return
        if path in self._loading_modules:
            raise RuntimeErr(f"استيراد دائري: {path}")
        try:
            with open(path, "r", encoding="utf-8") as handle:
                source = handle.read()
        except OSError as error:
            raise IOErr(f"مش قادرين نفتح الوحدة {path!r}: {error}")
        from .frontend_v4 import parse_to_ir
        from .mir import lower_to_mir

        module = lower_to_mir(parse_to_ir(source, path))
        self._loading_modules.add(path)
        try:
            self.functions.update({fn.name: fn for fn in module.functions})
            main = next(fn for fn in module.functions if fn.is_main)
            _, exports = self._invoke(main, (), {}, capture_locals=True)
            # Like the legacy module loader, later imports replace earlier exports.
            self._modules[path] = dict(exports)
            self.globals.update(exports)
        finally:
            self._loading_modules.discard(path)


def execute_mir(module: MIRModule, *, out=None, inp=None,
                policy: SecurityPolicy | None = None, safe: bool = True,
                max_steps: int = 1_000_000, max_call_depth: int = 1_000) -> MIRExecutionResult:
    """Execute a verified MIR module. Safe policy is the default."""
    engine = MIRExecutionEngine(out=out, inp=inp, policy=policy, safe=safe,
                                max_steps=max_steps, max_call_depth=max_call_depth)
    return engine.execute(module)