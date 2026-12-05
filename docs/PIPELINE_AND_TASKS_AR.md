# Disarray — خطة التنفيذ والـ Backlog

**مرجع الخطة:** أحدث مصدر كامل وصل في الأرشيف `4.0.0a5.post12`، وتاريخ تقاريره 10 نوفمبر 2026.  
**الحالة:** خطة تنفيذ مقترحة مبنية على هذا الـ snapshot؛ لم يتم التحقق من مستودع GitHub مباشر بعد.

## 1) نقطة البداية المثبتة

- النسخة المرجعية في الملفات: `4.0.0a5.post12`، وهي Alpha وليست إصدارًا مستقرًا.
- Frontend وHIR وType Analysis وMIR/CFG/SSA موجودة ضمن النطاق الموثق.
- Runtime ABI وManaged Heap وRoot Maps موجودة، لكن هذا لا يعني أن كل مسارات التنفيذ تستخدمها بأمان.
- Native MIR-to-C يدعم العمليات العددية وعمليات UTF-8 strings والفهرسة والتقطيع مع Root Maps ضمن شريحة تجريبية.
- Managed Lists وMaps ليست مدعومة بعد في Native MIR-to-C وفق تقرير post12.
- استدعاءات المستخدم والـ closures والـ builtins والـ globals/imports والـ exceptions وModule Entry لم تكتمل في هذا الـ backend.
- الإنتاج الحالي لـ VM وJavaScript ما زال يعتمد AST compatibility bridge؛ لم يكتمل نقلهما إلى MIR.
- WASM وSelf-hosting مراحل مستقبلية وليسا موجودين في النسخة المرفوعة.

### اختبار أعدت تشغيله في هذه الجلسة

| الأمر | النتيجة |
|---|---:|
| `python -m pytest -q --ignore=tests/test_native.py` | 225 passed |
| `python -m pytest -q tests/test_native.py` | 3 passed |

الاختباران نُفّذا منفصلين، كما يصف تقرير المشروع. لا أصفهما بأنهما تشغيل pytest واحد. بيئة التحقق المتاحة في هذه الجلسة: Python 3.13.5، pytest 9.0.2، GCC، Clang، Node.js 22.16.0.

## 2) الـ Pipeline العام

```text
P0  تثبيت مصدر الحقيقة + إعادة إنتاج الاختبارات + CI
 |
 v
P1  Managed List في Native MIR-to-C
 |
 v
P2  Managed Map في Native MIR-to-C
 |
 v
P3  إكمال Native MIR-to-C: calls / builtins / closures / globals / exceptions
 |
 +-------------------------+
 |                         |
 v                         v
P4  MIR-to-Bytecode VM     P5  MIR-to-JavaScript
 |                         |
 +------------+------------+
              v
P6  Cross-backend conformance + قرار إزالة AST bridge
              |
              v
P7  MIR optimization + قياسات أداء قابلة لإعادة الإنتاج
              |
       +------+------+
       |             |
       v             v
P8  Capability/OS   P9  Standard library parity
    security            بين backends
       |             |
       +------+------+
              v
P10 LSP / VS Code / Debugger / Profiler / Packaging
              |
              v
P11 Frameworks آمنة: Web + Defensive analysis + opt-in device inventory
              |
              v
P12 WASM backend + browser playground
              |
              v
P13 Self-hosting
```

الاعتماديات في الرسم تعني ترتيبًا هندسيًا مقترحًا، وليست جدولًا زمنيًا. يمكن تنفيذ التوثيق وCI وبعض أدوات الجودة بالتوازي مع P1.

## 3) تفاصيل المراحل وبوابات الخروج

### P0 — تثبيت الأساس وإعداد سير العمل

**الهدف:** منع التباس الإصدارات، وجعل كل تعديل قابلًا للتراجع والاختبار.

