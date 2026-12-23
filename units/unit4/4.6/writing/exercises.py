# Chapter 4.6 — Class API: the writing exercises (tools/writing4/build.py).
# Stage A, the independent exercises, in three types:
# A  from documentation to code: the JavaDoc in src/ is the full specification (shown in the
#    skeleton; at level 3 as a documentation page). Every behaviour checked in steps is written in it.
# B  from the documentation page to the comments: the code is given.
# C  the class and its documentation.
CHAPTER = dict(
    keyword="classAPI",
    chapter="4.6",
    topic_he="ממשק משתמש API",
    topic_en="API",
    forbidden=[],
)


def c(code):
    return f'<code dir="ltr">{code}</code>'


READ_HE = "הערות התיעוד שבקובץ מתארות בדיוק מה כל רכיב עושה, גם כשהערך לא חוקי. קראו אותן לפני שאתם כותבים את הקוד."
READ_EN = ("The documentation comments in the file say exactly what each member does, also for a "
           "value that is not valid. Read them before you write the code.")
KEEP_HE = "אל תשנו את הערות התיעוד ואת ההצהרות."
KEEP_EN = "Do not change the documentation comments and the declarations."

# type B: the code is given, the student writes the comments that create the page
GIVEN_HE = ("הקוד של המחלקה גמור, אבל אין בו הערות תיעוד. בהמשך השאלה מופיע דף התיעוד של המחלקה. "
            "כתבו באנגלית את ההערות שיוצרות את הדף הזה.")
GIVEN_EN = ("The code of the class is complete, but it has no documentation comments. The question shows "
            "the documentation page of the class. Write, in English, the comments that create this page.")
CLASS_HE = (f"הערה למחלקה: מה היא מייצגת, ואחר כך {c('@author')} עם השם שלכם ו- {c('@version')}.")
CLASS_EN = "A comment for the class: what it represents, and then @author with your name and @version."
NAMES_HE = "כתבו בהערות את שם הקבוע ולא את הערך שלו. אל תשנו את הקוד."
NAMES_EN = "In the comments write the name of a constant, not its value. Do not change the code."
# type C: the student writes the code and the comments
DOC_HE = (f"הערות תיעוד באנגלית למחלקה (עם {c('@author')} ו- {c('@version')}), לכל קבוע, לבנאי ולכל שיטה. "
          "כתבו מה קורה כשהערך לא חוקי, מה יחידת המידה, ומה השיטה מחזירה בכל מקרה.")
DOC_EN = ("Documentation comments in English for the class (with @author and @version), every constant, the "
          "constructor and every method. Write what happens when a value is not valid, what the unit is, "
          "and what the method returns in each case.")
NAMES_C_HE = "כתבו בהערות את שם הקבוע ולא את הערך שלו."
NAMES_C_EN = "In the comments write the name of a constant, not its value."

