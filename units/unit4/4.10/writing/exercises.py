# Chapter 4.10 — Composite object relations: the writing exercises (tools/writing4/build.py).
# Four story questions (relations added to the composite classes of 4.9) and three focused questions.
# The story classes of 4.9 are in prev/.
# The base classes are final: Point, Card from 4.8/stories (with a copy constructor), Version from 4.6/stories.
CHAPTER = dict(
    keyword="compositeRelations",
    chapter="4.10",
    topic_he="יחסים בין אובייקטים מורכבים",
    topic_en="Composite object relations",
    forbidden=["overlap", "difference", "getEndTime"],
)


def c(code):
    return f'<code dir="ltr">{code}</code>'


SHOW = {
    "Seat": ["Seat(int, int)", "Seat(Seat)", "toString()", "equals(Seat)", "before(Seat)"],
    "Money": ["Money(int, int)", "Money(Money)", "toString()", "equals(Money)", "cheaper(Money)"],
    "CalDate": ["CalDate(int, int, int)", "CalDate(CalDate)", "toString()", "equals(CalDate)", "before(CalDate)"],
    "Square": ["Square(char, int)", "Square(Square)", "toString()", "equals(Square)"],
    "Point": ["Point(int, int)", "toString()", "equals(Point)"],
    "Version": ["Version(int, int, int)", "toString()", "equals(Version)", "isNewerThan(Version)"],
    "Card": ["Card(int, char)", "toString()", "equals(Card)"],
}


def given(cls):
    return dict(given=[cls], given_show={cls: SHOW[cls]})


def eq_he(cls, what):
    return (f"הוסיפו את השיטה {c('equals')}, שמחזירה {c('true')} אם ל{what} ולאובייקט {c('other')} אותם ערכים "
            "בכל התכונות.")


def eq_en(what):
    return f"Add the method equals, which returns true if this {what} and the object other have the same values in all the fields."


