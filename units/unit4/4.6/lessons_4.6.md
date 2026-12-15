# פרק 4.6 — ממשק משתמש API — לקחים

## שאלות סגורות

### החלטות המשתמש לפרק (13.12.2026)
- **החלוקה לרמות אושרה:** 01 — מושגים, תחביר, שימוש ישיר · 02 — קריאת תיעוד ומקרי קצה (ברירת מחדל
  לקלט לא חוקי, גבולות טווח, בחירת העמסה, `private` מ-`User`, טעות בהערה לא שוברת קומפילציה, JavaDoc
  לבנאי, תוכנית עם פער שעות) · 03 — תכנון, מעקב ארוך, איתור תקלה (פער תיעוד–מימוש, סדר פרמטרים),
  ‎+1 עם `before`, התאמת קלט לפלט, לכל היותר שאלה מילולית אחת.
- **הצגת API:** מסגרת עם הערות JavaDoc והצהרות בלבד, גוף `{ ... }`, ובראשה
  `// API only - the code is not given`; מתחתיה מסגרת `<Class>User`.
- **`getNext` עם שלילי:** בכל שאלה עם פער שלילי — התיעוד בשאלה מגדיר במפורש את ההתנהגות; לא נשענים על `Time`.

### מקבץ 01 — `classAPI_4.6_01.json` (נמסר 13.12.2026)
- **נבנה מסקריפט:** המימושים המלאים (עם JavaDoc) הם המקור, ומסגרות ה-API נגזרות מהם — גוף ← `{ ... }`,
  רכיבי `private` מוסרים. כך התיעוד שבשאלה זהה בדיוק למחלקה שהורצה.
- **`@` בטקסט עברי:** `validate.py` דורש RLM צמוד לאות, כלומר `@‏param`, ובשתי הצורות ה-`@` נדבק לצד
  הלא נכון ברינדור RTL. לכן בטקסט עברי (topic, הסבר) — "התג ‏param" בלי `@`; עם `@` — רק בקוד ובאפשרויות קוד.
- **שאלה 9:** קטע דף התיעוד הרצוי ב-`output`.
- **אימות:** 1 — דף javadoc (אין `validWatts`, `_watts`) · 2, 3 — javadoc לכל אפשרות, רק הנכונה מייצרת את הדף ·
  4 — `invalid use of @return`, javac מקמפל · 5 — רק `Drone.class` מאפשר הרצה · 6, 7 — הרצה · 8 — 64 צירופים,
  10 — 256, 9 — 16 (תוכן הדף); בכל אחת פתרון יחיד.

#### התכנון שאושר
1. MC `Lamp` — איזה רכיב לא ב-API (`private boolean validWatts`).
2. MC `Cake` — איזו הערה מעל `getPrice` מופיעה בדף: `/** ... */` (אומת ב-javadoc: `/* */`, `//`, `/* @return */` — לא מופיעות).
3. MC `Kettle` — דף (`Version: v-1.2 2026`, `Author: Noa Cohen`; javadoc מציג Version לפני Author) ← איזו הערה. מסיחים: תגים מוחלפים, `@param`/`@return` על מחלקה (שגיאת doclint, לא מוצג), `/* */`. אפשרויות בצורה דחוסה (`/** A kettle...` בשורה הראשונה, `*/` בסוף שורה) — שורה של סימנים בלבד עלולה להתהפך באפשרות.
4. MC `Speaker` — `setVolume` היא `void` ולכן `@return the new volume` לא מתאימה (javadoc: `invalid use of @return`; javac מקמפל). האפשרויות בלי `*` בתחילתן.
5. MC `Drone` — `Drone.class` מול `.java`, `.html`, `DroneUser.class`.
6. MC `Bottle(750)`, `fill(200)`, `fill(100)` ← `amount 300`; מסיחים 100, 750, 1050. התיעוד: "Constructs an empty bottle".
7. MC `Elevator(int floor)`, קבוע `MAX_FLOOR = 12` — `Elevator.MAX_FLOOR` מול `MAX_FLOOR`, `e.getMaxFloor()`, `e.getFloor()` (מדפיס 3).
8. gapselect `Fan(int speed)` 1–5 (ב-5 לא משתנה), `faster()`, `getSpeed()` ← `speed 4`. חור 1: `new Fan(2)`, `Fan(2)`, `new Fan()`, `new Fan(1)` — **לא `new Fan(3)`**: עם `f.getSpeed()` בחור 2 נותן גם `speed 4`. חור 2: `f.faster()`, `Fan.faster()`, `faster()`, `f.getSpeed()`. חור 3: `f.getSpeed()`, `f.getSpeed`, `f._speed`, `f`. לבדוק בכוח גס.
9. cloze `Scoreboard.addPoints(int points)` — שורה 1: `@param points` / `@param int` / `@return points` / `@param addPoints`; שורה 2: `@return the new score` / `@param score the new score` / `@version ...` / `@author ...`. ב-`output` — קטע הדף הרצוי (`Parameters: points - ...`, `Returns: the new score`). **אומת ב-javadoc:** `@version`/`@author` על שיטה לא נותנים שגיאה, אבל לא מוצגים — לכן הקריטריון הוא תוכן הדף, לא היעדר שגיאות; צירוף יחיד מציג את שניהם.
10. gapselect `Thermostat(22)`, `raise`, `lower`, `getDegrees`, `toString` ← `set to 24 C` / `degrees 21`. חור 1: `th.raise(2)`, `th.lower(2)`, `th.raise(24)`, `th.getDegrees() + 2`; חור 2: `th`, `th.getDegrees()`, `"th"`, `th.raise(2)` (לא `th.toString()` — פתרון כפול); חור 3: `th.lower(3)`, `th.lower(21)`, `th.raise(3)`, `th.getDegrees() - 3` (לא `th.raise(-3)` — פתרון כפול); חור 4: `th.getDegrees()`, `th`, `th.getDegrees`, `th.lower(1)`. 256 צירופים.

