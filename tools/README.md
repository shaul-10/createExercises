# tools/ — הכלים של המאגר

כל כלי קיים כאן **בגרסה אחת**, ובלי מספר גרסה בשם הקובץ. שינוי בכלי נעשה בקובץ עצמו, נבדק
בבדיקות הרגרסיה (בסוף המסמך) ונשמר בקומיט. הכלים בתחום של **שיחת הכלים**: שיחה אחרת שצריכה
שינוי מבקשת אותו ולא עורכת כאן.

| תיקייה | מה יש בה |
|---|---|
| `closed/` | שאלות סגורות: תצוגה מקדימה, בונה חידונים, תבנית החידון, `validate.py` |
| `writing/` | שאלות כתיבה: הרצה, בנייה, אימות, רינדור, פתרונות |
| `translate/` | תרגום מעברית לערבית ובדיקת התרגום |
| `html/` | XML של Moodle → דף HTML לתרגול |
| `tests/` | בדיקות רגרסיה של כל הכלים |
| `rename_in_folder.py` | החלפת מחרוזת בשמות קבצים ובתוכנם |

## סביבה

- **Python:** `/home/shaul/createExercises/venv/bin/python`. הסביבה היא venv של הפרויקט, ויש בה
  `openai`, `openpyxl` ו-`playwright`. הכלים שלא צריכים ספריות רצים גם ב-`python3` רגיל.
- **Java 17.** לפני כל הרצה: `unset JAVA_TOOL_OPTIONS`.
- **Playwright ו-Chromium** (ל-`render.py` ול-`test_html.py`): הדפדפן מותקן ב-`~/.cache/ms-playwright`.
  - בתוך ארגז החול, Chromium לא נפתח, כי `socket(AF_UNIX)` חסום. לכן שתי הפקודות האלה רשומות
    ב-`sandbox.excludedCommands` ב-`.claude/settings.json`, **בדיוק בצורה הזו**:
    ```
    /home/shaul/createExercises/venv/bin/python /home/shaul/createExercises/tools/writing/render.py <chapter>
    /home/shaul/createExercises/venv/bin/python /home/shaul/createExercises/tools/tests/test_html.py [--root <checkout>] [--quiz <folder>]
    ```
  - ההחרגה תופסת רק קריאה שמתחילה בטקסט הזה. קריאה בשרשור (`cd ... &&`, `;`) או בנתיב אחר
    תרוץ בתוך ארגז החול ותיכשל.
  - הפקודה המוחרגת מריצה את העותק שב-**main** (`/home/shaul/createExercises/tools/...`), ולא את
    העותק שב-worktree. לבדיקת הכלים של worktree לפני מיזוג: `test_html.py --root <worktree>`.
  - כדי ש-Playwright ייקרא מתוך ארגז החול, צריך גם `sandbox.filesystem.allowRead` ל-
    `~/.cache/ms-playwright` **בהגדרות המשתמש** (`~/.claude/settings.json`). בהגדרות הפרויקט ההרשאה
    הזו לא נקלטת.
- **API של OpenAI:** רק באישור מפורש של המשתמש, אחרי `--dry-run` עם הערכת עלות. המפתח נמצא רק
  במשתנה הסביבה `OPENAI_API_KEY`, ולעולם לא בקובץ.

---

## closed/ — שאלות סגורות

הפורמט של קובץ השאלות מתועד בראש `java_quiz_template.html` וב-`instructions/closed_questions.md`.

| כלי | מה עושה | קלט → פלט |
|---|---|---|
| `validate.py` | בדיקה מבנית לפי סעיף 5.4 | קובצי JSON → דוח. קוד יציאה 0 כשאין שגיאות |
| `build_quiz.py` | בונה את דפי החידון לכל פרק בלי דפדפן: אותו דבר שהבונה עושה, לתיקייה שלמה | `X.json` + `X_ar.json` → `X.html` באותה תיקייה |
| `quiz_json_preview_tool.html` | תצוגה מקדימה של כל השאלות, עם התשובות וההסברים | JSON → מסך. **בדיקה של המשתמש** |
| `quiz_builder_tool.html` | בונה חידון: תבנית + JSON בעברית ו/או בערבית | `java_quiz_template.html` + JSON → `quiz_levelNN.html` |
| `java_quiz_template.html` | התבנית של דף החידון לתלמיד | לא נפתחת לבד, משמשת את הבונה |

