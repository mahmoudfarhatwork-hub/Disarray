# Disarray 4.0.0a5.post13 — native MIR managed List construction and indexing

**لغة برمجة عامة قيد التطوير: HIR v3، نظام أنواع أولي، MIR v1 مرجعي قابل للتنفيذ، وأساس تجريبي Runtime ABI/Tracing Heap؛ الـ VM/C/JS ما زالت تستخدم جسر توافق AST والـCRT القديم لم يُنقل بعد إلى GC الجديد.**

> **تنبيه:** هذا إصدار Alpha مبكر. نظام الأنواع محافظ ولا يُفرض وقت التشغيل. يوجد MIR Reference Interpreter للتحقق من semantics ومقارنة النتائج، لكنه ليس بديلًا عن VM الإنتاجي. Runtime ABI v1 والـGC منفصلان عن CRT القديم. ABI v1.3 يوفر automatic GC اختياريًا عند التخصيص، لكنه معطل افتراضيًا ولا يفعّله المصرّف قبل تكامل MIR backend. WASM غير مكتمل.

<div dir="rtl">

---

## الفكرة في سطر

Disarray لغة imperative ديناميكية ذات فحوص وقت التشغيل للعمليات (syntax إنجليزي + رسائل عربية)، بتترجم لـ **bytecode** أو **C أصلي** أو **JavaScript**، والبرنامج المُترجم يقدر يتخزّن كـ **نص حروف** (إنجليزي = فتح، عربي = قفل).

---

## ما الجديد في v4 Alpha 5.post13

- إضافة إنشاء القوائم المُدارة والقراءة والكتابة بالفهرس في شريحة Native MIR-to-C التجريبية.
- دعم الفهارس السالبة، ورفض bool كفهرس، وحماية عناصر القائمة الحية عبر Root Maps أثناء تخصيص القائمة.
- لا يشمل ذلك حتى الآن append/insert/pop أو Map أو iterators أو parity كاملة بين backends.

## ما الجديد في v4 Alpha 5.post12

- إضافة فهرسة النصوص في Native MIR-to-C مع عدّ Unicode code points وليس UTF-8 bytes؛ الفهارس السالبة مدعومة، بينما bool ليس فهرسًا صالحًا.
- إضافة تقطيع النصوص `text[start:end]` مع الحدود الاختيارية، والسالبة، والقص خارج النطاق، ودعم NUL المضمن.
- فهرسة المحرف والتقطيع ينشئان Managed String جديدًا؛ Root Maps تنشر القيم الحية قبل التخصيص، واختبارات Auto-GC stress تؤكد بقاء النصوص المصدرية حية.
- يقتصر تعريف المحرف على Unicode code point، لا grapheme cluster؛ لا يوجد تطبيع Unicode أو segmentation للمحارف المركبة في هذه الشريحة.
- دعم فهرسة/تقطيع النص فقط في MIR-to-C؛ فهرسة List/Map وعمليات mutation ما زالت خارج هذا الجزء.
- تقارير post12/post13 تسجل 228–229 نجاحًا في تشغيلات محلية تاريخية، لكنها ليست حتى الآن مجموعة قبول قابلة لإعادة الإنتاج من هذا الفرع. فرع Alpha الحالي يضم ملفّي اختبار فقط وثلاث دوال اختبار pytest؛ لذلك لا يجوز اعتبار رقم 229 تغطية CI للمشروع كله. يجب نقل مجموعة الاختبارات الكاملة إلى المستودع وتشغيلها في CI قبل ترقية النسخة.

## ما الجديد في v4 Alpha 5.post11

- إضافة تخصيص ثوابت النصوص UTF-8 كـManaged String داخل Native MIR-to-C، مع دعم NUL المضمن عبر طول صريح.
- دعم دمج النصوص `+`، والمساواة/الاختلاف، والمقارنة المعجمية، والتكرار `string * int` و`int * string`.
- كل تخصيص string والعمليات الثنائية التي قد تخصص تنشر Root Map بعد spill للقيم الحية وقبل دخول allocator.
- اختبار auto-GC فعلي يثبت بقاء مدخلات string أثناء concat/repeat، ثم جمع النصوص المؤقتة بعد انتهاء عمرها.
- النصوص المُدارة تتطلب `DisGC *` صالحًا؛ `gc == NULL` يفشل بحالة `31`، وتجاوز حد الحجم يفشل بحالة `32`.
- ما زال تنسيق النصوص والقوائم والخرائط والاستدعاءات والـclosures والاستثناءات وVM/JS MIR backends خارج النطاق. auto-GC يظل معطلًا افتراضيًا في Runtime.

