# تحليل طلب الوجبات
ضع الملفات الأصلية في `data/raw` محليًا فقط. من جذر المستودع نفّذ:

```bash
pip install -r requirements.txt
python notebooks/validate_data.py data/raw
python notebooks/analysis.py
```

التقرير في `reports/report.md`، والرسوم وجداول النتائج في `reports`. يمكن تشغيل الدفتر كذلك إذا كان مسار العمل جذر المستودع. لا تنشر البيانات الخام. قبل التسليم انشر المستودع العام وأكمل سجل اختبارات Copilot الفعلية.
