# לקחים — שאלות כתיבה, פרק 3.3 (useObject)

**03.11.2026 · קובץ: `claude/useObject_3.3_codeQ_heb.xml` · 13 תרגילים (4 בסיסי, 6 ביניים, 3 מתקדם)**

## מה נבנה

| # | מחלקה | רמה | צורה | שיטות | בדיקת Random |
|---|---|---|---|---|---|
| 1 | `UseObject01_Longer` | בסיסי | א׳ | `String longer(String a, String b)` | — |
| 2 | `UseObject02_SameEnds` | בסיסי | א׳ | `boolean sameEnds(String word)` | — |
| 3 | `UseObject03_Lotto` | בסיסי | א׳ | `int lottoNumber()` | טווח, 5 זימונים |
| 4 | `UseObject04_FormatDate` | בסיסי | א׳ | `String formatDate(String date)` | — |
| 5 | `UseObject05_Capitalize` | ביניים | א׳ | `String capitalize(String word)` + API `toUpperCase`, `toLowerCase` | — |
| 6 | `UseObject06_SplitWord` | ביניים | א׳ | `String splitWord(String word)` | — |
| 7 | `UseObject07_Extension` | ביניים | א׳ | `String extension(String fileName)` + API `lastIndexOf` | — |
| 8 | `UseObject08_MaskPhone` | ביניים | א׳ | `String maskPhone(String phone)` | — |
| 9 | `UseObject09_RandomPin` | ביניים | א׳ | `String randomPin()` | תכונה: 4 ספרות, 5 זימונים |
| 10 | `UseObject10_Username` | ביניים | ב׳ בחלקים | `String username(String first, String last, int year)` + API `toLowerCase` + `main` | — |
| 11 | `UseObject11_TimeDiff` | מתקדם | א׳ | `private int toMinutes(String time)`, `int minutesBetween(String start, String end)` + API `Integer.parseInt` | — |
| 12 | `UseObject12_RandomPassword` | מתקדם | א׳ | `String randomPassword()` | תכונה לכל מקום, 5 זימונים |
| 13 | `UseObject13_HighCard` | מתקדם | ב׳ בחלקים | `int drawCard()`, `String cardName(int value)` + `main` | חלק א׳: טווח בבדיקת הדוגמאות; חלק ב׳: בדיקה עצמית, 3 ריצות לדוגמה |

פתרונות העזר והפלט האמיתי: `claude/useObject_3.3_codeQ_solutions.md`.

## החלטות המשתמש בשיחה זו

- הטבלה אושרה כפי שהוצעה. המשתמש יקרא את השאלות אחרי הבנייה ויבקש דיוקים.
- שלוש הנקודות הפתוחות הוכרעו בברירת המחדל שלי, והן ממתינות לבדיקת המשתמש:
  - **11:** `Integer.parseInt` עם קטע API (שיטה סטטית של `Integer`), ולא חשבון תווים.
  - **12:** הגרלת אות גדולה נשארת, למרות שנשאלה בשאלה סגורה ברמה 03, כי כאן היא רק חלק מהמשימה.
  - **6:** `splitWord("a") ==> "-a"` נשאר כמקרה קצה, ומוצג גם בדוגמאות.

## לקחים טכניים

- **טסטר של שיטה שמגרילה — הערך נשמר במשתנה.** הטסטר של 3.2 מזמן את השיטה פעמיים: פעם להדפסה
  ופעם להשוואה. בשיטה שמגרילה, הבדיקה הייתה רצה על ערך אחר מזה שהודפס. לכן כל בדיקה כזו כתובה כך:
  ```java
  int num1 = lottoNumber();
  System.out.println("lottoNumber() ==> between 1 and 37    Actual: " + num1
      + "    " + (num1 >= 1 && num1 <= 37 ? "V PASS" : "X FAIL"));
  ```
- **בדיקת תכונה בטסטר — שיטות עזר של הטסטר:** `isPin`, `isPassword`, `isDigit`, אחרי `main`, בתוך אזור
  "Tests - do not change". הן `private static` ונכתבו בלי לולאות, מקום אחרי מקום. `&&` מקוצר מונע
  `charAt` מחוץ למחרוזת כשהאורך שגוי, ולכן השלד (`""`) מקבל `X FAIL` בלי חריגה.
- **אימות Random בלי לשנות את הפתרון — תחליף ל-`Random`:** `fake/Random.java` היא מחלקה בשם `Random`
  שמחזירה ערכים נבחרים מ-`nextInt(n)`, ועוברת על כל הצירופים כמו מונה קילומטרים (גם כשמספר הזימונים
  משתנה מריצה לריצה). הפתרון מקומפל איתה אחרי הסרת `import java.util.Random;` בלבד. כך נבדק שקבוצת
  התוצאות **שווה בדיוק** לקבוצה הצפויה: 37 ערכי לוטו, 10,000 קודים, 67,600 סיסמאות, 13 קלפים, ו-169
  ריצות של `main` בשאלה 13, כל אחת מול בדיקה עצמאית בפייתון. כל ההרצות יחד לוקחות כ-8 שניות.