- تثبيت مستودع المصدر والفرع والـ commit الذي يمثل `post12`.
- مقارنة ملفات المصدر مع قوائم SHA256 وتفسير الاختلافات المعروفة قبل اعتماد baseline نهائي.
- إعادة تشغيل الاختبارات من clean checkout، ثم اختبار بناء wheel والتثبيت النظيف وتشغيل أمثلة CLI.
- إضافة GitHub Actions لتشغيل مجموعتي pytest منفصلتين، ثم فحص البناء على أكثر من إصدار Python ونظام تشغيل.
- اعتماد Pull Request لكل تغيير وعدم العمل مباشرة على الفرع الرئيسي.

**بوابة الخروج:** نسخة مصدر محددة، أوامر اختبار موثقة، وCI أخضر يمكن إعادة تشغيله.

### P1 — Managed Lists في Native MIR-to-C

**الهدف:** نقل القائمة من Reference Interpreter إلى Native MIR-to-C دون كسر سلامة الذاكرة.

1. كتابة مواصفة دقيقة لدلالات List الحالية من Reference Interpreter وV3: الإنشاء، الفهرسة، التعديل، التقطيع، الإضافة، الحذف، الطول، والتكرار.
2. ربط كل MIR operation بدلالتها في Runtime ABI و`disarray_objects.c`، وتحديد ما الذي يُعد safepoint.
3. تنفيذ managed allocation للقائمة مع spill للقيم الحية ونشر Root Map قبل أي تخصيص قد يشغّل GC.
4. تنفيذ القراءة والكتابة والفهرسة والتقطيع وفق الدلالات المثبتة.
5. تنفيذ عمليات التعديل والإضافة والحذف والطول والتكرار وفق العمليات الموجودة فعليًا في اللغة.
6. بناء اختبارات Native تقارن الناتج والأخطاء مع MIR Reference Interpreter، مع Auto-GC stress وASan/UBSan/Leak checks عند توفرها.

**بوابة الخروج:** كل عمليات List المعلنة مدعومة أو مرفوضة برسالة واضحة، ولا يوجد مسار تخصيص أو خروج يتجاوز Root Frame cleanup، ونتائج Native تطابق المرجع.

### P2 — Managed Maps في Native MIR-to-C

**الهدف:** نقل Map بعد استقرار List وملكية العناصر.

1. توثيق أنواع المفاتيح وسلوك hash/equality وترتيب iteration وسلوك المفتاح غير الموجود.
2. تحديد Runtime layout وطريقة tracing لمفاتيح وقيم Map.
3. تنفيذ allocation وget/set/contains/delete وفق دلالات اللغة الحالية.
4. تنفيذ iteration وعمليات المكتبة القياسية ذات الصلة إذا كانت جزءًا من المواصفة الحالية.
5. إضافة GC stress واختبارات تصادم hash والحالات الحدية ومقارنة النتائج بالمرجع.

**بوابة الخروج:** اختبارات Map كاملة، وسلامة المراجع الحية أثناء التخصيص، وتكافؤ النتائج والأخطاء.

### P3 — إكمال Native MIR-to-C

**الهدف:** دعم تدفق البرنامج الحقيقي، وليس الدوال العددية والنصوص فقط.

- Direct function calls وABI للوسائط والقيم المعادة.
- Builtins مع خريطة دعم معلنة.
- Closures وcaptures مع lifetime/rooting واضح.
- Globals وmodule entry وimports وفق semantics الحالية.
- Exception edges وcatch وunwind مع cleanup منظم لكل مسار خروج.
- Differential tests من ملفات `.dis` حتى النتيجة النهائية.

**بوابة الخروج:** conformance corpus يمر عبر Native، بما في ذلك nested calls وclosures وexceptions وGC stress. لا يُفعّل Auto-GC افتراضيًا قبل اجتياز كل بوابات Root Safety.

### P4 — MIR-to-Bytecode VM