```bash
python3 tools/closed/validate.py units/unit4/4.1/classObject_4.1_01.json
```

### build_quiz.py — דפי החידון

```bash
python3 tools/closed/build_quiz.py units/unit4
```

- **מה הוא עובר:** הכלי עובר על התיקייה ועל כל תתי-התיקיות שלה. לכל `X.json` שיש לידו `X_ar.json`
  הוא כותב `X.html`, למשל `classObject_4.1_01.json` + `classObject_4.1_01_ar.json` →
  `classObject_4.1_01.html`.
- **הערכים נלקחים משם הקובץ** (`<topic>_<N.X>_<NN>.json`):
  - רמה `NN`, והצבע לפיה: 1 סגול, 2 כתום, 3 אדום, 4 ירוק.
  - כותרת `Practice unit N.X` באנגלית. היא מופיעה בכותרת הבית בעברית ובשני מסכי החידון. כותרת
    הבית בערבית נשארת ריקה, כדי שהכותרת לא תופיע פעמיים.
  - תיאור "n שאלות עם הסברים מפורטים" / "n أسئلة مع شرح مفصّل", כש-n הוא מספר השאלות בקובץ. בערבית
    המספר כתוב בספרות הודיות-ערביות.
  - אייקון 💻.
- **דילוגים:** קובץ בלי `_ar.json`, וקובץ שאינו קובץ שאלות (כמו `htmls.json`). שניהם מדווחים.
- **שגיאה:** מספר שאלות שונה בעברית ובערבית. במקרה כזה הדף לא נכתב, וקוד היציאה הוא 1.
- **הרצה חוזרת** בונה מחדש ודורסת את הדפים. הכלי לא שולח כלום ל-API ולא כותב ל-`publish/`.
- **השאלות נכתבות לדף כמו ב-`JSON.stringify(x, null, 2)`**, כש-`</` נכתב `<\/`, כדי ש-`</script>`
  בתוך שאלה לא יסגור את הסקריפט. גם `quiz_builder_tool.html` עושה עכשיו אותו דבר, והחלפות הטקסט
  בו נעשות בפונקציה. לפני התיקון, `$&` או `$'` בתוך שאלה היו משתנים.
- **בדיקה:** `test_html.py` בודק ששני הכלים בונים דף זהה לאותם ערכים. הוא גם בודק דף בנוי
  (`--quiz`, ראו בדיקות רגרסיה).

### validate.py

`validate.py` בודק מבנה בלבד: ערכים, פלטים ופתרון יחיד בשאלת השלמה מאומתים בהרצת Java.
הבדיקות שלו:
- 10 שאלות, `answer` 0, ארבע אפשרויות בלי כפילויות, וכל אפשרות שהיא קוד כתובה כאובייקט `code`.
- בכל חור לפחות 3 אפשרויות, והתשובה ביניהן. המזהים `[[n]]` תואמים את `gaps`.
- אין עברית בקוד ובפלט, ו-`main` כתוב בצורה התקנית.
- שורת `if` או `else` מסתיימת ב-`{`.
- RLM אחד בתחילת כל צירוף לטיני בטקסט עברי, ו-LRM אחרי קריאה כמו `Math.abs(x)`.
  - צירוף שנפתח בסוגר או במירכאות: ה-RLM בא לפניהם, `‏(end.before(start))`. סוגריים מוצגים נכון
    בכל מקרה.
  - צירוף שנפתח ב-`@` (תגי JavaDoc) צריך RLM ואחריו LRM: `‏‎@param`. בבדיקה ב-Chromium, עם RLM
    בלבד ה-`@` מוצג בצד הלא נכון (`param@`).
  - צירוף שנפתח ב-`_` (שם תכונה) צריך גם הוא RLM ואחריו LRM: `‏‎_start`. עם RLM בלבד הקו מוצג
    מימין לשם (`start_`), לפי מדידה של פרק 4.8 ב-Chromium. קו תחתון באמצע מילה, כמו `MAX_VALUE`,
    לא נבדק.
