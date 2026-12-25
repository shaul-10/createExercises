# Chapter 4.9 — Setters: the writing exercises (tools/writing4/build.py).
# Four story questions (setters and a constructor that gets an object, added to the composite
# classes of 4.8) and three focused questions. The base classes are final (4.8/stories, with a copy
# constructor; Version from 4.6/stories, without one): given, no base, no given_new.
# The new constructor: Ticket and Rental with a copy, Product and Move with this(...).
CHAPTER = dict(
    keyword="setters",
    chapter="4.9",
    topic_he="שיטות קובעות",
    topic_en="Setters",
    forbidden=["equals", "before", "after"],
)


def c(code):
    return f'<code dir="ltr">{code}</code>'


SHOW = {
    "Seat": ["Seat(int, int)", "Seat(Seat)", "toString()", "getRow()", "getNumber()", "setRow(int)", "setNumber(int)"],
    "Money": ["Money(int, int)", "Money(Money)", "toString()", "getShekels()", "getAgorot()",
              "setShekels(int)", "setAgorot(int)"],
    "CalDate": ["CalDate(int, int, int)", "CalDate(CalDate)", "toString()", "getDay()", "getMonth()", "getYear()",
                "setDay(int)", "setMonth(int)"],
    "Square": ["Square(char, int)", "Square(Square)", "toString()", "getColumn()", "getRow()",
               "setColumn(char)", "setRow(int)"],
    "Point": ["Point(int, int)", "Point(Point)", "toString()", "setX(int)", "setY(int)"],
    "Version": ["Version(int, int, int)", "toString()", "getMajor()", "getMinor()", "getPatch()",
                "setMajor(int)", "setMinor(int)", "setPatch(int)"],
    "Card": ["Card(int, char)", "Card(Card)", "toString()", "getValue()", "getSuit()", "setValue(int)", "setSuit(char)"],
}


def given(cls):
    return dict(given=[cls], given_show={cls: SHOW[cls]})


def set_he(name, what):
    return f"הוסיפו את השיטה הקובעת {c(name)}, שמשנה את {what}."


def set_en(name, what):
    return f"Add the setter {name}, which changes {what}."


def set_valid_he(name, what):
    return f"הוסיפו את השיטה הקובעת {c(name)}, שמשנה את {what}. ערך לא חוקי לא משנה את התכונה."


def set_valid_en(name, what):
    return f"Add the setter {name}, which changes {what}. An invalid value does not change the field."


def set_obj_he(name, what, whole, fem=False):
    return (f"הוסיפו את השיטה הקובעת {c(name)}, ששומרת עותק של {what} {'שהתקבלה' if fem else 'שהתקבל'}: אובייקט חדש עם אותם ערכים. "
            f"שינוי של האובייקט שהתקבל, אחרי הזימון, לא משנה את {whole}.")


def set_obj_en(name, what, whole):
    return (f"Add the setter {name}, which keeps a copy of the {what} it gets: a new object with the same values. "
            f"A change in the given object, after the call, does not change the {whole}.")


def helper_he(decl, what, fem=False):
    return (f"הוסיפו את שיטת העזר {c(decl)}, שבודקת אם {what} {'חוקית' if fem else 'חוקי'}. זו שיטת עזר, ולכן היא פרטית – "
            f"{c('private')}: אפשר לזמן אותה רק מתוך המחלקה שבה היא כתובה.")


def helper_en(decl, what):
    return (f"Add the helper method {decl}, which checks whether {what} is valid. It is a helper method, so it is "
            "private: it can be called only from inside its class.")