- تصميم خريطة MIR-to-bytecode لكل opcode وterminator.
- تنفيذ code generation للـ functions والـ control flow وPhi lowering.
- وصل Runtime errors وsource locations وstack traces.
- مقارنة مخرجات VM الجديد مع MIR Reference Interpreter والـ VM القديم.

**بوابة الخروج:** تكافؤ corpus المتفق عليه وعدم تراجع توافق V3.

### P5 — MIR-to-JavaScript

- تحديد runtime contract بين MIR وJavaScript.
- تنفيذ lowering للأنواع والعمليات والحاويات والاستدعاءات والاستثناءات.
- توحيد دلالات النصوص وUnicode وimports.
- مقارنة نتائج JS مع المرجع وVM وNative للبرنامج نفسه.

**بوابة الخروج:** backend واضح الدعم، واختبارات تكافؤ، وعدم الاعتماد الخفي على AST bridge للميزات التي يُعلن دعمها من MIR.

### P6 — Conformance وإزالة AST bridge

- بناء مجموعة برامج مرجعية تغطي كل ميزات اللغة والأخطاء وUnicode والوحدات والحاويات.
- تشغيل البرامج نفسها على MIR Reference وVM وNative C وJavaScript.
- مقارنة return values وstdout وerrors وexit status.
- إبقاء AST bridge كمسار توافق إلى أن تمر كل الميزات المطلوبة.
- إصدار قرار موثق لإزالة الجسر أو الإبقاء عليه للميزات غير المنقولة.

**بوابة الخروج:** تقارير parity آلية، ولا توجد فجوة غير موثقة بين backends.

### P7 — Optimization وPerformance

- حفظ baseline للسرعة والذاكرة وحجم الملف التنفيذي ووقت الترجمة.
- إضافة constant folding وdead-code elimination ثم CSE، كل واحدة خلف اختبارات تكافؤ.
- قياس أثر كل تحسين مستقلًا؛ لا تُقبل أرقام أداء من workload واحد بوصفها حكمًا عامًا.
- إضافة regression threshold للمقاييس المستقرة.

### P8 — Capability Security وOS Isolation

- تعريف profiles بصلاحيات واضحة وdeny-by-default للمسارات الآمنة.
- توحيد سياسة الملفات والشبكة بين VM وNative وJS، واختبار حالات traversal وsymlink وredirect handling.
- فصل سياسة اللغة عن OS sandbox؛ policy داخل اللغة ليست عزلًا لعملية النظام.
- إضافة static analysis وdependency audit ومراجعة تهديدات مستقلة قبل وصف أي وضع بأنه آمن للإنتاج.

**نطاق مقبول:** تحليل ملفات وسجلات، فحص إعدادات وأصول مصرح بها، واختبارات محلية في بيئة يملكها المستخدم. لا يتضمن هذا المسار Agent خفيًا أو Beacon أو تنفيذ أوامر عامة على أجهزة بعيدة.

### P9 — Standard Library parity

- إنشاء جدول يوضح دعم كل API في VM وNative وJS، ثم WASM لاحقًا.
- توحيد `core`, `text`, `collections`, `math`, `json`, `csv`, `time`, `path`, `fs`.
- تأجيل `net`, `tls`, `process`, `async`, `concurrency` حتى تثبيت نموذج الصلاحيات والذاكرة والتزامن.
- كتابة اختبارات موحدة لكل API بدل اختبار backend واحد فقط.

### P10 — Developer Ecosystem

- LSP: diagnostics وcompletion وhover وgo-to-definition وrename.
- VS Code extension لصيغة `.dis` وتشغيل البرنامج وعرض الأخطاء.
- Debugger على VM: breakpoints وstep وstack inspection.
- Profiler وformatter وlint rules موحدة.
- Lockfile وpackage integrity وreproducible builds وإصدار حزم موثق.

### P11 — Frameworks ومنتجات مبنية على اللغة

تبدأ فقط بعد استقرار APIs الأساسية:

