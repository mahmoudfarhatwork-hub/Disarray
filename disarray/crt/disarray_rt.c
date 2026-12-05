/* disarray_rt.c — تنفيذ مكتبة التشغيل الأصلية لـ Disarray. */

#include "disarray_rt.h"

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

/* UTF-8 helpers: language string indexes count Unicode code points, not bytes. */
static size_t utf8_count(const char *s, size_t n) {
    size_t count = 0;
    for (size_t i = 0; i < n; i++) {
        if (((unsigned char)s[i] & 0xC0) != 0x80) count++;
    }
    return count;
}

static size_t utf8_offset(const char *s, size_t n, size_t index) {
    size_t count = 0;
    for (size_t i = 0; i < n; i++) {
        if (((unsigned char)s[i] & 0xC0) != 0x80) {
            if (count == index) return i;
            count++;
        }
    }
    return n;
}

/* ---------------- حالة عامة ---------------- */

typedef struct {
    const char *name;
    Value value;
} GEntry;

static GEntry *v_globals = NULL;
static size_t v_globals_len = 0, v_globals_cap = 0;

jmp_buf *v_target = NULL;
const char *v_err_kind = "RuntimeError";
char v_err_msg[1024] = {0};

void v_init(void) {
    v_target = NULL;
    v_err_kind = "RuntimeError";
    v_err_msg[0] = 0;
}

void *v_alloc(size_t n) {
    void *p = calloc(1, n ? n : 1);
    if (!p) {
        fprintf(stderr, "Disarray: نفد الذاكرة\n");
        exit(70);
    }
    return p;
}

void v_throw(const char *kind, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(v_err_msg, sizeof(v_err_msg), fmt, ap);
    va_end(ap);
    v_err_kind = kind;
    if (v_target) {
        jmp_buf *t = v_target;
        v_target = NULL;
        longjmp(*t, 1);
    }
    fprintf(stderr, "Disarray %s: %s\n", kind, v_err_msg);
    exit(70);
}

/* ---------------- القيم ---------------- */

Value v_null(void) { Value v; v.kind = VK_NULL; v.u.i = 0; return v; }
Value v_int(long long x) { Value v; v.kind = VK_INT; v.u.i = x; return v; }
Value v_float(double x) { Value v; v.kind = VK_FLOAT; v.u.f = x; return v; }
Value v_bool(int b) { Value v; v.kind = VK_BOOL; v.u.b = b ? 1 : 0; return v; }

Value v_strn(const char *s, size_t n) {
    Value v; v.kind = VK_STR;
    v.u.s.data = (char *)v_alloc(n + 1);
    memcpy(v.u.s.data, s, n);
    v.u.s.data[n] = 0;
    v.u.s.len = n;
    v.u.s.cap = n + 1;
    return v;
}

Value v_str(const char *s) { return v_strn(s, strlen(s)); }

Value v_list(void) {
    Value v; v.kind = VK_LIST;
    DList *l = (DList *)v_alloc(sizeof(DList));
    v.u.list = l;
    return v;
}

Value v_map(void) {
    Value v; v.kind = VK_MAP;
    DMap *m = (DMap *)v_alloc(sizeof(DMap));
    m->nbuckets = 16;
    m->buckets = (int *)v_alloc(sizeof(int) * m->nbuckets);
    for (size_t i = 0; i < m->nbuckets; i++) m->buckets[i] = -1;
    v.u.map = m;
    return v;
}

/* ---------------- هاش الخريطة ---------------- */

static size_t hash_bytes(const char *p, size_t n) {
    size_t h = 1469598103934665603ULL;   /* FNV-1a */
    for (size_t i = 0; i < n; i++) {
        h ^= (unsigned char)p[i];
        h *= 1099511628211ULL;
    }
    return h;
}

size_t v_hash(Value v) {
    switch (v.kind) {
        case VK_INT: {
            unsigned long long x = (unsigned long long)v.u.i;
            x ^= x >> 33; x *= 0xff51afd7ed558ccdULL;
            x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53ULL;
            x ^= x >> 33;
            return (size_t)x;
        }
        case VK_FLOAT: {
            double d = v.u.f;
            unsigned long long bits;
            memcpy(&bits, &d, sizeof bits);
            bits ^= bits >> 33; bits *= 0xff51afd7ed558ccdULL;
            bits ^= bits >> 33; bits *= 0xc4ceb9fe1a85ec53ULL;
            bits ^= bits >> 33;
            return (size_t)bits;
        }
        case VK_STR: return hash_bytes(v.u.s.data, v.u.s.len);
        case VK_BOOL: return v.u.b ? 1 : 0;
        case VK_NULL: return 0;
        default: {
            unsigned long long p = (unsigned long long)(uintptr_t)&v;
            p ^= p >> 33; p *= 0xff51afd7ed558ccdULL;
            p ^= p >> 33;
            return (size_t)p;
        }
    }
}

