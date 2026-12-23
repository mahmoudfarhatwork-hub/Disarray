"""المُصرِّف (Compiler): من شجرة المجرّد إلى bytecode.

المُصرِّف بيولّد ``CodeUnit`` لكل دالة: قائمة تعليمات + جدول ثوابت
+ جدول معالجات الأخطاء (try/catch).

التعليمات = ``(opcode, arg, line)`` — والرقم في النهاية رقم السطر
في المصدر الأصلي عشان رسائل الأخطاء تكون دقيقة.
"""

import os

from .errors import SyntaxErr
from .values import CodeUnit, FunctionProto


class Compiler:
    def __init__(self, filename="<stdin>", builtin_names=(), echo_top=False, lines=None):
        self.filename = filename
        self.builtin_names = set(builtin_names)
        self.echo_top = echo_top
        self.lines = lines if lines is not None else {}
        self.consts = []
        self.instrs = []
        self.line = 0
        self.depth = 0              # عمق المكدس وقت الترجمة
        self.user_fns = set()       # أسماء دوال المستخدم
        self.loops = []             # سياق الحلقات (break/continue)
        self.handlers = []          # (start, end, handler_pc, depth)

    # ---------- أدوات ----------

    def _tag(self, node):
        """يسجّل رقم السطر المصدر للعقدة عشان رسائل الأخطاء الدقيقة."""
        ln = self.lines.get(id(node))
        if ln:
            self.line = ln
        return node

    def emit(self, op, arg=None):
        self.instrs.append((op, arg, self.line))
        return len(self.instrs) - 1

    def patch(self, idx, target):
        op, arg, line = self.instrs[idx]
        self.instrs[idx] = (op, target, line)

    def const(self, value):
        for i, c in enumerate(self.consts):
            if type(c) is type(value) and c == value:
                return i
        self.consts.append(value)
        return len(self.consts) - 1

    # ---------- الدخول ----------

    def compile_program(self, body):
        for stmt in body:
            self.statement(stmt)
        self.emit("RET")
        code = CodeUnit("<main>", [])
        code.instrs = self.instrs
        code.consts = self.consts
        code.handlers = list(self.handlers)
        code.filename = self.filename
        return code

    # ---------- الجمل ----------

    def statement(self, s):
        self._tag(s)
        kind = s[0]
        if kind == "expr":
            top_level = self.depth == 0
            self.expr(s[1])
            if not (self.echo_top and top_level):
                self.emit("POP")
                self.depth -= 1
            return
        if kind == "let":
            self.expr(s[2])
            self.emit("DEFVAR", s[1])
            self.depth -= 1
            return
        if kind == "assign":
            target, value = s[1], s[2]
            if target[0] == "name":
                self.expr(value)
                self.emit("SETVAR", target[1])
                self.depth -= 1
            else:
                self.expr(target[1])
                self.expr(target[2])
                self.expr(value)
                self.emit("SETIDX")
                self.depth -= 2
            return
        if kind == "if":
            self.if_stmt(s)
            return
        if kind == "while":
            self.while_stmt(s)
            return
        if kind == "for":
            self.for_stmt(s)
            return
        if kind == "fn":
            self.expr(s)
            if s[1]:
                self.emit("DEFVAR", s[1])   # تعريف الدالة باسمها في البيئة
            else:
                self.emit("POP")
            self.depth -= 1
            return
        if kind == "return":
            if s[1] is None:
                self.emit("NIL")
            else:
                self.expr(s[1])
            self.emit("RET")
            return
        if kind == "break":
            if not self.loops:
                raise SyntaxErr("break جوه حلقة بس", line=self.line, file=self.filename)
            self.loops[-1]["breaks"].append(self.emit("JUMP"))
            return
        if kind == "continue":
            if not self.loops:
                raise SyntaxErr("continue جوه حلقة بس", line=self.line, file=self.filename)
            self.loops[-1]["continues"].append(self.emit("JUMP"))
            return
        if kind == "try":
            self.try_stmt(s)
            return
        if kind == "import":
            self.emit("IMPORT", self.resolve_import(s[1]))
            return
        raise SyntaxErr(f"جملة غير مدعومة: {kind}", line=self.line, file=self.filename)

    def if_stmt(self, s):
        branches, else_body = s[1], s[2]
        end_jumps = []
        for cond, body in branches:
            self.expr(cond)
            jz = self.emit("JZ")
            self.depth -= 1
            for st in body:
                self.statement(st)
            end_jumps.append(self.emit("JUMP"))
            self.patch(jz, len(self.instrs))
        if else_body is not None:
            for st in else_body:
                self.statement(st)
        end = len(self.instrs)
        for j in end_jumps:
            self.patch(j, end)

    def while_stmt(self, s):
        cond, body = s[1], s[2]
        start = len(self.instrs)
        self.expr(cond)
        jz = self.emit("JZ")
        self.depth -= 1
        ctx = {"breaks": [], "continues": []}
        self.loops.append(ctx)
        for st in body:
            self.statement(st)
        self.loops.pop()
        jmp = self.emit("JUMP")
        self.patch(jmp, start)
        end = len(self.instrs)
        self.patch(jz, end)
        for j in ctx["breaks"]:
            self.patch(j, end)
        for j in ctx["continues"]:
            self.patch(j, start)

    def for_stmt(self, s):
        var, iterable, body = s[1], s[2], s[3]
        self.expr(iterable)
        self.emit("ITER")            # يبدل الـ iterable بـ iterator (العمق زي ما هو)
        start = len(self.instrs)
        iter_next = self.emit("ITER_NEXT")
        self.depth += 1              # القيمة الحالية
        self.emit("DEFVAR", var)
        self.depth -= 1
        ctx = {"breaks": [], "continues": []}
        self.loops.append(ctx)
        for st in body:
            self.statement(st)
        self.loops.pop()
        jmp = self.emit("JUMP")
        self.patch(jmp, start)
        end = len(self.instrs)
        self.patch(iter_next, end)
        self.emit("POP")             # نتخلص من الـ iterator
        self.depth -= 1
        for j in ctx["breaks"]:
            self.patch(j, end)
        for j in ctx["continues"]:
            self.patch(j, start)

    def try_stmt(self, s):
        body, var, handler = s[1], s[2], s[3]
        start = len(self.instrs)
        depth = self.depth
        for st in body:
            self.statement(st)
        end = len(self.instrs)
        jmp_end = self.emit("JUMP")
        handler_pc = len(self.instrs)
        # عند الوصول هنا: المكدس فيه قيمة الخطأ فوق عمق ما قبل الـ try
        self.emit("DEFVAR", var)
        self.depth -= 1
        for st in handler:
            self.statement(st)
        final = len(self.instrs)
        self.patch(jmp_end, final)
        self.handlers.append((start, end, handler_pc, depth))

    def resolve_import(self, path):
        """يحوّل مسار الوحدة لمسار مطلق (ملف نسبي أو اسم حزمة)."""
        from .modules import resolve_path
        base = self.filename or os.path.abspath(".")
        if not os.path.isabs(base) and base != ".":
            base = os.path.abspath(base)
        return resolve_path(base if base != "." else os.path.join(os.getcwd(), "_"), path)

    # ---------- التعبيرات ----------

    def expr(self, e):
        self._tag(e)
        kind = e[0]
        if kind in ("num", "str", "bool"):
            self.emit("CONST", self.const(e[1]))
            self.depth += 1
            return
        if kind == "null":
            self.emit("NIL")
            self.depth += 1
            return
        if kind == "name":
            self.emit("GETVAR", e[1])
            self.depth += 1
            return
        if kind == "list":
            for item in e[1]:
                self.expr(item)
            self.emit("LIST", len(e[1]))
            return
        if kind == "map":
            for k, v in e[1]:
                self.expr(k)
                self.expr(v)
            self.emit("MAP", len(e[1]))
            return
        if kind == "binop":
            self.expr(e[2])
            self.expr(e[3])
            self.emit("BIN", e[1])
            self.depth -= 1
            return
        if kind == "unop":
            self.expr(e[2])
            self.emit("UN_NEG")
            return
        if kind == "not":
            self.expr(e[1])
            self.emit("UN_NOT")
            return
        if kind == "and":
            # left وfalse → left؛ غير كده → right
            self.expr(e[1])
            jz = self.emit("JZ_KEEP")
            self.emit("POP")
            self.depth -= 1
            self.expr(e[2])
            jmp = self.emit("JUMP")
            end = len(self.instrs)
            self.patch(jz, end)
            self.patch(jmp, end)
            return
        if kind == "or":
            self.expr(e[1])
            jnz = self.emit("JNZ_KEEP")
            self.emit("POP")
            self.depth -= 1
            self.expr(e[2])
            jmp = self.emit("JUMP")
            end = len(self.instrs)
            self.patch(jnz, end)
            self.patch(jmp, end)
            return
        if kind == "index":
            self.expr(e[1])
            self.expr(e[2])
            self.emit("GETIDX")
            self.depth -= 1
            return
        if kind == "slice":
            self.expr(e[1])
            self.expr(e[2]) if e[2] is not None else self.emit("NIL")
            self.expr(e[3]) if e[3] is not None else self.emit("NIL")
            self.emit("SLICE")
            self.depth -= 2
            return
        if kind == "call":
            self.call(e)
            return
        if kind == "fn":
            proto = self.compile_function(e[1] or "<anonymous>", e[2], e[3])
            self.emit("CLOSURE", self.const(proto))
            self.depth += 1
            return
        raise SyntaxErr(f"تعبير غير مدعوم: {kind}", line=self.line, file=self.filename)

    def call(self, e):
        callee, args = e[1], e[2]
        name = callee[1] if callee[0] == "name" else None
        is_builtin = (
            name is not None
            and name in self.builtin_names
            and name not in self.user_fns
        )
        if is_builtin:
            for a in args:
                self.expr(a)
            self.emit("CALLB", (name, len(args)))
            self.depth -= len(args) - 1   # الوسائط بتتستهلك والنتيجة واحدة
            return
        self.expr(callee)
        for a in args:
            self.expr(a)
        self.emit("CALL", len(args))
        self.depth -= len(args)

    def compile_function(self, name, params, body):
        sub = Compiler(self.filename, self.builtin_names, lines=self.lines)
        sub.user_fns = self.user_fns
        for st in body:
            sub.statement(st)
        sub.emit("RET")
        code = CodeUnit(name, params)
        code.instrs = sub.instrs
        code.consts = sub.consts
        code.handlers = list(sub.handlers)
        code.filename = self.filename
        return FunctionProto(name, code)


def collect_fns(node, out=None):
    """يجمع أسماء الدوال المعرّفة في الشجرة."""
    if out is None:
        out = set()
    if isinstance(node, tuple):
        if node and node[0] == "fn" and len(node) > 1 and node[1]:
            out.add(node[1])
        for part in node:
            collect_fns(part, out)
    elif isinstance(node, list):
        for part in node:
            collect_fns(part, out)
    return out


def compile_program(body, filename="<stdin>", builtin_names=(), echo_top=False,
                   lines=None):
    """يترجم شجرة الجمل إلى CodeUnit قابل للتنفيذ."""
    c = Compiler(filename, builtin_names, echo_top, lines)
    c.user_fns = collect_fns(body)
    return c.compile_program(body)