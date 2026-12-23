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
               ("o1.toString()", '"15120 km"'),
               "Odometer o2 = new Odometer(12000)",
               ("o1.kmSince(o2)", "3120"),
               ("o2.kmSince(o1)", "3120"),
               "o1.drive(-5)",
               ("o1.getKm()", "15120"),
               "o1.drive(1)",
               ("o1.getKm()", "15121"),
               "Odometer o3 = new Odometer(-1)",
               ("o3.toString()", '"0 km"'),
               # the first object again: fails when the fields are static
               ("o1.getKm()", "15121")],
        examples=[0, 1, 2, 3, 4, 5, 6],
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
        examples=[0, 1, 2, 4, 5, 8, 12],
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


# ── stage B: the story continuations (prev/ from 4.4; methods are added, nothing changes) ──

def story(cls, level, title_he, title_en, rep_he, rep_en, desc_he, desc_en, reqs_he, reqs_en, steps,
          examples):
    verb_he, verb_en = ("הוסיפו את", "Add") if level == 3 else ("השלימו את", "Complete")
    return dict(cls=cls, story=cls, level=level, title_he=title_he, title_en=title_en,
                represents_he=rep_he, represents_en=rep_en, desc_he=desc_he, desc_en=desc_en,
                reqs_he=[f"{verb_he} {r}" for r in reqs_he], reqs_en=[f"{verb_en} {r}" for r in reqs_en],
                steps=steps, examples=examples)


NEW_HE = "הנתונים של האובייקט החדש עוברים דרך הבנאי, ולכן ערך שיוצא מהטווח נהפך לברירת המחדל שלו."
NEW_EN = "The data of the new object go through the constructor, so a value out of range becomes its default."

