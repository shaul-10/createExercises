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
