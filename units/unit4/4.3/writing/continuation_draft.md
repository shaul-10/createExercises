# פרק 4.3 — טיוטה לשאלות ההמשך (שלב ב')

**נכתב: 18.12.2026, שלב א'.** בלי שלד, בלי פתרון ובלי אימות. נקודת הפתיחה: קובצי
`units/unit4/4.1/stories/` (בנאי ו-`toString`), ומה ש-4.2 יוסיף לפי מפת הסיפורים: קבועים
`MIN_`/`MAX_`/`DEF_`, חוקיות בבנאי, getters ו-setters בשמות הרגילים (`getRow`, `setRow`).
**כשהטיוטה של 4.2 תגיע — לבדוק שהשמות והטווחים כאן תואמים לה.**

## מה נוסף בכל סיפור ב-4.3

- **שיטה אחת חדשה:** `public boolean equals(<Story> other)`, בסגנון השקפים — `if`/`else` עם
  `return true`/`return false`, וגישה לתכונות הפרמטר (`other._row`).
- **שיטות קיימות לא משתנות.** הקובץ מ-4.2 נשאר כמו שהוא, ו-`equals` מתווספת בסופו — מתאים לכלי
  כפי שהוא היום (כל רכיב של `prev` נשאר בלי שינוי).
- **אסור:** `this`, `return` מקוצר של ביטוי בוליאני (4.4), `equals(Object)` — הארגומנט תמיד מאותה מחלקה.
- **הבדיקות בכל סיפור** (`unit4_shared.md` סעיף 4.2): זוג שווה (שני `new` עם אותו תוכן) ← `true`;
  אובייקט שונה בכל תכונה לחוד ← `false`; `(a == b) ==> false` על הזוג השווה; בחלק מהסיפורים —
  aliasing עם setter של 4.2, ואחריו `equals`.

## לפי סיפור

| סיפור | רמה | `equals` משווה | צעדי בדיקה לדוגמה | הערה |
|---|---|---|---|---|
| `Seat` | 1 | `_row`, `_number` | `Seat s1 = new Seat(5, 12)` · `Seat s2 = new Seat(5, 12)` · `s1.equals(s2) ==> true` · `new Seat(6, 12)` ← `false` · `new Seat(5, 13)` ← `false` · `Seat s3 = s1` · `s3.setRow(9)` · `s1.getRow() ==> 9` · `s1.equals(s2) ==> false` | aliasing פשוט, כמו בהודעת הפתיחה |
| `Money` | 1 | `_shekels`, `_agorot` | `new Money(12, 5)` מול `new Money(12, 5)` ← `true` · `new Money(12, 50)` ← `false` · `new Money(5, 12)` ← `false` | סכום הפוך (5.12 מול 12.05) — מראה שהסדר חשוב |
| `Point` | 2 | `_x`, `_y` | `new Point(3, 7)` מול `new Point(3, 7)` ← `true` · `new Point(7, 3)` ← `false` · `new Point(3, 8)` ← `false` | נקודה הפוכה — `false`. ערך לא חוקי ← `DEF_` ואז שווה לנקודה עם ברירת המחדל |
| `Version` | 2 | `_major`, `_minor`, `_patch` | `new Version(2, 10, 3)` מול `new Version(2, 10, 3)` ← `true` · שונה בכל אחד משלושת החלקים ← `false` | שלוש תכונות — שלוש בדיקות שונות |
| `CalDate` | 2 | `_day`, `_month`, `_year` | `new CalDate(5, 3, 2027)` מול אותו תאריך ← `true` · `new CalDate(3, 5, 2027)` ← `false` · שנה אחרת ← `false` | יום וחודש הפוכים — `false` |
| `Square` | 3 | `_column` (`char`, ב-`==`), `_row` | `new Square('e', 4)` מול `new Square('e', 4)` ← `true` · `new Square('d', 4)` ← `false` · `new Square('e', 5)` ← `false` | `char` משווים ב-`==`, לא ב-`equals` — נקודה טובה לשאלה ברמה 3 |
| `Card` | 3 | `_value`, `_suit` (`char`) | `new Card(12, 'H')` מול `new Card(12, 'H')` ← `true` · `new Card(12, 'S')` ← `false` · `new Card(11, 'H')` ← `false` | ברמה 3 — רק הממשק; `equals` לא מוצהרת בשלד |

## מול מה ש-4.2 מסר (22.12.2026, קומיט `e80ebe2`)

- **נבדק ומתאים** (שיחת הבקרה): השמות והטווחים בטבלה למעלה.
- **`Money`:** שקלים מ-0 בלי מקסימום (`MIN_SHEKELS`, `DEF_SHEKELS`), אגורות 0–99.
- **`Card`:** צורה לא חוקית הופכת ל-`HEARTS` (`DEF_SUIT`); ערך לא חוקי — 1.
- **setters:** לכל תכונה יש setter שמתעלם מבקשה לא חוקית — הבדיקות של aliasing ושל "שינוי ואז `equals`"
  נשענות עליהם.
- **הסוגריים סביב `==` בטסטר** כבר לא נדרשים — הכלי מוסיף אותם (856a331).
- **נבנה בשלב ב'** — ראו `exercises.py` ו-`lessons_4.3.md`.
