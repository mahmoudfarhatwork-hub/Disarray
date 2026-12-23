/* disarray_rt_builtins.c — الدوال الأصلية (builtins) في الـ backend الأصلي.
 *
 * ترتيب الجدول لازم يطابق ترتيب BUILTIN_ORDER في disarray/cbackend.py
 * (فيه اختبار بيتأكد من التطابق).
 */

#include "disarray_rt.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

static Value bi_print(int argc, Value *argv) {
    for (int i = 0; i < argc; i++) {
        if (i) fputc(' ', stdout);
        char *s = v_repr(argv[i]);
        fputs(s, stdout);
    }
    fputc('\n', stdout);
    return v_null();
}

static Value bi_len(int argc, Value *argv) {
    (void)argc;
    return v_int((long long)v_len(argv[0]));
}

static const char *type_name(Value v) {
    switch (v.kind) {
        case VK_NULL: return "null";
        case VK_INT: return "int";
        case VK_FLOAT: return "float";
        case VK_BOOL: return "bool";
        case VK_STR: return "str";
        case VK_LIST: return "list";
        case VK_MAP: return "map";
        default: return "function";
    }
}

static Value bi_type(int argc, Value *argv) {
    (void)argc;
    return v_str(type_name(argv[0]));
}

static Value bi_str(int argc, Value *argv) {
    (void)argc;
    return v_str(v_repr(argv[0]));
}

static Value bi_int(int argc, Value *argv) {
    (void)argc;
    Value v = argv[0];
    if (v.kind == VK_BOOL) return v_int(v.u.b);
    if (v.kind == VK_INT) return v;
    if (v.kind == VK_FLOAT) return v_int((long long)v.u.f);
    if (v.kind == VK_STR) {
        char *end = NULL;
        double d = strtod(v.u.s.data, &end);
        if (end == v.u.s.data) v_throw("ValueError", "مش رقم صحيح");
        return v_int((long long)d);
    }
    v_throw("TypeError", "int() مش صالح");
    return v_null();
}

static Value bi_float(int argc, Value *argv) {
    (void)argc;
    Value v = argv[0];
    if (v.kind == VK_FLOAT) return v;
    if (v.kind == VK_INT) return v_float((double)v.u.i);
    if (v.kind == VK_STR) {
        char *end = NULL;
        double d = strtod(v.u.s.data, &end);
        if (end == v.u.s.data) v_throw("ValueError", "مش رقم عشري");
        return v_float(d);
    }
    v_throw("TypeError", "float() مش صالح");
    return v_null();
}

static Value bi_bool(int argc, Value *argv) {
    (void)argc;
    return v_bool(v_truthy(argv[0]));
}

static Value bi_range(int argc, Value *argv) {
    long long start = 0, stop = 0, step = 1;
    if (argc == 1) stop = argv[0].u.i;
    else if (argc == 2) { start = argv[0].u.i; stop = argv[1].u.i; }
    else { start = argv[0].u.i; stop = argv[1].u.i; step = argv[2].u.i; }
    if (step == 0) v_throw("ValueError", "خطوة range ما ينفعش تكون صفر");
    Value out = v_list();
    for (long long i = start; (step > 0 ? i < stop : i > stop); i += step)
        v_list_push(out, v_int(i));
    return out;
}

static Value bi_list(int argc, Value *argv) {
    if (argc == 0) return v_list();
    Value out = v_list();
    if (argv[0].kind == VK_LIST)
        for (size_t i = 0; i < argv[0].u.list->len; i++)
            v_list_push(out, argv[0].u.list->items[i]);
    else if (argv[0].kind == VK_STR)
        for (size_t i = 0; i < argv[0].u.s.len; i++) {
            Value c; c.kind = VK_STR; c.u.s.len = 1;
            c.u.s.data = (char *)v_alloc(2);
            c.u.s.data[0] = argv[0].u.s.data[i];
            c.u.s.data[1] = 0;
            v_list_push(out, c);
        }
    else v_throw("TypeError", "list() مش صالح");
    return out;
}

