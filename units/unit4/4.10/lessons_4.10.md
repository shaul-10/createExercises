# פרק 4.10 — יחסים בין אובייקטים מורכבים — לקחים

## שאלות סגורות

### החלוקה המאושרת לרמות (14.12.2026)
- **01** — היחס מוגדר במחלקה המורכבת · הצהרות `equals`/`before`/`after` (פרמטר מסוג המחלקה המורכבת) ·
  אופן ההשוואה לכל תכונה (`int` ב-`==`, `String` ואובייקט ב-`equals`) · פלט `equals` (זוג זהה, שונה בתכונה
  אחת) · `before`/`after` לזמנים שונים · יחס לפי תכונה בסיסית · גישה ל-`e._start._hour` (שגיאה) מול `e._title` ·
  השלמה פשוטה.
- **02** — מסיחים שמתקמפלים (`_start == e._start`, `||`, `_x == _x`, היפוך) · אותה שעה: `before` ו-`after`
  שניהם `false` · `after` נכון מול שגוי · `longer` עם `>=` · השוואה דרך getters מול `equals` · ארגומנט מסוג
  שגוי · aliasing · `equals` אחרי setter. רוב המקבץ השלמה.
- **03** — `equals` חלקית ואיזה זוג חושף · `after` כ-`!before(e) && !equals(e)` שגויה במחלקה מורכבת · יחס לפי
  מפרט עם שתי תכונות-אובייקט או שתי מחלקות פנימיות · מיון שלושה · שילוב `before` ו-`longer` · מעקב ארוך
  עם setters/getters/aliasing · התאמת קלט לפלט · לכל היותר שאלה מילולית אחת.

