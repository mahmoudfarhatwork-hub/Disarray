"""آلة executes bytecode لـ Disarray.

الـ VM بيستخدم مكدس (stack machine) مع إطارات (frames) لكل استدعاء دالة،
ودعم كامل لـ try/catch عبر جدول معالجات لكل إطار.
"""

from .errors import (DisarrayError, IndexErr, IOErr, KeyErr, NameErr,
                     RuntimeErr, TypeErr, ValueErr)
from .values import (Builtin, Closure, Env, FunctionProto, is_number,
                     show, truthy, type_name)


class Frame:
    __slots__ = ("code", "env", "stack", "ip", "sandbox", "result")

    def __init__(self, code, env):
        self.code = code
        self.env = env
        self.stack = []
        self.ip = 0
        self.sandbox = False   # إطار استدعاء من داخل دالة أصلية
        self.result = []


class VM:
    def __init__(self, safe=False, out=None, inp=None, policy=None):
        from .policy import SecurityPolicy
        self.globals = Env()
        self.policy = policy or SecurityPolicy(level="safe" if safe else "full")
        self.safe = self.policy.level != "full"  # توافق خلفي مع الاختبارات
        self.out = out if out is not None else _stdout()
        self.inp = inp if inp is not None else _stdin()
        self.builtins = {}
        self.frames = []
        self.call_depth = 0
        self.max_call_depth = 10000
        self.installed = False
        self._sandbox_done = False
        self.last_result = None
        self.filename = "<stdin>"
        self.trace = False     # وضع التتبع (debugger)
        self.modules = {}      # path -> dict(exported names)
        self._loading = set()  # لكشف الاستيراد الدائري

    # ---------- واجهة عامة ----------

    def run_unit(self, code):
        """ينفّذ CodeUnit في البيئة العامة."""
        self.filename = getattr(code, "filename", None) or self.filename
        frame = Frame(code, self.globals)
        self.frames.append(frame)
        try:
            self._loop()
        finally:
            self.frames.clear()

    def current_line(self):
        if not self.frames:
            return None
        fr = self.frames[-1]
        ip = fr.ip - 1
        if 0 <= ip < len(fr.code.instrs):
            return fr.code.instrs[ip][2]
        return None

    # ---------- الحلقة الرئيسية ----------

    def _loop(self):
        while True:
            frame = self.frames[-1]
            instrs = frame.code.instrs
            if frame.ip >= len(instrs):
                self._do_return(None)
                if not self.frames:
                    return
                continue
            op, arg, line = instrs[frame.ip]
            frame.ip += 1
            if self.trace:
                self._trace(frame, op, arg, line)
            try:
                self._step(frame, op, arg, line)
            except DisarrayError as exc:
                exc.locate(line=line, file=self.filename)
                if not self._handle_error(exc):
                    raise
            except RecursionError:
                raise RuntimeErr("تجاوز حد الاستدعاء المتداخل", line=line, file=self.filename)
            except ZeroDivisionError:
                exc = RuntimeErr("قسمة على صفر", line=line, file=self.filename)
                if not self._handle_error(exc):
                    raise exc
            except (TypeError, ValueError, KeyError, IndexError) as exc:
                err = TypeErr(f"خطأ وقت التنفيذ: {exc}", line=line, file=self.filename)
                if not self._handle_error(err):
                    raise err
            if self._sandbox_done:
                self._sandbox_done = False
                return
            if not self.frames:
                return

    def _trace(self, frame, op, arg, line):
        """يكتب سطر تتبع: التعليمة + حالة المكدس."""
        from .values import show
        stack = frame.stack[-6:]
        rendered = ", ".join(show(x) for x in stack)
        self.out.write(f"  [{frame.ip - 1:04d}] {op:<10} {arg!s:<24} "
                       f"| [{rendered}]\n")

    def _do_return(self, value):
        frame = self.frames.pop()
        if self.frames:
            self.call_depth -= 1
        else:
            self.call_depth = 0
        if frame.sandbox:
            frame.result.append(value)
            self._sandbox_done = True
        elif self.frames:
            self.frames[-1].stack.append(value)
        else:
            self.last_result = value

    def call_function(self, fn, args):
        """يستدعي دالة مستخدم من داخل دالة أصلية (map/filter/reduce)."""
        code = fn.proto.code
        if len(args) != len(code.params):
            raise TypeErr(
                f"دالة {fn.proto.name!r} بتاخد {len(code.params)} وسائط "
                f"والمُمرَّر {len(args)}")
        env = Env(fn.env)
        for p, v in zip(code.params, args):
            env.define(p, v)
        frame = Frame(code, env)
        frame.sandbox = True
        self.frames.append(frame)
        self.call_depth += 1
        if self.call_depth > self.max_call_depth:
            self.frames.pop()
            self.call_depth -= 1
            raise RuntimeErr("تجاوز حد عمق الاستدعاء")
        self._sandbox_done = False
        self._loop()
        return frame.result[0] if frame.result else None

    def _handle_error(self, exc):
        """يرجّع True لو الخطأ اتعالج، أو يرميه لو مالوش معالج."""
        while self.frames:
            frame = self.frames[-1]
            pc = frame.ip - 1
            handler = None
            # handlers مرتبة بترتيب التسجيل: أول واحد = الأعمق (الأدق)
            for h in frame.code.handlers:
                if h[0] <= pc < h[1]:
                    handler = h
                    break
            if handler is not None:
                start, end, handler_pc, depth = handler
                del frame.stack[depth:]
                frame.stack.append({
                    "type": exc.kind,
                    "message": exc.message,
                    "line": exc.line,
                    "file": exc.file,
                })
                frame.ip = handler_pc
                return True
            self.frames.pop()
            if self.frames:
                self.call_depth -= 1
            else:
                self.call_depth = 0
        raise exc

    # ---------- تنفيذ تعليمة ----------

    def _step(self, frame, op, arg, line):
        stack = frame.stack
        if op == "CONST":
            stack.append(frame.code.consts[arg])
        elif op == "POP":
            _pop(stack, op)
        elif op == "DUP":
            if not stack:
                raise RuntimeErr("DUP: المكدس فاضي", line=line)
            stack.append(stack[-1])
        elif op == "SWAP":
            if len(stack) < 2:
                raise RuntimeErr("SWAP: محتاج عنصرين", line=line)
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif op == "BIN":
            b = _pop(stack, op)
            a = _pop(stack, op)
            stack.append(bin_op(arg, a, b, line))
        elif op == "UN_NOT":
            stack.append(not truthy(_pop(stack, op)))
        elif op == "UN_NEG":
            v = _pop(stack, op)
            if not is_number(v):
                raise TypeErr(f"Unary- يحتاج رقم، لكن لقينا {type_name(v)}", line=line)
            stack.append(-v)
        elif op == "NIL":
            stack.append(None)
        elif op == "JUMP":
            frame.ip = arg
        elif op == "JZ":
            v = _pop(stack, op)
            if not truthy(v):
                frame.ip = arg
        elif op == "JNZ":
            v = _pop(stack, op)
            if truthy(v):
                frame.ip = arg
        elif op == "JZ_KEEP":
            if not truthy(stack[-1]):
                frame.ip = arg
        elif op == "JNZ_KEEP":
            if truthy(stack[-1]):
                frame.ip = arg
        elif op == "CALL":
            self._call(frame, arg, line)
        elif op == "CALLB":
            name, argc = arg
            self._call_builtin(frame, name, argc, line)
        elif op == "RET":
            value = stack.pop() if stack else None
            self._do_return(value)
        elif op == "DEFVAR":
            frame.env.define(arg, _pop(stack, op))
        elif op == "SETVAR":
            value = _pop(stack, op)
            if not frame.env.assign(arg, value):
                raise NameErr(f"المتغير {arg!r} مش معرّف", line=line)
        elif op == "GETVAR":
            try:
                stack.append(frame.env.get(arg))
            except KeyError:
                raise NameErr(f"المتغير {arg!r} مش معرّف", line=line)
        elif op == "GETIDX":
            key = _pop(stack, op)
            obj = _pop(stack, op)
            stack.append(get_index(obj, key, line))
        elif op == "SETIDX":
            value = _pop(stack, op)
            key = _pop(stack, op)
            obj = _pop(stack, op)
            set_index(obj, key, value, line)
        elif op == "LIST":
            items = stack[-arg:] if arg else []
            if arg:
                del stack[-arg:]
            stack.append(list(items))
        elif op == "MAP":
            n = arg * 2
            items = stack[-n:] if n else []
            if n:
                del stack[-n:]
            stack.append({items[i]: items[i + 1] for i in range(0, n, 2)})
        elif op == "ITER":
            obj = _pop(stack, op)
            if isinstance(obj, str):
                stack.append(iter(obj))
            elif isinstance(obj, (list, dict)):
                stack.append(iter(obj))
            else:
                raise TypeErr(f"مش قابل للتكرار: {type_name(obj)}", line=line)
        elif op == "ITER_NEXT":
            it = stack[-1]
            try:
                stack.append(next(it))
            except StopIteration:
                frame.ip = arg
            except TypeError:
                raise TypeErr("قيمة التكرار مش صالحة", line=line)
        elif op == "SLICE":
            end = _pop(stack, op)
            start = _pop(stack, op)
            obj = _pop(stack, op)
            stack.append(do_slice(obj, start, end, line))
        elif op == "IMPORT":
            for k, val in self.load_module(arg).items():
                frame.env.define(k, val)
        elif op == "CLOSURE":
            proto = frame.code.consts[arg]
            stack.append(Closure(proto, frame.env))
        else:
            raise RuntimeErr(f"تعليمة مجهولة: {op}", line=line)

    # ---------- الوحدات ----------

    def load_module(self, path):
        """يحمّل وحدة (ملف) وينفّذها في نطاق مستقل، ويرجع الأسماء المصدَّرة."""
        if path in self.modules:
            return self.modules[path]
        if path in self._loading:
            raise RuntimeErr(f"استيراد دائري: {path}")
        self._loading.add(path)
        try:
            try:
                with open(path, encoding="utf-8") as f:
                    text = f.read()
            except OSError as e:
                raise IOErr(f"مش قادرين نفتح الوحدة {path!r}: {e.strerror or e}")
            from .runtime import compile_source
            code = compile_source(text, path)
            env = Env(None)
            sub = VM(safe=self.safe, out=self.out, inp=self.inp, policy=self.policy)
            sub.builtins = self.builtins
            sub.modules = self.modules
            sub._loading = self._loading
            sub.globals = env
            sub.run_unit(code)
            exports = dict(env.vars)
            self.modules[path] = exports
            return exports
        finally:
            self._loading.discard(path)

    # ---------- الاستدعاء ----------

    def _call(self, frame, argc, line):
        stack = frame.stack
        if len(stack) < argc + 1:
            raise RuntimeErr("مكدس غير كافي للاستدعاء", line=line)
        args = stack[-argc:] if argc else []
        if argc:
            del stack[-argc:]
        callee = stack.pop()
        if not isinstance(callee, Closure):
            raise TypeErr(f"القيمة دي مش دالة: {type_name(callee)}", line=line)
        self.call_depth += 1
        if self.call_depth > self.max_call_depth:
            self.call_depth -= 1
            raise RuntimeErr("تجاوز حد عمق الاستدعاء", line=line)
        code = callee.proto.code
        env = Env(callee.env)
        if len(args) != len(code.params):
            self.call_depth -= 1
            raise TypeErr(
                f"دالة {callee.proto.name!r} بتاخد {len(code.params)} وسائط "
                f"والمُمرَّر {len(args)}", line=line)
        for p, v in zip(code.params, args):
            env.define(p, v)
        self.frames.append(Frame(code, env))

    def _call_builtin(self, frame, name, argc, line):
        b = self.builtins.get(name)
        if b is None:
            raise NameErr(f"مش معروف: {name}", line=line)
        stack = frame.stack
        if len(stack) < argc:
            raise RuntimeErr("مكدس غير كافي للاستدعاء", line=line)
        args = stack[-argc:] if argc else []
        if argc:
            del stack[-argc:]
        if argc < b.min_args or (b.max_args is not None and argc > b.max_args):
            raise TypeErr(
                f"{name} بتاخد {b.min_args}"
                + (f"..{b.max_args}" if b.max_args is not None else " أو أكتر")
                + f" وسائط، والمُمرَّر {argc}", line=line)
        try:
            value = b.fn(self, args)
        except DisarrayError as exc:
            raise exc.locate(line=line, file=self.filename)
        except TypeError as exc:
            raise TypeErr(f"{name}: {exc}", line=line)
        except ValueError as exc:
            raise ValueErr(f"{name}: {exc}", line=line)
        stack.append(value)


