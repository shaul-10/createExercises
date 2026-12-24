# Chapter 4.8 — Getters: the writing exercises (tools/writing4/build.py).
# Four story questions (getters added to the composite classes of 4.7) and three focused questions.
# The student writes the copy constructor of the base class twice, in the first two story questions
# (Seat, Money: base). After that it is given (given_new), and the exercise is the composite class.
# Version has no copy constructor: the copy is made with its getters.
CHAPTER = dict(
    keyword="getters",
    chapter="4.8",
    topic_he="שיטות אחזור",
    topic_en="Getters",
    forbidden=["equals", "before", "this"],
    forbidden_re=[r"\bset[A-Z]"],
)


def c(code):
    return f'<code dir="ltr">{code}</code>'


def copy_ctor_he(cls):
    return (f"הוסיפו למחלקה {c(cls)} (בקובץ {c(cls + '.java')} החדש) בנאי העתקה: בנאי שמקבל אובייקט {c('other')} "
            f"מהמחלקה {c(cls)} ויוצר אובייקט חדש עם אותם ערכים.")


def copy_ctor_en(cls):
    return (f"Add a copy constructor to the class {cls} (in the new file {cls}.java): a constructor that gets an "
            f"object (other) of the class {cls} and creates a new object with the same values.")


def get_he(name, what):
    return f"הוסיפו את השיטה {c(name)}, שמחזירה את {what}."


def get_en(name, what):
    return f"Add the method {name}, which returns {what}."


def get_obj_he(name, what, whole):
    return (f"הוסיפו את השיטה {c(name)}, שמחזירה עותק של {what}: אובייקט חדש עם אותם ערכים. שינוי של האובייקט שהוחזר "
            f"לא משנה את {whole}.")


def get_obj_en(name, what, whole):
    return (f"Add the method {name}, which returns a copy of {what}: a new object with the same values. A change "
            f"in the returned object does not change {whole}.")


def has_copy_he(cls):
    return f"במחלקה {c(cls)} כבר יש בנאי העתקה."


def has_copy_en(cls):
    return f"The class {cls} already has a copy constructor."


SHOW = {
    "CalDate": ["CalDate(int, int, int)", "CalDate(CalDate)", "toString()", "setDay(int)", "setMonth(int)"],
    "Square": ["Square(char, int)", "Square(Square)", "toString()", "setColumn(char)", "setRow(int)"],
    "Point": ["Point(int, int)", "Point(Point)", "toString()", "setX(int)", "setY(int)"],
    "Card": ["Card(int, char)", "Card(Card)", "toString()", "setValue(int)", "setSuit(char)"],
    "Version": ["Version(int, int, int)", "toString()", "getMajor()", "getMinor()", "getPatch()",
                "setMajor(int)", "setMinor(int)"],
}


def given(cls, copy=True):
    d = dict(given=[cls], given_show={cls: SHOW[cls]})
    if copy:
        d["given_new"] = {cls: [f"{cls}({cls})"]}
    return d