EX = [
    # ── level 1 ──
    dict(
        cls="Ticket", story="Ticket", level=1, **given("Seat"),
        title_he="כרטיס להצגה", title_en="Ticket",
        represents_he="כרטיס להצגה בתיאטרון", represents_en="a ticket to a show in a theatre",
        desc_he=f"לכרטיס יש שם הצגה, מושב (אובייקט מהמחלקה {c('Seat')}) ומחיר.",
        desc_en="A ticket has the name of the show, a seat (an object of the class Seat) and a price.",
        reqs_he=[eq_he("Ticket", "כרטיס הנוכחי"),
                 f"הוסיפו את השיטה {c('before')}, שמחזירה {c('true')} אם המושב של הכרטיס הנוכחי לפני המושב של "
                 f"הכרטיס {c('other')}. היעזרו בשיטה {c('before')} של {c('Seat')}.",
                 f"הוסיפו את השיטה {c('cheaper')}, שמחזירה {c('true')} אם הכרטיס הנוכחי זול יותר מהכרטיס "
                 f"{c('other')}."],
        reqs_en=[eq_en("ticket"),
                 "Add the method before, which returns true if the seat of this ticket is before the seat of the "
                 "ticket other. Use the method before of Seat.",
                 "Add the method cheaper, which returns true if this ticket is cheaper than the ticket other."],
        steps=['Ticket t1 = new Ticket("Hamlet", 5, 12, 120.5)',
               'String part = "Ham"',
               'Ticket t2 = new Ticket(part + "let", 5, 12, 120.5)',
               ("t1.equals(t2)", "true"),
               'Ticket t3 = new Ticket("Lear", 5, 12, 120.5)',
               ("t1.equals(t3)", "false"),
               'Ticket t4 = new Ticket("Hamlet", 5, 13, 120.5)',
               ("t1.before(t4)", "true"),
               ("t4.before(t1)", "false"),
               ("t1.before(t2)", "false"),
               'Ticket t5 = new Ticket("Hamlet", 5, 12, 99.0)',
               ("t5.cheaper(t1)", "true"),
               ("t1.cheaper(t5)", "false"),
               ("t1.cheaper(t2)", "false"),
               ("t1.equals(t4)", "false"),
               ("t1.equals(t5)", "false"),
               'Ticket t6 = new Ticket("Hamlet", 6, 12, 120.5)',
               ("t1.equals(t6)", "false"),
               ("t1.before(t6)", "true"),
               ("t6.before(t4)", "false"),
               "Seat s1 = new Seat(5, 12)",
               'Ticket t7 = new Ticket("Hamlet", s1, 120.5)',
               ("t7.equals(t1)", "true"),
               ("t2.equals(t1)", "true"),
               ("t1.toString()", '"Hamlet: row 5 seat 12, price 120.5"')],
        examples=list(range(14)),
    ),
    dict(
        cls="MapPin", level=1, focused=True, **given("Point"),
        changed={"equals(MapPin)": "this method does not work as required"},
        title_he="סימון על מפה", title_en="MapPin",
        represents_he="סימון של מקום על מפה", represents_en="a pin that marks a place on a map",
        desc_he=f"לסימון יש שם ומקום על המפה (אובייקט מהמחלקה {c('Point')}). המחלקה {c('MapPin')} כתובה, אבל "
                f"השיטה {c('equals')} לא עובדת כנדרש: לפעמים היא מחזירה {c('false')} לשני סימונים עם אותו שם ואותו "
                "מקום.",
        desc_en="A pin has a name and a place on the map (an object of the class Point). The class MapPin is "
                "written, but the method equals does not work as required: sometimes it returns false for two pins "
                "with the same name and the same place.",
        reqs_he=[f"השיטה {c('equals')} צריכה להחזיר {c('true')} כששני הסימונים זהים בשם ובמקום, ו- {c('false')} "
                 "אחרת.",
                 "יש בשיטה שתי טעויות. מצאו אותן ותקנו אותן. אל תשנו את שאר המחלקה."],
        reqs_en=["The method equals should return true when the two pins have the same name and the same place, "
                 "and false otherwise.",
                 "The method has two mistakes. Find them and correct them. Do not change the rest of the class."],
        steps=['MapPin p1 = new MapPin("Cafe", 30, 45)',
               'String part = "Ca"',
               'MapPin p2 = new MapPin(part + "fe", 30, 45)',
               ("p2.toString()", '"Cafe at (30, 45)"'),
               ("p1.equals(p2)", "true"),
               ("p2.equals(p1)", "true"),
               'MapPin p3 = new MapPin("Park", 30, 45)',
               ("p1.equals(p3)", "false"),
               'MapPin p4 = new MapPin("Cafe", 31, 45)',
               ("p1.equals(p4)", "false"),
               'MapPin p5 = new MapPin("Cafe", 30, 46)',
               ("p1.equals(p5)", "false"),
               ("p1.equals(p1)", "true"),
               ("p1.toString()", '"Cafe at (30, 45)"')],
        examples=list(range(8)),
    ),
    # ── level 2 ──
    dict(
        cls="Product", story="Product", level=2, **given("Money"),
        title_he="מוצר בחנות", title_en="Product",
        represents_he="מוצר בחנות", represents_en="a product in a shop",
        desc_he=f"למוצר יש שם, מחיר (אובייקט מהמחלקה {c('Money')}) וכמות במלאי.",
        desc_en="A product has a name, a price (an object of the class Money) and a quantity in stock.",
        reqs_he=[eq_he("Product", "מוצר הנוכחי"),
                 f"הוסיפו את השיטה {c('cheaper')}, שמחזירה {c('true')} אם המוצר הנוכחי זול יותר מהמוצר "
                 f"{c('other')}. היעזרו בשיטה {c('cheaper')} של {c('Money')}.",
                 f"הוסיפו את השיטה {c('moreExpensive')}, שמחזירה {c('true')} אם המוצר הנוכחי יקר יותר מהמוצר "
                 f"{c('other')}. היעזרו בשיטה {c('cheaper')} שכתבתם."],
        reqs_en=[eq_en("product"),
                 "Add the method cheaper, which returns true if this product is cheaper than the product other. "
                 "Use the method cheaper of Money.",
                 "Add the method moreExpensive, which returns true if this product is more expensive than the "
                 "product other. Use the method cheaper that you wrote."],
        steps=['Product p1 = new Product("Milk", 6, 90, 40)',
               'String part = "Mi"',
               'Product p2 = new Product(part + "lk", 6, 90, 40)',
               ("p1.equals(p2)", "true"),
               'Product p3 = new Product("Milk", 6, 95, 40)',
               ("p1.equals(p3)", "false"),
               ("p1.cheaper(p3)", "true"),
               ("p3.cheaper(p1)", "false"),
               ("p1.cheaper(p2)", "false"),
               ("p3.moreExpensive(p1)", "true"),
               ("p1.moreExpensive(p3)", "false"),
               ("p1.moreExpensive(p2)", "false"),
               'Product p4 = new Product("Bread", 6, 90, 40)',
               ("p1.equals(p4)", "false"),
               'Product p5 = new Product("Milk", 7, 90, 40)',
               ("p1.equals(p5)", "false"),
               ("p1.cheaper(p5)", "true"),
               ("p5.moreExpensive(p3)", "true"),
               ("p5.cheaper(p3)", "false"),
               'Product p6 = new Product("Milk", 6, 90, 41)',
               ("p1.equals(p6)", "false"),
               "Money m1 = new Money(6, 90)",
               'Product p7 = new Product("Milk", m1, 40)',
               ("p7.equals(p1)", "true"),
               ("p2.equals(p1)", "true"),
               ("p1.toString()", '"Milk 6.90 (stock 40)"')],
        examples=list(range(12)),
    ),
    dict(
        cls="Rental", story="Rental", level=2, **given("CalDate"),
        title_he="השכרת ציוד", title_en="Rental",
        represents_he="השכרה של פריט ציוד", represents_en="the rental of an item of equipment",
        desc_he=f"להשכרה יש שם פריט, תאריך התחלה (אובייקט מהמחלקה {c('CalDate')}) ומספר ימים.",
        desc_en="A rental has the name of an item, a start date (an object of the class CalDate) and a number of days.",
        reqs_he=[eq_he("Rental", "השכרה הנוכחית"),
                 f"הוסיפו את השיטה {c('before')}, שמחזירה {c('true')} אם ההשכרה הנוכחית מתחילה לפני ההשכרה "
                 f"{c('other')}. היעזרו בשיטה {c('before')} של {c('CalDate')}.",
                 f"הוסיפו את השיטה {c('after')}, שמחזירה {c('true')} אם ההשכרה הנוכחית מתחילה אחרי ההשכרה "
                 f"{c('other')}. היעזרו בשיטה {c('before')} שכתבתם.",
                 f"הוסיפו את השיטה {c('longer')}, שמחזירה {c('true')} אם ההשכרה הנוכחית ארוכה יותר (יותר ימים) "
                 f"מההשכרה {c('other')}."],
        reqs_en=[eq_en("rental"),
                 "Add the method before, which returns true if this rental starts before the rental other. Use the "
                 "method before of CalDate.",
                 "Add the method after, which returns true if this rental starts after the rental other. Use the "
                 "method before that you wrote.",
                 "Add the method longer, which returns true if this rental is longer (more days) than the rental "
                 "other."],
        steps=['Rental r1 = new Rental("Bike", 5, 3, 2027, 3)',
               'String part = "Bi"',
               'Rental r2 = new Rental(part + "ke", 5, 3, 2027, 3)',
               ("r1.equals(r2)", "true"),
               'Rental r3 = new Rental("Bike", 6, 3, 2027, 3)',
               ("r1.equals(r3)", "false"),
               ("r1.before(r3)", "true"),
               ("r3.before(r1)", "false"),
               ("r3.after(r1)", "true"),
               ("r1.after(r3)", "false"),
               ("r1.before(r2)", "false"),
               ("r1.after(r2)", "false"),
               'Rental r4 = new Rental("Bike", 5, 3, 2027, 4)',
               ("r4.longer(r1)", "true"),
               ("r1.longer(r4)", "false"),
               ("r1.longer(r2)", "false"),
               ("r1.equals(r4)", "false"),
               'Rental r5 = new Rental("Tent", 5, 3, 2027, 3)',
               ("r1.equals(r5)", "false"),
               'Rental r6 = new Rental("Bike", 5, 4, 2027, 3)',
               ("r1.equals(r6)", "false"),
               'Rental r7 = new Rental("Bike", 5, 3, 2028, 3)',
               ("r1.equals(r7)", "false"),
               ("r6.before(r7)", "true"),
               ("r7.before(r6)", "false"),
               ("r7.after(r6)", "true"),
               ("r6.after(r7)", "false"),
               "CalDate d1 = new CalDate(5, 3, 2027)",
               'Rental r8 = new Rental("Bike", d1, 3)',
               ("r8.equals(r1)", "true"),
               ("r2.equals(r1)", "true"),
               ("r1.toString()", '"Bike from 05/03/2027 for 3 days"')],
        examples=list(range(16)),
    ),
    dict(
        cls="Firmware", level=2, focused=True, **given("Version"),
        title_he="קושחה של מכשיר", title_en="Firmware",
        represents_he="קושחה (התוכנה הפנימית) של מכשיר", represents_en="the firmware (the inner software) of a device",
        desc_he=f"לקושחה יש שם מכשיר וגרסה (אובייקט מהמחלקה {c('Version')}). המחלקה {c('Firmware')} כתובה, כולל "
                "השיטה " + c("equals") + ". חסרות בה שתי שיטות יחס, שמשוות רק את הגרסאות, גם כשהמכשירים שונים.",
        desc_en="A firmware has the name of a device and a version (an object of the class Version). The class "
                "Firmware is written, including the method equals. Two relation methods are missing. They compare "
                "only the versions, also when the devices are different.",
        reqs_he=[f"הוסיפו את השיטה {c('newerThan')}, שמחזירה {c('true')} אם הגרסה של הקושחה הנוכחית חדשה יותר "
                 f"מהגרסה של הקושחה {c('other')}. היעזרו בשיטה {c('isNewerThan')} של {c('Version')}.",
                 f"הוסיפו את השיטה {c('olderThan')}, שמחזירה {c('true')} אם הגרסה של הקושחה הנוכחית ישנה יותר. "
                 f"היעזרו בשיטה {c('newerThan')} שכתבתם."],
        reqs_en=["Add the method newerThan, which returns true if the version of this firmware is newer than the "
                 "version of the firmware other. Use the method isNewerThan of Version.",
                 "Add the method olderThan, which returns true if the version of this firmware is older. Use the "
                 "method newerThan that you wrote."],
        steps=['Firmware f1 = new Firmware("Router", 2, 4, 1)',
               'Firmware f2 = new Firmware("Router", 2, 10, 0)',
               ("f2.newerThan(f1)", "true"),
               ("f1.newerThan(f2)", "false"),
               ("f1.olderThan(f2)", "true"),
               ("f2.olderThan(f1)", "false"),
               'Firmware f3 = new Firmware("Camera", 2, 4, 1)',
               ("f1.newerThan(f3)", "false"),
               ("f1.olderThan(f3)", "false"),
               'Firmware f4 = new Firmware("Camera", 3, 0, 0)',
               ("f4.newerThan(f2)", "true"),
               ("f2.olderThan(f4)", "true"),
               ("f4.olderThan(f2)", "false"),
               'Firmware f5 = new Firmware("Router", 2, 4, 2)',
               ("f5.newerThan(f1)", "true"),
               ("f1.olderThan(f5)", "true"),
               ("f1.toString()", '"Router 2.4.1"')],
        examples=list(range(9)),
    ),
    # ── level 3 ──
    dict(
        cls="Move", story="Move", level=3, **given("Square"),
        title_he="מהלך בשחמט", title_en="Move",
        represents_he="מהלך של כלי על לוח שחמט", represents_en="a move of a piece on a chess board",
        desc_he=f"למהלך יש שם כלי, משבצת מוצא ומשבצת יעד (שתיהן אובייקטים מהמחלקה {c('Square')}).",
        desc_en="A move has the name of a piece, a from square and a to square (both objects of the class Square).",
        reqs_he=[eq_he("Move", "מהלך הנוכחי"),
                 f"הוסיפו את השיטה {c('isReverseOf')}, שמחזירה {c('true')} אם המהלך הנוכחי הפוך למהלך "
                 f"{c('other')}: אותו כלי, משבצת המוצא של כל מהלך היא משבצת היעד של השני. למשל, "
                 f"{c('Knight f3-g1')} הפוך ל- {c('Knight g1-f3')}.",
                 f"הוסיפו את השיטה {c('continuesWith')}, שמחזירה {c('true')} אם המהלך {c('other')} מתחיל במשבצת "
                 "שבה המהלך הנוכחי נגמר. הכלים יכולים להיות שונים."],
        reqs_en=[eq_en("move"),
                 "Add the method isReverseOf, which returns true if this move is the reverse of the move other: the "
                 "same piece, and the from square of each move is the to square of the other. For example, "
                 "Knight f3-g1 is the reverse of Knight g1-f3.",
                 "Add the method continuesWith, which returns true if the move other starts on the square where "
                 "this move ends. The pieces may be different."],
        steps=["Move m1 = new Move(\"Knight\", 'g', 1, 'f', 3)",
               'String part = "Kni"',
               "Move m2 = new Move(part + \"ght\", 'g', 1, 'f', 3)",
               ("m1.equals(m2)", "true"),
               "Move m3 = new Move(\"Knight\", 'f', 3, 'g', 1)",
               ("m1.equals(m3)", "false"),
               ("m3.isReverseOf(m1)", "true"),
               ("m1.isReverseOf(m3)", "true"),
               ("m1.isReverseOf(m1)", "false"),
               "Move m4 = new Move(\"Bishop\", 'f', 3, 'c', 6)",
               ("m1.continuesWith(m4)", "true"),
               ("m4.continuesWith(m1)", "false"),
               ("m1.continuesWith(m3)", "true"),
               ("m1.continuesWith(m1)", "false"),
               "Move m5 = new Move(\"Bishop\", 'f', 3, 'g', 1)",
               ("m5.isReverseOf(m1)", "false"),
               ("m1.equals(m5)", "false"),
               "Move m6 = new Move(\"Knight\", 'f', 3, 'g', 2)",
               ("m6.isReverseOf(m1)", "false"),
               "Move m7 = new Move(\"Knight\", 'e', 5, 'g', 1)",
               ("m7.isReverseOf(m1)", "false"),
               ("m1.isReverseOf(m7)", "false"),
               "Move m15 = new Move(part + \"ght\", 'f', 3, 'g', 1)",
               ("m15.isReverseOf(m1)", "true"),
               "Move m8 = new Move(\"Knight\", 'h', 1, 'f', 3)",
               ("m1.equals(m8)", "false"),
               "Move m9 = new Move(\"Knight\", 'g', 2, 'f', 3)",
               ("m1.equals(m9)", "false"),
               "Move m10 = new Move(\"Knight\", 'g', 1, 'e', 3)",
               ("m1.equals(m10)", "false"),
               ("m1.continuesWith(m10)", "false"),
               "Move m11 = new Move(\"Knight\", 'g', 1, 'f', 4)",
               ("m1.equals(m11)", "false"),
               "Move m12 = new Move(\"Rook\", 'f', 4, 'f', 8)",
               ("m1.continuesWith(m12)", "false"),
               "Move m13 = new Move(\"Rook\", 'e', 3, 'e', 8)",
               ("m1.continuesWith(m13)", "false"),
               ("m11.continuesWith(m12)", "true"),
               "Square q1 = new Square('g', 1)",
               "Square q2 = new Square('f', 3)",
               'Move m14 = new Move("Knight", q1, q2)',
               ("m14.equals(m1)", "true"),
               ("m2.equals(m1)", "true"),
               ("m1.toString()", '"Knight g1-f3"')],
        examples=list(range(14)),
    ),
    dict(
        cls="CardPair", level=3, focused=True, **given("Card"),
        title_he="זוג קלפים", title_en="CardPair",
        represents_he="שני קלפים שבידי שחקן", represents_en="two cards in the hand of a player",
        desc_he=f"לזוג יש שם שחקן, קלף ראשון וקלף שני (שניהם אובייקטים מהמחלקה {c('Card')}). המחלקה {c('CardPair')} "
                "כתובה, וחסרות בה שתי שיטות יחס.",
        desc_en="A pair has the name of a player, a first card and a second card (both objects of the class Card). "
                "The class CardPair is written, and two relation methods are missing.",
        reqs_he=[f"השיטה {c('equals')} מחזירה {c('true')} אם לשני הזוגות אותו שחקן, אותו קלף ראשון ואותו קלף שני.",
                 f"השיטה {c('sameCards')} מחזירה {c('true')} אם בשני הזוגות אותם שני קלפים, באותו סדר או בסדר "
                 "הפוך. השחקן לא משנה."],
        reqs_en=["The method equals returns true if the two pairs have the same player, the same first card and "
                 "the same second card.",
                 "The method sameCards returns true if the two pairs have the same two cards, in the same order or "
                 "in the opposite order. The player does not matter."],
        steps=["CardPair c1 = new CardPair(\"Dana\", 12, 'H', 7, 'S')",
               'String part = "Da"',
               "CardPair c2 = new CardPair(part + \"na\", 12, 'H', 7, 'S')",
               ("c1.equals(c2)", "true"),
               "CardPair c3 = new CardPair(\"Dana\", 7, 'S', 12, 'H')",
               ("c3.toString()", '"Dana: 7 of S, Q of H"'),
               ("c1.equals(c3)", "false"),
               ("c1.sameCards(c3)", "true"),
               "CardPair c4 = new CardPair(\"Omer\", 12, 'H', 7, 'S')",
               ("c1.equals(c4)", "false"),
               ("c4.sameCards(c1)", "true"),
               "CardPair c5 = new CardPair(\"Dana\", 11, 'H', 7, 'S')",
               ("c1.equals(c5)", "false"),
               ("c1.sameCards(c5)", "false"),
               "CardPair c6 = new CardPair(\"Dana\", 12, 'D', 7, 'S')",
               ("c1.equals(c6)", "false"),
               ("c1.sameCards(c6)", "false"),
               "CardPair c7 = new CardPair(\"Dana\", 12, 'H', 6, 'S')",
               ("c1.equals(c7)", "false"),
               ("c3.sameCards(c7)", "false"),
               "CardPair c8 = new CardPair(\"Dana\", 12, 'H', 7, 'C')",
               ("c1.equals(c8)", "false"),
               ("c8.sameCards(c3)", "false"),
               "CardPair c9 = new CardPair(\"Noa\", 7, 'H', 7, 'H')",
               "CardPair c10 = new CardPair(\"Noa\", 7, 'H', 2, 'S')",
               ("c9.sameCards(c10)", "false"),
               ("c10.sameCards(c9)", "false"),
               ("c9.sameCards(c9)", "true"),
               ("c2.equals(c1)", "true")],
        examples=list(range(11)),
    ),
]
