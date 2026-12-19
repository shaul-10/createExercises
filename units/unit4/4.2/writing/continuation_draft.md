# פרק 4.2 — טיוטה לשאלות ההמשך (שלב ב')

> נכתב בשלב א', 18.12.2026. **טיוטה בלבד: בלי שלד, בלי פתרון ובלי אימות.**
> נקודת הפתיחה: `units/unit4/4.1/stories/*.java`. בכל אחד מהקבצים יש תכונות `private`, בנאי שמבצע
> השמה ו-`toString`.
> המקורות: מפת הסיפורים `units/unit4/writing_stories_draft.md` ו-`unit4_shared.md` סעיף 4.10.

## מה משותף לכל שבעת הסיפורים

- **מה נוסף:**
  - קבועים `public static final` לגבולות הטווח ולברירות המחדל, בשמות MIN_/MAX_/DEF_.
  - getter לכל תכונה (`getRow`) ו-setter לכל תכונה (`setRow`). ה-setter מתעלם מבקשה לא חוקית.
  - שיטת עזר `private boolean validX` לכל תכונה, שהבנאי וה-setter משתמשים בה. השיטה כתובה
    ב-`if`/`else` עם `return true`/`return false`.
- **שיטה קיימת שמשתנה: הבנאי.** ב-4.1 הוא רק מבצע השמה, ועכשיו נוספת לו בדיקה של כל ערך, וערך לא חוקי מוחלף ב-DEF_.
  `toString` לא משתנה.
  - **מה צריך מהכלי:** היום הכלי דורש שכל רכיב של `prev/` יישאר בלי שינוי. שיחת הבקרה ביקשה
    משיחת הכלים תמיכה בשיטה קיימת שמשתנה. עד שהתמיכה תגיע, שלב ב' של 4.2 ממתין.
  - **שלד הבנאי:** כדאי שהשלד יציג את הבנאי מ-4.1 כפי שהוא, עם הערת TODO שמבקשת להוסיף בדיקה,
    ולא גוף ריק. כך התלמיד רואה מה הוא משנה.
- **הבדיקות בכל סיפור:**
  - getter אחרי יצירה.
  - בנאי עם ערך לא חוקי, שנותן את ערך ה-DEF_.
  - setter חוקי, ובו גם ערך בדיוק על הגבול.
  - setter לא חוקי, שאחריו הערך לא משתנה.
  - בכל טווח — שני הגבולות.
  - `toString` אחרי שינוי, כדי לוודא שהשיטה מ-4.1 עדיין עובדת.
- **רמות:** כמו ב-4.1. רמה 1 — `Seat`, `Money`. רמה 2 — `Point`, `Version`, `CalDate`. רמה 3 — `Square`, `Card`.
  - בשאלת המשך, "רמה" קובעת מה נוסף לשלד. ברמה 1 נתונות ההצהרות של השיטות החדשות.
  - ברמה 3 הממשק מופיע רק בשאלה.
  - הקבועים נתונים ברמות 1–2.
- **שמות הקבועים והטווחים:** לפי המפה. הפרקים 4.3–4.5 בונים על השמות האלה, ולכן לא משנים אותם בלי
  לדווח לשיחת הבקרה.

## הסיפורים

### `Seat` — רמה 1
- **נוסף:**
  - קבועים: `MIN_ROW = 1`, `MAX_ROW = 30`, `MIN_NUMBER = 1`, `MAX_NUMBER = 40`, `DEF_ROW = 1`, `DEF_NUMBER = 1`.
  - שיטות: `getRow`, `getNumber`, `setRow`, `setNumber`, `validRow`, `validNumber`.
- **משתנה:** הבנאי.
- **צעדי בדיקה לדוגמה:**
  - `Seat s1 = new Seat(31, 0)` ← `s1.toString() ==> "row 1 seat 1"`.
  - `s1.setRow(30)` ← `s1.getRow() ==> 30`.
  - `s1.setNumber(41)` ← `s1.getNumber() ==> 1`.

### `Money` — רמה 1
- **נוסף:**
  - קבועים: `MIN_SHEKELS = 0`, `MIN_AGOROT = 0`, `MAX_AGOROT = 99`, `DEF_SHEKELS = 0`, `DEF_AGOROT = 0`.
    לשקלים אין גבול עליון.
  - שיטות: `getShekels`, `getAgorot`, `setShekels`, `setAgorot`, `validShekels`, `validAgorot`.
- **משתנה:** הבנאי.
- **צעדי בדיקה לדוגמה:**
  - `Money m1 = new Money(12, 100)` ← `m1.toString() ==> "12.00"`.
  - `m1.setAgorot(99)` ← `m1.toString() ==> "12.99"`.
  - `m1.setShekels(-1)` ← `m1.getShekels() ==> 12`. בטקסט השאלה: "מינוס 1".

