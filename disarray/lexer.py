"""المُحلِّل اللغوي (Lexer) لـ Disarray v3.

يحوّل النص إلى رموز (tokens). أسطر جديدة مهمة كفواصل بين الجُمل،
لكن السطر الجديد بعد عامل (مثل ``+``) أو داخل أقواس لا ينهي الجملة.
"""

from .errors import SyntaxErr
from dataclasses import dataclass
from bisect import bisect_right


@dataclass(frozen=True, slots=True)
class Token:
    """Source-aware token; tuple-compatible with the historical (kind,value,line) API."""
    kind: str
    value: object
    line: int
    column: int = 1
    end_line: int = 1
    end_column: int = 1
    start_offset: int = 0
    end_offset: int = 0

    def __getitem__(self, index):
        return (self.kind, self.value, self.line)[index]

    def __iter__(self):
        return iter((self.kind, self.value, self.line))

    def __len__(self):
        return 3


KEYWORDS = {
    "let", "const", "fn", "return", "if", "elif", "else", "while", "for", "in",
    "break", "continue", "true", "false", "null", "and", "or", "not", "try", "catch",
    "import", "as",
}

# Operators مرتبة من الأطول للأقصر عشان المطابقة تتم صح.
OPERATORS = [
    "->", "==", "!=", "<=", ">=", "**", "+=", "-=", "*=", "/=", "%=",
    "+", "-", "*", "/", "%", "=", "<", ">",
    "(", ")", "{", "}", "[", "]", ",", ":", ".", "|", "?",
]

# رموز لو السطر بيخلص بيها، السطر التاني بيكمّل نفس الجملة.
CONTINUATION_OPS = {
    "+", "-", "*", "/", "%", "=", "==", "!=", "<", "<=", ">", ">=", "**", ",", ".",
    "+=", "-=", "*=", "/=", "%=",
}

CONTINUATION_KWS = {"and", "or", "not"}

ESCAPES = {
    "n": "\n", "t": "\t", "r": "\r", "0": "\0", "\\": "\\", '"': '"', "'": "'",
    "b": "\b", "f": "\f",
}


def tokenize(text, filename="<stdin>"):
    """يحوّل نص المصدر إلى قائمة رموز ``(type, value, line)``."""
    toks = []
    i = 0
    n = len(text)
    line = 1
    depth = 0
    line_starts = [0] + [idx + 1 for idx, ch in enumerate(text) if ch == "\n"]

    def emit(kind, value, start, end):
        start_line_idx = bisect_right(line_starts, start) - 1
        end_line_idx = bisect_right(line_starts, max(start, end - 1)) - 1
        toks.append(Token(
            kind, value, start_line_idx + 1,
            start - line_starts[start_line_idx] + 1,
            end_line_idx + 1,
            max(start, end - 1) - line_starts[end_line_idx] + 2,
            start, end,
        ))

    def last_is_continuation():
        if not toks:
            return False
        t = toks[-1]
        if t[0] == "op" and t[1] in CONTINUATION_OPS:
            return True
        if t[0] == "kw" and t[1] in CONTINUATION_KWS:
            return True
        return False

    while i < n:
        ch = text[i]

        if ch == "\n":
            if depth == 0 and toks and toks[-1][0] != "nl" and not last_is_continuation():
                emit("nl", None, i, i + 1)
            line += 1
            i += 1
            continue

        if ch in " \t\r":
            i += 1
            continue

        if ch == "#" or ch == ";":
            while i < n and text[i] != "\n":
                i += 1
            continue

        if ch.isdigit():
            j = i
            while j < n and text[j].isdigit():
                j += 1
            is_float = False
            if j < n and text[j] == "." and j + 1 < n and text[j + 1].isdigit():
                is_float = True
                j += 1
                while j < n and text[j].isdigit():
                    j += 1
            raw = text[i:j]
            emit("num", float(raw) if is_float else int(raw), i, j)
            i = j
            continue

        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (text[j].isalnum() or text[j] == "_"):
                j += 1
            word = text[i:j]
            if word in KEYWORDS:
                emit("kw", word, i, j)
            else:
                emit("id", word, i, j)
            i = j
            continue

        if ch in "\"'":
            quote = ch
            j = i + 1
            buf = []
            while True:
                if j >= n:
                    raise SyntaxErr("نص مش مقفول", line=line, file=filename)
                c = text[j]
                if c == "\\":
                    if j + 1 >= n:
                        raise SyntaxErr("نص مش مقفول", line=line, file=filename)
                    esc = text[j + 1]
                    if esc == "u":
                        hexs = text[j + 2:j + 6]
                        try:
                            buf.append(chr(int(hexs, 16)))
                        except ValueError:
                            raise SyntaxErr("رمز \\u غير صالح", line=line, file=filename)
                        j += 6
                        continue
                    buf.append(ESCAPES.get(esc, esc))
                    j += 2
                    continue
                if c == quote:
                    j += 1
                    break
                if c == "\n":
                    raise SyntaxErr("نص مش مقفول", line=line, file=filename)
                buf.append(c)
                j += 1
            emit("str", "".join(buf), i, j)
            i = j
            continue

        matched = None
        for op in OPERATORS:
            if text.startswith(op, i):
                matched = op
                break
        if matched is None:
            raise SyntaxErr(f"رمز غير معروف: {ch!r}", line=line, file=filename)
        if matched in "([{":
            depth += 1
        elif matched in ")]}":
            depth = max(0, depth - 1)
        emit("op", matched, i, i + len(matched))
        i += len(matched)

    if toks and toks[-1][0] != "nl":
        emit("nl", None, n, n)
    emit("eof", None, n, n)
    return toks