static Value bi_keys(int argc, Value *argv) {
    (void)argc;
    Value out = v_list();
    if (argv[0].kind != VK_MAP) v_throw("TypeError", "keys() محتاج خريطة");
    for (size_t i = 0; i < argv[0].u.map->len; i++)
        v_list_push(out, argv[0].u.map->keys[i]);
    return out;
}

static Value bi_values(int argc, Value *argv) {
    (void)argc;
    Value out = v_list();
    if (argv[0].kind != VK_MAP) v_throw("TypeError", "values() محتاج خريطة");
    for (size_t i = 0; i < argv[0].u.map->len; i++)
        v_list_push(out, argv[0].u.map->vals[i]);
    return out;
}

static Value bi_items(int argc, Value *argv) {
    (void)argc;
    Value out = v_list();
    if (argv[0].kind != VK_MAP) v_throw("TypeError", "items() محتاج خريطة");
    for (size_t i = 0; i < argv[0].u.map->len; i++) {
        Value pair = v_list();
        v_list_push(pair, argv[0].u.map->keys[i]);
        v_list_push(pair, argv[0].u.map->vals[i]);
        v_list_push(out, pair);
    }
    return out;
}

static Value bi_has(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_MAP) v_throw("TypeError", "has() محتاج خريطة");
    for (size_t i = 0; i < argv[0].u.map->len; i++)
        if (v_eq(argv[0].u.map->keys[i], argv[1])) return v_bool(1);
    return v_bool(0);
}

static Value bi_get(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_MAP) v_throw("TypeError", "get() محتاج خريطة");
    for (size_t i = 0; i < argv[0].u.map->len; i++)
        if (v_eq(argv[0].u.map->keys[i], argv[1])) return argv[0].u.map->vals[i];
    if (argc > 2) return argv[2];
    return v_null();
}

static Value bi_set(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_MAP) v_throw("TypeError", "set() محتاج خريطة");
    v_map_set(argv[0], argv[1], argv[2]);
    return argv[2];
}

static Value bi_remove(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_MAP) v_throw("TypeError", "remove() محتاج خريطة");
    for (size_t i = 0; i < argv[0].u.map->len; i++) {
        if (v_eq(argv[0].u.map->keys[i], argv[1])) {
            for (size_t j = i + 1; j < argv[0].u.map->len; j++) {
                argv[0].u.map->keys[j - 1] = argv[0].u.map->keys[j];
                argv[0].u.map->vals[j - 1] = argv[0].u.map->vals[j];
            }
            argv[0].u.map->len--;
            return v_null();
        }
    }
    v_throw("ValueError", "مفتاح مش موجود");
    return v_null();
}

static Value bi_append(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_LIST) v_throw("TypeError", "append() محتاج قائمة");
    v_list_push(argv[0], argv[1]);
    return v_null();
}

static Value bi_insert(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_LIST) v_throw("TypeError", "insert() محتاج قائمة");
    long long idx = argv[1].u.i;
    size_t len = argv[0].u.list->len;
    if (idx < 0) idx += (long long)len;
    if (idx < 0) idx = 0;
    if ((size_t)idx > len) idx = (long long)len;
    v_list_push(argv[0], v_null());
    for (size_t i = len; i > (size_t)idx; i--)
        argv[0].u.list->items[i] = argv[0].u.list->items[i - 1];
    argv[0].u.list->items[idx] = argv[2];
    return v_null();
}

static Value bi_pop(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_LIST) v_throw("TypeError", "pop() محتاج قائمة");
    size_t len = argv[0].u.list->len;
    if (len == 0) v_throw("IndexError", "pop على قائمة فاضية");
    long long idx = argc > 1 ? argv[1].u.i : -1;
    if (idx < 0) idx += (long long)len;
    if (idx < 0 || (size_t)idx >= len) v_throw("IndexError", "فهرس خارج النطاق");
    Value out = argv[0].u.list->items[idx];
    for (size_t i = (size_t)idx; i + 1 < len; i++)
        argv[0].u.list->items[i] = argv[0].u.list->items[i + 1];
    argv[0].u.list->len--;
    return out;
}

/* ---------- نصوص ---------- */

static Value bi_upper(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR) v_throw("TypeError", "upper() محتاج نص");
    Value out = v_strn(argv[0].u.s.data, argv[0].u.s.len);
    for (size_t i = 0; i < out.u.s.len; i++) {
        char c = out.u.s.data[i];
        if (c >= 'a' && c <= 'z') out.u.s.data[i] = (char)(c - 32);
    }
    return out;
}

