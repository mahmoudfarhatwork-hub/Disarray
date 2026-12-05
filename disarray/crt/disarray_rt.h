/* disarray_rt.h — مكتبة التشغيل الأصلية لـ Disarray (C).
 *
 * الواجهة دي بتستخدمها الشيفرة المولّدة من مُصرِّف Disarray.
 * كل القيم اتنين (Tagged Value) والذاكرة بُronym (arena) — يعني مفيش
 * تحرير تلقائي: البرنامج بيخلص بـ exit والنظام بيعمل cleanup.
 *
 * ملاحظة مهمة: القوايم والخرائط متخزّنة في "صناديق" (List/Map pointers)
 * عشان التعديل عليها (append/insert) يبان في كل النسخ.
 */
#ifndef DISARRAY_RT_H
#define DISARRAY_RT_H

#include <setjmp.h>
#include <stddef.h>

typedef struct Value Value;
typedef struct FnDef FnDef;
typedef struct DList DList;
typedef struct DMap DMap;

typedef enum {
    VK_NULL = 0,
    VK_INT,
    VK_FLOAT,
    VK_BOOL,
    VK_STR,
    VK_LIST,
    VK_MAP,
    VK_FN
} VKind;

struct DList { Value *items; size_t len, cap; };
/* خريطة بـ hash (chaining) — بحث O(1) بدل O(n) */
struct DMap {
    Value *keys;
    Value *vals;
    int *next;        /* السلسلة التالية لكل خانة */
    int *buckets;     /* رأس كل دلو */
    size_t len, cap;
    size_t nbuckets;
};

struct Value {
    VKind kind;
    union {
        long long i;
        double f;
        int b;
        struct { char *data; size_t len; size_t cap; } s;
        DList *list;
        DMap *map;
        struct { FnDef *def; Value **ups; size_t nups; } clo;
    } u;
};

typedef Value (*BuiltinFn)(int argc, Value *argv);
typedef Value (*UserFn)(int argc, Value *argv, Value **ups);

struct FnDef {
    const char *name;
    int nparams;
    UserFn fn;
};

/* حالة الخطأ + هدف القفز (setjmp) */
extern jmp_buf *v_target;
extern const char *v_err_kind;
extern char v_err_msg[1024];

void v_init(void);

/* ذاكرة (arena — مفيش free) */
void *v_alloc(size_t n);

/* إنشاء القيم */
Value v_null(void);
Value v_int(long long x);
Value v_float(double x);
Value v_bool(int b);
Value v_str(const char *s);
Value v_strn(const char *s, size_t n);
Value v_list(void);
Value v_map(void);
Value v_closure(FnDef *def, Value **ups, size_t nups);

/* القوايم والخرائط */
void v_list_push(Value list, Value item);
void v_map_set(Value map, Value key, Value val);
size_t v_len(Value v);

/* الفهرسة */
Value v_getidx(Value obj, Value key);
void v_setidx(Value obj, Value key, Value val);
Value v_slice(Value obj, Value start, Value end);

/* العمليات الحسابية */
Value v_add(Value a, Value b);
Value v_sub(Value a, Value b);
Value v_mul(Value a, Value b);
Value v_div(Value a, Value b);
Value v_mod(Value a, Value b);
Value v_pow(Value a, Value b);
int v_eq(Value a, Value b);
int v_lt(Value a, Value b);
int v_le(Value a, Value b);
int v_gt(Value a, Value g);
int v_ge(Value a, Value g);
int v_truthy(Value v);
int v_isnum(Value v);

/* النصوص */
char *v_repr(Value v);       /* malloc'd */
void v_print(Value v);

/* الدوال */
Value v_call(Value fn, int argc, Value *argv);
Value v_bi(int index, int argc, Value *argv);

/* المتغيرات العامة */
void v_define_global(const char *name, Value v);
Value v_get_global(const char *name);
void v_set_global(const char *name, Value v);
Value *v_global_ref(const char *name);

/* الأخطاء */
void v_throw(const char *kind, const char *fmt, ...);

/* مخزن نص متوسّع (للطباعة و JSON) */
typedef struct { char *buf; size_t len, cap; } Buf;
void buf_add(Buf *b, const char *s, size_t n);
void buf_str(Buf *b, const char *s);

/* أدوات مساعدة للمولّد */
Value v_iterable(Value v);      /* قائمة/خريطة/نص -> قائمة للتكرار */
void v_concat_inplace(Value *dst, Value src);  /* جمع نصوص بدون نسخ كامل */
size_t v_hash(Value v);                       /* هاش значения */
int v_contains(Value map, Value key);          /* هل المفتاح موجود؟ */
Value v_error_value(void);      /* خريطة الخطأ {type, message} */

#endif /* DISARRAY_RT_H */