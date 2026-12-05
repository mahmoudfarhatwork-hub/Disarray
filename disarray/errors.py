"""أخطاء لغة Disarray.

كل خطأ يحمل (اختياريًا) رقم السطر واسم الملف عشان رسالة الخطأ تكون
مفيدة فعلاً:  ``prog.dis:12: TypeError: ADD expects numbers``
"""


class DisarrayError(Exception):
    """الخطأ الأساسي لكل أخطاء اللغة (runtime + compile)."""

    kind = "Error"

    def __init__(self, message, line=None, file=None):
        self.message = message
        self.line = line
        self.file = file
        super().__init__(self.render())

    def render(self):
        where = ""
        if self.file:
            where = self.file
            if self.line:
                where += f":{self.line}"
        elif self.line:
            where = f"line {self.line}"
        msg = f"{self.kind}: {self.message}"
        return f"{where}: {msg}" if where else msg

    def locate(self, line=None, file=None):
        """يربط الخطأ بموقع إن كان بدون موقع."""
        if self.line is None and line is not None:
            self.line = line
        if self.file is None and file is not None:
            self.file = file
        self.args = (self.render(),)
        return self


class SyntaxErr(DisarrayError):
    kind = "SyntaxError"


class NameErr(DisarrayError):
    kind = "NameError"


class TypeErr(DisarrayError):
    kind = "TypeError"


class ValueErr(DisarrayError):
    kind = "ValueError"


class IndexErr(DisarrayError):
    kind = "IndexError"


class KeyErr(DisarrayError):
    kind = "KeyError"


class RuntimeErr(DisarrayError):
    kind = "RuntimeError"


class IOErr(DisarrayError):
    kind = "IOError"


class InterruptErr(DisarrayError):
    kind = "InterruptError"