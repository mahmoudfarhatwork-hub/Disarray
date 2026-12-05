"""مُنسّق كود Disarray (formatter).

بيقرأ الكود ويكتبه من جديد بتنسيق موحّد:
- مسافات 4 niveaux (كل مستوى = مسافة بادئة 4).
- سطر واحد لكل جملة.
- قوس عليا في سطر واحد لو الجملة قصيرة،和新lines لو طويلة.

الاستخدام:
    disarray fmt prog.dis            # ينسّخ فوق الملف
    disarray fmt prog.dis --check    # بيقول بس لو الملف مش منسّق
    disarray fmt prog.dis -o out.dis # يكتب في ملف تاني
"""

from .errors import DisarrayError

INDENT = "    "


class Formatter:
    def __init__(self):
        self.lines = []

    def emit(self, depth, text):
        self.lines.append(INDENT * depth + text)

    def format_tree(self, tree):
        self.lines = []
        for stmt in tree:
            self.stmt(stmt, 0)
        return "\n".join(self.lines) + "\n"

    # ---------- الجمل ----------

    def stmt(self, s, depth):
        kind = s[0]
        if kind == "let":
            self.emit(depth, f"let {s[1]} = {self.expr(s[2])}")
            return
        if kind == "typed_let":
            self.emit(depth, f"let {s[1]}: {s[2]} = {self.expr(s[3])}")
            return
        if kind == "expr":
            self.emit(depth, self.expr(s[1]))
            return
        if kind == "assign":
            self.emit(depth, f"{self.expr(s[1])} = {self.expr(s[2])}")
            return
        if kind == "if":
            self.if_stmt(s, depth)
            return
        if kind == "while":
            self.emit(depth, f"while {self.expr(s[1])} {{")
            for st in s[2]:
                self.stmt(st, depth + 1)
            self.emit(depth, "}")
            return
        if kind == "for":
            self.emit(depth, f"for {s[1]} in {self.expr(s[2])} {{")
            for st in s[3]:
                self.stmt(st, depth + 1)
            self.emit(depth, "}")
            return
        if kind == "fn":
            params = ", ".join(s[2])
            self.emit(depth, f"fn {s[1] or ''}({params}) {{")
            for st in s[3]:
                self.stmt(st, depth + 1)
            self.emit(depth, "}")
            return
        if kind == "typed_fn":
            _kind, name, generic_params, params, return_type, body = s
            generics = "<" + ", ".join(generic_params) + ">" if generic_params else ""
            rendered_params = ", ".join(p if annotation is None else f"{p}: {annotation}" for p, annotation in params)
            result = f" -> {return_type}" if return_type else ""
            self.emit(depth, f"fn {name}{generics}({rendered_params}){result} {{")
            for st in body:
                self.stmt(st, depth + 1)
            self.emit(depth, "}")
            return
        if kind == "return":
            if s[1] is None:
                self.emit(depth, "return")
            else:
                self.emit(depth, f"return {self.expr(s[1])}")
            return
        if kind == "break":
            self.emit(depth, "break")
            return
        if kind == "continue":
            self.emit(depth, "continue")
            return
        if kind == "try":
            self.emit(depth, "try {")
            for st in s[1]:
                self.stmt(st, depth + 1)
            self.emit(depth, f"}} catch ({s[2]}) {{")
            for st in s[3]:
                self.stmt(st, depth + 1)
            self.emit(depth, "}")
            return
        if kind == "import":
            self.emit(depth, f'import "{s[1]}"')
            return
        raise DisarrayError(f"جملة غير معروفة للمُنسّق: {kind}")

    def if_stmt(self, s, depth):
        branches, else_body = s[1], s[2]
        for i, (cond, body) in enumerate(branches):
            kw = "if" if i == 0 else "} else if"
            self.emit(depth, f"{kw} {self.expr(cond)} {{")
            for st in body:
                self.stmt(st, depth + 1)
        if else_body is not None:
            self.emit(depth, "} else {")
            for st in else_body:
                self.stmt(st, depth + 1)
        self.emit(depth, "}")

    # ---------- التعبيرات ----------

    def expr(self, e):
        kind = e[0]
        if kind == "num":
            v = e[1]
            return str(v) if isinstance(v, int) else repr(v)
        if kind == "str":
            return '"' + e[1].replace("\\", "\\\\").replace('"', '\\"') \
                .replace("\n", "\\n").replace("\t", "\\t") + '"'
        if kind == "bool":
            return "true" if e[1] else "false"
        if kind == "null":
            return "null"
        if kind == "name":
            return e[1]
        if kind == "list":
            return "[" + ", ".join(self.expr(x) for x in e[1]) + "]"
        if kind == "map":
            return "{" + ", ".join(f"{self.expr(k)}: {self.expr(v)}"
                                   for k, v in e[1]) + "}"
        if kind == "binop":
            return f"{self.expr(e[2])} {e[1]} {self.expr(e[3])}"
        if kind == "unop":
            return f"-{self.expr(e[2])}"
        if kind == "not":
            return f"not {self.expr(e[1])}"
        if kind == "and":
            return f"{self.expr(e[1])} and {self.expr(e[2])}"
        if kind == "or":
            return f"{self.expr(e[1])} or {self.expr(e[2])}"
        if kind == "index":
            return f"{self.expr(e[1])}[{self.expr(e[2])}]"
        if kind == "slice":
            start = self.expr(e[2]) if e[2] is not None else ""
            end = self.expr(e[3]) if e[3] is not None else ""
            return f"{self.expr(e[1])}[{start}:{end}]"
        if kind == "call":
            args = ", ".join(self.expr(a) for a in e[2])
            return f"{self.expr(e[1])}({args})"
        if kind == "fn":
            params = ", ".join(e[2])
            body = " ".join(self.expr(st[1]) for st in e[3]
                            if st[0] == "expr")
            return f"fn({params}) {{ {body} }}"
        raise DisarrayError(f"تعبير غير معروف للمُنسّق: {kind}")


def format_source(text, filename="<stdin>"):
    """ينسّق نص كود Disarray ويرجع النص المنسّق."""
    from .lexer import tokenize
    from .parser import Parser
    p = Parser(tokenize(text, filename), filename)
    tree = p.parse_program()
    return Formatter().format_tree(tree)