"""Backend جافاسكريبت: من AST إلى شيفرة JS.

ليه مهم؟ لأن "HTML/JS" هي منصة المتصفح. لما نولّد JS مباشر:
- مفيش تحميل 10MB (زي Pyodide).
- سرعة قريبة من الأصلية.
- البرنامج بيشتغل في المتصفح أو Node بنفس الكود.

الـ JS runtime المصغّر اللي تحت بيغطي فروق اللغة:
- الأعداد: JS number (float) — انظر README للفروق Known divergences.
- القوايم: Array.
- الخرائط: Map (مفاتيح أي نوع).
- الأخطاء: كائنات `{type, message}` + try/catch أصلية.
"""

from .errors import SyntaxErr
from .values import CodeUnit, FunctionProto  # noqa: F401  (مستوردة للتوافق)

BUILTIN_JS = {
    "print": "dprint", "len": "dlen", "type": "dtype", "str": "dstr",
    "int": "dint", "float": "dfloat", "bool": "dbool", "range": "drange",
    "list": "dlist", "keys": "dkeys", "values": "dvalues", "items": "ditems",
    "has": "dhas", "get": "dget2", "set": "dset2", "remove": "dremove",
    "append": "dappend", "insert": "dinsert", "pop": "dpop",
    "upper": "dupper", "lower": "dlower", "trim": "dtrim",
    "replace": "dreplace", "split": "dsplit", "join": "djoin",
    "contains": "dcontains", "starts": "dstarts", "ends": "dends",
    "find": "dfind", "repeat": "drepeat", "ord": "dord", "chr": "dchr",
    "abs": "dabs", "min": "dmin", "max": "dmax", "sum": "dsum",
    "sorted": "dsorted", "sqrt": "dsqrt", "floor": "dfloor", "ceil": "dceil",
    "pow": "dpow", "assert": "dassert", "map": "dmap2", "filter": "dfilter",
    "reduce": "dreduce", "now": "dnow", "clock": "dclock", "sleep": "dsleep",
    "json_parse": "djson_parse", "json_stringify": "djson_stringify",
    "file_read": "dfile_read", "file_write": "dfile_write",
    "file_append": "dfile_append", "file_exists": "dfile_exists",
    "file_list": "dfile_list",
}


class JsCtx:
    """سياق دالة في الـ JS backend."""

    def __init__(self, name, parent=None, is_top=False, fn_id=0, module=None):
        self.name = name
        self.parent = parent
        self.is_top = is_top
        self.fn_id = fn_id
        self.module = module
        self.slots = {}
        self.nslots = 0
        self.params = []
        self.node = None

    def declare(self, name):
        if name in self.slots:
            return self.slots[name]
        self.slots[name] = self.nslots
        self.nslots += 1
        return self.slots[name]


def collect_decls(node, out):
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