- **כלי אימות:** `javadoc -quiet -Xdoclint:all,-missing -author -version -d doc X.java` — זמין, מאמת שאלות על הערות.

### מקבץ 02 — `classAPI_4.6_02.json` (נמסר 13.12.2026)
- 6 שאלות השלמה (2, 3, 7 cloze; 6, 8, 10 gapselect), 4 MC.
- **מחלקות:** `Oven` (300 ← `DEF_DEGREES` 180), `Printer` (`setCopies` 1–99, מתעלמת; 99 כלול), `Pool` (JavaDoc לבנאי:
  `@param depth` מול `_depth`, משפט ההתנהגות), `Shelf` (`validBooks` פרטית), `Microwave` (`@param seconds` מול `secs` —
  מתקמפל, javadoc: `@param name not found`), `Watch` (העמסות `getLater`, 08:45 ← 10:15), `Locker` (12345 ←
  `Locker.DEF_CODE`), `Dimmer` (מימוש לפי התיעוד, 10/11/0 ← 10/3/0), `Aquarium` (מעקב, גבול 20 כלול), `Moment`
  (רכבת פריז–לונדון 16:20 + 2:15, פער מינוס 1 ← 17:35; התיעוד מגדיר שלילי ומעבר חצות).
- **נפסלו מראש (פתרון כפול):** `w.getLater(90)` בשאלה 6, `l.open(1234)` בשאלה 7 — לא הוצעו.
- **אימות:** 1, 5, 9 — הרצה; 4 — כל אפשרות, רק `validBooks` נכשלת (`has private access in Shelf`); 3 — 16 צירופים
  (דף javadoc + הרצת `new Pool(9)`); 2, 6, 7, 8 — 16 צירופים; 10 — 64; בכל אחת פתרון יחיד.

### מקבץ 03 — `classAPI_4.6_03.json` (נמסר 13.12.2026)
- 6 שאלות השלמה (5, 7, 8 cloze; 6, 9, 10 gapselect), 4 MC, בלי שאלה מילולית.
- **מחלקות:** `Bike` (`@return` שמתאר גם את המקרה החריג), `Tent` (מימוש `people > 1` מול התיעוד 1–8 ←
  `new Tent(1)`), `Alarm` (ברירת מחדל לכל רכיב בנפרד; קלט `25 30 10` ← `alarm 07:40`), `Wallet` (מעקב; `pay` שווה
  ליתרה מותר), `HourMinute` (תיקון `getLater(0, diff)` ← `getLater(diff, 0)`), `Battery` (`Math.max`/`Math.min`,
  `<` מול `<=`), `Release` (`next` אחרי minor 9 ← `v3.0`, `equals` מול `==`), `TimePoint` (שתי נסיעות, שרשור
  `getLater(...).getLater(...)`, `minutesTo` ← `wait 90`), `ClockFace` (משמרת 22:00 + 9 ← `07:00 +1` עם `before`),
  `Slot` (שיטה סטטית `earlier` וזימון מקונן).
- **נפסלו מראש:** `getLater(0, diff * 60)` (5), `new Release(3, 0)` ו-`r2.equals(r1.next())` (7),
  `dep2.getLater(4, 40)` (8), `earlier(s1, s3)` ו-`a.before(a)` (10) — כולם פתרון כפול.
- **תוקן בכוח הגס (6):** בבדיקה אחת של `isLow` בגבול 20, גם `_charge > LOW_LEVEL` נתן `false` — נוספה בדיקה
  של `isLow` בטעינה 0.
- **כיווניות:** קריאה עם ארגומנט בתוך הסבר עברי (`end.before(start)`) נכשלת ב-`validate.py` (מילה אחרי `(`
  בלי RLM) — ניסוח במילים, והקריאה בבלוק הקוד.
