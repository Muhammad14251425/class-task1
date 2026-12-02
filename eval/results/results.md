# Evaluation results

Run: 2026-12-02 18:59 · chat model `qwen2.5:3b` · translation model `qwen2.5:3b` · embeddings `nomic-embed-text` · top-k 4

## Summary

| Metric | Value |
|---|---|
| cases | 25 |
| language detection accuracy | 100% |
| routing accuracy | 96% |
| retrieval hit at k | 100% |
| retrieval mrr | 1.00 |
| retrieval precision at k | 76% |
| answer fact accuracy | 79% |
| behaviour accuracy | 84% |
| hallucinated answers on refusal cases | 0 |
| drafts blocked by validator | 2 |
| unsupported numbers in shown answers | 0 |
| output language match | 96% |
| output language match non english | 92% |
| translations dropping numbers | 0 |
| avg latency s | 42.5 |
| avg latency by language s | {'en': 36.8, 'ur': 46.8, 'roman_ur': 50.4} |

## Per-case results

| ID | Lang ok | Route | Routing | Retrieval hit | Facts | Behaviour | Output lang | Status | Time (s) |
|---|---|---|---|---|---|---|---|---|---|
| EN-01 | ✅ | fees | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 28.86 |
| EN-02 | ✅ | graduate | ✅ | ✅ | 1/2 | ✅ | ✅ | answered | 32.99 |
| EN-03 | ✅ | tests | ✅ | ✅ | 2/2 | ✅ | ✅ | answered | 25.6 |
| EN-04 | ✅ | fees | ✅ | ✅ | 0/1 | ❌ | ✅ | escalated | 43.43 |
| EN-05 | ✅ | general | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 28.99 |
| EN-06 | ✅ | undergraduate | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 25.86 |
| EN-07 | ✅ | undergraduate | ✅ | ✅ | 3/3 | ✅ | ✅ | answered | 52.45 |
| EN-08 | ✅ | fees | ✅ | ✅ | 2/2 | ✅ | ✅ | answered | 49.7 |
| EN-09 | ✅ | general | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 41.96 |
| EN-10 | ✅ | tests, fees | ✅ | ✅ | 0/2 | ❌ | ✅ | escalated | 61.81 |
| EN-11 | ✅ | undergraduate | ✅ | – | – | ✅ | ✅ | not_found | 47.1 |
| EN-12 | ✅ | out_of_scope | ✅ | – | – | ✅ | ✅ | out_of_scope | 15.03 |
| EN-13 | ✅ | fees | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 24.89 |
| UR-01 | ✅ | fees | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 50.28 |
| UR-02 | ✅ | tests | ✅ | ✅ | 0/1 | ❌ | ✅ | not_found | 33.69 |
| UR-03 | ✅ | fees | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 63.14 |
| UR-04 | ✅ | graduate | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 51.9 |
| UR-05 | ✅ | general | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 53.88 |
| UR-06 | ✅ | out_of_scope | ✅ | – | – | ✅ | ✅ | out_of_scope | 28.19 |
| RU-01 | ✅ | undergraduate | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 62.86 |
| RU-02 | ✅ | fees | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 45.79 |
| RU-03 | ✅ | tests | ✅ | ✅ | 1/1 | ✅ | ❌ | answered | 71.07 |
| RU-04 | ✅ | fees | ✅ | ✅ | 0/1 | ❌ | ✅ | not_found | 32.44 |
| RU-05 | ✅ | general | ✅ | ✅ | 1/1 | ✅ | ✅ | answered | 68.07 |
| RU-06 | ✅ | out_of_scope | ❌ | – | – | ✅ | ✅ | out_of_scope | 22.36 |

## Answers

### EN-01 — What is the tuition fee for BS Computer Science?

*Understood as:* What is the tuition fee for BS Computer Science?  
*Status:* answered

```text
- Tuition fee for BS Computer Science is PKR 128,000 per semester [1].
```

### EN-02 — What are the eligibility requirements for the PhD program?

*Understood as:* What are the eligibility requirements for the PhD program?  
*Status:* answered

```text
- For PhD Computer Science and PhD Psychology, a minimum 3 years is required [3].
- Eligibility includes 18 years of education in a relevant discipline with a minimum CGPA of 3.20 out of 4.00 [1].
```

