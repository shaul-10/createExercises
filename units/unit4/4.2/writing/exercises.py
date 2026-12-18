# Chapter 4.2 — Object Validity: the writing exercises (tools/writing4/build.py).
# Stage A: the independent exercises only. The 7 story continuations come in stage B
# (continuation_draft.md). Checks: getter after creation, an invalid constructor value gives
# the DEF_ constant, a valid setter, an ignored invalid setter, both bounds of every range.
CHAPTER = dict(
    keyword="objectValidity",
    chapter="4.2",
    topic_he="חוקיות האובייקט",
    topic_en="Object Validity",
    forbidden=["equals", "this"],
)

EX = [
    # ── level 1: constants, fields and declarations given ──
    dict(
        cls="Shipment", level=1,
        title_he="משלוח", title_en="Shipment",
        text_he="""<p>למשלוח יש משקל בגרמים ואפשרות של משלוח אקספרס. משקל חוקי הוא בין
<code dir="ltr">MIN_WEIGHT</code> ל-<code dir="ltr">MAX_WEIGHT</code> (1 עד 20000 גרם).</p>
<p>השלימו את גופי השיטות במחלקה <code dir="ltr">Shipment</code>:</p>
<ul>
<li>הבנאי: משקל לא חוקי מוחלף ב-<code dir="ltr">DEF_WEIGHT</code>.</li>
<li><code dir="ltr">setWeight</code> מתעלמת ממשקל לא חוקי: המשקל לא משתנה.</li>
<li>הוסיפו שיטת עזר <code dir="ltr">private boolean validWeight(int weight)</code>, והשתמשו בה בבנאי
וב-<code dir="ltr">setWeight</code>.</li>
</ul>""",
        jd="""A shipment has a weight in grams and an express option. A valid weight is between
MIN_WEIGHT and MAX_WEIGHT (1 to 20000 grams).

Complete the methods of the class Shipment. The constructor replaces an invalid weight
with DEF_WEIGHT. setWeight ignores an invalid weight: the weight does not change.
Add a helper method private boolean validWeight(int weight) and use it in the constructor
and in setWeight.""",
        steps=["Shipment s1 = new Shipment(1200, true)",
               ("s1.getWeight()", "1200"),
               ("s1.isExpress()", "true"),
               "Shipment s2 = new Shipment(25000, false)",
               ("s2.getWeight()", "500"),
               ("s2.isExpress()", "false"),
               "Shipment s3 = new Shipment(0, true)",
               ("s3.getWeight()", "500"),
               "s2.setWeight(20000)",
               ("s2.getWeight()", "20000"),
               "s2.setWeight(20001)",
               ("s2.getWeight()", "20000"),
               "s2.setWeight(1)",
               ("s2.getWeight()", "1"),
               "s2.setWeight(0)",
               ("s2.getWeight()", "1"),
               "s2.setExpress(true)",
               ("s2.isExpress()", "true")],
        examples=[0, 1, 2, 3, 4, 8, 9, 10, 11],
    ),
    dict(
        cls="RadioStation", level=1,
        title_he="תחנת רדיו", title_en="Radio Station",
        text_he="""<p>לתחנת רדיו יש שם ותדר (מספר ממשי). תדר חוקי הוא בין
<code dir="ltr">MIN_FREQUENCY</code> ל-<code dir="ltr">MAX_FREQUENCY</code> (87.5 עד 108.0).
כל שם הוא חוקי.</p>
<p>השלימו את גופי השיטות במחלקה <code dir="ltr">RadioStation</code>:</p>
<ul>
<li>הבנאי: תדר לא חוקי מוחלף ב-<code dir="ltr">DEF_FREQUENCY</code>.</li>
<li><code dir="ltr">setFrequency</code> מתעלמת מתדר לא חוקי.</li>
<li>הוסיפו שיטת עזר <code dir="ltr">private boolean validFrequency(double frequency)</code>, והשתמשו
בה בבנאי וב-<code dir="ltr">setFrequency</code>.</li>
</ul>""",
        jd="""A radio station has a name and a frequency (a real number). A valid frequency is
between MIN_FREQUENCY and MAX_FREQUENCY (87.5 to 108.0). Every name is valid.

Complete the methods of the class RadioStation. The constructor replaces an invalid
frequency with DEF_FREQUENCY. setFrequency ignores an invalid frequency.
Add a helper method private boolean validFrequency(double frequency) and use it in the
constructor and in setFrequency.""",
        steps=['RadioStation r1 = new RadioStation("City FM", 99.5)',
               ("r1.getName()", '"City FM"'),
               ("r1.getFrequency()", "99.5"),
               'RadioStation r2 = new RadioStation("Sea Radio", 120.0)',
               ("r2.getFrequency()", "88.0"),
               'RadioStation r3 = new RadioStation("Desert FM", 87.4)',
               ("r3.getFrequency()", "88.0"),
               "r1.setFrequency(87.5)",
               ("r1.getFrequency()", "87.5"),
               "r1.setFrequency(108.1)",
               ("r1.getFrequency()", "87.5"),
               "r1.setFrequency(108.0)",
               ("r1.getFrequency()", "108.0"),
               'r1.setName("Jazz FM")',
               ("r1.getName()", '"Jazz FM"')],
        examples=[0, 1, 2, 3, 4, 7, 8, 9, 10],
    ),
    dict(
        cls="HotelRoom", level=1,
        title_he="חדר במלון", title_en="Hotel Room",
        text_he="""<p>חדר במלון מזוהה לפי קומה ואגף. קומה חוקית היא בין
<code dir="ltr">MIN_FLOOR</code> ל-<code dir="ltr">MAX_FLOOR</code> (1 עד 20), ואגף חוקי הוא אות גדולה
בין <code dir="ltr">MIN_WING</code> ל-<code dir="ltr">MAX_WING</code> (<code dir="ltr">'A'</code> עד
<code dir="ltr">'D'</code>).</p>
<p>השלימו את גופי השיטות במחלקה <code dir="ltr">HotelRoom</code>:</p>
<ul>
<li>הבנאי: ערך לא חוקי מוחלף ב-<code dir="ltr">DEF_FLOOR</code> או ב-<code dir="ltr">DEF_WING</code>.</li>
<li>שיטות העדכון מתעלמות מערך לא חוקי.</li>
<li>הוסיפו שתי שיטות עזר: <code dir="ltr">private boolean validFloor(int floor)</code>
ו-<code dir="ltr">private boolean validWing(char wing)</code>.</li>
</ul>""",
        jd="""A hotel room is identified by a floor and a wing. A valid floor is between MIN_FLOOR
and MAX_FLOOR (1 to 20), and a valid wing is a capital letter between MIN_WING and MAX_WING
('A' to 'D').

Complete the methods of the class HotelRoom. The constructor replaces an invalid value
with DEF_FLOOR or DEF_WING. The set methods ignore an invalid value.
Add two helper methods: private boolean validFloor(int floor) and
private boolean validWing(char wing).""",
        steps=["HotelRoom h1 = new HotelRoom(5, 'C')",
               ("h1.getFloor()", "5"),
               ("h1.getWing()", "'C'"),
               "HotelRoom h2 = new HotelRoom(21, 'F')",
               ("h2.getFloor()", "1"),
               ("h2.getWing()", "'A'"),
               "h1.setFloor(20)",
               ("h1.getFloor()", "20"),
               "h1.setFloor(0)",
               ("h1.getFloor()", "20"),
               "h1.setWing('D')",
               ("h1.getWing()", "'D'"),
               "h1.setWing('E')",
               ("h1.getWing()", "'D'"),
               "h1.setWing('A')",
               ("h1.getWing()", "'A'"),
               "h1.setWing('b')",
               ("h1.getWing()", "'A'")],
        examples=[0, 1, 2, 3, 4, 5, 10, 11, 12, 13],
    ),

    # ── level 2: constants and declarations given, the student defines the fields ──
    dict(
        cls="RecipeCard", level=2,
        title_he="כרטיס מתכון", title_en="Recipe Card",
        text_he="""<p>לכרטיס מתכון יש שם, מספר מנות וזמן הכנה בדקות. מספר מנות חוקי הוא בין
<code dir="ltr">MIN_SERVINGS</code> ל-<code dir="ltr">MAX_SERVINGS</code> (1 עד 12), וזמן חוקי הוא בין
<code dir="ltr">MIN_MINUTES</code> ל-<code dir="ltr">MAX_MINUTES</code> (1 עד 240). כל שם הוא חוקי.</p>
<p>הגדירו את התכונות במחלקה <code dir="ltr">RecipeCard</code> והשלימו את השיטות:</p>
<ul>
<li>הבנאי: ערך לא חוקי מוחלף ב-<code dir="ltr">DEF_SERVINGS</code> או ב-<code dir="ltr">DEF_MINUTES</code>.</li>
<li>שיטות העדכון מתעלמות מערך לא חוקי.</li>
<li><code dir="ltr">toString</code> מחזירה מחרוזת כמו <code dir="ltr">Pasta: 6 servings, 20 min</code>.</li>
<li>כתבו שיטת עזר פרטית לבדיקת כל טווח, והשתמשו בה בבנאי ובשיטת העדכון.</li>
</ul>""",
        jd="""A recipe card has a name, a number of servings and a preparation time in minutes.
A valid number of servings is between MIN_SERVINGS and MAX_SERVINGS (1 to 12), and a valid
time is between MIN_MINUTES and MAX_MINUTES (1 to 240). Every name is valid.

Define the fields of the class RecipeCard and complete the methods. The constructor
replaces an invalid value with DEF_SERVINGS or DEF_MINUTES. The set methods ignore an
invalid value. toString returns a string such as: Pasta: 6 servings, 20 min
Write a private helper method that checks each range, and use it in the constructor and
in the set method.""",
        steps=['RecipeCard c1 = new RecipeCard("Pasta", 6, 20)',
               ("c1.getServings()", "6"),
               ("c1.getMinutes()", "20"),
               ("c1.toString()", '"Pasta: 6 servings, 20 min"'),
               'RecipeCard c2 = new RecipeCard("Soup", 0, 241)',
               ("c2.toString()", '"Soup: 4 servings, 30 min"'),
               'RecipeCard c3 = new RecipeCard("Salad", 13, 0)',
               ("c3.getServings()", "4"),
               ("c3.getMinutes()", "30"),
               "c1.setServings(1)",
               ("c1.getServings()", "1"),
               "c1.setServings(0)",
               ("c1.getServings()", "1"),
               "c1.setServings(12)",
               ("c1.getServings()", "12"),
               "c1.setServings(13)",
               ("c1.getServings()", "12"),
               "c1.setMinutes(240)",
               ("c1.getMinutes()", "240"),
               "c1.setMinutes(241)",
               ("c1.getMinutes()", "240"),
               "c1.setMinutes(1)",
               ("c1.getMinutes()", "1"),
               "c1.setMinutes(0)",
               ("c1.getMinutes()", "1"),
               'c1.setName("Lasagna")',
               ("c1.getName()", '"Lasagna"'),
               ("c1.toString()", '"Lasagna: 12 servings, 1 min"')],
        examples=[0, 3, 4, 5, 13, 14, 15, 16],
    ),
    dict(
        cls="WifiNetwork", level=2,
        title_he="רשת אלחוטית", title_en="Wi-Fi Network",
        text_he="""<p>לרשת אלחוטית יש שם וסיסמה. שם חוקי הוא באורך בין
<code dir="ltr">MIN_NAME_LENGTH</code> ל-<code dir="ltr">MAX_NAME_LENGTH</code> תווים (1 עד 15),
וסיסמה חוקית היא באורך של <code dir="ltr">MIN_PASSWORD_LENGTH</code> תווים לפחות (8).</p>
<p>הגדירו את התכונות במחלקה <code dir="ltr">WifiNetwork</code> והשלימו את השיטות:</p>
<ul>
<li>הבנאי: שם לא חוקי מוחלף ב-<code dir="ltr">DEF_NAME</code>, וסיסמה לא חוקית
ב-<code dir="ltr">DEF_PASSWORD</code>.</li>
<li>שיטות העדכון מתעלמות מערך לא חוקי.</li>
<li>כתבו שיטת עזר פרטית לבדיקת השם ושיטת עזר פרטית לבדיקת הסיסמה.</li>
</ul>""",
        jd="""A Wi-Fi network has a name and a password. A valid name is MIN_NAME_LENGTH to
MAX_NAME_LENGTH characters long (1 to 15), and a valid password is at least
MIN_PASSWORD_LENGTH characters long (8).

Define the fields of the class WifiNetwork and complete the methods. The constructor
replaces an invalid name with DEF_NAME and an invalid password with DEF_PASSWORD.
The set methods ignore an invalid value.
Write a private helper method that checks the name and one that checks the password.""",
        steps=['WifiNetwork w1 = new WifiNetwork("Cafe", "coffee2027")',
               ("w1.getName()", '"Cafe"'),
               ("w1.getPassword()", '"coffee2027"'),
               'WifiNetwork w2 = new WifiNetwork("", "abc")',
               ("w2.getName()", '"Home"'),
               ("w2.getPassword()", '"12345678"'),
               'WifiNetwork w3 = new WifiNetwork("Library_Floor_3", "abcdefg")',
               ("w3.getName()", '"Library_Floor_3"'),
               ("w3.getPassword()", '"12345678"'),
               'w1.setPassword("abcdefgh")',
               ("w1.getPassword()", '"abcdefgh"'),
               'w1.setPassword("abcdefg")',
               ("w1.getPassword()", '"abcdefgh"'),
               'w1.setName("Library_Floor_32")',
               ("w1.getName()", '"Cafe"'),
               'w1.setName("A")',
               ("w1.getName()", '"A"'),
               'w1.setName("")',
               ("w1.getName()", '"A"')],
        examples=[0, 1, 2, 3, 4, 5, 9, 10, 11, 12],
    ),

    # ── level 3: only the class name is given ──
    dict(
        cls="PriceTag", level=3,
        title_he="תווית מחיר", title_en="Price Tag",
        text_he="""<p>לתווית מחיר יש מחיר ומחיר מבצע, שניהם מספרים ממשיים.</p>
<ul>
<li>מחיר חוקי הוא בין <code dir="ltr">MIN_PRICE</code> ל-<code dir="ltr">MAX_PRICE</code>
(1.0 עד 1000.0). בבנאי, מחיר לא חוקי מוחלף ב-<code dir="ltr">DEF_PRICE</code>.</li>
<li>מחיר מבצע חוקי הוא לפחות <code dir="ltr">MIN_PRICE</code>, ולא יותר מהמחיר. בבנאי, מחיר מבצע לא
חוקי מוחלף במחיר עצמו (אין הנחה).</li>
<li><code dir="ltr">setSalePrice</code> מתעלמת ממחיר מבצע לא חוקי.</li>
<li><code dir="ltr">setPrice</code> מתעלמת ממחיר מחוץ לטווח, וגם ממחיר שנמוך ממחיר המבצע הנוכחי.</li>
<li><code dir="ltr">toString</code> מחזירה את המחיר, חץ ומחיר המבצע: <code dir="ltr">100.0 -> 79.9</code>.</li>
</ul>
<p>כתבו את המחלקה <code dir="ltr">PriceTag</code>: הקבועים, התכונות, הבנאי, השיטות ושיטות עזר
פרטיות לבדיקת החוקיות.</p>""",
        jd="""A price tag has a price and a sale price, both real numbers.
A valid price is between MIN_PRICE and MAX_PRICE (1.0 to 1000.0). The constructor replaces
an invalid price with DEF_PRICE.
A valid sale price is at least MIN_PRICE and not more than the price. The constructor
replaces an invalid sale price with the price itself (no discount).
setSalePrice ignores an invalid sale price. setPrice ignores a price out of the range, and
also a price lower than the current sale price.
toString returns the price, an arrow and the sale price: 100.0 -> 79.9

Write the class PriceTag: the constants, the fields, the constructor, the methods and
private helper methods for the validity checks.""",
        steps=["PriceTag t1 = new PriceTag(100.0, 79.9)",
               ("t1.getPrice()", "100.0"),
               ("t1.getSalePrice()", "79.9"),
               ("t1.toString()", '"100.0 -> 79.9"'),
               "PriceTag t2 = new PriceTag(100.0, 150.0)",
               ("t2.toString()", '"100.0 -> 100.0"'),
               "PriceTag t3 = new PriceTag(1500.0, 20.0)",
               ("t3.toString()", '"10.0 -> 10.0"'),
               "t1.setSalePrice(100.0)",
               ("t1.getSalePrice()", "100.0"),
               "t1.setSalePrice(100.5)",
               ("t1.getSalePrice()", "100.0"),
               "t1.setSalePrice(1.0)",
               ("t1.getSalePrice()", "1.0"),
               "t1.setSalePrice(0.5)",
               ("t1.getSalePrice()", "1.0"),
               "t1.setPrice(1000.0)",
               ("t1.getPrice()", "1000.0"),
               "t1.setPrice(1000.5)",
               ("t1.getPrice()", "1000.0"),
               "t2.setSalePrice(40.0)",
               "t2.setPrice(40.0)",
               ("t2.toString()", '"40.0 -> 40.0"'),
               "t2.setPrice(39.9)",
               ("t2.getPrice()", "40.0")],
        examples=[0, 3, 4, 5, 20, 21, 22, 23, 24],
    ),
    dict(
        cls="TrafficLight", level=3,
        title_he="רמזור", title_en="Traffic Light",
        text_he="""<p>לרמזור יש צבע ומשך בשניות. צבע חוקי הוא אחת משלוש אותיות:
<code dir="ltr">RED</code>, <code dir="ltr">YELLOW</code> או <code dir="ltr">GREEN</code>
(<code dir="ltr">'R'</code>, <code dir="ltr">'Y'</code>, <code dir="ltr">'G'</code>). משך חוקי הוא בין
<code dir="ltr">MIN_SECONDS</code> ל-<code dir="ltr">MAX_SECONDS</code> (5 עד 120).</p>
<ul>
<li>הבנאי: ערך לא חוקי מוחלף ב-<code dir="ltr">DEF_COLOR</code> או ב-<code dir="ltr">DEF_SECONDS</code>.</li>
<li>שיטות העדכון מתעלמות מערך לא חוקי.</li>
<li><code dir="ltr">toString</code> מחזירה את הצבע, רווח, המשך והאות <code dir="ltr">s</code>:
<code dir="ltr">G 45s</code>.</li>
</ul>
<p>כתבו את המחלקה <code dir="ltr">TrafficLight</code>: הקבועים, התכונות, הבנאי, השיטות ושיטות עזר
פרטיות לבדיקת החוקיות.</p>""",
        jd="""A traffic light has a color and a duration in seconds. A valid color is one of three
letters: RED, YELLOW or GREEN ('R', 'Y', 'G'). A valid duration is between MIN_SECONDS and
MAX_SECONDS (5 to 120).

The constructor replaces an invalid value with DEF_COLOR or DEF_SECONDS. The set methods
ignore an invalid value. toString returns the color, a space, the duration and the letter
s: G 45s

Write the class TrafficLight: the constants, the fields, the constructor, the methods and
private helper methods for the validity checks.""",
        steps=["TrafficLight l1 = new TrafficLight('G', 45)",
               ("l1.getColor()", "'G'"),
               ("l1.getSeconds()", "45"),
               ("l1.toString()", '"G 45s"'),
               "TrafficLight l2 = new TrafficLight('B', 200)",
               ("l2.toString()", '"R 30s"'),
               "TrafficLight l3 = new TrafficLight('Y', 4)",
               ("l3.toString()", '"Y 30s"'),
               "l1.setColor('g')",
               ("l1.getColor()", "'G'"),
               "l1.setColor('Y')",
               ("l1.getColor()", "'Y'"),
               "l1.setColor('R')",
               ("l1.getColor()", "'R'"),
               "l1.setSeconds(5)",
               ("l1.getSeconds()", "5"),
               "l1.setSeconds(4)",
               ("l1.getSeconds()", "5"),
               "l1.setSeconds(120)",
               ("l1.getSeconds()", "120"),
               "l1.setSeconds(121)",
               ("l1.getSeconds()", "120")],
        examples=[0, 3, 4, 5, 8, 9, 14, 15, 16, 17],
    ),
]
