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

### הצעה לשיחת הכלים
- `validate.py`: לקבל RLM לפני `@` בתחילת צירוף לטיני (`‏@param`), כדי שאפשר יהיה לכתוב תגי JavaDoc
  בטקסט עברי. עד אז — בלי `@` בטקסט עברי.
