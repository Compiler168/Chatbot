# Comprehensive 50+ Test Verification Report - University of Layyah AI Chatbot

## Test Execution Summary

- **Status**: FAILURE
- **Tests Run**: 56
- **Passed**: 34
- **Failed**: 22

## Individual Test Case Results

### ✅ PASS - [General] Full Name

---
### ✅ PASS - [General] Location

---
### ✅ PASS - [General] VC Name

---
### ✅ PASS - [General] Website

---
### ✅ PASS - [General] Tagline

---
### ✅ PASS - [Faculties] Faculty Count

---
### ✅ PASS - [Faculties] Faculty List

---
### ❌ FAIL - [Faculties] Department Count
**Error Details:**
```python
Missing expected keyword: '21'. Response: ### 🎓 Pa at University of Layyah

This program is offered under **BS (4-Years) Programs**.

**Eligibility Criteria:**
Intermediate or Equivalent with at least 45% marks
Merit Calculation Formula (30% Matric + 70% Intermediate Weightage)

💡 **Tip:** You can also ask me about the *fee structure* for Pa!
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: '21'. Response: ### 🎓 Pa at University of Layyah

This program is offered under **BS (4-Years) Programs**.

**Eligibility Criteria:**
Intermediate or Equivalent with at least 45% marks
Merit Calculation Formula (30% Matric + 70% Intermediate Weightage)

💡 **Tip:** You can also ask me about the *fee structure* for Pa!

```

---
### ✅ PASS - [Faculties] Dean Computing

---
### ❌ FAIL - [Faculties] Veterinary Faculty
**Error Details:**
```python
Missing expected keyword: 'Veterinary'. Response: Department of Computer Engineering – Faculty Members

• Professor Muhammad Amjad — Dean, Faculty of Engineering(https://iub.edu.pk/author/Muhammad.Amjad)
• Engr. Dr. Muhammad Faheem Khalil Paracha — Incharge Computer Engineering Program, Lecturer (PhD)(https://dce.ul.edu.pk/faheem-profile.html)
• Engr. Ghulam Qadir — Lecturer (MS Software Engineering)(https://dce.ul.edu.pk/ghulam-profile.html)
• Engr. Faria Malik — Lecturer (MS Computer Engineering)(https://dce.ul.edu.pk/faria-profile.html)
• Engr. Amjad Riaz — Lecturer (MS Electrical Engineering – Telecommunication & Networks)(https://dce.ul.edu.pk/amjad-profile.html)
• Engr. Rameez Farooq — Lecturer (MSc Computer System Engineering)(https://dce.ul.edu.pk/rameez-profile.html)
• Engr. Muhammad Bilal — Lecturer (MS Computer Engineering)(https://dce.ul.edu.pk/bilal-profile.html)

Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'Veterinary'. Response: Department of Computer Engineering – Faculty Members

• Professor Muhammad Amjad — Dean, Faculty of Engineering(https://iub.edu.pk/author/Muhammad.Amjad)
• Engr. Dr. Muhammad Faheem Khalil Paracha — Incharge Computer Engineering Program, Lecturer (PhD)(https://dce.ul.edu.pk/faheem-profile.html)
• Engr. Ghulam Qadir — Lecturer (MS Software Engineering)(https://dce.ul.edu.pk/ghulam-profile.html)
• Engr. Faria Malik — Lecturer (MS Computer Engineering)(https://dce.ul.edu.pk/faria-profile.html)
• Engr. Amjad Riaz — Lecturer (MS Electrical Engineering – Telecommunication & Networks)(https://dce.ul.edu.pk/amjad-profile.html)
• Engr. Rameez Farooq — Lecturer (MSc Computer System Engineering)(https://dce.ul.edu.pk/rameez-profile.html)
• Engr. Muhammad Bilal — Lecturer (MS Computer Engineering)(https://dce.ul.edu.pk/bilal-profile.html)


```

---
### ✅ PASS - [Programs] Program Count

---
### ✅ PASS - [Programs] BSCS Eligibility

---
### ✅ PASS - [Programs] BBA Info

---
### ✅ PASS - [Programs] LAD Eligibility

---
### ❌ FAIL - [Programs] Evening Programs
**Error Details:**
```python
Missing expected keyword: 'afternoon'. Response: I could not find verified information about **evening programs** in the official University of Layyah knowledge base. Please contact the relevant university department or visit the official website (https://ul.edu.pk) for further assistance.
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'afternoon'. Response: I could not find verified information about **evening programs** in the official University of Layyah knowledge base. Please contact the relevant university department or visit the official website (https://ul.edu.pk) for further assistance.

```