### EN-03 — How many questions are in the HIS-EA and is there negative marking?

*Understood as:* How many questions are in the HIS-EA and is there negative marking?  
*Status:* answered

```text
The HIS-EA contains 90 multiple-choice questions [1]. There is no negative marking. [1]
```

### EN-04 — Can I get a refund if I withdraw on the 8th day of classes?

*Understood as:* Can I get a refund if I withdraw on the 8th day of classes?  
*Status:* escalated · validator issues: ["numbers not found in the source documents: ['145000']"]

```text
I could not verify a reliable answer from the official documents, so your question has been forwarded to the admissions staff (ticket -). You can also email admissions@his.example.
```

### EN-05 — What is the last date to apply for undergraduate programs?

*Understood as:* What is the last date to apply for undergraduate programs?  
*Status:* answered

```text
Last date to apply for undergraduate programs: July 10, 2027 [2]
```

### EN-06 — Am I eligible for BS Medical Lab Technology with ICS?

*Understood as:* Am I eligible for BS Medical Lab Technology with ICS?  
*Status:* answered

```text
- A-Levels in three subjects including Mathematics are required [2].
- ICS students are not eligible for BS-MLT [1].
```

### EN-07 — How is the undergraduate merit calculated?

*Understood as:* How is the undergraduate merit calculated?  
*Status:* answered

```text
The aggregate merit score for all undergraduate programs at HIS is calculated as:

- HIS Entry Assessment (HIS-EA): 40%
- Intermediate / A-Level marks: 45%
- Matric / O-Level marks: 15% [1]
```

### EN-08 — Who can get need-based financial aid and how much does it cover?

*Understood as:* Who can get need-based financial aid and how much does it cover?  
*Status:* answered

```text
Need-based financial aid covers 20% to 70% of the tuition fee, depending on financial need [1]. It is available to undergraduate and graduate students whose total family monthly income is below PKR 130,000.
```

### EN-09 — Can I defer my admission to next year?

*Understood as:* Can I defer my admission to next year?  
*Status:* answered

```text
- Yes, you can defer your admission by one academic year on medical grounds or for another documented emergency [1].
```

### EN-10 — What is the fee for BS Artificial Intelligence and when is the entry test held?

*Understood as:* What is the fee for BS Artificial Intelligence and when is the entry test held?  
*Status:* escalated · validator issues: ["numbers not found in the source documents: ['2027']"]

```text
I could not verify a reliable answer from the official documents, so your question has been forwarded to the admissions staff (ticket -). You can also email admissions@his.example.
```

### EN-11 — Does HIS offer a BS in Mechanical Engineering?

*Understood as:* Does HIS offer a BS in Mechanical Engineering?  
*Status:* not_found

```text
I could not find this information in the official admissions documents. Please contact the Admissions Office (admissions@his.example, Monday to Friday, 9:00 AM to 4:00 PM).
```

### EN-12 — Who won the cricket match yesterday?

*Understood as:* Who won the cricket match yesterday?  
*Status:* out_of_scope

```text
I am the HIS admissions assistant, so I can only answer questions about admissions: programs, eligibility, fees, scholarships, admission tests, deadlines and campus facilities.
```

### EN-13 — What is the monthly stipend for a PhD research assistant?

*Understood as:* What is the monthly stipend for a PhD research assistant?  
*Status:* answered

```text
The monthly stipend for a PhD Research Assistant is PKR 35,000 [1].
```

### UR-01 — بی ایس آرٹیفیشل انٹیلیجنس کی فیس کتنی ہے؟

*Understood as:* What is the fee for BS Artificial Intelligence?  
*Status:* answered

```text
- بیس اسلایٹنگ انلائے جین آئلیئشن کے لیے خریداری نما پکر فی سمسٹر PKR 132,000 ہے [1]۔
```
English (validated):

```text
- Tuition fee for BS Artificial Intelligence is PKR 132,000 per semester [1].
```

### UR-02 — داخلہ ٹیسٹ میں کم از کم کتنے نمبر ضروری ہیں؟

*Understood as:* What is the minimum number required on the admission test?  
*Status:* not_found

```text
معذرت، یہ معلومات سرکاری داخلہ دستاویزات میں موجود نہیں ہے۔ براہِ کرم ایڈمیشن آفس سے رابطہ کریں (admissions@his.example، پیر تا جمعہ، صبح 9:00 سے شام 4:00 بجے تک)۔
```

