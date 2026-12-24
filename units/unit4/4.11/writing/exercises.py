# Chapter 4.11 — Composite object methods: the writing exercises (tools/writing4/build.py).
# Four story questions (methods added to the composite classes of 4.10, in prev/) and three focused questions.
# The base classes are final: Seat, Money, CalDate, Square, Point from 4.8/stories, Version from 4.6/stories.
CHAPTER = dict(
    keyword="compositeMethods",
    chapter="4.11",
    topic_he="שיטות של האובייקט המורכב",
    topic_en="Composite Object Methods",
    forbidden=["assertEquals"],
)


def c(code):
    return f'<code dir="ltr">{code}</code>'


SHOW = {
    "Ticket": {"Seat": ["Seat(int, int)", "Seat(Seat)", "toString()", "getRow()", "getNumber()", "sameRow(Seat)",
                        "distance(Seat)"]},
    "Product": {"Money": ["AGOROT_PER_SHEKEL", "Money(int, int)", "Money(Money)", "toString()", "getShekels()",
                          "getAgorot()", "setShekels(int)", "times(int)"]},
    "Rental": {"CalDate": ["CalDate(int, int, int)", "CalDate(CalDate)", "toString()", "setDay(int)", "before(CalDate)",
                           "after(CalDate)", "getNext(int)"]},
    "Move": {"Square": ["Square(char, int)", "Square(Square)", "toString()", "getColumn()", "getRow()",
                        "sameRow(Square)", "sameColumn(Square)"]},
    "Sticker": {"Point": ["MIN_COORD", "MAX_COORD", "DEF_COORD", "Point(int, int)", "toString()", "getX()", "getY()",
                          "move(int, int)"]},
    "Banner": {"Point": ["Point(int, int)", "toString()", "getX()", "getY()", "isLeftOf(Point)", "moveRight(int)"]},
    "Plugin": {"Version": ["Version(int, int, int)", "toString()", "getMajor()", "getMinor()", "getPatch()",
                           "setMajor(int)", "isNewerThan(Version)", "isOlderThan(Version)"]},
}