## ما الجديد في v4 Alpha 5.post10

- توصيل تحليل Root Maps بمولّد MIR-to-C في النطاق المدعوم.
- تسجيل Root Frame لكل دالة native عند وجود `DisGC`، وتمرير القيم الحية إلى spill helpers قبل تحديث safepoint map.
- توحيد مسارات الخروج العادية وأخطاء التشغيل في cleanup LIFO؛ فشل push/map/pop يعيد status مستقلًا.
- اختبار انتقال قيمة كائن عبر nested native frames، والتحقق من بقاء الجذر حتى إسقاطه، والتنظيف عند الخطأ.

## ما الجديد في v4 Alpha 5.post9

- بدء P5 بأول مولّد C مباشر من MIR: `generate_mir_c(module)`، مع `mir_function_symbols(module)` للوصول إلى رموز C المولدة.
- يدعم حاليًا دوال SSA غير الرئيسية التي لا تلتقط closures: الأعداد signed 64-bit وfloat64 وbool وnull، العمليات العددية والمقارنات، unary/logical-not، فروع CFG والعودة وPhi للحلقات.
- كل C الناتج يُبنى تحت C11 strict warnings؛ ويقارن اختباراته نتائج التنفيذ مباشرةً مع MIR Reference Interpreter.
- يرفض المولّد صراحةً calls/closures/globals/managed string constants وعمليات strings/collections/exceptions وأي opcode خارج الشريحة الحالية؛ تمرير بعض قيم `DisValue` الديناميكية دون فكّها ممكن في حدود الشريحة.
- overflow للأعداد 64-bit وقسمة الصفر وأخطاء ABI لها status صريح؛ لا يتم توليد عمليات C غير معرفة بصمت.
- هذا ليس backend إنتاجيًا بعد: لا يشمل module entry ولا builtins أو GC root integration أو نقل VM/JS.
- التفاصيل والحدود في `docs/MIR_C_BACKEND_P5_SLICE2.md` و`docs/PHASE5_POST11_MANAGED_STRINGS_REPORT_AR.md`، مع سجل Root Frame التاريخي في `docs/PHASE5_POST10_ROOT_FRAME_REPORT_AR.md`.

## ما الجديد في v4 Alpha 5.post8

- Runtime ABI v1.3 يضيف `dis_gc_set_auto_threshold` لتفعيل التجميع عند التخصيص بعد تجاوز حد الذاكرة.
- التجميع التلقائي معطّل افتراضيًا؛ القيمة صفر تعني تعطيله.
- أضيفت `dis_gc_get_auto_threshold` و`dis_gc_get_auto_collections` للمراقبة.
- إذا فشل تتبع الجذور، يُلغى التخصيص ويُعاد `NULL` قبل أي sweep جزئي.
- اختبارات C تثبت بقاء الجذور والدورات المرجعية، وجمع الكائنات بعد إسقاط الجذر، وفشلًا مغلقًا عند وجود مرجع أجنبي.
- تم الحفاظ على layouts العامة لـ`DisValue` و`DisRootFrame`، واختبار عميل ABI v1.0.
- P4 مغلقة على مستوى Runtime ABI/Heap/GC APIs. تفعيل GC من المصرّف وربط SSA temporaries بالـRoot Maps هو نطاق P5.

## ما الجديد في v4 Alpha 5.post7

- `disarray roots --emit-c` يولّد helper لكل Safe Point: يستقبل قيم `DisValue` الحية، يكتبها في spill slots أولًا، ثم ينشر Root Map المناسبة.
- خطة JSON تسجل مسارات `return/trap/unreachable` وواجهات `pop/unwind` المطلوبة، وتوضح أن الحواف الداخلية إلى `catch` تحتفظ بإطار الجذور.
- الاختبارات تثبت ترتيب spill-before-map-update، وبقاء الكائن حيًا أثناء الجمع ثم جمعه بعد انتهاء حياته.
- لم يتم بعد دمج هذه الواجهات في MIR-native backend كامل؛ automatic GC ما زال معطلًا.

## ما الجديد في v4 Alpha 5.post6