class JsGen:
    def __init__(self):
        self.ctx_by_node = {}
        self.user_fns = set()
        self._counter = 0
        self._tmp = 0
        self.modules = []
        self.by_path = {}
        self.prefix = ""
        self.cur = 0

    # ---------- أدوات ----------

    def tmp(self):
        self._tmp += 1
        return f"_t{self._tmp}"

    def js_string(self, s):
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
                out.append("\\u%04x" % ord(ch))
            else:
                out.append(ch)
        return '"' + "".join(out) + '"'

    def gname(self, name):
        return f"{self.prefix}{name}"

    def lookup_local(self, ctx, name):
        """هل الاسم متغير محلي (في هذه الدالة أو في دالةcontaining؟)"""
        c = ctx
        while c is not None:
            if name in c.slots:
                return True
            c = c.parent
        return False

    def gobj(self, ctx):
        """كائن المتغيرات العامة للوحدة اللي فيها الكود."""
        mod_id = ctx.module.mod_id if ctx.module else 0
        return f"G{mod_id}"

    # ---------- بناء السياقات ----------

    def collect_functions(self, tree, parent_ctx, is_top=False, name="<main>",
                         params=None):
        ctx = JsCtx(name, parent_ctx, is_top, self._counter)
        self._counter += 1
        ctx.params = list(params or [])
        for p in ctx.params:
            ctx.declare(p)
        if not is_top:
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

    # ---------- التوليد ----------

    def generate_modules(self, modules, filename="<stdin>"):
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
        bodies = {}
        for ctx in funcs:
            self.prefix = ctx.module.prefix if ctx.module else ""
            bodies[ctx.fn_id] = self.gen_function(ctx)

        mod_bodies = {}
        for mod in modules:
            self.prefix = mod.prefix
            mod_bodies[mod.mod_id] = self.gen_stmts(mod.tree, top_ctxs[mod.path])

        parts = []
        parts.append(JS_RUNTIME)
        parts.append("")
        parts.append("// ===== كود مولّد من Disarray =====")
        parts.append("let _s = null;")
        for mod in modules:
            parts.append(f"const G{mod.mod_id} = {{}};")
        for ctx in funcs:
            parts.append(bodies[ctx.fn_id])
        for mod in modules:
            parts.append(f"function mod_init_{mod.mod_id}() {{")
            for line in mod_bodies[mod.mod_id]:
                parts.append("  " + line)
            exports = ", ".join(f"{self.js_string(n)}: G{mod.mod_id}[{self.js_string(n)}]"
                                for n in mod.exports)
            parts.append(f"  return {{ {exports} }};")
            parts.append("}")
        main_mod = modules[0]
        parts.append("function main() {")
        parts.append(f"  return mod_init_{main_mod.mod_id}();")
        parts.append("}")
        parts.append("")
        parts.append("if (typeof module !== 'undefined' && module.exports) {")
        parts.append("  module.exports = { main: main };")
        parts.append("}")
        parts.append("if (typeof require !== 'undefined' && require.main === module) {")
        parts.append("  main();")
        parts.append("}")
        return "\n".join(parts) + "\n"

    def gen_function(self, ctx):
        body = self.gen_stmts(ctx.node, ctx)
        params = ", ".join(ctx.params) if ctx.params else ""
        lines = [f"function {self.func_name(ctx)}({params}) {{"]
        for name, idx in ctx.slots.items():
            if name in ctx.params:
                continue
            lines.append(f"  var {self.safe(name)} = null;")
        for line in body:
            lines.append("  " + line)
        lines.append("}")
        return "\n".join(lines) + "\n"

    def func_name(self, ctx):
        return f"uf_{ctx.fn_id}"

    def safe(self, name):
        """اسم متغير JS آمن."""
        out = []
        for ch in name:
            if ch.isalnum() or ch == "_":
                out.append(ch)
            else:
                out.append("_")
        s = "".join(out)
        if not s or s[0].isdigit():
            s = "_" + s
        return s

    # ---------- التعبيرات ----------

    def expr(self, e, ctx):
        kind = e[0]
        if kind == "num":
            return f"({e[1]})"
        if kind == "str":
            return self.js_string(e[1])
        if kind == "bool":
            return "true" if e[1] else "false"
        if kind == "null":
            return "null"
        if kind == "name":
            if self.lookup_local(ctx, e[1]):
                return self.safe(e[1])
            return f'{self.gobj(ctx)}[{self.js_string(e[1])}]' 
        if kind == "binop":
            return self.binop(e, ctx)
        if kind == "and":
            return (f"((_s = {self.expr(e[1], ctx)}), "
                    f"(dtruthy(_s) ? {self.expr(e[2], ctx)} : _s))")
        if kind == "or":
            return (f"((_s = {self.expr(e[1], ctx)}), "
                    f"(dtruthy(_s) ? _s : {self.expr(e[2], ctx)}))")
        if kind == "not":
            return f"(!{self.expr(e[1], ctx)})"
        if kind == "unop":
            return f"(-{self.expr(e[2], ctx)})"
        if kind == "index":
            return f"dget({self.expr(e[1], ctx)}, {self.expr(e[2], ctx)})"
        if kind == "slice":
            obj = self.expr(e[1], ctx)
            start = self.expr(e[2], ctx) if e[2] is not None else "null"
            end = self.expr(e[3], ctx) if e[3] is not None else "null"
            return f"dslice({obj}, {start}, {end})"
        if kind == "list":
            return "[" + ", ".join(self.expr(x, ctx) for x in e[1]) + "]"
        if kind == "map":
            items = []
            for k, v in e[1]:
                items.append(f"[{self.expr(k, ctx)}, {self.expr(v, ctx)}]")
            return f"dmap([{', '.join(items)}])"
        if kind == "fn":
            child = self.ctx_by_node[id(e)]
            return f"({self.gen_fn_expr(child)})"
        if kind == "call":
            return self.call(e, ctx)
        raise SyntaxErr(f"تعبير غير مدعوم في backend JS: {kind}")

    def binop(self, e, ctx):
        op = e[1]
        a = self.expr(e[2], ctx)
        b = self.expr(e[3], ctx)
        if op == "+":
            return f"dadd({a}, {b})"
        if op == "-":
            return f"(({a}) - ({b}))"
        if op == "*":
            return f"dmul({a}, {b})"
        if op == "/":
            return f"ddiv({a}, {b})"
        if op == "%":
            return f"dmod({a}, {b})"
        if op == "**":
            return f"Math.pow({a}, {b})"
        if op == "==":
            return f"d_eq({a}, {b})"
        if op == "!=":
            return f"(!d_eq({a}, {b}))"
        if op == "<":
            return f"(({a}) < ({b}))"
        if op == "<=":
            return f"(({a}) <= ({b}))"
        if op == ">":
            return f"(({a}) > ({b}))"
        if op == ">=":
            return f"(({a}) >= ({b}))"
        raise SyntaxErr(f"عملية غير مدعومة: {op}")

    def gen_fn_expr(self, child):
        body = self.gen_stmts(child.node, child)
        params = ", ".join(child.params) if child.params else ""
        lines = [f"(function({params}) {{"]
        for name in child.slots:
            if name in child.params:
                continue
            lines.append(f"  var {self.safe(name)} = null;")
        for line in body:
            lines.append("  " + line)
        lines.append("})")
        return "\n".join(lines)

    def call(self, e, ctx):
        callee, args = e[1], e[2]
        name = callee[1] if callee[0] == "name" else None
        argv = ", ".join(self.expr(a, ctx) for a in args)
        if (name and name in BUILTIN_JS and name not in self.user_fns
                and name not in ctx.slots):
            return f"{BUILTIN_JS[name]}({argv})"
        return f"dcall({self.expr(callee, ctx)}, [{argv}])"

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
            if ctx.is_top:
                return [f'{self.gobj(ctx)}[{self.js_string(s[1])}] = '
                        f'{self.expr(s[2], ctx)};']
            if s[1] in ctx.slots:
                return [f"{self.safe(s[1])} = {self.expr(s[2], ctx)};"]
            return [f"let {self.safe(s[1])} = {self.expr(s[2], ctx)};"]
        if kind == "assign":
            target, value = s[1], s[2]
            if target[0] == "name":
                if self.lookup_local(ctx, target[1]):
                    return [f"{self.safe(target[1])} = {self.expr(value, ctx)};"]
                return [f'{self.gobj(ctx)}[{self.js_string(target[1])}] = '
                        f'{self.expr(value, ctx)};']
            obj = self.expr(target[1], ctx)
            key = self.expr(target[2], ctx)
            val = self.expr(value, ctx)
            return [f"dset({obj}, {key}, {val});"]
        if kind == "if":
            return self.gen_if(s, ctx)
        if kind == "while":
            cond = self.expr(s[1], ctx)
            body = self.gen_stmts(s[2], ctx)
            lines = [f"while ({cond}) {{"]
            lines += ["  " + b for b in body]
            lines.append("}")
            return lines
        if kind == "for":
            return self.gen_for(s, ctx)
        if kind == "fn":
            child = self.ctx_by_node[id(s)]
            value = self.gen_fn_expr(child)
            if s[1]:
                if ctx.is_top:
                    return [f'{self.gobj(ctx)}[{self.js_string(s[1])}] = {value};']
                if s[1] in ctx.slots:
                    return [f"{self.safe(s[1])} = {value};"]
                return [f"let {self.safe(s[1])} = {value};"]
            return [f"{value};"]
        if kind == "return":
            value = "null" if s[1] is None else self.expr(s[1], ctx)
            return [f"return {value};"]
        if kind == "break":
            return ["break;"]
        if kind == "continue":
            return ["continue;"]
        if kind == "try":
            return self.gen_try(s, ctx)
        if kind == "import":
            return self.gen_import(s, ctx)
        raise SyntaxErr(f"جملة غير مدعومة في backend JS: {kind}")

    def gen_if(self, s, ctx):
        branches, else_body = s[1], s[2]
        if not branches:
            return []
        lines = []
        for i, (condition, body) in enumerate(branches):
            keyword = "if" if i == 0 else "} else if"
            lines.append(f"{keyword} ({self.expr(condition, ctx)}) {{")
            lines += ["  " + statement for statement in self.gen_stmts(body, ctx)]
        if else_body is not None:
            lines.append("} else {")
            lines += ["  " + statement for statement in self.gen_stmts(else_body, ctx)]
        lines.append("}")
        return lines

    def gen_for(self, s, ctx):
        var, iterable, body = s[1], s[2], s[3]
        it = self.tmp()
        idx = self.tmp()
        lines = [f"const {it} = diter({self.expr(iterable, ctx)});",
                 f"for (let {idx} = 0; {idx} < {it}.length; {idx}++) {{"]
        if ctx.is_top:
            lines.append(f'  {self.gobj(ctx)}[{self.js_string(var)}] = {it}[{idx}];')
        else:
            lines.append(f"  let {self.safe(var)} = {it}[{idx}];")
        lines += ["  " + b for b in self.gen_stmts(body, ctx)]
        lines.append("}")
        return lines

    def gen_try(self, s, ctx):
        body, var, handler = s[1], s[2], s[3]
        err = self.tmp()
        lines = ["try {"]
        lines += ["  " + b for b in self.gen_stmts(body, ctx)]
        lines.append(f"}} catch ({err}) {{")
        if ctx.is_top:
            lines.append(f'  {self.gobj(ctx)}[{self.js_string(var)}] = derrmap({err});')
        else:
            lines.append(f"  let {self.safe(var)} = derrmap({err});")
        lines += ["  " + b for b in self.gen_stmts(handler, ctx)]
        lines.append("}")
        return lines

    def gen_import(self, s, ctx):
        mod = self.by_path.get(s[1])
        if mod is None:
            raise SyntaxErr(f"وحدة مش معروفة: {s[1]}")
        lines = [f"const __m{mod.mod_id} = mod_init_{mod.mod_id}();"]
        for name in mod.exports:
            lines.append(f'{self.gobj(ctx)}[{self.js_string(name)}] = '
                         f'__m{mod.mod_id}[{self.js_string(name)}];')
        return lines

    def _assign_module(self, node, mod):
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