- אורך ההסבר: 15–25 מילים. מחוץ לטווח 12–30 זו שגיאה, ובטווח 12–14 או 26–30 זו אזהרה.

**כמה מחלקות בשאלה — כל מחלקה במסגרת משלה** (סעיף 3.7 ב-`closed_questions.md`):
- multichoice: `code` הוא מחרוזת, או מערך של מחרוזות עם מחרוזת לכל מחלקה.
- gapselect ו-cloze: האיבר `"---"` ב-`codeLines` פותח מסגרת חדשה.
- כשיש יותר ממסגרת אחת, מעל כל מסגרת מוצג שם הקובץ (`Dog.java`), לפי ה-`class X` הראשון בה.
- `validate.py` מחזיר שגיאה על מסגרת עם יותר ממחלקה אחת. מחלקה בלי `main` מותרת.

בתצוגה המקדימה, האפשרויות של כל חור מוצגות כל אחת בשורה משלה, ברוחב מלא ובלי שבירת שורות.
התשובה הנכונה מסומנת ב-✓.

---

## writing/ — שאלות כתיבה (XML של Moodle + קובצי Java)

כל כלי מקבל ארגומנט אחד: **תיקיית הפרק**, ובה הקובץ `exercises.py`. כל התוצרים נכתבים לתיקייה הזו.

```bash
unset JAVA_TOOL_OPTIONS
```
```bash
python3 tools/writing/run_all.py units/unit4/4.1
```
```bash
python3 tools/writing/build.py units/unit4/4.1
```
```bash
python3 tools/writing/verify.py units/unit4/4.1
```
```bash
python3 tools/writing/solutions_md.py units/unit4/4.1
```
```bash
/home/shaul/createExercises/venv/bin/python /home/shaul/createExercises/tools/writing/render.py /home/shaul/createExercises/units/unit4/4.1
```

| כלי | מה עושה | פלט בתיקיית הפרק |
|---|---|---|
| `run_all.py` | מקמפל ומריץ כל תרגיל: השלד נכשל בכל בדיקה, הפתרון עובר בכולן. בצורה B כל הרצה נעשית פעמיים. Random נבדק בכל הרצף האפשרי | `outputs.json`, `work/`. השורה האחרונה: `ALL OK` |
| `build.py` | בונה את ה-XML מ-`exercises.py` ומהפלטים האמיתיים | `<name>_heb.xml`, `skeletons/`, `solutions/`, `htmls.json` |
| `verify.py` | בדיקה לפי הרשימה של `writing_exercises.md` ולפי הכללים של הפרק | דוח. השורה האחרונה: `ALL CHECKS PASSED` |
| `solutions_md.py` | פתרונות עזר ופלט אמיתי לכל תרגיל | `<name>_solutions.md`. **לא עולה למאגר הפרסום** |
| `render.py` | צילום של כל שאלה ב-Chromium, מימין לשמאל כמו ב-Moodle | `work/render/*.png` |
| `xml_preview_tool.html` | תצוגה מקדימה של קובץ ה-XML בדפדפן | — |
| `xml_java_extractor_tool.html` | חילוץ קובצי ה-Java מה-XML | הורדת קבצים |

קבצים פנימיים:
- `chapter.py`: טוען את `exercises.py`.
- `javagen.py`: יוצר את השלד ואת הפתרון מאותה הגדרה.
- `Run.java`: עטיפה להרצה עם הדפסת הקלט.
- `fake/Random.java`: מחליף את `Random`, כדי לעבור על כל הרצפים של `nextInt`.