static Value bi_lower(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR) v_throw("TypeError", "lower() محتاج نص");
    Value out = v_strn(argv[0].u.s.data, argv[0].u.s.len);
    for (size_t i = 0; i < out.u.s.len; i++) {
        char c = out.u.s.data[i];
        if (c >= 'A' && c <= 'Z') out.u.s.data[i] = (char)(c + 32);
    }
    return out;
}

static Value bi_trim(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR) v_throw("TypeError", "trim() محتاج نص");
    size_t a = 0, b = argv[0].u.s.len;
    while (a < b && (argv[0].u.s.data[a] == ' ' || argv[0].u.s.data[a] == '\t' ||
                     argv[0].u.s.data[a] == '\n' || argv[0].u.s.data[a] == '\r')) a++;
    while (b > a && (argv[0].u.s.data[b - 1] == ' ' || argv[0].u.s.data[b - 1] == '\t' ||
                     argv[0].u.s.data[b - 1] == '\n' || argv[0].u.s.data[b - 1] == '\r')) b--;
    return v_strn(argv[0].u.s.data + a, b - a);
}

static Value bi_replace(int argc, Value *argv) {
    if (argv[0].kind != VK_STR || argv[1].kind != VK_STR || argv[2].kind != VK_STR)
        v_throw("TypeError", "replace() محتاج نصوص");
    size_t nl = argv[1].u.s.len;
    if (nl == 0) return v_strn(argv[0].u.s.data, argv[0].u.s.len);
    size_t cap = argv[0].u.s.len * 2 + 64;
    char *out = (char *)v_alloc(cap);
    size_t olen = 0;
    for (size_t i = 0; i < argv[0].u.s.len;) {
        if (i + nl <= argv[0].u.s.len &&
            memcmp(argv[0].u.s.data + i, argv[1].u.s.data, nl) == 0) {
            size_t rl = argv[2].u.s.len;
            while (olen + rl + 1 > cap) {
                cap = cap * 2 + 64;
                char *nb = (char *)v_alloc(cap);
                memcpy(nb, out, olen);
                out = nb;
            }
            memcpy(out + olen, argv[2].u.s.data, rl);
            olen += rl;
            i += nl;
        } else {
            if (olen + 2 > cap) {
                cap = cap * 2 + 64;
                char *nb = (char *)v_alloc(cap);
                memcpy(nb, out, olen);
                out = nb;
            }
            out[olen++] = argv[0].u.s.data[i++];
        }
    }
    out[olen] = 0;
    Value v; v.kind = VK_STR; v.u.s.data = out; v.u.s.len = olen;
    return v;
}

static Value bi_split(int argc, Value *argv) {
    if (argv[0].kind != VK_STR) v_throw("TypeError", "split() محتاج نص");
    const char *sep = argc > 1 ? argv[1].u.s.data : NULL;
    size_t seplen = argc > 1 ? argv[1].u.s.len : 0;
    Value out = v_list();
    if (!sep || seplen == 0) {
        size_t i = 0;
        while (i < argv[0].u.s.len) {
            while (i < argv[0].u.s.len && argv[0].u.s.data[i] == ' ') i++;
            size_t start = i;
            while (i < argv[0].u.s.len && argv[0].u.s.data[i] != ' ') i++;
            if (i > start) v_list_push(out, v_strn(argv[0].u.s.data + start, i - start));
        }
        return out;
    }
    size_t start = 0;
    for (size_t i = 0; i + seplen <= argv[0].u.s.len;) {
        if (memcmp(argv[0].u.s.data + i, sep, seplen) == 0) {
            v_list_push(out, v_strn(argv[0].u.s.data + start, i - start));
            i += seplen;
            start = i;
        } else i++;
    }
    v_list_push(out, v_strn(argv[0].u.s.data + start, argv[0].u.s.len - start));
    return out;
}

