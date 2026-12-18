# Chapter 4.1 — Classes and Objects: the writing exercises (tools/writing4/build.py).
# The only check in 4.1 is toString (no getters yet, unit4_shared.md 4.2).
CHAPTER = dict(
    keyword="classObject",
    chapter="4.1",
    topic_he="מחלקות ואובייקטים",
    topic_en="Classes and Objects",
    forbidden=["equals", "this", "final", "static", "void"],
)

STORY_HE = "<p>זו המחלקה הראשונה בסיפור המשך: בפרקים הבאים נוסיף לה עוד שיטות.</p>\n"

EX = [
    # ── level 1: fields and declarations given ──
    dict(
        cls="Seat", story="Seat", level=1,
        title_he="מושב באולם", title_en="Seat",
        text_he=STORY_HE + """<p>מושב באולם מזוהה לפי מספר השורה ומספר המושב בשורה.</p>
<p>השלימו את הבנאי ואת השיטה <code dir="ltr">toString</code> במחלקה <code dir="ltr">Seat</code>.
השיטה מחזירה מחרוזת כמו <code dir="ltr">row 5 seat 12</code>.</p>""",
        jd="""A seat in a hall is identified by its row number and its seat number in the row.

Complete the constructor and the method toString.
toString returns a string such as: row 5 seat 12""",
        steps=["Seat s1 = new Seat(5, 12)",
               ("s1.toString()", '"row 5 seat 12"'),
               "Seat s2 = new Seat(1, 3)",
               ("s2.toString()", '"row 1 seat 3"')],
        examples=[0, 1],
    ),
    dict(
        cls="Money", story="Money", level=1,
        title_he="סכום כסף", title_en="Money",
        text_he=STORY_HE + """<p>סכום כסף נשמר כמספר שקלים ומספר אגורות (בין 0 ל-99).</p>
<p>השלימו את הבנאי ואת <code dir="ltr">toString</code>. השיטה מחזירה את הסכום עם נקודה בין
השקלים לאגורות, ותמיד שתי ספרות אחרי הנקודה: 12 שקלים ו-5 אגורות הם <code dir="ltr">12.05</code>.</p>""",
        jd="""An amount of money is kept as shekels and agorot (0 to 99).

Complete the constructor and toString. toString returns the amount with a point between
the shekels and the agorot, always with two digits after the point: 12 shekels and
5 agorot are 12.05""",
        steps=["Money m1 = new Money(12, 5)",
               ("m1.toString()", '"12.05"'),
               "Money m2 = new Money(7, 30)",
               ("m2.toString()", '"7.30"'),
               "Money m3 = new Money(0, 99)",
               ("m3.toString()", '"0.99"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="Planet", level=1,
        title_he="כוכב לכת", title_en="Planet",
        text_he="""<p>לכוכב לכת יש שם, מרחק מהשמש במיליוני קילומטרים (מספר ממשי) ומספר ירחים.</p>
<p>השלימו את הבנאי ואת <code dir="ltr">toString</code>, שמחזירה מחרוזת כמו
<code dir="ltr">Mars: 227.9 million km, 2 moons</code>.</p>""",
        jd="""A planet has a name, a distance from the sun in millions of km (a real number)
and a number of moons.

Complete the constructor and toString, which returns a string such as:
Mars: 227.9 million km, 2 moons""",
        steps=['Planet p1 = new Planet("Mars", 227.9, 2)',
               ("p1.toString()", '"Mars: 227.9 million km, 2 moons"'),
               'Planet p2 = new Planet("Jupiter", 778.5, 95)',
               ("p2.toString()", '"Jupiter: 778.5 million km, 95 moons"')],
        examples=[0, 1],
    ),
    dict(
        cls="Smoothie", level=1,
        title_he="שייק פירות", title_en="Smoothie",
        text_he="""<p>לשייק יש פרי, נפח במיליליטרים ומחיר בשקלים (מספר ממשי).</p>
<p>השלימו את הבנאי ואת <code dir="ltr">toString</code>, שמחזירה מחרוזת כמו
<code dir="ltr">banana 350 ml - 18.5 NIS</code>.</p>""",
        jd="""A smoothie has a fruit, a volume in ml and a price in shekels (a real number).

Complete the constructor and toString, which returns a string such as:
banana 350 ml - 18.5 NIS""",
        steps=['Smoothie s1 = new Smoothie("banana", 350, 18.5)',
               ("s1.toString()", '"banana 350 ml - 18.5 NIS"'),
               'Smoothie s2 = new Smoothie("mango", 500, 24.9)',
               ("s2.toString()", '"mango 500 ml - 24.9 NIS"')],
        examples=[0, 1],
    ),
    dict(
        cls="Sneaker", level=1,
        title_he="נעל ספורט", title_en="Sneaker",
        text_he="""<p>לנעל ספורט יש מותג ומידה.</p>
<p>השלימו את הבנאי ואת <code dir="ltr">toString</code>, שמחזירה את המותג ואחריו המידה בסוגריים:
<code dir="ltr">Nike (size 42)</code>.</p>""",
        jd="""A sneaker has a brand and a size.

Complete the constructor and toString, which returns the brand and then the size in
parentheses: Nike (size 42)""",
        steps=['Sneaker n1 = new Sneaker("Nike", 42)',
               ("n1.toString()", '"Nike (size 42)"'),
               'Sneaker n2 = new Sneaker("Adidas", 37)',
               ("n2.toString()", '"Adidas (size 37)"')],
        examples=[0, 1],
    ),

    # ── level 2: declarations given, the student defines the fields ──
    dict(
        cls="Point", story="Point", level=2,
        title_he="נקודה בלוח", title_en="Point",
        text_he=STORY_HE + """<p>נקודה בלוח משבצות מוגדרת לפי שתי קואורדינטות שלמות,
<code dir="ltr">x</code> ו-<code dir="ltr">y</code>.</p>
<p>הגדירו את התכונות, והשלימו את הבנאי ואת <code dir="ltr">toString</code>, שמחזירה את הנקודה
בסוגריים: <code dir="ltr">(3, 7)</code>.</p>""",
        jd="""A point on a grid is defined by two whole coordinates, x and y.

Define the fields and complete the constructor and toString, which returns the point
in parentheses: (3, 7)""",
        steps=["Point p1 = new Point(3, 7)",
               ("p1.toString()", '"(3, 7)"'),
               "Point p2 = new Point(0, 100)",
               ("p2.toString()", '"(0, 100)"')],
        examples=[0, 1],
    ),
    dict(
        cls="Version", story="Version", level=2,
        title_he="גרסת תוכנה", title_en="Version",
        text_he=STORY_HE + """<p>גרסת תוכנה מורכבת משלושה מספרים שלמים: ראשי, משני ותיקון.</p>
<p>הגדירו את התכונות, והשלימו את הבנאי ואת <code dir="ltr">toString</code>, שמחזירה את שלושת
המספרים עם נקודה ביניהם: <code dir="ltr">2.10.3</code>.</p>""",
        jd="""A software version has three whole numbers: major, minor and patch.

Define the fields and complete the constructor and toString, which returns the three
numbers with a point between them: 2.10.3""",
        steps=["Version v1 = new Version(2, 10, 3)",
               ("v1.toString()", '"2.10.3"'),
               "Version v2 = new Version(1, 0, 0)",
               ("v2.toString()", '"1.0.0"')],
        examples=[0, 1],
    ),
    dict(
        cls="CalDate", story="CalDate", level=2,
        title_he="תאריך", title_en="Calendar Date",
        text_he=STORY_HE + """<p>תאריך מורכב מיום, חודש ושנה.</p>
<p>הגדירו את התכונות, והשלימו את הבנאי ואת <code dir="ltr">toString</code>. השיטה מחזירה את
התאריך עם קו נטוי בין החלקים, והיום והחודש תמיד בשתי ספרות:
<code dir="ltr">05/03/2027</code>.</p>""",
        jd="""A date has a day, a month and a year.

Define the fields and complete the constructor and toString. toString returns the date
with a slash between the parts, and the day and the month always with two digits:
05/03/2027""",
        steps=["CalDate d1 = new CalDate(5, 3, 2027)",
               ("d1.toString()", '"05/03/2027"'),
               "CalDate d2 = new CalDate(28, 11, 2026)",
               ("d2.toString()", '"28/11/2026"'),
               "CalDate d3 = new CalDate(1, 12, 2030)",
               ("d3.toString()", '"01/12/2030"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="RaceResult", level=2,
        title_he="תוצאה בריצה", title_en="Race Result",
        text_he="""<p>לתוצאה בריצה יש שם הרץ, ומספר הדקות והשניות שבהן סיים.</p>
<p>הגדירו את התכונות, והשלימו את הבנאי ואת <code dir="ltr">toString</code>. השיטה מחזירה את השם,
רווח, ואת הזמן עם נקודתיים. השניות תמיד בשתי ספרות: <code dir="ltr">Dana 4:07</code>.</p>""",
        jd="""A race result has the runner's name and the minutes and seconds of the finish.

Define the fields and complete the constructor and toString. toString returns the name,
a space and the time with a colon. The seconds always have two digits: Dana 4:07""",
        steps=['RaceResult r1 = new RaceResult("Dana", 4, 7)',
               ("r1.toString()", '"Dana 4:07"'),
               'RaceResult r2 = new RaceResult("Omer", 12, 30)',
               ("r2.toString()", '"Omer 12:30"'),
               'RaceResult r3 = new RaceResult("Noa", 10, 0)',
               ("r3.toString()", '"Noa 10:00"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="LightBulb", level=2,
        title_he="נורה", title_en="Light Bulb",
        text_he="""<p>לנורה יש סוג, הספק בוואט, ומצב: דולקת או כבויה (<code dir="ltr">boolean</code>).</p>
<p>הגדירו את התכונות, והשלימו את הבנאי ואת <code dir="ltr">toString</code>. השיטה מחזירה מחרוזת
כמו <code dir="ltr">LED 9W (on)</code> לנורה דולקת, ו-<code dir="ltr">halogen 40W (off)</code>
לנורה כבויה.</p>
<p>אפשר להשתמש באופרטור הטרינרי.</p>""",
        jd="""A light bulb has a type, a power in watts and a state: on or off (boolean).

Define the fields and complete the constructor and toString, which returns a string such
as LED 9W (on) for a bulb that is on, and halogen 40W (off) for a bulb that is off.""",
        steps=['LightBulb b1 = new LightBulb("LED", 9, true)',
               ("b1.toString()", '"LED 9W (on)"'),
               'LightBulb b2 = new LightBulb("halogen", 40, false)',
               ("b2.toString()", '"halogen 40W (off)"')],
        examples=[0, 1, 2, 3],
    ),

    # ── level 3: only the class name is given ──
    dict(
        cls="Square", story="Square", level=3,
        title_he="משבצת בלוח שחמט", title_en="Chess Square",
        text_he=STORY_HE + """<p>משבצת בלוח שחמט מזוהה לפי עמודה, אות בין <code dir="ltr">'a'</code>
ל-<code dir="ltr">'h'</code> (מסוג <code dir="ltr">char</code>), ושורה, מספר בין 1 ל-8.</p>
<p>כתבו את המחלקה <code dir="ltr">Square</code>: התכונות, הבנאי ו-<code dir="ltr">toString</code>,
שמחזירה את האות ואחריה המספר: <code dir="ltr">e4</code>.</p>""",
        jd="""A square on a chess board is identified by a column, a letter from 'a' to 'h' (char),
and a row, a number from 1 to 8.

Write the class Square: the fields, the constructor and toString, which returns the
letter and then the number: e4""",
        steps=["Square q1 = new Square('e', 4)",
               ("q1.toString()", '"e4"'),
               "Square q2 = new Square('a', 1)",
               ("q2.toString()", '"a1"')],
        examples=[0, 1],
    ),
    dict(
        cls="Card", story="Card", level=3,
        title_he="קלף", title_en="Playing Card",
        text_he=STORY_HE + """<p>לקלף יש ערך, מספר בין 1 ל-13, וצורה, אחד התווים
<code dir="ltr">'H'</code>, <code dir="ltr">'D'</code>, <code dir="ltr">'C'</code> או
<code dir="ltr">'S'</code>.</p>
<p>כתבו את המחלקה <code dir="ltr">Card</code>: התכונות, הבנאי ו-<code dir="ltr">toString</code>.
השיטה מחזירה את הערך, את המילה <code dir="ltr">of</code> ואת הצורה: <code dir="ltr">7 of S</code>.
הערכים 11, 12 ו-13 מוצגים באותיות <code dir="ltr">J</code>, <code dir="ltr">Q</code>
ו-<code dir="ltr">K</code>: <code dir="ltr">Q of H</code>.</p>""",
        jd="""A playing card has a value, a number from 1 to 13, and a suit, one of the chars
'H', 'D', 'C' or 'S'.

Write the class Card: the fields, the constructor and toString, which returns the value,
the word of and the suit: 7 of S
The values 11, 12 and 13 are shown as J, Q and K: Q of H""",
        steps=["Card c1 = new Card(12, 'H')",
               ("c1.toString()", '"Q of H"'),
               "Card c2 = new Card(7, 'S')",
               ("c2.toString()", '"7 of S"'),
               "Card c3 = new Card(11, 'D')",
               ("c3.toString()", '"J of D"'),
               "Card c4 = new Card(13, 'C')",
               ("c4.toString()", '"K of C"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="Fraction", level=3,
        title_he="שבר", title_en="Fraction",
        text_he="""<p>לשבר יש מונה ומכנה, שניהם מספרים שלמים חיוביים.</p>
<p>כתבו את המחלקה <code dir="ltr">Fraction</code>: התכונות, הבנאי ו-<code dir="ltr">toString</code>.
השיטה מחזירה את המונה, קו נטוי והמכנה: <code dir="ltr">3/4</code>. כשהמכנה הוא 1, מוצג רק המונה:
<code dir="ltr">5</code>.</p>""",
        jd="""A fraction has a numerator and a denominator, both positive whole numbers.

Write the class Fraction: the fields, the constructor and toString, which returns the
numerator, a slash and the denominator: 3/4
When the denominator is 1, only the numerator is shown: 5""",
        steps=["Fraction f1 = new Fraction(3, 4)",
               ("f1.toString()", '"3/4"'),
               "Fraction f2 = new Fraction(5, 1)",
               ("f2.toString()", '"5"'),
               "Fraction f3 = new Fraction(7, 2)",
               ("f3.toString()", '"7/2"')],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="CityTemp", level=3,
        title_he="טמפרטורה בעיר", title_en="City Temperature",
        text_he="""<p>לטמפרטורה בעיר יש שם עיר וטמפרטורה במעלות צלזיוס (מספר שלם).</p>
<p>כתבו את המחלקה <code dir="ltr">CityTemp</code>: התכונות, הבנאי ו-<code dir="ltr">toString</code>.
השיטה מחזירה את הטמפרטורה בצלזיוס ובפרנהייט: <code dir="ltr">Haifa: 25C / 77F</code>.
ההמרה לפרנהייט: <code dir="ltr">celsius * 9 / 5 + 32</code>, בחשבון של מספרים שלמים.</p>""",
        jd="""A city temperature has a city name and a temperature in Celsius (a whole number).

Write the class CityTemp: the fields, the constructor and toString, which returns the
temperature in Celsius and in Fahrenheit: Haifa: 25C / 77F
The conversion to Fahrenheit: celsius * 9 / 5 + 32, in whole-number arithmetic.""",
        steps=['CityTemp t1 = new CityTemp("Haifa", 25)',
               ("t1.toString()", '"Haifa: 25C / 77F"'),
               'CityTemp t2 = new CityTemp("Eilat", 30)',
               ("t2.toString()", '"Eilat: 30C / 86F"'),
               'CityTemp t3 = new CityTemp("Safed", 0)',
               ("t3.toString()", '"Safed: 0C / 32F"')],
        examples=[0, 1],
    ),
]
