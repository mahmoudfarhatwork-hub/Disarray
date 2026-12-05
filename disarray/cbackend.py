"""Backend أصلي: من AST إلى شيفرة C.

دي الخطوة اللي بتخلي Disarray قابلة للمنافسة: بدل ما شغل bytecode
داخل مفسّر بايثون، الشيفرة بتترجم لـ C-native وتترجم بـ gcc فبتشتغل
بسرعة قريبة من C نفسها.

المولّد بيقوم على:
  - تحليل الأسماء (locals / upvalues / globals) وقت الترجمة.
  - إصدارات (upvalues) على شكل مؤشرات لـ slots، فالتعديل من جوه دالة
    متداخلة بيبان في الدالة الأم (زي semantics الـ closures).
  - try/catch عبر setjmp/longjmp.
"""

from .errors import SyntaxErr

# ترتيب الدوال الأصلية في الـ backend الأصلي — لازم يطابق
# disarray/crt/disarray_rt_builtins.c بالظبط (فيه اختبار بيتأكد).
BUILTIN_ORDER = [
    "print", "len", "type", "str", "int", "float", "bool", "range", "list",
    "keys", "values", "items", "has", "get", "set", "remove", "append",
    "insert", "pop", "upper", "lower", "trim", "replace", "split", "join",
    "contains", "starts", "ends", "find", "repeat", "ord", "chr", "abs",
    "min", "max", "sum", "sorted", "sqrt", "floor", "ceil", "pow", "assert",
    "map", "filter", "reduce", "now", "sleep",
    "file_read", "file_write", "file_append", "file_exists", "file_list",
    "getenv", "json_parse", "json_stringify",
]

BUILTIN_INDEX = {name: i for i, name in enumerate(BUILTIN_ORDER)}


class FuncCtx:
    """سياق دالة أثناء الترجمة."""

    def __init__(self, name, parent=None, is_top=False, fn_id=0, module=None):
        self.name = name
        self.parent = parent
        self.is_top = is_top
        self.fn_id = fn_id
        self.module = module
        self.slots = {}      # اسم -> رقم الخانة
        self.nslots = 0
        self.ups = {}        # اسم -> (kind, index)
        self.nups = 0
        self.params = []
        self.node = None
        self.has_closure = False

    def declare(self, name):
        if self.is_top:
            return -1          # المتغيرات العامة مش خانات
        if name not in self.slots:
            self.slots[name] = self.nslots
            self.nslots += 1
        return self.slots[name]

    def resolve(self, name):
        """يرجع (kind, index): local | up | global."""
        if self.is_top:
            return ("global", 0)
        if name in self.slots:
            return ("local", self.slots[name])
        if self.parent is None or self.parent.is_top:
            return ("global", 0)
        p = self.parent
        if name in p.slots:
            kind, index = 0, p.slots[name]
        elif name in p.ups:
            kind, index = 1, p.ups[name][1]
        else:
            return ("global", 0)
        if name not in self.ups:
            self.ups[name] = (kind, index)
            self.nups += 1
        if kind == 0:
            p.has_closure = True
        return ("up", self.ups[name][1])


def collect_decls(node, out):
    """يجمع أسماء المتغيرات المعلنة داخل جسم دالة."""
    if isinstance(node, tuple):
        if node[0] == "let":
            out.append(node[1])
        elif node[0] == "for":
            out.append(node[1])
        elif node[0] == "try":
            out.append(node[2])
        elif node[0] == "fn" and len(node) > 1 and node[1]:
            out.append(node[1])
        for part in node:
            collect_decls(part, out)
    elif isinstance(node, list):
        for part in node:
            collect_decls(part, out)