static void map_rehash(DMap *m) {
    size_t nb = m->nbuckets * 2 + 1;
    int *buckets = (int *)v_alloc(sizeof(int) * nb);
    for (size_t i = 0; i < nb; i++) buckets[i] = -1;
    for (size_t i = 0; i < m->len; i++) {
        size_t b = v_hash(m->keys[i]) % nb;
        m->next[i] = buckets[b];
        buckets[b] = (int)i;
    }
    m->buckets = buckets;
    m->nbuckets = nb;
}

Value v_closure(FnDef *def, Value **ups, size_t nups) {
    Value v; v.kind = VK_FN;
    v.u.clo.def = def;
    v.u.clo.nups = nups;
    v.u.clo.ups = NULL;
    if (nups) {
        v.u.clo.ups = (Value **)v_alloc(sizeof(Value *) * nups);
        memcpy(v.u.clo.ups, ups, sizeof(Value *) * nups);
    }
    return v;
}

/* ---------------- القوائم والخرائط ---------------- */

static void list_grow(DList *l, size_t need) {
    if (l->cap >= need) return;
    size_t cap = l->cap ? l->cap * 2 : 8;
    while (cap < need) cap *= 2;
    Value *items = (Value *)v_alloc(sizeof(Value) * cap);
    if (l->len) memcpy(items, l->items, sizeof(Value) * l->len);
    l->items = items;
    l->cap = cap;
}

void v_list_push(Value list, Value item) {
    DList *l = list.u.list;
    list_grow(l, l->len + 1);
    l->items[l->len++] = item;
}

static void map_grow(DMap *m, size_t need) {
    if (m->cap >= need) return;
    size_t cap = m->cap ? m->cap * 2 : 8;
    while (cap < need) cap *= 2;
    Value *keys = (Value *)v_alloc(sizeof(Value) * cap);
    Value *vals = (Value *)v_alloc(sizeof(Value) * cap);
    int *next = (int *)v_alloc(sizeof(int) * cap);
    if (m->len) {
        memcpy(keys, m->keys, sizeof(Value) * m->len);
        memcpy(vals, m->vals, sizeof(Value) * m->len);
        memcpy(next, m->next, sizeof(int) * m->len);
    }
    m->keys = keys;
    m->vals = vals;
    m->next = next;
    m->cap = cap;
}

int v_eq(Value a, Value b);

void v_map_set(Value map, Value key, Value val) {
    DMap *m = map.u.map;
    size_t b = v_hash(key) % m->nbuckets;
    for (int i = m->buckets[b]; i >= 0; i = m->next[i]) {
        if (v_eq(m->keys[i], key)) { m->vals[i] = val; return; }
    }
    map_grow(m, m->len + 1);
    b = v_hash(key) % m->nbuckets;
    m->keys[m->len] = key;
    m->vals[m->len] = val;
    m->next[m->len] = m->buckets[b];
    m->buckets[b] = (int)m->len;
    m->len++;
    if (m->len > m->nbuckets) map_rehash(m);
}

int v_contains(Value map, Value key) {
    DMap *m = map.u.map;
    size_t b = v_hash(key) % m->nbuckets;
    for (int i = m->buckets[b]; i >= 0; i = m->next[i]) {
        if (v_eq(m->keys[i], key)) return 1;
    }
    return 0;
}

static int map_find(DMap *m, Value key) {
    size_t b = v_hash(key) % m->nbuckets;
    for (int i = m->buckets[b]; i >= 0; i = m->next[i]) {
        if (v_eq(m->keys[i], key)) return i;
    }
    return -1;
}

size_t v_len(Value v) {
    switch (v.kind) {
        case VK_STR: return utf8_count(v.u.s.data, v.u.s.len);
        case VK_LIST: return v.u.list->len;
        case VK_MAP: return v.u.map->len;
        default:
            v_throw("TypeError", "len() مش صالح لنوع ده");
            return 0;
    }
}

