/* disarray_rt_io.c — ملفات و JSON وبيئة النظام في الـ backend الأصلي.
 *
 * الدوال دي مكملة للجدول الأساسي (disarray_rt_builtins.c) وبيترتبوا
 * في نفس الترتيب المعلن في disarray/cbackend.py (BUILTIN_ORDER).
 */

#include "disarray_rt.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <dirent.h>

/* ---------------- ملفات ---------------- */

Value bi_file_read(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR) v_throw("TypeError", "file_read() محتاج مسار");
    FILE *f = fopen(argv[0].u.s.data, "rb");
    if (!f) v_throw("IOError", "مش قادرين نفتح الملف للقراءة");
    fseek(f, 0, SEEK_END);
    long size = ftell(f);
    fseek(f, 0, SEEK_SET);
    char *buf = (char *)v_alloc((size_t)size + 1);
    size_t got = fread(buf, 1, (size_t)size, f);
    buf[got] = 0;
    fclose(f);
    Value v; v.kind = VK_STR; v.u.s.data = buf; v.u.s.len = got; v.u.s.cap = got + 1;
    return v;
}

Value bi_file_write(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR || argv[1].kind != VK_STR)
        v_throw("TypeError", "file_write() محتاج مسار ونص");
    FILE *f = fopen(argv[0].u.s.data, "wb");
    if (!f) v_throw("IOError", "مش قادرين نفتح الملف للكتابة");
    size_t n = fwrite(argv[1].u.s.data, 1, argv[1].u.s.len, f);
    fclose(f);
    return v_int((long long)n);
}

Value bi_file_append(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR || argv[1].kind != VK_STR)
        v_throw("TypeError", "file_append() محتاج مسار ونص");
    FILE *f = fopen(argv[0].u.s.data, "ab");
    if (!f) v_throw("IOError", "مش قادرين نفتح الملف للإضافة");
    size_t n = fwrite(argv[1].u.s.data, 1, argv[1].u.s.len, f);
    fclose(f);
    return v_int((long long)n);
}

Value bi_file_exists(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR) v_throw("TypeError", "file_exists() محتاج مسار");
    struct stat st;
    return v_bool(stat(argv[0].u.s.data, &st) == 0);
}

Value bi_file_list(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR) v_throw("TypeError", "file_list() محتاج مسار");
    DIR *d = opendir(argv[0].u.s.data);
    if (!d) v_throw("IOError", "مش قادرين نفتح المجلد");
    Value out = v_list();
    struct dirent *e;
    while ((e = readdir(d)) != NULL) {
        if (strcmp(e->d_name, ".") == 0 || strcmp(e->d_name, "..") == 0) continue;
        v_list_push(out, v_str(e->d_name));
    }
    closedir(d);
    /* ترتيب أبجدي (زي بايثون) */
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

/* ---------------- بيئة النظام ---------------- */

Value bi_getenv(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR) v_throw("TypeError", "getenv() محتاج اسم");
    const char *v = getenv(argv[0].u.s.data);
    return v ? v_str(v) : v_null();
}

/* ---------------- JSON ---------------- */

typedef struct {
    const char *p;
    const char *end;
    char err[256];
} JParser;

static void jskip(JParser *j) {
    while (j->p < j->end && (*j->p == ' ' || *j->p == '\n' || *j->p == '\t' ||
                             *j->p == '\r'))
        j->p++;
}

static Value jvalue(JParser *j);

static void jerr(JParser *j, const char *msg) {
    if (!j->err[0]) snprintf(j->err, sizeof j->err, "%s", msg);
}

static Value jstring(JParser *j) {
    j->p++;  /* opening quote */
    size_t cap = 32, len = 0;
    char *buf = (char *)v_alloc(cap);
    while (j->p < j->end && *j->p != '"') {
        char c = *j->p++;
        if (c == '\\' && j->p < j->end) {
            char e = *j->p++;
            switch (e) {
                case 'n': c = '\n'; break;
                case 't': c = '\t'; break;
                case 'r': c = '\r'; break;
                case 'b': c = '\b'; break;
                case 'f': c = '\f'; break;
                case 'u': {
                    unsigned int cp = 0;
                    for (int k = 0; k < 4 && j->p < j->end; k++) {
                        char h = *j->p++;
                        cp = cp * 16 + (unsigned int)(h >= 'a' ? h - 'a' + 10 :
                                          (h >= 'A' ? h - 'A' + 10 : h - '0'));
                    }
                    /* UTF-8 encode */
                    if (len + 4 >= cap) { cap = cap * 2 + 8; char *nb = (char *)v_alloc(cap); memcpy(nb, buf, len); buf = nb; }
                    if (cp < 0x80) buf[len++] = (char)cp;
                    else if (cp < 0x800) {
                        buf[len++] = (char)(0xC0 | (cp >> 6));
                        buf[len++] = (char)(0x80 | (cp & 0x3F));
                    } else {
                        buf[len++] = (char)(0xE0 | (cp >> 12));
                        buf[len++] = (char)(0x80 | ((cp >> 6) & 0x3F));
                        buf[len++] = (char)(0x80 | (cp & 0x3F));
                    }
                    continue;
                }
                default: c = e; break;
            }
        }
        if (len + 2 >= cap) { cap = cap * 2 + 8; char *nb = (char *)v_alloc(cap); memcpy(nb, buf, len); buf = nb; }
        buf[len++] = c;
    }
    if (j->p >= j->end) { jerr(j, "نص JSON غير مقفول"); return v_null(); }
    j->p++;  /* closing quote */
    buf[len] = 0;
    Value v; v.kind = VK_STR; v.u.s.data = buf; v.u.s.len = len; v.u.s.cap = cap;
    return v;
}