static Value bi_join(int argc, Value *argv) {
    if (argv[0].kind != VK_LIST || argv[1].kind != VK_STR)
        v_throw("TypeError", "join() محتاج قائمة ونص");
    size_t total = 0;
    for (size_t i = 0; i < argv[0].u.list->len; i++) {
        if (argv[0].u.list->items[i].kind != VK_STR)
            v_throw("TypeError", "join() لقى عنصر مش نص");
        total += argv[0].u.list->items[i].u.s.len + argv[1].u.s.len;
    }
    char *buf = (char *)v_alloc(total + 1);
    size_t o = 0;
    for (size_t i = 0; i < argv[0].u.list->len; i++) {
        if (i) { memcpy(buf + o, argv[1].u.s.data, argv[1].u.s.len); o += argv[1].u.s.len; }
        memcpy(buf + o, argv[0].u.list->items[i].u.s.data, argv[0].u.list->items[i].u.s.len);
        o += argv[0].u.list->items[i].u.s.len;
    }
    buf[o] = 0;
    Value v; v.kind = VK_STR; v.u.s.data = buf; v.u.s.len = o;
    return v;
}

static Value bi_contains(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind == VK_STR && argv[1].kind == VK_STR) {
        size_t n = argv[0].u.s.len, m = argv[1].u.s.len;
        if (m <= n)
            for (size_t i = 0; i + m <= n; i++)
                if (memcmp(argv[0].u.s.data + i, argv[1].u.s.data, m) == 0) return v_bool(1);
        return v_bool(0);
    }
    if (argv[0].kind == VK_LIST) {
        for (size_t i = 0; i < argv[0].u.list->len; i++)
            if (v_eq(argv[0].u.list->items[i], argv[1])) return v_bool(1);
        return v_bool(0);
    }
    if (argv[0].kind == VK_MAP) return bi_has(argc, argv);
    v_throw("TypeError", "contains() مش صالح");
    return v_null();
}

static Value bi_starts(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR || argv[1].kind != VK_STR)
        v_throw("TypeError", "starts() محتاج نصوص");
    size_t m = argv[1].u.s.len;
    if (m > argv[0].u.s.len) return v_bool(0);
    return v_bool(memcmp(argv[0].u.s.data, argv[1].u.s.data, m) == 0);
}

static Value bi_ends(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR || argv[1].kind != VK_STR)
        v_throw("TypeError", "ends() محتاج نصوص");
    size_t m = argv[1].u.s.len;
    if (m > argv[0].u.s.len) return v_bool(0);
    return v_bool(memcmp(argv[0].u.s.data + argv[0].u.s.len - m, argv[1].u.s.data, m) == 0);
}

static Value bi_find(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR || argv[1].kind != VK_STR)
        v_throw("TypeError", "find() محتاج نصوص");
    size_t n = argv[0].u.s.len, m = argv[1].u.s.len;
    for (size_t i = 0; i + m <= n; i++)
        if (memcmp(argv[0].u.s.data + i, argv[1].u.s.data, m) == 0) return v_int((long long)i);
    return v_int(-1);
}

static Value bi_repeat(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR) v_throw("TypeError", "repeat() محتاج نص");
    long long times = argv[1].u.i;
    size_t n = argv[0].u.s.len * (size_t)times;
    char *buf = (char *)v_alloc(n + 1);
    for (long long i = 0; i < times; i++)
        memcpy(buf + i * argv[0].u.s.len, argv[0].u.s.data, argv[0].u.s.len);
    buf[n] = 0;
    Value v; v.kind = VK_STR; v.u.s.data = buf; v.u.s.len = n;
    return v;
}

static Value bi_ord(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR || argv[0].u.s.len != 1)
        v_throw("ValueError", "ord() محتاج حرف واحد بس");
    return v_int((long long)(unsigned char)argv[0].u.s.data[0]);
}

