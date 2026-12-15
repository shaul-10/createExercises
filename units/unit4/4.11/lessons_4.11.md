# פרק 4.11 — שיטות של האובייקט המורכב — לקחים

## שאלות סגורות

### החלוקה המאושרת לרמות (14.12.2026)
- **01** — הצהרות `getEndTime` (`Time`, בלי פרמטר), `overlap` (`boolean`, פרמטר מסוג המחלקה המורכבת),
  `difference` (`int`) · נשאל ופרמטר ב-`_startTime.getNext(_duration)` · שעת סיום פשוטה (בלי חצות) ·
  `toString` בצורה `title HH:MM - HH:MM` · `getEndTime` מחזירה אובייקט חדש וההתחלה לא משתנה ·
  `overlap` לזוג בלי חפיפה ולזוג עם חפיפה חלקית · `difference` כשהנשאל ראשון · זימון בצד המשתמש
  ושגיאת קומפילציה (`_startTime` מבחוץ, `Time` ל-`int`) · השלמת `getEndTime` ו-`toString`.
- **02** — `overlap` בשני הכיוונים: חלקית, מלאה (אירוע בתוך אירוע), נוגעים (`false`) · `difference` בשני
  הכיוונים, חפיפה ונוגעים ← 0 · השלמת `overlap` ו-`difference` · מסיחים: `getNext()`, `_duration` במקום
  `getEndTime()`, `getEndTime` שמשנה את התכונה (`moveToNext`) · מעבר חצות ב-`getEndTime` וב-`toString` ·
  שיטה חדשה שנשענת על שיטת התכונה.
- **03** — איתור תקלה ב-`overlap` (התחלה זהה, בחירת הזוג שחושף, תיקון) · איתור תקלה ב-`difference` ·
  מעבר חצות שמשבש `overlap`/`difference` · התאמת זימון לפלט · שיטה לפי מפרט (`contains`, נכנס במרווח,
  שיטה שמחזירה אירוע חדש) · שתי תכונות מאותה מחלקה פנימית או משתי מחלקות · מעקב ארוך עם 4.9–4.10 ·
  לכל היותר שאלה מילולית אחת.
- **החלטות:** המחלקה הפנימית דרך ה-API בלבד, בשם ייחודי (לא `Time`); בשאלה שתלויה בחצות או בשלילי —
  התיעוד מגדיר את ההתנהגות. הבאג של `overlap` בהתחלה זהה — ב-02 כמעקב בלבד, ב-03 איתור ותיקון;
  בשאר השאלות לא נשענים עליו. בלי הפניה ל-`Event`/`Flight` של הכיתה.
- בזמן החלוקה לא היו קבצים של 4.7–4.12 באף ענף.

### מקבץ 01 — `compositeMethods_4.11_01.json` (15.12.2026)
- **מחלקות (פנימית / מורכבת):** `TimeTick`/`Briefing` (איזו שיטה של התכונה), `HourDot`/`Opera` (19:30 + 150 ←
  `22:00`), `TimePin`/`Lab` (`getEndTime` לא משנה — `Biology at 08:45`), `WallTime`/`Interview` (`m._start` מבחוץ),
  `MinuteMark`/`Ballet` (סוגי ההחזרה של שלוש השיטות), `TimeMark`/`Broadcast` (16:40 + 35), `DialTime`/`Sailing`
  (`sailing 07:30 - 11:15`), `ClockPin`/`Screening` (overlap: 09:10/80 מול 11:00/45 ו-10:00/60), `TimeSpot`/`CityWalk`
  (difference 40), `TimeOfClass`/`Yoga` (18:15/75 מול `pilates` 19:00/45; `DEF_HOUR` במסגרת ה-API).
- 4 השלמה (5, 10 gapselect; 6, 7 cloze), 6 MC. בלי חצות, בלי התחלה זהה ובלי אירועים נוגעים.
- **נבנה מסקריפט:** המחלקה הפנימית נוצרת ממפרט אחד — מימוש מלא להרצה ומסגרת API לשאלה.
- **פתרונות כפולים שנמנעו בתכנון (10):** `p.getEndTime()` היה נותן 19:30 עם `pilates` של 30 דקות — הוארך ל-45;
  `p.overlap(y)` שקול ל-`y.overlap(p)` (חפיפה סימטרית) — הוחלף ב-`y.overlap(y)` (← false).
- **`validate.py`:** הערה בסוף שורת `} else if (...) {` נכשלת — ההערות "this one is first" עברו לשורה משלהן.
- **אימות:** 1, 2, 3, 8, 9 — הרצה; 4 — כל אפשרות קומפלה, רק `m._start` נכשלת; כוח גס: 5 — 64, 6 — 16, 7 — 16,
  10 — 64 צירופים, פתרון יחיד בכל אחת. `validate.py` עבר.
- **15.12.2026 — שמות ששונו:** אחרי הקומיט נמצאו 13 שמות שכבר נוצלו ב-4.7, 4.8 ו-4.10 (בענפים שלהם, בקומיטים
  מוקדמים יותר): `DayTime`, `Lecture`, `ClockTime`, `Concert`, `TimeOfDay`, `Seminar`, `Meeting`, `HourMark`,
  `Rehearsal`, `Webinar`, `Hike`, `ClockMark`, `Tour`. הוחלפו (הרשימה למעלה), כותרות `Carmen`, `safety`,
  `sailing`. כל המקבץ הורץ מחדש: אותן תוצאות, כוח גס 64/16/16/64 — פתרון יחיד. **לבדוק שמות בכל הענפים גם
  רגע לפני ה-JSON, לא רק לפני הטבלה.**
- **כלל כיווניות חדש (שיחת הבקרה, `unit4_shared.md`, קומיט `e7d4961`):** שם תכונה בקו תחתון בטקסט עברי —
  RLM ומיד LRM (`‏‎_start`). הוחל ב-01 (5 מופעים); `validate.py` עבר.
- **15.12.2026 — עוד 5 שמות ב-01, באישור המשתמש:** `Briefing` (4.7/01), `Opera`, `Ballet`, `Broadcast`, `Screening`
  (4.10/02; `Screening` גם בתכנון של 4.7) ← `SafetyDrill`, `OperaNight`, `BalletShow`, `RadioShow`, `FilmNight`.
  גם ההחלפה הקודמת (13 שמות) אושרה בדיעבד. הכלל: הפרק עם המספר הנמוך שומר על השם; בדיקה בלי הבדל אותיות.

### מקבץ 02 — טבלה מאושרת (15.12.2026), שמות שמורים
`TimeDot`/`Barbecue`, `TimeTag`/`Gala`, `TimeSign`/`Nap`, `DayMark`/`Stroll`, `HourTag`/`Debate`,
`ClockTag`/`Recording`, `HourSign`/`Checkup`, `ClockDot`/`Training`, `TimeKey`/`StreetFair`,
`MinuteTag`/`WeddingDinner` (ו-`<Class>User` לכל אחת). `Picnic`, `Parade`, `Banquet` הוחלפו — שמורים ל-4.7/02.