/* ---------------- المقارنة والحساب ---------------- */

int v_isnum(Value v) { return v.kind == VK_INT || v.kind == VK_FLOAT; }

int v_truthy(Value v) {
    switch (v.kind) {
        case VK_NULL: return 0;
        case VK_BOOL: return v.u.b;
        case VK_INT: return v.u.i != 0;
        case VK_FLOAT: return v.u.f != 0.0;
        case VK_STR: return v.u.s.len > 0;
        case VK_LIST: return v.u.list->len > 0;
        case VK_MAP: return v.u.map->len > 0;
        default: return 1;
    }
}

static double num_of(Value v) { return v.kind == VK_INT ? (double)v.u.i : v.u.f; }

int v_eq(Value a, Value b) {
    if (v_isnum(a) && v_isnum(b)) {
        if (a.kind == VK_INT && b.kind == VK_INT) return a.u.i == b.u.i;
        return num_of(a) == num_of(b);
    }
    if (a.kind != b.kind) return 0;
    switch (a.kind) {
        case VK_NULL: return 1;
        case VK_BOOL: return a.u.b == b.u.b;
        case VK_STR:
            return a.u.s.len == b.u.s.len &&
                   memcmp(a.u.s.data, b.u.s.data, a.u.s.len) == 0;
        case VK_LIST: {
            DList *x = a.u.list, *y = b.u.list;
            if (x->len != y->len) return 0;
            for (size_t i = 0; i < x->len; i++)
                if (!v_eq(x->items[i], y->items[i])) return 0;
            return 1;
        }
        case VK_MAP: {
            DMap *x = a.u.map, *y = b.u.map;
            if (x->len != y->len) return 0;
            for (size_t i = 0; i < x->len; i++) {
                int idx = map_find(y, x->keys[i]);
                if (idx < 0 || !v_eq(x->vals[i], y->vals[idx])) return 0;
            }
            return 1;
        }
        default: return 0;
    }
}

static void need_numbers(Value a, Value b, const char *op) {
    if (!v_isnum(a) || !v_isnum(b))
        v_throw("TypeError", "العملية %s محتاجة رقمين", op);
}

Value v_add(Value a, Value b) {
    if (a.kind == VK_STR && b.kind == VK_STR) {
        size_t n = a.u.s.len + b.u.s.len;
        char *buf = (char *)v_alloc(n + 1);
        memcpy(buf, a.u.s.data, a.u.s.len);
        memcpy(buf + a.u.s.len, b.u.s.data, b.u.s.len);
        buf[n] = 0;
        Value v; v.kind = VK_STR; v.u.s.data = buf; v.u.s.len = n; v.u.s.cap = n + 1;
        return v;
    }
    if (a.kind == VK_LIST && b.kind == VK_LIST) {
        Value out = v_list();
        for (size_t i = 0; i < a.u.list->len; i++) v_list_push(out, a.u.list->items[i]);
        for (size_t i = 0; i < b.u.list->len; i++) v_list_push(out, b.u.list->items[i]);
        return out;
    }
    need_numbers(a, b, "+");
    if (a.kind == VK_INT && b.kind == VK_INT) return v_int(a.u.i + b.u.i);
    return v_float(num_of(a) + num_of(b));
}

Value v_sub(Value a, Value b) {
    need_numbers(a, b, "-");
    if (a.kind == VK_INT && b.kind == VK_INT) return v_int(a.u.i - b.u.i);
    return v_float(num_of(a) - num_of(b));
}

Value v_mul(Value a, Value b) {
    if (a.kind == VK_STR && b.kind == VK_INT) {
        size_t n = a.u.s.len * (size_t)b.u.i;
        char *buf = (char *)v_alloc(n + 1);
        for (long long i = 0; i < b.u.i; i++)
            memcpy(buf + i * a.u.s.len, a.u.s.data, a.u.s.len);
        buf[n] = 0;
        Value v; v.kind = VK_STR; v.u.s.data = buf; v.u.s.len = n; v.u.s.cap = n + 1;
        return v;
    }
    if (a.kind == VK_INT && b.kind == VK_STR) return v_mul(b, a);
    need_numbers(a, b, "*");
    if (a.kind == VK_INT && b.kind == VK_INT) return v_int(a.u.i * b.u.i);
    return v_float(num_of(a) * num_of(b));
}