def _pop(stack, op):
    if not stack:
        raise RuntimeErr(f"{op}: المكدس فاضي")
    return stack.pop()


def _stdout():
    import sys
    return sys.stdout


def _stdin():
    import sys
    return sys.stdin


# ---------- العمليات الحسابية ----------

def bin_op(op, a, b, line):
    if op == "+":
        if isinstance(a, str) and isinstance(b, str):
            return a + b
        if isinstance(a, list) and isinstance(b, list):
            return a + b
        if is_number(a) and is_number(b):
            return a + b
        raise TypeErr(f"لا يمكن جمع {type_name(a)} و {type_name(b)}", line=line)
    if op == "-":
        if is_number(a) and is_number(b):
            return a - b
        raise TypeErr(f"لا يمكن طرح {type_name(a)} و {type_name(b)}", line=line)
    if op == "*":
        if is_number(a) and is_number(b):
            return a * b
        if isinstance(a, str) and isinstance(b, int):
            return a * b
        if isinstance(a, int) and isinstance(b, str):
            return b * a
        if isinstance(a, list) and isinstance(b, int):
            return a * b
        raise TypeErr(f"لا يمكن ضرب {type_name(a)} و {type_name(b)}", line=line)
    if op == "/":
        if is_number(a) and is_number(b):
            if b == 0:
                raise RuntimeErr("قسمة على صفر", line=line)
            return a / b
        raise TypeErr(f"لا يمكن قسمة {type_name(a)} و {type_name(b)}", line=line)
    if op == "%":
        if is_number(a) and is_number(b):
            if b == 0:
                raise RuntimeErr("قسمة على صفر", line=line)
            return a % b
        raise TypeErr(f"لا يمكن حساب باقي القسمة لـ {type_name(a)} و {type_name(b)}", line=line)
    if op == "**":
        if is_number(a) and is_number(b):
            try:
                r = a ** b
            except (OverflowError, ValueError):
                raise ValueErr("نتيجة الأس خطأ", line=line)
            return r
        raise TypeErr(f"لا يمكن رفع {type_name(a)} لأس {type_name(b)}", line=line)
    if op == "==":
        return values_equal(a, b)
    if op == "!=":
        return not values_equal(a, b)
    if op in ("<", "<=", ">", ">="):
        return compare(op, a, b, line)
    raise RuntimeErr(f"عملية مجهولة: {op}", line=line)


