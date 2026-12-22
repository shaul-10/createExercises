# פרק 4.5 — טיוטה לשאלות ההמשך (שלב ב')

> נכתב בשלב א', 18.12.2026. **טיוטה בלבד** — בלי שלד, בלי פתרון ובלי אימות. הערכים בצעדי הבדיקה הם
> תכנון, ויאומתו בהרצת Java בשלב ב'.
>
> **נקודת הפתיחה:** קובצי `units/unit4/4.1/stories/` (בנאי ו-`toString`), ועליהם מה ש-4.2–4.4 יוסיפו לפי
> מפת הסיפורים: קבועים `MIN_`/`MAX_`/`DEF_`, חוקיות בבנאי, getters ו-setters בשמות הרגילים (`getRow`,
> `setRow`), `equals` (4.3) ושיטת יחס (4.4). שמות הקבועים והשיטות כאן לפי המפה. אם 4.2–4.4 יבחרו
> אחרת, הטיוטה תתעדכן לפי הקובץ שיימסר ב-`writing/prev/`.
>
> **מה משותף לכל הסיפורים ב-4.5:**
> - **שיטה שמחזירה אובייקט:** בודקים את ה-`toString` שלו, וגם שהמקורי לא השתנה.
> - **מעברים וגבולות** (סוף שורה, סוף חודש, 99 אגורות) נבדקים בצעדים.
> - **ערך שלילי בהעמסה** שמגיע לבנאי, שבוחר ברירת מחדל — נבדק בהרצה.
> - שיטות קיימות לא משתנות. נוספות רק שיטות חדשות.
> - **void:** אין שיטת void בסיפורים. בפרק כבר יש שתיים בשאלות העצמאיות (`Odometer`, `Garage`), והמפה
>   מגדירה לכל הסיפורים שיטות שמחזירות אובייקט חדש.

## רמות

| רמה | סיפורים |
|---|---|
| 1 | `Seat`, `Money` |
| 2 | `Point`, `Version`, `CalDate` |
| 3 | `Square`, `Card` |

כמו ב-4.1. ברמה 3 השיטות החדשות לא מוצהרות בשלד, רק מתוארות בשאלה.

---

## `Seat` — רמה 1

- **נוסף:** `Seat getNext()` — המושב הבא. אחרי `MAX_NUMBER` עוברים למושב 1 בשורה הבאה. אחרי המושב
  האחרון באולם, האובייקט החדש נוצר דרך הבנאי, ושורה 31 הופכת לברירת המחדל (החלטה במפה, 18.12.2026) ·
  `int distance(Seat s)` — מספר המושבים ביניהם לפי סדר המושבים באולם, גם בין שורות:
  `|((r1 - 1) * MAX_NUMBER + n1) - ((r2 - 1) * MAX_NUMBER + n2)|`. אין ערך מיוחד כמו `-1` · העמסה
  `Seat getNext(int seats)` — קדימה כמה מושבים, באותה שורה או בשורות הבאות (`/` ו-`%`).
- **בדיקה שמחברת בין השיטות:** `s.distance(s.getNext(k)) ==> k`.
- **צעדים לדוגמה:**
  - `Seat s1 = new Seat(5, 40)` · `s1.getNext().toString() ==> "row 6 seat 1"` ·
    `s1.toString() ==> "row 5 seat 40"`.
  - `s2 = new Seat(5, 12)`, `s3 = new Seat(5, 20)` · `s2.distance(s3) ==> 8` · `s3.distance(s2) ==> 8`.
  - `s2.getNext(30).toString() ==> "row 6 seat 2"` · `s2.distance(s2.getNext(30)) ==> 30`.
  - `new Seat(30, 40).getNext()` — מחוץ לטווח, ברירת המחדל של הבנאי.

## `Money` — רמה 1

- **נוסף:** `Money add(Money m)` — סכום חדש. אגורות מעל 99 עוברות לשקלים · `Money times(int n)` ·
  `int difference(Money m)` — ההפרש באגורות, עם `Math.abs` · העמסה `Money add(int shekels, int agorot)`.
- **רמז אפשרי:** לחשב באגורות (`_shekels * 100 + _agorot`), ולהחזיר `new Money(total / 100, total % 100)`.
- **צעדים לדוגמה:**
  - `Money m1 = new Money(12, 75)`, `m2 = new Money(3, 40)` · `m1.add(m2).toString() ==> "16.15"` ·
    `m1.toString() ==> "12.75"`.
  - `m2.times(3).toString() ==> "10.20"` · `m1.difference(m2) ==> 935`.
  - `m1.add(0, 25).toString() ==> "13.00"`.

## `Point` — רמה 2

- **נוסף:** `Point moveRight(int steps)` ו-`Point moveUp(int steps)` — נקודה חדשה · `int distance(Point p)` —
  `|dx| + |dy|` · העמסה `Point move(int dx, int dy)`. מחוץ ל-0–`MAX_COORD` — הבנאי בוחר ברירת מחדל.
- **בחירה לשלב ב':** אם `move(dx, dy)` נכתבת בעזרת `moveRight` ו-`moveUp`, זו שיטה שקוראת לשיטה אחרת
  של התלמיד — מתאים לרמה 3. ברמה 2: שלוש השיטות נכתבות ישירות, והקריאה ביניהן רק מוצעת.