Value v_div(Value a, Value b) {
    need_numbers(a, b, "/");
    double y = num_of(b);
    if (y == 0.0) v_throw("RuntimeError", "قسمة على صفر");
    return v_float(num_of(a) / y);
}

Value v_mod(Value a, Value b) {
    need_numbers(a, b, "%");
    if (a.kind == VK_INT && b.kind == VK_INT) {
        if (b.u.i == 0) v_throw("RuntimeError", "قسمة على صفر");
        return v_int(a.u.i % b.u.i);
    }
    double y = num_of(b);
    if (y == 0.0) v_throw("RuntimeError", "قسمة على صفر");
    return v_float(fmod(num_of(a), y));
}

Value v_pow(Value a, Value b) {
    need_numbers(a, b, "**");
    if (a.kind == VK_INT && b.kind == VK_INT && b.u.i >= 0) {
        long long r = 1;
        for (long long i = 0; i < b.u.i; i++) r *= a.u.i;
        return v_int(r);
    }
    return v_float(pow(num_of(a), num_of(b)));
}

int v_lt(Value a, Value b) {
    if (v_isnum(a) && v_isnum(b)) {
        if (a.kind == VK_INT && b.kind == VK_INT) return a.u.i < b.u.i;
        return num_of(a) < num_of(b);
    }
    if (a.kind == VK_STR && b.kind == VK_STR) {
        size_t n = a.u.s.len < b.u.s.len ? a.u.s.len : b.u.s.len;
        int c = memcmp(a.u.s.data, b.u.s.data, n);
        if (c != 0) return c < 0;
        return a.u.s.len < b.u.s.len;
    }
    v_throw("TypeError", "مقارنة غير مدعومة");
    return 0;
}

int v_le(Value a, Value b) { return v_lt(a, b) || v_eq(a, b); }
int v_gt(Value a, Value g) { return v_lt(g, a); }
int v_ge(Value a, Value g) { return v_le(g, a); }

/* ---------------- الفهرسة ---------------- */

Value v_getidx(Value obj, Value key) {
    if (obj.kind == VK_LIST) {
        if (key.kind != VK_INT) v_throw("TypeError", "فهرس القايمة لازم يكون int");
        long long i = key.u.i;
        if (i < 0) i += (long long)obj.u.list->len;
        if (i < 0 || (size_t)i >= obj.u.list->len)
            v_throw("IndexError", "فهرس خارج النطاق: %lld", key.u.i);
        return obj.u.list->items[i];
    }
    if (obj.kind == VK_STR) {
        if (key.kind != VK_INT) v_throw("TypeError", "فهرس النص لازم يكون int");
        size_t char_count = utf8_count(obj.u.s.data, obj.u.s.len);
        long long i = key.u.i;
        if (i < 0) i += (long long)char_count;
        if (i < 0 || (size_t)i >= char_count)
            v_throw("IndexError", "فهرس خارج النطاق: %lld", key.u.i);
        size_t begin = utf8_offset(obj.u.s.data, obj.u.s.len, (size_t)i);
        size_t end = utf8_offset(obj.u.s.data, obj.u.s.len, (size_t)i + 1);
        return v_strn(obj.u.s.data + begin, end - begin);
    }
    if (obj.kind == VK_MAP) {
        DMap *m = obj.u.map;
        int idx = map_find(m, key);
        if (idx >= 0) return m->vals[idx];
        v_throw("KeyError", "مفتاح مش موجود");
    }
    v_throw("TypeError", "مش قابل للفهرسة");
    return v_null();
}

Value v_slice(Value obj, Value start, Value end) {
    if (obj.kind != VK_STR && obj.kind != VK_LIST)
        v_throw("TypeError", "مش قابل للتقطيع");
    long long n = (long long)(obj.kind == VK_STR
        ? utf8_count(obj.u.s.data, obj.u.s.len) : obj.u.list->len);
    long long s = 0, e = n;
    if (start.kind == VK_INT) { s = start.u.i; if (s < 0) s += n; }
    if (end.kind == VK_INT) { e = end.u.i; if (e < 0) e += n; }
    if (s < 0) s = 0;
    if (s > n) s = n;
    if (e < 0) e = 0;
    if (e > n) e = n;
    if (e < s) e = s;
    if (obj.kind == VK_STR) {
        size_t byte_start = utf8_offset(obj.u.s.data, obj.u.s.len, (size_t)s);
        size_t byte_end = utf8_offset(obj.u.s.data, obj.u.s.len, (size_t)e);
        return v_strn(obj.u.s.data + byte_start, byte_end - byte_start);
    }
    Value out = v_list();
    for (long long i = s; i < e; i++) v_list_push(out, obj.u.list->items[i]);
    return out;
}