def values_equal(a, b):
    if is_number(a) and is_number(b):
        return a == b
    if type(a) is not type(b):
        return False
    return a == b


def compare(op, a, b, line):
    if is_number(a) and is_number(b):
        pass
    elif isinstance(a, str) and isinstance(b, str):
        pass
    else:
        raise TypeErr(
            f"مقارنة {type_name(a)} و {type_name(b)} غير مدعومة", line=line)
    if op == "<":
        return a < b
    if op == "<=":
        return a <= b
    if op == ">":
        return a > b
    return a >= b


def do_slice(obj, start, end, line):
    """شريحة [start:end] — زي بايثون (سالب يعدّ من الآخر)."""
    if not isinstance(obj, (str, list)):
        raise TypeErr(f"مش قابل للتقطيع: {type_name(obj)}", line=line)
    n = len(obj)
    s = 0 if start is None else (start + n if start < 0 else start)
    e = n if end is None else (end + n if end < 0 else end)
    s = max(0, min(s, n))
    e = max(0, min(e, n))
    if e < s:
        e = s
    return obj[s:e]


def get_index(obj, key, line):
    if isinstance(obj, list):
        if not isinstance(key, int) or isinstance(key, bool):
            raise TypeErr("فهرس القايمة لازم يكون int", line=line)
        if key < 0:
            key += len(obj)
        if key < 0 or key >= len(obj):
            raise IndexErr(f"فهرس خارج النطاق: {key}", line=line)
        return obj[key]
    if isinstance(obj, dict):
        try:
            return obj[key]
        except KeyError:
            raise KeyErr(f"مفتاح مش موجود: {show(key)}", line=line)
    if isinstance(obj, str):
        if not isinstance(key, int) or isinstance(key, bool):
            raise TypeErr("فهرس النص لازم يكون int", line=line)
        if key < 0:
            key += len(obj)
        if key < 0 or key >= len(obj):
            raise IndexErr(f"فهرس خارج النطاق: {key}", line=line)
        return obj[key]
    raise TypeErr(f"مش قابل للفهرسة: {type_name(obj)}", line=line)


def set_index(obj, key, value, line):
    if isinstance(obj, list):
        if not isinstance(key, int) or isinstance(key, bool):
            raise TypeErr("فهرس القايمة لازم يكون int", line=line)
        if key < 0:
            key += len(obj)
        if key < 0 or key >= len(obj):
            raise IndexErr(f"فهرس خارج النطاق: {key}", line=line)
        obj[key] = value
        return
    if isinstance(obj, dict):
        obj[key] = value
        return
    raise TypeErr(f"مش قابل للكتابة بالفهرس: {type_name(obj)}", line=line)