- Web framework لخدمات وتطبيقات الويب.
- Defensive analysis framework لتحليل logs وتهيئة الأنظمة وجرد أصول مصرح بها.
- Device inventory اختياري للأجهزة المسجلة بموافقة ظاهرة، بصلاحيات محددة وسجل تدقيق وإلغاء وصول.

لا نبني قناة تحكم خفية أو Remote Shell أو نظامًا ينفذ أوامر عامة على أجهزة الغير.

### P12 — WASM

- اختيار هدف WASI أو browser حسب المنتج المطلوب.
- تنفيذ backend من MIR بعد استقرار Runtime ABI وconformance.
- تشغيل واختبار الـ output في Wasmtime، ثم إعداد Browser playground.
- قياس الحجم وزمن البدء والأداء بدل افتراض التفوق على JavaScript.

### P13 — Self-hosting

- تثبيت Grammar ومواصفة اللغة والـ package system أولًا.
- كتابة أجزاء المترجم تدريجيًا بلغة Disarray.
- إعداد bootstrap: compiler مكتوب بـDisarray يُبنى أولًا بواسطة compiler الموجود، ثم يعيد بناء نفسه.
- مقارنة artifacts ونتائج الاختبارات في كل bootstrap cycle.

**بوابة الخروج:** إعادة بناء قابلة للتكرار، مع conformance كامل وإمكانية الرجوع إلى compiler مرجعي.

## 4) من يعمل ماذا؟

| المسؤول | ما يستطيع تنفيذه | ما لا يستطيع تنفيذه دونك أو دون خدمة |
|---|---|---|
| أنا — داخل المحادثة | قراءة ملفات المشروع، تحليل المعمارية، تعديل المصدر المرفوع، كتابة compiler passes والاختبارات والوثائق، تشغيل الاختبارات والبناء ضمن الأدوات المتاحة، مراجعة diffs، تجهيز ZIP/patch/PR draft | لا أرى ملفات جهازك المحلي، ولا أعرف آخر commit على GitHub دون ربطه أو إرسال المصدر، ولا أستطيع اعتماد سلوك غير محدد بدل قرارك |
| أنت | تحديد المستودع الصحيح، تأكيد صلاحياتك عليه، اتخاذ قرارات اللغة والتوافق، تشغيل البرنامج على جهازك، اختبار تجربة المستخدم، مراجعة وقبول التغييرات، تفعيل الصلاحيات المطلوبة | لا تحتاج إلى كتابة كل الكود بنفسك؛ المطلوب منك أساسًا الوصول والقرارات والتحقق الواقعي |
| GitHub بعد الربط | مستودع حي، Issues، Pull Requests، مراجعة التغييرات، قراءة Actions/CI، والتعامل مع الفروع والنشر ضمن الصلاحيات التي تمنحها | لا يثبت أن البرنامج يعمل على كل جهاز؛ يلزم runners مناسبة واختبار محلي للأجهزة الخاصة |
| GitHub Actions | تشغيل tests/build/lint آليًا عند push أو PR، ومصفوفة Python/OS عند إعدادها | لا يختبر سلوكًا لم نكتب له اختبارات، ولا يعوض الاختبار اليدوي |
| VS Code على جهازك | تجربة المحرر وامتداد اللغة محليًا واختبار diagnostics والتشغيل | يلزمه تثبيت محلي ومراجعتك لتجربة الاستخدام |

## 5) الخدمة التي أوصي بربطها أولًا

**GitHub فقط كبداية.** لا حاجة لإضافة Linear أو خدمة إدارة ثانية الآن؛ GitHub يجمع المصدر والمهام والمراجعات وCI.

