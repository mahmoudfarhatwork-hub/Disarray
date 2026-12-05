# تقرير P5 — دعم List في MIR-to-C

**النطاق:** شريحة أولى من دعم القوائم المُدارة في Native MIR-to-C.

## ما أُضيف

- إنشاء قائمة مُدارة من تعليمة MIR `make_list` عبر Runtime ABI.
- قراءة عنصر بواسطة `get_index` وكتابة عنصر بواسطة `set_index`.
- دعم الفهارس السالبة بنفس semantics المرجع: `-1` هو العنصر الأخير.
- رفض bool وغير الأعداد كفهرس، وإرجاع status منفصل للفهرس خارج النطاق.
- توصيل العملية بخطة Root Maps: تُنشر قيم عناصر القائمة الحية قبل تخصيص كائن القائمة.
- اختبار C11 فعلي يفعّل Auto-GC بعتبة منخفضة ويتحقق من بقاء النص المُدار داخل القائمة.

## حدود الشريحة

هذه ليست تغطية كاملة لـList. ما زالت استدعاءات builtins مثل `append` و`insert` و`pop`، والتكرار والـiterator، وعمليات slicing، وMIR-to-JS وVM migration خارج النطاق. لا يوجد ادعاء بتكافؤ جميع backends.

## التحقق المحلي

- الاختبارات المستهدفة: **42 passed** (MIR C backend، managed strings، Root Maps، MIR runtime).
- مجموعة المشروع الكاملة بعد إضافة الاختبار: **229 passed** في تشغيل واحد.
- البناء باستخدام C11 strict warnings: `-std=c11 -Wall -Wextra -Werror -pedantic`.

الخطوة التالية: توسيع List إلى builtins/iterators ثم Map، مع اختبارات parity قبل إعلان الاكتمال.