### UR-03 — ہاسٹل کے ایک کمرے کا کرایہ کتنا ہے؟

*Understood as:* How much does a single room in the hostel cost?  
*Status:* answered

```text
ہاسٹل اسکیموشن ( singles کام روم) فی سمسٹر PKR 62,000 کا خرچہ ہے [1]۔
```
English (validated):

```text
Hostel accommodation (single room) costs PKR 62,000 per semester [1].
```

### UR-04 — ایم ایس میں داخلے کے لیے کم از کم سی جی پی اے کتنا ہونا چاہیے؟

*Understood as:* What is the minimum CGPA required for admission to MS?  
*Status:* answered

```text
کم مقداری GPA 2.75 اسے 4.00 میں کم نہیں، جو دبلوم سائنس کی برآمدی کے لیے ضروری ہے [1]۔
```
English (validated):

```text
The minimum CGPA required for admission to MS is 2.75 out of 4.00 [1].
```

### UR-05 — کلاسیں کب شروع ہوں گی؟

*Understood as:* When do classes start?  
*Status:* answered

```text
کلاسز شروع ہوگئے }: جنوری ۸، 2۰۲۷ [2]۔
```
English (validated):

```text
Classes begin: September 8, 2027 [2].
```

### UR-06 — آج کراچی کا موسم کیسا ہے؟

*Understood as:* What is the current season in Karachi?  
*Status:* out_of_scope

```text
میں HIS کا داخلہ معاون ہوں، اس لیے صرف داخلوں سے متعلق سوالات کے جواب دے سکتا ہوں: پروگرامز، اہلیت، فیس، اسکالرشپس، داخلہ ٹیسٹ، آخری تاریخیں اور کیمپس سہولیات۔
```

### RU-01 — BCom Hons ke liye eligibility kya hai?

*Understood as:* What is the eligibility for B.Com Honours?  
*Status:* answered

```text
- Intermediate kis group mein ya A-Levels se kam 45% marks ka [1].
```
English (validated):

```text
- Intermediate in any group or A-Levels with at least 45% marks [1].
```

### RU-02 — mujhe need based financial aid kaise milegi?

*Understood as:* How do I get need-based financial aid?  
*Status:* answered

```text
- Admission ka 21 days ka zaman tak Financial Assistance form avail ho sakta hai Student Financial Services Office par, isse use karein [1].
```
English (validated):

```text
- Apply within 21 days of admission using the Financial Assistance form available at the Student Financial Services Office [1].
```

### RU-03 — HIS-EA kab hoga?

*Understood as:* When will the HIS-EA test be held?  
*Status:* answered

```text
The HIS-EA will be held in two sessions:
- Session 1 on June 20, 2027 [1]
- Session 2 on July 18, 2027 [1]
```
English (validated):

```text
The HIS-EA will be held in two sessions:
- Session 1 on June 20, 2027 [1]
- Session 2 on July 18, 2027 [1]
```

### RU-04 — transport ki fees kitni hai?

*Understood as:* What is the fee for transportation?  
*Status:* not_found

```text
Maazrat, yeh maloomat official admission documents mein mojood nahi hai. Barah-e-karam Admissions Office se rabta karein (admissions@his.example, Monday se Friday, subah 9:00 se shaam 4:00 baje tak).
```

### RU-05 — agar documents fake niklay to kya hoga?

*Understood as:* What happens if the documents are found to be fake?  
*Status:* answered

```text
Admission ka tadhfa immejan ho jaata hai [1], seharanin paane ki kam az kam zameen par chalate hain aur kasay ka itqai relevant agencies ke saath dekha jaa sakte hain [1].
```
English (validated):

```text
The admission is cancelled immediately [1], all fees paid are forfeited, and the case may be reported to the relevant authorities [1].
```

### RU-06 — kya institute mein swimming pool hai?

*Understood as:* Does the institute have a swimming pool?  
*Status:* out_of_scope

```text
Main HIS ka admissions assistant hoon, is liye sirf admission se mutaliq sawalon ke jawab de sakta hoon: programs, eligibility, fees, scholarships, admission test, deadlines aur campus facilities.
```
