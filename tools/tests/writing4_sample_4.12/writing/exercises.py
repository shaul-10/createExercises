# Sample chapter 4.12 for the regression test of tools/writing4: the student writes the test program.
# The five kinds: written from the start (Voucher), only assertEquals (Kite), only the tests (Rental, a
# story class), a wrong program to correct (Tent), a given class with a bug (Duel).
# The code is from the hand-built examples of chapter 4.12 (24.12.2026).
CHAPTER = dict(
    keyword="sample",
    chapter="4.12",
    topic_he="בדיקות אוטומטיות",
    topic_en="Automated tests",
)


def c(text):
    return f'<code dir="ltr">{text}</code>'


ASSERT_HE = (f"כל שיטה {c('assertEquals')} מדפיסה שורה אחת: {c('msg : exp=..., act=... - pass')}, "
             f"ובמקום {c('- pass')} את {c('- Error')} כשהערכים שונים. מחרוזות משווים בעזרת {c('equals')}.")
ASSERT_EN = ("Every method assertEquals prints one line: msg : exp=..., act=... - pass, and - Error in place of - pass "
             "when the values are different. Compare String values with equals.")

V1 = "Books4U: 150.00 until 30/12/2027"

EX = [
    dict(
        cls="Voucher", level=2, tester="write", writes=["main", "assertEquals"], given=["Money", "CalDate"],
        given_show={"Money": ["Money(int, int)", "setShekels(int)", "getShekels()", "toString()"],
                    "CalDate": ["CalDate(int, int, int)", "setDay(int)", "setMonth(int)", "getDay()", "getMonth()",
                                "toString()"]},
        title_he="שובר מתנה", title_en="Gift voucher",
        represents_he="שובר מתנה של חנות", represents_en="a gift voucher of a shop",
        desc_he=f"אפשר לשלם בשובר עד תאריך התפוגה, כולל אותו יום. השובר שומר עותקים של הסכום ושל התאריך. "
                f"סכום קטן מ- {c('MIN_SHEKELS')} שקלים מוחלף ב- {c('DEF_SHEKELS')} שקלים.",
        desc_en="A voucher can be used up to its expiry date, including that day. The voucher keeps copies of the amount "
                "and of the date. An amount of less than MIN_SHEKELS shekels is replaced by DEF_SHEKELS shekels.",
        reqs_he=[f"השלימו את שלוש השיטות {c('assertEquals')}. {ASSERT_HE}",
                 f"כתבו ב- {c('main')} בדיקה לכל שורה בטבלת הבדיקות."],
        reqs_en=[f"Complete the three methods assertEquals. {ASSERT_EN}",
                 "In main, write a test for every row of the test table."],
        table=dict(
            head=["מה בודקים", "הפעולה", "התוצאה הצפויה"],
            rows=[
                ["בנאי", c('new Voucher("Books4U", new Money(150, 0), new CalDate(30, 12, 2027))'), c(V1)],
                [f"סכום בגבול {c('MIN_SHEKELS')}", f"סכום {c('10.00')}", c("10.00")],
                ["סכום מתחת לגבול", f"סכום {c('9.99')}", c("100.00")],
                ["הבנאי שומר עותק של הסכום", f"יוצרים שובר עם {c('m')}, ואז {c('m.setShekels(5)')}", c("80.50")],
                ["הבנאי שומר עותק של התאריך", f"יוצרים שובר עם {c('d')}, ואז {c('d.setDay(20)')}", c("15/06/2027")],
                [f"{c('getAmount')} מחזירה עותק", f"משנים את מה שהוחזר: {c('setShekels(1)')}", "השקלים בשובר נשארים 80"],
                [f"{c('getExpiry')} מחזירה עותק", f"משנים את מה שהוחזר: {c('setMonth(9)')}", "החודש בשובר נשאר 6"],
                [c("setExpiry"), f"התאריך {c('01/08/2027')}", c("01/08/2027")],
                [f"{c('setExpiry')} שומרת עותק", f"משנים את התאריך שנשלח: {c('setDay(25)')}", "היום בשובר נשאר 1"],
                [f"{c('isValidOn')}, יום לפני התפוגה", c("29/12/2027"), c("true")],
                [f"{c('isValidOn')}, יום התפוגה", c("30/12/2027"), c("true")],
                [f"{c('isValidOn')}, יום אחרי", c("01/01/2028"), c("false")],
                [f"{c('use')}, מחיר קטן מהסכום", f"שובר של {c('50.00')}, מחיר {c('20.30')}", c("true")],
                ["הסכום אחרי התשלום", "", c("29.70")],
                [f"{c('use')}, מחיר גדול מהסכום", f"מחיר {c('30.00')}", c("false")],
                ["הסכום לא השתנה", "", c("29.70")],
                [f"{c('use')}, מחיר שווה לסכום", f"מחיר {c('29.70')}", c("true")],
                ["הסכום אחרי התשלום", "", c("0.00")],
                ["השובר הראשון לא השתנה", f"{c('toString')} של השובר מבדיקה 1", c(V1)],
            ]),
        bugs=[
            dict(name="boundary > instead of >=", old=">= MIN_SHEKELS", new="> MIN_SHEKELS", caught_by="test #2"),
            dict(name="constructor keeps amount", old="new Money(amount)", new="amount", caught_by="test #4"),
            dict(name="constructor keeps expiry", member="Voucher(String, Money, CalDate)",
                 old="new CalDate(expiry)", new="expiry", caught_by="test #5"),
            dict(name="getExpiry returns the field", old="new CalDate(_expiry)", new="_expiry", caught_by="test #7"),
            dict(name="setExpiry keeps the object", member="setExpiry(CalDate)", old="new CalDate(expiry)", new="expiry",
                 caught_by="test #9"),
            dict(name="isValidOn without the expiry day", old="!day.after(_expiry)", new="day.before(_expiry)"),
            dict(name="use refuses an equal price", old="price.moreExpensive(_amount)", new="!price.cheaper(_amount)"),
        ],
        student_bug="isValidOn without the expiry day",
    ),
    dict(
        cls="Kite", level=1, tester="complete", writes=["assertEquals"], given=["Point"],
        given_show={"Point": ["getX()", "setX(int)"]},
        title_he="עפיפון", title_en="Kite",
        represents_he="עפיפון", represents_en="a kite",
        desc_he="", desc_en="",
        reqs_he=[f"הבדיקות ב- {c('main')} כתובות. השלימו את שלוש השיטות {c('assertEquals')}. {ASSERT_HE}"],
        reqs_en=[f"The tests in main are written. Complete the three methods assertEquals. {ASSERT_EN}"],
        bugs=[
            dict(name="setHeight without the upper limit", member="setHeight(int)", old=" && height <= MAX_HEIGHT", new=""),
            dict(name="isHigherThan with >=", old="_height > other._height", new="_height >= other._height"),
            dict(name="toString without the height", old='", height " + _height', new='", height " + DEF_HEIGHT'),
        ],
        student_bug="setHeight without the upper limit",
        shown=[0, 1, 4],
    ),
    dict(
        cls="Rental", story="Rental", level=1, tester="complete", writes=["main"], given=["CalDate"],
        given_show={"Rental": ["Rental(String, CalDate, int)", "getStart()", "setStart(CalDate)", "getReturnDate()",
                               "toString()"],
                    "CalDate": ["CalDate(int, int, int)", "setDay(int)", "setMonth(int)", "setYear(int)", "getMonth()",
                                "getYear()", "toString()"]},
        title_he="השכרה", title_en="Rental",
        represents_he="השכרה של ציוד", represents_en="a rental of equipment",
        desc_he="", desc_en="",
        reqs_he=[f"השיטות {c('assertEquals')} מוכנות, והבדיקה הראשונה כתובה כדוגמה. כתבו ב- {c('main')} את שאר הבדיקות שבטבלה."],
        reqs_en=["The methods assertEquals are ready, and the first test is written as an example. In main, write the "
                 "other tests of the table."],
        table=dict(
            head=["מה בודקים", "הפעולה", "התוצאה הצפויה"],
            rows=[["בנאי", c('new Rental("Bike", d, 5)'), c("Bike from 10/03/2027 for 5 days")],
                  ["הבנאי שומר עותק", c("d.setDay(20)"), c("10/03/2027")],
                  [f"{c('getStart')} מחזירה עותק", f"משנים את מה שהוחזר: {c('setMonth(7)')}", "החודש נשאר 3"],
                  [c("setStart"), f"התאריך {c('01/04/2027')}", c("01/04/2027")],
                  [f"{c('setStart')} שומרת עותק", f"משנים את התאריך שנשלח: {c('setYear(2030)')}", "השנה נשארת 2027"],
                  [c("getReturnDate"), "", c("06/04/2027")]]),
        bugs=[
            dict(name="constructor keeps the date", member="Rental(String, CalDate, int)",
                 old="new CalDate(start)", new="start", caught_by="test #2"),
            dict(name="getStart returns the field", member="getStart()", old="new CalDate(_start)", new="_start",
                 caught_by="test #3"),
            dict(name="setStart keeps the date", member="setStart(CalDate)", old="new CalDate(start)", new="start",
                 caught_by="test #5"),
        ],
        student_bug="getStart returns the field",
        shown=[0],
        tested=["Rental(String, CalDate, int)", "getStart()", "setStart(CalDate)"],
    ),
    dict(
        cls="Tent", level=2, tester="fix", writes=["main", "assertEquals(String, String, String)"], given=["Point"],
        given_show={"Point": ["getX()", "getY()"]},
        title_he="אוהל", title_en="Tent",
        represents_he="אוהל במחנה", represents_en="a tent in a camp",
        desc_he="", desc_en="",
        reqs_he=[f"בתוכנית הבדיקות יש ארבע טעויות. הריצו אותה ומצאו למה יש שורות עם {c('- Error')}, אף על פי שהמחלקה תקינה.",
                 "תקנו את הטעויות."],
        reqs_en=["The test program has four mistakes. Run it, and find why there are lines with - Error on a correct class.",
                 "Correct the mistakes."],
        bugs=[
            dict(name="moveTo changes this tent", member="moveTo(int, int)", old="return new Tent(x, y, _beds);",
                 new="_place = new Point(x, y);\n        return this;", caught_by="test #6"),
            dict(name="moveTo keeps y", old="new Tent(x, y, _beds)", new="new Tent(x, _place.getY(), _beds)"),
        ],
        student_bug="moveTo changes this tent",
        shown=[0, 1, 2, 3, 4, 5],
    ),
    dict(
        cls="Duel", level=3, tester="write", writes=["main", "assertEquals"], given=["Card"], changed=["winner()"],
        given_show={"Card": ["Card(int, char)", "getValue()", "setValue(int)", "higher(Card)", "toString()"]},
        title_he="שני קלפים", title_en="Two cards",
        represents_he="שני קלפים, שלי ושל היריב", represents_en="two cards, mine and theirs",
        desc_he=f"השיטה {c('winner')} מחזירה עותק של הקלף הגבוה, והשיטה {c('swap')} מחזירה אובייקט חדש שבו הקלפים מתחלפים.",
        desc_en="The method winner returns a copy of the higher card, and the method swap returns a new object in which "
                "the cards change places.",
        reqs_he=[f"תכננו את הבדיקות וכתבו אותן ב- {c('main')}, עם שיטות {c('assertEquals')} שלכם. {ASSERT_HE}",
                 f"הריצו: לפחות בדיקה אחת מדפיסה {c('- Error')}.", f"תקנו את המחלקה {c('Duel')} והריצו שוב."],
        reqs_en=[f"Plan the tests and write them in main, with your own methods assertEquals. {ASSERT_EN}",
                 "Run: at least one test prints - Error.", "Correct the class Duel and run again."],
        topics_he=["כל תכונה נבדקת בנפרד, עם ערכים שונים.", "הבנאי ושיטות האחזור שומרים ומחזירים עותקים.",
                   f"{c('winner')}: הקלף שלי גבוה, הקלף של היריב גבוה, אותו ערך.",
                   f"{c('swap')}: האובייקט החדש, והמקורי לא השתנה."],
        bugs=[
            dict(name="winner returns their card itself", old="return new Card(_theirs);\n        }",
                 new="return _theirs;\n        }", caught_by="test #10"),
            dict(name="constructor keeps mine", old="new Card(mine)", new="mine", caught_by="test #2"),
            dict(name="winner by value only", old="_theirs.higher(_mine)", new="_theirs.getValue() > _mine.getValue()"),
            dict(name="swap keeps the order", old="new Duel(_theirs, _mine)", new="new Duel(_mine, _theirs)"),
        ],
        shown=[0, 1],
    ),
]
