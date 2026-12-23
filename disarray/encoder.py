"""طبقة الحروف: ترميز البرامج المُترجمة إلى نص حروف عربي/إنجليزي.

الفكرة: بعد الترجمة لـ bytecode، البرنامج بيتحول لشجرة أقواس، وبعدها
لحروف. الحرف الإنجليزي = قفلة فتح ``[`` والحرف العربي = قفلة قفل ``]``،
فنص ``abc`` معناه ``[[[]]]`` (و دي الحيلة الأصلية: الرقم n = n مصفوفة فاضية).

النتيجة: ملف ``.disb`` هو برنامج **مُترجم** مكتوب بحروف بس — بيُنفَّذ
بدون ما نعيد تحليل النص الأصلي.
"""

from .errors import SyntaxErr
from .opcodes import OP_INDEX, OPS
from .values import CodeUnit, FunctionProto

EN = "abcdefghijklmnopqrstuvwxyz"
AR = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"

# أنواع العقد في الشجرة المُرمّزة
K_STR, K_LIST, K_MAP, K_NULL, K_TRUE, K_FALSE = 1, 2, 3, 4, 5, 6
K_FLOAT, K_FN, K_INSTRS, K_CONSTS, K_UNIT, K_INSTR, K_NEG = 7, 8, 9, 10, 11, 12, 13


# ---------- من الأقواس إلى الحروف ----------

def brackets_to_letters(br):
    i = j = 0
    out = []
    for ch in br:
        if ch == "[":
            out.append(EN[i % len(EN)])
            i += 1
        elif ch == "]":
            out.append(AR[j % len(AR)])
            j += 1
        else:
            out.append(ch)
    return "".join(out)


def letters_to_brackets(text):
    out = []
    for ch in text:
        if ch in EN:
            out.append("[")
        elif "ؐ" <= ch <= "ي":
            out.append("]")
        elif ch in " \t\r\n":
            continue
        else:
            raise SyntaxErr(f"حرف غير صالح في الملف المُرمّز: {ch!r}")
    return "".join(out)


# ---------- الترميز ----------

def enc_num(n):
    """الرقم n = n قوس فاضي (الحيلة الأصلية)."""
    if n < 0:
        raise ValueError("الرقم السالب ليه ترميز خاص")
    return "[" + "[]" * n + "]"


def enc_node(kind, *children):
    return "[" + enc_num(kind) + "".join(children) + "]"


def enc_value(v):
    if isinstance(v, bool):
        return enc_node(K_TRUE if v else K_FALSE)
    if isinstance(v, int):
        return enc_num(v) if v >= 0 else enc_node(K_NEG, enc_num(-v))
    if isinstance(v, float):
        return enc_node(K_FLOAT, enc_value(repr(v)))
    if isinstance(v, str):
        return enc_node(K_STR, *[enc_num(ord(c)) for c in v])
    if v is None:
        return enc_node(K_NULL)
    if isinstance(v, FunctionProto):
        return enc_node(K_FN, enc_unit(v.code))
    if isinstance(v, tuple):
        return enc_node(K_LIST, *[enc_value(x) for x in v])
    if isinstance(v, list):
        return enc_node(K_LIST, *[enc_value(x) for x in v])
    if isinstance(v, dict):
        parts = []
        for k, val in v.items():
            parts.append(enc_value(k))
            parts.append(enc_value(val))
        return enc_node(K_MAP, *parts)
    raise TypeErr(f"قيمة غير قابلة للترميز: {v!r}")


def enc_unit(code):
    consts = [enc_value(c) for c in code.consts]
    instrs = []
    for op, arg, line in code.instrs:
        if op not in OP_INDEX:
            raise ValueErr(f"تعليمة مجهولة: {op}")
        instrs.append(enc_node(K_INSTR, enc_num(OP_INDEX[op]),
                                enc_value(arg), enc_num(line)))
    handlers = []
    for h in code.handlers:
        handlers.append(enc_node(K_LIST, *[enc_num(x) for x in h]))
    return enc_node(
        K_UNIT,
        enc_value(code.name),
        enc_value(list(code.params)),
        enc_node(K_CONSTS, *consts),
        enc_node(K_INSTRS, *instrs),
        enc_node(K_LIST, *handlers),
    )


# ---------- فك الترميز ----------

def parse_brackets(br):
    """يحوّل نص الأقواس إلى شجرة (كل عقدة = قائمة أبناء)."""
    root = []
    stack = [root]
    for i, ch in enumerate(br):
        if ch == "[":
            node = []
            stack[-1].append(node)
            stack.append(node)
        elif ch == "]":
            if len(stack) == 1:
                raise SyntaxErr(f"قفلة زيادة عند الرمز {i}")
            stack.pop()
        else:
            raise SyntaxErr(f"رمز غير متوقع: {ch!r}")
    if len(stack) != 1:
        raise SyntaxErr(f"فيه {len(stack) - 1} فتحة من غير قفلة")
    return root


def dec_value(node):
    if all(len(c) == 0 for c in node):
        return len(node)
    if not node:
        raise SyntaxErr("عقدة فاضية في الملف المُرمّز")
    kind = dec_value(node[0])
    rest = node[1:]
    if kind == K_STR:
        return "".join(chr(dec_value(c)) for c in rest)
    if kind == K_LIST:
        return [dec_value(c) for c in rest]
    if kind == K_MAP:
        items = [dec_value(c) for c in rest]
        return {items[i]: items[i + 1] for i in range(0, len(items), 2)}
    if kind == K_NULL:
        return None
    if kind == K_TRUE:
        return True
    if kind == K_FALSE:
        return False
    if kind == K_FLOAT:
        return float(dec_value(rest[0]))
    if kind == K_NEG:
        return -dec_value(rest[0])
    if kind == K_FN:
        return FunctionProto("<fn>", dec_unit(rest[0]))
    if kind == K_INSTR:
        op = OPS[dec_value(rest[0])]
        arg = dec_value(rest[1])
        line = dec_value(rest[2])
        return (op, arg, line)
    if kind == K_INSTRS:
        return [dec_value(c) for c in rest]
    if kind == K_CONSTS:
        return [dec_value(c) for c in rest]
    if kind == K_UNIT:
        return dec_unit(node)
    raise SyntaxErr(f"نوع عقدة مجهول في الملف المُرمّز: {kind}")


def dec_unit(node):
    rest = node[1:]
    name = dec_value(rest[0])
    params = dec_value(rest[1])
    consts = dec_value(rest[2])
    instrs = dec_value(rest[3])
    handlers = [tuple(h) for h in dec_value(rest[4])]
    code = CodeUnit(name, params)
    code.consts = consts
    code.instrs = instrs
    code.handlers = handlers
    return code


# ---------- الواجهة ----------

def encode_unit(code):
    """CodeUnit → نص أقواس."""
    return enc_unit(code)


def decode_unit(brackets):
    """نص أقواس → CodeUnit."""
    tree = parse_brackets(brackets)
    if len(tree) != 1:
        raise SyntaxErr("الملف المُرمّز لازم يحتوي برنامج واحد")
    return dec_unit(tree[0])


def unit_to_letters(code):
    return brackets_to_letters(enc_unit(code))


def letters_to_unit(text):
    return decode_unit(letters_to_brackets(text))