### `Point` — רמה 2
- **נוסף:**
  - קבועים: `MIN_COORD = 0`, `MAX_COORD = 100`, `DEF_COORD = 0`.
  - שיטות: `getX`, `getY`, `setX`, `setY`, `validCoord(int coord)`. שיטת עזר אחת משותפת לשתי
    התכונות, כי הטווח שלהן זהה. זה הבדל מעניין מהשאר.
- **משתנה:** הבנאי.
- **צעדי בדיקה לדוגמה:**
  - `Point p1 = new Point(101, 7)` ← `p1.toString() ==> "(0, 7)"`.
  - `p1.setY(100)` ← `p1.getY() ==> 100`.
  - `p1.setX(-1)` ← `p1.getX() ==> 0`.

### `Version` — רמה 2
- **נוסף:**
  - קבועים: `MIN_PART = 0`, `MAX_PART = 99`, `DEF_PART = 0`.
  - שיטות: getters ו-setters לשלושת החלקים, ו-`validPart(int part)` אחת משותפת.
- **משתנה:** הבנאי.
- **שאלה פתוחה:** אולי ברירת מחדל `DEF_MAJOR = 1`, כדי שגרסה לא חוקית תהיה `1.0.0` ולא `0.0.0`.
  להחליט בשלב ב', ולדווח לשיחת הבקרה אם נבחר.
- **צעדי בדיקה לדוגמה:**
  - `Version v1 = new Version(2, 100, 3)` ← `v1.toString() ==> "2.0.3"`.
  - `v1.setPatch(99)` ← `v1.getPatch() ==> 99`.
  - `v1.setMajor(100)` ← `v1.getMajor() ==> 2`.

### `CalDate` — רמה 2
- **נוסף:**
  - קבועים: `MIN_DAY = 1`, `MAX_DAY = 30`, `MIN_MONTH = 1`, `MAX_MONTH = 12`, `MIN_YEAR = 2000`,
    `DEF_DAY = 1`, `DEF_MONTH = 1`, `DEF_YEAR = MIN_YEAR`.
  - שיטות: getters, setters, `validDay`, `validMonth`, `validYear`.
- **30 יום בכל חודש ובלי שנים מעוברות.** כך כתוב במפה, והמשתמש אישר להשאיר זאת (18.12.2026).
  לכתוב את זה במפורש בטקסט השאלה.
- **משתנה:** הבנאי.
- **צעדי בדיקה לדוגמה:**
  - `CalDate d1 = new CalDate(31, 13, 1999)` ← `d1.toString() ==> "01/01/2000"`.
  - `d1.setDay(30)` ← `d1.getDay() ==> 30`.
  - `d1.setMonth(0)` ← `d1.getMonth() ==> 1`.

### `Square` — רמה 3
- **נוסף:**
  - קבועים: `MIN_COLUMN = 'a'`, `MAX_COLUMN = 'h'`, `MIN_ROW = 1`, `MAX_ROW = 8`, `DEF_COLUMN = 'a'`,
    `DEF_ROW = 1`.
  - שיטות: `getColumn` (`char`), `getRow`, `setColumn`, `setRow`, `validColumn`, `validRow`.
- **משתנה:** הבנאי.
- **צעדי בדיקה לדוגמה:**
  - `Square q1 = new Square('i', 9)` ← `q1.toString() ==> "a1"`.
  - `q1.setColumn('h')` ← `q1.getColumn() ==> 'h'`.
  - `q1.setColumn('E')` ← `q1.getColumn() ==> 'h'`. אות גדולה אינה חוקית.

### `Card` — רמה 3
- **נוסף:**
  - קבועים: `MIN_VALUE = 1`, `MAX_VALUE = 13`, `DEF_VALUE = 1`.
  - קבועים לצורות: `HEARTS = 'H'`, `DIAMONDS = 'D'`, `CLUBS = 'C'`, `SPADES = 'S'`, `DEF_SUIT = HEARTS`.
  - שיטות: `getValue`, `getSuit`, `setValue`, `setSuit`, `validValue`, `validSuit`. `validSuit` בודקת
    עם `||`.
- **משתנה:** הבנאי.
- **צעדי בדיקה לדוגמה:**
  - `Card c1 = new Card(14, 'X')` ← `c1.toString() ==> "1 of H"`.
  - `c1.setValue(12)` ← `c1.toString() ==> "Q of H"`.
  - `c1.setSuit('s')` ← `c1.getSuit() ==> 'H'`.

## לא לשכוח בשלב ב'
- המשפט הקבוע לשאלת סיפור הגיע לכלי בשלב השני. לא להוסיף משפט משלנו (`STORY_HE` של 4.1).
- להעתיק את הקבצים ל-`writing/prev/` מהענף של 4.1 בעזרת `git show`. ב-main הם כבר נמצאים, ב-`units/unit4/4.1/stories/`.
- לבדוק `forbidden_re`, אם נדרש.
