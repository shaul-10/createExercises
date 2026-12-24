# שאלה — `Voucher`: תוכנית בדיקות לפי טבלה (רמה 2)

טיוטת הנוסח לדף. נבנה ידנית, עד שהכלי יתמוך בתוכנית בדיקות שהתלמיד כותב. כל הערכים אומתו ב-Java
(`verify_voucher.py`: ‏ALL OK).

## הנוסח

המחלקה `Voucher` מייצגת שובר מתנה של חנות.

לשובר יש שם חנות, סכום (`Money`) ותאריך תפוגה (`CalDate`). אפשר לשלם בשובר עד תאריך התפוגה, כולל
היום עצמו. שובר חדש עם סכום של פחות מ- `MIN_SHEKELS` שקלים מקבל `DEF_SHEKELS` שקלים. השובר שומר
עותקים של הסכום ושל התאריך, ומחזיר עותקים.

המחלקות `Voucher`, `Money` ו-`CalDate` נתונות, ואין לשנות אותן. כתבו את תוכנית הבדיקות `VoucherTester`:

1. השלימו את שלוש השיטות `assertEquals` — ל-`int`, ל-`boolean` ול-`String`. כל אחת מדפיסה שורה אחת:
   `msg : exp=..., act=... - pass`, ובמקום `- pass` את `- Error` כשהערך הצפוי והערך בפועל שונים.
   מחרוזות משווים ב-`equals`.
2. ב-`main` כתבו בדיקה לכל שורה בטבלת הבדיקות.

**טבלת הבדיקות:**

| # | מה בודקים | הפעולה | התוצאה הצפויה |
|---|---|---|---|
| 1 | בנאי | `new Voucher("Books4U", new Money(150, 0), new CalDate(30, 12, 2027))` | `toString`: `Books4U: 150.00 until 30/12/2027` |
| 2 | סכום בגבול `MIN_SHEKELS` | סכום `10.00` | הסכום `10.00` |
| 3 | סכום מתחת לגבול | סכום `9.99` | הסכום `100.00` (`DEF_SHEKELS`) |
| 4 | aliasing בבנאי — הסכום | יוצרים עם `m` ‏(`80.50`), ואז `m.setShekels(5)` | הסכום נשאר `80.50` |
| 5 | aliasing בבנאי — התאריך | יוצרים עם `d` ‏(`15/06/2027`), ואז `d.setDay(20)` | התאריך נשאר `15/06/2027` |
| 6 | aliasing ב-`getAmount` | משנים את מה שהוחזר: `setShekels(1)` | השקלים בשובר נשארים 80 |
| 7 | aliasing ב-`getExpiry` | משנים את מה שהוחזר: `setMonth(9)` | החודש בשובר נשאר 6 |
| 8 | `setExpiry` | `setExpiry` עם `01/08/2027` | התאריך `01/08/2027` |
| 9 | aliasing ב-`setExpiry` | משנים את התאריך שנשלח: `setDay(25)` | היום בשובר נשאר 1 |
| 10 | `isValidOn` — יום לפני התפוגה | `29/12/2027`, בשובר של בדיקה 1 | `true` |
| 11 | `isValidOn` — יום התפוגה | `30/12/2027` | `true` |
| 12 | `isValidOn` — יום אחרי | `01/01/2028` | `false` |
| 13 | `use` — מחיר קטן מהסכום | שובר של `50.00`, מחיר `20.30` | `true` |
| 14 | הסכום אחרי התשלום | | `29.70` |
| 15 | `use` — מחיר גדול מהסכום | מחיר `30.00` | `false` |
| 16 | הסכום לא השתנה | | `29.70` |
| 17 | `use` — מחיר שווה לסכום | מחיר `29.70` | `true` |
| 18 | הסכום אחרי התשלום | | `0.00` |
| 19 | השובר הראשון לא השתנה | `toString` של השובר מבדיקה 1 | `Books4U: 150.00 until 30/12/2027` |

הערה ללוח השנה: ב-`CalDate` יש בכל חודש 30 ימים, ולכן היום שאחרי `30/12/2027` הוא `01/01/2028`.

**בדקו את עצמכם:**
- עם `Voucher.java` הנתון — כל השורות מסתיימות ב-`- pass`.
- בתיקייה `bug` יש `Voucher.java` אחר, עם באג. החליפו בו את הקובץ הנתון והריצו שוב: לפחות שורה אחת צריכה
  להסתיים ב-`- Error`.

**הממשק:**
```
public Voucher(String shop, Money amount, CalDate expiry)
public String getShop()
public Money getAmount()
public CalDate getExpiry()
public void setExpiry(CalDate expiry)
public boolean isValidOn(CalDate day)
public boolean use(Money price)
public String toString()
```

**דוגמת ריצה (הבדיקות הראשונות):**
```
test #1 toString : exp=Books4U: 150.00 until 30/12/2027, act=Books4U: 150.00 until 30/12/2027 - pass
test #2 amount MIN_SHEKELS : exp=10.00, act=10.00 - pass
test #3 amount below MIN_SHEKELS : exp=100.00, act=100.00 - pass
```

## הקבצים

| קובץ | מה | התלמיד מקבל |
|---|---|---|
| `src/Voucher/Voucher.java` | המחלקה התקינה, עם JavaDoc | כן |
| `src/Voucher/bug/Voucher.java` | אותה מחלקה עם באג: `isValidOn` לא כוללת את יום התפוגה (נכתב מ-`verify_voucher.py`) | כן, בתיקייה `bug` |
| `given/Money.java`, `given/CalDate.java` | מחלקות הבסיס מ-`4.8/stories`, עם בנאי העתקה | כן |
| `src/Voucher/start/VoucherTester.java` | השלד: תיאור התרגיל, `main` ריקה, `assertEquals` עם גוף ריק | כן |
| `src/Voucher/VoucherTester.java` | פתרון העזר | לא |
| `verify_voucher.py` | האימות | לא |

## האימות (`verify_voucher.py`)

- פתרון העזר על המחלקה התקינה: 19 שורות, כולן `- pass`.
- השלד מתקמפל ולא מדפיס כלום.
- 12 גרסאות עם באג — כולן נתפסו (לפחות שורת `Error` אחת בכל אחת): גבול `>`, שלושת מקומות ה-aliasing של הבנאי
  וה-getters, `setExpiry` ששומרת את האובייקט, `isValidOn` בלי יום התפוגה או הפוכה, `use` שמשלמת בלי מספיק כסף,
  שמסרבת למחיר שווה או שלא מורידה את הסכום, וברירת מחדל 0.
- `assertEquals` שמשווה מחרוזות ב- `==` נותנת `Error` על המחלקה התקינה (10 שורות).
