# Chapter 4.5 — Object Methods: the writing exercises (tools/writing4/build.py).
# Stage A: the independent exercises. The continuation questions (stage B) are planned in
# continuation_draft.md and are added here when prev/ arrives from 4.4.
# The question wording is composed by the tool (unit4_shared.md 4.10): represents, desc, reqs.
CHAPTER = dict(
    keyword="objectMethods",
    chapter="4.5",
    topic_he="שיטות של האובייקט",
    topic_en="Object Methods",
    forbidden=[],
    # not before 4.6: JavaDoc
    forbidden_re=[r"/\*\*", r"@param", r"@return"],
)

FIELDS_HE = "הגדירו את התכונות."
FIELDS_EN = "Define the fields."


def c(code):
    return f'<code dir="ltr">{code}</code>'


EX = [
    # ── level 1: fields and declarations given ──
    dict(
        cls="Odometer", level=1,
        title_he="מד מרחק", title_en="Odometer",
        represents_he="מד מרחק ברכב", represents_en="a car odometer",
        desc_he="מד המרחק מראה כמה קילומטרים הרכב נסע מאז שיצא מהמפעל. מספר הקילומטרים הוא מספר שלם, "
                f"0 או יותר. מספר שלילי בבנאי נהפך לברירת המחדל {c('DEF_KM')}.",
        desc_en="The odometer shows how many km the car has driven since it left the factory. "
                "The km are a whole number, 0 or more. A negative number in the constructor "
                "becomes DEF_KM.",
        reqs_he=["בנאי המקבל מספר קילומטרים.",
                 f"השיטה {c('getKm')}, שמחזירה את מספר הקילומטרים.",
                 f"השיטה {c('drive(int km)')}, שמשנה את האובייקט: מוסיפה למד את הקילומטרים של נסיעה. "
                 "מספר שאינו חיובי לא משנה כלום.",
                 f"השיטה {c('kmSince(Odometer other)')}, שמחזירה כמה קילומטרים יש בין שתי הקריאות של "
                 "המד, תמיד מספר חיובי או 0.",
                 f"השיטה {c('toString')}, שמחזירה מחרוזת כמו {c('15120 km')}."],
        reqs_en=["A constructor that gets a number of km.",
                 "The method getKm, which returns the km.",
                 "The method drive(int km), which changes the object: adds the km of a drive. "
                 "A number that is not positive changes nothing.",
                 "The method kmSince(Odometer other), which returns the km between the two "
                 "readings, always positive or 0.",
                 "The method toString, which returns a string such as: 15120 km"],
        steps=["Odometer o1 = new Odometer(15000)",
               ("o1.getKm()", "15000"),
               "o1.drive(120)",
               ("o1.getKm()", "15120"),
               "o1.drive(-5)",
               ("o1.getKm()", "15120"),
               "o1.drive(1)",
               ("o1.getKm()", "15121"),
               ("o1.toString()", '"15121 km"'),
               "Odometer o2 = new Odometer(12000)",
               ("o1.kmSince(o2)", "3121"),
               ("o2.kmSince(o1)", "3121"),
               "Odometer o3 = new Odometer(-1)",
               ("o3.toString()", '"0 km"'),
               # the first object again: fails when the fields are static
               ("o1.getKm()", "15121")],
        examples=[0, 1, 2, 3, 9, 10],
    ),
    dict(
        cls="Floor", level=1,
        title_he="קומה בבניין", title_en="Floor",
        represents_he="קומה בבניין", represents_en="a floor in a building",
        desc_he="בבניין יש קומות ממינוס 2 (חניון) עד 20. קומה מחוץ לטווח הזה נהפכת בבנאי לברירת "
                f"המחדל {c('DEF_FLOOR')}, קומת הכניסה.",
        desc_en="The building has floors from -2 (parking) to 20. A floor out of this range "
                "becomes DEF_FLOOR, the entrance floor, in the constructor.",
        reqs_he=["בנאי המקבל מספר קומה.",
                 f"השיטה {c('getNumber')}, שמחזירה את מספר הקומה.",
                 f"השיטה {c('up()')}, שמחזירה קומה חדשה, אחת מעל. בקומה העליונה היא מחזירה קומה "
                 "חדשה באותו מספר. האובייקט עצמו לא משתנה.",
                 f"השיטה {c('down()')}, כמו {c('up')}, קומה אחת מתחת.",
                 f"השיטה {c('floorsTo(Floor other)')}, שמחזירה כמה קומות יש בין שתי הקומות, תמיד "
                 "מספר חיובי או 0.",
                 f"השיטה {c('toString')}, שמחזירה מחרוזת כמו {c('floor 3')}."],
        reqs_en=["A constructor that gets a floor number.",
                 "The method getNumber, which returns the floor number.",
                 "The method up(), which returns a new floor, one above. At the top floor it "
                 "returns a new floor with the same number. The object itself does not change.",
                 "The method down(), like up, one floor below.",
                 "The method floorsTo(Floor other), which returns the number of floors between "
                 "the two, always positive or 0.",
                 "The method toString, which returns a string such as: floor 3"],
        steps=["Floor f1 = new Floor(3)",
               ("f1.up().toString()", '"floor 4"'),
               ("f1.toString()", '"floor 3"'),
               ("f1.down().down().toString()", '"floor 1"'),
               "Floor top = new Floor(20)",
               ("top.up().toString()", '"floor 20"'),
               ("top.down().toString()", '"floor 19"'),
               ("new Floor(19).up().toString()", '"floor 20"'),
               "Floor low = new Floor(-2)",
               ("low.down().toString()", '"floor -2"'),
               ("low.up().toString()", '"floor -1"'),
               ("new Floor(-1).down().toString()", '"floor -2"'),
               ("low.floorsTo(f1)", "5"),
               ("f1.floorsTo(low)", "5"),
               ("new Floor(21).getNumber()", "0"),
               ("new Floor(-3).getNumber()", "0"),
               # the first object again: fails when the fields are static
               ("f1.getNumber()", "3")],
        examples=[0, 1, 2, 4, 5, 12],
    ),
    dict(
        cls="BasketScore", level=1,
        title_he="תוצאה במשחק כדורסל", title_en="Basketball Score",
        represents_he="תוצאה במשחק כדורסל", represents_en="a basketball score",
        desc_he="התוצאה מורכבת מהנקודות של הקבוצה המארחת ומהנקודות של הקבוצה האורחת. מספר שלילי "
                f"בבנאי נהפך לברירת המחדל {c('DEF_POINTS')}. סל שווה בין {c('MIN_SHOT')} "
                f"ל-{c('MAX_SHOT')} נקודות.",
        desc_en="The score has the points of the home team and of the away team. A negative "
                "number in the constructor becomes DEF_POINTS. A basket is worth MIN_SHOT to "
                "MAX_SHOT points.",
        reqs_he=["בנאי המקבל את הנקודות של הקבוצה המארחת ושל הקבוצה האורחת.",
                 f"השיטה {c('total()')}, שמחזירה את סך הנקודות של שתי הקבוצות.",
                 f"השיטה {c('gap()')}, שמחזירה את הפער בין הקבוצות, תמיד מספר חיובי או 0.",
                 f"השיטה {c('addHome(int points)')}, שמחזירה תוצאה חדשה, אחרי סל של הקבוצה המארחת. "
                 "לסל לא חוקי היא מחזירה תוצאה חדשה זהה. האובייקט עצמו לא משתנה.",
                 f"השיטה {c('addAway(int points)')}, אותו דבר לקבוצה האורחת.",
                 f"השיטה {c('toString')}, שמחזירה מחרוזת כמו {c('54 : 48')}."],
        reqs_en=["A constructor that gets the points of the home team and of the away team.",
                 "The method total(), which returns the points of both teams together.",
                 "The method gap(), which returns the gap between the teams, always positive or 0.",
                 "The method addHome(int points), which returns a new score after a basket of the "
                 "home team. For a basket that is not valid it returns a new, equal score. The "
                 "object itself does not change.",
                 "The method addAway(int points), the same for the away team.",
                 "The method toString, which returns a string such as: 54 : 48"],
        steps=["BasketScore s1 = new BasketScore(54, 48)",
               ("s1.total()", "102"),
               ("s1.gap()", "6"),
               ("s1.addHome(3).toString()", '"57 : 48"'),
               ("s1.toString()", '"54 : 48"'),
               ("s1.addHome(1).toString()", '"55 : 48"'),
               ("s1.addHome(4).toString()", '"54 : 48"'),
               ("s1.addHome(0).toString()", '"54 : 48"'),
               ("s1.addAway(3).toString()", '"54 : 51"'),
               ("s1.addAway(1).addAway(2).toString()", '"54 : 51"'),
               ("s1.addAway(4).toString()", '"54 : 48"'),
               ("s1.addAway(0).toString()", '"54 : 48"'),
               "BasketScore s2 = new BasketScore(40, 47)",
               ("s2.gap()", "7"),
               "BasketScore s3 = new BasketScore(-1, 10)",
               ("s3.toString()", '"0 : 10"'),
               "BasketScore s4 = new BasketScore(10, -1)",
               ("s4.toString()", '"10 : 0"'),
               # the first object again: fails when the fields are static
               ("s1.toString()", '"54 : 48"')],
        examples=[0, 1, 2, 3, 4, 6],
    ),

    # ── level 2: declarations given, the student defines the fields ──
    dict(
        cls="Tile", level=2,
        title_he="אריח", title_en="Tile",
        represents_he="אריח", represents_en="a tile",
        desc_he=f"לאריח יש רוחב וגובה בסנטימטרים, מספרים שלמים בין {c('MIN_SIDE')} ל-{c('MAX_SIDE')}. "
                f"צלע מחוץ לטווח נהפכת בבנאי לברירת המחדל {c('DEF_SIDE')}.",
        desc_en="A tile has a width and a height in cm, whole numbers from MIN_SIDE to MAX_SIDE. "
                "A side out of range becomes DEF_SIDE in the constructor.",
        reqs_he=[FIELDS_HE,
                 "בנאי המקבל רוחב וגובה.",
                 f"השיטה {c('area()')}, שמחזירה את השטח, והשיטה {c('perimeter()')}, שמחזירה את ההיקף.",
                 f"השיטה {c('rotated()')}, שמחזירה אריח חדש, מסובב: הרוחב והגובה מתחלפים. האובייקט "
                 "עצמו לא משתנה.",
                 f"השיטה {c('areaDifference(Tile other)')}, שמחזירה את ההפרש בין שטחי שני האריחים, "
                 "תמיד מספר חיובי או 0.",
                 f"השיטה {c('toString')}, שמחזירה מחרוזת כמו {c('20x40 cm')}."],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a width and a height.",
                 "The method area(), which returns the area, and the method perimeter(), which "
                 "returns the perimeter.",
                 "The method rotated(), which returns a new, rotated tile: the width and the "
                 "height are swapped. The object itself does not change.",
                 "The method areaDifference(Tile other), which returns the difference between "
                 "the areas of the two tiles, always positive or 0.",
                 "The method toString, which returns a string such as: 20x40 cm"],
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
               ("t3.area()", "100"),
               ("new Tile(1, 100).toString()", '"1x100 cm"'),
               ("new Tile(100, 1).toString()", '"100x1 cm"'),
               ("new Tile(0, 101).toString()", '"10x10 cm"'),
               ("new Tile(101, 0).toString()", '"10x10 cm"'),
               # the first object again: fails when the fields are static
               ("t1.toString()", '"20x40 cm"')],
        examples=[0, 1, 2, 3, 4, 5, 6],
    ),
    dict(
        cls="Cabin", level=2,
        title_he="תא בגלגל ענק", title_en="Ferris Wheel Cabin",
        represents_he="תא בגלגל ענק", represents_en="a cabin of a Ferris wheel",
        desc_he=f"בגלגל ענק יש תאים ממוספרים מ-{c('MIN_CABIN')} עד {c('MAX_CABIN')}, במעגל: אחרי התא "
                "האחרון מגיע שוב התא הראשון. מספר מחוץ לטווח נהפך בבנאי לברירת המחדל "
                f"{c('DEF_CABIN')}.",
        desc_en="A Ferris wheel has cabins numbered from MIN_CABIN to MAX_CABIN, in a circle: after "
                "the last cabin comes the first one again. A number out of range becomes "
                "DEF_CABIN in the constructor.",
        reqs_he=[FIELDS_HE,
                 "בנאי המקבל מספר תא.",
                 f"השיטה {c('getNext()')}, שמחזירה תא חדש: התא הבא במעגל.",
                 f"השיטה {c('getNext(int steps)')}, שמחזירה את התא שנמצא כמה צעדים קדימה במעגל. השיטה "
                 f"מחשבת את המספר החדש בחשבון בלבד, בלי תנאים (רמז: {c('%')}), ושולחת אותו לבנאי. כך "
                 "מספר צעדים שלילי שמביא למספר מחוץ לטווח נותן את ברירת המחדל. שתי שיטות בשם "
                 f"{c('getNext')}: זו העמסה, והחתימות שונות במספר הפרמטרים.",
                 f"השיטה {c('stepsTo(Cabin other)')}, שמחזירה כמה צעדים קדימה יש מהתא הזה עד התא "
                 f"{c('other')}.",
                 f"השיטה {c('toString')}, שמחזירה מחרוזת כמו {c('cabin 7')}."],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a cabin number.",
                 "The method getNext(), which returns a new cabin: the next one in the circle.",
                 "The method getNext(int steps), which returns the cabin that is steps ahead in "
                 "the circle. The method computes the new number with arithmetic only, no "
                 "conditions (hint: %), and sends it to the constructor. So a negative number of "
                 "steps that leads out of range gives the default. Two methods named getNext: "
                 "this is overloading, and the signatures differ in the number of parameters.",
                 "The method stepsTo(Cabin other), which returns how many steps ahead other is "
                 "from this cabin.",
                 "The method toString, which returns a string such as: cabin 7"],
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
               ("new Cabin(25).toString()", '"cabin 1"'),
               ("new Cabin(0).toString()", '"cabin 1"'),
               ("new Cabin(23).getNext().toString()", '"cabin 24"'),
               "c2 = c2.getNext(5)",
               ("c2.toString()", '"cabin 8"'),
               # the first object again: fails when the fields are static
               ("c1.toString()", '"cabin 24"')],
        examples=[0, 1, 2, 3, 5, 8, 9],
    ),

    # ── level 3: only the class name is given ──
    dict(
        cls="CookieBatch", level=3,
        title_he="מנת עוגיות", title_en="Cookie Batch",
        represents_he="מנת עוגיות", represents_en="a batch of cookies",
        desc_he="המתכון קובע כמה עוגיות יוצאות מהמנה וכמה גרם סוכר צריך לכולן.",
        desc_en="The recipe says how many cookies the batch makes and how many grams of sugar "
                "they all need.",
        reqs_he=[FIELDS_HE,
                 f"הקבועים {c('MIN_COOKIES')} = 1, {c('DEF_COOKIES')} = 12, {c('MIN_SUGAR')} = 0, "
                 f"{c('DEF_SUGAR')} = 240.",
                 "בנאי המקבל מספר עוגיות וגרם סוכר. ערך שקטן מהמינימום נהפך לברירת המחדל שלו.",
                 f"השיטה {c('sugarPerCookie()')}, שמחזירה כמה גרם סוכר יש לעוגייה אחת, במספר שלם "
                 "(החלק השבור נזרק).",
                 f"השיטה {c('scaled(int cookies)')}, שמחזירה מנה חדשה למספר העוגיות שהתקבל, עם אותה "
                 f"כמות סוכר לעוגייה. השיטה <strong>משתמשת ב-{c('sugarPerCookie')}</strong>, ושולחת "
                 "את הערכים לבנאי, שמטפל בערכים לא חוקיים.",
                 f"השיטה {c('toString')}, שמחזירה מחרוזת כמו {c('30 cookies, 600 g sugar')}."],
        reqs_en=[FIELDS_EN,
                 "The constants MIN_COOKIES = 1, DEF_COOKIES = 12, MIN_SUGAR = 0, DEF_SUGAR = 240.",
                 "A constructor that gets a number of cookies and grams of sugar. A value below "
                 "the minimum becomes its default.",
                 "The method sugarPerCookie(), which returns the grams of sugar for one cookie, "
                 "as a whole number (the fraction is dropped).",
                 "The method scaled(int cookies), which returns a new batch for the given number "
                 "of cookies, with the same sugar per cookie. The method uses sugarPerCookie and "
                 "sends the values to the constructor, which handles values that are not valid.",
                 "The method toString, which returns a string such as: 30 cookies, 600 g sugar"],
        steps=["CookieBatch b1 = new CookieBatch(12, 240)",
               ("b1.sugarPerCookie()", "20"),
               ("b1.scaled(30).toString()", '"30 cookies, 600 g sugar"'),
               ("b1.toString()", '"12 cookies, 240 g sugar"'),
               "CookieBatch b2 = new CookieBatch(8, 100)",
               ("b2.sugarPerCookie()", "12"),
               ("b2.scaled(5).toString()", '"5 cookies, 60 g sugar"'),
               ("b1.scaled(-4).toString()", '"12 cookies, 240 g sugar"'),
               "CookieBatch b3 = new CookieBatch(0, -1)",
               ("b3.toString()", '"12 cookies, 240 g sugar"'),
               "CookieBatch b4 = new CookieBatch(1, 0)",
               ("b4.toString()", '"1 cookies, 0 g sugar"'),
               ("b4.scaled(6).toString()", '"6 cookies, 0 g sugar"'),
               # the first object again: fails when the fields are static
               ("b1.toString()", '"12 cookies, 240 g sugar"')],
        examples=[0, 1, 2, 3, 4, 5],
    ),
    dict(
        cls="Garage", level=3,
        title_he="חניון", title_en="Parking Garage",
        represents_he="חניון", represents_en="a parking garage",
        desc_he="לחניון יש מספר מקומות (קיבולת) ומספר מכוניות שחונות בו כרגע.",
        desc_en="A parking garage has a number of places (capacity) and the number of cars that "
                "are parked in it now.",
        reqs_he=[FIELDS_HE,
                 f"הקבועים {c('MIN_CAPACITY')} = 1, {c('DEF_CAPACITY')} = 50, {c('MIN_CARS')} = 0, "
                 f"{c('DEF_CARS')} = 0.",
                 "בנאי המקבל קיבולת ומספר מכוניות. קיבולת קטנה מהמינימום נהפכת לברירת המחדל. מספר "
                 "מכוניות שלילי או גדול מהקיבולת נהפך לברירת המחדל.",
                 f"השיטה {c('getCars()')}, שמחזירה את מספר המכוניות, והשיטה {c('freeSpots()')}, "
                 "שמחזירה את מספר המקומות הפנויים.",
                 f"השיטה {c('isFull()')}, שמחזירה האם אין מקום פנוי. השיטה <strong>משתמשת "
                 f"ב-{c('freeSpots')}</strong>.",
                 f"השיטה {c('enter(int cars)')}, שמשנה את האובייקט: מכניסה מכוניות, אבל רק כמה שיש "
                 f"להן מקום. השיטה <strong>משתמשת ב-{c('freeSpots')}</strong>. מספר שאינו חיובי לא "
                 "משנה כלום.",
                 f"השיטה {c('enter()')}, העמסה: מכניסה מכונית אחת, בעזרת {c('enter(int cars)')}.",
                 f"השיטה {c('leave(int cars)')}, שמוציאה מכוניות. אם התבקשו יותר מכוניות ממה שיש, "
                 "החניון מתרוקן. מספר שאינו חיובי לא משנה כלום.",
                 f"השיטה {c('toString')}, שמחזירה מחרוזת כמו {c('45/50 cars')}."],
        reqs_en=[FIELDS_EN,
                 "The constants MIN_CAPACITY = 1, DEF_CAPACITY = 50, MIN_CARS = 0, DEF_CARS = 0.",
                 "A constructor that gets the capacity and the number of cars. A capacity below "
                 "the minimum becomes the default. A number of cars that is negative or above "
                 "the capacity becomes the default.",
                 "The method getCars(), which returns the number of cars, and the method "
                 "freeSpots(), which returns the number of free places.",
                 "The method isFull(), which tells whether there is no free place. It uses "
                 "freeSpots.",
                 "The method enter(int cars), which changes the object: lets cars in, but only as "
                 "many as there is room for. It uses freeSpots. A number that is not positive "
                 "changes nothing.",
                 "The method enter() (overloading), which lets one car in, using enter(int cars).",
                 "The method leave(int cars), which lets cars out. If more cars are asked for than "
                 "there are, the garage becomes empty. A number that is not positive changes "
                 "nothing.",
                 "The method toString, which returns a string such as: 45/50 cars"],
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
               "g1.leave(-2)",
               ("g1.getCars()", "41"),
               "g1.enter(9)",
               ("g1.getCars()", "50"),
               "g1.leave(1)",
               ("g1.getCars()", "49"),
               ("g1.isFull()", "false"),
               "Garage g2 = new Garage(-3, 10)",
               ("g2.toString()", '"10/50 cars"'),
               ("new Garage(0, 0).toString()", '"0/50 cars"'),
               ("new Garage(1, 1).isFull()", "true"),
               ("new Garage(20, 20).toString()", '"20/20 cars"'),
               ("new Garage(20, 21).toString()", '"0/20 cars"'),
               ("new Garage(20, -1).toString()", '"0/20 cars"'),
               "g2.leave(60)",
               ("g2.toString()", '"0/50 cars"'),
               # the first object again: fails when the fields are static
               ("g1.toString()", '"49/50 cars"')],
        examples=[0, 1, 3, 4, 5, 6, 7, 8, 9],
    ),
]