---
### ✅ PASS - [Fees] CS Morning 3rd

---
### ✅ PASS - [Fees] CS Afternoon 3rd

---
### ✅ PASS - [Fees] English Total Fee

---
### ✅ PASS - [Fees] BBA 1st Sem

---
### ✅ PASS - [Fees] Botany Fee

---
### ✅ PASS - [Fees] Zoology Afternoon 5th

---
### ✅ PASS - [Fees] Math Admission Fee

---
### ❌ FAIL - [Fees] DVM Fee
**Error Details:**
```python
Missing expected keyword: 'DVM'. Response: ### 🏫 University of Layyah — Fee Structure Overview (Session 2025)

#### ☀️ Morning Programs

| Program(s) | Total Fee (PKR) |
|------------|----------------|
| BS Computer Science / BS IT / BS AI / BS Data Science / BBA-IT | Rs. 393,441 |
| BBA / BS Chemistry / BS Physics / BS Mathematics / BS Botany / BS Zoology / BS Microbiology / BS Poultry Science / BS Environmental Sciences | Rs. 324,825 |
| B.Sc. (Hons) Agriculture / BS Food Science & Technology / BS Biotechnology / BS Public Administration / BS Botany / BS Zoology | Rs. 324,825 |
| BS English / BS Economics / BS Psychology / BS Sociology / BS Education / BS Sports Science | Rs. 279,083 |
| BS Islamic Studies / BS International Relations / BS Urdu / B.Ed (Hons) | Rs. 279,083 |
| Livestock Assistant Diploma (LAD) | Rs. 69,200 |

#### 🌤️ Afternoon Programs

| Program(s) | Total Fee (PKR) |
|------------|----------------|
| BS Computer Science / BS IT / BS AI / BS Data Science / BBA-IT | Rs. 484,929 |
| BBA / BS Chemistry / BS Physics / BS Mathematics / BS Botany / BS Zoology / BS Microbiology / BS Poultry Science | Rs. 427,748 |
| B.Sc. (Hons) Agriculture / BS Food Science & Technology / BS Biotechnology / BS Public Administration / BS Botany / BS Zoology | Rs. 427,748 |
| BS English / BS Economics / BS Psychology / BS Sociology / BS Education / BS Sports Science | Rs. 370,569 |
| BS Islamic Studies / BS International Relations / BS Urdu / B.Ed (Hons) / B.Ed (1.5) | Rs. 370,569 |
| Livestock Assistant Diploma (LAD) | Rs. 83,910 |

> ℹ️ *This fee structure is applicable only to newly admitted students for the session 2025*

💡 **Tip:** Ask me about a specific program to see the semester-wise breakdown! For example: *"What is the BSCS 6th semester fee?"*

*Source: Official University of Layyah Fee Structure (ul.edu.pk)*
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'DVM'. Response: ### 🏫 University of Layyah — Fee Structure Overview (Session 2025)

#### ☀️ Morning Programs

| Program(s) | Total Fee (PKR) |
|------------|----------------|
| BS Computer Science / BS IT / BS AI / BS Data Science / BBA-IT | Rs. 393,441 |
| BBA / BS Chemistry / BS Physics / BS Mathematics / BS Botany / BS Zoology / BS Microbiology / BS Poultry Science / BS Environmental Sciences | Rs. 324,825 |
| B.Sc. (Hons) Agriculture / BS Food Science & Technology / BS Biotechnology / BS Public Administration / BS Botany / BS Zoology | Rs. 324,825 |
| BS English / BS Economics / BS Psychology / BS Sociology / BS Education / BS Sports Science | Rs. 279,083 |
| BS Islamic Studies / BS International Relations / BS Urdu / B.Ed (Hons) | Rs. 279,083 |
| Livestock Assistant Diploma (LAD) | Rs. 69,200 |

#### 🌤️ Afternoon Programs

| Program(s) | Total Fee (PKR) |
|------------|----------------|
| BS Computer Science / BS IT / BS AI / BS Data Science / BBA-IT | Rs. 484,929 |
| BBA / BS Chemistry / BS Physics / BS Mathematics / BS Botany / BS Zoology / BS Microbiology / BS Poultry Science | Rs. 427,748 |
| B.Sc. (Hons) Agriculture / BS Food Science & Technology / BS Biotechnology / BS Public Administration / BS Botany / BS Zoology | Rs. 427,748 |
| BS English / BS Economics / BS Psychology / BS Sociology / BS Education / BS Sports Science | Rs. 370,569 |
| BS Islamic Studies / BS International Relations / BS Urdu / B.Ed (Hons) / B.Ed (1.5) | Rs. 370,569 |
| Livestock Assistant Diploma (LAD) | Rs. 83,910 |

> ℹ️ *This fee structure is applicable only to newly admitted students for the session 2025*

💡 **Tip:** Ask me about a specific program to see the semester-wise breakdown! For example: *"What is the BSCS 6th semester fee?"*

*Source: Official University of Layyah Fee Structure (ul.edu.pk)*

```