- Runtime ABI v1.2: إضافة `dis_gc_root_update_map` لتبديل خريطة Safe Point للإطار المسجل دون تغيير أحجام أو ترتيب `DisValue` و`DisRootFrame`؛ واجهة v1.0 تظل متوافقة.
- Concrete managed layouts وواجهات C لـString وList وMap وClosure وIterator وError، مع تتبع المراجع والـfinalizers.
- تخزين UTF-8 length-delimited للـString ومفاتيح Map، مع رفض تسلسلات UTF-8 غير الصالحة.
- إحصاءات الذاكرة تشمل buffers الخارجية التي تملكها الكائنات.
- Native root maps تستخدم offsets متحققة المحاذاة والحدود داخل C activation records.
- إضافة `disarray roots prog.dis`: حساب liveness من MIR SSA وتوليد خرائط جذور عند safe points، مع احتساب Phi edges والحواف الاستثنائية.
- إخراج Root Maps بصيغة JSON أو C باستخدام `--emit-c`؛ الناتج يتضمن frame struct وتهيئة slots وpush/set-safepoint/pop helpers وdescriptors لكل نقطة آمنة.
- تحليل المراجع محافظ: القيم الديناميكية والـcaptures ونتائج الاستدعاء والـclosures والكائنات المحتملة تُعامل كمراجع قابلة للإدارة.
- واجهات C المولدة تستطيع تسجيل إطار ثابت وتبديل خريطته وقت التشغيل. الـbackend الإنتاجي لم يربط بعد كل SSA value بعملية spill آلية، ولذلك GC الإنتاجي ما زال غير مفعّل.
- التفاصيل في `docs/ROOT_MAPS_FROM_MIR_V1.md` و`docs/RUNTIME_ABI_V1.md` ونتائج post7 في `docs/PHASE4_VALIDATION_POST7.md` و`docs/PHASE4_POST7_REPORT_AR.md`.

## ما الجديد في v4 Alpha 5

- `disarray ir prog.dis`: عرض HIR v3 بصيغة JSON، مع source spans وsymbols وscopes وbindings وimports.
- HIR v3 يحتفظ بالتصريحات النوعية وتوقيعات الدوال وgeneric parameters، ويحمّل ملفات HIR v1/v2 مع ترحيلها إلى v3.
- صياغة `let value: int` و`fn identity<T>(value: T) -> T` مع list/map/union/optional types.
- `disarray analyze prog.dis`: فحص التهيئة والإسناد ومعاملات الدوال والإرجاع والاستيرادات المحلية قبل التشغيل.
- `disarray mir prog.dis`: تحويل HIR إلى MIR v1، وبناء CFG وSSA مع إحصائيات، أو `--no-ssa` لعرض CFG قبل ترقية المتغيرات.
- `disarray run-mir prog.dis`: تشغيل MIR عبر Reference Interpreter، مع safe policy افتراضيًا وحد أقصى للخطوات؛ استخدم `--policy full` فقط عند الحاجة وبقرار صريح.
- Reference Interpreter يدعم الدوال والـ recursion والـ closures وmap/filter/reduce والحلقات والمجموعات والاستيرادات وtry/catch، ويحوّل الخطأ إلى catch edge وقت التعليمة.
- Exception CFG normalized إلى كتل منفصلة لكل عملية محتملة الخطأ قبل SSA، حتى تشارك الحواف الاستثنائية في dominance وphi placement.
- Differential tests تقارن مخرجات MIR مع VM القديم على أمثلة المشروع التي لا تتطلب مكتبات اختيارية خارجية.
- Dominators وdominance frontiers وPhi nodes، short-circuit CFG، source/symbol metadata وclosure capture metadata.
- تشغيل VM وتحميل الوحدات يمران عبر HIR ثم جسر توافق مؤقت إلى المترجمات الحالية.
- نتائج post6: سجل الاختبارات في `docs/PHASE4_VALIDATION_POST6.md`.
- عقد توافق V3 في `docs/V3_COMPATIBILITY_V4.md` ومراجعة أمان P0 في `docs/P0_SECURITY_REVIEW.md`. مواصفات أولية في `docs/LANGUAGE_SPEC_V4.md` و`docs/IR_DESIGN_V4.md` و`docs/TYPE_ANALYSIS_V4.md` و`docs/MIR_DESIGN_V4.md` و`docs/MIR_RUNTIME_V4.md`.

التحليل لا يثبت سلامة البرنامج، وعدم ظهور خطأ لا يعني أن جميع حالات التشغيل آمنة.

---

## التثبيت

```bash
python -m pip install -e ".[dev]"
disarray version
```

أو من غير تثبيت:

```bash
python3 -m disarray.cli run prog.dis
```

---

## أول برنامج

```disarray
fn fib(n) {
  if n < 2 { return n }
  return fib(n - 1) + fib(n - 2)
}

let nums = [5, 3, 9, 1, 7]
print("مرتبة:", sorted(nums))
print("فيبوناتشي(10) =", fib(10))
```

```bash
disarray run hello.dis
disarray build hello.dis -o hello   # يحتاج gcc/cc
./hello
```

---