EX = [
    # ── level 1 ──
    dict(
        cls="Ticket", story="Ticket", level=1, given=["Seat"], given_show=SHOW["Ticket"],
        title_he="כרטיס להצגה", title_en="Ticket",
        represents_he="כרטיס להצגה בתיאטרון", represents_en="a ticket to a show in a theatre",
        desc_he=f"לכרטיס יש שם הצגה, מושב (אובייקט מהמחלקה {c('Seat')}) ומחיר.",
        desc_en="A ticket has the name of the show, a seat (an object of the class Seat) and a price.",
        reqs_he=[f"הוסיפו את השיטה {c('isNextTo')}, שמחזירה {c('true')} אם המושבים של הכרטיס הנוכחי ושל הכרטיס "
                 f"{c('other')} צמודים: באותה שורה, ומספרי המושבים שלהם עוקבים. היעזרו בשיטות של {c('Seat')}. "
                 "שימו לב: מושב 40 בשורה 5 ומושב 1 בשורה 6 אינם צמודים.",
                 f"הוסיפו את השיטה {c('upgrade')}, שמחזירה כרטיס חדש לאותה הצגה, באותו מחיר ובאותו מספר מושב, "
                 "בשורה אחת קדימה (מספר השורה קטן ב-1). הכרטיס הנוכחי לא משתנה. בשורה 1 אין שורה קודמת, והבנאי של "
                 f"{c('Seat')} קובע את ברירת המחדל: שורה 1."],
        reqs_en=["Add the method isNextTo, which returns true if the seats of this ticket and of the ticket other "
                 "are next to each other: in the same row, with consecutive seat numbers. Use the methods of Seat. "
                 "Note: seat 40 in row 5 and seat 1 in row 6 are not next to each other.",
                 "Add the method upgrade, which returns a new ticket to the same show, at the same price and with "
                 "the same seat number, one row forward (the row number is smaller by 1). This ticket does not "
                 "change. Row 1 has no row before it, and the constructor of Seat sets the default: row 1."],
        steps=['Ticket t1 = new Ticket("Hamlet", 5, 12, 120.5)',
               'Ticket t2 = new Ticket("Hamlet", 5, 13, 99.0)',
               ("t1.isNextTo(t2)", "true"),
               ("t2.isNextTo(t1)", "true"),
               'Ticket t3 = new Ticket("Hamlet", 5, 14, 120.5)',
               ("t1.isNextTo(t3)", "false"),
               'Ticket t4 = new Ticket("Hamlet", 5, 40, 90.0)',
               'Ticket t5 = new Ticket("Hamlet", 6, 1, 90.0)',
               ("t4.isNextTo(t5)", "false"),
               "Ticket t6 = t1.upgrade()",
               ("t6.toString()", '"Hamlet: row 4 seat 12, price 120.5"'),
               ("t1.toString()", '"Hamlet: row 5 seat 12, price 120.5"'),
               "t6.setPrice(200.0)",
               ("t1.getPrice()", "120.5"),
               # after the example
               'Ticket t7 = new Ticket("Lear", 1, 7, 60.0)',
               "Ticket t9 = t7.upgrade()",
               "t9.setPrice(80.0)",
               ("t7.toString()", '"Lear: row 1 seat 7, price 60.0"'),
               ("t5.isNextTo(t4)", "false"),
               ("t3.isNextTo(t2)", "true"),
               ("t1.isNextTo(t1)", "false"),
               ("t1.isNextTo(t6)", "false"),
               'Ticket t8 = new Ticket("Hamlet", 6, 2, 90.0)',
               ("t8.isNextTo(t5)", "true"),
               "t6.setSeat(new Seat(9, 9))",
               ("t6.toString()", '"Hamlet: row 9 seat 9, price 200.0"'),
               ("t1.toString()", '"Hamlet: row 5 seat 12, price 120.5"'),
               ("t2.upgrade().upgrade().toString()", '"Hamlet: row 3 seat 13, price 99.0"'),
               ("t2.toString()", '"Hamlet: row 5 seat 13, price 99.0"')],
        examples=list(range(14)),
    ),
    dict(
        cls="Sticker", level=1, focused=True, given=["Point"], given_show=SHOW["Sticker"],
        title_he="מדבקה על לוח", title_en="Sticker",
        represents_he="מדבקה על לוח", represents_en="a sticker on a board",
        desc_he=f"למדבקה יש שם ומקום על הלוח (אובייקט מהמחלקה {c('Point')}). המחלקה {c('Sticker')} כתובה, "
                f"וחסרה בה השיטה {c('moved')}.",
        desc_en="A sticker has a name and a place on the board (an object of the class Point). The class Sticker is "
                "written, and the method moved is missing.",
        reqs_he=[f"הוסיפו את השיטה {c('moved(int dx, int dy)')}, שמחזירה מדבקה חדשה עם אותו שם, במקום שזז {c('dx')} "
                 f"צעדים ימינה ו- {c('dy')} צעדים למעלה (מספר שלילי — שמאלה או למטה).",
                 "המדבקה שעליה הופעלה השיטה לא משתנה.",
                 f"קואורדינטה חדשה שיוצאת מהתחום 0–100 נקבעת ל-0, כמו בבנאי של {c('Point')}. למשל, מהמקום "
                 f"{c('(10, 20)')} תזוזה של 95 ימינה מביאה ל- {c('(0, 20)')}."],
        reqs_en=["Add the method moved(int dx, int dy), which returns a new sticker with the same name, at a place "
                 "that moved dx steps right and dy steps up (a negative number: left or down).",
                 "The sticker on which the method is called does not change.",
                 "A new coordinate out of the range 0-100 is set to 0, as in the constructor of Point. For example, "
                 "from the place (10, 20) a move of 95 to the right gives (0, 20)."],
        steps=['Sticker s1 = new Sticker("Star", 10, 20)',
               ("s1.toString()", '"Star at (10, 20)"'),
               "Sticker s2 = s1.moved(5, -3)",
               ("s2.toString()", '"Star at (15, 17)"'),
               ("s1.toString()", '"Star at (10, 20)"'),
               ("s1.moved(95, 0).toString()", '"Star at (0, 20)"'),
               ("s1.moved(90, 80).toString()", '"Star at (100, 100)"'),
               ("s1.moved(91, 81).toString()", '"Star at (0, 0)"'),
               ("s1.moved(-10, -20).toString()", '"Star at (0, 0)"'),
               ("s1.moved(-11, 80).toString()", '"Star at (0, 100)"'),
               'Sticker s3 = new Sticker("Moon", 0, 100)',
               ("s3.moved(100, -100).toString()", '"Moon at (100, 0)"'),
               ("s2.moved(-15, 3).toString()", '"Star at (0, 20)"'),
               ("s2.toString()", '"Star at (15, 17)"'),
               ("s1.toString()", '"Star at (10, 20)"')],
        examples=list(range(7)),
    ),
    # ── level 2 ──
    dict(
        cls="Product", story="Product", level=2, given=["Money"], given_show=SHOW["Product"],
        title_he="מוצר בחנות", title_en="Product",
        represents_he="מוצר בחנות", represents_en="a product in a shop",
        desc_he=f"למוצר יש שם, מחיר (אובייקט מהמחלקה {c('Money')}) וכמות במלאי.",
        desc_en="A product has a name, a price (an object of the class Money) and a quantity in stock.",
        reqs_he=[f"הוסיפו את השיטה {c('totalValue')}, שמחזירה את השווי של כל המלאי: המחיר כפול הכמות במלאי, "
                 f"כאובייקט מהמחלקה {c('Money')}. היעזרו בשיטה {c('times')} של {c('Money')}.",
                 f"הוסיפו את השיטה {c('discount(int percent)')}, שמחזירה מוצר חדש עם אותו שם ואותה כמות, ומחיר "
                 f"מוזל ב- {c('percent')} אחוזים. המוצר הנוכחי לא משתנה. אפשר להניח ש- {c('percent')} בין 0 ל-100.",
                 "את המחיר החדש מחשבים באגורות: המחיר באגורות כפול (100 פחות האחוז), חלקי 100, בחילוק שלמים. למשל, "
                 "הנחה של 15% על 8.05: 805 כפול 85 הוא 68425, וחלקי 100 בחילוק שלמים — 684 אגורות, כלומר 6.84."],
        reqs_en=["Add the method totalValue, which returns the value of all the stock: the price times the quantity "
                 "in stock, as an object of the class Money. Use the method times of Money.",
                 "Add the method discount(int percent), which returns a new product with the same name and the same "
                 "quantity, and a price lower by percent percent. This product does not change. It is assumed that "
                 "percent is between 0 and 100.",
                 "The new price is computed in agorot: the price in agorot times (100 minus the percent), divided by "
                 "100, in integer division. For example, a discount of 15% on 8.05: 805 times 85 is 68425, and "
                 "divided by 100 in integer division - 684 agorot, that is 6.84."],
        steps=['Product p1 = new Product("Milk", 6, 90, 40)',
               ("p1.totalValue().toString()", '"276.00"'),
               'Product p2 = new Product("Bread", 8, 5, 1)',
               ("p2.totalValue().toString()", '"8.05"'),
               "Product p3 = p1.discount(10)",
               ("p3.toString()", '"Milk 6.21 (stock 40)"'),
               ("p1.toString()", '"Milk 6.90 (stock 40)"'),
               ("p2.discount(15).toString()", '"Bread 6.84 (stock 1)"'),
               "Money m1 = p1.totalValue()",
               "m1.setShekels(1)",
               ("p1.toString()", '"Milk 6.90 (stock 40)"'),
               # after the example
               'Product p4 = new Product("Tea", 12, 99, 3)',
               ("p4.totalValue().toString()", '"38.97"'),
               ("p4.discount(3).toString()", '"Tea 12.60 (stock 3)"'),
               ("p1.discount(100).toString()", '"Milk 0.00 (stock 40)"'),
               ("p1.discount(99).toString()", '"Milk 0.06 (stock 40)"'),
               "p3.setStock(5)",
               ("p1.getStock()", "40"),
               ("p3.totalValue().toString()", '"31.05"'),
               "p1.setStock(41)",
               ("p1.totalValue().toString()", '"282.90"'),
               ("p3.discount(50).discount(50).toString()", '"Milk 1.55 (stock 5)"'),
               ("p3.toString()", '"Milk 6.21 (stock 5)"'),
               ("p1.toString()", '"Milk 6.90 (stock 41)"')],
        examples=list(range(11)),
    ),
    dict(
        cls="Rental", story="Rental", level=2, given=["CalDate"], given_show=SHOW["Rental"],
        title_he="השכרת ציוד", title_en="Rental",
        represents_he="השכרה של פריט ציוד", represents_en="the rental of an item of equipment",
        desc_he=f"להשכרה יש שם פריט, תאריך התחלה (אובייקט מהמחלקה {c('CalDate')}) ומספר ימים. כמו ב- {c('CalDate')}, "
                "בכל חודש יש 30 ימים.",
        desc_en="A rental has the name of an item, a start date (an object of the class CalDate) and a number of "
                "days. As in CalDate, every month has 30 days.",
        reqs_he=[f"הוסיפו את השיטה {c('getReturnDate')}, שמחזירה את תאריך ההחזרה: התאריך שבא מספר הימים של ההשכרה "
                 "אחרי תאריך ההתחלה. למשל, השכרה מ- 05/03/2027 ל-3 ימים מוחזרת ב- 08/03/2027.",
                 f"הוסיפו את השיטה {c('overlap(Rental other)')}, שמחזירה {c('true')} אם יש יום ששתי ההשכרות פעילות "
                 "בו. השכרה פעילה מתאריך ההתחלה ועד יום לפני תאריך ההחזרה, ולכן השכרה שמתחילה בתאריך ההחזרה של "
                 f"השכרה אחרת אינה חופפת לה. היעזרו בשיטות של {c('CalDate')}."],
        reqs_en=["Add the method getReturnDate, which returns the return date: the date that comes the number of days "
                 "of the rental after the start date. For example, a rental from 05/03/2027 for 3 days is returned "
                 "on 08/03/2027.",
                 "Add the method overlap(Rental other), which returns true if there is a day on which both rentals "
                 "are active. A rental is active from the start date up to the day before the return date, so a "
                 "rental that starts on the return date of another rental does not overlap it. Use the methods of "
                 "CalDate."],
        steps=['Rental r1 = new Rental("Bike", 5, 3, 2027, 3)',
               ("r1.getReturnDate().toString()", '"08/03/2027"'),
               'Rental r2 = new Rental("Tent", 29, 12, 2027, 3)',
               ("r2.getReturnDate().toString()", '"02/01/2028"'),
               "CalDate d1 = r1.getReturnDate()",
               "d1.setDay(20)",
               ("r1.getReturnDate().toString()", '"08/03/2027"'),
               'Rental r3 = new Rental("Kayak", 8, 3, 2027, 2)',
               ("r1.overlap(r3)", "false"),
               ("r3.overlap(r1)", "false"),
               'Rental r4 = new Rental("Car", 5, 3, 2027, 10)',
               ("r1.overlap(r4)", "true"),
               ("r4.overlap(r1)", "true"),
               'Rental r5 = new Rental("Ski", 6, 3, 2027, 1)',
               ("r1.overlap(r5)", "true"),
               ("r1.overlap(r2)", "false"),
               # after the example
               ("r5.overlap(r1)", "true"),
               ("r2.overlap(r1)", "false"),
               'Rental r6 = new Rental("Bus", 1, 3, 2027, 5)',
               ("r1.overlap(r6)", "true"),
               ("r6.overlap(r1)", "true"),
               'Rental r7 = new Rental("Van", 7, 3, 2027, 5)',
               ("r1.overlap(r7)", "true"),
               ("r7.overlap(r1)", "true"),
               'Rental r8 = new Rental("Boat", 1, 3, 2027, 4)',
               ("r1.overlap(r8)", "false"),
               ("r8.overlap(r1)", "false"),
               ("r1.overlap(r1)", "true"),
               "r1.setDays(4)",
               ("r1.getReturnDate().toString()", '"09/03/2027"'),
               ("r1.overlap(r3)", "true"),
               "r1.setStart(new CalDate(28, 2, 2027))",
               ("r1.getReturnDate().toString()", '"02/03/2027"'),
               ("r1.toString()", '"Bike from 28/02/2027 for 4 days"'),
               ("r2.toString()", '"Tent from 29/12/2027 for 3 days"')],
        examples=list(range(16)),
    ),
    dict(
        cls="Banner", level=2, focused=True, given=["Point"], given_show=SHOW["Banner"],
        changed={"overlap(Banner)": "this method does not work as required"},
        title_he="שלט על קיר", title_en="Banner",
        represents_he="שלט אופקי על קיר", represents_en="a horizontal banner on a wall",
        desc_he=f"לשלט יש טקסט, נקודת התחלה (אובייקט מהמחלקה {c('Point')}) ואורך. השלט מתחיל בנקודת ההתחלה ונמשך "
                f"ימינה, באותו גובה, עד הנקודה שמחזירה השיטה {c('getEnd')}. המחלקה {c('Banner')} כתובה, אבל השיטה "
                f"{c('overlap')} לא מזהה חפיפה בין שני שלטים שמתחילים באותה נקודה.",
        desc_en="A banner has a text, a start point (an object of the class Point) and a length. The banner starts at "
                "the start point and goes to the right, at the same height, up to the point that the method getEnd "
                "returns. The class Banner is written, but the method overlap does not find an overlap between two "
                "banners that start at the same point.",
        reqs_he=[f"תקנו את השיטה {c('overlap(Banner other)')}. היא מחזירה {c('true')} אם שני השלטים באותו גובה, "
                 "ויש קטע שבו שניהם תלויים.",
                 f"שלטים שרק נוגעים זה בזה (אחד מסתיים בדיוק בנקודה שבה השני מתחיל) אינם חופפים: {c('false')}.",
                 "אל תשנו את שאר המחלקה."],
        reqs_en=["Correct the method overlap(Banner other). It returns true if the two banners are at the same height, "
                 "and there is a part where both of them hang.",
                 "Banners that only touch each other (one ends exactly at the point where the other starts) do not "
                 "overlap: false.",
                 "Do not change the rest of the class."],
        steps=['Banner b1 = new Banner("Sale", 10, 50, 30)',
               ("b1.toString()", '"Sale from (10, 50) to (40, 50)"'),
               'Banner b2 = new Banner("New", 10, 50, 10)',
               ("b1.overlap(b2)", "true"),
               ("b2.overlap(b1)", "true"),
               'Banner b3 = new Banner("Open", 40, 50, 20)',
               ("b1.overlap(b3)", "false"),
               ("b3.overlap(b1)", "false"),
               'Banner b4 = new Banner("Wow", 20, 50, 5)',
               ("b1.overlap(b4)", "true"),
               ("b4.overlap(b1)", "true"),
               'Banner b5 = new Banner("Hi", 30, 50, 20)',
               ("b1.overlap(b5)", "true"),
               ("b5.overlap(b1)", "true"),
               'Banner b6 = new Banner("Up", 15, 60, 10)',
               ("b1.overlap(b6)", "false"),
               ("b6.overlap(b1)", "false"),
               'Banner b7 = new Banner("Far", 70, 50, 10)',
               ("b1.overlap(b7)", "false"),
               ("b7.overlap(b1)", "false"),
               'Banner b8 = new Banner("Copy", 10, 50, 30)',
               ("b1.overlap(b8)", "true"),
               'Banner b9 = new Banner("Left", 0, 50, 10)',
               ("b1.overlap(b9)", "false"),
               ("b9.overlap(b1)", "false"),
               ("b1.toString()", '"Sale from (10, 50) to (40, 50)"')],
        examples=list(range(8)),
    ),
    # ── level 3 ──
    dict(
        cls="Move", story="Move", level=3, given=["Square"], given_show=SHOW["Move"],
        title_he="מהלך בשחמט", title_en="Move",
        represents_he="מהלך של כלי על לוח שחמט", represents_en="a move of a piece on a chess board",
        desc_he=f"למהלך יש שם כלי, משבצת מוצא ומשבצת יעד (שתיהן אובייקטים מהמחלקה {c('Square')}).",
        desc_en="A move has the name of a piece, a from square and a to square (both objects of the class Square).",
        reqs_he=[f"הוסיפו את השיטה {c('isStraight')}, שמחזירה {c('true')} אם המהלך ישר: משבצת המוצא ומשבצת היעד "
                 "באותה שורה או באותה עמודה.",
                 f"הוסיפו את השיטה {c('reverse')}, שמחזירה מהלך חדש של אותו כלי בכיוון ההפוך: משבצת היעד של המהלך "
                 f"הנוכחי היא משבצת המוצא של המהלך החדש, ולהפך. למשל, ההפוך של {c('Knight g1-f3')} הוא "
                 f"{c('Knight f3-g1')}. המהלך הנוכחי לא משתנה."],
        reqs_en=["Add the method isStraight, which returns true if the move is straight: the from square and the to "
                 "square are in the same row or in the same column.",
                 "Add the method reverse, which returns a new move of the same piece in the opposite direction: the "
                 "to square of this move is the from square of the new move, and the other way round. For example, "
                 "the reverse of Knight g1-f3 is Knight f3-g1. This move does not change."],
        steps=["Move m1 = new Move(\"Rook\", 'a', 1, 'a', 8)",
               ("m1.isStraight()", "true"),
               "Move m2 = new Move(\"Rook\", 'a', 1, 'h', 1)",
               ("m2.isStraight()", "true"),
               "Move m3 = new Move(\"Knight\", 'g', 1, 'f', 3)",
               ("m3.isStraight()", "false"),
               "Move m4 = m3.reverse()",
               ("m4.toString()", '"Knight f3-g1"'),
               ("m3.toString()", '"Knight g1-f3"'),
               'm4.setPiece("Queen")',
               ("m3.getPiece()", '"Knight"'),
               # after the example
               "Move m5 = new Move(\"Bishop\", 'c', 1, 'h', 6)",
               ("m5.isStraight()", "false"),
               "Move m6 = new Move(\"Pawn\", 'e', 2, 'e', 4)",
               ("m6.isStraight()", "true"),
               "Move m7 = new Move(\"King\", 'd', 5, 'e', 5)",
               ("m7.isStraight()", "true"),
               ("m2.reverse().toString()", '"Rook h1-a1"'),
               ("m3.reverse().isReverseOf(m3)", "true"),
               ("m5.reverse().isStraight()", "false"),
               ("m1.reverse().isStraight()", "true"),
               "m4.setFrom(new Square('d', 4))",
               ("m4.toString()", '"Queen d4-g1"'),
               ("m3.toString()", '"Knight g1-f3"'),
               ("m6.reverse().reverse().toString()", '"Pawn e2-e4"'),
               ("m6.reverse().toString()", '"Pawn e4-e2"'),
               ("m1.toString()", '"Rook a1-a8"')],
        examples=list(range(11)),
    ),
    dict(
        cls="Plugin", level=3, focused=True, given=["Version"], given_show=SHOW["Plugin"],
        title_he="תוסף לאפליקציה", title_en="Plugin",
        represents_he="תוסף שעובד עם טווח של גרסאות של אפליקציה",
        represents_en="a plugin that works with a range of versions of an app",
        desc_he=f"לתוסף יש שם, גרסה מינימלית וגרסה מקסימלית (שתיהן אובייקטים מהמחלקה {c('Version')}). התוסף עובד עם "
                f"כל גרסה שביניהן, כולל שתי הגרסאות עצמן. הבנאי שומר עותקים של הגרסאות שקיבל. המחלקה {c('Plugin')} "
                "כתובה, וחסרות בה שתי שיטות.",
        desc_en="A plugin has a name, a minimal version and a maximal version (both objects of the class Version). The "
                "plugin works with every version between them, including the two versions themselves. The "
                "constructor keeps copies of the versions it got. The class Plugin is written, and two methods are "
                "missing.",
        reqs_he=[f"הוסיפו את השיטה {c('supports(Version v)')}, שמחזירה {c('true')} אם התוסף עובד עם הגרסה {c('v')}. "
                 "השיטה לא משנה את הגרסה שקיבלה.",
                 f"הוסיפו את השיטה {c('worksWith(Plugin other)')}, שמחזירה {c('true')} אם יש לפחות גרסה אחת ששני "
                 "התוספים עובדים איתה.",
                 f"השתמשו בשיטות של {c('Version')}. אל תשנו את שאר המחלקה."],
        reqs_en=["Add the method supports(Version v), which returns true if the plugin works with the version v. The "
                 "method does not change the version it got.",
                 "Add the method worksWith(Plugin other), which returns true if there is at least one version that "
                 "both plugins work with.",
                 "Use the methods of Version. Do not change the rest of the class."],
        steps=["Version v1 = new Version(2, 0, 0)",
               "Version v2 = new Version(3, 5, 9)",
               'Plugin g1 = new Plugin("Dark", v1, v2)',
               "v1.setMajor(9)",
               ("g1.toString()", '"Dark for 2.0.0 to 3.5.9"'),
               ("g1.supports(new Version(2, 0, 0))", "true"),
               ("g1.supports(v2)", "true"),
               ("g1.supports(new Version(1, 99, 99))", "false"),
               ("g1.supports(new Version(3, 5, 10))", "false"),
               'Plugin g2 = new Plugin("Zoom", new Version(3, 5, 9), new Version(4, 0, 0))',
               ("g1.worksWith(g2)", "true"),
               ("g2.worksWith(g1)", "true"),
               'Plugin g3 = new Plugin("Old", new Version(1, 0, 0), new Version(1, 99, 99))',
               ("g1.worksWith(g3)", "false"),
               ("g3.worksWith(g1)", "false"),
               # boundaries and the other cases, after the example
               ("g1.supports(new Version(2, 7, 1))", "true"),
               ("g1.supports(new Version(3, 4, 99))", "true"),
               ("g1.supports(new Version(2, 0, 1))", "true"),
               ("g1.supports(new Version(4, 0, 0))", "false"),
               ("g1.supports(new Version(1, 0, 50))", "false"),
               ("v2.toString()", '"3.5.9"'),
               'Plugin g4 = new Plugin("Mid", new Version(2, 5, 0), new Version(2, 6, 0))',
               ("g1.worksWith(g4)", "true"),
               ("g4.worksWith(g1)", "true"),
               'Plugin g5 = new Plugin("New", new Version(3, 5, 10), new Version(5, 0, 0))',
               ("g1.worksWith(g5)", "false"),
               ("g5.worksWith(g1)", "false"),
               'Plugin g6 = new Plugin("Low", new Version(1, 0, 0), new Version(2, 0, 0))',
               ("g1.worksWith(g6)", "true"),
               ("g6.worksWith(g1)", "true"),
               'Plugin g7 = new Plugin("Wide", new Version(1, 0, 0), new Version(9, 0, 0))',
               ("g1.worksWith(g7)", "true"),
               ("g7.worksWith(g1)", "true"),
               ("g4.worksWith(g6)", "false"),
               ("g1.toString()", '"Dark for 2.0.0 to 3.5.9"')],
        examples=list(range(15)),
    ),
]