---
### ❌ FAIL - [Fees] IT 2nd Sem
**Error Details:**
```python
Missing expected keyword: 'information technology'. Response: ### ❓ Which shift do you mean?

**BS Computer Science / BS IT / BS AI / BS Data Science / BBA-IT** is offered in both shifts at University of Layyah:

| Shift | Total Fee |
|-------|-----------|
| Morning | Rs. 393,441 |
| Afternoon | Rs. 484,929 |

Please specify **Morning** or **Afternoon** so I can give you the exact fee details.

*Example: "BSCS 6th semester fee morning"*
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'information technology'. Response: ### ❓ Which shift do you mean?

**BS Computer Science / BS IT / BS AI / BS Data Science / BBA-IT** is offered in both shifts at University of Layyah:

| Shift | Total Fee |
|-------|-----------|
| Morning | Rs. 393,441 |
| Afternoon | Rs. 484,929 |

Please specify **Morning** or **Afternoon** so I can give you the exact fee details.

*Example: "BSCS 6th semester fee morning"*

```

---
### ✅ PASS - [Fees] Fee Details

---
### ✅ PASS - [Scholarships] Scholarships Available

---
### ❌ FAIL - [Scholarships] Scholarship Application
**Error Details:**
```python
Missing expected keyword: 'apply'. Response: ### 📋 General Eligibility Criteria

| Program Category | Eligibility |
|------------------|-------------|
| **BS (4-Years) Programs** | F.Sc. or Equivalent with at least 50% marks<br>Merit Calculation Formula (30% Matric + 70% Intermediate Weightage) |
| **BS (4-Years) Programs** | Intermediate or Equivalent with at least 45% marks<br>Merit Calculation Formula (30% Matric + 70% Intermediate Weightage) |
| **BS (Hons) 2-Years (5th Semester)** | ADA/ADS or Equivalent with at least 45% marks |
| **B.Ed 1.5-Years** | BS (Hons)/Master or Equivalent with at least 45% marks |
| **Livestock Assistant Diploma – 2 Years** | Matric or Equivalent with Science, at least 45% marks |

> ℹ️ *The university reserves the right to change the eligibility criteria according to HEC and departmental policies.*

💡 **Tip:** Ask me about the eligibility for a *specific program* (e.g., 'BSCS eligibility').
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'apply'. Response: ### 📋 General Eligibility Criteria

| Program Category | Eligibility |
|------------------|-------------|
| **BS (4-Years) Programs** | F.Sc. or Equivalent with at least 50% marks<br>Merit Calculation Formula (30% Matric + 70% Intermediate Weightage) |
| **BS (4-Years) Programs** | Intermediate or Equivalent with at least 45% marks<br>Merit Calculation Formula (30% Matric + 70% Intermediate Weightage) |
| **BS (Hons) 2-Years (5th Semester)** | ADA/ADS or Equivalent with at least 45% marks |
| **B.Ed 1.5-Years** | BS (Hons)/Master or Equivalent with at least 45% marks |
| **Livestock Assistant Diploma – 2 Years** | Matric or Equivalent with Science, at least 45% marks |

> ℹ️ *The university reserves the right to change the eligibility criteria according to HEC and departmental policies.*

💡 **Tip:** Ask me about the eligibility for a *specific program* (e.g., 'BSCS eligibility').

```

---
### ❌ FAIL - [Scholarships] HEC Need Based
**Error Details:**
```python
Missing expected keyword: 'HEC'. Response: ### ?? Available Scholarships & Financial Aid

- Merit-Based Scholarships
- Need-Based Financial Aid
- Ehsaas Undergraduate Scholarship
- Punjab Educational Endowment Fund (PEEF)
- Orphan/Disabled Student Scholarships
- Minority Student Scholarships
- Faculty/Staff Children Concessions

💡 **Tip:** Ask me *how to apply* or for the *scholarship office contact info*.
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'HEC'. Response: ### ?? Available Scholarships & Financial Aid

- Merit-Based Scholarships
- Need-Based Financial Aid
- Ehsaas Undergraduate Scholarship
- Punjab Educational Endowment Fund (PEEF)
- Orphan/Disabled Student Scholarships
- Minority Student Scholarships
- Faculty/Staff Children Concessions

💡 **Tip:** Ask me *how to apply* or for the *scholarship office contact info*.

```

