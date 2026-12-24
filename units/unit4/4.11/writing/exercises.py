# Chapter 4.11 — Composite object methods: the writing exercises (tools/writing4/build.py).
# Stage A: the three focused questions. The four story questions (Ticket, Product, Rental, Move) are
# added when the classes of 4.10 arrive (writing/prev/).
CHAPTER = dict(
    keyword="compositeMethods",
    chapter="4.11",
    topic_he="שיטות של האובייקט המורכב",
    topic_en="Composite Object Methods",
    forbidden=["assertEquals"],
)


def c(code):
    return f'<code dir="ltr">{code}</code>'


SHOW = {
    "Sticker": {"Point": ["MIN_COORD", "MAX_COORD", "DEF_COORD", "Point(int, int)", "toString()", "getX()", "getY()",
                          "move(int, int)"]},
    "Banner": {"Point": ["Point(int, int)", "toString()", "getX()", "getY()", "isLeftOf(Point)", "moveRight(int)"]},
    "Plugin": {"Version": ["Version(int, int, int)", "toString()", "getMajor()", "getMinor()", "getPatch()",
                           "setMajor(int)", "isNewerThan(Version)", "isOlderThan(Version)"]},
}

EX = [
    # ── level 1 ──
    dict(
        cls="Sticker", level=1, focused=True, given=["Point"], given_show=SHOW["Sticker"],
        title_he="מדבקה על לוח", title_en="Sticker",
        represents_he="מדבקה על לוח", represents_en="a sticker on a board",
        desc_he=f"למדבקה יש שם ומקום על הלוח (אובייקט מהמחלקה {c('Point')}). המחלקה {c('Sticker')} כתובה, "
                f"וחסרה בה השיטה {c('moved')}.",
        desc_en="A sticker has a name and a place on the board (an object of the class Point). The class Sticker is "
                "written, and the method moved is missing.",
        reqs_he=[f"הוסיפו את השיטה {c('moved(int dx, int dy)')}, שמחזירה מדבקה חדשה עם אותו שם, במקום שזז {c('dx')} "
                 f"צעדים ימינה ו- {c('dy')} צעדים למעלה (מספר שלילי — שמאלה או למטה).",
                 "המדבקה שעליה הופעלה השיטה לא משתנה.",
                 f"קואורדינטה חדשה שיוצאת מהתחום 0–100 נקבעת ל-0, כמו בבנאי של {c('Point')}. למשל, מהמקום "
                 f"{c('(10, 20)')} תזוזה של 95 ימינה מביאה ל- {c('(0, 20)')}."],
        reqs_en=["Add the method moved(int dx, int dy), which returns a new sticker with the same name, at a place "
                 "that moved dx steps right and dy steps up (a negative number: left or down).",
                 "The sticker on which the method is called does not change.",
                 "A new coordinate out of the range 0-100 is set to 0, as in the constructor of Point. For example, "
                 "from the place (10, 20) a move of 95 to the right gives (0, 20)."],
        steps=['Sticker s1 = new Sticker("Star", 10, 20)',
               ("s1.toString()", '"Star at (10, 20)"'),
               "Sticker s2 = s1.moved(5, -3)",
               ("s2.toString()", '"Star at (15, 17)"'),
               ("s1.toString()", '"Star at (10, 20)"'),
               ("s1.moved(95, 0).toString()", '"Star at (0, 20)"'),
               ("s1.moved(90, 80).toString()", '"Star at (100, 100)"'),
               ("s1.moved(91, 81).toString()", '"Star at (0, 0)"'),
               ("s1.moved(-10, -20).toString()", '"Star at (0, 0)"'),
               ("s1.moved(-11, 80).toString()", '"Star at (0, 100)"'),
               'Sticker s3 = new Sticker("Moon", 0, 100)',
               ("s3.moved(100, -100).toString()", '"Moon at (100, 0)"'),
               ("s2.moved(-15, 3).toString()", '"Star at (0, 20)"'),
               ("s2.toString()", '"Star at (15, 17)"'),
               ("s1.toString()", '"Star at (10, 20)"')],
        examples=list(range(7)),
    ),
    # ── level 2 ──
    dict(
        cls="Banner", level=2, focused=True, given=["Point"], given_show=SHOW["Banner"],
        changed={"overlap(Banner)": "this method does not work as required"},
        title_he="שלט על קיר", title_en="Banner",
        represents_he="שלט אופקי על קיר", represents_en="a horizontal banner on a wall",
        desc_he=f"לשלט יש טקסט, נקודת התחלה (אובייקט מהמחלקה {c('Point')}) ואורך. השלט מתחיל בנקודת ההתחלה ונמשך "
                f"ימינה, באותו גובה, עד הנקודה שמחזירה השיטה {c('getEnd')}. המחלקה {c('Banner')} כתובה, אבל השיטה "
                f"{c('overlap')} לא מזהה חפיפה בין שני שלטים שמתחילים באותה נקודה.",
        desc_en="A banner has a text, a start point (an object of the class Point) and a length. The banner starts at "
                "the start point and goes to the right, at the same height, up to the point that the method getEnd "
                "returns. The class Banner is written, but the method overlap does not find an overlap between two "
                "banners that start at the same point.",
        reqs_he=[f"תקנו את השיטה {c('overlap(Banner other)')}. היא מחזירה {c('true')} אם שני השלטים באותו גובה, "
                 "ויש קטע שבו שניהם תלויים.",
                 f"שלטים שרק נוגעים זה בזה (אחד מסתיים בדיוק בנקודה שבה השני מתחיל) אינם חופפים: {c('false')}.",
                 "אל תשנו את שאר המחלקה."],
        reqs_en=["Correct the method overlap(Banner other). It returns true if the two banners are at the same height, "
                 "and there is a part where both of them hang.",
                 "Banners that only touch each other (one ends exactly at the point where the other starts) do not "
                 "overlap: false.",
                 "Do not change the rest of the class."],
        steps=['Banner b1 = new Banner("Sale", 10, 50, 30)',
               ("b1.toString()", '"Sale from (10, 50) to (40, 50)"'),
               'Banner b2 = new Banner("New", 10, 50, 10)',
               ("b1.overlap(b2)", "true"),
               ("b2.overlap(b1)", "true"),
               'Banner b3 = new Banner("Open", 40, 50, 20)',
               ("b1.overlap(b3)", "false"),
               ("b3.overlap(b1)", "false"),
               'Banner b4 = new Banner("Wow", 20, 50, 5)',
               ("b1.overlap(b4)", "true"),
               ("b4.overlap(b1)", "true"),
               'Banner b5 = new Banner("Hi", 30, 50, 20)',
               ("b1.overlap(b5)", "true"),
               ("b5.overlap(b1)", "true"),
               'Banner b6 = new Banner("Up", 15, 60, 10)',
               ("b1.overlap(b6)", "false"),
               ("b6.overlap(b1)", "false"),
               'Banner b7 = new Banner("Far", 70, 50, 10)',
               ("b1.overlap(b7)", "false"),
               ("b7.overlap(b1)", "false"),
               'Banner b8 = new Banner("Copy", 10, 50, 30)',
               ("b1.overlap(b8)", "true"),
               'Banner b9 = new Banner("Left", 0, 50, 10)',
               ("b1.overlap(b9)", "false"),
               ("b9.overlap(b1)", "false"),
               ("b1.toString()", '"Sale from (10, 50) to (40, 50)"')],
        examples=list(range(8)),
    ),
    # ── level 3 ──
    dict(
        cls="Plugin", level=3, focused=True, given=["Version"], given_show=SHOW["Plugin"],
        title_he="תוסף לאפליקציה", title_en="Plugin",
        represents_he="תוסף שעובד עם טווח של גרסאות של אפליקציה",
        represents_en="a plugin that works with a range of versions of an app",
        desc_he=f"לתוסף יש שם, גרסה מינימלית וגרסה מקסימלית (שתיהן אובייקטים מהמחלקה {c('Version')}). התוסף עובד עם "
                f"כל גרסה שביניהן, כולל שתי הגרסאות עצמן. הבנאי שומר עותקים של הגרסאות שקיבל. המחלקה {c('Plugin')} "
                "כתובה, וחסרות בה שתי שיטות.",
        desc_en="A plugin has a name, a minimal version and a maximal version (both objects of the class Version). The "
                "plugin works with every version between them, including the two versions themselves. The "
                "constructor keeps copies of the versions it got. The class Plugin is written, and two methods are "
                "missing.",
        reqs_he=[f"הוסיפו את השיטה {c('supports(Version v)')}, שמחזירה {c('true')} אם התוסף עובד עם הגרסה {c('v')}. "
                 "השיטה לא משנה את הגרסה שקיבלה.",
                 f"הוסיפו את השיטה {c('worksWith(Plugin other)')}, שמחזירה {c('true')} אם יש לפחות גרסה אחת ששני "
                 "התוספים עובדים איתה.",
                 f"השתמשו בשיטות של {c('Version')}. אל תשנו את שאר המחלקה."],
        reqs_en=["Add the method supports(Version v), which returns true if the plugin works with the version v. The "
                 "method does not change the version it got.",
                 "Add the method worksWith(Plugin other), which returns true if there is at least one version that "
                 "both plugins work with.",
                 "Use the methods of Version. Do not change the rest of the class."],
        steps=["Version v1 = new Version(2, 0, 0)",
               "Version v2 = new Version(3, 5, 9)",
               'Plugin g1 = new Plugin("Dark", v1, v2)',
               "v1.setMajor(9)",
               ("g1.toString()", '"Dark for 2.0.0 to 3.5.9"'),
               ("g1.supports(new Version(2, 0, 0))", "true"),
               ("g1.supports(v2)", "true"),
               ("g1.supports(new Version(1, 99, 99))", "false"),
               ("g1.supports(new Version(3, 5, 10))", "false"),
               'Plugin g2 = new Plugin("Zoom", new Version(3, 5, 9), new Version(4, 0, 0))',
               ("g1.worksWith(g2)", "true"),
               ("g2.worksWith(g1)", "true"),
               'Plugin g3 = new Plugin("Old", new Version(1, 0, 0), new Version(1, 99, 99))',
               ("g1.worksWith(g3)", "false"),
               ("g3.worksWith(g1)", "false"),
               # boundaries and the other cases, after the example
               ("g1.supports(new Version(2, 7, 1))", "true"),
               ("g1.supports(new Version(3, 4, 99))", "true"),
               ("g1.supports(new Version(2, 0, 1))", "true"),
               ("g1.supports(new Version(4, 0, 0))", "false"),
               ("g1.supports(new Version(1, 0, 50))", "false"),
               ("v2.toString()", '"3.5.9"'),
               'Plugin g4 = new Plugin("Mid", new Version(2, 5, 0), new Version(2, 6, 0))',
               ("g1.worksWith(g4)", "true"),
               ("g4.worksWith(g1)", "true"),
               'Plugin g5 = new Plugin("New", new Version(3, 5, 10), new Version(5, 0, 0))',
               ("g1.worksWith(g5)", "false"),
               ("g5.worksWith(g1)", "false"),
               'Plugin g6 = new Plugin("Low", new Version(1, 0, 0), new Version(2, 0, 0))',
               ("g1.worksWith(g6)", "true"),
               ("g6.worksWith(g1)", "true"),
               'Plugin g7 = new Plugin("Wide", new Version(1, 0, 0), new Version(9, 0, 0))',
               ("g1.worksWith(g7)", "true"),
               ("g7.worksWith(g1)", "true"),
               ("g4.worksWith(g6)", "false"),
               ("g1.toString()", '"Dark for 2.0.0 to 3.5.9"')],
        examples=list(range(15)),
    ),
]
