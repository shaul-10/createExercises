# Chapter 4.12 — Automated tests: the writing exercises (tools/writing4/build.py, the tester questions).
# The student writes, completes or fixes <Class>Tester; the class under test is given.
# Base classes: Money, CalDate, Card, Point from 4.8/stories, Version from 4.6/stories (given/).
# Rental is the story class of 4.11, unchanged (prev/Rental.java).
#
# The test tables were approved by the user (24.12.2026). Verified by verify_tests.py.
CHAPTER = dict(
    keyword="autoTests",
    chapter="4.12",
    topic_he="בדיקות אוטומטיות",
    topic_en="Automated Tests",
)


def c(code):
    return f'<code dir="ltr">{code}</code>'


SHOW = {
    "Money": ["Money(int, int)", "Money(Money)", "toString()", "getShekels()", "getAgorot()", "setShekels(int)",
              "cheaper(Money)", "moreExpensive(Money)", "difference(Money)"],
    "CalDate": ["CalDate(int, int, int)", "CalDate(CalDate)", "toString()", "getDay()", "getMonth()", "getYear()",
                "setDay(int)", "setMonth(int)", "setYear(int)", "before(CalDate)", "after(CalDate)", "getNext(int)"],
    "Card": ["Card(int, char)", "Card(Card)", "toString()", "getValue()", "getSuit()", "setValue(int)",
             "higher(Card)"],
    "Point": ["Point(int, int)", "Point(Point)", "toString()", "getX()", "getY()", "setX(int)"],
    "Version": ["Version(int, int, int)", "toString()", "getMajor()", "getMinor()", "getPatch()",
                "isNewerThan(Version)", "isOlderThan(Version)"],
}

HEAD = ["מה בודקים", "הפעולה", "התוצאה הצפויה"]