## كل أوامر CLI

| الأمر | الوصف |
|--------|--------|
| `disarray run prog.dis` | تشغيل على الـ VM |
| `disarray build prog.dis` | ترجمة لـ C + بناء ثنائي أصلي |
| `disarray build prog.dis --emit-c out.c` | شيفرة C فقط |
| `disarray build-js prog.dis` | ترجمة لـ JavaScript |
| `disarray compile prog.dis` | تصدير `.disb` (حروف) |
| `disarray runb prog.disb` | تشغيل ملف حروف |
| `disarray repl` | بيئة تفاعلية |
| `disarray check prog.dis` | فحص lint بدون تشغيل |
| `disarray ir prog.dis` | عرض v4 HIR بصيغة JSON |
| `disarray analyze prog.dis` | تحليل الأنواع في v4 |
| `disarray mir prog.dis` | إخراج MIR/CFG/SSA بصيغة JSON |
| `disarray mir prog.dis --no-ssa` | عرض CFG قبل تحويل SSA |
| `disarray roots prog.dis -o roots.json` | توليد Root Maps من liveness في MIR SSA |
| `disarray roots prog.dis --emit-c roots.c` | إخراج C frame layouts وRoot Map descriptors ودوال التسجيل والتبديل والإزالة |
| `disarray run-mir prog.dis` | تشغيل Reference Interpreter لـ MIR، مع safe policy افتراضيًا |
| `disarray fmt prog.dis` | تنسيق الكود |
| `disarray fmt --check prog.dis` | فحص التنسيق فقط |
| `disarray trace prog.dis` | تشغيل مع تتبع المكدس |
| `disarray bench` | قياس أداء مقابل Python |
| `disarray version` | رقم الإصدار |
| `disarray install <مجلد>` | تثبيت حزمة محلية |
| `disarray list` | عرض الحزم المثبتة |
| `disarray show <اسم>` | تفاصيل حزمة |
| `disarray uninstall <اسم>` | حذف حزمة |

### أعلام الأمان والعزل

تشتغل مع `run` / `runb` / `trace` / `repl` / `run-mir`:

| العلم | المعنى |
|--------|--------|
| `--safe` | اختصار لـ `--policy safe` |
| `--policy full\|safe\|readonly\|strict\|network` | مستوى العزل |
| `--allow-host DOMAIN` | دومين مسموح لـ HTTP (يتكرر) |
| `--allow-write PATH` | جذر مسموح للكتابة (يتكرر) |
| `--audit` | سجل عمليات حساسة على stderr |

```bash
disarray run --safe untrusted.dis
disarray run --policy strict pure.dis
disarray run --policy network --allow-host api.example.com app.dis
disarray run --policy network --allow-host api.example.com --allow-write ./out app.dis
```

| المستوى | shell/exec | HTTP | قراءة | كتابة |
|---------|------------|------|--------|--------|
| `full` | ✅ | ✅ | ✅ | ✅ |
| `safe` | ❌ | ❌ | ✅ | ❌ |
| `readonly` | ❌ | ❌ | ✅ | ❌ |
| `strict` | ❌ | ❌ | ❌ | ❌ |
| `network` | ❌ | allowlist | ✅ | داخل `--allow-write` فقط |

> **إدارة الأجهزة:** يوجد نموذج بروتوكول محلي تجريبي في `disarray.management` من الدفعة السابقة، دون Transport أو Agent. إدارة الأجهزة في الرؤية الحالية مقتصرة على التسجيل الظاهر والمصرح به والمهام المحددة والصلاحيات وسجل التدقيق؛ لا توجد قدرة تحكم خفي أو تجاوز للموافقة.

---

## ملفات مواصفات v4

- `docs/V4_VISION.md`: رؤية المنتج والمنظومة.
- `docs/ROADMAP_V4.md`: مراحل التطوير وبوابات الخروج.
- `docs/LANGUAGE_SPEC_V4.md`: مواصفة اللغة الأولية.
- `docs/IR_DESIGN_V4.md`: تصميم HIR v3.
- `docs/TYPE_ANALYSIS_V4.md`: حدود محلل الأنواع.
- `docs/MIR_RUNTIME_V4.md`: semantics وتنفيذ MIR المرجعي وحدوده.

---

## الوحدات والحزم

```disarray
# utils/math.dis
fn square(x) { return x * x }
```

```disarray
import "utils/math.dis"
print(square(5))
```

### مدير الحزم

```bash
# هيكل حزمة
# mypkg/package.json  →  { "name", "version", "main", "description" }
# mypkg/main.dis

disarray install ./mypkg
disarray list
```

