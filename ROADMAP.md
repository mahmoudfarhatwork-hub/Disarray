> **ملاحظة أرشيفية:** هذه خارطة طريق تاريخية لمرحلة v3، وليست الخطة المعتمدة حاليًا. بعض الحالات والأهداف المذكورة فيها أصبحت قديمة أو لم تعد تعكس حالة الكود. المرجع الحالي هو [رؤية Disarray 4.0](docs/V4_VISION.md) و[خارطة طريق v4](docs/ROADMAP_V4.md).

---

# خارطة الطريق التنافسية — Disarray

<div dir="rtl">

الهدف المعلن: **تتغلب على Python، وتتفوق على HTML/JS في المتصفح، وتتفوق على Java
المترجم.**

الوثيقة دي بتقول بصراحة: فين إحنا دلوقتي، فين التربة أضعف من المنافسين، وإيه
الخطوات المتبقية بالأرقام.

---

## 1. فين إحنا دلوقتي (v3.0.0)

| المسار | الحالة | ملاحظة |
| --- | --- | --- |
| مُصرِّف C أصلي | ✅ | أسرع من CPython بـ 2.4×–2.7× على المقاييس الحالية |
| VM بايت‌كود | ✅ | مرجع تنفيذي + REPL + debugger-friendly |
| نظام أنواع | ✅ | int/float/bool/null/str/list/map/function |
| Closures + recursion + try/catch | ✅ | |
| مكتبة قياسية | ⚠️ جزئي | نصوص/رياضيات/JSON/ملفات — ناقصها نظام وحدات وتواريخ |
| GC في backend C | ❌ | الذاكرة بتفضل محجوزة لآخر البرنامج (arena) — M2 |
| Map بـ hash | ✅ | hash table (chaining) — بحث O(1) |
| نظام وحدات (import) | ✅ | شغّال في VM و C و JS |
| أدوات (LSP, formatter, debugger) | ⚠️ | formatter + trace موجودين — LSP ناقص |
| WASM / المتصفح | ⚠️ | **backend JS موجود** (runtime 16KB) — WASM لسه M1 |
| توسع (threads) | ❌ | |

## 2. تحليل المنافسين

### 🐍 Python (CPython)

**ليه بيكسب دلوقتي:** مكتبة ضخمة، نضج، ecosystem، multithreading (GIL لكن
موجود)، أدوات مجتمعية.