static Value jvalue(JParser *j) {
    jskip(j);
    if (j->p >= j->end) { jerr(j, "JSON ناقص"); return v_null(); }
    char c = *j->p;
    if (c == '"') return jstring(j);
    if (c == '{') {
        j->p++;
        Value m = v_map();
        jskip(j);
        if (j->p < j->end && *j->p == '}') { j->p++; return m; }
        while (j->p < j->end) {
            jskip(j);
            Value k = jstring(j);
            jskip(j);
            if (j->p >= j->end || *j->p != ':') { jerr(j, "ناقص ':'"); return m; }
            j->p++;
            Value v = jvalue(j);
            v_map_set(m, k, v);
            jskip(j);
            if (j->p < j->end && *j->p == ',') { j->p++; continue; }
            if (j->p < j->end && *j->p == '}') { j->p++; break; }
            jerr(j, "JSON تالف");
            break;
        }
        return m;
    }
    if (c == '[') {
        j->p++;
        Value l = v_list();
        jskip(j);
        if (j->p < j->end && *j->p == ']') { j->p++; return l; }
        while (j->p < j->end) {
            v_list_push(l, jvalue(j));
            jskip(j);
            if (j->p < j->end && *j->p == ',') { j->p++; continue; }
            if (j->p < j->end && *j->p == ']') { j->p++; break; }
            jerr(j, "JSON تالف");
            break;
        }
        return l;
    }
    if (!strncmp(j->p, "true", 4) && j->end - j->p >= 4) { j->p += 4; return v_bool(1); }
    if (!strncmp(j->p, "false", 5) && j->end - j->p >= 5) { j->p += 5; return v_bool(0); }
    if (!strncmp(j->p, "null", 4) && j->end - j->p >= 4) { j->p += 4; return v_null(); }
    /* رقم */
    char *end = NULL;
    double d = strtod(j->p, &end);
    if (end == j->p) { jerr(j, "قيمة JSON غير معروفة"); return v_null(); }
    j->p = end;
    if (d == (double)(long long)d && d >= -9e18 && d <= 9e18)
        return v_int((long long)d);
    return v_float(d);
}

Value bi_json_parse(int argc, Value *argv) {
    (void)argc;
    if (argv[0].kind != VK_STR) v_throw("TypeError", "json_parse() محتاج نص");
    JParser j;
    j.p = argv[0].u.s.data;
    j.end = j.p + argv[0].u.s.len;
    j.err[0] = 0;
    Value v = jvalue(&j);
    if (j.err[0]) v_throw("ValueError", "JSON غير صالح: %s", j.err);
    return v;
}

static void json_str(Buf *b, Value v);

static void json_quote(Buf *b, const char *s, size_t n) {
    buf_str(b, "\"");
    for (size_t i = 0; i < n; i++) {
        char c = s[i];
        if (c == '"' || c == '\\') { buf_add(b, "\\", 1); buf_add(b, &c, 1); }
        else if (c == '\n') buf_str(b, "\\n");
        else if (c == '\t') buf_str(b, "\\t");
        else if (c == '\r') buf_str(b, "\\r");
        else buf_add(b, &c, 1);
    }
    buf_str(b, "\"");
}

static void json_str(Buf *b, Value v) {
    char tmp[64];
    switch (v.kind) {
        case VK_NULL: buf_str(b, "null"); break;
        case VK_BOOL: buf_str(b, v.u.b ? "true" : "false"); break;
        case VK_INT: snprintf(tmp, sizeof tmp, "%lld", v.u.i); buf_str(b, tmp); break;
        case VK_FLOAT: snprintf(tmp, sizeof tmp, "%.17g", v.u.f); buf_str(b, tmp); break;
        case VK_STR: json_quote(b, v.u.s.data, v.u.s.len); break;
        case VK_LIST: {
            buf_str(b, "[");
            for (size_t i = 0; i < v.u.list->len; i++) {
                if (i) buf_str(b, ", ");
                json_str(b, v.u.list->items[i]);
            }
            buf_str(b, "]");
            break;
        }
        case VK_MAP: {
            DMap *m = v.u.map;
            buf_str(b, "{");
            for (size_t i = 0; i < m->len; i++) {
                if (i) buf_str(b, ", ");
                json_str(b, m->keys[i]);
                buf_str(b, ": ");
                json_str(b, m->vals[i]);
            }
            buf_str(b, "}");
            break;
        }
        default: buf_str(b, "null"); break;
    }
}

Value bi_json_stringify(int argc, Value *argv) {
    (void)argc;
    Buf b; b.buf = NULL; b.len = 0; b.cap = 0;
    json_str(&b, argv[0]);
    if (!b.buf) { b.buf = (char *)v_alloc(1); b.buf[0] = 0; }
    Value v; v.kind = VK_STR; v.u.s.data = b.buf; v.u.s.len = b.len; v.u.s.cap = b.cap;
    return v;
}