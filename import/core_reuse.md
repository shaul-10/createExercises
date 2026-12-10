# `core.py` — מה זה, מה השתנה מ-`translate_json.py` v10, ואיך להשתמש בו מפרויקט אחר

מסמך הבהרות, 2026-12-10. נכתב לקראת שימוש ב-`core.py` גם בפרויקט השני (יצירת תרגילים
ותרגומם לערבית), כדי שהבסיס יהיה משותף ובמקום אחד.

---

## 1. מה קרה בין v10 ל-v11

עד v10 הכל היה בקובץ אחד, `translate_json.py` (1,628 שורות). ב-2026-12-03 הוא פוצל לשניים.
**הקוד הועבר כמו שהוא — אין שינוי התנהגות.**

| היה ב-`translate_json.py` v10 | עכשיו |
|---|---|
| מודל ופרמטרי API, retry, ספירת טוקנים ועלויות, המילון (טעינה, שמירה, סינון, שער למונחים חדשים), זיהוי עברית/ערבית, נרמול פיסוק | **`core.py`** (שורש הפרויקט), `CORE_VERSION = "v1"` |
| כל מה שמכיר שקפים, צורות ו-runs: `translate_run`, `verify_paragraph`, `translate_full_paragraph`, הפיצול חזרה ל-runs, זיהוי מונחים לשקף, דוח ה-QA, `main` | **`pptx_pipeline/pptx_translate.py`**, `VERSION = "v11"` |

**איך וידאנו שאין שינוי:**
- **השוואת AST:** כל 60 ההגדרות זהות. השתנה רק `VERSION`, ונוסף `CORE_VERSION`.
- **בדיקה בלי API:** חילוץ ובנייה של יחידה 3 זהים, וצינור ה-Word זהה (dry-run).
- **ריצה מול ה-API** על "הצגת יחידה 3": אותן 93 קריאות, אותה עלות ($0.11) ואותו מבנה כמו v10.

**מי משתמש ב-`core.py` היום:**
- `pptx_translate.py` מייבא אותו ישירות (`from core import ...`).
- כל סקריפטי ה-Word (`docx_translate`, `docx_make_glossary`, `docx_learn_corrections`) עושים `import core`.
- שני הצינורות מדפיסים את `CORE_VERSION` בתחילת כל ריצה.

**אם צריך את הקובץ הישן:** `git show pptx-v10:translate_json.py`. עותק נמצא גם ב-`old/translate_json_v10.py`.

---

## 2. מה יש ב-`core.py`

### 2.1 הגדרות — נקראות ממשתני סביבה **בזמן ה-import**

| משתנה סביבה | ב-`core` | ברירת מחדל |
|---|---|---|
| `OPENAI_API_KEY` | `API_KEY` | `""` |
| `TRANSLATE_MODEL` | `MODEL` | `gpt-5.6-terra` |
| `TRANSLATE_REASONING_EFFORT` | `REASONING_EFFORT` | `low` |

**חשוב:** הערכים נקבעים פעם אחת, כשהמודול נטען. שינוי של `os.environ` אחרי `import core`
לא משפיע. קבועים נוספים: `RETRY_MAX_ATTEMPTS = 5`, `RETRY_BASE_DELAY = 10` (שניות, מוכפל
בכל ניסיון), `USE_CORE_GLOSSARY = True`, `TEMPERATURE = 0` (רק למודלים קלאסיים).

### 2.2 קריאה למודל

| שם | מה עושה |
|---|---|
| `model_is_reasoning(name)` | האם המודל ממשפחת reasoning (`gpt-5`, `gpt-6`, `o1`, `o3`, `o4`) |
| `SUPPORTS_TEMPERATURE` | `False` למודלי reasoning — **אסור לשלוח להם temperature**, זו שגיאת 400 |
| `build_call_kwargs(messages, temperature=None)` | בונה את הפרמטרים: `temperature` למודל קלאסי, `reasoning_effort` למודל reasoning |
| `call_llm_with_retry(client, messages, temperature=None)` | קריאת `client.chat.completions.create`, retry עם המתנה כפולה **רק על 429 / rate limit**; כל שגיאה אחרת נזרקת. מעדכן את `USAGE`. מחזיר את ה-response המלא |
| `preflight_check(client)` | קריאה זעירה אחת לפני ריצה ארוכה, לוודא שהמודל והפרמטרים מתקבלים. מדפיס ומחזיר `True`/`False` |