static Value bi_chr(int argc, Value *argv) {
    (void)argc;
    long long n = argv[0].u.i;
    if (n < 0 || n > 0x10FFFF) v_throw("ValueError", "رقم حرف غير صالح");
    char buf[5];
    int len = 0;
    unsigned int cp = (unsigned int)n;
    if (cp < 0x80) { buf[len++] = (char)cp; }
    else if (cp < 0x800) {
        buf[len++] = (char)(0xC0 | (cp >> 6));
        buf[len++] = (char)(0x80 | (cp & 0x3F));
    } else if (cp < 0x10000) {
        buf[len++] = (char)(0xE0 | (cp >> 12));
        buf[len++] = (char)(0x80 | ((cp >> 6) & 0x3F));
        buf[len++] = (char)(0x80 | (cp & 0x3F));
    } else {
        buf[len++] = (char)(0xF0 | (cp >> 18));
        buf[len++] = (char)(0x80 | ((cp >> 12) & 0x3F));
        buf[len++] = (char)(0x80 | ((cp >> 6) & 0x3F));
        buf[len++] = (char)(0x80 | (cp & 0x3F));
    }
    return v_strn(buf, (size_t)len);
}

/* ---------- رياضيات ---------- */

static Value bi_abs(int argc, Value *argv) {
    (void)argc;
    Value v = argv[0];
    if (v.kind == VK_INT) return v_int(v.u.i < 0 ? -v.u.i : v.u.i);
    if (v.kind == VK_FLOAT) return v_float(fabs(v.u.f));
    v_throw("TypeError", "abs() محتاج رقم");
    return v_null();
}

static Value bi_min(int argc, Value *argv) {
    Value list = argc == 2 ? argv[1] : argv[0];
    if (list.kind != VK_LIST) v_throw("TypeError", "min() محتاج قائمة");
    if (list.u.list->len == 0) v_throw("ValueError", "قائمة فاضية");
    Value best = list.u.list->items[0];
    for (size_t i = 1; i < list.u.list->len; i++)
        if (v_lt(list.u.list->items[i], best)) best = list.u.list->items[i];
    return best;
}

static Value bi_max(int argc, Value *argv) {
    Value list = argc == 2 ? argv[1] : argv[0];
    if (list.kind != VK_LIST) v_throw("TypeError", "max() محتاج قائمة");
    if (list.u.list->len == 0) v_throw("ValueError", "قائمة فاضية");
    Value best = list.u.list->items[0];
    for (size_t i = 1; i < list.u.list->len; i++)
        if (v_lt(best, list.u.list->items[i])) best = list.u.list->items[i];
    return best;
}

static Value bi_sum(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_LIST) v_throw("TypeError", "sum() محتاج قائمة");
    Value acc = v_int(0);
    for (size_t i = 0; i < argv[0].u.list->len; i++) {
        Value x = argv[0].u.list->items[i];
        if (x.kind == VK_INT && acc.kind == VK_INT) acc = v_int(acc.u.i + x.u.i);
        else if (v_isnum(x) && v_isnum(acc))
            acc = v_float((acc.kind == VK_INT ? (double)acc.u.i : acc.u.f) +
                          (x.kind == VK_INT ? (double)x.u.i : x.u.f));
        else v_throw("TypeError", "sum() لقى عنصر مش رقم");
    }
    return acc;
}

static Value bi_sorted(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_LIST) v_throw("TypeError", "sorted() محتاج قائمة");
    Value out = v_list();
    for (size_t i = 0; i < argv[0].u.list->len; i++)
        v_list_push(out, argv[0].u.list->items[i]);
    for (size_t i = 1; i < out.u.list->len; i++) {
        Value key = out.u.list->items[i];
        size_t j = i;
        while (j > 0 && v_lt(key, out.u.list->items[j - 1])) {
            out.u.list->items[j] = out.u.list->items[j - 1];
            j--;
        }
        out.u.list->items[j] = key;
    }
    return out;
}

static Value bi_sqrt(int argc, Value *argv) {
    (void)argc;
    Value v = argv[0];
    double d = v.kind == VK_INT ? (double)v.u.i : v.u.f;
    if (d < 0) v_throw("ValueError", "جذر سالب مش معرّف");
    return v_float(sqrt(d));
}

static Value bi_floor(int argc, Value *argv) {
    (void)argc;
    Value v = argv[0];
    double d = v.kind == VK_INT ? (double)v.u.i : v.u.f;
    return v_int((long long)floor(d));
}

static Value bi_ceil(int argc, Value *argv) {
    (void)argc;
    Value v = argv[0];
    double d = v.kind == VK_INT ? (double)v.u.i : v.u.f;
    return v_int((long long)ceil(d));
}