EX = [
    # ── large ──
    dict(
        cls="Voucher", level=2, given=["Money", "CalDate"],
        given_show={"Money": SHOW["Money"], "CalDate": SHOW["CalDate"]},
        title_he="שובר מתנה", title_en="Gift Voucher",
        represents_he="שובר מתנה לחנות", represents_en="a gift voucher for a shop",
        desc_he=f"לשובר יש שם חנות, סכום (אובייקט מהמחלקה {c('Money')}) ותאריך תפוגה (אובייקט מהמחלקה {c('CalDate')}). "
                f"סכום שהשקלים בו פחות מ-{c('MIN_SHEKELS')} (10) מוחלף בסכום {c('DEF_SHEKELS')} (100). "
                f"השובר תקף עד יום התפוגה, כולל אותו יום. {c('use')} משלמת מחיר מהשובר: אם המחיר גדול מהסכום, "
                f"היא מחזירה {c('false')} והסכום לא משתנה, ואחרת הסכום קטן במחיר והיא מחזירה {c('true')}.",
        desc_en="A voucher has the name of a shop, an amount (an object of the class Money) and an expiry date (an object "
                "of the class CalDate). An amount with fewer shekels than MIN_SHEKELS (10) is replaced by DEF_SHEKELS "
                "(100). The voucher is valid until the expiry day, including that day. use pays a price from the "
                "voucher: if the price is larger than the amount, it returns false and the amount does not change; "
                "otherwise the amount is smaller by the price, and it returns true.",
        reqs_he=[f"המחלקה {c('Voucher')} נתונה ותקינה. כתבו את המחלקה {c('VoucherTester')}: תוכנית בדיקות שבודקת "
                 "את כל השורות בטבלת הבדיקות, לפי הסדר, בדיקה אחת לכל שורה.",
                 f"כתבו שלוש העמסות של {c('assertEquals')} — ל-{c('int')}, ל-{c('boolean')} ול-{c('String')}. "
                 f"כל אחת מדפיסה שורה אחת בפורמט {c('msg : exp=..., act=... - pass')}, ואם הערך הצפוי והערך "
                 f"שהתקבל שונים, השורה מסתיימת ב-{c('Error')} במקום ב-{c('pass')}."],
        reqs_en=["The class Voucher is given and correct. Write the class VoucherTester: a test program that checks "
                 "every row of the test table, in order, one test for each row.",
                 "Write three overloads of assertEquals, for int, boolean and String. Each one prints one line: "
                 "msg : exp=..., act=... - pass, and if the expected and the actual values are different, the line "
                 "ends with Error in place of pass."],
        tester="write", writes=["main", "assertEquals"],
        bugs=[
            dict(name="boundary > instead of >=", member="validAmount(Money)",
                 old="amount.getShekels() >= MIN_SHEKELS", new="amount.getShekels() > MIN_SHEKELS"),
            dict(name="constructor keeps amount", old="_amount = new Money(amount);", new="_amount = amount;"),
            dict(name="constructor keeps expiry", member="Voucher(String, Money, CalDate)",
                 old="_expiry = new CalDate(expiry);", new="_expiry = expiry;"),
            dict(name="getAmount returns the field", member="getAmount()",
                 old="return new Money(_amount);", new="return _amount;"),
            dict(name="getExpiry returns the field", member="getExpiry()",
                 old="return new CalDate(_expiry);", new="return _expiry;"),
            dict(name="setExpiry keeps the object", member="setExpiry(CalDate)",
                 old="_expiry = new CalDate(expiry);", new="_expiry = expiry;"),
            dict(name="isValidOn without the expiry day", member="isValidOn(CalDate)",
                 old="return !day.after(_expiry);", new="return day.before(_expiry);"),
            dict(name="isValidOn reversed", member="isValidOn(CalDate)",
                 old="return !day.after(_expiry);", new="return !day.before(_expiry);"),
            dict(name="use pays without enough money", member="use(Money)",
                 old="if (price.moreExpensive(_amount)) {\n            return false;\n        }\n        ", new=""),
            dict(name="use refuses an equal price", member="use(Money)",
                 old="if (price.moreExpensive(_amount)) {", new="if (!price.cheaper(_amount)) {"),
            dict(name="use does not change the amount", member="use(Money)",
                 old="_amount = new Money(left / Money.AGOROT_PER_SHEKEL, left % Money.AGOROT_PER_SHEKEL);", new=""),
            dict(name="default 0 instead of DEF_SHEKELS", old="new Money(DEF_SHEKELS, 0)", new="new Money(0, 0)"),
        ],
        student_bug="isValidOn without the expiry day",
        table=dict(head=HEAD, rows=[
            ["בנאי", c('new Voucher("Books4U", new Money(150, 0), new CalDate(30, 12, 2027))'),
             f"{c('toString')}: {c('Books4U: 150.00 until 30/12/2027')}"],
            [f"סכום בגבול {c('MIN_SHEKELS')}", f"סכום {c('10.00')}", f"הסכום {c('10.00')}"],
            ["סכום מתחת לגבול", f"סכום {c('9.99')}", f"הסכום {c('100.00')} ({c('DEF_SHEKELS')})"],
            [f"{c('aliasing')} בבנאי — הסכום", f"יוצרים עם {c('m')} ({c('80.50')}), ואז {c('m.setShekels(5)')}",
             f"הסכום נשאר {c('80.50')}"],
            [f"{c('aliasing')} בבנאי — התאריך", f"יוצרים עם {c('d')} ({c('15/06/2027')}), ואז {c('d.setDay(20)')}",
             f"התאריך נשאר {c('15/06/2027')}"],
            [f"{c('aliasing')} ב-{c('getAmount')}", f"משנים את מה שהוחזר: {c('setShekels(1)')}", "השקלים בשובר נשארים 80"],
            [f"{c('aliasing')} ב-{c('getExpiry')}", f"משנים את מה שהוחזר: {c('setMonth(9)')}", "החודש בשובר נשאר 6"],
            [c("setExpiry"), f"{c('setExpiry')} עם {c('01/08/2027')}", f"התאריך {c('01/08/2027')}"],
            [f"{c('aliasing')} ב-{c('setExpiry')}", f"משנים את התאריך שנשלח: {c('setDay(25)')}", "היום בשובר נשאר 1"],
            [f"{c('isValidOn')} — יום לפני התפוגה", f"{c('29/12/2027')}, בשובר של בדיקה 1", c("true")],
            [f"{c('isValidOn')} — יום התפוגה", c("30/12/2027"), c("true")],
            [f"{c('isValidOn')} — יום אחרי", c("01/01/2028"), c("false")],
            [f"{c('use')} — מחיר קטן מהסכום", f"שובר של {c('50.00')}, מחיר {c('20.30')}", c("true")],
            ["הסכום אחרי התשלום", "", c("29.70")],
            [f"{c('use')} — מחיר גדול מהסכום", f"מחיר {c('30.00')}", c("false")],
            ["הסכום לא השתנה", "", c("29.70")],
            [f"{c('use')} — מחיר שווה לסכום", f"מחיר {c('29.70')}", c("true")],
            ["הסכום אחרי התשלום", "", c("0.00")],
            ["השובר הראשון לא השתנה", f"{c('toString')} של השובר מבדיקה 1", c("Books4U: 150.00 until 30/12/2027")],
        ]),
        shown=[1, 2, 3, 4],
    ),
    dict(
        cls="Duel", level=3, given=["Card"],
        given_show={"Card": SHOW["Card"]},
        title_he="דו-קרב קלפים", title_en="Card Duel",
        represents_he="דו-קרב בין שני קלפים", represents_en="a duel between two cards",
        desc_he=f"בדו-קרב יש שני קלפים (אובייקטים מהמחלקה {c('Card')}): הקלף שלי והקלף שלו. הדו-קרב שומר עותקים של "
                f"הקלפים, ושיטות האחזור מחזירות עותקים. {c('winner')} מחזירה עותק של הקלף הגבוה, לפי השיטה "
                f"{c('higher')} של {c('Card')}: הערך הגבוה מנצח, וכשהערכים שווים מחליטה הסדרה, לפי הסדר "
                f"{c('C &lt; D &lt; H &lt; S')}. כששני הקלפים זהים — אותו ערך ואותה סדרה — "
                f"{c('winner')} מחזירה עותק של הקלף שלי. {c('swap')} מחזירה דו-קרב חדש "
                "שבו הקלפים מתחלפים, והדו-קרב המקורי לא משתנה.",
        desc_en="A duel has two cards (objects of the class Card): my card and their card. The duel keeps copies of the "
                "cards, and the getters return copies. winner returns a copy of the higher card, by the method higher "
                "of Card: the higher value wins, and when the values are equal the suit decides, in the order "
                "C < D < H < S. When the two cards are the same (the same value and the same suit), winner returns a "
                "copy of my card. swap returns a new duel in which the two "
                "cards change places, and the original duel does not change.",
        reqs_he=[f"במחלקה {c('Duel')} שנתונה יש באג. כתבו את המחלקה {c('DuelTester')}: תכננו את הבדיקות לפי הנושאים "
                 f"ברשימה, וכתבו אותן ואת ההעמסות של {c('assertEquals')} שאתם צריכים.",
                 f"הריצו: לפחות שורה אחת צריכה להסתיים ב-{c('Error')}. מצאו את הבאג ותקנו את {c('Duel')}. "
                 f"אחרי התיקון כל השורות מסתיימות ב-{c('pass')}."],
        reqs_en=["The given class Duel has a bug. Write the class DuelTester: plan the tests by the topics in the list, "
                 "and write them and the overloads of assertEquals that you need.",
                 "Run: at least one line must end with Error. Find the bug and fix Duel. After the fix every line "
                 "ends with pass."],
        tester="write", writes=["main", "assertEquals"], changed=["winner()"],
        bugs=[
            dict(name="winner returns my card itself", member="winner()",
                 old="return new Card(_mine);", new="return _mine;"),
            dict(name="winner returns their card itself", member="winner()",
                 old="return new Card(_theirs);", new="return _theirs;"),
            dict(name="getMine returns the field", member="getMine()",
                 old="return new Card(_mine);", new="return _mine;"),
            dict(name="getTheirs returns the field", member="getTheirs()",
                 old="return new Card(_theirs);", new="return _theirs;"),
            dict(name="constructor keeps mine", old="_mine = new Card(mine);", new="_mine = mine;"),
            dict(name="constructor keeps theirs", old="_theirs = new Card(theirs);", new="_theirs = theirs;"),
            dict(name="winner by value only", member="winner()",
                 old="if (_theirs.higher(_mine)) {", new="if (_theirs.getValue() > _mine.getValue()) {"),
            dict(name="swap keeps the order", member="swap()",
                 old="return new Duel(_theirs, _mine);", new="return new Duel(_mine, _theirs);"),
            dict(name="swap changes this duel", member="swap()",
                 old="return new Duel(_theirs, _mine);",
                 new="Card c = _mine;\n        _mine = _theirs;\n        _theirs = c;\n        return this;"),
        ],
        topics_he=[
            "הבנאי: כל קלף לחוד, עם ערכים שונים.",
            f"{c('aliasing')} בבנאי, וב-{c('getMine')} וב-{c('getTheirs')} — כל אחד לחוד.",
            f"{c('winner')}: כשהקלף שלי גבוה, כשהקלף שלו גבוה, וכשהערכים שווים.",
            f"{c('aliasing')} של הקלף ש-{c('winner')} מחזירה — כשהקלף שלי מנצח וכשהקלף שלו מנצח.",
            f"{c('swap')}: הדו-קרב החדש, והדו-קרב המקורי לא השתנה.",
        ],
        shown=[1, 2, 3],
    ),
    # ── focused ──
    dict(
        cls="Kite", level=1, given=["Point"],
        given_show={"Point": SHOW["Point"]},
        title_he="עפיפון", title_en="Kite",
        represents_he="עפיפון בשמיים", represents_en="a kite in the sky",
        desc_he=f"לעפיפון יש צבע, מקום (אובייקט מהמחלקה {c('Point')}) וגובה בין {c('MIN_HEIGHT')} (10) ל-"
                f"{c('MAX_HEIGHT')} (200). גובה לא חוקי בבנאי מוחלף ב-{c('DEF_HEIGHT')} (50), ו-{c('setHeight')} "
                "מתעלמת ממנו.",
        desc_en="A kite has a color, a place (an object of the class Point) and a height from MIN_HEIGHT (10) to "
                "MAX_HEIGHT (200). An invalid height in the constructor is replaced by DEF_HEIGHT (50), and setHeight "
                "ignores it.",
        reqs_he=[f"המחלקה {c('Kite')} נתונה ותקינה, וב-{c('KiteTester')} כל הבדיקות כבר כתובות ב-{c('main')}.",
                 f"השלימו את שלוש ההעמסות של {c('assertEquals')} — ל-{c('int')}, ל-{c('boolean')} ול-{c('String')}. "
                 f"כל אחת מדפיסה שורה אחת בפורמט {c('msg : exp=..., act=... - pass')}, ואם הערך הצפוי והערך "
                 f"שהתקבל שונים, השורה מסתיימת ב-{c('Error')} במקום ב-{c('pass')}. השוו מחרוזות ב-{c('equals')}: אחת הבדיקות "
                 "משווה לצבע שנבנה בזמן ריצה."],
        reqs_en=["The class Kite is given and correct, and in KiteTester all the tests are already written in main.",
                 "Complete the three overloads of assertEquals, for int, boolean and String. Each one prints one line: "
                 "msg : exp=..., act=... - pass, and if the expected and the actual values are different, the line "
                 "ends with Error in place of pass. Compare String values with equals: one of the tests compares a color that "
                 "is built while the program runs."],
        tester="complete", writes=["assertEquals"],
        tested=["getColor()", "getPlace()", "getHeight()", "setHeight(int)", "isHigherThan(Kite)", "toString()"],
        bugs=[
            dict(name="setHeight without the upper limit", member="setHeight(int)",
                 old="height >= MIN_HEIGHT && height <= MAX_HEIGHT", new="height >= MIN_HEIGHT"),
            dict(name="isHigherThan with >=", old="return _height > other._height;",
                 new="return _height >= other._height;"),
            dict(name="getPlace returns the field", old="return new Point(_place);", new="return _place;"),
            dict(name="default height MIN_HEIGHT", old="_height = DEF_HEIGHT;", new="_height = MIN_HEIGHT;"),
            dict(name="toString shows DEF_HEIGHT", old='", height " + _height', new='", height " + DEF_HEIGHT'),
        ],
        student_bug="setHeight without the upper limit",
        shown=[1, 2, 3],
    ),
    dict(
        cls="Locker", level=1, given=["Point"],
        given_show={"Point": SHOW["Point"]},
        title_he="תא אחסון", title_en="Locker",
        represents_he="תא אחסון בקיר של תאים", represents_en="a locker in a wall of lockers",
        desc_he=f"לתא יש מספר בין {c('MIN_NUMBER')} (1) ל-{c('MAX_NUMBER')} (200), מקום בקיר (אובייקט מהמחלקה "
                f"{c('Point')}) וקוד בין {c('MIN_CODE')} (1000) ל-{c('MAX_CODE')} (9999). בבנאי, מספר לא חוקי מוחלף "
                f"ב-{c('DEF_NUMBER')} (100) וקוד לא חוקי ב-{c('DEF_CODE')} (1234). {c('setCode')} מתעלמת מקוד לא חוקי.",
        desc_en="A locker has a number from MIN_NUMBER (1) to MAX_NUMBER (200), a place in the wall (an object of the "
                "class Point) and a code from MIN_CODE (1000) to MAX_CODE (9999). In the constructor, an invalid "
                "number is replaced by DEF_NUMBER (100) and an invalid code by DEF_CODE (1234). setCode ignores an "
                "invalid code.",
        reqs_he=[f"המחלקה {c('Locker')} נתונה ותקינה, ו-{c('assertEquals')} ב-{c('LockerTester')} מוכנה.",
                 f"כתבו ב-{c('main')} בדיקה לכל שורה בטבלת הבדיקות, לפי הסדר. שתי הבדיקות הראשונות כבר כתובות. "
                 "בכל גבול בודקים את הגבול עצמו ואת הערך הצמוד לו מבחוץ, וכל תכונה בודקים לחוד."],
        reqs_en=["The class Locker is given and correct, and assertEquals in LockerTester is ready.",
                 "In main, write a test for every row of the test table, in order. The first two tests are already "
                 "written. At every limit test the limit itself and the value just outside it, and test each "
                 "attribute on its own."],
        tester="complete", writes=["main"],
        tested=["Locker(int, int, int, int)", "setCode(int)"],
        bugs=[
            dict(name="number: > instead of >= at MIN_NUMBER", old="number >= MIN_NUMBER", new="number > MIN_NUMBER",
                 caught_by="test #1"),
            dict(name="number: < instead of <= at MAX_NUMBER", old="number <= MAX_NUMBER", new="number < MAX_NUMBER",
                 caught_by="test #2"),
            dict(name="code: > instead of >= at MIN_CODE", old="code >= MIN_CODE", new="code > MIN_CODE",
                 caught_by="test #8"),
            dict(name="code: < instead of <= at MAX_CODE", old="code <= MAX_CODE", new="code < MAX_CODE",
                 caught_by="test #9"),
            dict(name="number gets DEF_CODE", old="_number = DEF_NUMBER;", new="_number = DEF_CODE;"),
            dict(name="setCode without the check", member="setCode(int)",
                 old="if (validCode(code)) {\n            _code = code;\n        }", new="_code = code;"),
            dict(name="constructor ignores the code check", member="Locker(int, int, int, int)",
                 old="if (validCode(code)) {\n            _code = code;\n        } else {\n            _code = DEF_CODE;\n        }",
                 new="_code = code;"),
        ],
        student_bug="code: < instead of <= at MAX_CODE",
        table=dict(head=["הבנאי / הפעולה", "מה בודקים", "התוצאה הצפויה"], rows=[
            [c("new Locker(1, 3, 1, 5000)"), f"המספר — {c('MIN_NUMBER')}", "1"],
            [c("new Locker(200, 3, 1, 5000)"), f"המספר — {c('MAX_NUMBER')}", "200"],
            [c("new Locker(150, 3, 1, 5000)"), "המספר — בתוך הטווח", "150"],
            [c("new Locker(0, 3, 1, 5000)"), "המספר — צמוד מתחת לטווח", f"100 ({c('DEF_NUMBER')})"],
            ["אותו תא", "הקוד לא הושפע מהמספר", "5000"],
            [c("new Locker(201, 3, 1, 5000)"), "המספר — צמוד מעל לטווח", "100"],
            [c("new Locker(-50, 3, 1, 5000)"), "המספר — רחוק מהטווח", "100"],
            [c("new Locker(15, 3, 1, 1000)"), f"הקוד — {c('MIN_CODE')}", "1000"],
            [c("new Locker(15, 3, 1, 9999)"), f"הקוד — {c('MAX_CODE')}", "9999"],
            [c("new Locker(15, 3, 1, 999)"), "הקוד — צמוד מתחת לטווח", f"1234 ({c('DEF_CODE')})"],
            ["אותו תא", "המספר לא הושפע מהקוד", "15"],
            [c("new Locker(15, 3, 1, 10000)"), "הקוד — צמוד מעל לטווח", "1234"],
            [f"{c('setCode(1000)')}, על התא מבדיקה 1", "הקוד", "1000"],
            [c("setCode(9999)"), "הקוד", "9999"],
            [c("setCode(999)"), "הקוד לא השתנה", "9999"],
            [c("setCode(10000)"), "הקוד לא השתנה", "9999"],
        ]),
        shown=[1, 2, 3, 4],
    ),
    dict(
        cls="Rental", story="Rental", level=2, given=["CalDate"],
        given_show={"CalDate": SHOW["CalDate"], "Rental": ["Rental(String, CalDate, int)", "toString()", "getStart()",
                                                         "setStart(CalDate)", "getReturnDate()"]},
        title_he="השכרת ציוד — בדיקות", title_en="Rental: Aliasing Tests",
        represents_he="השכרה של פריט לכמה ימים", represents_en="a rental of an item for a number of days",
        desc_he=f"המחלקה {c('Rental')} מהפרק הקודם: לכל השכרה יש שם פריט, תאריך התחלה (אובייקט מהמחלקה {c('CalDate')}) "
                f"ומספר ימים. הבנאי שמקבל תאריך, {c('getStart')} ו-{c('setStart')} עובדים עם עותקים של התאריך, "
                f"ו-{c('getReturnDate')} מחזירה את תאריך ההחזרה.",
        desc_en="The class Rental from the previous chapter: a rental has the name of an item, a start date (an object "
                "of the class CalDate) and a number of days. The constructor that receives a date, getStart and "
                "setStart work with copies of the date, and getReturnDate returns the return date.",
        reqs_he=[f"המחלקה {c('Rental')} נתונה ותקינה, וההעמסות של {c('assertEquals')} ב-{c('RentalTester')} מוכנות.",
                 f"בודקים רק את הרכיבים האלה: הבנאי {c('Rental(String, CalDate, int)')}, {c('getStart')}, "
                 f"{c('setStart')} ו-{c('getReturnDate')}. כתבו ב-{c('main')} בדיקה לכל שורה בטבלת הבדיקות, לפי "
                 "הסדר. הבדיקה הראשונה כבר כתובה.",
                 f"בבדיקת {c('aliasing')} משנים את האובייקט מבחוץ, ובודקים שהתאריך בהשכרה לא השתנה."],
        reqs_en=["The class Rental is given and correct, and the overloads of assertEquals in RentalTester are ready.",
                 "Test only these members: the constructor Rental(String, CalDate, int), getStart, setStart and "
                 "getReturnDate. In main, write a test for every row of the test table, in order. The first test is "
                 "already written.",
                 "In an aliasing test, change the object from outside, and check that the date in the rental did "
                 "not change."],
        tester="complete", writes=["main"],
        tested=["Rental(String, CalDate, int)", "getStart()", "setStart(CalDate)", "getReturnDate()"],
        bugs=[
            dict(name="constructor keeps the date", member="Rental(String, CalDate, int)",
                 old="_start = new CalDate(start);", new="_start = start;", caught_by="test #2"),
            dict(name="getStart returns the field", member="getStart()",
                 old="return new CalDate(_start);", new="return _start;", caught_by="test #3"),
            dict(name="setStart keeps the date", member="setStart(CalDate)",
                 old="_start = new CalDate(start);", new="_start = start;", caught_by="test #5"),
        ],
        student_bug="getStart returns the field",
        table=dict(head=HEAD, rows=[
            ["הבנאי שמקבל תאריך", f"{c('d')} = {c('10/03/2027')}, {c('new Rental(\"Bike\", d, 5)')}",
             f"{c('toString')}: {c('Bike from 10/03/2027 for 5 days')}"],
            [f"{c('aliasing')} בבנאי", c("d.setDay(20)"), f"תאריך ההתחלה נשאר {c('10/03/2027')}"],
            [f"{c('aliasing')} ב-{c('getStart')}", f"{c('s = r1.getStart()')}, ואז {c('s.setMonth(7)')}",
             "החודש בהשכרה נשאר 3"],
            [c("setStart"), f"{c('setStart')} עם {c('nd')} = {c('01/04/2027')}", f"תאריך ההתחלה {c('01/04/2027')}"],
            [f"{c('aliasing')} ב-{c('setStart')}", c("nd.setYear(2030)"), "השנה בהשכרה נשארה 2027"],
            ["תאריך ההחזרה", c("getReturnDate()"), c("06/04/2027")],
        ]),
        shown=[1, 2, 3],
    ),
    dict(
        cls="Badge", level=2, given=["Version"],
        given_show={"Version": SHOW["Version"]},
        title_he="תג גרסה", title_en="Version Badge",
        represents_he="תג גרסה של אפליקציה", represents_en="a version badge of an app",
        desc_he=f"לתג יש שם אפליקציה וגרסה (אובייקט מהמחלקה {c('Version')}). {c('equals')} מחזירה {c('true')} "
                f"כשהשמות שווים והגרסאות שוות. {c('newerThan')} מחזירה {c('true')} כשהגרסה של התג הנוכחי חדשה יותר.",
        desc_en="A badge has the name of an app and a version (an object of the class Version). equals returns true "
                "when the names are equal and the versions are equal. newerThan returns true when the version of this "
                "badge is newer.",
        reqs_he=[f"המחלקה {c('Badge')} נתונה ותקינה, ו-{c('assertEquals')} ב-{c('BadgeTester')} מוכנה. "
                 f"בתחילת {c('main')} כבר נבנו שני תגים זהים, {c('b1')} ו-{c('b2')}. השם של {c('b2')} נבנה בזמן ריצה.",
                 f"כתבו בדיקה לכל שורה בטבלת הבדיקות, לפי הסדר: שתי השיטות, תוצאה {c('true')} ותוצאה {c('false')}, "
                 "הבדל בכל תכונה לחוד, ושני הכיוונים של היחס."],
        reqs_en=["The class Badge is given and correct, and assertEquals in BadgeTester is ready. At the start of main "
                 "two equal badges are already built, b1 and b2. The name of b2 is built while the program runs.",
                 "Write a test for every row of the test table, in order: both methods, a true result and a false "
                 "result, a difference in each attribute on its own, and both directions of the relation."],
        tester="complete", writes=["main"],
        tested=["equals(Badge)", "newerThan(Badge)"],
        bugs=[
            dict(name="app compared with ==", old="_app.equals(other._app)", new="_app == other._app"),
            dict(name="equals ignores the app", member="equals(Badge)",
                 old="_app.equals(other._app) && _version.equals(other._version)",
                 new="_version.equals(other._version)"),
            dict(name="equals ignores the version", member="equals(Badge)",
                 old="_app.equals(other._app) && _version.equals(other._version)", new="_app.equals(other._app)"),
            dict(name="equals compares the major part only", old="_version.equals(other._version)",
                 new="_version.getMajor() == other._version.getMajor()"),
            dict(name="newerThan true for an equal version", old="return _version.isNewerThan(other._version);",
                 new="return !_version.isOlderThan(other._version);"),
            dict(name="newerThan reversed", old="return _version.isNewerThan(other._version);",
                 new="return _version.isOlderThan(other._version);"),
            dict(name="newerThan by the major part only", old="return _version.isNewerThan(other._version);",
                 new="return _version.getMajor() > other._version.getMajor();"),
        ],
        student_bug="app compared with ==",
        table=dict(head=HEAD, rows=[
            ["שני תגים זהים", f"{c('b1.equals(b2)')} — {c('b2')} זהה, והשם שלו נבנה בזמן ריצה", c("true")],
            ["שם אחר", c('b1.equals(new Badge("Maps", 2, 4, 1))'), c("false")],
            [f"{c('major')} אחר", c('b1.equals(new Badge("Notes", 3, 4, 1))'), c("false")],
            [f"{c('minor')} אחר", c('b1.equals(new Badge("Notes", 2, 5, 1))'), c("false")],
            [f"{c('patch')} אחר", c('b1.equals(new Badge("Notes", 2, 4, 2))'), c("false")],
            [f"{c('newerThan')} — גרסה חדשה יותר", f"{c('b3')} = {c('Notes 2.5.0')}, {c('b3.newerThan(b1)')}",
             c("true")],
            [f"{c('newerThan')} — הכיוון ההפוך", c("b1.newerThan(b3)"), c("false")],
            [f"{c('newerThan')} — גרסאות שוות", c("b1.newerThan(b2)"), c("false")],
            [f"{c('newerThan')} — רק {c('patch')} גדול יותר", f"{c('b4')} = {c('Notes 2.4.2')}, {c('b4.newerThan(b1)')}",
             c("true")],
        ]),
        shown=[1, 2, 3],
    ),
    dict(
        cls="Tent", level=2, given=["Point"],
        given_show={"Point": SHOW["Point"]},
        title_he="אוהל — תיקון תוכנית בדיקות", title_en="Tent: Fix the Tests",
        represents_he="אוהל במחנה", represents_en="a tent in a camp",
        desc_he=f"לאוהל יש מקום (אובייקט מהמחלקה {c('Point')}) ומספר מיטות בין {c('MIN_BEDS')} (1) ל-{c('MAX_BEDS')} "
                f"(8). מספר מיטות לא חוקי מוחלף ב-{c('DEF_BEDS')} (2). {c('moveTo')} מחזירה אוהל חדש במקום אחר, "
                "עם אותו מספר מיטות, והאוהל המקורי לא משתנה.",
        desc_en="A tent has a place (an object of the class Point) and a number of beds from MIN_BEDS (1) to MAX_BEDS "
                "(8). An invalid number of beds is replaced by DEF_BEDS (2). moveTo returns a new tent at another "
                "place, with the same number of beds, and the original tent does not change.",
        reqs_he=[f"המחלקה {c('Tent')} נתונה ותקינה, והטעויות הן בתוכנית הבדיקות {c('TentTester')}: הריצו, ומצאו למה "
                 f"יש שורות שמסתיימות ב-{c('Error')} על מחלקה תקינה.",
                 "תקנו את תוכנית הבדיקות, בלי להוסיף בדיקות ובלי למחוק. שימו לב: גם אחרי שכל השורות מסתיימות ב-"
                 f"{c('pass')}, ייתכן שבדיקה לא בודקת את מה שכתוב בהודעה שלה. קראו כל בדיקה."],
        reqs_en=["The class Tent is given and correct, and the mistakes are in the test program TentTester: run it, "
                 "and find why there are lines that end with Error on a correct class.",
                 "Fix the test program, without adding or removing tests. Note: even after every line ends with "
                 "pass, a test may not check what its message says. Read every test."],
        tester="fix", writes=["main", "assertEquals(String, String, String)"],
        tested=["moveTo(int, int)"],
        bugs=[
            dict(name="moveTo changes this tent", member="moveTo(int, int)",
                 old="return new Tent(x, y, _beds);", new="_place = new Point(x, y);\n        return this;"),
            dict(name="moveTo keeps y", old="return new Tent(x, y, _beds);",
                 new="return new Tent(x, _place.getY(), _beds);"),
            dict(name="beds without the check", member="Tent(int, int, int)",
                 old="if (beds >= MIN_BEDS && beds <= MAX_BEDS) {\n            _beds = beds;\n        } else {\n            _beds = DEF_BEDS;\n        }",
                 new="_beds = beds;"),
            dict(name="constructor swaps x and y", old="_place = new Point(x, y);\n        if",
                 new="_place = new Point(y, x);\n        if"),
        ],
        student_bug="moveTo changes this tent",
        shown=[1, 3],
    ),
]