void v_setidx(Value obj, Value key, Value val) {
    if (obj.kind == VK_LIST) {
        if (key.kind != VK_INT) v_throw("TypeError", "فهرس القايمة لازم يكون int");
        long long i = key.u.i;
        if (i < 0) i += (long long)obj.u.list->len;
        if (i < 0 || (size_t)i >= obj.u.list->len)
            v_throw("IndexError", "فهرس خارج النطاق: %lld", key.u.i);
        obj.u.list->items[i] = val;
        return;
    }
    if (obj.kind == VK_MAP) { v_map_set(obj, key, val); return; }
    v_throw("TypeError", "مش قابل للكتابة بالفهرس");
}

/* ---------------- تمثيل وطباعة ---------------- */

void buf_add(Buf *b, const char *s, size_t n) {
    if (b->len + n + 1 > b->cap) {
        size_t cap = b->cap ? b->cap * 2 : 64;
        while (cap < b->len + n + 1) cap *= 2;
        char *nb = (char *)v_alloc(cap);
        if (b->buf) memcpy(nb, b->buf, b->len);
        b->buf = nb; b->cap = cap;
    }
    memcpy(b->buf + b->len, s, n);
    b->len += n;
    b->buf[b->len] = 0;
}

void buf_str(Buf *b, const char *s) { buf_add(b, s, strlen(s)); }

static void repr_into(Buf *b, Value v, int top);

static void repr_str(Buf *b, Value v) {
    buf_str(b, "'");
    for (size_t i = 0; i < v.u.s.len; i++) {
        char c = v.u.s.data[i];
        if (c == '\'' || c == '\\') { buf_add(b, "\\", 1); buf_add(b, &c, 1); }
        else if (c == '\n') buf_str(b, "\\n");
        else if (c == '\t') buf_str(b, "\\t");
        else buf_add(b, &c, 1);
    }
    buf_str(b, "'");
}

/* تنسيق الأعداد العشرية زي Python: أقصر تمثيل يرجع نفس القيمة */
static void fmt_float(double d, char *buf, size_t n) {
    for (int prec = 1; prec <= 17; prec++) {
        snprintf(buf, n, "%.*g", prec, d);
        if (strtod(buf, NULL) == d) break;
    }
    if (!strchr(buf, '.') && !strchr(buf, 'e') && !strchr(buf, 'E') &&
        !strchr(buf, 'n') && !strchr(buf, 'i')) {
        size_t len = strlen(buf);
        if (len + 3 < n) { buf[len] = '.'; buf[len + 1] = '0'; buf[len + 2] = 0; }
    }
}

static void repr_into(Buf *b, Value v, int top) {
    char tmp[64];
    switch (v.kind) {
        case VK_NULL: buf_str(b, "null"); break;
        case VK_BOOL: buf_str(b, v.u.b ? "true" : "false"); break;
        case VK_INT: snprintf(tmp, sizeof tmp, "%lld", v.u.i); buf_str(b, tmp); break;
        case VK_FLOAT: fmt_float(v.u.f, tmp, sizeof tmp); buf_str(b, tmp); break;
        case VK_STR:
            if (top) buf_add(b, v.u.s.data, v.u.s.len);
            else repr_str(b, v);
            break;
        case VK_LIST: {
            DList *l = v.u.list;
            buf_str(b, "[");
            for (size_t i = 0; i < l->len; i++) {
                if (i) buf_str(b, ", ");
                repr_into(b, l->items[i], 0);
            }
            buf_str(b, "]");
            break;
        }
        case VK_MAP: {
            DMap *m = v.u.map;
            buf_str(b, "{");
            for (size_t i = 0; i < m->len; i++) {
                if (i) buf_str(b, ", ");
                repr_into(b, m->keys[i], 0);
                buf_str(b, ": ");
                repr_into(b, m->vals[i], 0);
            }
            buf_str(b, "}");
            break;
        }
        case VK_FN: buf_str(b, "<fn>"); break;
    }
}

char *v_repr(Value v) {
    Buf b; b.buf = NULL; b.len = 0; b.cap = 0;
    repr_into(&b, v, 1);
    if (!b.buf) { b.buf = (char *)v_alloc(1); b.buf[0] = 0; }
    return b.buf;
}

