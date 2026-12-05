"""المُحلِّل النحوي (Parser) لـ Disarray v3 — ينتج شجرة مجرّدة (AST).

شكل العقد في الشجرة: ``(نوع, ...)``:

    ('num', 5)            ('str', "hi")        ('bool', True)
    ('null',)             ('name', 'x')        ('list', [items])
    ('map', [(k, v)])     ('binop', op, l, r)  ('unop', '-', e)
    ('not', e)            ('and', l, r)        ('or', l, r)
    ('call', callee, args)                    ('index', obj, idx)
    ('assign', target, value)                 ('let', name, value)
    ('if', [(cond, body)], else_body_or_None)
    ('while', cond, body)                     ('for', var, iterable, body)
    ('fn', name, params, body)                ('return', expr_or_None)
    ('break',)           ('continue',)        ('try', body, var, handler)
    ('expr', e)
"""

from .errors import SyntaxErr
from .lexer import tokenize

REL_OPS = {"==", "!=", "<", "<=", ">", ">="}


class Parser:
    def __init__(self, tokens, filename="<stdin>"):
        self.toks = tokens
        self.i = 0
        self.file = filename
        self.lines = {}   # id(node) -> رقم السطر
        self.spans = {}   # id(node) -> (line, column, end_line, end_column, start_offset, end_offset)

    # ---------- أدوات ----------

    def peek(self, k=0):
        j = self.i + k
        if j >= len(self.toks):
            return ("eof", None, 0)
        return self.toks[j]

    def at_op(self, *vals):
        t = self.peek()
        return t[0] == "op" and t[1] in vals

    def at_kw(self, *vals):
        t = self.peek()
        return t[0] == "kw" and t[1] in vals

    def at_id(self):
        return self.peek()[0] == "id"

    def next(self):
        t = self.toks[self.i]
        self.i += 1
        return t

    def eat_op(self, val):
        t = self.peek()
        if t[0] == "op" and t[1] == val:
            self.i += 1
            return t
        self.err(f"اتوقعت {val!r}", t)

    def eat_kw(self, val):
        t = self.peek()
        if t[0] == "kw" and t[1] == val:
            self.i += 1
            return t
        self.err(f"اتوقعت الكلمة {val!r}", t)

    def expect_id(self, what="اسم"):
        t = self.peek()
        if t[0] != "id":
            self.err(f"اتوقعت {what}", t)
        self.i += 1
        return t[1]

    def skip_nl(self):
        while self.peek()[0] == "nl":
            self.i += 1

    def err(self, msg, tok=None):
        tok = tok or self.peek()
        raise SyntaxErr(msg, line=tok[2], file=self.file)

    # ---------- المستوى الأعلى ----------

    def parse_program(self):
        body = []
        while True:
            self.skip_nl()
            if self.peek()[0] == "eof":
                break
            body.append(self.statement())
        return body

    def statement(self):
        line = self.peek()[2]
        node = self._statement()
        self.lines[id(node)] = line
        return node

    def _statement(self):
        t = self.peek()
        if t[0] == "kw":
            kw = t[1]
            if kw in ("let", "const"):
                self.next()
                name = self.expect_id("اسم متغير")
                annotation = None
                if self.at_op(":") and self._looks_like_annotation():
                    self.next()
                    annotation = self.parse_type()
                self.eat_op("=")
                value = self.expression()
                return ("typed_let", name, annotation, value) if annotation else ("let", name, value)
            if kw == "fn":
                return self.fn_stmt()
            if kw == "if":
                return self.if_stmt()
            if kw == "while":
                return self.while_stmt()
            if kw == "for":
                return self.for_stmt()
            if kw == "return":
                self.next()
                if self.peek()[0] == "nl" or self.peek()[0] == "eof" or self.at_op("}"):
                    return ("return", None)
                return ("return", self.expression())
            if kw == "break":
                self.next()
                return ("break",)
            if kw == "continue":
                self.next()
                return ("continue",)
            if kw == "try":
                return self.try_stmt()
            if kw == "import":
                self.next()
                t = self.peek()
                if t[0] == "str":
                    self.next()
                    return ("import", t[1])
                if t[0] == "id":
                    self.next()
                    return ("import", t[1])
                self.err("لازم مسار أو اسم وحدة بعد import")
        # جملة تعبير، مع إمكانية إنها إسناد
        e = self.expression()
        if self.at_op("="):
            self.next()
            value = self.expression()
            if e[0] not in ("name", "index"):
                self.err("الإسناد لازم يكون لمتغير أو لعنصر قايمة/خريطة")
            return ("assign", e, value)
        if self.at_op("+=", "-=", "*=", "/=", "%="):
            op = self.next()[1]
            value = self.expression()
            if e[0] not in ("name", "index"):
                self.err("الإسناد المركّب لازم يكون لمتغير")
            return ("assign", e, ("binop", op[0], e, value))
        return ("expr", e)

    def _looks_like_annotation(self):
        # The colon after `let name` is unambiguous; this helper keeps the
        # declaration grammar explicit and makes malformed types fail early.
        return self.peek()[0] == "op" and self.peek()[1] == ":"

    def parse_type(self):
        """Parse a type expression: unions, optionals and generic containers."""
        parts = [self._type_atom()]
        while self.at_op("|"):
            self.next()
            parts.append(self._type_atom())
        if len(parts) == 1:
            return parts[0]
        return "|".join(parts)

    def _type_atom(self):
        name = self.expect_id("اسم نوع")
        if self.at_op("["):
            self.next()
            args = []
            if not self.at_op("]"):
                while True:
                    args.append(self.parse_type())
                    if self.at_op(","):
                        self.next()
                        continue
                    break
            self.eat_op("]")
            if name == "list" and len(args) != 1:
                self.err("list type expects exactly one type argument")
            if name in ("map", "dict") and len(args) != 2:
                self.err("map type expects exactly two type arguments")
            if name == "Optional" and len(args) != 1:
                self.err("Optional type expects exactly one type argument")
            name = name + "[" + ",".join(args) + "]"
        if self.at_op("?"):
            self.next()
            name += "?"
        return name

    def fn_stmt(self):
        self.eat_kw("fn")
        name = self.expect_id("اسم دالة")
        generic_params = []
        if self.at_op("<"):
            self.next()
            while True:
                generic_params.append(self.expect_id("اسم نوع عام"))
                if self.at_op(","):
                    self.next()
                    continue
                break
            self.eat_op(">")
        self.eat_op("(")
        params = []
        has_annotations = bool(generic_params)
        if not self.at_op(")"):
            while True:
                param_name = self.expect_id("اسم معامل")
                annotation = None
                if self.at_op(":"):
                    self.next()
                    annotation = self.parse_type()
                    has_annotations = True
                params.append((param_name, annotation))
                if self.at_op(","):
                    self.next()
                    continue
                break
        self.eat_op(")")
        param_names = [param for param, _annotation in params]
        if len(param_names) != len(set(param_names)):
            self.err("اسم المعامل مكرر داخل توقيع الدالة")
        if len(generic_params) != len(set(generic_params)):
            self.err("اسم معامل النوع العام مكرر")
        return_type = None
        if self.at_op("->"):
            self.next()
            return_type = self.parse_type()
            has_annotations = True
        body = self.block()
        if has_annotations:
            return ("typed_fn", name, tuple(generic_params), tuple(params), return_type, body)
        return ("fn", name, [param for param, _ in params], body)

    def params(self):
        self.eat_op("(")
        ps = []
        if not self.at_op(")"):
            while True:
                ps.append(self.expect_id("اسم معامل"))
                if self.at_op(","):
                    self.next()
                    continue
                break
        self.eat_op(")")
        return ps

    def if_stmt(self):
        self.eat_kw("if")
        branches = []
        cond = self.expression()
        body = self.block()
        branches.append((cond, body))
        else_body = None
        while True:
            self.skip_nl()
            if self.at_kw("elif"):
                self.next()
                c = self.expression()
                b = self.block()
                branches.append((c, b))
                continue
            if self.at_kw("else"):
                self.next()
                else_body = self.block()
            break
        return ("if", branches, else_body)

    def while_stmt(self):
        self.eat_kw("while")
        cond = self.expression()
        body = self.block()
        return ("while", cond, body)

    def for_stmt(self):
        self.eat_kw("for")
        var = self.expect_id("اسم متغير الحلقة")
        self.eat_kw("in")
        it = self.expression()
        body = self.block()
        return ("for", var, it, body)

    def try_stmt(self):
        self.eat_kw("try")
        body = self.block()
        self.skip_nl()
        self.eat_kw("catch")
        self.eat_op("(")
        var = self.expect_id("اسم متغير الخطأ")
        self.eat_op(")")
        handler = self.block()
        return ("try", body, var, handler)

    def block(self):
        self.eat_op("{")
        body = []
        while True:
            self.skip_nl()
            if self.at_op("}"):
                self.next()
                break
            if self.peek()[0] == "eof":
                self.err("قوس إغلاق ناقص {")
            body.append(self.statement())
        return body

    # ---------- التعبيرات ----------

    def expression(self):
        line = self.peek()[2]
        node = self._expression()
        self.lines[id(node)] = line
        return node

    def _expression(self):
        return self.or_expr()

    def or_expr(self):
        left = self.and_expr()
        while self.at_kw("or"):
            self.next()
            right = self.and_expr()
            left = ("or", left, right)
        return left

    def and_expr(self):
        left = self.not_expr()
        while self.at_kw("and"):
            self.next()
            right = self.not_expr()
            left = ("and", left, right)
        return left

    def not_expr(self):
        if self.at_kw("not"):
            self.next()
            return ("not", self.not_expr())
        return self.comparison()

    def comparison(self):
        left = self.additive()
        while True:
            t = self.peek()
            if t[0] == "op" and t[1] in REL_OPS:
                self.next()
                right = self.additive()
                left = ("binop", t[1], left, right)
            else:
                return left

    def additive(self):
        left = self.multiplicative()
        while True:
            t = self.peek()
            if t[0] == "op" and t[1] in ("+", "-"):
                self.next()
                right = self.multiplicative()
                left = ("binop", t[1], left, right)
            else:
                return left

    def multiplicative(self):
        left = self.unary()
        while True:
            t = self.peek()
            if t[0] == "op" and t[1] in ("*", "/", "%"):
                self.next()
                right = self.unary()
                left = ("binop", t[1], left, right)
            else:
                return left

    def unary(self):
        if self.at_op("-"):
            self.next()
            return ("unop", "-", self.unary())
        if self.at_op("+"):
            self.next()
            return self.unary()
        return self.power()

    def power(self):
        base = self.postfix()
        if self.at_op("**"):
            self.next()
            exp = self.unary()
            return ("binop", "**", base, exp)
        return base

    def postfix(self):
        e = self.primary()
        while True:
            if self.at_op("("):
                self.next()
                args = []
                if not self.at_op(")"):
                    while True:
                        args.append(self.expression())
                        if self.at_op(","):
                            self.next()
                            continue
                        break
                self.eat_op(")")
                e = ("call", e, args)
            elif self.at_op("["):
                self.next()
                start = None
                if not self.at_op(":") and not self.at_op("]"):
                    start = self.expression()
                if self.at_op(":"):
                    self.next()
                    end = None
                    if not self.at_op("]"):
                        end = self.expression()
                    self.eat_op("]")
                    e = ("slice", e, start, end)
                else:
                    self.eat_op("]")
                    e = ("index", e, start)
            elif self.at_op("."):
                self.next()
                name = self.expect_id("اسم خاصية")
                e = ("call", ("name", name), [e])
            else:
                return e

    def primary(self):
        t = self.peek()
        kind, val, line = t
        if kind == "num":
            self.next()
            return ("num", val)
        if kind == "str":
            self.next()
            return ("str", val)
        if kind == "kw":
            if val == "true":
                self.next()
                return ("bool", True)
            if val == "false":
                self.next()
                return ("bool", False)
            if val == "null":
                self.next()
                return ("null",)
            if val == "fn":  # دالة مجهولة (lambda) — اختصار sugar
                self.next()
                params = self.params()
                body = self.block()
                return ("fn", None, params, body)
        if kind == "id":
            self.next()
            return ("name", val)
        if kind == "op":
            if val == "(":
                self.next()
                e = self.expression()
                self.eat_op(")")
                return e
            if val == "[":
                self.next()
                items = []
                if not self.at_op("]"):
                    while True:
                        items.append(self.expression())
                        if self.at_op(","):
                            self.next()
                            continue
                        break
                self.eat_op("]")
                return ("list", items)
            if val == "{":
                self.next()
                pairs = []
                if not self.at_op("}"):
                    while True:
                        k = self.expression()
                        self.eat_op(":")
                        v = self.expression()
                        pairs.append((k, v))
                        if self.at_op(","):
                            self.next()
                            continue
                        break
                self.eat_op("}")
                return ("map", pairs)
        self.err("تعبير غير متوقع", t)



