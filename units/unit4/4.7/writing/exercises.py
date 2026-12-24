# Chapter 4.7 — A Composite Class: the writing exercises (tools/writing4/build.py).
# Four story questions (a composite class that starts here and continues in 4.8-4.12) and three
# focused questions (the composite class is given in start/, the student writes or corrects members).
# The base classes are given (given/, an exact copy of 4.6/stories). The constructor gets primitive
# values and creates the attribute with new. The only check is toString (no getters of the composite
# class yet, unit4_shared.md 3).
CHAPTER = dict(
    keyword="compositeClass",
    chapter="4.7",
    topic_he="מחלקה מורכבת",
    topic_en="A Composite Class",
    forbidden=["equals", "this"],
    forbidden_re=[r"\bget[A-Z]", r"\bset[A-Z]"],
)


def c(code):
    return f'<code dir="ltr">{code}</code>'


TOSTRING = c("toString")
FIELDS_HE = "הגדירו את התכונות."
FIELDS_EN = "Define the fields."
NEW_HE = "הבנאי יוצר בעזרת " + c("new") + " את האובייקטים שבתכונות. אל תשנו את המחלקה הנתונה."
NEW_EN = "The constructor creates the objects in the fields with new. Do not change the given class."

# what the student needs from a given class: the range constants, the constructor and toString
SHOW = {
    "Seat": ["MIN_ROW", "MAX_ROW", "DEF_ROW", "MIN_NUMBER", "MAX_NUMBER", "DEF_NUMBER",
             "Seat(int, int)", "toString()"],
    "Money": ["MIN_SHEKELS", "DEF_SHEKELS", "MIN_AGOROT", "MAX_AGOROT", "DEF_AGOROT",
              "Money(int, int)", "toString()"],
    "CalDate": ["MIN_DAY", "MAX_DAY", "DEF_DAY", "MIN_MONTH", "MAX_MONTH", "DEF_MONTH", "MIN_YEAR",
                "DEF_YEAR", "CalDate(int, int, int)", "toString()"],
    "Square": ["MIN_COLUMN", "MAX_COLUMN", "DEF_COLUMN", "MIN_ROW", "MAX_ROW", "DEF_ROW",
               "Square(char, int)", "toString()"],
    "Point": ["MIN_COORD", "MAX_COORD", "DEF_COORD", "Point(int, int)", "toString()"],
    "Version": ["MIN_PART", "MAX_PART", "DEF_PART", "Version(int, int, int)", "toString()"],
    "Card": ["MIN_VALUE", "MAX_VALUE", "DEF_VALUE", "CLUBS", "DIAMONDS", "HEARTS", "SPADES", "DEF_SUIT",
             "Card(int, char)", "toString()"],
}


def given(*names):
    return dict(given=list(names), given_show={g: SHOW[g] for g in names})