JS_RUNTIME = r"""
// ===== runtime مصغّر لـ Disarray (JavaScript) =====
function derr(type, message) {
  const e = new Error(message);
  e.dsType = type;
  e.type = type;
  e.message = message;
  return e;
}
function dthrow(type, message) { throw derr(type, message); }
function dtype(v) {
  if (v === null || v === undefined) return "null";
  if (typeof v === "boolean") return "bool";
  if (typeof v === "number") return Number.isInteger(v) ? "int" : "float";
  if (typeof v === "string") return "str";
  if (Array.isArray(v)) return "list";
  if (v instanceof Map) return "map";
  if (typeof v === "function") return "function";
  return "str";
}
function dstr(v) {
  if (v === null || v === undefined) return "null";
  if (typeof v === "boolean") return v ? "true" : "false";
  if (typeof v === "number") return String(v);
  if (typeof v === "string") return v;
  if (Array.isArray(v)) return "[" + v.map(drepr).join(", ") + "]";
  if (v instanceof Map) {
    const parts = [];
    for (const [k, val] of v) parts.push(drepr(k) + ": " + drepr(val));
    return "{" + parts.join(", ") + "}";
  }
  return String(v);
}
function drepr(v) {
  if (typeof v === "string") return "'" + v.replace(/\\/g, "\\\\").replace(/'/g, "\\'") + "'";
  return dstr(v);
}
function derrmap(e) {
  if (e instanceof Map) return e;
  const m = new Map();
  m.set("type", (e && (e.dsType || e.type)) || "RuntimeError");
  m.set("message", (e && e.message) ? String(e.message) : String(e));
  m.set("line", 0);
  return m;
}
function dprint(...args) {
  if (typeof console !== "undefined") console.log(args.map(dstr).join(" "));
}
function dlen(v) {
  if (typeof v === "string") return Array.from(v).length;
  if (Array.isArray(v)) return v.length;
  if (v instanceof Map) return v.size;
  dthrow("TypeError", "len() مش صالح");
}
function dtruthy(v) {
  if (v === null || v === undefined || v === false) return false;
  if (v === 0) return false;
  if (typeof v === "string") return v.length > 0;
  if (Array.isArray(v)) return v.length > 0;
  if (v instanceof Map) return v.size > 0;
  return true;
}
function d_eq(a, b) {
  if (typeof a === "number" && typeof b === "number") return a === b;
  if (Array.isArray(a) && Array.isArray(b)) {
    if (a.length !== b.length) return false;
    for (let i = 0; i < a.length; i++) if (!d_eq(a[i], b[i])) return false;
    return true;
  }
  if (a instanceof Map && b instanceof Map) {
    if (a.size !== b.size) return false;
    for (const [k, v] of a) {
      if (!b.has(k) || !d_eq(v, b.get(k))) return false;
    }
    return true;
  }
  return a === b;
}
function dnum(v, who) {
  if (typeof v !== "number" || Number.isNaN(v))
    dthrow("TypeError", (who || "العملية") + " محتاجة رقم");
  return v;
}
function dadd(a, b) {
  if (typeof a === "string" && typeof b === "string") return a + b;
  if (Array.isArray(a) && Array.isArray(b)) return a.concat(b);
  if (typeof a === "number" && typeof b === "number") return a + b;
  dthrow("TypeError", "لا يمكن جمع " + dtype(a) + " و " + dtype(b));
}
function dmul(a, b) {
  if (typeof a === "string" && typeof b === "number") return a.repeat(Math.max(0, b | 0));
  if (typeof a === "number" && typeof b === "string") return b.repeat(Math.max(0, a | 0));
  if (Array.isArray(a) && typeof b === "number") {
    const out = []; for (let i = 0; i < b; i++) out.push(a); return out;
  }
  if (typeof a === "number" && typeof b === "number") return a * b;
  dthrow("TypeError", "لا يمكن ضرب " + dtype(a) + " و " + dtype(b));
}
function ddiv(a, b) {
  dnum(a); dnum(b);
  if (b === 0) dthrow("RuntimeError", "قسمة على صفر");
  return a / b;
}
function dmod(a, b) {
  dnum(a); dnum(b);
  if (b === 0) dthrow("RuntimeError", "قسمة على صفر");
  return a % b;
}
function dget(obj, key) {
  if (Array.isArray(obj)) {
    let i = key; if (i < 0) i += obj.length;
    if (i < 0 || i >= obj.length) dthrow("IndexError", "فهرس خارج النطاق");
    return obj[i];
  }
  if (obj instanceof Map) {
    if (!obj.has(key)) dthrow("KeyError", "مفتاح مش موجود");
    return obj.get(key);
  }
  if (typeof obj === "string") {
    const chars = Array.from(obj);
    let i = key; if (i < 0) i += chars.length;
    if (i < 0 || i >= chars.length) dthrow("IndexError", "فهرس خارج النطاق");
    return chars[i];
  }
  dthrow("TypeError", "مش قابل للفهرسة");
}
function dset(obj, key, val) {
  if (Array.isArray(obj)) {
    let i = key; if (i < 0) i += obj.length;
    if (i < 0 || i >= obj.length) dthrow("IndexError", "فهرس خارج النطاق");
    obj[i] = val; return;
  }
  if (obj instanceof Map) { obj.set(key, val); return; }
  dthrow("TypeError", "مش قابل للكتابة بالفهرس");
}
function dslice(obj, start, end) {
  if (typeof obj === "string") return Array.from(obj).slice(start === null ? 0 : start, end === null ? undefined : end).join("");
  if (Array.isArray(obj)) return obj.slice(start === null ? 0 : start, end === null ? undefined : end);
  dthrow("TypeError", "مش قابل للتقطيع");
}
function dmap(pairs) {
  const m = new Map();
  for (const [k, v] of pairs) m.set(k, v);
  return m;
}
function diter(v) {
  if (Array.isArray(v)) return v.slice();
  if (v instanceof Map) return Array.from(v.keys());
  if (typeof v === "string") return Array.from(v);
  dthrow("TypeError", "مش قابل للتكرار");
}
function dcall(fn, args) {
  if (typeof fn !== "function") dthrow("TypeError", "القيمة دي مش دالة");
  return fn(...args);
}
function dint(v) {
  if (typeof v === "number") return Math.trunc(v);
  if (typeof v === "boolean") return v ? 1 : 0;
  if (typeof v === "string") {
    const n = parseInt(v.trim(), 10);
    if (Number.isNaN(n)) dthrow("ValueError", "مش رقم صحيح");
    return n;
  }
  dthrow("TypeError", "int() مش صالح");
}
function dfloat(v) {
  if (typeof v === "number") return v;
  if (typeof v === "string") {
    const n = parseFloat(v.trim());
    if (Number.isNaN(n)) dthrow("ValueError", "مش رقم عشري");
    return n;
  }
  dthrow("TypeError", "float() مش صالح");
}
function dbool(v) { return dtruthy(v); }
function drange(a, b, c) {
  let start = 0, stop, step = 1;
  if (arguments.length === 1) stop = a;
  else { start = a; stop = b; if (arguments.length === 3) step = c; }
  if (step === 0) dthrow("ValueError", "خطوة range ما ينفعش تكون صفر");
  const out = [];
  if (step > 0) for (let i = start; i < stop; i += step) out.push(i);
  else for (let i = start; i > stop; i += step) out.push(i);
  return out;
}
function dlist(v) {
  if (v === undefined) return [];
  if (Array.isArray(v)) return v.slice();
  if (typeof v === "string") return Array.from(v);
  if (v instanceof Map) return Array.from(v.keys());
  dthrow("TypeError", "list() مش صالح");
}
function dkeys(m) {
  if (!(m instanceof Map)) dthrow("TypeError", "keys() محتاج خريطة");
  return Array.from(m.keys());
}
function dvalues(m) {
  if (!(m instanceof Map)) dthrow("TypeError", "values() محتاج خريطة");
  return Array.from(m.values());
}
function ditems(m) {
  if (!(m instanceof Map)) dthrow("TypeError", "items() محتاج خريطة");
  const out = [];
  for (const [k, v] of m) out.push([k, v]);
  return out;
}
function dhas(m, k) {
  if (!(m instanceof Map)) dthrow("TypeError", "has() محتاج خريطة");
  return m.has(k);
}
function dget2(m, k, def) {
  if (!(m instanceof Map)) dthrow("TypeError", "get() محتاج خريطة");
  return m.has(k) ? m.get(k) : (def === undefined ? null : def);
}
function dset2(m, k, v) { if (!(m instanceof Map)) dthrow("TypeError", "set() محتاج خريطة"); m.set(k, v); return v; }
function dremove(m, k) {
  if (!(m instanceof Map)) dthrow("TypeError", "remove() محتاج خريطة");
  if (!m.has(k)) dthrow("ValueError", "مفتاح مش موجود");
  m.delete(k); return null;
}
function dappend(l, v) { if (!Array.isArray(l)) dthrow("TypeError", "append() محتاج قائمة"); l.push(v); return null; }
function dinsert(l, i, v) {
  if (!Array.isArray(l)) dthrow("TypeError", "insert() محتاج قائمة");
  if (i < 0) i += l.length;
  l.splice(Math.max(0, Math.min(i, l.length)), 0, v);
  return null;
}
function dpop(l, i) {
  if (!Array.isArray(l)) dthrow("TypeError", "pop() محتاج قائمة");
  if (!l.length) dthrow("IndexError", "pop على قائمة فاضية");
  let idx = i === undefined ? -1 : i;
  if (idx < 0) idx += l.length;
  if (idx < 0 || idx >= l.length) dthrow("IndexError", "فهرس خارج النطاق");
  return l.splice(idx, 1)[0];
}
function dupper(s) {
  if (typeof s !== "string") dthrow("TypeError", "upper() محتاج نص");
  return s.toUpperCase();
}
function dlower(s) {
  if (typeof s !== "string") dthrow("TypeError", "lower() محتاج نص");
  return s.toLowerCase();
}
function dtrim(s) {
  if (typeof s !== "string") dthrow("TypeError", "trim() محتاج نص");
  return s.trim();
}
function dreplace(s, a, b) {
  if (typeof s !== "string") dthrow("TypeError", "replace() محتاج نص");
  return s.split(a).join(b);
}
function dsplit(s, sep) {
  if (typeof s !== "string") dthrow("TypeError", "split() محتاج نص");
  if (sep === undefined) return s.split(/\s+/).filter(x => x.length);
  return s.split(sep);
}
function djoin(l, sep) {
  if (!Array.isArray(l)) dthrow("TypeError", "join() محتاج قائمة");
  for (const x of l) if (typeof x !== "string")
    dthrow("TypeError", "join() لقى عنصر مش نص");
  return l.join(sep);
}
function dcontains(a, b) {
  if (typeof a === "string") return a.includes(b);
  if (Array.isArray(a)) return a.some(x => d_eq(x, b));
  if (a instanceof Map) return a.has(b);
  dthrow("TypeError", "contains() مش صالح");
}
function dstarts(s, p) {
  if (typeof s !== "string") dthrow("TypeError", "starts() محتاج نص");
  return s.startsWith(p);
}
function dends(s, p) {
  if (typeof s !== "string") dthrow("TypeError", "ends() محتاج نص");
  return s.endsWith(p);
}
function dfind(s, p) {
  if (typeof s !== "string") dthrow("TypeError", "find() محتاج نص");
  return s.indexOf(p);
}
function drepeat(s, n) {
  if (typeof s !== "string") dthrow("TypeError", "repeat() محتاج نص");
  return s.repeat(Math.max(0, n | 0));
}
function dord(s) {
  if (typeof s !== "string" || Array.from(s).length !== 1) dthrow("ValueError", "ord() محتاج حرف واحد بس");
  return s.codePointAt(0);
}
function dchr(n) { return String.fromCodePoint(n); }
function dabs(v) { dnum(v); return Math.abs(v); }
function dmin(a, b) {
  if (arguments.length === 2 && typeof b === "number") return Math.min(a, b);
  const l = arguments.length === 2 ? b : a;
  if (!Array.isArray(l) || !l.length) dthrow("ValueError", "قائمة فاضية");
  return l.reduce((x, y) => (y < x ? y : x));
}
function dmax(a, b) {
  if (arguments.length === 2 && typeof b === "number") return Math.max(a, b);
  const l = arguments.length === 2 ? b : a;
  if (!Array.isArray(l) || !l.length) dthrow("ValueError", "قائمة فاضية");
  return l.reduce((x, y) => (y > x ? y : x));
}
function dsum(l) {
  if (!Array.isArray(l)) dthrow("TypeError", "sum() محتاج قائمة");
  return l.reduce((x, y) => x + dnum(y), 0);
}
function dsorted(l) {
  if (!Array.isArray(l)) dthrow("TypeError", "sorted() محتاج قائمة");
  return l.slice().sort((a, b) => (a < b ? -1 : (a > b ? 1 : 0)));
}
function dsqrt(v) { dnum(v); if (v < 0) dthrow("ValueError", "جذر سالب مش معرّف"); return Math.sqrt(v); }
function dfloor(v) { dnum(v); return Math.floor(v); }
function dceil(v) { dnum(v); return Math.ceil(v); }
function dpow(a, b) { dnum(a); dnum(b); return Math.pow(a, b); }
function dassert(c, msg) {
  if (!dtruthy(c)) dthrow("RuntimeError", "assert: " + (msg === undefined ? "فشل التحقق" : dstr(msg)));
  return true;
}
function dmap2(fn, l) {
  if (!Array.isArray(l)) dthrow("TypeError", "map() محتاج قائمة");
  return l.map(x => dcall(fn, [x]));
}
function dfilter(fn, l) {
  if (!Array.isArray(l)) dthrow("TypeError", "filter() محتاج قائمة");
  return l.filter(x => dtruthy(dcall(fn, [x])));
}
function dreduce(fn, l, init) {
  if (!Array.isArray(l)) dthrow("TypeError", "reduce() محتاج قائمة");
  let acc = init;
  for (const x of l) acc = dcall(fn, [acc, x]);
  return acc;
}
function djson_parse(s) {
  if (typeof s !== "string") dthrow("TypeError", "json_parse() محتاج نص");
  try { return json_to_ds(JSON.parse(s)); }
  catch (e) { dthrow("ValueError", "JSON غير صالح: " + e.message); }
}
function json_to_ds(v) {
  if (v === null) return null;
  if (typeof v === "number" || typeof v === "string" || typeof v === "boolean")
    return v;
  if (Array.isArray(v)) return v.map(json_to_ds);
  if (v && typeof v === "object") {
    const m = new Map();
    for (const k of Object.keys(v)) m.set(k, json_to_ds(v[k]));
    return m;
  }
  return v;
}
function ds_to_json(v) {
  if (v === null) return null;
  if (typeof v === "number" || typeof v === "string" || typeof v === "boolean")
    return v;
  if (Array.isArray(v)) return v.map(ds_to_json);
  if (v instanceof Map) {
    const o = {};
    for (const [k, val] of v) o[String(k)] = ds_to_json(val);
    return o;
  }
  return String(v);
}
function ds_json_str(v) {
  if (v === null || v === undefined) return "null";
  if (typeof v === "boolean") return v ? "true" : "false";
  if (typeof v === "number") return String(v);
  if (typeof v === "string") return JSON.stringify(v);
  if (Array.isArray(v)) return "[" + v.map(ds_json_str).join(", ") + "]";
  if (v instanceof Map) {
    const parts = [];
    for (const [k, val] of v) parts.push(JSON.stringify(String(k)) + ": " + ds_json_str(val));
    return "{" + parts.join(", ") + "}";
  }
  return "null";
}
function djson_stringify(v) {
  try { return ds_json_str(v); }
  catch (e) { dthrow("TypeError", "json_stringify: " + e.message); }
}
function dsfs() {
  if (typeof require === "undefined") return null;
  try { return require("fs"); } catch (e) { return null; }
}
function dfile_read(path) {
  const fs = dsfs();
  if (!fs) dthrow("IOError", "ملفات النظام مش متاحة هنا (متصفح؟)");
  try { return fs.readFileSync(path, "utf8"); }
  catch (e) { dthrow("IOError", "مش قادرين نقرا " + path); }
}
function dfile_write(path, content) {
  const fs = dsfs();
  if (!fs) dthrow("IOError", "ملفات النظام مش متاحة هنا (متصفح؟)");
  try { fs.writeFileSync(path, content); return content.length; }
  catch (e) { dthrow("IOError", "مش قادرين نكتب " + path); }
}
function dfile_append(path, content) {
  const fs = dsfs();
  if (!fs) dthrow("IOError", "ملفات النظام مش متاحة هنا (متصفح؟)");
  try { fs.appendFileSync(path, content); return content.length; }
  catch (e) { dthrow("IOError", "مش قادرين نضيف في " + path); }
}
function dfile_exists(path) {
  const fs = dsfs();
  if (!fs) dthrow("IOError", "ملفات النظام مش متاحة هنا (متصفح؟)");
  return fs.existsSync(path);
}
function dfile_list(path) {
  const fs = dsfs();
  if (!fs) dthrow("IOError", "ملفات النظام مش متاحة هنا (متصفح؟)");
  try { return fs.readdirSync(path).sort(); }
  catch (e) { dthrow("IOError", "مش قادرين نقرا المجلد " + path); }
}
function dnow() { return Date.now() / 1000; }
function dclock() { return (typeof process !== "undefined" ? process.hrtime.bigint() : 0n) / 1e9; }
function dsleep(n) {
  const ms = dnum(n) * 1000;
  if (typeof Atomics !== "undefined" && typeof SharedArrayBuffer !== "undefined") {
    Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
  }
  return null;
}
"""


def generate_js(modules, filename="<stdin>"):
    """يولّد ملف JS كامل (runtime + كود البرنامج)."""
    gen = JsGen()
    return gen.generate_modules(modules, filename)