- **בדיקת מוטציה של הכלי:** שלוש טעויות אופייניות נתפסו: `rnd.nextInt(37)` בלי `+ 1` (מופיע 0, חסר 37),
  `"" + rnd.nextInt(10000)` (קודים בלי אפסים מובילים), ו-`rnd.nextInt('Z' - 'A')` (האות `Z` חסרה).
- **דוגמאות ריצה של תוכנית שמגרילה (שאלה 13):** הריצות שבשאלה נבחרו לפי ערכי `nextInt` (`random_runs`)
  מתוך הריצה על כל הצירופים, כך שיש ניצחון, הפסד ותיקו. בשאלה: "הערכים המוגרלים משתנים מריצה לריצה.
  הנה שלוש ריצות לדוגמה:", וב-JavaDoc: "Example run (the random values change from run to run):".
- **`import java.util.Random;` בשלד** של כל תרגיל שמגריל (3, 9, 12, 13), כמו `Scanner` בתרגיל שקולט.
  `verify.py` בודק שה-import קיים בדיוק כשהפתרון יוצר אובייקט מהמחלקה.
- **צורה ב׳ בחלקים עם דוגמאות `==>` (שאלות 10 ו-13):** בחלק א׳ מוצגות דוגמאות בפורמט של צורה א׳.
  `run_all.py` מייצר מחלקת `Check_` שמריצה אותן מול הפתרון, וכל השורות `V PASS`.
- **בדיקת שיטות מותרות ב-`verify.py`:** כל קריאה `.name(` בפתרון חייבת להיות משיטות הפרק, או שיטה שיש
  לה קטע API בשאלה. כל שיטה מתועדת חייבת להופיע בפתרון.
- **קטע API של שיטה בלי פרמטרים** (`toUpperCase`, `toLowerCase`): במקום `Parameters:` נכתב `Returns:`.
- **פסיקים בין מספרים בטקסט עברי** — נתפס ב-`li` של שאלה 13 ("הערכים 11, 12 ו-13"). פוצל לשורה לכל ערך.
- **שורות קלט מספריות** (`2010`) בבלוק "נתוני הקלט" — מוחרגות מבדיקת האות הלטינית, כמו ב-3.1 וב-3.2.
- **רינדור:** קישור האייקון הוסר מהדף שמצולם בלבד (אין רשת), ולכן מופיע הטקסט החלופי `BlueJ`.
  ה-XML עצמו לא שונה.

## מבנה השאלה בפרק 3.3

כמו ב-3.2, עם השינויים האלה:
- כותרת: `שאלה N – שיטות של אובייקט – [כותרת]`; ב-`<name>`: `QN – object methods – [title]`;
  ב-JavaDoc: `Exercise: Object Methods – [Title Words]`.
- קטע API: אחרי פסקאות התיאור ולפני הדוגמאות — `<strong>מתוך התיעוד:</strong>` ו-`<pre>`. ב-JavaDoc
  תחת `Documentation:`.
- תרגיל עם הגרלה: משפט על כך שהערך משתנה מזימון לזימון ולכן הטסטר בודק רק טווח או תכונה.
  בדוגמאות: `lottoNumber() ==> between 1 and 37`, `randomPin() ==> 4 digits`,
  `randomPassword() ==> upper, lower, digit, digit`.

## כלים — שמורים בפרויקט תחת `claude/tools_codeQ_3.3/`

`exercises.py`, `javagen.py`, `Run.java`, `fake/Random.java`, `run_all.py`, `build.py`, `verify.py`,
`render.py`, `solutions_md.py`. סדר הרצה: `run_all.py` ← `build.py` ← `verify.py` ← `render.py` ← `solutions_md.py`.

## הצעות לשיחת הבקרה

- **הצעה לשיחת הבקרה:** לסעיף 6.2 — בטסטר של שיטה שמגרילה, הערך נשמר קודם במשתנה, ורק אז מודפס
  ונבדק. בלי זה ההדפסה והבדיקה רצות על שני ערכים שונים.
- **הצעה לשיחת הבקרה:** לסעיף 7 של `unit3_shared.md` — תחליף ל-`Random` שעובר על כל הצירופים
  (`claude/tools_codeQ_3.3/fake/Random.java`) מחליף את ההחלפה הידנית של `rnd.nextInt(n)`, ובודק
  גם שכל ערך אפשרי מתקבל, לא רק שהפלטים תקינים.
- **הצעה לשיחת הבקרה:** `import java.util.Random;` בשלד של תרגיל שמגריל — כדאי לנסח בסעיף 3 לצד
  הכלל על `Scanner`.
- **הצעה לשיחת הבקרה:** קטע API של שיטה בלי פרמטרים — `Returns:` במקום `Parameters:`.

> **הערת שיחת הבקרה (10.12.2026):** ארבע ההצעות הוכנסו ל-`CLAUDE_INSTRUCTIONS_writing_exercises_03.md`
> ול-`unit3_shared.md`.