### מקבץ 01 — `compositeRelations_4.10_01.json` (14.12.2026)
- **מחלקות (מורכבת / פנימית):** `Lesson`/`DayTime` (הצהרת `before`), `Recital`/`ClockTime` (שורת `return` של
  `equals`), `Seminar`/`TimeOfDay` (`==` מול `equals`, `Robots` 10:00/40), `Game`/`Kickoff` (`Lions` 19:30/90,
  19:45, `Tigers`), `Lecture`/`StartAt` (`Physics` 09:30, `History` 11:15), `Hike`/`MeetTime` (`longer` — 12, 9, 12
  ק"מ), `Tour`/`Departure` (`t2.after(t1)` ← `t1.before(t2)`), `Workshop`/`Timing` (`_timing._hour` — private),
  `Concert`/`Venue` (`Echo`/`Nova`, `Haifa`, `Main`/`Small`, 120/90), `Rehearsal`/`HourMark` (`Choir` 17:40,
  `Band` 18:15).
- **התפלגות:** 7 MC, gapselect אחת (9), שתי cloze (6, 10).
- **הבנייה:** סקריפט — המימוש המלא של המחלקה הפנימית (עם JavaDoc) הוא המקור, ומסגרת ה-API נגזרת ממנו.
  המחלקה הפנימית מוצגת כקוד רק כשהשאלה תלויה בתכונות שלה (8, 9); בשאר — API בלבד.
- **חריגה מהטבלה (שאלה 10):** החור השני תוכנן בתנאי של `RehearsalUser`. אבל `before` הפוכה יחד עם תנאי
  הפוך שקולים לתשובה בכל קלט, ו-`equals` במקום `before` יחד עם `r1.before(r1)` נותנת `true` — פתרונות כפולים
  שאינם ניתנים להפרדה בתנאי אחד. החור השני הועבר ל-`return` של `after` (`other.before(this)`), ופלט של ארבע שורות.
- **`equals` של `Object`:** מסיח כמו `_start.equals(other._start)` מתקמפל גם כשלמחלקה הפנימית אין `equals` משלה —
  דרך `equals(Object)`, שלא נלמד. לכן ב-`HourMark` (שאלה 10) ה-API כולל `equals`. כלל: כשמסיח קורא ל-`equals`
  על אובייקט פנימי — לוודא שהמחלקה הפנימית מגדירה אותה.
- **בלי `==` על `String`** בחורים של שאלה 9 (ליטרלים זהים ← `true`, פתרון כפול). במקומו
  `_band.length() == other._band.length()` עם `Echo`/`Nova` באותו אורך.
- **אימות:** כל הקוד הורץ (מסגרת לקובץ, `javac`). 1 — כל הצהרה קומפלה, רק התשובה עוברת · 2 — כל שורה במחלקה
  עם זוג זהה ושלושה ששונים בתכונה אחת; רק התשובה נותנת `true false false false` · 3, 4, 5 — הרצה · 7 — הדפסה
  מתוך `before` (`call Old City before Harbor`) · 8 — רק התשובה נכשלת (`_hour has private access in Timing`) ·
  כוח גס: 6 — 16, 9 — 64, 10 — 16 צירופים, פתרון יחיד בכל אחת. `validate.py` — עבר בלי אזהרות.
- **כיווניות — שם תכונה עם קו תחתון (15.12.2026, הודעת שיחת הבקרה, קומיט `e7d4961`):** לפני `_start` בטקסט
  עברי — RLM ומיד אחריו LRM. תוקנו 5 מופעים בהסברים של מקבץ 01; `validate.py` (מ-`main`) עבר. הגרסה
  שבענף הבקרה ישנה יותר (`c3d6835`) ומסמנת בטעות מילה בתוך סוגרי זימון — לבדוק מול `main`.
- **התנגשות שמות עם 4.7 ו-4.8 (15.12.2026):** שלושת המקבצים נכתבו במקביל (קומיטים בהפרש של דקה ב-14.12), ולכן
  שמונה שמות במקבץ 01 כבר נוצלו שם: `DayTime`, `Lecture`, `Workshop`, `Concert` (4.7) · `DayTime`, `Concert`,
  `Seminar`, `Tour`, `Rehearsal`, `HourMark` (4.8). הוחלפו במקבץ 01: `DayTime`←`PeriodStart`, `Lecture`←`Talk`,
  `Workshop`←`Clinic`, `Concert`←`Gig`, `Seminar`←`Webinar`, `Tour`←`Excursion`, `Rehearsal`←`Audition`,
  `HourMark`←`CallTime`. הכול נבנה ואומת מחדש (אותם ערכים, אותן תוצאות כוח גס). גם בין 4.7 ל-4.8 יש התנגשות
  (`Concert`, `DayTime`, `Meeting`) — לטיפול שיחת הבקרה.
  **עדכון (15.12.2026, `unit4_shared.md` סעיף 4.1, קומיט `e6730ee`):** כלל ייחודיות השמות בין פרקים בוטל.
  השמות שכבר הוחלפו נשארים כמו שהם. מכאן והלאה אין בדיקת שמות מול ענפים אחרים, ובתוך מקבץ רצוי לחזור על
  אותה מחלקה פנימית בכמה שאלות (רק לא שם אחד לשני תפקידים). `Time`, `Event` ו-`Flight` עדיין לא משמשים כשם.
- **מספרים בספרות (15.12.2026, `unit4_shared.md` סעיף 4.4, קומיט `4eab8e0`):** נבדקו מקבצים 01 ו-02 — אין מספר
  במילים ואין טקסט עברי באף מסיח, תשובה או אפשרות פער (כולן קוד או פלט לטיני). לא נדרש תיקון; `validate.py` עבר.
- **RLM כפול** בתחילת חמישה הסברים (RLM מפורש ועוד אחד מהסקריפט) — הוסר. `validate.py` לא מזהה RLM כפול.

### מקבץ 02 — `compositeRelations_4.10_02.json` (15.12.2026)
- **מחלקות (מורכבת / פנימית):** `Screening`/`ReelTime` (`Dune`/`Heat` 20:15), `Ballet`/`StageTime` (`Giselle`
  19:00/24, `==` על התכונה), `Regatta`/`GunTime` (`Eilat` 10:30/12, `r3 = r1`, `setStart` ← 11:00),
  `Gondola`/`LiftTime` (`Masada`, `Hermon`; `g1.before(g2.getStart())`), `Trip`/`TripStart` (`shorter` דרך `longer`,
  3/5/3 ימים), `Broadcast`/`AirTime` (שיטה סטטית `same` עם getters; `News`/`Jazz`, 21:00, 25), `Opera`/`CurtainTime`
  (`Carmen`/`Tosca`, 20:00, 3 מערכות), `Parade`/`MarchTime` (`Purim` 10:00, `Pride` 12:30, `Carnival` 10:00),
  `Picnic`/`PicnicTime` (`Yarkon` 12:00/13:30, setter), `Workday`/`ClockIn` (`Dana`, כניסה/יציאה, `w4` מוחלף).
- **התפלגות:** 5 MC, 2 gapselect (6, 9), 3 cloze (7, 8, 10). אין חריגות מהטבלה.
- **מחלקה פנימית עם בנאי העתקה** (`copy` ב-API) — ל-getter שמחזיר עותק ול-setter שמעתיק (4.8–4.9).
- **השוואה בצד המשתמש (6):** שיטה סטטית `same` ב-`BroadcastUser` — כך ארבעה זוגות נבדקים בהרצה אחת וכל מסיח
  נפסל בזוג משלו. `a.getStart() == b.getStart()` — שני עותקים חדשים, תמיד `false`.
- **שאלה 9:** `p1.setStart(new PicnicTime(13, 30))` גם הופך את השניים לשווים — נפסל בזכות השורה `p1 ...` בפלט.
- **RLM כפול** חזר בשני הסברים (RLM מפורש בטקסט המקור לפני `^`) — הוסר. לבדוק `‏‏` אחרי כל בנייה.
- **אימות:** 1, 2, 3 — הרצה · 4 — כל שורה בנפרד, רק התשובה נכשלת (`LiftTime cannot be converted to Gondola`) ·
  5 — כל `return` בנפרד, רק התשובה נותנת את הפלט (`!longer(other)` נכשל ב-`t1 shorter t3`) · כוח גס: 6 — 64,
  7 — 16, 8 — 4, 9 — 16, 10 — 16 צירופים, פתרון יחיד בכל אחת. `validate.py` מ-`main` — עבר.