class CGen:
    def __init__(self):
        self.ctx_by_node = {}
        self.user_fns = set()
        self._counter = 0
        self._tmp = 0
        self.try_stack = []
        self.modules = []          # ModuleInfo لكل وحدة
        self.by_path = {}          # مسار -> ModuleInfo
        self.prefix = ""           # prefix الوحدة الحالية
        self.current_module = None

    # ---------- أدوات ----------

    def tmp(self):
        self._tmp += 1
        return f"_t{self._tmp}"

    def c_string(self, s):
        out = []
        for ch in s:
            if ch == "\\":
                out.append("\\\\")
            elif ch == '"':
                out.append('\\"')
            elif ch == "\n":
                out.append("\\n")
            elif ch == "\t":
                out.append("\\t")
            elif ch == "\r":
                out.append("\\r")
            elif ord(ch) < 32:
                out.append("\\%03o" % ord(ch))
            else:
                out.append(ch)
        return '"' + "".join(out) + '"'

    # ---------- بناء شجرة الدوال ----------

    def collect_functions(self, tree, parent_ctx, is_top=False, name="<main>",
                         params=None):
        ctx = FuncCtx(name, parent_ctx, is_top, self._counter)
        self._counter += 1
        ctx.params = list(params or [])
        for p in ctx.params:
            ctx.declare(p)
        names = []
        collect_decls(tree, names)
        for n in names:
            ctx.declare(n)
        ctx.node = tree
        self.ctx_by_node[id(tree)] = ctx
        for node in tree:
            self._collect_in_node(node, ctx)
        return ctx

    def _collect_in_node(self, node, ctx):
        if isinstance(node, tuple):
            if node[0] == "fn":
                if node[1]:
                    self.user_fns.add(node[1])
                child = self.collect_functions(node[3], ctx, False,
                                               node[1] or "<anonymous>", node[2])
                self.ctx_by_node[id(node)] = child
            else:
                for part in node:
                    self._collect_in_node(part, ctx)
        elif isinstance(node, list):
            for part in node:
                self._collect_in_node(part, ctx)

    def functions(self):
        seen = {}
        for ctx in self.ctx_by_node.values():
            if not ctx.is_top:
                seen[ctx.fn_id] = ctx
        return list(seen.values())

    # ---------- توليد الكود ----------

    def generate(self, tree, filename="<stdin>"):
        """توليد لملف واحد (بدون وحدات)."""
        from .modules import ModuleInfo
        mod = ModuleInfo(filename, tree, "", 0)
        return self.generate_modules([mod])

    def generate_modules(self, modules, filename="<stdin>"):
        """توليد برنامج C من عدة وحدات."""
        self.modules = modules
        self.by_path = {m.path: m for m in modules}
        top_ctxs = {}
        for mod in modules:
            self.prefix = mod.prefix
            ctx = self.collect_functions(mod.tree, None, True)
            ctx.module = mod
            top_ctxs[mod.path] = ctx
            for node in mod.tree:
                self._assign_module(node, mod)

        funcs = self.functions()
        # الترتيب تنازلي: الدوال الداخلية بتتولّد قبل الدوال اللي تحتويها
        # عشان قوائم الإصدارات (upvalues) تكون كاملة وقت توليد الـ closure.
        funcs.sort(key=lambda c: c.fn_id, reverse=True)
        bodies = {}
        for ctx in funcs:
            self.prefix = ctx.module.prefix if ctx.module else ""
            bodies[ctx.fn_id] = self.gen_function(ctx)

        mod_bodies = {}
        for mod in modules:
            self.prefix = mod.prefix
            ctx = top_ctxs[mod.path]
            mod_bodies[mod.mod_id] = self.gen_stmts(mod.tree, ctx)

        parts = []
        parts.append("/* مولّد تلقائيًا من Disarray — %s */" % filename)
        parts.append("#include \"disarray_rt.h\"")
        parts.append("#include <stdio.h>")
        parts.append("#include <string.h>")
        parts.append("")
        for ctx in funcs:
            parts.append(f"static Value uf_{ctx.fn_id}(int argc, Value* argv, Value** ups);")
        for mod in modules:
            parts.append(f"static void mod_init_{mod.mod_id}(void);")
        parts.append("")
        for ctx in funcs:
            parts.append(f"static FnDef fndef_{ctx.fn_id} = {{ {self.c_string(ctx.name)}, "
                         f"{len(ctx.params)}, uf_{ctx.fn_id} }};")
        parts.append("")
        for ctx in funcs:
            parts.append(bodies[ctx.fn_id])
        # دوال تهيئة كل وحدة
        for mod in modules:
            parts.append(f"static void mod_init_{mod.mod_id}(void) {{")
            for line in mod_bodies[mod.mod_id]:
                parts.append("    " + line)
            parts.append("}")
        parts.append("int main(int argc, char** argv) {")
        parts.append("    (void)argc; (void)argv;")
        parts.append("    v_init();")
        main_mod = modules[0]
        parts.append(f"    mod_init_{main_mod.mod_id}();")
        parts.append("    return 0;")
        parts.append("}")
        return "\n".join(parts) + "\n"

    def gen_function(self, ctx):
        body = self.gen_stmts(ctx.node, ctx)
        n = max(1, ctx.nslots)
        lines = []
        lines.append(f"static Value uf_{ctx.fn_id}(int argc, Value* argv, Value** ups) {{")
        if ctx.has_closure:
            lines.append(f"    Value* slots = (Value*)v_alloc(sizeof(Value) * {n});")
        else:
            lines.append(f"    Value slots[{n}];")
            lines.append(f"    memset(slots, 0, sizeof(Value) * {n});")
        for i, p in enumerate(ctx.params):
            lines.append(f"    if (argc > {i}) slots[{ctx.slots[p]}] = argv[{i}];")
        for line in body:
            lines.append("    " + line)
        lines.append("    return v_null();")
        lines.append("}")
        return "\n".join(lines) + "\n"

    # ---------- التعبيرات ----------

    def expr(self, e, ctx):
        kind = e[0]
        if kind == "num":
            return f"v_int({e[1]}LL)" if isinstance(e[1], int) else f"v_float({e[1]})"
        if kind == "str":
            return f"v_str({self.c_string(e[1])})"
        if kind == "bool":
            return f"v_bool({1 if e[1] else 0})"
        if kind == "null":
            return "v_null()"
        if kind == "name":
            r, idx = ctx.resolve(e[1])
            if r == "local":
                return f"slots[{idx}]"
            if r == "up":
                return f"*ups[{idx}]"
            return f"v_get_global({self.c_string(self.gname(e[1]))})"
        if kind == "binop":
            op = e[1]
            a = self.expr(e[2], ctx)
            b = self.expr(e[3], ctx)
            fn = {"+": "v_add", "-": "v_sub", "*": "v_mul", "/": "v_div",
                  "%": "v_mod", "**": "v_pow"}.get(op)
            if fn:
                return f"{fn}({a}, {b})"
            if op == "==":
                return f"v_bool(v_eq({a}, {b}))"
            if op == "!=":
                return f"v_bool(!v_eq({a}, {b}))"
            cmpfn = {"<": "v_lt", "<=": "v_le", ">": "v_gt", ">=": "v_ge"}[op]
            return f"v_bool({cmpfn}({a}, {b}))"
        if kind == "and":
            t = self.tmp()
            return (f"({{ Value {t} = {self.expr(e[1], ctx)}; "
                    f"v_truthy({t}) ? {self.expr(e[2], ctx)} : {t}; }})")
        if kind == "or":
            t = self.tmp()
            return (f"({{ Value {t} = {self.expr(e[1], ctx)}; "
                    f"v_truthy({t}) ? {t} : {self.expr(e[2], ctx)}; }})")
        if kind == "not":
            return f"v_bool(!v_truthy({self.expr(e[1], ctx)}))"
        if kind == "unop":
            return f"v_sub(v_int(0), {self.expr(e[2], ctx)})"
        if kind == "index":
            return f"v_getidx({self.expr(e[1], ctx)}, {self.expr(e[2], ctx)})"
        if kind == "slice":
            obj = self.expr(e[1], ctx)
            start = self.expr(e[2], ctx) if e[2] is not None else "v_null()"
            end = self.expr(e[3], ctx) if e[3] is not None else "v_null()"
            return f"v_slice({obj}, {start}, {end})"
        if kind == "list":
            t = self.tmp()
            body = "".join(f"v_list_push({t}, {self.expr(x, ctx)}); " for x in e[1])
            return f"({{ Value {t} = v_list(); {body}{t}; }})"
        if kind == "map":
            t = self.tmp()
            body = ""
            for k, v in e[1]:
                body += f"v_map_set({t}, {self.expr(k, ctx)}, {self.expr(v, ctx)}); "
            return f"({{ Value {t} = v_map(); {body}{t}; }})"
        if kind == "fn":
            child = self.ctx_by_node[id(e)]
            ups = self.gen_closure(child, ctx)
            return f"v_closure(&fndef_{child.fn_id}, {ups}, {child.nups})"
        if kind == "call":
            return self.call(e, ctx)
        raise SyntaxErr(f"تعبير غير مدعوم في backend C: {kind}")

    def gen_closure(self, child, ctx):
        """كود إنشاء الـ closure مع الإصدارات (upvalues).

        بنستخدم compound literal من C99 عشان المصفوفة lives لحد نهاية
        البلوك (statement expression كان بيعمل undefined behavior).
        """
        if child.nups == 0:
            return "NULL"
        entries = []
        for i, (kind, index) in enumerate(child.ups.values()):
            if kind == 0:
                entries.append(f"&slots[{index}]")
            else:
                entries.append(f"ups[{index}]")
        return "(Value*[]){ " + ", ".join(entries) + " }"

    def call(self, e, ctx):
        callee, args = e[1], e[2]
        name = callee[1] if callee[0] == "name" else None
        argv = ", ".join(self.expr(a, ctx) for a in args) or "v_null()"
        if (name and name in BUILTIN_INDEX and name not in self.user_fns
                and name not in ctx.slots):
            return f"v_bi({BUILTIN_INDEX[name]}, {len(args)}, (Value[]){{{argv}}})"
        return f"v_call({self.expr(callee, ctx)}, {len(args)}, (Value[]){{{argv}}})"

    # ---------- الجمل ----------

    def gen_stmts(self, stmts, ctx):
        out = []
        for s in stmts:
            out.extend(self.gen_stmt(s, ctx))
        return out

    def gen_stmt(self, s, ctx):
        kind = s[0]
        if kind == "expr":
            return [f"{self.expr(s[1], ctx)};"]
        if kind == "let":
            value = self.expr(s[2], ctx)
            r, idx = ctx.resolve(s[1])
            if r == "global":
                return [f"v_define_global({self.c_string(self.gname(s[1]))}, {value});"]
            if r == "up":
                return [f"*ups[{idx}] = {value};"]
            return [f"slots[{idx}] = {value};"]
        if kind == "assign":
            target, value = s[1], s[2]
            if target[0] == "name":
                r, idx = ctx.resolve(target[1])
                # تحسين: s = s + x  ->  جمع في المكان (بدون نسخ النص كل مرة)
                if (value[0] == "binop" and value[1] == "+"
                        and value[2][0] == "name" and value[2][1] == target[1]):
                    rhs = self.expr(value[3], ctx)
                    if r == "local":
                        dst = f"&slots[{idx}]"
                    elif r == "up":
                        dst = f"ups[{idx}]"
                    else:
                        dst = f"v_global_ref({self.c_string(target[1])})"
                    return [f"v_concat_inplace({dst}, {rhs});"]
                if r == "global":
                    return [f"v_set_global({self.c_string(self.gname(target[1]))}, "
                            f"{self.expr(value, ctx)});"]
                if r == "up":
                    return [f"*ups[{idx}] = {self.expr(value, ctx)};"]
                return [f"slots[{idx}] = {self.expr(value, ctx)};"]
            obj = self.expr(target[1], ctx)
            key = self.expr(target[2], ctx)
            val = self.expr(value, ctx)
            return [f"v_setidx({obj}, {key}, {val});"]
        if kind == "if":
            return self.gen_if(s, ctx)
        if kind == "while":
            cond = self.expr(s[1], ctx)
            body = self.gen_stmts(s[2], ctx)
            lines = [f"while (v_truthy({cond})) {{"]
            lines += ["    " + b for b in body]
            lines.append("}")
            return lines
        if kind == "for":
            return self.gen_for(s, ctx)
        if kind == "fn":
            child = self.ctx_by_node[id(s)]
            ups = self.gen_closure(child, ctx)
            value = f"v_closure(&fndef_{child.fn_id}, {ups}, {child.nups})"
            if s[1]:
                r, idx = ctx.resolve(s[1])
                if r == "global":
                    return [f"v_define_global({self.c_string(self.gname(s[1]))}, {value});"]
                if r == "up":
                    return [f"*ups[{idx}] = {value};"]
                return [f"slots[{idx}] = {value};"]
            return [f"{value};"]
        if kind == "return":
            value = "v_null()" if s[1] is None else self.expr(s[1], ctx)
            return self.restore_targets() + [f"return {value};"]
        if kind == "break":
            return self.restore_targets() + ["break;"]
        if kind == "continue":
            return self.restore_targets() + ["continue;"]
        if kind == "try":
            return self.gen_try(s, ctx)
        if kind == "import":
            return self.gen_import(s)
        raise SyntaxErr(f"جملة غير مدعومة في backend C: {kind}")

    def gen_if(self, s, ctx):
        branches, else_body = s[1], s[2]
        if not branches:
            return []
        lines = []
        for i, (condition, body) in enumerate(branches):
            keyword = "if" if i == 0 else "} else if"
            lines.append(
                f"{keyword} (v_truthy({self.expr(condition, ctx)})) {{"
            )
            lines += ["    " + statement for statement in self.gen_stmts(body, ctx)]
        if else_body is not None:
            lines.append("} else {")
            lines += ["    " + statement for statement in self.gen_stmts(else_body, ctx)]
        lines.append("}")
        return lines

    def gen_for(self, s, ctx):
        var, iterable, body = s[1], s[2], s[3]
        it = self.tmp()
        idx = self.tmp()
        n = self.tmp()
        lines = [f"Value {it} = v_iterable({self.expr(iterable, ctx)});",
                 f"size_t {n} = v_len({it});",
                 f"for (size_t {idx} = 0; {idx} < {n}; {idx}++) {{"]
        r, slot = ctx.resolve(var)
        if r == "local":
            lines.append(f"    slots[{slot}] = v_getidx({it}, v_int((long long){idx}));")
        elif r == "up":
            lines.append(f"    *ups[{slot}] = v_getidx({it}, v_int((long long){idx}));")
        else:
            lines.append(f"    v_define_global({self.c_string(self.gname(var))}, "
                         f"v_getidx({it}, v_int((long long){idx})));")
        lines += ["    " + b for b in self.gen_stmts(body, ctx)]
        lines.append("}")
        return lines

    def gen_try(self, s, ctx):
        body, var, handler = s[1], s[2], s[3]
        jb = self.tmp()
        saved = self.tmp()
        lines = ["{", f"    jmp_buf {jb};", f"    jmp_buf* {saved} = v_target;",
                 f"    v_target = &{jb};",
                 f"    if (setjmp({jb}) == 0) {{"]
        self.try_stack.append(saved)
        lines += ["        " + b for b in self.gen_stmts(body, ctx)]
        self.try_stack.pop()
        lines.append(f"        v_target = {saved};")
        lines.append("    } else {")
        lines.append(f"        v_target = {saved};")
        err = self.tmp()
        lines.append(f"        Value {err} = v_error_value();")
        r, slot = ctx.resolve(var)
        if r == "local":
            lines.append(f"        slots[{slot}] = {err};")
        elif r == "up":
            lines.append(f"        *ups[{slot}] = {err};")
        else:
            lines.append(f"        v_define_global({self.c_string(self.gname(var))}, {err});")
        lines += ["        " + b for b in self.gen_stmts(handler, ctx)]
        lines.append("    }")
        lines.append("}")
        return lines

    def restore_targets(self):
        return [f"v_target = {s};" for s in reversed(self.try_stack)]

    def gname(self, name):
        """الاسم الداخلي للمتغير العام (مع prefix الوحدة)."""
        return f"{self.prefix}{name}"

    def _assign_module(self, node, mod):
        """يحدّد الوحدة اللي كل دالة فيها."""
        if isinstance(node, tuple):
            if node[0] == "fn":
                child = self.ctx_by_node.get(id(node))
                if child is not None:
                    child.module = mod
                return
            for part in node:
                self._assign_module(part, mod)
        elif isinstance(node, list):
            for part in node:
                self._assign_module(part, mod)

    def gen_import(self, s):
        """كود استيراد وحدة: تشغيلها ثم ربط أسمائها."""
        path = s[1]
        mod = self.by_path.get(path)
        if mod is None:
            raise SyntaxErr(f"وحدة مش معروفة: {path}")
        lines = [f"mod_init_{mod.mod_id}();"]
        for name in mod.exports:
            lines.append(
                f"v_define_global({self.c_string(self.gname(name))}, "
                f"v_get_global({self.c_string(mod.gname(name))}));")
        return lines


def generate_c(tree, filename="<stdin>"):
    """يولّد شيفرة C من شجرة الجمل."""
    gen = CGen()
    return gen.generate(tree, filename)


def generate_modules(modules, filename="<stdin>"):
    """يولّد شيفرة C من عدة وحدات."""
    gen = CGen()
    return gen.generate_modules(modules, filename)