- Repository: النسخة الرسمية من الكود.
- Issues: كل Task لها وصف ومعيار قبول ومسؤول.
- Projects: لوحة Board + Roadmap مرتبطة بالـ Issues وPull Requests. يدعم GitHub Projects العرض كجدول أو Board أو Roadmap وتخصيص الحقول والأتمتة. [المصدر الرسمي](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)
- Pull Requests: مراجعة كل تغيير قبل دمجه.
- Actions: تشغيل الاختبارات والبناء آليًا، ويمكن إعداد مصفوفة لإصدارات Python وأنظمة تشغيل متعددة. [وثائق CI الرسمية](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)

**ما أحتاجه منك لربط العمل بالمستودع الحقيقي:**
1. إكمال ربط GitHub من واجهة ChatGPT.
2. إرسال رابط المستودع الصحيح (owner/repository) وتحديد الفرع المعتمد.
3. تأكيد أن المستودع الذي ستربطه هو مشروع Disarray الذي تريد تعديله.

لا ترسل كلمات مرور أو مفاتيح API أو tokens داخل المحادثة.

## 6) ما أستطيع تنفيذه الآن دون أي ربط

- استكمال P1 في نسخة الملفات التي أرسلتها: تحليل List semantics، كتابة التصميم، تنفيذ الكود والاختبارات في نسخة عمل، ثم إعادة تشغيل الاختبارات.
- تنفيذ P2 وما بعده في نفس نسخة العمل عندما تكتمل بوابات المرحلة السابقة.
- إعداد workflow وIssue templates وPull Request template.
- إخراج patch أو ZIP بالتعديلات وملاحظات كل تغيير.
- البحث في الوثائق الرسمية الحديثة عند الحاجة.

**الحد الحالي:** أعمل على snapshot المرفوع هنا، لا على مستودعك البعيد. لذلك لن أقول إن التعديلات وصلت إلى GitHub أو إلى جهازك إلا بعد تنفيذ ذلك والتحقق منه.

## 7) ما أحتاجه منك أثناء التطوير

- رابط المستودع والفرع الصحيحان.
- قراراتك عندما تتعارض المحافظة على توافق V3 مع تصميم جديد.
- قبول أو رفض أي تغيير يؤثر على syntax أو semantics أو public API.
- تشغيل النسخة على جهازك عندما نصل إلى اختبار النظام/المحرر، وإرسال log الخطأ إن ظهر.
- موافقتك قبل دمج PR أو إصدار نسخة عامة.

لا يلزم أن تختار كل ميزة مستقبلية الآن. سنمشي Task واحدة في كل مرة، ونغلقها باختبار ونتيجة واضحة.

## 8) تعريف Done لكل Task

لا تُغلق أي Task لمجرد أن الكود كُتب. يجب أن تحتوي على:

1. وصف المشكلة والسلوك المتوقع.
2. كود وتغييرات محددة النطاق.
3. اختبارات regression للحالات الطبيعية والحدية والفشل.
4. مقارنة مع Reference Interpreter أو backend مرجعي عند الحاجة.
5. نتيجة tests قابلة لإعادة التشغيل.
6. تحديث التوثيق وSupport Matrix.
7. مراجعة diff وعدم ترك TODO غير معلن.
8. موافقة المستخدم قبل دمج تغيير كاسر للتوافق.

## 9) أول 5 مهام نبدأ بها

1. `DIS-001` تثبيت رابط المستودع والفرع الصحيح (أنت + أنا).
2. `DIS-002` تثبيت baseline post12 والـ hashes (أنا، مع حسم أي ملفات متعارضة معك).
3. `DIS-003` تجهيز GitHub Actions وتشغيلها (أنا أكتبها؛ GitHub يشغلها بعد الربط).
4. `DIS-101` استخراج List semantics الحالية من Reference Interpreter وV3 (أنا).
5. `DIS-102` كتابة تصميم List layout وRoot Map / Safepoint contract قبل أي تعديل في Native C (أنا، وتوافق أنت على الدلالات العامة عند وجود قرار لغوي).

**لا نبدأ Map أو WASM الآن.** الأولوية الأولى هي Managed List في Native MIR-to-C، لأنها الخطوة التالية المحددة في تقرير post12.