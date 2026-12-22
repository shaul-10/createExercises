# Chapter 4.1 — Classes and Objects: the writing exercises (tools/writing4/build.py).
# The only check in 4.1 is toString (no getters yet, unit4_shared.md 4.2).
# The question wording is composed by the tool (unit4_shared.md 4.10): represents, desc, reqs.
CHAPTER = dict(
    keyword="classObject",
    chapter="4.1",
    topic_he="מחלקות ואובייקטים",
    topic_en="Classes and Objects",
    forbidden=["equals", "this", "final", "static", "void"],
)

C_TOSTRING = '<code dir="ltr">toString</code>'
FIELDS_HE = "הגדירו את התכונות."
FIELDS_EN = "Define the fields."


EX = [
    # ── level 1: fields and declarations given ──
    dict(
        cls="Seat", story="Seat", level=1,
        title_he="מושב באולם", title_en="Seat",
        represents_he="מושב באולם תיאטרון", represents_en="a seat in a theatre hall",
        desc_he="מושב באולם מזוהה לפי מספר השורה ומספר המושב בשורה.",
        desc_en="A seat in a hall is identified by its row number and its seat number in the row.",
        reqs_he=['בנאי המקבל מספר שורה <code dir="ltr">row</code> ומספר מושב <code dir="ltr">number</code>, ומאתחל את תכונות האובייקט.',
                 f'השיטה {C_TOSTRING}, שמחזירה מחרוזת כמו <code dir="ltr">row 5 seat 12</code>.'],
        reqs_en=["A constructor that gets a row number (row) and a seat number (number), and initializes the fields of the object.",
                 "The method toString, which returns a string such as: row 5 seat 12"],
        steps=["Seat s1 = new Seat(5, 12)",
               ("s1.toString()", '"row 5 seat 12"'),
               "Seat s2 = new Seat(1, 3)",
               ("s2.toString()", '"row 1 seat 3"'),
               # the first object again: fails when the fields are static
               ("s1.toString()", '"row 5 seat 12"')],
        examples=[0, 1],
    ),
    dict(
        cls="Money", story="Money", level=1,
        title_he="סכום כסף", title_en="Money",
        represents_he="סכום כסף", represents_en="an amount of money",
        desc_he="סכום כסף נשמר כמספר שקלים ומספר אגורות (בין 0 ל-99).",
        desc_en="An amount of money is kept as shekels and agorot (0 to 99).",
        reqs_he=['בנאי המקבל מספר שקלים <code dir="ltr">shekels</code> ומספר אגורות <code dir="ltr">agorot</code>, ומאתחל את תכונות האובייקט.',
                 f"השיטה {C_TOSTRING}, שמחזירה את הסכום עם נקודה בין השקלים לאגורות, ותמיד שתי ספרות "
                 'אחרי הנקודה: 12 שקלים ו-5 אגורות הם <code dir="ltr">12.05</code>.'],
        reqs_en=["A constructor that gets a number of shekels (shekels) and a number of agorot (agorot), and initializes the fields of the object.",
                 "The method toString, which returns the amount with a point between the shekels and "
                 "the agorot, always with two digits after the point: 12 shekels and 5 agorot are 12.05"],
        steps=["Money m1 = new Money(12, 5)",
               ("m1.toString()", '"12.05"'),
               "Money m2 = new Money(7, 30)",
               ("m2.toString()", '"7.30"'),
               "Money m3 = new Money(0, 99)",
               ("m3.toString()", '"0.99"'),
               'Money m4 = new Money(20, 10)',
               ("m4.toString()", '"20.10"'),
               'Money m5 = new Money(3, 9)',
               ("m5.toString()", '"3.09"'),
               # the first object again: fails when the fields are static
               ("m1.toString()", '"12.05"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="Planet", level=1,
        title_he="כוכב לכת", title_en="Planet",
        represents_he="כוכב לכת", represents_en="a planet",
        desc_he="לכוכב לכת יש שם, מרחק מהשמש במיליוני קילומטרים (מספר ממשי) ומספר ירחים.",
        desc_en="A planet has a name, a distance from the sun in millions of km (a real number) "
                "and a number of moons.",
        reqs_he=['בנאי המקבל שם <code dir="ltr">name</code>, מרחק מהשמש <code dir="ltr">distance</code> ומספר ירחים <code dir="ltr">moons</code>, ומאתחל את תכונות האובייקט.',
                 f'השיטה {C_TOSTRING}, שמחזירה מחרוזת כמו <code dir="ltr">Mars: 227.9 million km, 2 moons</code>.'],
        reqs_en=["A constructor that gets a name (name), a distance from the sun (distance) and a number of moons (moons), and initializes the fields of the object.",
                 "The method toString, which returns a string such as: Mars: 227.9 million km, 2 moons"],
        steps=['Planet p1 = new Planet("Mars", 227.9, 2)',
               ("p1.toString()", '"Mars: 227.9 million km, 2 moons"'),
               'Planet p2 = new Planet("Jupiter", 778.5, 95)',
               ("p2.toString()", '"Jupiter: 778.5 million km, 95 moons"'),
               # the first object again: fails when the fields are static
               ("p1.toString()", '"Mars: 227.9 million km, 2 moons"')],
        examples=[0, 1],
    ),
    dict(
        cls="Smoothie", level=1,
        title_he="שייק פירות", title_en="Smoothie",
        represents_he="שייק פירות", represents_en="a fruit smoothie",
        desc_he="לשייק יש פרי, נפח במיליליטרים ומחיר בשקלים (מספר ממשי).",
        desc_en="A smoothie has a fruit, a volume in ml and a price in shekels (a real number).",
        reqs_he=['בנאי המקבל פרי <code dir="ltr">fruit</code>, נפח <code dir="ltr">volume</code> ומחיר <code dir="ltr">price</code>, ומאתחל את תכונות האובייקט.',
                 f'השיטה {C_TOSTRING}, שמחזירה מחרוזת כמו <code dir="ltr">banana 350 ml - 18.5 NIS</code>.'],
        reqs_en=["A constructor that gets a fruit (fruit), a volume (volume) and a price (price), and initializes the fields of the object.",
                 "The method toString, which returns a string such as: banana 350 ml - 18.5 NIS"],
        steps=['Smoothie s1 = new Smoothie("banana", 350, 18.5)',
               ("s1.toString()", '"banana 350 ml - 18.5 NIS"'),
               'Smoothie s2 = new Smoothie("mango", 500, 24.9)',
               ("s2.toString()", '"mango 500 ml - 24.9 NIS"'),
               # the first object again: fails when the fields are static
               ("s1.toString()", '"banana 350 ml - 18.5 NIS"')],
        examples=[0, 1],
    ),
    dict(
        cls="Sneaker", level=1,
        title_he="נעל ספורט", title_en="Sneaker",
        represents_he="נעל ספורט", represents_en="a sneaker",
        desc_he="לנעל ספורט יש מותג ומידה.",
        desc_en="A sneaker has a brand and a size.",
        reqs_he=['בנאי המקבל מותג <code dir="ltr">brand</code> ומידה <code dir="ltr">size</code>, ומאתחל את תכונות האובייקט.',
                 f"השיטה {C_TOSTRING}, שמחזירה את המותג ואחריו המידה בסוגריים: "
                 '<code dir="ltr">Nike (size 42)</code>.'],
        reqs_en=["A constructor that gets a brand (brand) and a size (size), and initializes the fields of the object.",
                 "The method toString, which returns the brand and then the size in parentheses: Nike (size 42)"],
        steps=['Sneaker n1 = new Sneaker("Nike", 42)',
               ("n1.toString()", '"Nike (size 42)"'),
               'Sneaker n2 = new Sneaker("Adidas", 37)',
               ("n2.toString()", '"Adidas (size 37)"'),
               # the first object again: fails when the fields are static
               ("n1.toString()", '"Nike (size 42)"')],
        examples=[0, 1],
    ),

    # ── level 2: declarations given, the student defines the fields ──
    dict(
        cls="Point", story="Point", level=2,
        title_he="נקודה בלוח", title_en="Point",
        represents_he="נקודה בלוח משבצות", represents_en="a point on a grid",
        desc_he='נקודה בלוח משבצות מוגדרת לפי שתי קואורדינטות שלמות, <code dir="ltr">x</code> '
                'ו-<code dir="ltr">y</code>.',
        desc_en="A point on a grid is defined by two whole coordinates, x and y.",
        reqs_he=[FIELDS_HE,
                 'בנאי המקבל שתי קואורדינטות, <code dir="ltr">x</code> ו-<code dir="ltr">y</code>, ומאתחל את תכונות האובייקט.',
                 f'השיטה {C_TOSTRING}, שמחזירה את הנקודה בסוגריים: <code dir="ltr">(3, 7)</code>.'],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets two coordinates, x and y, and initializes the fields of the object.",
                 "The method toString, which returns the point in parentheses: (3, 7)"],
        steps=["Point p1 = new Point(3, 7)",
               ("p1.toString()", '"(3, 7)"'),
               "Point p2 = new Point(0, 100)",
               ("p2.toString()", '"(0, 100)"'),
               # the first object again: fails when the fields are static
               ("p1.toString()", '"(3, 7)"')],
        examples=[0, 1],
    ),
    dict(
        cls="Version", story="Version", level=2,
        title_he="גרסת תוכנה", title_en="Version",
        represents_he="גרסת תוכנה", represents_en="a software version",
        desc_he="גרסת תוכנה מורכבת משלושה מספרים שלמים: ראשי, משני ותיקון.",
        desc_en="A software version has three whole numbers: major, minor and patch.",
        reqs_he=[FIELDS_HE,
                 'בנאי המקבל מספר ראשי <code dir="ltr">major</code>, מספר משני <code dir="ltr">minor</code> ומספר תיקון <code dir="ltr">patch</code>, ומאתחל את תכונות האובייקט.',
                 f"השיטה {C_TOSTRING}, שמחזירה את שלושת המספרים עם נקודה ביניהם: "
                 '<code dir="ltr">2.10.3</code>.'],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a major number (major), a minor number (minor) and a patch number (patch), and initializes the fields of the object.",
                 "The method toString, which returns the three numbers with a point between them: 2.10.3"],
        steps=["Version v1 = new Version(2, 10, 3)",
               ("v1.toString()", '"2.10.3"'),
               "Version v2 = new Version(1, 0, 0)",
               ("v2.toString()", '"1.0.0"'),
               # the first object again: fails when the fields are static
               ("v1.toString()", '"2.10.3"')],
        examples=[0, 1],
    ),
    dict(
        cls="CalDate", story="CalDate", level=2,
        title_he="תאריך", title_en="Calendar Date",
        represents_he="תאריך בלוח השנה", represents_en="a date in the calendar",
        desc_he="תאריך מורכב מיום, חודש ושנה.",
        desc_en="A date has a day, a month and a year.",
        reqs_he=[FIELDS_HE,
                 'בנאי המקבל יום <code dir="ltr">day</code>, חודש <code dir="ltr">month</code> ושנה <code dir="ltr">year</code>, ומאתחל את תכונות האובייקט.',
                 f"השיטה {C_TOSTRING}, שמחזירה את התאריך עם קו נטוי בין החלקים, והיום והחודש תמיד "
                 'בשתי ספרות: <code dir="ltr">05/03/2027</code>.'],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a day (day), a month (month) and a year (year), and initializes the fields of the object.",
                 "The method toString, which returns the date with a slash between the parts, and the "
                 "day and the month always with two digits: 05/03/2027"],
        steps=["CalDate d1 = new CalDate(5, 3, 2027)",
               ("d1.toString()", '"05/03/2027"'),
               "CalDate d2 = new CalDate(28, 11, 2026)",
               ("d2.toString()", '"28/11/2026"'),
               "CalDate d3 = new CalDate(1, 12, 2030)",
               ("d3.toString()", '"01/12/2030"'),
               'CalDate d4 = new CalDate(10, 9, 2028)',
               ("d4.toString()", '"10/09/2028"'),
               'CalDate d5 = new CalDate(9, 10, 2029)',
               ("d5.toString()", '"09/10/2029"'),
               # the first object again: fails when the fields are static
               ("d1.toString()", '"05/03/2027"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="RaceResult", level=2,
        title_he="תוצאה בריצה", title_en="Race Result",
        represents_he="תוצאה של רץ בריצה", represents_en="the result of a runner in a race",
        desc_he="לתוצאה בריצה יש שם הרץ, ומספר הדקות והשניות שבהן סיים.",
        desc_en="A race result has the runner's name and the minutes and seconds of the finish.",
        reqs_he=[FIELDS_HE,
                 'בנאי המקבל שם רץ <code dir="ltr">runner</code>, דקות <code dir="ltr">minutes</code> ושניות <code dir="ltr">seconds</code>, ומאתחל את תכונות האובייקט.',
                 f"השיטה {C_TOSTRING}, שמחזירה את השם, רווח, ואת הזמן עם נקודתיים. השניות תמיד "
                 'בשתי ספרות: <code dir="ltr">Dana 4:07</code>.'],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a runner's name (runner), minutes (minutes) and seconds (seconds), and initializes the fields of the object.",
                 "The method toString, which returns the name, a space and the time with a colon. "
                 "The seconds always have two digits: Dana 4:07"],
        steps=['RaceResult r1 = new RaceResult("Dana", 4, 7)',
               ("r1.toString()", '"Dana 4:07"'),
               'RaceResult r2 = new RaceResult("Omer", 12, 30)',
               ("r2.toString()", '"Omer 12:30"'),
               'RaceResult r3 = new RaceResult("Noa", 10, 0)',
               ("r3.toString()", '"Noa 10:00"'),
               'RaceResult r4 = new RaceResult("Adam", 5, 10)',
               ("r4.toString()", '"Adam 5:10"'),
               'RaceResult r5 = new RaceResult("Lior", 8, 9)',
               ("r5.toString()", '"Lior 8:09"'),
               # the first object again: fails when the fields are static
               ("r1.toString()", '"Dana 4:07"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="LightBulb", level=2,
        title_he="נורה", title_en="Light Bulb",
        represents_he="נורת תאורה", represents_en="a light bulb",
        desc_he='לנורה יש סוג, הספק בוואט, ומצב: דולקת או כבויה (<code dir="ltr">boolean</code>).',
        desc_en="A light bulb has a type, a power in watts and a state: on or off (boolean).",
        reqs_he=[FIELDS_HE,
                 'בנאי המקבל סוג <code dir="ltr">type</code>, הספק <code dir="ltr">watts</code> ומצב <code dir="ltr">on</code>, ומאתחל את תכונות האובייקט.',
                 f'השיטה {C_TOSTRING}, שמחזירה מחרוזת כמו <code dir="ltr">LED 9W (on)</code> לנורה דולקת, '
                 'ו-<code dir="ltr">halogen 40W (off)</code> לנורה כבויה. אפשר להשתמש באופרטור הטרינרי.'],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a type (type), a power (watts) and a state (on), and initializes the fields of the object.",
                 "The method toString, which returns a string such as LED 9W (on) for a bulb that is on, "
                 "and halogen 40W (off) for a bulb that is off. You may use the ternary operator."],
        steps=['LightBulb b1 = new LightBulb("LED", 9, true)',
               ("b1.toString()", '"LED 9W (on)"'),
               'LightBulb b2 = new LightBulb("halogen", 40, false)',
               ("b2.toString()", '"halogen 40W (off)"'),
               # the first object again: fails when the fields are static
               ("b1.toString()", '"LED 9W (on)"')],
        examples=[0, 1, 2, 3],
    ),

    # ── level 3: only the class name is given ──
    dict(
        cls="Square", story="Square", level=3,
        title_he="משבצת בלוח שחמט", title_en="Chess Square",
        represents_he="משבצת בלוח שחמט", represents_en="a square on a chess board",
        desc_he='משבצת מזוהה לפי עמודה, אות בין <code dir="ltr">\'a\'</code> ל-<code dir="ltr">\'h\'</code> '
                '(מסוג <code dir="ltr">char</code>), ושורה, מספר בין 1 ל-8.',
        desc_en="A square is identified by a column, a letter from 'a' to 'h' (char), "
                "and a row, a number from 1 to 8.",
        reqs_he=[FIELDS_HE,
                 'בנאי המקבל עמודה <code dir="ltr">column</code> ושורה <code dir="ltr">row</code>, ומאתחל את תכונות האובייקט.',
                 f'השיטה {C_TOSTRING}, שמחזירה את האות ואחריה המספר: <code dir="ltr">e4</code>.'],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a column (column) and a row (row), and initializes the fields of the object.",
                 "The method toString, which returns the letter and then the number: e4"],
        steps=["Square q1 = new Square('e', 4)",
               ("q1.toString()", '"e4"'),
               "Square q2 = new Square('a', 1)",
               ("q2.toString()", '"a1"'),
               # the first object again: fails when the fields are static
               ("q1.toString()", '"e4"')],
        examples=[0, 1],
    ),
    dict(
        cls="Card", story="Card", level=3,
        title_he="קלף", title_en="Playing Card",
        represents_he="קלף משחק", represents_en="a playing card",
        desc_he='לקלף יש ערך, מספר בין 1 ל-13, וצורה, אחד התווים <code dir="ltr">\'H\'</code>, '
                '<code dir="ltr">\'D\'</code>, <code dir="ltr">\'C\'</code> או <code dir="ltr">\'S\'</code>.',
        desc_en="A playing card has a value, a number from 1 to 13, and a suit, "
                "one of the chars 'H', 'D', 'C' or 'S'.",
        reqs_he=[FIELDS_HE,
                 'בנאי המקבל ערך <code dir="ltr">value</code> וצורה <code dir="ltr">suit</code>, ומאתחל את תכונות האובייקט.',
                 f'השיטה {C_TOSTRING}, שמחזירה את הערך, את המילה <code dir="ltr">of</code> ואת הצורה: '
                 '<code dir="ltr">7 of S</code>. הערכים 11, 12 ו-13 מוצגים באותיות <code dir="ltr">J</code>, '
                 '<code dir="ltr">Q</code> ו-<code dir="ltr">K</code>: <code dir="ltr">Q of H</code>.'],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a value (value) and a suit (suit), and initializes the fields of the object.",
                 "The method toString, which returns the value, the word of and the suit: 7 of S. "
                 "The values 11, 12 and 13 are shown as J, Q and K: Q of H"],
        steps=["Card c1 = new Card(12, 'H')",
               ("c1.toString()", '"Q of H"'),
               "Card c2 = new Card(7, 'S')",
               ("c2.toString()", '"7 of S"'),
               "Card c3 = new Card(11, 'D')",
               ("c3.toString()", '"J of D"'),
               "Card c4 = new Card(13, 'C')",
               ("c4.toString()", '"K of C"'),
               "Card c5 = new Card(10, 'H')",
               ("c5.toString()", '"10 of H"'),
               "Card c6 = new Card(1, 'S')",
               ("c6.toString()", '"1 of S"'),
               # the first object again: fails when the fields are static
               ("c1.toString()", '"Q of H"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="Fraction", level=3,
        title_he="שבר", title_en="Fraction",
        represents_he="שבר פשוט", represents_en="a simple fraction",
        desc_he="לשבר יש מונה ומכנה, שניהם מספרים שלמים חיוביים.",
        desc_en="A fraction has a numerator and a denominator, both positive whole numbers.",
        reqs_he=[FIELDS_HE,
                 'בנאי המקבל מונה <code dir="ltr">numerator</code> ומכנה <code dir="ltr">denominator</code>, ומאתחל את תכונות האובייקט.',
                 f'השיטה {C_TOSTRING}, שמחזירה את המונה, קו נטוי והמכנה: <code dir="ltr">3/4</code>. '
                 'כשהמכנה הוא 1, מוצג רק המונה: <code dir="ltr">5</code>. אין צורך לצמצם את השבר.'],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a numerator (numerator) and a denominator (denominator), and initializes the fields of the object.",
                 "The method toString, which returns the numerator, a slash and the denominator: 3/4. "
                 "When the denominator is 1, only the numerator is shown: 5. There is no need to reduce the fraction."],
        steps=["Fraction f1 = new Fraction(3, 4)",
               ("f1.toString()", '"3/4"'),
               "Fraction f2 = new Fraction(5, 1)",
               ("f2.toString()", '"5"'),
               "Fraction f3 = new Fraction(7, 2)",
               ("f3.toString()", '"7/2"'),
               'Fraction f4 = new Fraction(1, 4)',
               ("f4.toString()", '"1/4"'),
               'Fraction f5 = new Fraction(6, 3)',
               ("f5.toString()", '"6/3"'),
               # the first object again: fails when the fields are static
               ("f1.toString()", '"3/4"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="CityTemp", level=3,
        title_he="טמפרטורה בעיר", title_en="City Temperature",
        represents_he="הטמפרטורה בעיר", represents_en="the temperature in a city",
        desc_he="לטמפרטורה בעיר יש שם עיר וטמפרטורה במעלות צלזיוס (מספר שלם).",
        desc_en="A city temperature has a city name and a temperature in Celsius (a whole number).",
        reqs_he=[FIELDS_HE,
                 'בנאי המקבל שם עיר <code dir="ltr">city</code> וטמפרטורה <code dir="ltr">celsius</code>, ומאתחל את תכונות האובייקט.',
                 f"השיטה {C_TOSTRING}, שמחזירה את הטמפרטורה בצלזיוס ובפרנהייט: "
                 '<code dir="ltr">Haifa: 25C / 77F</code>. ההמרה לפרנהייט: '
                 '<code dir="ltr">celsius * 9 / 5 + 32</code>, בחשבון של מספרים שלמים.'],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a city name (city) and a temperature (celsius), and initializes the fields of the object.",
                 "The method toString, which returns the temperature in Celsius and in Fahrenheit: "
                 "Haifa: 25C / 77F. The conversion to Fahrenheit: celsius * 9 / 5 + 32, "
                 "in whole-number arithmetic."],
        steps=['CityTemp t1 = new CityTemp("Haifa", 25)',
               ("t1.toString()", '"Haifa: 25C / 77F"'),
               'CityTemp t2 = new CityTemp("Eilat", 30)',
               ("t2.toString()", '"Eilat: 30C / 86F"'),
               'CityTemp t3 = new CityTemp("Safed", 0)',
               ("t3.toString()", '"Safed: 0C / 32F"'),
               'CityTemp t4 = new CityTemp("Arad", 22)',
               ("t4.toString()", '"Arad: 22C / 71F"'),
               'CityTemp t5 = new CityTemp("Hermon", 4)',
               ("t5.toString()", '"Hermon: 4C / 39F"'),
               # the first object again: fails when the fields are static
               ("t1.toString()", '"Haifa: 25C / 77F"')],
        examples=[0, 1],
    ),
]