**إيه نقاط ضعفه الحقيقية اللي نقدر نضرب فيها:**
1. **سرعة**: عندنا 2.4×–2.7× أسرع في loops وعمليات النصوص. لو وصلنا لـ hash maps
   وGC محترمين، الفرق بيكبر أكتر (Python's dict/list ops بطيئة).
2. **البداية**: `python script.py` بياخد ~30ms لتهيئة الـ runtime. برنامجنا
   الأصلي بيبدأ في **~1ms** (ملف تنفيذي 53KB).
3. **حجم الذاكرة**: CPython بيحجز ~10MB RSS وقت التشغيل. برنامجنا الأصلي بيشتغل
   في أقل من 1MB.
4. **GIL**: بايثون بيسرّع thread واحد بس. لو عملنا data parallelism حقيقي،
   هنتبoxidate أي كود بايثون بيشتغل على threads.

**إيه اللي ناقصنا عشان نتفوّق فعلاً:**
- مكتبة قياسية بنفس العمق (strings advanced, dates, itertools, pathlib).
- نظام وحدات + مدير حزم (`pip` equivalent).
- أدوات: LSP, formatter, debugger, packaging.
- GC + hash maps ( performance + memory).

### 🌐 HTML / JavaScript في المتصفح

**المعركة الحقيقية في المتصفح، مش على السيرفر.**(html/JS مش "لغة"، دي منصة.)

**نقاط ضعف JS في المتصفح:**
1. **البداية**: حتى أبطأ bundle بياخد عشرات الـ ms. WASM بيكمل في لحظات.
2. **الحجم**: أي تطبيق JS بيحتاج runtime + bundler. WASM ممكن يبقى كله < 100KB.
3. **السلامة**: JS ما عندوش أنواع وقت التشغيل.

**سلاحنا الأقوى:** **backend WASM**. لو ترجمنا Disarray → WASM (عبر clang
أو Rust backend)، يبقى عندنا:
- برنامج في المتصفح بحجم ~50–150KB (من غير أي runtime كبير).
- سرعة قريبة من الأصلية.
- بداية فورية.

الخطوة الحرجة: **مكتبتنا القياسية لازم تبقى WASM-compatible** (من غير ملفات
وشبكة) — ودي شغل حقيقي.

### ☕ Java (JVM)

**نقاط ضعف Java الحقيقية:**
1. **بداية البرنامج**: حتى برنامج Hello World بياخد ~100ms (JVM).
2. **الحجم**: JRE = ~50MB+ (هل Wasm/Images أصغر بـ 40×).
3. **بناء الوقت**: `javac` بطيء.

**سلاحنا:**
- **AOT حقيقي**: مفيش JIT، مفيش warmup — سرعة مستقرة من أول millisecond.
- **حجم ثنائي**: ~50KB مقابل JRE بـ 50MB.
- **بداية فورية**: مناسب للـ CLI tools والـ serverless.

عشان نتفوّق على Java في enterprise لازم: نظام وحدات، GC، tooling، وتوازي.

## 3. المراحل (من خطة المشروع الأصلية)

| المرحلة | الحالة | ملاحظة |
| --- | --- | --- |
| 1. الاستقرار الأساسي | ✅ مكتملة | 77 اختبار، أخطاء بالسطر، مرجع، linter، versioning |
| 2. نظام الأنواع والبنى | ✅ مكتملة | int/float/bool/null/list/map + فحص صارم |
| 3. المكتبة القياسية | ✅ جزئي | نصوص/رياضيات/JSON/ملفات — ناقص وحدات وتواريخ |
| 4. الأداء | ✅ متقدّمة | مُصرِّف C أصلي + benchmarks (الهدف: WASM بعدين) |
| 5. الأمان الدفاعي | ✅ مكتملة | `--safe` + توثيق مخاطر |
| 6. الأدوات | ⚠️ جزئي | REPL + lint + Playground — ناقص LSP/formatter/debugger |
| 7. التوزيع والنشر | ✅ | pyproject، pip install، حزمة |
| 8. المجتمع والأمثلة | ⚠️ | أمثلة أساسية + دروس مطلوبة |

## 4. المعالم القادمة (بالترتيب)

### M1 — v3.2: backend WebAssembly (الأهم تنافسيًا)
- مُصرِّف WASM (نبدأ بـ clang: نفس الـ C backend → `wasm32`).
- مكتبة قياسية WASM-safe (بدون ملفات/شبكة) + `sys`-mini.
- Playground جديد: تحميل < 150KB، بدون Pyodide (الـ backend JS الحالي
  بيغطّي نص الطريق ده — ناقصه مُصرِّف في المتصفح).
- **هدف قابل للقياس**: برنامج Disarray في المتصفح يبدأ أسرع من JS bundle
  مكافئ، والحجم أقل 10× من Pyodide.

### M2 — v3.3: الذاكرة والبيانات
- GCMark-and-sweep في backend C (أو reference counting + cycle collector).
- `map` تتحوّل لـ hash table.
- نوع `vector` (قائمة رقمية سريعة) + `bytes`.
- **هدف**: ذاكرة أقل من CPython في نفس البرنامج، وب speeds أعلى 2× على map ops.

### M3 — v3.4: النظام والتوزيع
- `import` / `module` + مدير حزم (`disarray install`).
- مكتبة قياسية موسّعة: نصوص Unicode، تواريخ، path، itertools.
- **هدف**: برنامج " utilities " حقيقي بيشتغل زي سكريبت Python.

### M4 — v3.5: الأدوات
- LSP server (إكمال، تعريف، go-to-definition) + امتداد VS Code.
- مُنسّق كود (formatter) + diagnostic.
- Debugger: breakpoints + stepping على الـ VM.

### M5 — v4.0: التوازي
- `thread` / `task` في backend C (pthread) وفي WASM (shared memory).
- **هدف**: كود parallel في Disarray يبقى أسرع 4×+ من كود Python threads
  على نفس الـ workload (لأن GIL).

### M6 — v5.0: الاستقلالية (Self-hosting)
- كتابة مُصرِّف Disarray بلغة Disarray نفسها (bootstrapping).
- **هدف**: أكبر دليل على نضج اللغة — recompile-the-world.

## 5. جدول الأهداف التنافسية (قابل للقياس)

| المقياس | CPython | Java | هدف Disarray |
| --- | --- | --- | --- |
| وقت البداية (Hello World) | ~30ms | ~100ms | **< 2ms** ✅ (native) |
| حجم الـ runtime | ~10MB | ~50MB (JRE) | **~50KB** ✅ (native) |
| loop حسابي | 1.0× | 0.6× | **0.55×** ✅ (native) |
| نصوص (دمج) | 1.0× | 0.8× | **0.05×** ✅ (native) |
| Startup في المتصفح | 10MB+ (Pyodide) | n/a | **< 150KB** ⏳ M1 |
| عدد الخيوط الحقيقية | 1 (GIL) | متعدد | **متعدد** ⏳ M5 |

## 6. مخاطر بصراحة

1. **مكتبة CPython ضخمة** — مش هندافسها سطر بسطر. لازم نركّز على
   programmer-experience مش على عدد الدوال.
2. **نضج الأدوات**: Python عندها 15 سنة ecosystem. ده أطول طريق.
3. **WASM vs JS**: المتصفحات بتنفّذ JS أسرع من WASM في حسابات الـ DOM —
   لازم نركّز على الـ compute-heavy.
4. **حجم الفريق**: المشروع ده بيتطوّر لوحده — النطاق لازم يفضل منضبط.
5. **WASM toolchain**: مفيش Rust toolchain في البيئة الحالية — clang
   مع `--target=wasm32` هو المسار المتاح.

## 7. قاعدة القرار

كل معلم في الجدول ده لازم يكون **قابل للقياس بأمر واحد**:

```bash
disarray bench          # مقارنة الأداء
python3 tools/run_tests.py   # الصحة
```

أي ميزة مش بتقيسش تحسين، مش feature — feature طلب.

</div>