- **צעדים לדוגמה:**
  - `Point p1 = new Point(3, 7)` · `p1.moveRight(4).toString() ==> "(7, 7)"` · `p1.toString() ==> "(3, 7)"`.
  - `p1.distance(new Point(10, 2)) ==> 12`.
  - `p1.move(-5, 0).toString()` — x שלילי, ברירת המחדל של הבנאי.

## `Version` — רמה 2

- **נוסף:** `Version nextPatch()` · `Version nextMinor()` — מאפסת את patch · `Version nextMajor()` — מאפסת
  את minor ואת patch · העמסה `Version next(int level)` — 1 major, 2 minor, 3 patch, ואחרת גרסה זהה.
  `next(int)` קוראת לשלוש האחרות.
- **גבול — לא נבדק** (החלטה במפה, 18.12.2026): בשאלה כתוב שאפשר להניח שהחלק שגדל קטן מ-`MAX_PART`.
  מעבר ל-minor הבא היה מחייב ש-`nextPatch` תקרא ל-`nextMinor`, וזו רמה 3. ודרך הבנאי, `2.10.99` היה
  הופך ל-`2.10.0`, גרסה "אחורה".
- **צעדים לדוגמה:**
  - `Version v1 = new Version(2, 10, 3)` · `v1.nextMinor().toString() ==> "2.11.0"` ·
    `v1.toString() ==> "2.10.3"`.
  - `v1.nextMajor().toString() ==> "3.0.0"` · `v1.next(3).toString() ==> "2.10.4"`.

## `CalDate` — רמה 2

- **נוסף:** `CalDate getNext()` — היום הבא, עם מעבר חודש ושנה (30 ימים בכל חודש) · העמסה
  `CalDate getNext(int days)` · `int difference(CalDate d)` — ההפרש בימים, עם `Math.abs`.
- **רמז אפשרי:** מספר ימים מנקודת התחלה (`_year * 360 + (_month - 1) * 30 + _day - 1`).
  `getNext(int)` עם מספר שלילי שמגיע לבנאי — ברירת מחדל.
- **צעדים לדוגמה:**
  - `CalDate d1 = new CalDate(30, 12, 2026)` · `d1.getNext().toString() ==> "01/01/2027"` ·
    `d1.toString() ==> "30/12/2026"`.
  - `new CalDate(28, 2, 2027).getNext(5).toString() ==> "03/03/2027"`.
  - `d1.difference(new CalDate(5, 1, 2027)) ==> 5`.

## `Square` — רמה 3

- **נוסף:** `Square move(int cols, int rows)` — משבצת חדשה. מחוץ ללוח — ברירת המחדל של הבנאי ·
  `int distance(Square s)` — מספר הצעדים של מלך: `Math.max(|dcol|, |drow|)` · `boolean sameDiagonal(Square s)` —
  `|dcol| == |drow|`.
- **`char`:** `(char) (_column + cols)` — המרה מפורשת. מלכודת שכדאי להזכיר בשאלה: `_column + cols` הוא
  `int`.
- **צעדים לדוגמה:**
  - `Square q1 = new Square('e', 4)` · `q1.move(2, 3).toString() ==> "g7"` · `q1.toString() ==> "e4"`.
  - `q1.distance(new Square('b', 6)) ==> 3` · `q1.sameDiagonal(new Square('h', 7)) ==> true`.
  - `q1.move(5, 0)` — מחוץ ללוח, ברירת המחדל.

## `Card` — רמה 3

- **נוסף:** `Card getNext()` — הקלף הבא באותה צורה. אחרי 13 חוזרים ל-1, עם `%` · `int difference(Card c)` —
  ההפרש בערך, עם `Math.abs` · אפשרות להעמסה `Card getNext(int steps)`, כך ש-`getNext()` קוראת לה.
- **צעדים לדוגמה:**
  - `Card c1 = new Card(13, 'H')` · `c1.getNext().toString() ==> "1 of H"` · `c1.toString() ==> "K of H"`.
  - `new Card(12, 'S').difference(new Card(3, 'D')) ==> 9`.
  - `new Card(11, 'C').getNext(4).toString() ==> "2 of C"`.

---

## החלטות מהמפה (שיחת הבקרה, 18.12.2026, קומיט `220603d`)

- **ערך מחוץ לטווח באובייקט שמוחזר ← ברירת המחדל של הבנאי.** הכלל לכל הסיפורים (`Seat`, `Point`,
  `Square`, `CalDate`, `Cabin` בעצמאיות).
- `Seat.distance` לפי סדר המושבים באולם, גם בין שורות. `Version.nextPatch` ב-`MAX_PART` — לא נבדק.
- **מ-4.4:** ב-`Point` הציר `y` גדל כלפי מעלה, ולכן `moveUp` מגדילה את `y` · ב-`Money` יש `moreExpensive`
  במקום `sameAmount` · סדר הצורות ב-`Card`: `C < D < H < S`. אף אחד מהם לא משנה את שיטות 4.5, אבל אותן
  שיטות יופיעו בקובץ שבתיקייה `prev/`.

## פתוח לשלב ב'

- שמות הקבועים והשיטות של 4.2–4.4 — לפי הקבצים שיימסרו.
- `Card` ו-`Square` ברמה 3: לכל אחד שיטה שקוראת לשיטה אחרת של התלמיד (`getNext()` דרך `getNext(int)`;
  `sameDiagonal` אולי דרך שיטת עזר).