---
### ❌ FAIL - [Scholarships] Merit Scholarship
**Error Details:**
```python
Missing expected keyword: 'merit'. Response: This information is not available in the official knowledge base.
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'merit'. Response: This information is not available in the official knowledge base.

```

---
### ❌ FAIL - [Scholarships] PEEF Eligibility
**Error Details:**
```python
Missing expected keyword: 'PEEF'. Response: ### 📋 General Eligibility Criteria

| Program Category | Eligibility |
|------------------|-------------|
| **BS (4-Years) Programs** | F.Sc. or Equivalent with at least 50% marks<br>Merit Calculation Formula (30% Matric + 70% Intermediate Weightage) |
| **BS (4-Years) Programs** | Intermediate or Equivalent with at least 45% marks<br>Merit Calculation Formula (30% Matric + 70% Intermediate Weightage) |
| **BS (Hons) 2-Years (5th Semester)** | ADA/ADS or Equivalent with at least 45% marks |
| **B.Ed 1.5-Years** | BS (Hons)/Master or Equivalent with at least 45% marks |
| **Livestock Assistant Diploma – 2 Years** | Matric or Equivalent with Science, at least 45% marks |

> ℹ️ *The university reserves the right to change the eligibility criteria according to HEC and departmental policies.*

💡 **Tip:** Ask me about the eligibility for a *specific program* (e.g., 'BSCS eligibility').
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'PEEF'. Response: ### 📋 General Eligibility Criteria

| Program Category | Eligibility |
|------------------|-------------|
| **BS (4-Years) Programs** | F.Sc. or Equivalent with at least 50% marks<br>Merit Calculation Formula (30% Matric + 70% Intermediate Weightage) |
| **BS (4-Years) Programs** | Intermediate or Equivalent with at least 45% marks<br>Merit Calculation Formula (30% Matric + 70% Intermediate Weightage) |
| **BS (Hons) 2-Years (5th Semester)** | ADA/ADS or Equivalent with at least 45% marks |
| **B.Ed 1.5-Years** | BS (Hons)/Master or Equivalent with at least 45% marks |
| **Livestock Assistant Diploma – 2 Years** | Matric or Equivalent with Science, at least 45% marks |

> ℹ️ *The university reserves the right to change the eligibility criteria according to HEC and departmental policies.*

💡 **Tip:** Ask me about the eligibility for a *specific program* (e.g., 'BSCS eligibility').

```

---
### ✅ PASS - [Contact] Registrar

---
### ❌ FAIL - [Contact] Email
**Error Details:**
```python
Missing expected keyword: 'info@ul.edu.pk'. Response: Katchehry Road, Layyah, Punjab, Pakistan.
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'info@ul.edu.pk'. Response: Katchehry Road, Layyah, Punjab, Pakistan.

```

---
### ✅ PASS - [Contact] Phone Number

---
### ✅ PASS - [Contact] Treasurer

---
### ✅ PASS - [Contact] Director ORIC

---
### ✅ PASS - [General] Public/Private

---
### ❌ FAIL - [General] Student Count
**Error Details:**
```python
Missing expected keyword: '5462'. Response: Approximately 5,462 students are enrolled at the University of Layyah.
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: '5462'. Response: Approximately 5,462 students are enrolled at the University of Layyah.

```

---
### ✅ PASS - [Facilities] Hostel

---
### ❌ FAIL - [Facilities] Transport
**Error Details:**
```python
Missing expected keyword: 'transport'. Response: UL provides regular pick-and-drop bus services for students.
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'transport'. Response: UL provides regular pick-and-drop bus services for students.

```

---
### ✅ PASS - [Facilities] Library

---
### ✅ PASS - [Facilities] LMS Access

---
### ❌ FAIL - [General] Exams
**Error Details:**
```python
Missing expected keyword: 'academic calendar'. Response: I could not find verified information about **exam start dates** in the official University of Layyah knowledge base. Please contact the relevant university department or visit the official website (https://ul.edu.pk) for further assistance.
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'academic calendar'. Response: I could not find verified information about **exam start dates** in the official University of Layyah knowledge base. Please contact the relevant university department or visit the official website (https://ul.edu.pk) for further assistance.

```