### 2.3 עלויות

| שם | מה |
|---|---|
| `USAGE` | dict גלובלי: `calls`, `prompt_tokens`, `completion_tokens`, `reasoning_tokens`, `cached_tokens`. מצטבר לאורך כל התהליך (process) |
| `MODEL_PRICING` | מחירים לכל 1M טוקנים: (קלט, פלט, קלט שמור). **רק שורת `gpt-5.6-terra` אומתה** מול OpenAI |
| `PRICE_INPUT_PER_1M`, `PRICE_OUTPUT_PER_1M`, `PRICE_CACHED_INPUT_PER_1M`, `PRICE_IS_KNOWN` | המחירים של `MODEL` הנוכחי |

`reasoning_tokens` כבר כלולים ב-`completion_tokens`, ו-`cached_tokens` כבר כלולים
ב-`prompt_tokens`. אין לחבר אותם פעמיים. **חישוב העלות עצמו לא נמצא ב-`core`** — כל צינור
מחשב אותו בעצמו (ראו 5.2).

### 2.4 מילון

| שם | מה עושה |
|---|---|
| `load_glossary(path)` | CSV ‏(utf-8-sig, עמודות hebrew, english, arabic, approved) → רשימת dict. **אם הקובץ לא קיים — מחזיר בשקט את `DEFAULT_GLOSSARY`** |
| `save_glossary(path, glossary)` | כותב בחזרה עם עמודת approved |
| `filter_glossary(text, glossary)` | רק המונחים שמופיעים בטקסט (התאמת תת-מחרוזת אחרי נרמול אותיות סופיות), ועוד ה"סט הבסיסי". כך נשלחים כ-40 מונחים לקריאה במקום כל ה-418 |
| `core_glossary(glossary)` | הסט הבסיסי: המונחים שהעברית שלהם מופיעה ב-`DEFAULT_GLOSSARY`, עם הערבית **מהמילון החי** |
| `glossary_to_prompt_text(glossary)` | שורה לכל מונח: `עברית (english) -> عربي` — להכנסה לפרומפט |
| `glossary_hebrew_only_text(glossary)` | רק העברית, מופרד בפסיקים (לזיהוי מונחים חדשים) |
| `reject_new_term(he, en, ar, glossary)` | שער דטרמיניסטי למונח חדש שהמודל הציע: מחזיר סיבת דחייה או `None`. דוחה: בלי עברית, קצר מ-4 תווים, אוצר מילים כללי, כפילות, צורה של מונח קיים (הפרש של עד 3 תווים) |
| `DEFAULT_GLOSSARY` | 42 מונחי Java בסיסיים. משמש גם כמילון חלופי וגם כהגדרת הסט הבסיסי |
| `GENERAL_VOCAB_BLOCKLIST` | מילים כלליות שלא נכנסות למילון (דוגמה, תרגיל, שאלה...) |

### 2.5 עברית וערבית

| שם | מה |
|---|---|
| `has_hebrew_letters(text)` | יש אות עברית (א–ת). **אותיות בלבד** — מקף עברי (־) לא נחשב. זה בכוונה (ראו ההערה בקוד) |
| `has_hebrew(text)` | כינוי לאותה פונקציה |
| `has_leftover_hebrew(text)` | אותה בדיקה, על טקסט **מתורגם**: נשארה עברית = התרגום לא שלם |
| `has_arabic(text)` | יש תו ערבי (U+0600–06FF) |
| `normalize_he(text)` | אותיות סופיות לצורה רגילה (ך→כ...), להתאמות |
| `normalize_arabic_punctuation(text)` | `؟` → `?` (החלטה נעולה בקורס) |