EX = [
    # ── level 1 ──
    dict(
        cls="Ticket", story="Ticket", changed={"Ticket(String, int, int, double)": "use the helper method"}, same_result=["Ticket(String, int, int, double)"], level=1, helpers="declare", **given("Seat"),
        title_he="כרטיס להצגה", title_en="Ticket",
        represents_he="כרטיס להצגה בתיאטרון", represents_en="a ticket to a show in a theatre",
        desc_he=f"לכרטיס יש שם הצגה, מושב (אובייקט מהמחלקה {c('Seat')}) ומחיר. מחיר חוקי הוא לפחות "
                f"{c('MIN_PRICE')}.",
        desc_en="A ticket has the name of the show, a seat (an object of the class Seat) and a price. A valid price "
                "is at least MIN_PRICE.",
        reqs_he=[helper_he("validPrice(double price)", "המחיר"),
                 f"עדכנו את הבנאי הקיים, כך שיבדוק את המחיר בעזרת שיטת העזר.",
                 f"הוסיפו בנאי שמקבל שם הצגה, מושב (אובייקט מהמחלקה {c('Seat')}) ומחיר. הבנאי שומר עותק של המושב. "
                 f"מחיר לא חוקי מוחלף ב- {c('DEF_PRICE')}. היעזרו בשיטת העזר.",
                 set_he("setShow", "שם ההצגה"),
                 set_obj_he("setSeat", "המושב", "הכרטיס"),
                 set_valid_he("setPrice", "המחיר") + " היעזרו בשיטת העזר."],
        reqs_en=[helper_en("validPrice(double price)", "the price"),
                 "Update the existing constructor, so that it checks the price with the helper method.",
                 "Add a constructor that gets the name of the show, a seat (an object of the class Seat) and a price. "
                 "The constructor keeps a copy of the seat. An invalid price is replaced by DEF_PRICE. Use the helper "
                 "method.",
                 set_en("setShow", "the name of the show"),
                 set_obj_en("setSeat", "seat", "ticket"),
                 set_valid_en("setPrice", "the price") + " Use the helper method."],
        steps=[
               'Ticket t1 = new Ticket("Hamlet", 5, 12, 120.5)',
               't1.setShow("Lear")',
               "t1.setPrice(20.0)",
               ("t1.toString()", '"Lear: row 5 seat 12, price 20.0"'),
               "t1.setPrice(19.9)",
               ("t1.getPrice()", "20.0"),
               "Seat s1 = new Seat(30, 40)",
               "t1.setSeat(s1)",
               "s1.setNumber(1)",
               ("s1.toString()", '"row 30 seat 1"'),
               ("t1.toString()", '"Lear: row 30 seat 40, price 20.0"'),
               "Seat s2 = new Seat(5, 12)",
               'Ticket t2 = new Ticket("Hamlet", s2, 120.5)',
               ("t2.toString()", '"Hamlet: row 5 seat 12, price 120.5"'),
               "s2.setRow(9)",
               ("s2.toString()", '"row 9 seat 12"'),
               ("t2.toString()", '"Hamlet: row 5 seat 12, price 120.5"'),
               'Ticket t3 = new Ticket("Macbeth", s2, 10.0)',
               ("t3.toString()", '"Macbeth: row 9 seat 12, price 100.0"'),
               'Ticket t4 = new Ticket("Othello", s1, 20.0)',
               ("t4.toString()", '"Othello: row 30 seat 1, price 20.0"'),
               "t4.setPrice(150.0)",
               ("t4.getPrice()", "150.0"),
               ("t1.toString()", '"Lear: row 30 seat 40, price 20.0"')],
        examples=list(range(17)),
    ),
    dict(
        cls="Beacon", level=1, focused=True, **given("Point"),
        changed={"setPlace(Point)": "a change in the given point after the call also moves the beacon"},
        title_he="משואה על מפה", title_en="Beacon",
        represents_he="משואה שמסומנת על מפה", represents_en="a beacon marked on a map",
        desc_he=f"למשואה יש שם ומקום על המפה (אובייקט מהמחלקה {c('Point')}). במחלקה {c('Point')} יש בנאי העתקה. "
                f"המחלקה {c('Beacon')} כתובה, אבל השיטה הקובעת {c('setPlace')} שומרת את הנקודה שהתקבלה עצמה. לכן מי "
                "שמשנה את הנקודה אחרי הזימון מזיז גם את המשואה.",
        desc_en="A beacon has a name and a place on the map (an object of the class Point). The class Point has a "
                "copy constructor. The class Beacon is written, but the setter setPlace keeps the given point itself. "
                "So whoever changes the point after the call also moves the beacon.",
        reqs_he=[f"תקנו את השיטה הקובעת {c('setPlace')}, כך שתשמור עותק של הנקודה: אובייקט חדש עם אותם ערכים.",
                 "אל תשנו את שאר המחלקה."],
        reqs_en=["Correct the setter setPlace, so that it keeps a copy of the point: a new object with the same "
                 "values.",
                 "Do not change the rest of the class."],
        steps=['Beacon b1 = new Beacon("North", 30, 45)',
               ("b1.toString()", '"North (30, 45)"'),
               "Point p1 = new Point(10, 20)",
               "b1.setPlace(p1)",
               ("b1.toString()", '"North (10, 20)"'),
               "p1.setX(80)",
               ("p1.toString()", '"(80, 20)"'),
               ("b1.toString()", '"North (10, 20)"'),
               "p1.setY(2)",
               ("b1.getPlace().toString()", '"(10, 20)"'),
               'Beacon b2 = new Beacon("South", 0, 100)',
               "b2.setPlace(p1)",
               ("b2.toString()", '"South (80, 2)"'),
               ("b1.toString()", '"North (10, 20)"')],
        examples=list(range(8)),
    ),
    # ── level 2 ──
    dict(
        cls="Product", story="Product", changed={"Product(String, int, int, int)": "use the helper method"}, same_result=["Product(String, int, int, int)"], level=2, **given("Money"),
        title_he="מוצר בחנות", title_en="Product",
        represents_he="מוצר בחנות", represents_en="a product in a shop",
        desc_he=f"למוצר יש שם, מחיר (אובייקט מהמחלקה {c('Money')}) וכמות במלאי. כמות חוקית היא בין "
                f"{c('MIN_STOCK')} ל- {c('MAX_STOCK')}.",
        desc_en="A product has a name, a price (an object of the class Money) and a quantity in stock. A valid "
                "quantity is between MIN_STOCK and MAX_STOCK.",
        reqs_he=[f"הוסיפו בנאי שמקבל שם, מחיר (אובייקט מהמחלקה {c('Money')}) וכמות. הבנאי מפעיל את הבנאי הקיים "
                 f"בעזרת {c('this(...)')}, ומעביר לו את השקלים ואת האגורות של המחיר.",
                 set_he("setName", "שם המוצר"),
                 set_obj_he("setPrice", "המחיר", "המוצר"),
                 set_valid_he("setStock", "הכמות במלאי"),
                 helper_he("validStock(int stock)", "הכמות", fem=True) + f" השיטה {c('setStock')} נעזרת בה.",
                 f"עדכנו את הבנאי הקיים, כך שיבדוק את הכמות בעזרת שיטת העזר."],
        reqs_en=["Add a constructor that gets a name, a price (an object of the class Money) and a quantity. The "
                 "constructor calls the existing constructor with this(...), and passes it the shekels and the "
                 "agorot of the price.",
                 set_en("setName", "the name of the product"),
                 set_obj_en("setPrice", "price", "product"),
                 set_valid_en("setStock", "the quantity in stock"),
                 helper_en("validStock(int stock)", "the quantity") + " The method setStock uses it.",
                 "Update the existing constructor, so that it checks the quantity with the helper method."],
        steps=[
               'Product p1 = new Product("Milk", 6, 90, 40)',
               'p1.setName("Cream")',
               "p1.setStock(500)",
               ("p1.toString()", '"Cream 6.90 (stock 500)"'),
               "p1.setStock(501)",
               ("p1.getStock()", "500"),
               "Money m1 = new Money(12, 5)",
               "p1.setPrice(m1)",
               "m1.setAgorot(99)",
               ("m1.toString()", '"12.99"'),
               ("p1.toString()", '"Cream 12.05 (stock 500)"'),
               "Money m2 = new Money(6, 90)",
               'Product p2 = new Product("Milk", m2, 40)',
               ("p2.toString()", '"Milk 6.90 (stock 40)"'),
               "m2.setShekels(9)",
               ("m2.toString()", '"9.90"'),
               ("p2.toString()", '"Milk 6.90 (stock 40)"'),
               "p1.setStock(0)",
               ("p1.getStock()", "0"),
               "p1.setStock(-1)",
               ("p1.getStock()", "0"),
               'Product p3 = new Product("Bread", m2, 600)',
               ("p3.toString()", '"Bread 9.90 (stock 10)"'),
               'Product p4 = new Product("Salt", m1, 0)',
               ("p4.toString()", '"Salt 12.99 (stock 0)"'),
               ("p1.toString()", '"Cream 12.05 (stock 0)"')],
        examples=list(range(17)),
    ),
    dict(
        cls="Rental", story="Rental", changed={"Rental(String, int, int, int, int)": "use the helper method"}, same_result=["Rental(String, int, int, int, int)"], level=2, **given("CalDate"),
        title_he="השכרת ציוד", title_en="Rental",
        represents_he="השכרה של פריט ציוד", represents_en="the rental of an item of equipment",
        desc_he=f"להשכרה יש שם פריט, תאריך התחלה (אובייקט מהמחלקה {c('CalDate')}) ומספר ימים. מספר ימים חוקי הוא "
                f"בין {c('MIN_DAYS')} ל- {c('MAX_DAYS')}.",
        desc_en="A rental has the name of an item, a start date (an object of the class CalDate) and a number of "
                "days. A valid number of days is between MIN_DAYS and MAX_DAYS.",
        reqs_he=[helper_he("validDays(int days)", "מספר הימים"),
                 f"עדכנו את הבנאי הקיים, כך שיבדוק את מספר הימים בעזרת שיטת העזר.",
                 f"הוסיפו בנאי שמקבל שם פריט, תאריך התחלה (אובייקט מהמחלקה {c('CalDate')}) ומספר ימים. הבנאי שומר "
                 f"עותק של התאריך. מספר ימים לא חוקי מוחלף ב- {c('DEF_DAYS')}. היעזרו בשיטת העזר.",
                 set_he("setItem", "שם הפריט"),
                 set_obj_he("setStart", "תאריך ההתחלה", "ההשכרה"),
                 set_valid_he("setDays", "מספר הימים") + " היעזרו בשיטת העזר."],
        reqs_en=[helper_en("validDays(int days)", "the number of days"),
                 "Update the existing constructor, so that it checks the number of days with the helper method.",
                 "Add a constructor that gets the name of an item, a start date (an object of the class CalDate) and "
                 "a number of days. The constructor keeps a copy of the date. An invalid number of days is replaced "
                 "by DEF_DAYS. Use the helper method.",
                 set_en("setItem", "the name of the item"),
                 set_obj_en("setStart", "start date", "rental"),
                 set_valid_en("setDays", "the number of days") + " Use the helper method."],
        steps=[
               'Rental r1 = new Rental("Bike", 5, 3, 2027, 3)',
               'r1.setItem("Kayak")',
               "r1.setDays(30)",
               ("r1.toString()", '"Kayak from 05/03/2027 for 30 days"'),
               "r1.setDays(31)",
               ("r1.getDays()", "30"),
               "CalDate d1 = new CalDate(1, 12, 2028)",
               "r1.setStart(d1)",
               "d1.setMonth(2)",
               ("d1.toString()", '"01/02/2028"'),
               ("r1.toString()", '"Kayak from 01/12/2028 for 30 days"'),
               "CalDate d2 = new CalDate(5, 3, 2027)",
               'Rental r2 = new Rental("Bike", d2, 3)',
               ("r2.toString()", '"Bike from 05/03/2027 for 3 days"'),
               "d2.setDay(20)",
               ("d2.toString()", '"20/03/2027"'),
               ("r2.toString()", '"Bike from 05/03/2027 for 3 days"'),
               "r1.setDays(1)",
               ("r1.toString()", '"Kayak from 01/12/2028 for 1 day"'),
               "r1.setDays(0)",
               ("r1.getDays()", "1"),
               'Rental r3 = new Rental("Tent", d2, 0)',
               ("r3.toString()", '"Tent from 20/03/2027 for 7 days"'),
               'Rental r4 = new Rental("Sled", d1, 1)',
               ("r4.toString()", '"Sled from 01/02/2028 for 1 day"'),
               'Rental r5 = new Rental("Boat", d1, 31)',
               ("r5.getDays()", "7"),
               'Rental r6 = new Rental("Ski", d2, 30)',
               ("r6.getDays()", "30"),
               ("r1.toString()", '"Kayak from 01/12/2028 for 1 day"')],
        examples=list(range(17)),
    ),
    dict(
        cls="Gadget", level=2, focused=True, **given("Version"),
        changed={"Gadget(String, Version)": "a change in the given version after the call also changes the gadget"},
        title_he="מכשיר חכם", title_en="Gadget",
        represents_he="מכשיר חכם עם גרסת תוכנה", represents_en="a smart gadget with a software version",
        desc_he=f"למכשיר יש שם וגרסת תוכנה (אובייקט מהמחלקה {c('Version')}). במחלקה {c('Version')} אין בנאי העתקה, "
                f"ולכן עותק נבנה בעזרת הבנאי שלה ושיטות האחזור {c('getMajor')}, {c('getMinor')} ו- {c('getPatch')}. "
                f"המחלקה {c('Gadget')} כתובה, אבל הבנאי שומר את הגרסה שהתקבלה עצמה, וחסרות בה שיטת אחזור ושיטה קובעת של הגרסה.",
        desc_en="A gadget has a name and a software version (an object of the class Version). The class Version has "
                "no copy constructor, so a copy is built with its constructor and the getters getMajor, getMinor and "
                "getPatch. The class Gadget is written, but the constructor keeps the given version itself, and the "
                "getter and the setter of the version are missing.",
        reqs_he=[f"תקנו את הבנאי, כך שישמור עותק של הגרסה: אובייקט חדש עם אותם ערכים.",
                 f"הוסיפו את שיטת האחזור {c('getVersion')}, שמחזירה עותק של הגרסה. שינוי של האובייקט שהוחזר לא משנה את המכשיר.",
                 set_obj_he("setVersion", "הגרסה", "המכשיר", fem=True),
                 "אל תשנו את שאר המחלקה."],
        reqs_en=["Correct the constructor, so that it keeps a copy of the version: a new object with the same values.",
                 "Add the getter getVersion, which returns a copy of the version. A change in the returned object "
                 "does not change the gadget.",
                 set_obj_en("setVersion", "version", "gadget"),
                 "Do not change the rest of the class."],
        steps=["Version v1 = new Version(2, 10, 3)",
               'Gadget g1 = new Gadget("Watch", v1)',
               ("g1.toString()", '"Watch v2.10.3"'),
               "v1.setMinor(11)",
               ("v1.toString()", '"2.11.3"'),
               ("g1.toString()", '"Watch v2.10.3"'),
               "Version v2 = new Version(4, 1, 7)",
               "g1.setVersion(v2)",
               ("g1.toString()", '"Watch v4.1.7"'),
               "v2.setMajor(5)",
               ("v2.toString()", '"5.1.7"'),
               ("g1.toString()", '"Watch v4.1.7"'),
               "v2.setPatch(9)",
               "Version v3 = g1.getVersion()",
               ("v3.toString()", '"4.1.7"'),
               "v3.setMinor(6)",
               ("g1.getVersion().toString()", '"4.1.7"'),
               'Gadget g2 = new Gadget("Phone", v2)',
               ("g2.toString()", '"Phone v5.1.9"'),
               "v1.setMajor(8)",
               ("g1.toString()", '"Watch v4.1.7"'),
               ("g2.toString()", '"Phone v5.1.9"')],
        examples=list(range(12)),
    ),
    # ── level 3 ──
    dict(
        cls="Move", story="Move", level=3, **given("Square"),
        title_he="מהלך בשחמט", title_en="Move",
        represents_he="מהלך של כלי על לוח שחמט", represents_en="a move of a piece on a chess board",
        desc_he=f"למהלך יש שם כלי, משבצת מוצא ומשבצת יעד (שתיהן אובייקטים מהמחלקה {c('Square')}).",
        desc_en="A move has the name of a piece, a from square and a to square (both objects of the class Square).",
        reqs_he=[f"הוסיפו בנאי שמקבל שם כלי, משבצת מוצא ומשבצת יעד (אובייקטים מהמחלקה {c('Square')}). הבנאי מפעיל "
                 f"את הבנאי הקיים בעזרת {c('this(...)')}.",
                 set_he("setPiece", "שם הכלי"),
                 set_obj_he("setFrom", "משבצת המוצא", "המהלך", fem=True),
                 set_obj_he("setTo", "משבצת היעד", "המהלך", fem=True)],
        reqs_en=["Add a constructor that gets the name of a piece, a from square and a to square (objects of the "
                 "class Square). The constructor calls the existing constructor with this(...).",
                 set_en("setPiece", "the name of the piece"),
                 set_obj_en("setFrom", "from square", "move"),
                 set_obj_en("setTo", "to square", "move")],
        steps=[
               "Move m1 = new Move(\"Knight\", 'g', 1, 'f', 3)",
               "Square a = new Square('e', 4)",
               "m1.setFrom(a)",
               ("m1.toString()", '"Knight e4-f3"'),
               "a.setColumn('d')",
               ("a.toString()", '"d4"'),
               ("m1.toString()", '"Knight e4-f3"'),
               "Square b = new Square('b', 7)",
               "m1.setTo(b)",
               "b.setRow(8)",
               ("b.toString()", '"b8"'),
               ("m1.toString()", '"Knight e4-b7"'),
               'm1.setPiece("Bishop")',
               ("m1.toString()", '"Bishop e4-b7"'),
               "Square c = new Square('g', 1)",
               "Square d = new Square('f', 3)",
               'Move m2 = new Move("Rook", c, d)',
               ("m2.toString()", '"Rook g1-f3"'),
               "c.setRow(2)",
               ("m2.toString()", '"Rook g1-f3"'),
               "d.setColumn('h')",
               ("m2.toString()", '"Rook g1-f3"'),
               'Move m3 = new Move("Queen", b, a)',
               ("m3.getFrom().toString()", '"b8"'),
               ("m3.getTo().toString()", '"d4"'),
               ("m1.toString()", '"Bishop e4-b7"')],
        examples=list(range(22)),
    ),
    dict(
        cls="CardGuess", level=3, focused=True, **given("Card"),
        title_he="ניחוש קלף", title_en="CardGuess",
        represents_he="ניחוש של קלף במשחק", represents_en="a guess of a card in a game",
        desc_he=f"בניחוש יש שם שחקן, הקלף שהשחקן מנחש (אובייקט מהמחלקה {c('Card')}) ומספר נקודות שהשחקן מהמר עליהן. "
                f"מספר נקודות חוקי הוא בין {c('MIN_POINTS')} ל- {c('MAX_POINTS')}. במחלקה {c('Card')} יש בנאי העתקה. "
                f"המחלקה {c('CardGuess')} כתובה, כולל שיטת העזר {c('validPoints')}, וחסרים בה בנאי ושתי שיטות קובעות.",
        desc_en="A guess has the name of a player, the card the player guesses (an object of the class Card) and the number "
                "of points the player bets on. A valid number of points is between MIN_POINTS and MAX_POINTS. The class Card "
                "has a copy constructor. The class CardGuess is written, including the helper method validPoints, "
                "and a constructor and two setters are missing.",
        reqs_he=[f"הוסיפו בנאי שמקבל שם שחקן, קלף (אובייקט מהמחלקה {c('Card')}) ומספר נקודות. הבנאי מפעיל את "
                 f"הבנאי הקיים בעזרת {c('this(...)')}.",
                 set_obj_he("setCard", "הקלף", "הניחוש"),
                 set_valid_he("setPoints", "מספר הנקודות") + " היעזרו בשיטת העזר.",
                 "אל תשנו את שאר המחלקה."],
        reqs_en=["Add a constructor that gets the name of a player, a card (an object of the class Card) and a number "
                 "of points. The constructor calls the existing constructor with this(...).",
                 set_obj_en("setCard", "card", "guess"),
                 set_valid_en("setPoints", "the number of points") + " Use the helper method.",
                 "Do not change the rest of the class."],
        steps=[
               "CardGuess g1 = new CardGuess(\"Dana\", 12, 'H', 5)",
               "g1.setPoints(10)",
               "g1.setPoints(11)",
               ("g1.getPoints()", "10"),
               "Card c1 = new Card(7, 'S')",
               "g1.setCard(c1)",
               "c1.setSuit('C')",
               ("c1.toString()", '"7 of C"'),
               ("g1.toString()", '"Dana: 7 of S (10 points)"'),
               "Card c2 = new Card(12, 'H')",
               'CardGuess g2 = new CardGuess("Omer", c2, 5)',
               ("g2.toString()", '"Omer: Q of H (5 points)"'),
               "c2.setValue(3)",
               ("c2.toString()", '"3 of H"'),
               ("g2.toString()", '"Omer: Q of H (5 points)"'),
               "g1.setPoints(1)",
               ("g1.getPoints()", "1"),
               "g1.setPoints(0)",
               ("g1.getPoints()", "1"),
               'CardGuess g3 = new CardGuess("Noa", c1, 0)',
               ("g3.toString()", '"Noa: 7 of C (5 points)"'),
               'CardGuess g4 = new CardGuess("Lior", c2, 11)',
               ("g4.toString()", '"Lior: 3 of H (5 points)"'),
               'CardGuess g5 = new CardGuess("Yael", c2, 10)',
               ("g5.getPoints()", "10"),
               ("g1.toString()", '"Dana: 7 of S (1 points)"')],
        examples=list(range(15)),
    ),
]