---
### ✅ PASS - [General] Merit List

---
### ❌ FAIL - [General] Result
**Error Details:**
```python
Missing expected keyword: 'portal'. Response: I could not find verified information about **checking academic results** in the official University of Layyah knowledge base. Please contact the relevant university department or visit the official website (https://ul.edu.pk) for further assistance.
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'portal'. Response: I could not find verified information about **checking academic results** in the official University of Layyah knowledge base. Please contact the relevant university department or visit the official website (https://ul.edu.pk) for further assistance.

```

---
### ❌ FAIL - [General] Timings
**Error Details:**
```python
Missing expected keyword: 'timing'. Response: The University of Layyah has 5 faculties: Faculty of Computing & Engineering, Faculty of Veterinary and Animal Sciences, Faculty of Agricultural Sciences and Technology, Faculty of Management, Humanities & Social Sciences, Faculty of Natural Sciences.
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'timing'. Response: The University of Layyah has 5 faculties: Faculty of Computing & Engineering, Faculty of Veterinary and Animal Sciences, Faculty of Agricultural Sciences and Technology, Faculty of Management, Humanities & Social Sciences, Faculty of Natural Sciences.

```

---
### ❌ FAIL - [Multilingual] Roman Location
**Error Details:**
```python
Missing expected keyword: 'Punjab'. Response: ### 📋 Information: FAQ: Kya admission abhi khula hai?

Category: Admissions
Question: Kya admission abhi khula hai?
Answer: Jee haan, admissions abhi open hain. Zyada tar programs ki last date 15-07-2026 hai. Online apply karein: https://ul.edu.pk/admissions.

*Note: Retrieved directly from University of Layyah official records.*
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'Punjab'. Response: ### 📋 Information: FAQ: Kya admission abhi khula hai?

Category: Admissions
Question: Kya admission abhi khula hai?
Answer: Jee haan, admissions abhi open hain. Zyada tar programs ki last date 15-07-2026 hai. Online apply karein: https://ul.edu.pk/admissions.

*Note: Retrieved directly from University of Layyah official records.*

```

---
### ✅ PASS - [Multilingual] Roman BSCS Fee

---
### ✅ PASS - [Multilingual] Roman Hostel

---
### ✅ PASS - [Multilingual] Roman Admission

---
### ❌ FAIL - [Multilingual] Roman VC Name
**Error Details:**
```python
Missing expected keyword: 'Zubair'. Response: **Detected Language of User Query:** Roman Urdu

---
University of Layyah (UL) aik public sector university hai jo Layyah, Punjab, Pakistan mein waqi hai.
---
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'Zubair'. Response: **Detected Language of User Query:** Roman Urdu

---
University of Layyah (UL) aik public sector university hai jo Layyah, Punjab, Pakistan mein waqi hai.
---

```

---
### ❌ FAIL - [Multilingual] Urdu VC
**Error Details:**
```python
Missing expected keyword: 'زبیر'. Response: میں یونیورسٹی آف لیہ کے وائس چانسلر کے بارے میں تصدیق شدہ معلومات آفیشل یونیورسٹی آف لیہ نالج بیس میں تلاش نہیں کر سکا۔ براہ کرم متعلقہ یونیورسٹی ڈیپارٹمنٹ سے رابطہ کریں یا مزید معلومات کے لیے آفیشل ویب سائٹ (https://ul.edu.pk) پر وزٹ کریں۔
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'زبیر'. Response: میں یونیورسٹی آف لیہ کے وائس چانسلر کے بارے میں تصدیق شدہ معلومات آفیشل یونیورسٹی آف لیہ نالج بیس میں تلاش نہیں کر سکا۔ براہ کرم متعلقہ یونیورسٹی ڈیپارٹمنٹ سے رابطہ کریں یا مزید معلومات کے لیے آفیشل ویب سائٹ (https://ul.edu.pk) پر وزٹ کریں۔

```