**`exercises.py`** מגדיר:
- `CHAPTER`: מילון עם המפתחות `name`, `title_he`, `topic_he`, `topic_en`, `javadoc_title`,
  `class_prefix`, `allowed_methods`, `forbid_loops`, `forbidden`. הפירוט נמצא בראש `chapter.py`.
- `EX`: רשימה של תרגילים.
  - מפתחות עיקריים: `cls`, `form` (`"A"` או `"B"`), `level`, `he`, `en`, `methods`
    (`decl`, `default`, `sol`), `body` (טקסט השאלה), `jd` (JavaDoc), `tests`, `n_ex`.
  - מפתחות אופציונליים: `imports`, `api`, `examples`, `random`, `random_main`, `random_runs`, `parts`,
    `body2`, `main_sol`, `runs`, `pipe`, `rules`, `body_after_rules`, `tester_helpers`, `demos`.
- `MAIN_CHECK` (אופציונלי): בדיקה של פלט התוכנית לכל רצף של `nextInt` ב-`random_main`.

**הדוגמה המלאה**, שמשמשת גם כבדיקת רגרסיה: `tools/tests/writing_3_3/exercises.py`.

**מגבלה ידועה:** הכלים עוד לא תומכים בתרגיל עם כמה מחלקות (סעיף 2.4 ב-`writing_exercises.md`).
הצרכים של יחידה 4 יגיעו משיחת 4.1, אחרי אישור טבלת שאלות הכתיבה.

---

## translate/ — תרגום לערבית

שני סקריפטי התרגום בנויים על הבסיס המשותף `core.py` ועל מילון המונחים `glossary.csv`, שנמצאים
ב-`/home/shaul/translate-he-ar/`. שני הקבצים **לקריאה בלבד**: שינוי בהם מתבקש דרך המשתמש.
החיבור אליהם נעשה דרך `core_link.py`.

| משתנה סביבה | תפקיד |
|---|---|
| `OPENAI_API_KEY` | המפתח. חובה, רק בסביבה |
| `TRANSLATE_MODEL` | המודל. ברירת המחדל נקבעת ב-core |
| `TRANSLATE_REASONING_EFFORT` | למודל שחושב (reasoning) |
| `TRANSLATE_CORE_DIR` | תיקיית core. ברירת המחדל: `/home/shaul/translate-he-ar` |

### שאלות כתיבה (XML)

```bash
venv/bin/python tools/translate/translate_xml.py --input units/unit4/4.1/<name>_heb.xml --dry-run
```
```bash
venv/bin/python tools/translate/translate_xml.py --input units/unit4/4.1/<name>_heb.xml
```
```bash
python3 tools/translate/verify_translate_xml_results.py units/unit4/4.1/<name>_heb.xml units/unit4/4.1/<name>_ar.xml
```

- `translate_xml.py` מתרגם רק טקסט עברי ב-CDATA. תגי HTML, בלוקי `<pre>`, שורות עם `->` וקובצי
  ה-Java נשארים כמו שהם. מקטע שנשארה בו עברית מתורגם שוב לבד.
- `--dry-run` מציג הערכת עלות ולא שולח כלום. לפרק 3.3 ההערכה הייתה כ-$0.05.
- `verify_translate_xml_results.py` מוודא שהתרגום שינה רק טקסט: אותן שאלות, אותם תגים, אותם
  קובצי Java ואותן דוגמאות הרצה. הוא לא בודק את איכות הערבית.
- `fix_spacing.py --heb <he.xml> --ar <ar.xml>` מתקן רווחים שנבלעו ליד תגים. הוא נועד לקבצים
  ישנים, כי `translate_xml.py` כבר לא יוצר את הבעיה הזו.

### שאלות סגורות (JSON)

```bash
venv/bin/python tools/translate/translate_questions.py units/unit4/4.1/classObject_4.1_01.json --dry-run
```
```bash
venv/bin/python tools/translate/translate_questions.py units/unit4/4.1/classObject_4.1_01.json
```
```bash
venv/bin/python tools/translate/translate_all.py units/unit4/4.1
```