def _capture_node_span(method):
    """Capture exact token span for each AST tuple returned by parser methods."""
    from functools import wraps
    @wraps(method)
    def wrapped(self, *args, **kwargs):
        start_index = self.i
        result = method(self, *args, **kwargs)
        if isinstance(result, tuple) and result:
            first = self.toks[min(start_index, len(self.toks) - 1)]
            last_index = max(start_index, self.i - 1)
            last = self.toks[min(last_index, len(self.toks) - 1)]
            def attr(token, name, fallback):
                return getattr(token, name, fallback)
            line = first[2]
            column = attr(first, "column", 1)
            end_line = attr(last, "end_line", last[2])
            end_column = attr(last, "end_column", attr(last, "column", 1))
            start_offset = attr(first, "start_offset", 0)
            end_offset = attr(last, "end_offset", start_offset)
            self.spans[id(result)] = (line, column, end_line, end_column, start_offset, end_offset)
            self.lines[id(result)] = line
        return result
    return wrapped


for _method_name in (
    "statement", "_statement", "fn_stmt", "if_stmt", "while_stmt", "for_stmt",
    "try_stmt", "expression", "_expression", "or_expr", "and_expr", "not_expr",
    "comparison", "additive", "multiplicative", "unary", "power", "postfix", "primary",
):
    setattr(Parser, _method_name, _capture_node_span(getattr(Parser, _method_name)))


def parse(text, filename="<stdin>"):
    """يحلّل النص ويعيد شجرة الجمل."""
    return Parser(tokenize(text, filename), filename).parse_program()


def collect_function_names(node, out=None):
    """يمرّ على الشجرة ويجمع أسماء الدوال المعرّفة (لفحص أوامر CALL)."""
    if out is None:
        out = set()
    if isinstance(node, tuple):
        if node and node[0] == "fn" and node[1]:
            out.add(node[1])
        for part in node:
            collect_function_names(part, out)
    elif isinstance(node, list):
        for part in node:
            collect_function_names(part, out)
    return out