EX = [
    dict(
        cls="ParkingMeter", level=1,
        title_he="מדחן – מתיעוד לקוד", title_en="Parking Meter – from documentation to code",
        represents_he="מדחן, שמראה כמה דקות חניה נשארו",
        represents_en="a parking meter, which shows how many minutes of parking are left",
        desc_he=READ_HE, desc_en=READ_EN,
        reqs_he=["כתבו את הבנאי לפי הערת התיעוד שלו.",
                 "כתבו את כל השיטות, כל אחת לפי הערת התיעוד שלה.",
                 KEEP_HE],
        reqs_en=["Write the constructor according to its documentation comment.",
                 "Write all the methods, each according to its documentation comment.",
                 KEEP_EN],
        steps=["ParkingMeter p1 = new ParkingMeter(30)",
               ("p1.getMinutes()", "30"),
               "p1.addCoins(5)",
               ("p1.toString()", '"80 min left"'),
               "p1.addCoins(20)",
               ("p1.toString()", '"120 min left"'),
               "p1.addCoins(-3)",
               ("p1.getMinutes()", "120"),
               "p1.pass(50)",
               ("p1.getMinutes()", "70"),
               "p1.pass(-10)",
               ("p1.getMinutes()", "70"),
               ("p1.isExpired()", "false"),
               "ParkingMeter p2 = new ParkingMeter(150)",
               ("p2.getMinutes()", "120"),
               "ParkingMeter p3 = new ParkingMeter(-5)",
               ("p3.getMinutes()", "0"),
               ("p3.isExpired()", "true"),
               "p3.addCoins(1)",
               ("p3.getMinutes()", "10"),
               "p3.pass(1)",
               ("p3.getMinutes()", "9"),
               "p3.pass(8)",
               ("p3.isExpired()", "false"),
               "p3.pass(25)",
               ("p3.toString()", '"0 min left"'),
               ("p3.isExpired()", "true"),
               # the first object again: fails when the fields are static
               ("p1.toString()", '"70 min left"')],
        examples=[0, 1, 2, 3, 4, 5, 13, 14],
    ),
    dict(
        cls="Suitcase", level=2,
        title_he="מזוודה בטיסה – מתיעוד לקוד", title_en="Suitcase – from documentation to code",
        represents_he="מזוודה שנוסע לוקח לטיסה", represents_en="a suitcase that a passenger takes on a plane",
        desc_he=READ_HE, desc_en=READ_EN,
        reqs_he=["הגדירו את התכונות.",
                 "כתבו את הבנאי לפי הערת התיעוד שלו.",
                 "כתבו את כל השיטות, כל אחת לפי הערת התיעוד שלה.",
                 KEEP_HE],
        reqs_en=["Define the fields.",
                 "Write the constructor according to its documentation comment.",
                 "Write all the methods, each according to its documentation comment.",
                 KEEP_EN],
        # pack changes the object, and a check evaluates its expression twice:
        # the result is kept in a variable and the variable is checked
        steps=['Suitcase s1 = new Suitcase("Dana", 21)',
               ("s1.toString()", '"Dana: 21 kg"'),
               ("s1.getFee()", "0"),
               "boolean packed1 = s1.pack(5)",
               ("packed1", "true"),
               ("s1.getWeight()", "26"),
               ("s1.getFee()", "120"),
               "boolean packed2 = s1.pack(10)",
               ("packed2", "false"),
               ("s1.getWeight()", "26"),
               "boolean packed3 = s1.pack(-4)",
               ("packed3", "false"),
               "boolean packed4 = s1.pack(0)",
               ("packed4", "false"),
               ("s1.getWeight()", "26"),
               'Suitcase s2 = new Suitcase("Omar", 23)',
               ("s2.getFee()", "0"),
               "boolean packed5 = s2.pack(1)",
               ("packed5", "true"),
               ("s2.getFee()", "40"),
               "boolean packed6 = s2.pack(9)",
               ("packed6", "false"),
               "boolean packed7 = s2.pack(8)",
               ("packed7", "true"),
               ("s2.toString()", '"Omar: 32 kg"'),
               ('new Suitcase("Noa", 32).getWeight()', "32"),
               ('new Suitcase("Noa", 33).getWeight()', "10"),
               ('new Suitcase("Noa", 1).getWeight()', "1"),
               ('new Suitcase("Noa", 0).getWeight()', "10"),
               # the first object again: fails when the fields are static
               ("s1.toString()", '"Dana: 26 kg"')],
        examples=[0, 1, 2, 3, 4, 6, 7, 8, 9],
    ),
    # ── type A, level 3: from the documentation page to the code ──
    dict(
        cls="WaterTank", level=3, docpage=True, interface=False,
        title_he="מכל מים – מדף התיעוד לקוד", title_en="Water Tank – from the documentation page to code",
        represents_he="מכל מים", represents_en="a water tank",
        desc_he="דף התיעוד של המחלקה מופיע בהמשך השאלה. הוא מתאר בדיוק מה כל רכיב עושה, גם כשהערך לא חוקי. "
                f"דף כזה יוצרים בתוכנת {c('BlueJ')}, במצב {c('Documentation')}. כתבו את הקוד שמתאים לו.",
        desc_en="The documentation page of the class is shown in the question. It says exactly what "
                "each member does, also for a value that is not valid. Such a page is created in BlueJ, in "
                "the Documentation view. Write the code that fits it.",
        reqs_he=[f"הגדירו את הקבועים שבדף: {c('MIN_CAPACITY')} שווה 1, {c('DEF_CAPACITY')} שווה 100, "
                 f"{c('MIN_LITERS')} שווה 0.",
                 "הגדירו את התכונות: הקיבולת וכמות המים, בליטרים שלמים.",
                 "כתבו את הבנאי ואת כל השיטות לפי דף התיעוד. השמות, סדר הפרמטרים וערך ההחזרה צריכים "
                 "להיות זהים לאלה שבדף.",
                 "אין צורך לכתוב הערות תיעוד."],
        reqs_en=["Define the constants of the page: MIN_CAPACITY is 1, DEF_CAPACITY is 100, MIN_LITERS is 0.",
                 "Define the fields: the capacity and the amount of water, in whole liters.",
                 "Write the constructor and all the methods according to the documentation page. The "
                 "names, the order of the parameters and the return values must be the same as in the page.",
                 "There is no need to write documentation comments."],
        steps=["WaterTank t1 = new WaterTank(100, 80)",
               "WaterTank t2 = new WaterTank(50, 20)",
               ("t1.toString()", '"80/100 liters"'),
               "int moved1 = t1.pourInto(t2)",
               ("moved1", "30"),
               ("t1.toString()", '"50/100 liters"'),
               ("t2.toString()", '"50/50 liters"'),
               "int extra1 = t1.fill(60)",
               ("extra1", "10"),
               ("t1.toString()", '"100/100 liters"'),
               "int poured1 = t2.pour(70)",
               ("poured1", "50"),
               ("t2.toString()", '"0/50 liters"'),
               # not positive: nothing changes
               "int extra2 = t1.fill(-3)",
               ("extra2", "0"),
               "int poured2 = t1.pour(-3)",
               ("poured2", "0"),
               ("t1.toString()", '"100/100 liters"'),
               # everything fits; a small amount is poured
               "int extra3 = t2.fill(15)",
               ("extra3", "0"),
               "int poured3 = t2.pour(4)",
               ("poured3", "4"),
               ("t2.toString()", '"11/50 liters"'),
               # this tank is emptied before the other one is full
               "int moved2 = t2.pourInto(new WaterTank(40, 5))",
               ("moved2", "11"),
               ("t2.toString()", '"0/50 liters"'),
               # the other tank is full
               "int moved3 = t1.pourInto(new WaterTank(7, 7))",
               ("moved3", "0"),
               ("new WaterTank(1, 1).toString()", '"1/1 liters"'),
               ("new WaterTank(0, 30).toString()", '"30/100 liters"'),
               ("new WaterTank(-1, 101).toString()", '"0/100 liters"'),
               ("new WaterTank(40, 40).toString()", '"40/40 liters"'),
               ("new WaterTank(40, 41).toString()", '"0/40 liters"'),
               ("new WaterTank(40, -1).toString()", '"0/40 liters"'),
               # the first object again: fails when the fields are static
               ("t1.toString()", '"100/100 liters"')],
        examples=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    ),
    # ── type B: from the documentation page to the comments (the code is given) ──
    dict(
        cls="Bookmark", level=1, code="given", javadoc=True, docpage=True, interface=False,
        title_he="סימנייה בספר – מדף התיעוד להערות", title_en="Bookmark – from the documentation page to the comments",
        represents_he="סימנייה, ששומרת את העמוד שבו הקורא עצר בספר",
        represents_en="a bookmark, which keeps the page where the reader stopped in a book",
        desc_he=GIVEN_HE, desc_en=GIVEN_EN,
        reqs_he=[CLASS_HE,
                 f"הערה לקבוע {c('MIN_PAGE')}.",
                 "הערה לבנאי: מה הוא יוצר, מה כל פרמטר, ומה קורה כשמספר העמוד קטן מדי.",
                 f"הערות לשיטות {c('read')} ו- {c('moveTo')}: מה השיטה משנה, ומתי שום דבר לא משתנה.",
                 f"הערות לשיטות {c('getPage')}, {c('pagesTo')} ו- {c('toString')}: מה השיטה מחזירה.",
                 NAMES_HE],
        reqs_en=[CLASS_EN,
                 "A comment for the constant MIN_PAGE.",
                 "A comment for the constructor: what it constructs, what each parameter is, and what "
                 "happens when the page number is too small.",
                 "Comments for the methods read and moveTo: what the method changes, and when nothing changes.",
                 "Comments for the methods getPage, pagesTo and toString: what the method returns.",
                 NAMES_EN],
        steps=['Bookmark b1 = new Bookmark("Dune", 40)',
               ("b1.toString()", '"Dune, page 40"'),
               "b1.read(25)",
               ("b1.getPage()", "65"),
               "b1.moveTo(0)",
               ("b1.getPage()", "65"),
               "b1.moveTo(12)",
               ("b1.getPage()", "12"),
               'Bookmark b2 = new Bookmark("Dune", 0)',
               ("b2.toString()", '"Dune, page 1"'),
               ("b2.pagesTo(b1)", "11"),
               ("b1.pagesTo(b2)", "11"),
               "b1.read(-5)",
               ("b1.getPage()", "12"),
               "b1.read(1)",
               ("b1.getPage()", "13"),
               "b1.moveTo(1)",
               ("b1.getPage()", "1"),
               ('new Bookmark("Emma", 2).getPage()', "2"),
               "b1.moveTo(30)",
               ("b2.getPage()", "1"),
               # the first object again: fails when the fields are static
               ("b1.toString()", '"Dune, page 30"')],
        examples=[0, 1, 2, 3, 4, 5],
    ),
    dict(
        cls="Candle", level=2, code="given", javadoc=True, docpage=True, interface=False,
        title_he="נר – מדף התיעוד להערות", title_en="Candle – from the documentation page to the comments",
        represents_he="נר, שמתקצר כשהוא דולק", represents_en="a candle, which gets shorter as it burns",
        desc_he=GIVEN_HE, desc_en=GIVEN_EN,
        reqs_he=[CLASS_HE,
                 "הערה לכל קבוע, עם יחידת המידה.",
                 "הערה לבנאי: הטווח החוקי של הגובה, ומה קורה כשהגובה מחוץ לטווח.",
                 f"הערה לשיטה {c('hoursLeft')}: מה היא מחזירה, ומה קורה עם חלק של שעה.",
                 f"הערה לכל אחת משתי השיטות בשם {c('burn')}: במה הן שונות, מה הגובה הקטן ביותר שהנר מגיע אליו, "
                 "ומתי שום דבר לא משתנה.",
                 f"הערה לשיטה {c('toString')}, עם דוגמה למחרוזת.",
                 NAMES_HE],
        reqs_en=[CLASS_EN,
                 "A comment for every constant, with the unit.",
                 "A comment for the constructor: the valid range of the height, and what happens when "
                 "the height is out of range.",
                 "A comment for the method hoursLeft: what it returns, and what happens with a part of an hour.",
                 "A comment for each of the two methods named burn: how they differ, the smallest height "
                 "that the candle gets to, and when nothing changes.",
                 "A comment for the method toString, with an example of the string.",
                 NAMES_EN],
        steps=["Candle c1 = new Candle(21)",
               ("c1.toString()", '"21 cm"'),
               ("c1.hoursLeft()", "10"),
               "c1.burn()",
               ("c1.toString()", '"19 cm"'),
               "c1.burn(3)",
               ("c1.toString()", '"13 cm"'),
               "c1.burn(-2)",
               ("c1.toString()", '"13 cm"'),
               "Candle c2 = new Candle(31)",
               ("c2.toString()", '"10 cm"'),
               "c2.burn(50)",
               ("c2.toString()", '"0 cm"'),
               ("c2.hoursLeft()", "0"),
               "c2.burn()",
               ("c2.toString()", '"0 cm"'),
               ("new Candle(30).toString()", '"30 cm"'),
               ("new Candle(1).toString()", '"1 cm"'),
               ("new Candle(0).toString()", '"10 cm"'),
               # the first object again: fails when the fields are static
               ("c1.toString()", '"13 cm"')],
        examples=[0, 1, 2, 3, 4, 5, 6, 9, 10],
    ),
    # ── type C: the class and its documentation ──
    dict(
        cls="BusCard", level=2, javadoc=True,
        title_he="כרטיס נסיעה באוטובוס – קוד ותיעוד", title_en="Bus Card – code and documentation",
        represents_he="כרטיס נסיעה באוטובוס, שיש בו כסף לנסיעות",
        represents_en="a bus card, which holds money for rides",
        desc_he=f"היתרה בכרטיס היא מספר שלם של שקלים, מ- {c('MIN_BALANCE')} עד {c('MAX_BALANCE')}. "
                f"נסיעה אחת עולה {c('RIDE_PRICE')} שקלים.",
        desc_en="The balance on the card is a whole number of shekels, from MIN_BALANCE to MAX_BALANCE. "
                "One ride costs RIDE_PRICE shekels.",
        reqs_he=["הגדירו את התכונה.",
                 f"בנאי המקבל יתרה. יתרה מחוץ לטווח נהפכת לברירת המחדל {c('DEF_BALANCE')}.",
                 f"השיטה {c('ridesLeft()')}, שמחזירה לכמה נסיעות שלמות היתרה מספיקה.",
                 f"השיטה {c('ride()')}, שמשלמת על נסיעה אחת ומחזירה {c('true')}. אם היתרה לא מספיקה, "
                 f"היא מחזירה {c('false')} ושום דבר לא משתנה.",
                 f"השיטה {c('load(int shekels)')}, שמוסיפה כסף לכרטיס. אם הסכום אינו חיובי, או שהיתרה "
                 f"החדשה תהיה גדולה מ- {c('MAX_BALANCE')}, שום דבר לא משתנה.",
                 f"השיטה {c('toString')}, שמחזירה מחרוזת כמו {c('20 shekels')}.",
                 DOC_HE, NAMES_C_HE],
        reqs_en=["Define the field.",
                 "A constructor that gets a balance. A balance out of range becomes DEF_BALANCE.",
                 "The method ridesLeft(), which returns the number of full rides that the balance is enough for.",
                 "The method ride(), which pays for one ride and returns true. If the balance is not "
                 "enough, it returns false and nothing changes.",
                 "The method load(int shekels), which adds money to the card. If the amount is not "
                 "positive, or the new balance would be more than MAX_BALANCE, nothing changes.",
                 "The method toString, which returns a string such as: 20 shekels",
                 DOC_EN, NAMES_C_EN],
        steps=["BusCard b1 = new BusCard(20)",
               ("b1.ridesLeft()", "2"),
               "boolean paid1 = b1.ride()",
               ("paid1", "true"),
               ("b1.toString()", '"12 shekels"'),
               "boolean paid2 = b1.ride()",
               ("paid2", "true"),
               "boolean paid3 = b1.ride()",
               ("paid3", "false"),
               ("b1.toString()", '"4 shekels"'),
               "b1.load(50)",
               ("b1.toString()", '"54 shekels"'),
               "b1.load(-10)",
               ("b1.toString()", '"54 shekels"'),
               "b1.load(147)",
               ("b1.toString()", '"54 shekels"'),
               "b1.load(146)",
               ("b1.toString()", '"200 shekels"'),
               ("b1.ridesLeft()", "25"),
               # exactly the price of one ride, and one shekel less
               "BusCard b2 = new BusCard(8)",
               "boolean paid4 = b2.ride()",
               ("paid4", "true"),
               ("b2.toString()", '"0 shekels"'),
               "b2.load(1)",
               ("b2.toString()", '"1 shekels"'),
               "b2.load(6)",
               "boolean paid5 = b2.ride()",
               ("paid5", "false"),
               ("b2.toString()", '"7 shekels"'),
               ("new BusCard(200).toString()", '"200 shekels"'),
               ("new BusCard(201).toString()", '"0 shekels"'),
               ("new BusCard(-1).toString()", '"0 shekels"'),
               # the first object again: fails when the fields are static
               ("b1.toString()", '"200 shekels"')],
        examples=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
    ),
    dict(
        cls="Hike", level=3, javadoc=True,
        title_he="מסלול טיול – קוד ותיעוד", title_en="Hike – code and documentation",
        represents_he="מסלול טיול ברגל", represents_en="a hike",
        desc_he="למסלול יש אורך בקילומטרים וטיפוס במטרים, שניהם מספרים שלמים. האובייקט לא משתנה אחרי שנוצר.",
        desc_en="A hike has a distance in km and a climb in meters, both whole numbers. The object "
                "does not change after it is constructed.",
        reqs_he=[f"הגדירו קבועים: {c('MIN_KM')} שווה 1, {c('DEF_KM')} שווה 5, {c('MIN_CLIMB')} שווה 0, "
                 f"{c('MINUTES_PER_KM')} שווה 15, {c('METERS_PER_MINUTE')} שווה 10.",
                 "הגדירו את התכונות.",
                 f"בנאי המקבל אורך וטיפוס. אורך קטן מ- {c('MIN_KM')} נהפך לברירת המחדל {c('DEF_KM')}, "
                 f"וטיפוס קטן מ- {c('MIN_CLIMB')} נהפך ל- {c('MIN_CLIMB')}.",
                 f"השיטה {c('duration()')}, שמחזירה את משך הטיול בדקות: {c('MINUTES_PER_KM')} דקות לכל "
                 f"קילומטר, ועוד דקה אחת לכל {c('METERS_PER_MINUTE')} מטרים שלמים של טיפוס.",
                 f"השיטה {c('harder(Hike other)')}, שמחזירה {c('true')} אם המסלול הזה נמשך יותר זמן "
                 f"מהמסלול השני, ו- {c('false')} אם לא.",
                 f"השיטה {c('extend(int km)')}, שמחזירה מסלול חדש, ארוך יותר ועם אותו טיפוס. אם המספר אינו חיובי, "
                 "היא מחזירה מסלול חדש באותו אורך.",
                 f"השיטה {c('toString')}, שמחזירה מחרוזת כמו {c('8 km, climb 300 m')}.",
                 DOC_HE, NAMES_C_HE],
        reqs_en=["Define constants: MIN_KM is 1, DEF_KM is 5, MIN_CLIMB is 0, MINUTES_PER_KM is 15, "
                 "METERS_PER_MINUTE is 10.",
                 "Define the fields.",
                 "A constructor that gets a distance and a climb. A distance less than MIN_KM becomes "
                 "DEF_KM, and a climb less than MIN_CLIMB becomes MIN_CLIMB.",
                 "The method duration(), which returns the time of the hike in minutes: MINUTES_PER_KM "
                 "minutes for every km, and one more minute for every full METERS_PER_MINUTE meters of climb.",
                 "The method harder(Hike other), which returns true if this hike takes more time than "
                 "the other one, and false if not.",
                 "The method extend(int km), which returns a new hike, longer and with the same climb. "
                 "If the number is not positive, it returns a new hike with the same distance.",
                 "The method toString, which returns a string such as: 8 km, climb 300 m",
                 DOC_EN, NAMES_C_EN],
        steps=["Hike h1 = new Hike(8, 300)",
               "Hike h2 = new Hike(10, 100)",
               ("h1.duration()", "150"),
               ("h2.duration()", "160"),
               ("h2.harder(h1)", "true"),
               "Hike h3 = h1.extend(2)",
               ("h3.toString()", '"10 km, climb 300 m"'),
               ("h1.toString()", '"8 km, climb 300 m"'),
               ("h1.harder(h2)", "false"),
               # the same time: not harder
               ("h1.harder(new Hike(10, 0))", "false"),
               ("new Hike(10, 0).harder(h1)", "false"),
               ("new Hike(3, 89).duration()", "53"),
               ("h1.extend(1).toString()", '"9 km, climb 300 m"'),
               ("h1.extend(0).toString()", '"8 km, climb 300 m"'),
               ("h1.extend(-4).toString()", '"8 km, climb 300 m"'),
               ("h1.extend(0) == h1", "false"),
               ("new Hike(1, 0).toString()", '"1 km, climb 0 m"'),
               ("new Hike(0, 70).toString()", '"5 km, climb 70 m"'),
               ("new Hike(6, -1).toString()", '"6 km, climb 0 m"'),
               # the first object again: fails when the fields are static
               ("h1.toString()", '"8 km, climb 300 m"')],
        examples=[0, 1, 2, 3, 4, 5, 6, 7],
    ),
]