---

## 3. מה **לא** נמצא ב-`core.py`

**הפרומפט של התרגום עצמו.** אין ב-`core` פונקציה "תרגם את הטקסט הזה":

- **במצגות:** `translate_run` ו-`translate_full_paragraph` ב-`pptx_translate.py`. אלה פרומפטים
  פשוטים: טקסט עברי ומילון מסונן → ערבית.
- **ב-Word:** `SYSTEM_PROMPT` ותרגום של סעיף שלם עם סימוני span, ב-`docx_translate.py`.
- **בדיקת משמעות:** `verify_paragraph` ב-`pptx_translate.py`.

לכן פרויקט שלישי שיבנה על `core` יצטרך לכתוב את הפרומפט שלו, או שנעביר פונקציית תרגום
כללית ל-`core` (5.1).

---

## 4. מה ב-`core.py` קשור לקורס הזה (חשוב לפני שימוש בפרויקט אחר)

1. **`DEFAULT_GLOSSARY`** — מונחי Java, וחלק מהערכים ישנים: `שיטה`/`פונקציה` = `دالة`
   (במילון החי היום `عملية`), `מחלקה` = `صنف` (במילון `فئة`). זה מזיק רק אם `glossary.csv`
   חסר. אבל הרשימה גם קובעת את **הסט הבסיסי** שנשלח בכל קריאה.
2. **`GENERAL_VOCAB_BLOCKLIST`** — אוצר מילים של חומרי לימוד מדעי המחשב בעברית.
3. **סגנון:** הפרומפטים (בצינורות, לא ב-`core`) כתובים לתלמידי תיכון, מדעי המחשב, Java.
4. **רק OpenAI**, דרך `chat.completions`.
5. **`USAGE` גלובלי** — אם הפרויקט השני מתרגם כמה דברים באותו תהליך, הספירה מצטברת.
6. **הדפסות למסוף:** `preflight_check` ו-`call_llm_with_retry` (בהמתנה ל-rate limit) מדפיסים
   ישירות. מתאים לכלי שורת פקודה; פחות לשירות.
7. **השם `core`** כללי מאוד. אם בפרויקט השני יש קובץ או תיקייה בשם `core`, ה-import יתנגש.

אם הפרויקט השני הוא לאותו קורס (תרגילי Java לתלמידי 11203), סעיפים 1–3 הם **יתרון**: אותו
מילון, אותם מונחים, אותו סגנון. כדאי שישתמש גם באותו `glossary.csv`.

---

## 5. שינויים שכדאי לעשות ב-`core.py` לפני שהוא משותף (הצעות — לא בוצעו)

1. **פונקציית תרגום כללית** — `translate_text(client, text_he, glossary, instructions="")`:
   מסננת את המילון, בונה פרומפט כמו `translate_full_paragraph`, קוראת, מנרמלת פיסוק ובודקת
   עברית שנשארה. היום כל צינור כותב את זה בעצמו.
2. **`estimate_cost()`** — חישוב העלות מ-`USAGE` ו-`PRICE_*` מופיע היום בשלושה מקומות
   (`pptx_translate`, `docx_translate`, `pptx_run_unit`).