```disarray
import "mypkg"    # يتحل من .disarray/packages/
```

المسار يُبحث صعودًا من ملف المشروع، ويدعم `DISARRAY_PATH`. تُرفض روابط `.disarray` و`packages` الرمزية، وكذلك جذر `DISARRAY_PATH` إذا كان رابطًا رمزيًا.

---

## الأنواع

`int` · `float` · `bool` · `null` · `str` · `list` · `map` · `function`

اللغة ديناميكية، لكن العمليات غير المتوافقة مثل `"نص" + 1` تُرفض وقت التشغيل برسالة واضحة ورقم السطر. محلل `analyze` في v4 يكتشف بعض هذه الحالات قبل التشغيل، لكنه ليس نظام أنواع ثابتًا مكتملًا.

---

## المكتبة القياسية (ملخص)

**أساسي:** `print` `input` `type` `str` `repr` `int` `float` `bool` `assert`

**قوائم/خرائط:** `len` `list` `dict` `append` `insert` `pop` `sorted` `sum` `min` `max` `range` `keys` `values` `items` `has` `get` `set` `remove` `map` `filter` `reduce`

**نصوص:** `upper` `lower` `trim` `replace` `split` `join` `contains` `starts` `ends` `find` `repeat`

**رياضيات:** `abs` `round` `sqrt` `floor` `ceil` `pow` `pi`

**وقت:** `now` `clock` `sleep` `format_time`

**JSON / CSV:** `json_parse` `json_stringify` `csv_parse` `csv_stringify`

**ملفات ومسارات:**  
`file_read` `file_write` `file_append` `file_exists` `file_list` `file_remove` `file_copy`  
`path_join` `path_basename` `path_dirname` `path_abs` `path_exists` `path_is_file` `path_is_dir` `mkdir`

**شبكة / نظام (حسب السياسة):** `http_get` `http_post` `shell` `exec_py` `getenv`

التفاصيل الكاملة في [REFERENCE.md](REFERENCE.md).

---

## مسارات التنفيذ

| المسار | الأمر | الاستخدام |
|--------|--------|-----------|
| VM | `disarray run` | تطوير، REPL، تتبع |
| Native C | `disarray build` | إنتاج مبدئي — قياس محلي للمجموعة الحالية: 1.61× على CPython في هذه البيئة فقط |
| JavaScript | `disarray build-js` | متصفح / Node |
| Letters | `disarray compile` / `runb` | توزيع كحروف |

---

## هيكل المشروع

```
disarray-lang/
  disarray/
    lexer.py parser.py compiler.py vm.py
    cbackend.py jsbackend.py encoder.py
    builtins.py packages.py policy.py modules.py
    cli.py formatter.py lint.py bench.py mir.py
    crt/                 # runtime C
  tests/                 # includes test_mir_v4.py
  examples/
  docs/SECURITY.md
  REFERENCE.md ROADMAP.md CHANGELOG.md
```

---

## الاختبار

```bash
python3 tools/run_tests.py
# أو
pytest
```

---

## حدود معروفة

- VM/C/JS لا تستهلك MIR حتى الآن؛ لا يوجد MIR interpreter أو codegen من MIR.
- exception edges في MIR محافظة على مستوى basic block وليست instruction-precise.
- backend C/JS: مفيش GC كامل (arena).
- `shell` / HTTP في الـ VM أساسًا.
- مفيش سجل حزم بعيد بعد — التثبيت من مجلد محلي.
- لا توجد حاليًا منصة لإدارة الأجهزة عن بُعد؛ التصميم المستقبلي موثق في `docs/V4_VISION.md`.
- سياسات العزل الحالية تخص VM ولا تحمي مخرجات C/JS، ولا تُعد بديلًا عن Sandbox نظام التشغيل.

---

## الوثائق

- [REFERENCE.md](REFERENCE.md) — القواعد والدوال
- [ROADMAP.md](ROADMAP.md) — الخطة التنافسية
- [CHANGELOG.md](CHANGELOG.md) — سجل الإصدارات
- [docs/V4_VISION.md](docs/V4_VISION.md) — الرؤية الجديدة للغة والمنظومة
- [docs/ROADMAP_V4.md](docs/ROADMAP_V4.md) — خارطة الطريق الجديدة
- [docs/BENCHMARKS.md](docs/BENCHMARKS.md) — منهجية ونتائج القياس المحلي
- [docs/MANAGED_DEVICES.md](docs/MANAGED_DEVICES.md) — نموذج أولي لمهام إدارة الأجهزة المصرح بها
- [docs/SECURITY.md](docs/SECURITY.md) — العزل والمخاطر

</div>