EX = [
    # ── level 1: fields and declarations given ──
    dict(
        cls="Ticket", story="Ticket", level=1, **given("Seat"),
        title_he="כרטיס להצגה", title_en="Ticket",
        represents_he="כרטיס להצגה בתיאטרון", represents_en="a ticket to a show in a theatre",
        desc_he=f"לכרטיס יש שם הצגה, מושב (אובייקט מהמחלקה {c('Seat')}) ומחיר.",
        desc_en="A ticket has the name of the show, a seat (an object of the class Seat) and a price.",
        reqs_he=[f"בנאי שמקבל את שם ההצגה {c('show')}, מספר שורה {c('row')}, מספר מושב {c('number')} ומחיר "
                 f"{c('price')}. הבנאי יוצר את המושב מהשורה ומהמספר. מחיר נמוך מ- {c('MIN_PRICE')} מוחלף "
                 f"ב- {c('DEF_PRICE')}.",
                 NEW_HE,
                 f"השיטה {TOSTRING}, שמחזירה מחרוזת כמו {c('Hamlet: row 5 seat 12, price 120.5')}."],
        reqs_en=["A constructor that gets the name of the show (show), a row number (row), a seat number "
                 "(number) and a price (price). The constructor creates the seat from the row and the number. "
                 "A price lower than MIN_PRICE is replaced with DEF_PRICE.",
                 NEW_EN,
                 "The method toString, which returns a string such as: Hamlet: row 5 seat 12, price 120.5"],
        steps=['Ticket t1 = new Ticket("Hamlet", 5, 12, 120.5)',
               ("t1.toString()", '"Hamlet: row 5 seat 12, price 120.5"'),
               # the seat is not valid; the price is on the boundary
               'Ticket t2 = new Ticket("Lear", 31, 41, 20.0)',
               ("t2.toString()", '"Lear: row 1 seat 1, price 20.0"'),
               # the seat on the upper boundaries; the price just below the boundary
               'Ticket t3 = new Ticket("Lear", 30, 40, 19.5)',
               ("t3.toString()", '"Lear: row 30 seat 40, price 100.0"'),
               # the first object again: fails when the fields are static
               ("t1.toString()", '"Hamlet: row 5 seat 12, price 120.5"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="Frame", level=1, focused=True, **given("Point"),
        title_he="מסגרת על המסך", title_en="Frame",
        represents_he="מסגרת מלבנית על המסך", represents_en="a rectangular frame on the screen",
        desc_he=f"למסגרת יש שם, פינה שמאלית עליונה (אובייקט מהמחלקה {c('Point')}), רוחב וגובה. התכונות, הקבועים "
                f"והשיטה {TOSTRING} כבר כתובים.",
        desc_en="A frame has a name, a top left corner (an object of the class Point), a width and a height. "
                "The fields, the constants and the method toString are given.",
        reqs_he=[f"כתבו את הבנאי, שמקבל שם {c('name')}, את שיעורי הפינה {c('x')} ו- {c('y')}, רוחב "
                 f"{c('width')} וגובה {c('height')}. הבנאי יוצר את הפינה מהשיעורים.",
                 f"רוחב או גובה מחוץ לטווח {c('MIN_SIZE')} עד {c('MAX_SIZE')} מוחלף ב- {c('DEF_SIZE')}. "
                 "כל אחד מהם נבדק בנפרד.",
                 NEW_HE],
        reqs_en=["Write the constructor, which gets a name (name), the coordinates of the corner (x and y), a "
                 "width (width) and a height (height). The constructor creates the corner from the coordinates.",
                 "A width or a height outside the range MIN_SIZE to MAX_SIZE is replaced with DEF_SIZE. Each of "
                 "them is checked separately.",
                 NEW_EN],
        steps=['Frame f1 = new Frame("Logo", 3, 7, 20, 10)',
               ("f1.toString()", '"Logo at (3, 7), 20 x 10"'),
               # the corner is not valid; the width just below the range, the height on the boundary
               'Frame f2 = new Frame("Logo", -1, 101, 0, 100)',
               ("f2.toString()", '"Logo at (0, 0), 10 x 100"'),
               # the width just above the range, the height on the lower boundary
               'Frame f3 = new Frame("Menu", 100, 0, 101, 1)',
               ("f3.toString()", '"Menu at (100, 0), 10 x 1"'),
               # the width on the upper boundary, the height just below the range
               'Frame f4 = new Frame("Menu", 0, 100, 100, 0)',
               ("f4.toString()", '"Menu at (0, 100), 100 x 10"'),
               'Frame f5 = new Frame("Menu", 0, 100, 1, 101)',
               ("f5.toString()", '"Menu at (0, 100), 1 x 10"'),
               ("f1.toString()", '"Logo at (3, 7), 20 x 10"')],
        examples=[0, 1, 2, 3],
    ),
    # ── level 2: declarations given ──
    dict(
        cls="Product", story="Product", level=2, **given("Money"),
        title_he="מוצר בחנות", title_en="Product",
        represents_he="מוצר בחנות", represents_en="a product in a shop",
        desc_he=f"למוצר יש שם, מחיר (אובייקט מהמחלקה {c('Money')}) וכמות במלאי.",
        desc_en="A product has a name, a price (an object of the class Money) and a quantity in stock.",
        reqs_he=[FIELDS_HE,
                 f"בנאי שמקבל שם {c('name')}, את המחיר בשקלים {c('shekels')} ובאגורות {c('agorot')}, וכמות "
                 f"במלאי {c('stock')}. הבנאי יוצר את המחיר מהשקלים ומהאגורות.",
                 f"כמות מחוץ לטווח {c('MIN_STOCK')} עד {c('MAX_STOCK')} מוחלפת ב- {c('DEF_STOCK')}.",
                 NEW_HE,
                 f"השיטה {TOSTRING}, שמחזירה מחרוזת כמו {c('Milk 6.90 (stock 40)')}."],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a name (name), the price in shekels (shekels) and agorot (agorot), and "
                 "a quantity in stock (stock). The constructor creates the price from the shekels and the agorot.",
                 "A quantity outside the range MIN_STOCK to MAX_STOCK is replaced with DEF_STOCK.",
                 NEW_EN,
                 "The method toString, which returns a string such as: Milk 6.90 (stock 40)"],
        steps=['Product p1 = new Product("Milk", 6, 90, 40)',
               ("p1.toString()", '"Milk 6.90 (stock 40)"'),
               # the stock on the lower boundary
               'Product p2 = new Product("Bread", 8, 5, 0)',
               ("p2.toString()", '"Bread 8.05 (stock 0)"'),
               # the agorot are not valid; the stock on the upper boundary
               'Product p3 = new Product("Rice", 12, 150, 500)',
               ("p3.toString()", '"Rice 12.00 (stock 500)"'),
               # the shekels are not valid; the stock just below the range
               'Product p4 = new Product("Oil", -3, 99, -1)',
               ("p4.toString()", '"Oil 0.99 (stock 10)"'),
               # the stock just above the range
               'Product p5 = new Product("Oil", 7, 99, 501)',
               ("p5.toString()", '"Oil 7.99 (stock 10)"'),
               ("p1.toString()", '"Milk 6.90 (stock 40)"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="Rental", story="Rental", level=2, **given("CalDate"),
        title_he="השכרת ציוד", title_en="Rental",
        represents_he="השכרה של פריט ציוד", represents_en="the rental of an item of equipment",
        desc_he=f"להשכרה יש שם פריט, תאריך התחלה (אובייקט מהמחלקה {c('CalDate')}) ומספר ימים.",
        desc_en="A rental has the name of an item, a start date (an object of the class CalDate) and a number "
                "of days.",
        reqs_he=[FIELDS_HE,
                 f"בנאי שמקבל שם פריט {c('item')}, את תאריך ההתחלה ביום {c('day')}, בחודש {c('month')} ובשנה "
                 f"{c('year')}, ומספר ימים {c('days')}. הבנאי יוצר את התאריך מהיום, מהחודש ומהשנה.",
                 f"מספר ימים מחוץ לטווח {c('MIN_DAYS')} עד {c('MAX_DAYS')} מוחלף ב- {c('DEF_DAYS')}.",
                 NEW_HE,
                 f"השיטה {TOSTRING}, שמחזירה מחרוזת כמו {c('Bike from 05/03/2027 for 3 days')}. כשמספר הימים "
                 f"הוא 1 המחרוזת מסתיימת ב- {c('for 1 day')}."],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets the name of an item (item), the start date as a day (day), a month "
                 "(month) and a year (year), and a number of days (days). The constructor creates the date from "
                 "the day, the month and the year.",
                 "A number of days outside the range MIN_DAYS to MAX_DAYS is replaced with DEF_DAYS.",
                 NEW_EN,
                 "The method toString, which returns a string such as: Bike from 05/03/2027 for 3 days. When the "
                 "number of days is 1 the string ends with: for 1 day"],
        steps=['Rental r1 = new Rental("Bike", 5, 3, 2027, 3)',
               ("r1.toString()", '"Bike from 05/03/2027 for 3 days"'),
               # the days on the lower boundary
               'Rental r2 = new Rental("Tent", 3, 5, 2027, 1)',
               ("r2.toString()", '"Tent from 03/05/2027 for 1 day"'),
               # the date is not valid; the days on the upper boundary
               'Rental r3 = new Rental("Kayak", 31, 13, 1999, 30)',
               ("r3.toString()", '"Kayak from 01/01/2000 for 30 days"'),
               # the days just below the range
               'Rental r4 = new Rental("Kayak", 30, 12, 2000, 0)',
               ("r4.toString()", '"Kayak from 30/12/2000 for 7 days"'),
               # the days just above the range
               'Rental r5 = new Rental("Kayak", 1, 1, 2000, 31)',
               ("r5.toString()", '"Kayak from 01/01/2000 for 7 days"'),
               ("r1.toString()", '"Bike from 05/03/2027 for 3 days"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="App", level=2, focused=True, **given("Version"),
        changed={"App(String, int, int, int, int)": "this constructor does not keep the values as required"},
        title_he="אפליקציה", title_en="App",
        represents_he="אפליקציה בטלפון", represents_en="an app on a phone",
        desc_he=f"לאפליקציה יש שם, גרסה (אובייקט מהמחלקה {c('Version')}) וגודל במגה-בייט. המחלקה כתובה, אבל "
                "הבנאי שלה לא עובד כנדרש.",
        desc_en="An app has a name, a version (an object of the class Version) and a size in megabytes. The "
                "class is written, but its constructor does not work as required.",
        reqs_he=[f"הבנאי מקבל שם {c('name')}, את שלושת חלקי הגרסה {c('major')}, {c('minor')} ו- {c('patch')}, "
                 f"וגודל {c('size')}. הוא צריך ליצור את הגרסה מהחלקים, כך ש- {TOSTRING} תחזיר מחרוזת כמו "
                 f"{c('Waze 4.12.1 (85 MB)')}.",
                 f"גודל קטן מ- {c('MIN_SIZE')} מוחלף ב- {c('DEF_SIZE')}.",
                 "מצאו את הטעויות בבנאי ותקנו אותן. אל תשנו את שאר המחלקה."],
        reqs_en=["The constructor gets a name (name), the three parts of the version (major, minor and patch) and "
                 "a size (size). It should create the version from the parts, so that toString returns a string "
                 "such as: Waze 4.12.1 (85 MB)",
                 "A size lower than MIN_SIZE is replaced with DEF_SIZE.",
                 "Find the mistakes in the constructor and correct them. Do not change the rest of the class."],
        steps=['App a1 = new App("Waze", 4, 12, 1, 85)',
               ("a1.toString()", '"Waze 4.12.1 (85 MB)"'),
               # the major part is not valid; the size just below the boundary
               'App a2 = new App("Waze", 100, 99, 0, 0)',
               ("a2.toString()", '"Waze 0.99.0 (50 MB)"'),
               # the size on the boundary
               'App a3 = new App("Maps", 0, 0, 0, 1)',
               ("a3.toString()", '"Maps 0.0.0 (1 MB)"'),
               'App a4 = new App("Maps", 1, 2, 3, -5)',
               ("a4.toString()", '"Maps 1.2.3 (50 MB)"'),
               ("a1.toString()", '"Waze 4.12.1 (85 MB)"')],
        examples=[0, 1, 2, 3],
    ),
    # ── level 3: only the class header ──
    dict(
        cls="Move", story="Move", level=3, **given("Square"),
        title_he="מהלך בשחמט", title_en="Move",
        represents_he="מהלך של כלי על לוח שחמט", represents_en="a move of a piece on a chess board",
        desc_he=f"למהלך יש שם כלי, משבצת מוצא ומשבצת יעד (שתיהן אובייקטים מהמחלקה {c('Square')}).",
        desc_en="A move has the name of a piece, a from square and a to square (both objects of the class Square).",
        reqs_he=[FIELDS_HE,
                 f"בנאי שמקבל שם כלי {c('piece')}, את משבצת המוצא בעמודה {c('fromColumn')} ובשורה "
                 f"{c('fromRow')}, ואת משבצת היעד בעמודה {c('toColumn')} ובשורה {c('toRow')}. הבנאי יוצר את "
                 "שתי המשבצות.",
                 NEW_HE,
                 f"השיטה {TOSTRING}, שמחזירה מחרוזת כמו {c('Knight g1-f3')}: שם הכלי, משבצת המוצא, מקף ומשבצת "
                 "היעד."],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets the name of a piece (piece), the from square as a column (fromColumn) and "
                 "a row (fromRow), and the to square as a column (toColumn) and a row (toRow). The constructor "
                 "creates the two squares.",
                 NEW_EN,
                 "The method toString, which returns a string such as: Knight g1-f3 - the name of the piece, the "
                 "from square, a hyphen and the to square."],
        steps=["Move m1 = new Move(\"Knight\", 'g', 1, 'f', 3)",
               ("m1.toString()", '"Knight g1-f3"'),
               # the from square is not valid
               "Move m2 = new Move(\"Rook\", 'z', 9, 'h', 8)",
               ("m2.toString()", '"Rook a1-h8"'),
               # the to square is not valid
               "Move m3 = new Move(\"Rook\", 'a', 0, 'i', 5)",
               ("m3.toString()", '"Rook a1-a5"'),
               # both squares on the boundaries
               "Move m4 = new Move(\"Queen\", 'h', 8, 'a', 1)",
               ("m4.toString()", '"Queen h8-a1"'),
               ("m1.toString()", '"Knight g1-f3"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="Hand", level=3, focused=True, **given("Card"),
        title_he="יד במשחק קלפים", title_en="Hand",
        represents_he="את שני הקלפים שבידו של שחקן", represents_en="the two cards in the hand of a player",
        desc_he=f"ליד יש שם שחקן, קלף ראשון וקלף שני (שניהם אובייקטים מהמחלקה {c('Card')}). התכונות כבר מוגדרות.",
        desc_en="A hand has the name of a player, a first card and a second card (both objects of the class Card). "
                "The fields are given.",
        reqs_he=[f"בנאי שמקבל שם שחקן {c('player')}, את הקלף הראשון בערך {c('value1')} ובצורה {c('suit1')}, "
                 f"ואת הקלף השני בערך {c('value2')} ובצורה {c('suit2')}. הבנאי יוצר את שני הקלפים.",
                 NEW_HE,
                 f"השיטה {TOSTRING}, שמחזירה מחרוזת כמו {c('Dana: Q of H, 7 of S')}: שם השחקן, נקודתיים, הקלף "
                 "הראשון, פסיק והקלף השני."],
        reqs_en=["A constructor that gets the name of a player (player), the first card as a value (value1) and a "
                 "suit (suit1), and the second card as a value (value2) and a suit (suit2). The constructor "
                 "creates the two cards.",
                 NEW_EN,
                 "The method toString, which returns a string such as: Dana: Q of H, 7 of S - the name of the "
                 "player, a colon, the first card, a comma and the second card."],
        steps=["Hand h1 = new Hand(\"Dana\", 12, 'H', 7, 'S')",
               ("h1.toString()", '"Dana: Q of H, 7 of S"'),
               # the first card is not valid (value and suit), the second card's value is not valid
               "Hand h2 = new Hand(\"Omer\", 14, 'X', 0, 'C')",
               ("h2.toString()", '"Omer: 1 of H, 1 of C"'),
               # the values on the boundaries
               "Hand h3 = new Hand(\"Omer\", 13, 'D', 1, 'S')",
               ("h3.toString()", '"Omer: K of D, 1 of S"'),
               ("h1.toString()", '"Dana: Q of H, 7 of S"')],
        examples=[0, 1, 2, 3],
    ),
]