3. **`parse_model_json(raw)`** — פענוח JSON מתשובת המודל (הסרת ```` ``` ````, ובעתיד גם
   מרכאות מסולסלות שגרמו לשתי אזהרות ביחידה 4). היום יש גרסה ב-`docx_translate` וגרסה בתוך
   `verify_paragraph`.
4. **מילון חסר = שגיאה**, במקום חזרה שקטה ל-`DEFAULT_GLOSSARY`. צינור ה-Word כבר בודק את זה
   בעצמו מאז v10; המצגות לא.
5. **לעדכן את `DEFAULT_GLOSSARY`** לערכים של המילון החי, או להפריד בין "הסט הבסיסי" (רשימת
   מילים בעברית) לבין המילון החלופי.

כל שינוי כזה: `CORE_VERSION` עולה, ובודקים את **כל** המשתמשים — המצגות, Word והפרויקט השני.

---

## 6. איך להשתמש בו מהפרויקט השני

| אפשרות | איך | בעד | נגד |
|---|---|---|---|
| **א. התקנה כחבילה (מומלץ)** | להוסיף `pyproject.toml` לריפו הזה, ובפרויקט השני: `pip install -e /home/shaul/translate-he-ar` | מקום אחד; שינוי כאן מגיע מיד לשני הפרויקטים; עובד מכל תיקייה; התלות מוצהרת | צריך להוסיף `pyproject.toml`; כדאי לשנות את השם ל-`he_ar_core` (התנגשות שמות, סעיף 4.7) |
| ב. `sys.path` | בפרויקט השני: `sys.path.insert(0, "/home/shaul/translate-he-ar")` ואז `import core` | אפס שינויים כאן | נתיב קשיח; התנגשות שם `core`; תלות לא מוצהרת |
| ג. העתקת הקובץ | להעתיק את `core.py` | פשוט | **שני עותקים שמתפצלים** — בדיוק מה שרוצים למנוע |
| ד. ריפו נפרד + submodule | `core` בריפו משלו | הפרדה נקייה | הכי כבד; שלושה ריפו לתחזק |

**ההמלצה: א.** זה לא מחייב לשנות את הצינורות הקיימים: הם ממשיכים לייבא את `core` כמו היום.
אם משנים את השם, משאירים `core.py` שמייבא מהשם החדש, כדי שלא יישבר כלום.

### דוגמה — תרגום טקסט אחד בעזרת `core` (עם אפשרות ב׳, היום)

```python
import sys
from pathlib import Path
sys.path.insert(0, "/home/shaul/translate-he-ar")
import core
from openai import OpenAI

client = OpenAI(api_key=core.API_KEY)
glossary = core.load_glossary(Path("/home/shaul/translate-he-ar/glossary.csv"))

def translate(text_he: str) -> str:
    terms = core.glossary_to_prompt_text(core.filter_glossary(text_he, glossary))
    prompt = f"""Translate the following Hebrew exercise to Arabic, for high school students.
Keep English words, Java code and identifiers unchanged. Return only the translation.
Always use "?" and never "؟".
MANDATORY GLOSSARY:
{terms}

Hebrew:
{text_he}"""
    resp = core.call_llm_with_retry(client, [{"role": "user", "content": prompt}])
    ar = core.normalize_arabic_punctuation(resp.choices[0].message.content.strip())
    if core.has_leftover_hebrew(ar):
        print("warning: Hebrew left in the translation")
    return ar

if core.preflight_check(client):
    print(translate("כתבו שיטה סטטית המקבלת מערך של מספרים שלמים ומחזירה את סכומם."))
    u = core.USAGE
    cost = (u["prompt_tokens"] / 1e6 * core.PRICE_INPUT_PER_1M
            + u["completion_tokens"] / 1e6 * core.PRICE_OUTPUT_PER_1M)
    print(f"{u['calls']} calls, ~${cost:.4f}  (core {core.CORE_VERSION})")
```

(חישוב העלות כאן לא מתחשב בהנחה על קלט שמור — כמו בהצעה 5.2, זה מקומו ב-`core`.)

---

## 7. כללים כשה-`core` משותף

- **שינוי ב-`core.py` משפיע על כל המשתמשים.** לפני commit: לבדוק את שני הצינורות כאן (סעיף 6
  ב-`docs/pptx_translate_maintenance.md`, והבדיקות ב-`docs/docx_pipeline.md`), ואת הפרויקט השני.
- **`CORE_VERSION` עולה** בכל שינוי בקובץ, ו-CHANGELOG מתעדכן בראשו. כל פרויקט מדפיס את
  הגרסה בתחילת ריצה, כדי שיהיה ברור עם איזה `core` רץ.
- **המילון:** אם שני הפרויקטים לאותו קורס — `glossary.csv` אחד, כאן. הפרויקט השני קורא אותו;
  שינויים במילון רק דרך התהליך הקיים (המורה מאשר, מעדכנים כאן).