void v_print(Value v) {
    char *s = v_repr(v);
    fputs(s, stdout);
}

/* ---------------- المتغيرات العامة ---------------- */

void v_define_global(const char *name, Value v) {
    for (size_t i = 0; i < v_globals_len; i++) {
        if (strcmp(v_globals[i].name, name) == 0) {
            v_globals[i].value = v;
            return;
        }
    }
    if (v_globals_len >= v_globals_cap) {
        size_t cap = v_globals_cap ? v_globals_cap * 2 : 32;
        GEntry *ng = (GEntry *)v_alloc(sizeof(GEntry) * cap);
        if (v_globals_len) memcpy(ng, v_globals, sizeof(GEntry) * v_globals_len);
        v_globals = ng; v_globals_cap = cap;
    }
    v_globals[v_globals_len].name = name;
    v_globals[v_globals_len].value = v;
    v_globals_len++;
}

Value v_get_global(const char *name) {
    for (size_t i = 0; i < v_globals_len; i++)
        if (strcmp(v_globals[i].name, name) == 0) return v_globals[i].value;
    v_throw("NameError", "المتغير '%s' مش معرّف", name);
    return v_null();
}

void v_set_global(const char *name, Value v) {
    for (size_t i = 0; i < v_globals_len; i++)
        if (strcmp(v_globals[i].name, name) == 0) { v_globals[i].value = v; return; }
    v_throw("NameError", "المتغير '%s' مش معرّف", name);
}

Value *v_global_ref(const char *name) {
    for (size_t i = 0; i < v_globals_len; i++)
        if (strcmp(v_globals[i].name, name) == 0) return &v_globals[i].value;
    v_throw("NameError", "المتغير '%s' مش معرّف", name);
    return NULL;
}

/* ---------------- الدوال ---------------- */

Value v_call(Value fn, int argc, Value *argv) {
    if (fn.kind != VK_FN) v_throw("TypeError", "القيمة دي مش دالة");
    FnDef *def = fn.u.clo.def;
    if (argc != def->nparams)
        v_throw("TypeError", "دالة '%s' بتاخد %d وسائط والمُمرَّر %d",
                def->name, def->nparams, argc);
    return def->fn(argc, argv, fn.u.clo.ups);
}

/* ---------------- أدوات مساعدة للمولّد ---------------- */

Value v_iterable(Value v) {
    if (v.kind == VK_LIST) return v;
    if (v.kind == VK_MAP) {
        Value out = v_list();
        DMap *m = v.u.map;
        for (size_t i = 0; i < m->len; i++) v_list_push(out, m->keys[i]);
        return out;
    }
    if (v.kind == VK_STR) {
        Value out = v_list();
        for (size_t i = 0; i < v.u.s.len; i++) {
            Value c2; c2.kind = VK_STR; c2.u.s.len = 1;
            c2.u.s.data = (char *)v_alloc(2);
            c2.u.s.data[0] = v.u.s.data[i];
            c2.u.s.data[1] = 0;
            v_list_push(out, c2);
        }
        return out;
    }
    v_throw("TypeError", "مش قابل للتكرار");
    return v_null();
}

Value v_error_value(void) {
    Value m = v_map();
    v_map_set(m, v_str("type"), v_str(v_err_kind ? v_err_kind : "RuntimeError"));
    v_map_set(m, v_str("message"), v_str(v_err_msg));
    v_map_set(m, v_str("line"), v_int(0));
    return m;
}

/* جمع نصوص في المكان (زي تحسين CPython لـ s = s + x) */
void v_concat_inplace(Value *dst, Value src) {
    if (dst->kind != VK_STR || src.kind != VK_STR) {
        *dst = v_add(*dst, src);
        return;
    }
    size_t need = dst->u.s.len + src.u.s.len + 1;
    if (dst->u.s.cap < need) {
        size_t cap = dst->u.s.cap ? dst->u.s.cap * 2 : 32;
        while (cap < need) cap *= 2;
        char *nb = (char *)v_alloc(cap);
        memcpy(nb, dst->u.s.data, dst->u.s.len);
        dst->u.s.data = nb;
        dst->u.s.cap = cap;
    }
    memcpy(dst->u.s.data + dst->u.s.len, src.u.s.data, src.u.s.len);
    dst->u.s.len += src.u.s.len;
    dst->u.s.data[dst->u.s.len] = 0;
}