EX = [
    # ── level 1 ──
    dict(
        cls="Ticket", story="Ticket", level=1, base="Seat",
        title_he="כרטיס להצגה", title_en="Ticket",
        represents_he="כרטיס להצגה בתיאטרון", represents_en="a ticket to a show in a theatre",
        desc_he=f"לכרטיס יש שם הצגה, מושב (אובייקט מהמחלקה {c('Seat')}) ומחיר.",
        desc_en="A ticket has the name of the show, a seat (an object of the class Seat) and a price.",
        reqs_he=[copy_ctor_he("Seat"),
                 get_he("getShow", "שם ההצגה"),
                 get_obj_he("getSeat", "המושב", "הכרטיס") + " היעזרו בבנאי ההעתקה.",
                 get_he("getPrice", "המחיר")],
        reqs_en=[copy_ctor_en("Seat"),
                 get_en("getShow", "the name of the show"),
                 get_obj_en("getSeat", "the seat", "the ticket") + " Use the copy constructor.",
                 get_en("getPrice", "the price")],
        steps=["Seat s1 = new Seat(5, 12)",
               "Seat s2 = new Seat(s1)",
               ("s2.toString()", '"row 5 seat 12"'),
               ("s1.equals(s2)", "true"),
               ("s1 == s2", "false"),
               'Ticket t1 = new Ticket("Hamlet", 5, 12, 120.5)',
               ("t1.getShow()", '"Hamlet"'),
               ("t1.getPrice()", "120.5"),
               "Seat s3 = t1.getSeat()",
               "s3.setRow(9)",
               ("s3.toString()", '"row 9 seat 12"'),
               ("t1.toString()", '"Hamlet: row 5 seat 12, price 120.5"'),
               # the copy and the original are separate objects
               "s1.setNumber(7)",
               ("s2.toString()", '"row 5 seat 12"'),
               'Ticket t2 = new Ticket("Lear", 30, 3, 20.0)',
               ("t2.getShow()", '"Lear"'),
               ("t2.getSeat().toString()", '"row 30 seat 3"'),
               ("t2.getPrice()", "20.0"),
               ("t1.getShow()", '"Hamlet"'),
               ("t1.getSeat().toString()", '"row 5 seat 12"'),
               ("t1.getPrice()", "120.5")],
        examples=list(range(12)),
    ),
    dict(
        cls="Treasure", level=1, focused=True, **given("Point"),
        changed={"getPlace()": "a change in the returned point also changes the treasure"},
        title_he="אוצר על מפה", title_en="Treasure",
        represents_he="אוצר שמסומן על מפה", represents_en="a treasure marked on a map",
        desc_he=f"לאוצר יש שם ומקום על המפה (אובייקט מהמחלקה {c('Point')}). {has_copy_he('Point')} המחלקה "
                f"{c('Treasure')} כתובה, אבל השיטה {c('getPlace')} מחזירה את התכונה עצמה. לכן מי שמקבל את המקום ומשנה "
                "אותו מזיז גם את האוצר.",
        desc_en=f"A treasure has a name and a place on the map (an object of the class Point). {has_copy_en('Point')} "
                "The class Treasure is written, but the method getPlace returns the field itself. So whoever gets the "
                "place and changes it also moves the treasure.",
        reqs_he=[f"תקנו את השיטה {c('getPlace')}, כך שתחזיר עותק של המקום: אובייקט חדש עם אותם ערכים.",
                 "אל תשנו את שאר המחלקה."],
        reqs_en=["Correct the method getPlace, so that it returns a copy of the place: a new object with the same "
                 "values.",
                 "Do not change the rest of the class."],
        steps=['Treasure t1 = new Treasure("Gold", 30, 45)',
               "Point p1 = t1.getPlace()",
               ("p1.toString()", '"(30, 45)"'),
               "p1.setX(80)",
               ("p1.toString()", '"(80, 45)"'),
               ("t1.toString()", '"Gold at (30, 45)"'),
               "p1.setY(2)",
               ("t1.getPlace().toString()", '"(30, 45)"'),
               ("t1.getPlace() == t1.getPlace()", "false"),
               'Treasure t2 = new Treasure("Ruby", 0, 100)',
               ("t2.getPlace().toString()", '"(0, 100)"'),
               ("t1.toString()", '"Gold at (30, 45)"')],
        examples=list(range(6)),
    ),
    # ── level 2 ──
    dict(
        cls="Product", story="Product", level=2, base="Money",
        title_he="מוצר בחנות", title_en="Product",
        represents_he="מוצר בחנות", represents_en="a product in a shop",
        desc_he=f"למוצר יש שם, מחיר (אובייקט מהמחלקה {c('Money')}) וכמות במלאי.",
        desc_en="A product has a name, a price (an object of the class Money) and a quantity in stock.",
        reqs_he=[copy_ctor_he("Money"),
                 get_he("getName", "שם המוצר"),
                 get_obj_he("getPrice", "המחיר", "המוצר"),
                 get_he("getStock", "הכמות במלאי")],
        reqs_en=[copy_ctor_en("Money"),
                 get_en("getName", "the name of the product"),
                 get_obj_en("getPrice", "the price", "the product"),
                 get_en("getStock", "the quantity in stock")],
        steps=["Money m1 = new Money(6, 90)",
               "Money m2 = new Money(m1)",
               ("m1.equals(m2)", "true"),
               ("m1 == m2", "false"),
               "m1.setShekels(9)",
               ("m1.toString()", '"9.90"'),
               ("m2.toString()", '"6.90"'),
               'Product p1 = new Product("Milk", 6, 90, 40)',
               ("p1.getName()", '"Milk"'),
               ("p1.getStock()", "40"),
               "Money m3 = p1.getPrice()",
               "m3.setAgorot(50)",
               ("m3.toString()", '"6.50"'),
               ("p1.toString()", '"Milk 6.90 (stock 40)"'),
               'Product p2 = new Product("Bread", 8, 5, 0)',
               ("p2.getName()", '"Bread"'),
               ("p2.getPrice().toString()", '"8.05"'),
               ("p2.getStock()", "0"),
               ("p1.getName()", '"Milk"'),
               ("p1.getPrice().toString()", '"6.90"'),
               ("p1.getStock()", "40")],
        examples=list(range(14)),
    ),
    dict(
        cls="Rental", story="Rental", level=2, **given("CalDate"),
        title_he="השכרת ציוד", title_en="Rental",
        represents_he="השכרה של פריט ציוד", represents_en="the rental of an item of equipment",
        desc_he=f"להשכרה יש שם פריט, תאריך התחלה (אובייקט מהמחלקה {c('CalDate')}) ומספר ימים. "
                f"למחלקה {c('CalDate')} נוסף בנאי העתקה.",
        desc_en="A rental has the name of an item, a start date (an object of the class CalDate) and a number "
                "of days. The class CalDate now has a copy constructor.",
        reqs_he=[get_he("getItem", "שם הפריט"),
                 get_obj_he("getStart", "תאריך ההתחלה", "ההשכרה"),
                 get_he("getDays", "מספר הימים")],
        reqs_en=[get_en("getItem", "the name of the item"),
                 get_obj_en("getStart", "the start date", "the rental"),
                 get_en("getDays", "the number of days")],
        steps=['Rental r1 = new Rental("Bike", 5, 3, 2027, 3)',
               ("r1.getItem()", '"Bike"'),
               ("r1.getDays()", "3"),
               "CalDate d1 = r1.getStart()",
               ("d1.toString()", '"05/03/2027"'),
               "d1.setMonth(8)",
               ("d1.toString()", '"05/08/2027"'),
               ("r1.toString()", '"Bike from 05/03/2027 for 3 days"'),
               'Rental r2 = new Rental("Tent", 30, 12, 2028, 1)',
               ("r2.getItem()", '"Tent"'),
               ("r2.getStart().toString()", '"30/12/2028"'),
               ("r2.getDays()", "1"),
               ("r1.getItem()", '"Bike"'),
               ("r1.getStart().toString()", '"05/03/2027"'),
               ("r1.getDays()", "3")],
        examples=list(range(8)),
    ),
    dict(
        cls="CardSwap", level=2, focused=True, **given("Card"),
        changed={"getGiven()": "this method does not work as required",
                 "getTaken()": "this method does not work as required"},
        title_he="החלפת קלפים", title_en="CardSwap",
        represents_he="החלפת קלפים של שחקן", represents_en="a swap of cards by a player",
        desc_he=f"בהחלפה השחקן נותן קלף אחד ולוקח קלף אחר (שניהם אובייקטים מהמחלקה {c('Card')}). {has_copy_he('Card')} "
                f"המחלקה {c('CardSwap')} כתובה, אבל השיטות {c('getGiven')} ו- {c('getTaken')} לא עובדות כנדרש. בכל אחת "
                "מהן יש טעות אחרת.",
        desc_en=f"In a swap the player gives one card and takes another one (both objects of the class Card). "
                f"{has_copy_en('Card')} The class CardSwap is written, but the methods getGiven and getTaken do not "
                "work as required. Each of them has a different mistake.",
        reqs_he=[f"השיטה {c('getGiven')} צריכה להחזיר עותק של הקלף שהשחקן נתן.",
                 f"השיטה {c('getTaken')} צריכה להחזיר עותק של הקלף שהשחקן לקח.",
                 "שינוי של קלף שהוחזר לא משנה את ההחלפה.",
                 "מצאו את הטעות בכל אחת מהשיטות ותקנו אותה. אל תשנו את שאר המחלקה."],
        reqs_en=["The method getGiven should return a copy of the card that the player gave.",
                 "The method getTaken should return a copy of the card that the player took.",
                 "A change in a returned card does not change the swap.",
                 "Find the mistake in each of the methods and correct it. Do not change the rest of the class."],
        steps=["CardSwap s1 = new CardSwap(\"Dana\", 12, 'H', 7, 'S')",
               ("s1.toString()", '"Dana: Q of H for 7 of S"'),
               ("s1.getGiven().toString()", '"Q of H"'),
               "Card c1 = s1.getTaken()",
               ("c1.toString()", '"7 of S"'),
               "c1.setValue(2)",
               ("c1.toString()", '"2 of S"'),
               ("s1.toString()", '"Dana: Q of H for 7 of S"'),
               "Card c2 = s1.getGiven()",
               "c2.setSuit('C')",
               ("c2.toString()", '"Q of C"'),
               ("s1.toString()", '"Dana: Q of H for 7 of S"'),
               "CardSwap s2 = new CardSwap(\"Omer\", 3, 'D', 13, 'C')",
               ("s2.getGiven().toString()", '"3 of D"'),
               ("s2.getTaken().toString()", '"K of C"'),
               ("s1.getGiven().toString()", '"Q of H"'),
               ("s1.getTaken().toString()", '"7 of S"')],
        examples=list(range(8)),
    ),
    # ── level 3 ──
    dict(
        cls="Move", story="Move", level=3, **given("Square"),
        title_he="מהלך בשחמט", title_en="Move",
        represents_he="מהלך של כלי על לוח שחמט", represents_en="a move of a piece on a chess board",
        desc_he=f"למהלך יש שם כלי, משבצת מוצא ומשבצת יעד (שתיהן אובייקטים מהמחלקה {c('Square')}). "
                f"למחלקה {c('Square')} נוסף בנאי העתקה.",
        desc_en="A move has the name of a piece, a from square and a to square (both objects of the class Square). "
                "The class Square now has a copy constructor.",
        reqs_he=[get_he("getPiece", "שם הכלי"),
                 get_obj_he("getFrom", "משבצת המוצא", "המהלך"),
                 get_obj_he("getTo", "משבצת היעד", "המהלך")],
        reqs_en=[get_en("getPiece", "the name of the piece"),
                 get_obj_en("getFrom", "the from square", "the move"),
                 get_obj_en("getTo", "the to square", "the move")],
        steps=["Move m1 = new Move(\"Knight\", 'g', 1, 'f', 3)",
               ("m1.getPiece()", '"Knight"'),
               ("m1.getFrom().toString()", '"g1"'),
               "Square q1 = m1.getTo()",
               ("q1.toString()", '"f3"'),
               "q1.setColumn('h')",
               ("q1.toString()", '"h3"'),
               ("m1.toString()", '"Knight g1-f3"'),
               "Square q2 = m1.getFrom()",
               "q2.setRow(5)",
               ("q2.toString()", '"g5"'),
               ("m1.toString()", '"Knight g1-f3"'),
               "Move m2 = new Move(\"Queen\", 'a', 8, 'h', 2)",
               ("m2.getPiece()", '"Queen"'),
               ("m2.getFrom().toString()", '"a8"'),
               ("m2.getTo().toString()", '"h2"'),
               ("m1.getPiece()", '"Knight"'),
               ("m1.getFrom().toString()", '"g1"'),
               ("m1.getTo().toString()", '"f3"')],
        examples=list(range(8)),
    ),
    dict(
        cls="Upgrade", level=3, focused=True, **given("Version", copy=False),
        title_he="שדרוג אפליקציה", title_en="Upgrade",
        represents_he="שדרוג של אפליקציה בטלפון", represents_en="an upgrade of an app on a phone",
        desc_he=f"לשדרוג יש שם אפליקציה, גרסה ישנה וגרסה חדשה (שתיהן אובייקטים מהמחלקה {c('Version')}). "
                f"במחלקה {c('Version')} אין בנאי העתקה. המחלקה {c('Upgrade')} כתובה, וחסרות בה שתי שיטות אחזור.",
        desc_en="An upgrade has the name of an app, an old version and a new version (both objects of the class "
                "Version). The class Version has no copy constructor. The class Upgrade is written, and two getters "
                "are missing.",
        reqs_he=[get_obj_he("getFrom", "הגרסה הישנה", "השדרוג"),
                 get_obj_he("getTo", "הגרסה החדשה", "השדרוג"),
                 f"צרו את העותקים בעזרת הבנאי ושיטות האחזור של {c('Version')}. אל תשנו את המחלקה הנתונה."],
        reqs_en=[get_obj_en("getFrom", "the old version", "the upgrade"),
                 get_obj_en("getTo", "the new version", "the upgrade"),
                 "Create the copies with the constructor and the getters of Version. Do not change the given class."],
        steps=['Upgrade u1 = new Upgrade("Waze", 4, 12, 1, 5, 0, 3)',
               ("u1.toString()", '"Waze: 4.12.1 -> 5.0.3"'),
               ("u1.getTo().toString()", '"5.0.3"'),
               "Version v1 = u1.getFrom()",
               ("v1.toString()", '"4.12.1"'),
               "v1.setMinor(99)",
               ("v1.toString()", '"4.99.1"'),
               ("u1.toString()", '"Waze: 4.12.1 -> 5.0.3"'),
               "Version v2 = u1.getTo()",
               "v2.setMajor(7)",
               ("v2.toString()", '"7.0.3"'),
               ("u1.toString()", '"Waze: 4.12.1 -> 5.0.3"'),
               'Upgrade u2 = new Upgrade("Maps", 1, 2, 3, 6, 5, 4)',
               ("u2.getFrom().toString()", '"1.2.3"'),
               ("u2.getTo().toString()", '"6.5.4"'),
               ("u1.getFrom().toString()", '"4.12.1"'),
               ("u1.getTo().toString()", '"5.0.3"')],
        examples=list(range(8)),
    ),
]
