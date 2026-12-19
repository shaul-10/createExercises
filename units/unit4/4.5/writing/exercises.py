# Chapter 4.5 — Object Methods: the writing exercises (tools/writing4/build.py).
# Stage A: the independent exercises. The continuation questions (stage B) are planned in
# continuation_draft.md and are added here when prev/ arrives from 4.4.
CHAPTER = dict(
    keyword="objectMethods",
    chapter="4.5",
    topic_he="שיטות של האובייקט",
    topic_en="Object Methods",
    forbidden=[],
    # not before 4.6: JavaDoc
    forbidden_re=[r"/\*\*", r"@param", r"@return"],
)

EX = [
    # ── level 1: fields and declarations given ──
    dict(
        cls="Odometer", level=1,
        title_he="מד מרחק", title_en="Odometer",
        text_he="""<p>מד מרחק ברכב מראה כמה קילומטרים הרכב נסע מאז שיצא מהמפעל. מספר הקילומטרים
הוא מספר שלם, 0 או יותר. מספר שלילי בבנאי נהפך לברירת המחדל <code dir="ltr">DEF_KM</code>.</p>
<p>השלימו את המחלקה <code dir="ltr">Odometer</code>:</p>
<ul>
<li>הבנאי ו-<code dir="ltr">getKm</code>.</li>
<li><code dir="ltr">drive(int km)</code> — שיטה שמשנה את האובייקט: מוסיפה למד את הקילומטרים של
נסיעה. מספר שאינו חיובי לא משנה כלום.</li>
<li><code dir="ltr">kmSince(Odometer other)</code> — כמה קילומטרים בין שתי הקריאות של המד, תמיד
מספר חיובי או 0.</li>
<li><code dir="ltr">toString</code> — מחזירה מחרוזת כמו <code dir="ltr">15120 km</code>.</li>
</ul>""",
        jd="""A car odometer shows how many km the car has driven since it left the factory.
The km are a whole number, 0 or more. A negative number in the constructor becomes DEF_KM.

Complete the class Odometer:
- the constructor and getKm
- drive(int km) changes the object: adds the km of a drive. A number that is not
  positive changes nothing.
- kmSince(Odometer other) returns the km between the two readings, always positive or 0.
- toString returns a string such as: 15120 km""",
        steps=["Odometer o1 = new Odometer(15000)",
               ("o1.getKm()", "15000"),
               "o1.drive(120)",
               ("o1.getKm()", "15120"),
               "o1.drive(-5)",
               ("o1.getKm()", "15120"),
               ("o1.toString()", '"15120 km"'),
               "Odometer o2 = new Odometer(12000)",
               ("o1.kmSince(o2)", "3120"),
               ("o2.kmSince(o1)", "3120"),
               "Odometer o3 = new Odometer(-50)",
               ("o3.toString()", '"0 km"')],
        examples=[0, 1, 2, 3, 7, 8],
    ),
    dict(
        cls="Floor", level=1,
        title_he="קומה בבניין", title_en="Floor",
        text_he="""<p>בבניין יש קומות ממינוס 2 (חניון) עד 20. קומה מחוץ לטווח הזה נהפכת בבנאי
לברירת המחדל <code dir="ltr">DEF_FLOOR</code>, קומת הכניסה.</p>
<p>השלימו את המחלקה <code dir="ltr">Floor</code>:</p>
<ul>
<li>הבנאי ו-<code dir="ltr">getNumber</code>.</li>
<li><code dir="ltr">up()</code> — מחזירה קומה חדשה, אחת מעל. בקומה העליונה מחזירה קומה חדשה באותו
מספר. האובייקט עצמו לא משתנה.</li>
<li><code dir="ltr">down()</code> — כמו <code dir="ltr">up</code>, קומה אחת מתחת.</li>
<li><code dir="ltr">floorsTo(Floor other)</code> — כמה קומות בין שתי הקומות, תמיד מספר חיובי או 0.</li>
<li><code dir="ltr">toString</code> — מחזירה מחרוזת כמו <code dir="ltr">floor 3</code>.</li>
</ul>""",
        jd="""A building has floors from -2 (parking) to 20. A floor out of this range becomes
DEF_FLOOR, the entrance floor, in the constructor.

Complete the class Floor:
- the constructor and getNumber
- up() returns a new floor, one above. At the top floor it returns a new floor with the
  same number. The object itself does not change.
- down() is like up, one floor below.
- floorsTo(Floor other) returns the number of floors between the two, always positive or 0.
- toString returns a string such as: floor 3""",
        steps=["Floor f1 = new Floor(3)",
               ("f1.up().toString()", '"floor 4"'),
               ("f1.toString()", '"floor 3"'),
               ("f1.down().down().toString()", '"floor 1"'),
               "Floor top = new Floor(20)",
               ("top.up().toString()", '"floor 20"'),
               "Floor low = new Floor(-2)",
               ("low.down().toString()", '"floor -2"'),
               ("low.floorsTo(f1)", "5"),
               ("f1.floorsTo(low)", "5"),
               "Floor f2 = new Floor(25)",
               ("f2.getNumber()", "0")],
        examples=[0, 1, 2, 4, 5, 8],
    ),
    dict(
        cls="BasketScore", level=1,
        title_he="תוצאה במשחק כדורסל", title_en="Basketball Score",
        text_he="""<p>תוצאה במשחק כדורסל מורכבת מהנקודות של הקבוצה המארחת ומהנקודות של הקבוצה
האורחת. מספר שלילי בבנאי נהפך לברירת המחדל <code dir="ltr">DEF_POINTS</code>. סל שווה בין
<code dir="ltr">MIN_SHOT</code> ל-<code dir="ltr">MAX_SHOT</code> נקודות.</p>
<p>השלימו את המחלקה <code dir="ltr">BasketScore</code>:</p>
<ul>
<li>הבנאי.</li>
<li><code dir="ltr">total()</code> — סך הנקודות של שתי הקבוצות.</li>
<li><code dir="ltr">gap()</code> — הפער בין הקבוצות, תמיד מספר חיובי או 0.</li>
<li><code dir="ltr">addHome(int points)</code> — מחזירה תוצאה חדשה, אחרי סל של הקבוצה המארחת. סל
לא חוקי — מחזירה תוצאה חדשה זהה. האובייקט עצמו לא משתנה.</li>
<li><code dir="ltr">addAway(int points)</code> — אותו דבר לקבוצה האורחת.</li>
<li><code dir="ltr">toString</code> — מחזירה מחרוזת כמו <code dir="ltr">54 : 48</code>.</li>
</ul>""",
        jd="""A basketball score has the points of the home team and of the away team.
A negative number in the constructor becomes DEF_POINTS. A basket is worth MIN_SHOT to
MAX_SHOT points.

Complete the class BasketScore:
- the constructor
- total() returns the points of both teams together.
- gap() returns the gap between the teams, always positive or 0.
- addHome(int points) returns a new score after a basket of the home team. For a basket
  that is not valid it returns a new, equal score. The object itself does not change.
- addAway(int points) does the same for the away team.
- toString returns a string such as: 54 : 48""",
        steps=["BasketScore s1 = new BasketScore(54, 48)",
               ("s1.total()", "102"),
               ("s1.gap()", "6"),
               ("s1.addHome(3).toString()", '"57 : 48"'),
               ("s1.toString()", '"54 : 48"'),
               ("s1.addAway(2).addAway(2).toString()", '"54 : 52"'),
               ("s1.addHome(5).toString()", '"54 : 48"'),
               ("s1.addAway(0).toString()", '"54 : 48"'),
               "BasketScore s2 = new BasketScore(40, 47)",
               ("s2.gap()", "7"),
               "BasketScore s3 = new BasketScore(-3, 10)",
               ("s3.toString()", '"0 : 10"')],
        examples=[0, 1, 2, 3, 4, 6],
    ),

    # ── level 2: declarations given, the student defines the fields ──
    dict(
        cls="Tile", level=2,
        title_he="אריח", title_en="Tile",
        text_he="""<p>לאריח יש רוחב וגובה בסנטימטרים, מספרים שלמים בין <code dir="ltr">MIN_SIDE</code>
ל-<code dir="ltr">MAX_SIDE</code>. צלע מחוץ לטווח נהפכת בבנאי לברירת המחדל
<code dir="ltr">DEF_SIDE</code>.</p>
<p>הגדירו את התכונות, והשלימו את המחלקה <code dir="ltr">Tile</code>:</p>
<ul>
<li>הבנאי.</li>
<li><code dir="ltr">area()</code> — השטח, ו-<code dir="ltr">perimeter()</code> — ההיקף.</li>
<li><code dir="ltr">rotated()</code> — מחזירה אריח חדש, מסובב: הרוחב והגובה מתחלפים. האובייקט עצמו
לא משתנה.</li>
<li><code dir="ltr">areaDifference(Tile other)</code> — ההפרש בין שטחי שני האריחים, תמיד מספר חיובי
או 0.</li>
<li><code dir="ltr">toString</code> — מחזירה מחרוזת כמו <code dir="ltr">20x40 cm</code>.</li>
</ul>""",
        jd="""A tile has a width and a height in cm, whole numbers from MIN_SIDE to MAX_SIDE.
A side out of range becomes DEF_SIDE in the constructor.

Define the fields and complete the class Tile:
- the constructor
- area() returns the area, and perimeter() the perimeter.
- rotated() returns a new, rotated tile: the width and the height are swapped. The object
  itself does not change.
- areaDifference(Tile other) returns the difference between the areas of the two tiles,
  always positive or 0.
- toString returns a string such as: 20x40 cm""",
        steps=["Tile t1 = new Tile(20, 40)",
               ("t1.area()", "800"),
               ("t1.perimeter()", "120"),
               ("t1.rotated().toString()", '"40x20 cm"'),
               ("t1.toString()", '"20x40 cm"'),
               "Tile t2 = new Tile(30, 30)",
               ("t1.areaDifference(t2)", "100"),
               ("t2.areaDifference(t1)", "100"),
               "Tile t3 = new Tile(-5, 150)",
               ("t3.toString()", '"10x10 cm"'),
               ("t3.area()", "100")],
        examples=[0, 1, 2, 3, 4, 5, 6],
    ),
    dict(
        cls="Cabin", level=2,
        title_he="תא בגלגל ענק", title_en="Ferris Wheel Cabin",
        text_he="""<p>בגלגל ענק יש תאים ממוספרים מ-<code dir="ltr">MIN_CABIN</code> עד
<code dir="ltr">MAX_CABIN</code>, במעגל: אחרי התא האחרון מגיע שוב התא הראשון. מספר מחוץ לטווח
נהפך בבנאי לברירת המחדל <code dir="ltr">DEF_CABIN</code>.</p>
<p>הגדירו את התכונות, והשלימו את המחלקה <code dir="ltr">Cabin</code>:</p>
<ul>
<li>הבנאי.</li>
<li><code dir="ltr">getNext()</code> — מחזירה תא חדש: התא הבא במעגל.</li>
<li><code dir="ltr">getNext(int steps)</code> — מחזירה את התא שנמצא כמה צעדים קדימה במעגל. השיטה
מחשבת את המספר החדש בחשבון בלבד, בלי תנאים (רמז: <code dir="ltr">%</code>), ושולחת אותו לבנאי.
כך מספר צעדים שלילי שמביא למספר מחוץ לטווח נותן את ברירת המחדל.</li>
<li><code dir="ltr">stepsTo(Cabin other)</code> — כמה צעדים קדימה מהתא הזה עד התא
<code dir="ltr">other</code>.</li>
<li><code dir="ltr">toString</code> — מחזירה מחרוזת כמו <code dir="ltr">cabin 7</code>.</li>
</ul>
<p>שתי שיטות בשם <code dir="ltr">getNext</code>: זו העמסה. החתימות שונות במספר הפרמטרים.</p>""",
        jd="""A Ferris wheel has cabins numbered from MIN_CABIN to MAX_CABIN, in a circle: after
the last cabin comes the first one again. A number out of range becomes DEF_CABIN in the
constructor.

Define the fields and complete the class Cabin:
- the constructor
- getNext() returns a new cabin: the next one in the circle.
- getNext(int steps) returns the cabin that is steps ahead in the circle. The method
  computes the new number with arithmetic only, no conditions (hint: %), and sends it to
  the constructor. So a negative number of steps that leads out of range gives the default.
- stepsTo(Cabin other) returns how many steps ahead other is from this cabin.
- toString returns a string such as: cabin 7""",
        steps=["Cabin c1 = new Cabin(24)",
               ("c1.getNext().toString()", '"cabin 1"'),
               ("c1.toString()", '"cabin 24"'),
               "Cabin c2 = new Cabin(3)",
               ("c2.getNext().toString()", '"cabin 4"'),
               ("c2.getNext(30).toString()", '"cabin 9"'),
               ("c2.getNext(-1).toString()", '"cabin 2"'),
               ("c2.getNext(-5).toString()", '"cabin 1"'),
               ("c2.stepsTo(c1)", "21"),
               ("c1.stepsTo(c2)", "3"),
               ("c2.stepsTo(c2)", "0"),
               "c2 = c2.getNext(5)",
               ("c2.toString()", '"cabin 8"')],
        examples=[0, 1, 2, 3, 5, 8, 9],
    ),

    # ── level 3: only the class name is given ──
    dict(
        cls="CookieBatch", level=3,
        title_he="מנת עוגיות", title_en="Cookie Batch",
        text_he="""<p>מתכון למנת עוגיות קובע כמה עוגיות יוצאות ממנה וכמה גרם סוכר צריך לכולן.</p>
<p>כתבו את המחלקה <code dir="ltr">CookieBatch</code>:</p>
<ul>
<li>קבועים: <code dir="ltr">MIN_COOKIES</code> = 1, <code dir="ltr">DEF_COOKIES</code> = 12,
<code dir="ltr">MIN_SUGAR</code> = 0, <code dir="ltr">DEF_SUGAR</code> = 240.</li>
<li>בנאי שמקבל מספר עוגיות וגרם סוכר. ערך שקטן מהמינימום נהפך לברירת המחדל שלו.</li>
<li><code dir="ltr">sugarPerCookie()</code> — כמה גרם סוכר לעוגייה אחת, במספר שלם (החלק השבור
נזרק).</li>
<li><code dir="ltr">scaled(int cookies)</code> — מחזירה מנה חדשה למספר העוגיות שהתקבל, עם אותה כמות
סוכר לעוגייה. השיטה <strong>משתמשת ב-<code dir="ltr">sugarPerCookie</code></strong>, ושולחת את
הערכים לבנאי, שמטפל בערכים לא חוקיים.</li>
<li><code dir="ltr">toString</code> — מחזירה מחרוזת כמו <code dir="ltr">30 cookies, 600 g sugar</code>.</li>
</ul>""",
        jd="""A cookie recipe says how many cookies a batch makes and how many grams of sugar
they all need.

Write the class CookieBatch:
- constants: MIN_COOKIES = 1, DEF_COOKIES = 12, MIN_SUGAR = 0, DEF_SUGAR = 240
- a constructor that gets the number of cookies and the grams of sugar. A value below the
  minimum becomes its default.
- sugarPerCookie() returns the grams of sugar for one cookie, as a whole number (the
  fraction is dropped).
- scaled(int cookies) returns a new batch for the given number of cookies, with the same
  sugar per cookie. The method uses sugarPerCookie and sends the values to the
  constructor, which handles values that are not valid.
- toString returns a string such as: 30 cookies, 600 g sugar""",
        steps=["CookieBatch b1 = new CookieBatch(12, 240)",
               ("b1.sugarPerCookie()", "20"),
               ("b1.scaled(30).toString()", '"30 cookies, 600 g sugar"'),
               ("b1.toString()", '"12 cookies, 240 g sugar"'),
               "CookieBatch b2 = new CookieBatch(8, 100)",
               ("b2.sugarPerCookie()", "12"),
               ("b2.scaled(5).toString()", '"5 cookies, 60 g sugar"'),
               ("b1.scaled(-4).toString()", '"12 cookies, 240 g sugar"'),
               "CookieBatch b3 = new CookieBatch(0, -10)",
               ("b3.toString()", '"12 cookies, 240 g sugar"')],
        examples=[0, 1, 2, 3, 4, 5],
    ),
    dict(
        cls="Garage", level=3,
        title_he="חניון", title_en="Parking Garage",
        text_he="""<p>לחניון יש מספר מקומות (קיבולת) ומספר מכוניות שחונות בו כרגע.</p>
<p>כתבו את המחלקה <code dir="ltr">Garage</code>:</p>
<ul>
<li>קבועים: <code dir="ltr">MIN_CAPACITY</code> = 1, <code dir="ltr">DEF_CAPACITY</code> = 50,
<code dir="ltr">MIN_CARS</code> = 0, <code dir="ltr">DEF_CARS</code> = 0.</li>
<li>בנאי שמקבל קיבולת ומספר מכוניות. קיבולת קטנה מהמינימום נהפכת לברירת המחדל. מספר מכוניות
שלילי או גדול מהקיבולת נהפך לברירת המחדל.</li>
<li><code dir="ltr">getCars()</code> ו-<code dir="ltr">freeSpots()</code> — מספר המקומות הפנויים.</li>
<li><code dir="ltr">isFull()</code> — האם אין מקום פנוי. השיטה <strong>משתמשת
ב-<code dir="ltr">freeSpots</code></strong>.</li>
<li><code dir="ltr">enter(int cars)</code> — שיטה שמשנה את האובייקט: מכניסה מכוניות, אבל רק כמה שיש
להן מקום. השיטה <strong>משתמשת ב-<code dir="ltr">freeSpots</code></strong>. מספר שאינו חיובי לא
משנה כלום.</li>
<li><code dir="ltr">enter()</code> — העמסה: מכניסה מכונית אחת, בעזרת
<code dir="ltr">enter(int cars)</code>.</li>
<li><code dir="ltr">leave(int cars)</code> — מוציאה מכוניות. אם התבקשו יותר מכוניות ממה שיש, החניון
מתרוקן. מספר שאינו חיובי לא משנה כלום.</li>
<li><code dir="ltr">toString</code> — מחזירה מחרוזת כמו <code dir="ltr">45/50 cars</code>.</li>
</ul>""",
        jd="""A parking garage has a number of places (capacity) and the number of cars that are
parked in it now.

Write the class Garage:
- constants: MIN_CAPACITY = 1, DEF_CAPACITY = 50, MIN_CARS = 0, DEF_CARS = 0
- a constructor that gets the capacity and the number of cars. A capacity below the
  minimum becomes the default. A number of cars that is negative or above the capacity
  becomes the default.
- getCars() and freeSpots(), the number of free places.
- isFull() tells whether there is no free place. It uses freeSpots.
- enter(int cars) changes the object: lets cars in, but only as many as there is room
  for. It uses freeSpots. A number that is not positive changes nothing.
- enter() (overloading) lets one car in, using enter(int cars).
- leave(int cars) lets cars out. If more cars are asked for than there are, the garage
  becomes empty. A number that is not positive changes nothing.
- toString returns a string such as: 45/50 cars""",
        steps=["Garage g1 = new Garage(50, 45)",
               ("g1.freeSpots()", "5"),
               ("g1.isFull()", "false"),
               "g1.enter(8)",
               ("g1.getCars()", "50"),
               ("g1.isFull()", "true"),
               "g1.leave(10)",
               ("g1.toString()", '"40/50 cars"'),
               "g1.enter()",
               ("g1.getCars()", "41"),
               "g1.enter(-3)",
               ("g1.getCars()", "41"),
               "g1.leave(60)",
               ("g1.toString()", '"0/50 cars"'),
               "Garage g2 = new Garage(-3, 10)",
               ("g2.toString()", '"10/50 cars"'),
               "Garage g3 = new Garage(20, 25)",
               ("g3.toString()", '"0/20 cars"')],
        examples=[0, 1, 3, 4, 5, 6, 7, 8, 9],
    ),
]