- `translate_questions.py` שולח קריאה אחת לכל שאלה. הפלט הוא `<name>_ar.json` וקובץ Excel לבדיקה.
- **הקוד לא עובר דרך המודל:** אחרי התרגום, `code` (גם כמערך מסגרות), `codeLines` עם `---`,
  `gaps`, `output` ובלוקי הקוד של ההסבר מועתקים בחזרה מהעברית.
- אפשרויות נוספות:
  - `--check-glossary`: אילו מונחים יישלחו.
  - `--include-unapproved`: לכלול גם מונחים שלא אושרו.
  - `--full-glossary`: לשלוח את כל המילון.
- `translate_all.py` מתרגם כל קובץ שאלות בתיקייה שעוד אין לו `_ar.json`, ולכן בטוח להריץ אותו שוב.
- `json_updater_from_excel.html`: אחרי שהמשתמש תיקן את קובץ ה-Excel, הכלי מכניס את התיקונים
  ל-JSON הערבי.

---

## html/ — דפי HTML לתרגול

- `xml_to_html_tool.html` הופך קובץ XML של Moodle (בעברית או בערבית) לדף HTML לתרגול, ומוריד אותו.
- הדף הסופי מועתק ל-`publish/`.
- **בלי פתרונות עזר.**

---

## בדיקות רגרסיה — tests/

מריצים אחרי כל שינוי בכלי, ואחרי כל עדכון של `core.py` או של `glossary.csv`. אף בדיקה לא שולחת
דבר ל-API.

```bash
bash tools/tests/test_writing.sh
```
```bash
venv/bin/python tools/tests/test_translate.py
```
```bash
/home/shaul/createExercises/venv/bin/python /home/shaul/createExercises/tools/tests/test_html.py
```

| בדיקה | מה בודקת |
|---|---|
| `test_writing.sh` | בונה מחדש את פרק 3.3 מ-`tests/writing_3_3/` ומשווה ל-XML ששמור ב-`units/unit3/3.3/examples`, בייט אחר בייט |
| `test_translate.py` | בודקת את הפונקציות ש-core מספק, את המונחים שנשלחים לכל שאלה ב-`units/`, ואת הבקשות ל-API מול `translate_golden.json`. במקום ה-API היא משתמשת בלקוח מדומה (`fake_openai.py`). `--update` מעדכן את קובץ ההשוואה, אחרי שבודקים שהשינוי רצוי |
| `test_validate.py` | מקרי בדיקה של כלל סימני הכיוון ב-`validate.py` (RLM, LRM, `@`, `_`, סוגריים). רצה בלי דפדפן: `python3 tools/tests/test_validate.py` |
| `test_html.py` | פותחת כל כלי HTML ב-Chromium, טוענת אליו את הדוגמאות, ובודקת שהתוצר נוצר ושאין שגיאת JavaScript. היא בודקת גם את המסגרות (`fixtures/frames_he.json`, `frames_ar.json`), ובונה עם `build_quiz.py` דף מהמסגרות ובודקת אותו בשתי השפות. היא גם משווה את הדף של `build_quiz.py` לדף שהבונה יוצר. כשאין גישה ל-CDN, הכלי מסומן SKIP. `--root <checkout>` בודק את הכלים של עותק אחר. `--quiz <folder>` בודק כל דף חידון בנוי בתיקייה: שאין שגיאת JavaScript, שהשאלות בדף זהות לקובצי ה-JSON, שכל שאלה מוצגת בעברית ובערבית, ושיש מסגרות |

---

## rename_in_folder.py

מחליף מחרוזת בשמות קבצים ובתוכן שלהם. בלי `--apply` הוא רק מציג מה ישתנה.

```bash
python3 tools/rename_in_folder.py --dir <folder> --old codeQuestions --new codeQ
```

אפשרויות נוספות: `--recursive`, `--backup`, `--names-only`, `--content-only`.
**לפני `--apply` מציגים למשתמש את הרשימה ומקבלים אישור.**