---
### ❌ FAIL - [Multilingual] Urdu CS Fee
**Error Details:**
```python
Missing expected keyword: '42090'. Response: ### 📋 Information: UNIVERSITY OF LAYYAH

UNIVERSITY OF LAYYAH POST-ADP (URDU) Register Login Category BS (Hons) 2-Years (ADP) Faculty Faculty of Management, Humanities & Social Sciences Department Department of Islamic Studies and Languages Last Date 15-07-2026 Minimum % 45 Age Limit 32 Years Challan Fee 700 Rupees

*Note: Retrieved directly from University of Layyah official records.*
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: '42090'. Response: ### 📋 Information: UNIVERSITY OF LAYYAH

UNIVERSITY OF LAYYAH POST-ADP (URDU) Register Login Category BS (Hons) 2-Years (ADP) Faculty Faculty of Management, Humanities & Social Sciences Department Department of Islamic Studies and Languages Last Date 15-07-2026 Minimum % 45 Age Limit 32 Years Challan Fee 700 Rupees

*Note: Retrieved directly from University of Layyah official records.*

```

---
### ❌ FAIL - [Multilingual] Urdu Scholarship
**Error Details:**
```python
Missing expected keyword: 'scholarship'. Response: ### 📋 Information: UNIVERSITY OF LAYYAH

UNIVERSITY OF LAYYAH POST-ADP (URDU) Register Login Category BS (Hons) 2-Years (ADP) Faculty Faculty of Management, Humanities & Social Sciences Department Department of Islamic Studies and Languages Last Date 15-07-2026 Minimum % 45 Age Limit 32 Years Challan Fee 700 Rupees

*Note: Retrieved directly from University of Layyah official records.*
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: 'scholarship'. Response: ### 📋 Information: UNIVERSITY OF LAYYAH

UNIVERSITY OF LAYYAH POST-ADP (URDU) Register Login Category BS (Hons) 2-Years (ADP) Faculty Faculty of Management, Humanities & Social Sciences Department Department of Islamic Studies and Languages Last Date 15-07-2026 Minimum % 45 Age Limit 32 Years Challan Fee 700 Rupees

*Note: Retrieved directly from University of Layyah official records.*

```

---
### ❌ FAIL - [Multilingual] Urdu Departments
**Error Details:**
```python
Missing expected keyword: '21'. Response: میں یونیورسٹی آف لیہ کے آفیشل نالج بیس میں آپ کے سوال کے متعلق تصدیق شدہ معلومات تلاش نہیں کر سکا کہ یونیورسٹی میں کتنے ڈیپارٹمنٹ ہیں۔

براہ کرم متعلقہ یونیورسٹی ڈیپارٹمنٹ سے رابطہ کریں یا مزید معاونت کے لیے آفیشل ویب سائٹ (https://ul.edu.pk) ملاحظہ کریں۔
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: '21'. Response: میں یونیورسٹی آف لیہ کے آفیشل نالج بیس میں آپ کے سوال کے متعلق تصدیق شدہ معلومات تلاش نہیں کر سکا کہ یونیورسٹی میں کتنے ڈیپارٹمنٹ ہیں۔

براہ کرم متعلقہ یونیورسٹی ڈیپارٹمنٹ سے رابطہ کریں یا مزید معاونت کے لیے آفیشل ویب سائٹ (https://ul.edu.pk) ملاحظہ کریں۔

```

---
### ❌ FAIL - [Multilingual] Urdu Phone
**Error Details:**
```python
Missing expected keyword: '920606920247'. Response: ### 📋 Information: UNIVERSITY OF LAYYAH

UNIVERSITY OF LAYYAH BS Urdu Register Login Category BS (Hons) 4-Years Faculty Faculty of Management, Humanities & Social Sciences Department Department of Islamic Studies and Languages Last Date 15-07-2026 Minimum % 45 Age Limit 26 Years Challan Fee 700 Rupees Eligibility Criteria: F.A/F.Sc or equivalent with minimum 45% marks

*Note: Retrieved directly from University of Layyah official records.*
Traceback (most recent call last):
  File "C:\Users\Majid Wandar\Desktop\chatbot\backend\test_bot.py", line 51, in run_single_test
    assert kw.lower() in response_lower, f"Missing expected keyword: '{kw}'. Response: {response.response}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Missing expected keyword: '920606920247'. Response: ### 📋 Information: UNIVERSITY OF LAYYAH

UNIVERSITY OF LAYYAH BS Urdu Register Login Category BS (Hons) 4-Years Faculty Faculty of Management, Humanities & Social Sciences Department Department of Islamic Studies and Languages Last Date 15-07-2026 Minimum % 45 Age Limit 26 Years Challan Fee 700 Rupees Eligibility Criteria: F.A/F.Sc or equivalent with minimum 45% marks

*Note: Retrieved directly from University of Layyah official records.*

```

---
### ✅ PASS - [System] API Failure Fallback Engine

---