static Value bi_pow(int argc, Value *argv) {
    (void)argc;
    return v_pow(argv[0], argv[1]);
}

static Value bi_assert(int argc, Value *argv) {
    if (!v_truthy(argv[0])) {
        char *msg = argc > 1 ? v_repr(argv[1]) : NULL;
        v_throw("RuntimeError", "assert: %s", msg ? msg : "فشل التحقق");
    }
    return v_bool(1);
}

/* ---------- دوال عليا ---------- */

static Value bi_map(int argc, Value *argv) {
    (void)argc;
    if (argv[1].kind != VK_LIST) v_throw("TypeError", "map() محتاج قائمة");
    Value out = v_list();
    for (size_t i = 0; i < argv[1].u.list->len; i++) {
        Value arg = argv[1].u.list->items[i];
        v_list_push(out, v_call(argv[0], 1, &arg));
    }
    return out;
}

static Value bi_filter(int argc, Value *argv) {
    (void)argc;
    if (argv[1].kind != VK_LIST) v_throw("TypeError", "filter() محتاج قائمة");
    Value out = v_list();
    for (size_t i = 0; i < argv[1].u.list->len; i++) {
        Value arg = argv[1].u.list->items[i];
        if (v_truthy(v_call(argv[0], 1, &arg))) v_list_push(out, arg);
    }
    return out;
}

static Value bi_reduce(int argc, Value *argv) {
    (void)argc;
    if (argv[1].kind != VK_LIST) v_throw("TypeError", "reduce() محتاج قائمة");
    Value acc = argv[2];
    for (size_t i = 0; i < argv[1].u.list->len; i++) {
        Value args[2] = {acc, argv[1].u.list->items[i]};
        acc = v_call(argv[0], 2, args);
    }
    return acc;
}

static Value bi_now(int argc, Value *argv) {
    (void)argc; (void)argv;
    return v_float((double)time(NULL));
}

static Value bi_sleep(int argc, Value *argv) {
    (void)argc;
    double d = argv[0].kind == VK_INT ? (double)argv[0].u.i : argv[0].u.f;
    struct timespec ts;
    ts.tv_sec = (time_t)d;
    ts.tv_nsec = (long)((d - (double)ts.tv_sec) * 1e9);
    nanosleep(&ts, NULL);
    return v_null();
}

/* دوال إضافية من disarray_rt_io.c (ملفات/بيئة/JSON) */
extern Value bi_file_read(int argc, Value *argv);
extern Value bi_file_write(int argc, Value *argv);
extern Value bi_file_append(int argc, Value *argv);
extern Value bi_file_exists(int argc, Value *argv);
extern Value bi_file_list(int argc, Value *argv);
extern Value bi_getenv(int argc, Value *argv);
extern Value bi_json_parse(int argc, Value *argv);
extern Value bi_json_stringify(int argc, Value *argv);

/* ---------------- الجدول ---------------- */

static const BuiltinFn v_builtin_table[] = {
    bi_print, bi_len, bi_type, bi_str, bi_int, bi_float, bi_bool, bi_range,
    bi_list, bi_keys, bi_values, bi_items, bi_has, bi_get, bi_set, bi_remove,
    bi_append, bi_insert, bi_pop, bi_upper, bi_lower, bi_trim, bi_replace,
    bi_split, bi_join, bi_contains, bi_starts, bi_ends, bi_find, bi_repeat,
    bi_ord, bi_chr, bi_abs, bi_min, bi_max, bi_sum, bi_sorted, bi_sqrt,
    bi_floor, bi_ceil, bi_pow, bi_assert, bi_map, bi_filter, bi_reduce,
    bi_now, bi_sleep,
    bi_file_read, bi_file_write, bi_file_append, bi_file_exists, bi_file_list,
    bi_getenv, bi_json_parse, bi_json_stringify,
};

#define V_BUILTIN_COUNT ((int)(sizeof(v_builtin_table) / sizeof(v_builtin_table[0])))

Value v_bi(int index, int argc, Value *argv) {
    if (index < 0 || index >= V_BUILTIN_COUNT)
        v_throw("RuntimeError", "دالة أصلية مجهولة");
    return v_builtin_table[index](argc, argv);
}