EX += [
    # ── level 1 ──
    story("Seat", 1, "מושב באולם – המושב הבא", "Seat – the next seat",
          "מושב באולם תיאטרון", "a seat in a theatre hall",
          f"המושבים באולם מסודרים לפי הסדר: כל השורה הראשונה, אחריה השנייה, וכן הלאה. אחרי המושב "
          f"{c('MAX_NUMBER')} בשורה מגיע המושב הראשון בשורה הבאה. המקום של מושב לפי הסדר באולם הוא "
          f"{c('(row - 1) * MAX_NUMBER + number')}. {NEW_HE} למשל, אחרי המושב האחרון באולם השורה "
          "נהפכת לברירת המחדל.",
          "The seats of the hall are in order: the whole first row, then the second, and so on. After "
          "seat MAX_NUMBER in a row comes the first seat of the next row. The place of a seat in the "
          f"order of the hall is (row - 1) * MAX_NUMBER + number. {NEW_EN} For example, after the last "
          "seat of the hall the row becomes the default.",
          [f"השיטה {c('getNext(int seats)')}, שמחזירה מושב חדש, {c('seats')} מושבים קדימה לפי הסדר "
           f"באולם (רמז: פעולות ה- {c('%')} וה- {c('/')}). אפשר להניח ש-{c('seats')} אינו שלילי. האובייקט עצמו לא "
           "משתנה.",
           f"השיטה {c('getNext()')}, שמחזירה את המושב הבא.",
           f"השיטה {c('distance(Seat other)')}, שמחזירה כמה מושבים יש בין שני המושבים לפי הסדר באולם, "
           "תמיד מספר חיובי או 0."],
          ["the method getNext(int seats), which returns a new seat, seats ahead in the order of the "
           "hall (hint: the operators % and /). You may assume that seats is not negative. The object itself does "
           "not change.",
           "the method getNext(), which returns the next seat.",
           "the method distance(Seat other), which returns how many seats there are between the two "
           "seats in the order of the hall, always positive or 0."],
          ["Seat s1 = new Seat(5, 40)",
           ("s1.getNext().toString()", '"row 6 seat 1"'),
           ("s1.toString()", '"row 5 seat 40"'),
           "Seat s2 = new Seat(5, 12)",
           ("s2.getNext().toString()", '"row 5 seat 13"'),
           ("s2.getNext(30).toString()", '"row 6 seat 2"'),
           ("s2.getNext(28).toString()", '"row 5 seat 40"'),
           ("s2.getNext(29).toString()", '"row 6 seat 1"'),
           ("s2.getNext(0).getNext().toString()", '"row 5 seat 13"'),
           ("s2.getNext(85).toString()", '"row 7 seat 17"'),
           ("new Seat(30, 40).getNext().toString()", '"row 1 seat 1"'),
           "Seat s3 = new Seat(5, 20)",
           ("s2.distance(s3)", "8"),
           ("s3.distance(s2)", "8"),
           ("s2.distance(s2.getNext(30))", "30"),
           ("new Seat(4, 39).distance(new Seat(5, 2))", "3"),
           ("s2.distance(s2)", "0"),
           # a new object, not the same one: fails when the method returns this
           "Seat s4 = s2.getNext(0)",
           "s4.setNumber(30)",
           ("s2.toString()", '"row 5 seat 12"'),
           # the first object again: fails when the fields are static
           ("s1.toString()", '"row 5 seat 40"')],
          [0, 1, 2, 3, 5, 11, 12, 14]),
    story("Money", 1, "סכום כסף – חשבון", "Money – arithmetic",
          "סכום כסף", "an amount of money",
          f"בשקל יש {c('AGOROT_PER_SHEKEL')} אגורות. אפשר לחשב באגורות בלבד, ולהחזיר את התוצאה "
          "כשקלים ואגורות. השיטות מחזירות סכום חדש, והאובייקט עצמו לא משתנה.",
          "A shekel has AGOROT_PER_SHEKEL agorot. You can compute in agorot only, and return the "
          "result as shekels and agorot. The methods return a new amount, and the object itself does "
          "not change.",
          [f"השיטה {c('add(int shekels, int agorot)')}, שמחזירה את הסכום ועוד מספר השקלים והאגורות "
           f"שהתקבלו. אגורות שמגיעות ל-{c('AGOROT_PER_SHEKEL')} עוברות לשקלים. אפשר להניח שהמספרים "
           "אינם שליליים.",
           f"השיטה {c('add(Money other)')}, שמחזירה את סכום שני הסכומים.",
           f"השיטה {c('times(int n)')}, שמחזירה את הסכום כפול {c('n')}. אפשר להניח ש-{c('n')} אינו "
           "שלילי.",
           f"השיטה {c('difference(Money other)')}, שמחזירה את ההפרש בין שני הסכומים באגורות, תמיד מספר "
           "חיובי או 0."],
          ["the method add(int shekels, int agorot), which returns the amount plus the given shekels "
           "and agorot. Agorot that reach AGOROT_PER_SHEKEL move to the shekels. You may assume that "
           "the numbers are not negative.",
           "the method add(Money other), which returns the sum of the two amounts.",
           "the method times(int n), which returns the amount times n. You may assume that n is not "
           "negative.",
           "the method difference(Money other), which returns the difference between the two amounts "
           "in agorot, always positive or 0."],
          ["Money m1 = new Money(12, 75)",
           "Money m2 = new Money(3, 40)",
           ("m1.add(m2).toString()", '"16.15"'),
           ("m1.toString()", '"12.75"'),
           ("m1.add(new Money(0, 25)).toString()", '"13.00"'),
           ("m1.add(new Money(0, 24)).toString()", '"12.99"'),
           ("m1.add(1, 30).toString()", '"14.05"'),
           ("m1.add(0, 150).toString()", '"14.25"'),
           ("new Money(0, 99).add(0, 1).toString()", '"1.00"'),
           ("m2.times(3).toString()", '"10.20"'),
           ("m2.times(1).add(0, 1).toString()", '"3.41"'),
           ("m2.times(0).toString()", '"0.00"'),
           ("new Money(0, 35).times(3).toString()", '"1.05"'),
           ("m1.difference(m2)", "935"),
           ("m2.difference(m1)", "935"),
           ("new Money(5, 10).difference(new Money(4, 90))", "20"),
           ("m1.difference(m1)", "0"),
           # a new object, not the same one: fails when the method returns this
           "Money m3 = m1.add(0, 0)",
           "m3.setShekels(50)",
           ("m1.toString()", '"12.75"'),
           # the first object again: fails when the fields are static
           ("m2.toString()", '"3.40"')],
          [0, 1, 2, 3, 6, 9, 13]),

    # ── level 2 ──
    story("Point", 2, "נקודה בלוח – תזוזה", "Point – moving",
          "נקודה בלוח", "a point on a board",
          f"הצירים כמו במתמטיקה: {c('x')} גדל ימינה, ו-{c('y')} גדל כלפי מעלה. השיטות מחזירות נקודה "
          f"חדשה, והאובייקט עצמו לא משתנה. {NEW_HE}",
          "The axes are as in mathematics: x grows to the right, and y grows upwards. The methods "
          f"return a new point, and the object itself does not change. {NEW_EN}",
          [f"השיטה {c('moveRight(int steps)')}, שמחזירה את הנקודה אחרי תזוזה של {c('steps')} צעדים "
           "ימינה. מספר שלילי — תזוזה שמאלה.",
           f"השיטה {c('moveUp(int steps)')}, שמחזירה את הנקודה אחרי תזוזה של {c('steps')} צעדים כלפי "
           "מעלה. מספר שלילי — תזוזה כלפי מטה.",
           f"השיטה {c('move(int dx, int dy)')}, שמחזירה את הנקודה אחרי תזוזה בשני הצירים.",
           f"השיטה {c('distance(Point other)')}, שמחזירה את המרחק בין שתי הנקודות בצעדים על הלוח: "
           f"ההפרש ב-{c('x')} ועוד ההפרש ב-{c('y')}, כל אחד כמספר חיובי או 0."],
          ["the method moveRight(int steps), which returns the point after moving steps to the "
           "right. A negative number moves to the left.",
           "the method moveUp(int steps), which returns the point after moving steps upwards. A "
           "negative number moves downwards.",
           "the method move(int dx, int dy), which returns the point after moving on both axes.",
           "the method distance(Point other), which returns the distance between the two points in "
           "steps on the board: the difference in x plus the difference in y, each as a positive "
           "number or 0."],
          ["Point p1 = new Point(3, 7)",
           ("p1.moveRight(4).toString()", '"(7, 7)"'),
           ("p1.toString()", '"(3, 7)"'),
           ("p1.moveUp(3).toString()", '"(3, 10)"'),
           ("p1.moveRight(-3).toString()", '"(0, 7)"'),
           ("p1.moveRight(97).toString()", '"(100, 7)"'),
           ("p1.moveRight(98).toString()", '"(0, 7)"'),
           ("p1.moveUp(-7).toString()", '"(3, 0)"'),
           ("p1.moveUp(-8).toString()", '"(3, 0)"'),
           ("p1.moveUp(94).toString()", '"(3, 0)"'),
           ("p1.moveUp(93).toString()", '"(3, 100)"'),
           ("p1.move(2, -5).toString()", '"(5, 2)"'),
           ("p1.move(-1, 4).toString()", '"(2, 11)"'),
           "Point p2 = new Point(10, 2)",
           ("p1.distance(p2)", "12"),
           ("p2.distance(p1)", "12"),
           ("p1.distance(new Point(1, 9))", "4"),
           ("p1.distance(p1)", "0"),
           # a new object, not the same one: fails when the method returns this
           "Point p3 = p1.move(0, 0)",
           "p3.setX(50)",
           ("p1.toString()", '"(3, 7)"'),
           # the first object again: fails when the fields are static
           ("p2.toString()", '"(10, 2)"')],
          [0, 1, 2, 3, 4, 11, 13, 14]),
    story("Version", 2, "גרסת תוכנה – הגרסה הבאה", "Version – the next version",
          "גרסת תוכנה", "a software version",
          "כל השיטות מחזירות גרסה חדשה, והאובייקט עצמו לא משתנה. כשחלק גדל, החלקים שאחריו מתאפסים: "
          f"אחרי {c('2.10.3')} הגרסה המשנית הבאה היא {c('2.11.0')}. אפשר להניח שהחלק שגדל קטן "
          f"מ-{c('MAX_PART')}.",
          "All the methods return a new version, and the object itself does not change. When a part "
          "grows, the parts after it are reset: after 2.10.3 the next minor version is 2.11.0. You may "
          "assume that the part that grows is smaller than MAX_PART.",
          [f"השיטה {c('nextPatch()')}, שמחזירה את הגרסה עם תיקון אחד יותר.",
           f"השיטה {c('nextMinor()')}, שמחזירה את הגרסה המשנית הבאה.",
           f"השיטה {c('nextMajor()')}, שמחזירה את הגרסה הראשית הבאה.",
           f"השיטה {c('next(int level)')}: לרמה 1 היא מחזירה את הגרסה הראשית הבאה, לרמה 2 את המשנית "
           "הבאה, ולרמה 3 את התיקון הבא. לכל רמה אחרת היא מחזירה גרסה חדשה זהה."],
          ["the method nextPatch(), which returns the version with one more patch.",
           "the method nextMinor(), which returns the next minor version.",
           "the method nextMajor(), which returns the next major version.",
           "the method next(int level): for level 1 it returns the next major version, for level 2 "
           "the next minor one, and for level 3 the next patch. For any other level it returns a new, "
           "equal version."],
          ["Version v1 = new Version(2, 10, 3)",
           ("v1.nextPatch().toString()", '"2.10.4"'),
           ("v1.nextMinor().toString()", '"2.11.0"'),
           ("v1.nextMajor().toString()", '"3.0.0"'),
           ("v1.toString()", '"2.10.3"'),
           ("v1.next(1).toString()", '"3.0.0"'),
           ("v1.next(2).toString()", '"2.11.0"'),
           ("v1.next(3).toString()", '"2.10.4"'),
           ("v1.next(0).nextMinor().toString()", '"2.11.0"'),
           ("v1.next(4).nextPatch().toString()", '"2.10.4"'),
           ("v1.nextMinor().nextPatch().toString()", '"2.11.1"'),
           ("new Version(0, 0, 0).nextPatch().toString()", '"0.0.1"'),
           # a new object, not the same one: fails when the method returns this
           "Version v2 = v1.next(0)",
           "v2.setPatch(9)",
           ("v1.toString()", '"2.10.3"'),
           # the first object again: fails when the fields are static
           "Version v3 = new Version(1, 4, 7)",
           ("v1.toString()", '"2.10.3"')],
          [0, 1, 2, 3, 4, 5, 6]),
    story("CalDate", 2, "תאריך – הימים הבאים", "Calendar Date – the next days",
          "תאריך", "a calendar date",
          "בתרגילים לכל חודש יש 30 ימים, ובשנה 12 חודשים. אחרי היום האחרון בחודש מגיע היום הראשון "
          "בחודש הבא, ואחרי החודש האחרון בשנה מגיע החודש הראשון בשנה הבאה. אפשר לספור ימים מנקודת "
          f"התחלה: {c('year * 360 + (month - 1) * 30 + (day - 1)')}. השיטות מחזירות תאריך חדש, "
          "והאובייקט עצמו לא משתנה.",
          "In the exercises every month has 30 days, and a year 12 months. After the last day of a "
          "month comes the first day of the next month, and after the last month of a year comes the "
          "first month of the next year. You can count days from a starting point: "
          "year * 360 + (month - 1) * 30 + (day - 1). The methods return a new date, and the object "
          "itself does not change.",
          [f"השיטה {c('getNext(int days)')}, שמחזירה את התאריך שאחרי {c('days')} ימים. אפשר להניח "
           f"ש-{c('days')} אינו שלילי.",
           f"השיטה {c('getNext()')}, שמחזירה את התאריך של היום הבא.",
           f"השיטה {c('difference(CalDate other)')}, שמחזירה כמה ימים יש בין שני התאריכים, תמיד מספר "
           "חיובי או 0."],
          ["the method getNext(int days), which returns the date after days days. You may assume "
           "that days is not negative.",
           "the method getNext(), which returns the date of the next day.",
           "the method difference(CalDate other), which returns how many days there are between the "
           "two dates, always positive or 0."],
          ["CalDate d1 = new CalDate(30, 12, 2026)",
           ("d1.getNext().toString()", '"01/01/2027"'),
           ("d1.toString()", '"30/12/2026"'),
           ("new CalDate(30, 5, 2027).getNext().toString()", '"01/06/2027"'),
           ("new CalDate(14, 3, 2027).getNext().toString()", '"15/03/2027"'),
           ("new CalDate(29, 3, 2027).getNext().toString()", '"30/03/2027"'),
           "CalDate d2 = new CalDate(28, 2, 2027)",
           ("d2.getNext(5).toString()", '"03/03/2027"'),
           ("d2.getNext(2).toString()", '"30/02/2027"'),
           ("d2.getNext(0).getNext().toString()", '"29/02/2027"'),
           ("d2.getNext(360).toString()", '"28/02/2028"'),
           ("d2.getNext(335).toString()", '"03/02/2028"'),
           ("new CalDate(15, 12, 2026).getNext(30).toString()", '"15/01/2027"'),
           ("d1.difference(new CalDate(5, 1, 2027))", "5"),
           ("new CalDate(5, 1, 2027).difference(d1)", "5"),
           ("new CalDate(1, 1, 2027).difference(new CalDate(1, 1, 2028))", "360"),
           ("new CalDate(10, 4, 2027).difference(new CalDate(20, 3, 2027))", "20"),
           ("d1.difference(d1)", "0"),
           # a new object, not the same one: fails when the method returns this
           "CalDate d3 = d1.getNext(0)",
           "d3.setDay(5)",
           ("d1.toString()", '"30/12/2026"'),
           # the first object again: fails when the fields are static
           ("d2.toString()", '"28/02/2027"')],
          [0, 1, 2, 6, 7, 13]),

    # ── level 3 ──
    story("Square", 3, "משבצת בלוח שחמט – תזוזה", "Chess Square – moving",
          "משבצת בלוח שחמט", "a square on a chess board",
          "תזוזה של עמודה אחת ימינה מ-" + c("'e'") + " מגיעה ל-" + c("'f'") + ". לתו אפשר להוסיף מספר, "
          f"והתוצאה היא {c('int')}: כדי לקבל תו צריך המרה, {c('(char) (_column + cols)')}. "
          f"{NEW_HE} למשל, 4 עמודות ימינה מ-" + c("'e'") + " יוצאות מהלוח, ולכן העמודה נהפכת לברירת "
          "המחדל " + c("'a'") + ".",
          "A move of one column to the right from 'e' reaches 'f'. You can add a number to a char, "
          "and the result is an int: to get a char you need a cast, (char) (_column + cols). "
          f"{NEW_EN} For example, 4 columns to the right of 'e' are out of the board, so the column "
          "becomes the default 'a'.",
          [f"השיטה {c('move(int cols, int rows)')}, שמחזירה משבצת חדשה, {c('cols')} עמודות ימינה "
           f"ו-{c('rows')} שורות קדימה. מספר שלילי — לכיוון ההפוך. האובייקט עצמו לא משתנה.",
           f"השיטה {c('distance(Square other)')}, שמחזירה כמה צעדים צריך מלך כדי להגיע מהמשבצת "
           "הנוכחית למשבצת השנייה: הגדול מבין ההפרש בעמודות וההפרש בשורות, כל אחד כמספר חיובי או 0.",
           f"השיטה {c('sameDiagonal(Square other)')}, שמחזירה {c('true')} אם שתי המשבצות באותו "
           "אלכסון: ההפרש בעמודות שווה להפרש בשורות, כמספרים חיוביים."],
          ["the method move(int cols, int rows), which returns a new square, cols columns to the "
           "right and rows rows forward. A negative number goes the other way. The object itself does "
           "not change.",
           "the method distance(Square other), which returns how many steps a king needs to get from "
           "the current square to the other one: the larger of the difference in columns and the "
           "difference in rows, each as a positive number or 0.",
           "the method sameDiagonal(Square other), which returns true if the two squares are on the "
           "same diagonal: the difference in columns equals the difference in rows, as positive "
           "numbers."],
          ["Square q1 = new Square('e', 4)",
           ("q1.move(2, 3).toString()", '"g7"'),
           ("q1.toString()", '"e4"'),
           ("q1.move(-4, -3).toString()", '"a1"'),
           ("q1.move(3, 4).toString()", '"h8"'),
           ("q1.move(4, 0).toString()", '"a4"'),
           ("q1.move(-5, 0).toString()", '"a4"'),
           ("q1.move(0, 5).toString()", '"e1"'),
           ("q1.move(0, -4).toString()", '"e1"'),
           ("q1.move(-1, 2).toString()", '"d6"'),
           "Square q2 = new Square('b', 6)",
           ("q1.distance(q2)", "3"),
           ("q2.distance(q1)", "3"),
           ("q1.distance(new Square('f', 8))", "4"),
           ("q1.distance(q1)", "0"),
           ("q1.sameDiagonal(new Square('h', 7))", "true"),
           ("q1.sameDiagonal(new Square('b', 1))", "true"),
           ("q1.sameDiagonal(new Square('b', 7))", "true"),
           ("q1.sameDiagonal(new Square('g', 2))", "true"),
           ("q1.sameDiagonal(new Square('e', 7))", "false"),
           ("q1.sameDiagonal(q2)", "false"),
           # a new object, not the same one: fails when the method returns this
           "Square q3 = q1.move(0, 0)",
           "q3.setRow(8)",
           ("q1.toString()", '"e4"'),
           # the first object again: fails when the fields are static
           ("q2.toString()", '"b6"')],
          [0, 1, 2, 5, 10, 11, 15, 19]),
    story("Card", 3, "קלף – הקלף הבא", "Playing Card – the next card",
          "קלף", "a playing card",
          "הקלפים מסודרים במעגל: אחרי 13 (מלך) מגיע שוב 1.",
          "The cards are in a circle: after 13 (king) comes 1 again.",
          [f"השיטה {c('getNext()')}, שמחזירה קלף חדש: הקלף הבא באותה צורה. השיטה מחשבת את הערך החדש "
           f"בחשבון בלבד, בלי תנאים (רמז: {c('%')}). האובייקט עצמו לא משתנה.",
           f"השיטה {c('difference(Card other)')}, שמחזירה את ההפרש בין ערכי שני הקלפים, תמיד מספר "
           "חיובי או 0."],
          ["the method getNext(), which returns a new card: the next card of the same suit. The "
           "method computes the new value with arithmetic only, no conditions (hint: %). The object "
           "itself does not change.",
           "the method difference(Card other), which returns the difference between the values of "
           "the two cards, always positive or 0."],
          ["Card c1 = new Card(13, 'H')",
           ("c1.getNext().toString()", '"1 of H"'),
           ("c1.toString()", '"K of H"'),
           ("new Card(12, 'S').getNext().toString()", '"K of S"'),
           ("new Card(10, 'D').getNext().toString()", '"J of D"'),
           ("new Card(1, 'C').getNext().toString()", '"2 of C"'),
           ("c1.getNext().getNext().toString()", '"2 of H"'),
           "Card c2 = new Card(12, 'S')",
           ("c2.difference(new Card(3, 'D'))", "9"),
           ("new Card(3, 'D').difference(c2)", "9"),
           ("c2.difference(new Card(12, 'H'))", "0"),
           # a new object, not the same one: fails when the method returns this
           "Card c3 = c2.getNext()",
           "c3.setValue(5)",
           ("c2.toString()", '"Q of S"'),
           # the first object again: fails when the fields are static
           ("c1.toString()", '"K of H"')],
          [0, 1, 2, 3, 7, 8]),
]
