"""رموز التعليمات (opcodes) — مشترك بين المُصرِّف وطبقة الترميز.

JZ / JNZ : بيقفزوا وبينزّلوا القيمة من المكدس.
JZ_KEEP / JNZ_KEEP : بيقفزوا وبيسيبوا القيمة على المكدس (نستخدمهم في and/or).
"""

OPS = [
    "CONST",     # arg: فهرس ثابتة → push
    "POP",       # arg: None
    "DUP",       # arg: None
    "SWAP",      # arg: None
    "BIN",       # arg: رمز العملية
    "UN_NOT",    # arg: None
    "UN_NEG",    # arg: None
    "NIL",       # arg: None
    "JUMP",      # arg: عنوان مطلق
    "JZ",        # arg: عنوان مطلق (يقفز وينزّل القيمة)
    "JNZ",       # arg: عنوان مطلق (يقفز وينزّل القيمة)
    "JZ_KEEP",   # arg: عنوان مطلق (يقفز ويسيب القيمة)
    "JNZ_KEEP",  # arg: عنوان مطلق (يقفز ويسيب القيمة)
    "CALL",      # arg: عدد الوسائط
    "CALLB",     # arg: (اسم الدالة الأصلية، عدد الوسائط)
    "RET",       # arg: None
    "DEFVAR",    # arg: اسم المتغير
    "SETVAR",    # arg: اسم المتغير (لازم يكون معرّف)
    "GETVAR",    # arg: اسم المتغير
    "GETIDX",    # arg: None (obj, key)
    "SETIDX",    # arg: None (obj, key, value)
    "LIST",      # arg: عدد العناصر
    "MAP",       # arg: عدد الأزواج
    "ITER",      # arg: None
    "ITER_NEXT", # arg: عنوان القفز عند انتهاء التكرار
    "CLOSURE",   # arg: فهرس FunctionProto
    "IMPORT",    # arg: مسار الوحدة (مطلق)
    "SLICE",     # arg: None (obj, start, end)
]

OP_INDEX = {name: i for i, name in enumerate(OPS)}