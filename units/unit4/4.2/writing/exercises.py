# Chapter 4.2 — Object Validity: the writing exercises (tools/writing4/build.py).
# The 7 story continuations (prev/ from 4.1, the constructor changes) and 7 independent
# exercises. Checks: getter after creation, an invalid constructor value gives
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
        cls="Seat", story="Seat", level=1,
        changed={"Seat(int, int)": "add the validity check"},
        title_he="מושב באולם – חוקיות", title_en="Seat – validity",
        text_he="""<p>שורה חוקית היא בין <code dir="ltr">MIN_ROW</code> ל-<code dir="ltr">MAX_ROW</code> (1 עד 30),
ומספר מושב חוקי הוא בין <code dir="ltr">MIN_NUMBER</code> ל-<code dir="ltr">MAX_NUMBER</code> (1 עד 40).
הקבועים כבר נמצאים במחלקה.</p>
<ul>
<li>עדכנו את הבנאי: ערך לא חוקי מוחלף ב-<code dir="ltr">DEF_ROW</code> או ב-<code dir="ltr">DEF_NUMBER</code>.</li>
<li>השלימו את שיטות האחזור והעדכון. שיטת עדכון מתעלמת מערך לא חוקי.</li>
<li>הוסיפו שתי שיטות עזר: <code dir="ltr">private boolean validRow(int row)</code>
ו-<code dir="ltr">private boolean validNumber(int number)</code>, והשתמשו בהן בבנאי ובשיטות העדכון.</li>
</ul>""",
        jd="""A valid row is between MIN_ROW and MAX_ROW (1 to 30), and a valid seat number is between
MIN_NUMBER and MAX_NUMBER (1 to 40). The constants are already in the class.

Update the constructor: an invalid value is replaced with DEF_ROW or DEF_NUMBER.
Complete the get and set methods. A set method ignores an invalid value.
Add two helper methods: private boolean validRow(int row) and
private boolean validNumber(int number), and use them in the constructor and in the
set methods.""",
        steps=["Seat s1 = new Seat(5, 12)",
               ("s1.getRow()", "5"),
               ("s1.getNumber()", "12"),
               "Seat s2 = new Seat(31, 0)",
               ("s2.toString()", '"row 1 seat 1"'),
               "Seat s3 = new Seat(0, 41)",
               ("s3.toString()", '"row 1 seat 1"'),
               "s1.setRow(30)",
               ("s1.getRow()", "30"),
               "s1.setRow(31)",
               ("s1.getRow()", "30"),
               "s1.setRow(1)",
               ("s1.getRow()", "1"),
               "s1.setRow(0)",
               ("s1.getRow()", "1"),
               "s1.setNumber(40)",
               ("s1.getNumber()", "40"),
               "s1.setNumber(41)",
               ("s1.getNumber()", "40"),
               ("s1.toString()", '"row 1 seat 40"')],
        examples=[0, 1, 2, 3, 4, 7, 8, 9, 10],
    ),
    dict(
        cls="Money", story="Money", level=1,
        changed={"Money(int, int)": "add the validity check"},
        title_he="סכום כסף – חוקיות", title_en="Money – validity",
        text_he="""<p>מספר שקלים חוקי הוא לפחות <code dir="ltr">MIN_SHEKELS</code> (0), ומספר אגורות חוקי הוא בין
<code dir="ltr">MIN_AGOROT</code> ל-<code dir="ltr">MAX_AGOROT</code> (0 עד 99). הקבועים כבר נמצאים במחלקה.</p>
<ul>
<li>עדכנו את הבנאי: ערך לא חוקי מוחלף ב-<code dir="ltr">DEF_SHEKELS</code> או ב-<code dir="ltr">DEF_AGOROT</code>.</li>
<li>השלימו את שיטות האחזור והעדכון. שיטת עדכון מתעלמת מערך לא חוקי.</li>
<li>הוסיפו שתי שיטות עזר: <code dir="ltr">private boolean validShekels(int shekels)</code>
ו-<code dir="ltr">private boolean validAgorot(int agorot)</code>, והשתמשו בהן בבנאי ובשיטות העדכון.</li>
</ul>""",
        jd="""A valid number of shekels is at least MIN_SHEKELS (0), and a valid number of agorot is
between MIN_AGOROT and MAX_AGOROT (0 to 99). The constants are already in the class.

Update the constructor: an invalid value is replaced with DEF_SHEKELS or DEF_AGOROT.
Complete the get and set methods. A set method ignores an invalid value.
Add two helper methods: private boolean validShekels(int shekels) and
private boolean validAgorot(int agorot), and use them in the constructor and in the set
methods.""",
        steps=["Money m1 = new Money(12, 5)",
               ("m1.getShekels()", "12"),
               ("m1.getAgorot()", "5"),
               "Money m2 = new Money(-3, 100)",
               ("m2.toString()", '"0.00"'),
               "Money m3 = new Money(7, -1)",
               ("m3.toString()", '"7.00"'),
               "m1.setAgorot(99)",
               ("m1.getAgorot()", "99"),
               "m1.setAgorot(100)",
               ("m1.getAgorot()", "99"),
               "m1.setAgorot(0)",
               ("m1.getAgorot()", "0"),
               "m1.setAgorot(-1)",
               ("m1.getAgorot()", "0"),
               "m1.setShekels(0)",
               ("m1.getShekels()", "0"),
               "m1.setShekels(-1)",
               ("m1.getShekels()", "0"),
               "m1.setShekels(250)",
               ("m1.toString()", '"250.00"')],
        examples=[0, 1, 2, 3, 4, 7, 8, 9, 10],
    ),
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
        cls="Point", story="Point", level=2,
        changed={"Point(int, int)": "add the validity check"},
        title_he="נקודה – חוקיות", title_en="Point – validity",
        text_he="""<p>כל אחת משתי הקואורדינטות חוקית כשהיא בין <code dir="ltr">MIN_COORD</code>
ל-<code dir="ltr">MAX_COORD</code> (0 עד 100). הקבועים כבר נמצאים במחלקה.</p>
<ul>
<li>עדכנו את הבנאי: ערך לא חוקי מוחלף ב-<code dir="ltr">DEF_COORD</code>.</li>
<li>השלימו את שיטות האחזור והעדכון. שיטת עדכון מתעלמת מערך לא חוקי.</li>
<li>לשתי הקואורדינטות יש אותו טווח: כתבו שיטת עזר פרטית אחת שבודקת ערך, והשתמשו בה בכל המקומות.</li>
</ul>""",
        jd="""Each of the two coordinates is valid when it is between MIN_COORD and MAX_COORD
(0 to 100). The constants are already in the class.

Update the constructor: an invalid value is replaced with DEF_COORD. Complete the get and
set methods. A set method ignores an invalid value.
Both coordinates have the same range: write one private helper method that checks a value,
and use it everywhere.""",
        steps=["Point p1 = new Point(3, 7)",
               ("p1.getX()", "3"),
               ("p1.getY()", "7"),
               "Point p2 = new Point(101, -1)",
               ("p2.toString()", '"(0, 0)"'),
               "p1.setX(100)",
               ("p1.getX()", "100"),
               "p1.setX(101)",
               ("p1.getX()", "100"),
               "p1.setY(0)",
               ("p1.getY()", "0"),
               "p1.setY(-1)",
               ("p1.getY()", "0"),
               ("p1.toString()", '"(100, 0)"')],
        examples=[0, 1, 2, 3, 4, 5, 6, 7, 8],
    ),
    dict(
        cls="Version", story="Version", level=2,
        changed={"Version(int, int, int)": "add the validity check"},
        title_he="גרסת תוכנה – חוקיות", title_en="Version – validity",
        text_he="""<p>כל אחד משלושת חלקי הגרסה חוקי כשהוא בין <code dir="ltr">MIN_PART</code>
ל-<code dir="ltr">MAX_PART</code> (0 עד 99). הקבועים כבר נמצאים במחלקה.</p>
<ul>
<li>עדכנו את הבנאי: חלק לא חוקי מוחלף ב-<code dir="ltr">DEF_PART</code>.</li>
<li>השלימו את שיטות האחזור והעדכון. שיטת עדכון מתעלמת מערך לא חוקי.</li>
<li>כתבו שיטת עזר פרטית אחת שבודקת חלק, והשתמשו בה בכל המקומות.</li>
</ul>""",
        jd="""Each of the three parts of the version is valid when it is between MIN_PART and
MAX_PART (0 to 99). The constants are already in the class.

Update the constructor: an invalid part is replaced with DEF_PART. Complete the get and set
methods. A set method ignores an invalid value.
Write one private helper method that checks a part, and use it everywhere.""",
        steps=["Version v1 = new Version(2, 10, 3)",
               ("v1.getMajor()", "2"),
               ("v1.getMinor()", "10"),
               ("v1.getPatch()", "3"),
               "Version v2 = new Version(100, 5, -1)",
               ("v2.toString()", '"0.5.0"'),
               "v1.setMajor(99)",
               ("v1.getMajor()", "99"),
               "v1.setMajor(100)",
               ("v1.getMajor()", "99"),
               "v1.setMinor(0)",
               ("v1.getMinor()", "0"),
               "v1.setMinor(-1)",
               ("v1.getMinor()", "0"),
               "v1.setPatch(99)",
               "v1.setPatch(100)",
               ("v1.toString()", '"99.0.99"')],
        examples=[0, 1, 4, 5, 6, 7, 8, 9],
    ),
    dict(
        cls="CalDate", story="CalDate", level=2,
        changed={"CalDate(int, int, int)": "add the validity check"},
        title_he="תאריך – חוקיות", title_en="Date – validity",
        text_he="""<p>בתרגילים שלנו בכל חודש יש 30 ימים, ואין שנים מעוברות. יום חוקי הוא בין
<code dir="ltr">MIN_DAY</code> ל-<code dir="ltr">MAX_DAY</code> (1 עד 30), חודש חוקי הוא בין
<code dir="ltr">MIN_MONTH</code> ל-<code dir="ltr">MAX_MONTH</code> (1 עד 12), ושנה חוקית היא לפחות
<code dir="ltr">MIN_YEAR</code> (2000). הקבועים כבר נמצאים במחלקה.</p>
<ul>
<li>עדכנו את הבנאי: ערך לא חוקי מוחלף בקבוע ברירת המחדל שלו
(<code dir="ltr">DEF_DAY</code>, <code dir="ltr">DEF_MONTH</code>, <code dir="ltr">DEF_YEAR</code>).</li>
<li>השלימו את שיטות האחזור והעדכון. שיטת עדכון מתעלמת מערך לא חוקי.</li>
<li>כתבו שיטת עזר פרטית לבדיקת כל אחד משלושת הערכים.</li>
</ul>""",
        jd="""In our exercises every month has 30 days, and there are no leap years. A valid day is
between MIN_DAY and MAX_DAY (1 to 30), a valid month is between MIN_MONTH and MAX_MONTH
(1 to 12), and a valid year is at least MIN_YEAR (2000). The constants are already in the
class.

Update the constructor: an invalid value is replaced with its default constant (DEF_DAY,
DEF_MONTH, DEF_YEAR). Complete the get and set methods. A set method ignores an invalid
value. Write a private helper method that checks each of the three values.""",
        steps=["CalDate d1 = new CalDate(5, 3, 2027)",
               ("d1.getDay()", "5"),
               ("d1.getMonth()", "3"),
               ("d1.getYear()", "2027"),
               "CalDate d2 = new CalDate(31, 13, 1999)",
               ("d2.toString()", '"01/01/2000"'),
               "CalDate d3 = new CalDate(0, 0, 2000)",
               ("d3.toString()", '"01/01/2000"'),
               "d1.setDay(30)",
               ("d1.getDay()", "30"),
               "d1.setDay(31)",
               ("d1.getDay()", "30"),
               "d1.setMonth(12)",
               ("d1.getMonth()", "12"),
               "d1.setMonth(13)",
               ("d1.getMonth()", "12"),
               "d1.setYear(2000)",
               ("d1.getYear()", "2000"),
               "d1.setYear(1999)",
               ("d1.getYear()", "2000"),
               ("d1.toString()", '"30/12/2000"')],
        examples=[0, 1, 2, 3, 4, 5, 8, 9, 10, 11],
    ),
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
        cls="Square", story="Square", level=3, constants=False,
        changed={"Square(char, int)": "add the validity check"},
        title_he="משבצת בלוח שחמט – חוקיות", title_en="Square – validity",
        text_he="""<p>עמודה חוקית היא אות קטנה בין <code dir="ltr">MIN_COLUMN</code> ל-<code dir="ltr">MAX_COLUMN</code>
(<code dir="ltr">'a'</code> עד <code dir="ltr">'h'</code>), ושורה חוקית היא בין <code dir="ltr">MIN_ROW</code>
ל-<code dir="ltr">MAX_ROW</code> (1 עד 8). ברירת המחדל היא המשבצת <code dir="ltr">a1</code>
(<code dir="ltr">DEF_COLUMN</code>, <code dir="ltr">DEF_ROW</code>).</p>
<p>הוסיפו למחלקה <code dir="ltr">Square</code> את הקבועים, עדכנו את הבנאי כך שערך לא חוקי יוחלף בברירת
המחדל, והוסיפו את השיטות שבממשק. שיטת עדכון מתעלמת מערך לא חוקי. את הבדיקות כתבו בשיטות עזר פרטיות.</p>""",
        jd="""A valid column is a small letter between MIN_COLUMN and MAX_COLUMN ('a' to 'h'), and a
valid row is between MIN_ROW and MAX_ROW (1 to 8). The default is the square a1
(DEF_COLUMN, DEF_ROW).

Add the constants to the class Square, update the constructor so that an invalid value is
replaced with the default, and add the methods of the interface. A set method ignores an
invalid value. Write the checks in private helper methods.""",
        steps=["Square q1 = new Square('e', 4)",
               ("q1.getColumn()", "'e'"),
               ("q1.getRow()", "4"),
               "Square q2 = new Square('i', 9)",
               ("q2.toString()", '"a1"'),
               "Square q3 = new Square('E', 0)",
               ("q3.toString()", '"a1"'),
               "q1.setColumn('h')",
               ("q1.getColumn()", "'h'"),
               "q1.setColumn('E')",
               ("q1.getColumn()", "'h'"),
               "q1.setColumn('a')",
               ("q1.getColumn()", "'a'"),
               "q1.setRow(1)",
               ("q1.getRow()", "1"),
               "q1.setRow(0)",
               ("q1.getRow()", "1"),
               "q1.setRow(8)",
               "q1.setRow(9)",
               ("q1.toString()", '"a8"')],
        examples=[0, 1, 2, 3, 4, 5, 6, 9, 10],
    ),
    dict(
        cls="Card", story="Card", level=3, constants=False,
        changed={"Card(int, char)": "add the validity check"},
        title_he="קלף – חוקיות", title_en="Card – validity",
        text_he="""<p>ערך חוקי הוא בין <code dir="ltr">MIN_VALUE</code> ל-<code dir="ltr">MAX_VALUE</code> (1 עד 13).
צורה חוקית היא אחת מארבע אותיות גדולות, וכל אחת מהן קבוע:
<code dir="ltr">CLUBS</code>, <code dir="ltr">DIAMONDS</code>, <code dir="ltr">HEARTS</code>,
<code dir="ltr">SPADES</code> (<code dir="ltr">'C'</code>, <code dir="ltr">'D'</code>, <code dir="ltr">'H'</code>,
<code dir="ltr">'S'</code>). ברירות המחדל: <code dir="ltr">DEF_VALUE</code> (1)
ו-<code dir="ltr">DEF_SUIT</code> (<code dir="ltr">HEARTS</code>).</p>
<p>הוסיפו למחלקה <code dir="ltr">Card</code> את הקבועים, עדכנו את הבנאי כך שערך לא חוקי יוחלף בברירת
המחדל, והוסיפו את השיטות שבממשק. שיטת עדכון מתעלמת מערך לא חוקי. את הבדיקות כתבו בשיטות עזר פרטיות.</p>""",
        jd="""A valid value is between MIN_VALUE and MAX_VALUE (1 to 13). A valid suit is one of four
capital letters, each one a constant: CLUBS, DIAMONDS, HEARTS, SPADES ('C', 'D', 'H', 'S').
The defaults: DEF_VALUE (1) and DEF_SUIT (HEARTS).

Add the constants to the class Card, update the constructor so that an invalid value is
replaced with the default, and add the methods of the interface. A set method ignores an
invalid value. Write the checks in private helper methods.""",
        steps=["Card c1 = new Card(12, 'S')",
               ("c1.getValue()", "12"),
               ("c1.getSuit()", "'S'"),
               ("c1.toString()", '"Q of S"'),
               "Card c2 = new Card(14, 'X')",
               ("c2.toString()", '"1 of H"'),
               "Card c3 = new Card(0, 'D')",
               ("c3.toString()", '"1 of D"'),
               "c1.setValue(13)",
               ("c1.getValue()", "13"),
               "c1.setValue(14)",
               ("c1.getValue()", "13"),
               "c1.setValue(1)",
               ("c1.getValue()", "1"),
               "c1.setValue(0)",
               ("c1.getValue()", "1"),
               "c1.setSuit('C')",
               ("c1.getSuit()", "'C'"),
               "c1.setSuit('s')",
               ("c1.getSuit()", "'C'"),
               "c1.setSuit('H')",
               ("c1.toString()", '"1 of H"')],
        examples=[0, 3, 4, 5, 6, 7, 16, 17, 18, 19],
    ),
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