- **אימות:** 1 — כל תיאור מול השיטה ב-Java על `hours` מ-5- עד 10 · 2 — כל זימון מול מימוש לפי התיעוד ·
  3 — כל קלט ב-stdin · 4 — הרצה · 5 — 4 צירופים (והשורה שבהערה אכן מדפיסה `11:19`) · 6, 7, 8, 10 — 64 · 9 — 16;
  בכל אחת פתרון יחיד.

### מצב הפרק (13.12.2026)
- שלושת המקבצים של השאלות הסגורות נמסרו. **הפרק נעצר כאן** (`unit4_shared.md` סעיף 4.9); שאלות הכתיבה —
  אחרי שהשאלות הסגורות של כל היחידה יושלמו.
- **שמות שנוצלו בפרק:** `Lamp`, `Cake`, `Kettle`, `Speaker`, `Drone`, `Bottle`, `Elevator`, `Fan`, `Scoreboard`,
  `Thermostat`, `Oven`, `Printer`, `Pool`, `Shelf`, `Microwave`, `Watch`, `Locker`, `Dimmer`, `Aquarium`, `Moment`,
  `Bike`, `Tent`, `Alarm`, `Wallet`, `HourMinute`, `Battery`, `Release`, `TimePoint`, `ClockFace`, `Slot`.

### הצעה לשיחת הבקרה
- `unit4_shared.md` סעיף 2.1 / 4.4: מסגרת API בשאלה — JavaDoc והצהרות עם `{ ... }`, ובראשה
  `// API only - the code is not given`; לגזור אותה אוטומטית מהמימוש שהורץ.
- `javadoc -Xdoclint` כדי לאמת שאלות על הערות תיעוד — לרשום ב-`closed_questions.md` סעיף 5.1.

### הצעה לשיחת הכלים
- `validate.py`: לקבל RLM לפני `@` בתחילת צירוף לטיני (`‏@param`), כדי שאפשר יהיה לכתוב תגי JavaDoc
  בטקסט עברי. עד אז — בלי `@` בטקסט עברי.

### מה נעשה בהצעות (2026-12-14)
- **שיחת הבקרה:** קומיט `cacaa3c` בענף `claude/unit4-class-writing-15dda1`. צורת מסגרת ה-API נכנסה ל-`unit4_shared.md` סעיף 2.1. אימות ב-`javadoc` והכלל "תגים בלי `@` בטקסט עברי" נכנסו לסעיף 4.4. ההצעה ל-`closed_questions.md` הועברה לשיחת הניהול.
- **שיחת הכלים:** קומיט `87341c7` בענף `claude/tools-consolidation-maintenance-5151bc`, עוד לא מוזג ל-`main`.
  - **`@` בטקסט עברי:** בבדיקה ב-Chromium נמצא ש-RLM לבד לא מספיק, כי ה-`@` מוצג בצד הלא נכון. הצורה הנכונה היא RLM ואחריו LRM (U+200F U+200E) לפני ה-`@`. `validate.py` מחייב עכשיו את הצורה הזו.
  - **סוגריים ומירכאות:** צירוף לטיני יכול להיפתח בסוגר או במירכאות, וה-RLM בא לפניהם.
  - אחרי המיזוג אפשר לכתוב `@` בטקסט עברי. עד אז, כמו בפרק הזה, כותבים את שם התג בלי `@`.
- **2026-12-14, אחרי המיזוג ל-`main` (קומיט `0afe715`):** החזרתי את ה-`@` לשמות התגים בטקסט העברי, בצורה `‏‎@param` (RLM ואחריו LRM). ההחלפה נעשתה ב-16 מקומות: 15 במקבץ 01 ואחד במקבץ 02. שלושת הקבצים עוברים את `validate.py` מ-`main`.

### הערות המשתמש על מקבץ 03 (2026-12-14)
- **שאלה 1 (`Bike`):** במסיחים של `@return` נכתבו ערכי הקבועים כמספרים (15, 60). אם ערך של קבוע ישתנה, ההערה כבר לא תהיה נכונה, והתפקיד של הקבוע הולך לאיבוד. תיקנתי: `@return PRICE_PER_HOUR per hour, at most MAX_PRICE; ...`. אימתתי ב-Java שרק האפשרות הנכונה מתאימה לשיטה בכל מספר שעות בין 5- ל-10.
  - **כלל:** הערת תיעוד מתייחסת לשם הקבוע, ולא לערך שלו. בדקתי את שלושת המקבצים, ואין מקום נוסף שבו ערך של קבוע כתוב במספרים.
- **שאלה 3 (`Alarm`):** השורה `new Alarm(25, 90)` בהסבר לא הייתה קשורה לפתרון, ולכן הוסרה.
