"""Build and verify autoTests_4.12_02.json (helpers come from build_01.py).
Run: python3 build_02.py
"""
import json
import os
import sys

from build_01 import (ASSERT_BOOL, ASSERT_INT, HERE, he, note, run_all, run_java, tester, to_json,
                      verify, with_gap)

OUT = os.path.join(HERE, "autoTests_4.12_02.json")
ASSERT_STR = """    public static void assertEquals(String msg, String exp, String act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp.equals(act) ? " - pass" : " - Error");
    }"""
ALLPASS = he("השלימו את הערכים הצפויים כך שכל הבדיקות יעברו (ידפיסו ~pass).")


def ranged(cls, attr, cap, lo, hi, dflt, setter=False, upper_check="<="):
    """A class with one int attribute, a validating constructor, a getter and an optional setter."""
    A = attr.upper()
    s = """public class %(cls)s {
    public static final int MIN_%(A)s = %(lo)d;
    public static final int MAX_%(A)s = %(hi)d;
    public static final int DEF_%(A)s = %(dflt)d;

    private int _%(attr)s;

    public %(cls)s(int %(attr)s) {
        if (%(attr)s >= MIN_%(A)s && %(attr)s %(uc)s MAX_%(A)s) {
            _%(attr)s = %(attr)s;
        } else {
            _%(attr)s = DEF_%(A)s;
        }
    }

    public int get%(cap)s() {
        return _%(attr)s;
    }
""" % dict(cls=cls, attr=attr, A=A, cap=cap, lo=lo, hi=hi, dflt=dflt, uc=upper_check)
    if setter:
        s += """
    public void set%(cap)s(int %(attr)s) {
        if (%(attr)s >= MIN_%(A)s && %(attr)s <= MAX_%(A)s) {
            _%(attr)s = %(attr)s;
        }
    }
""" % dict(attr=attr, A=A, cap=cap)
    return s + "}"


Q = []

# ---------------------------------------------------------------- 1 Canvas
canvas = """public class Canvas {
    public static final int MIN_SIZE = 20;
    public static final int MAX_SIZE = 200;
    public static final int DEF_SIZE = 50;

    private int _width;
    private int _height;

    public Canvas(int width, int height) {
        if (width >= MIN_SIZE && width <= MAX_SIZE) {
            _width = width;
        } else {
            _width = DEF_SIZE;
        }
        if (height >= MIN_SIZE && height <= MAX_SIZE) {
            _height = height;
        } else {
            _height = DEF_SIZE;
        }
    }

    public int getWidth() {
        return _width;
    }

    public int getHeight() {
        return _height;
    }
}"""
canvasTable = """public class CanvasTester {
    // test   new Canvas(...)   expected
    // #1     (20, 200)         20 x 200
    // #2     (120, 80)         120 x 80
    // #3     (19, 201)         50 x 50
    // #4     (5, 900)          50 x 50
    public static void main(String [] args) {
        // the tests of the table
    }
}"""
canvasCheck = tester("Canvas", "\n".join(
    'Canvas c%d = new Canvas(%d, %d);\nSystem.out.println("(%d, %d) " + c%d.getWidth() + " x " + c%d.getHeight());'
    % (i, w, h, w, h, i, i) for i, (w, h) in enumerate([(20, 200), (120, 80), (19, 201), (5, 900), (30, 250)])), "")
Q.append(({
    "type": "multichoice",
    "topic": "בדיקה חסרה בטבלה",
    "text": he("בהערות שבראש ~CanvasTester מופיעה טבלת הבדיקות של הבנאי.\nאיזו בדיקה כדאי להוסיף לטבלה?"),
    "code": [canvas, canvasTable],
    "options": ["new Canvas(30, 250)", "new Canvas(250, 300)", "new Canvas(100, 150)", "new Canvas(21, 199)"],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("בטבלה שתי התכונות תמיד חוקיות יחד או שגויות יחד. בדיקה של תכונה אחת לחוד מראה שכל תכונה מקבלת ברירת מחדל משלה.")},
        {"type": "code", "text": "new Canvas(30, 250)    // expected 30 x 50\nnew Canvas(250, 300)   // like test #3"},
    ],
}, {"kind": "check_lines", "frames": [canvas, canvasCheck],
    "expect": "(20, 200) 20 x 200\n(120, 80) 120 x 80\n(19, 201) 50 x 50\n(5, 900) 50 x 50\n(30, 250) 30 x 50"}))

# ---------------------------------------------------------------- 2 Thermos
thermos = ranged("Thermos", "volume", "Volume", 250, 1000, 500, upper_check="<")
thermosT = tester("Thermos", """Thermos t = new Thermos(250);
assertEquals("volume 250", 250, t.getVolume());
t = new Thermos(1000);
assertEquals("volume 1000", 1000, t.getVolume());
t = new Thermos(1200);
assertEquals("volume 1200", 500, t.getVolume());""")
Q.append(({
    "type": "multichoice",
    "topic": "פלט בדיקות על מחלקה עם באג",
    "text": "מה יהיה הפלט של תוכנית הבדיקות?",
    "code": [thermos, thermosT],
    "options": [
        {"type": "code", "text": "volume 250 : exp=250, act=250 - pass\nvolume 1000 : exp=1000, act=500 - Error\nvolume 1200 : exp=500, act=500 - pass"},
        {"type": "code", "text": "volume 250 : exp=250, act=250 - pass\nvolume 1000 : exp=1000, act=1000 - pass\nvolume 1200 : exp=500, act=500 - pass"},
        {"type": "code", "text": "volume 250 : exp=250, act=500 - Error\nvolume 1000 : exp=1000, act=1000 - pass\nvolume 1200 : exp=500, act=500 - pass"},
        {"type": "code", "text": "volume 250 : exp=250, act=250 - pass\nvolume 1000 : exp=1000, act=500 - Error\nvolume 1200 : exp=500, act=1200 - Error"},
    ],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("בבנאי כתוב ~< במקום ~<=, ולכן הקצה העליון 1000 נחשב לא חוקי. רק בדיקה בקצה הטווח חושפת את הבאג.")},
        {"type": "code", "text": "volume < MAX_VOLUME    // 1000 < 1000 is false\nnew Thermos(1000)      // volume DEF_VOLUME = 500"},
    ],
}, {"kind": "mc_output", "frames": [thermos, thermosT]}))

# ---------------------------------------------------------------- 3 Metronome (gapselect, all pass)
metro = ranged("Metronome", "tempo", "Tempo", 40, 200, 120, setter=True)
metroT = tester("Metronome", """Metronome m = new Metronome(100);
[[3]]
assertEquals("after setTempo(150)", [[1]], m.getTempo());
m.setTempo(250);
assertEquals("after setTempo(250)", [[2]], m.getTempo());""")
metro_gaps = {1: ["150", "100", "200", "120"], 2: ["150", "100", "250", "120"],
              3: ["m.setTempo(150);", "m.getTempo(150);", "setTempo(150);", "Metronome.setTempo(150);"]}
Q.append(({
    "type": "gapselect",
    "topic": he("בדיקת ~setter ברצף"),
    "text": ALLPASS,
    "frames": [metro, metroT],
    "gaps": metro_gaps,
    "explanation": [
        {"type": "he", "text": he("150 חוקי ומחליף את 100. 250 מחוץ לטווח, ו-~setTempo מתעלמת ממנו — נשאר הערך האחרון, 150, ולא הערך מהבנאי.")},
        {"type": "code", "text": "new Metronome(100)    // tempo 100\nm.setTempo(150);      // tempo 150\nm.setTempo(250);      // ignored, tempo 150"},
    ],
}, {"kind": "allpass", "frames": [metro, metroT], "gaps": metro_gaps, "lines": 2}))

# ---------------------------------------------------------------- 4 Flashlight
flash = """public class Flashlight {
    public static final int MIN_BATTERY = 0;
    public static final int MAX_BATTERY = 100;
    public static final int DEF_BATTERY = 100;
    public static final int MIN_MODE = 1;
    public static final int MAX_MODE = 3;
    public static final int DEF_MODE = 1;

    private int _battery;
    private int _mode;

    public Flashlight(int battery, int mode) {
        if (battery >= MIN_BATTERY && battery <= MAX_BATTERY) {
            _battery = battery;
        } else {
            _battery = DEF_BATTERY;
        }
        if (mode >= MIN_MODE && mode <= MAX_MODE) {
            _mode = mode;
        } else {
            _mode = DEF_MODE;
        }
    }

    public int getBattery() {
        return _battery;
    }

    public int getMode() {
        return _mode;
    }
}"""
flashT = tester("Flashlight", """Flashlight f = new Flashlight(80, 2);
assertEquals("flashlight battery", 80, f.getBattery());
assertEquals("flashlight mode", 2, f.getBattery());""")
Q.append(({
    "type": "multichoice",
    "topic": "בדיקה שגויה",
    "text": "מה יהיה הפלט של תוכנית הבדיקות?",
    "code": [flash, flashT],
    "options": [
        {"type": "code", "text": "flashlight battery : exp=80, act=80 - pass\nflashlight mode : exp=2, act=80 - Error"},
        {"type": "code", "text": "flashlight battery : exp=80, act=80 - pass\nflashlight mode : exp=2, act=2 - pass"},
        {"type": "code", "text": "flashlight battery : exp=80, act=80 - pass\nflashlight mode : exp=2, act=1 - Error"},
        {"type": "code", "text": "flashlight battery : exp=80, act=2 - Error\nflashlight mode : exp=2, act=2 - pass"},
    ],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("המחלקה תקינה. בבדיקה השנייה נשאר ~getBattery במקום ~getMode, ולכן היא נכשלת — לפני שמתקנים מחלקה, בודקים גם את הבדיקה.")},
        {"type": "code", "text": "assertEquals(\"flashlight mode\", 2, f.getMode());    // fixed test"},
    ],
}, {"kind": "mc_output", "frames": [flash, flashT]}))

# ---------------------------------------------------------------- 5 Ranking (cloze, all pass)
ranking = """public class Ranking {
    private int _place;

    public Ranking(int place) {
        _place = place;
    }

    public boolean better(Ranking other) {
        return _place < other._place;
    }
}"""
rankingT = tester("Ranking", """Ranking r1 = new Ranking(3);
Ranking r2 = new Ranking(7);
Ranking r3 = new Ranking(3);
assertEquals("r1 better r2", [[1]], r1.better(r2));
assertEquals("r2 better r1", [[2]], r2.better(r1));
assertEquals("r1 better r3", [[3]], r1.better(r3));""", ASSERT_BOOL)
rank_gaps = {i: ["true", "false", "\"true\"", "1"] for i in (1, 2, 3)}
rank_gaps[2] = ["false", "true", "\"false\"", "0"]
rank_gaps[3] = ["false", "true", "\"false\"", "0"]
Q.append(({
    "type": "cloze",
    "topic": "בדיקות יחס בשני הכיוונים",
    "text": he("דירוג טוב יותר הוא מקום קטן יותר.\n") + ALLPASS,
    "frames": [ranking, rankingT],
    "gaps": rank_gaps,
    "explanation": [
        {"type": "he", "text": he("בודקים את היחס בשני הכיוונים, וגם זוג שווה — מקרה גבולי שבו ~better מחזירה ~false. ~\"true\" אינו ~boolean.")},
        {"type": "code", "text": "r1.better(r2)    // 3 < 7  true\nr2.better(r1)    // 7 < 3  false\nr1.better(r3)    // 3 < 3  false"},
    ],
}, {"kind": "allpass", "frames": [ranking, rankingT], "gaps": rank_gaps, "lines": 3}))

# ---------------------------------------------------------------- 6 Postcard (cloze)
postcard = """public class Postcard {
    private String _city;
    private int _stamps;

    public Postcard(String city, int stamps) {
        _city = city;
        _stamps = stamps;
    }

    public String toString() {
        return _city + ", " + _stamps + " stamps";
    }
}"""
postcardT = """public class PostcardTester {
    public static void main(String [] args) {
        Postcard p = new Postcard("Eilat", 2);
        assertEquals("postcard text", "Eilat, 2 stamps", [[3]]);
    }

    public static void assertEquals(String msg, [[1]]) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println([[2]]);
    }
}"""
post_gaps = {1: ["String exp, String act", "boolean exp, boolean act", "int exp, int act", "String exp, int act"],
             2: ['exp.equals(act) ? " - pass" : " - Error"', 'exp == act ? " - pass" : " - Error"',
                 'exp = act ? " - pass" : " - Error"', 'act.equals(msg) ? " - pass" : " - Error"'],
             3: ["p.toString()", "p", "p.toString", "\"p\""]}
Q.append(({
    "type": "cloze",
    "topic": he("העמסה של ~assertEquals ל-~String"),
    "text": "השלימו את תוכנית הבדיקות כך שתדפיס את הפלט:",
    "output": "postcard text : exp=Eilat, 2 stamps, act=Eilat, 2 stamps - pass",
    "frames": [postcard, postcardT],
    "gaps": post_gaps,
    "explanation": [
        {"type": "he", "text": he("~toString מחזירה ~String, ולכן הצפי והערך בפועל מסוג ~String. את התוכן משווים ב-~equals — ~== משווה כתובות ונותן ~Error.")},
        {"type": "code", "text": "exp.equals(act)    // true: same text"},
    ],
}, {"kind": "brute", "frames": [postcard, postcardT], "gaps": post_gaps}))

# ---------------------------------------------------------------- 7 Altitude
alt = """public class Altitude {
    private int _meters;

    public Altitude(int meters) {
        _meters = meters;
    }

    public int difference(Altitude other) {
        return _meters - other._meters;
    }
}"""
altT = tester("Altitude", """Altitude a1 = new Altitude(1200);
Altitude a2 = new Altitude(900);
assertEquals("a1 difference a2", 300, a1.difference(a2));
assertEquals("a2 difference a1", 300, a2.difference(a1));""")
Q.append(({
    "type": "multichoice",
    "topic": "שיטה שמחזירה מספר",
    "text": he("ההפרש בין שני גבהים הוא תמיד מספר חיובי או 0.\nמה יהיה הפלט של תוכנית הבדיקות?"),
    "code": [alt, altT],
    "options": [
        {"type": "code", "text": "a1 difference a2 : exp=300, act=300 - pass\na2 difference a1 : exp=300, act=-300 - Error"},
        {"type": "code", "text": "a1 difference a2 : exp=300, act=300 - pass\na2 difference a1 : exp=300, act=300 - pass"},
        {"type": "code", "text": "a1 difference a2 : exp=300, act=-300 - Error\na2 difference a1 : exp=300, act=300 - pass"},
        {"type": "code", "text": "a1 difference a2 : exp=300, act=-300 - Error\na2 difference a1 : exp=300, act=-300 - Error"},
    ],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("בלי ~Math.abs^ התוצאה שלילית כשהגובה הנשאל נמוך יותר. לכן בודקים את שני סדרי הזימון — הבדיקה הראשונה לבדה עוברת.")},
        {"type": "code", "text": "a2.difference(a1)    // 900 - 1200 = -300\nreturn Math.abs(_meters - other._meters);    // fixed"},
    ],
}, {"kind": "mc_output", "frames": [alt, altT]}))

# ---------------------------------------------------------------- 8 Pixel (gapselect, all pass)
pixel = """public class Pixel {
    private int _x;
    private int _y;

    public Pixel(int x, int y) {
        _x = x;
        _y = y;
    }

    public int getX() {
        return _x;
    }

    public int getY() {
        return _y;
    }

    public Pixel moveRight(int steps) {
        return new Pixel(_x + steps, _y);
    }
}"""
pixelT = tester("Pixel", """Pixel p1 = new Pixel(5, 4);
Pixel p2 = p1.moveRight(8);
assertEquals("p2 x", [[1]], p2.getX());
assertEquals("p2 y", [[2]], p2.getY());
assertEquals("p1 x", [[3]], p1.getX());""")
pixel_gaps = {1: ["13", "8", "5", "12"], 2: ["4", "12", "0", "8"], 3: ["5", "13", "8", "0"]}
Q.append(({
    "type": "gapselect",
    "topic": "שיטה שמחזירה אובייקט",
    "text": ALLPASS,
    "frames": [pixel, pixelT],
    "gaps": pixel_gaps,
    "explanation": [
        {"type": "he", "text": he("בודקים כל תכונה של האובייקט המוחזר, וגם שהאובייקט הנשאל לא השתנה — ~moveRight יוצרת פיקסל חדש.")},
        {"type": "code", "text": "p2 = new Pixel(5 + 8, 4)    // x 13, y 4\np1                          // x 5, unchanged"},
    ],
}, {"kind": "allpass", "frames": [pixel, pixelT], "gaps": pixel_gaps, "lines": 3}))

# ---------------------------------------------------------------- 9 Projector
proj = """public class Projector {
    public static final int MIN_LIGHT = 10;
    public static final int MAX_LIGHT = 90;
    public static final int DEF_LIGHT = 50;

    private int _light;

    public Projector(int light) {
        if (light >= MIN_LIGHT && light <= MAX_LIGHT) {
            _light = light;
        } else {
            _light = DEF_LIGHT;
        }
    }

    public int getLight() {
        return _light;
    }

    public void setLight(int light) {
        if (light >= MIN_LIGHT) {
            _light = light;
        }
    }
}"""
projBody = """Projector p = new Projector(50);
p.setLight(10);
assertEquals("setLight(10)", 10, p.getLight());
p.setLight(90);
assertEquals("setLight(90)", 90, p.getLight());
p.setLight(40);
assertEquals("setLight(40)", 40, p.getLight());
p.setLight(5);
assertEquals("setLight(5)", 40, p.getLight());"""
projT = tester("Projector", projBody)
proj_opts = ["p.setLight(95);", "p.setLight(0);", "p.setLight(60);", "p = new Projector(95);"]
proj_extra = ['p.setLight(95);\nassertEquals("extra", 40, p.getLight());',
              'p.setLight(0);\nassertEquals("extra", 40, p.getLight());',
              'p.setLight(60);\nassertEquals("extra", 60, p.getLight());',
              'p = new Projector(95);\nassertEquals("extra", 50, p.getLight());']


def check_projector():
    base = run_java([proj, projT])
    res = []
    for extra in proj_extra:
        out = run_java([proj, tester("Projector", projBody + "\n" + extra)])
        res.append(out.split("\n")[-1].endswith("- Error"))
    fixed = proj.replace("if (light >= MIN_LIGHT) {", "if (light >= MIN_LIGHT && light <= MAX_LIGHT) {")
    fixed_ok = []
    for extra in proj_extra:
        out = run_java([fixed, tester("Projector", projBody + "\n" + extra)])
        fixed_ok.append(out is not None and all(x.endswith("- pass") for x in out.split("\n")))
    ok = (base is not None and all(x.endswith("- pass") for x in base.split("\n"))
          and res == [True, False, False, False] and all(fixed_ok))
    return ok, "base=%r\nextra Error=%s\nall pass on fixed class=%s" % (base, res, fixed_ok)


Q.append(({
    "type": "multichoice",
    "topic": "בדיקה שחושפת באג",
    "text": he("במחלקה יש באג, אבל כל הבדיקות בתוכנית מדפיסות ~pass.\nאחרי איזו פעולה, עם בדיקה של הערך הצפוי, תופיע ~Error?"),
    "code": [proj, projT],
    "options": proj_opts,
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("ב-~setLight חסרה בדיקת הגבול העליון. רק ערך מעל ~MAX_LIGHT חושף זאת — והטבלה לא בדקה ערך כזה.")},
        {"type": "code", "text": "p.setLight(95);    // expected 40, actual 95\nlight >= MIN_LIGHT && light <= MAX_LIGHT    // fixed"},
    ],
}, {"kind": "custom", "fn": check_projector}))

# ---------------------------------------------------------------- 10 Stall + OpenHour (gapselect)
openhour = """public class OpenHour {
    private int _hour;
    private int _minute;

    public OpenHour(int hour, int minute) {
        _hour = hour;
        _minute = minute;
    }

    public OpenHour(OpenHour other) {
        _hour = other._hour;
        _minute = other._minute;
    }

    public int getHour() {
        return _hour;
    }

    public int getMinute() {
        return _minute;
    }

    public void setMinute(int minute) {
        if (minute >= 0 && minute <= 59) {
            _minute = minute;
        }
    }
}"""
stall = """public class Stall {
    private String _name;
    private OpenHour _opens;

    public Stall(String name, int hour, int minute) {
        _name = name;
        _opens = new OpenHour(hour, minute);
    }

    public OpenHour getOpens() {
        return new OpenHour(_opens);
    }
}"""
stallT = tester("Stall", """Stall s = new Stall("juice", 9, 15);
OpenHour t = [[3]];
[[1]]
assertEquals("getOpens aliasing", 15, [[2]]);""")
stall_gaps = {1: ["t.setMinute(40);", "t.getMinute(40);", "t._minute = 40;", "s.setMinute(40);"],
              2: ["s.getOpens().getMinute()", "t.getMinute()", "s.getOpens().getHour()", "s.getOpens.getMinute()"],
              3: ["s.getOpens()", "s.getOpens", "s._opens", "Stall.getOpens()"]}
Q.append(({
    "type": "gapselect",
    "topic": he("בדיקת ~aliasing ב-~getter"),
    "text": he("השלימו את בדיקת ה-~aliasing כך שתדפיס את הפלט:"),
    "output": "getOpens aliasing : exp=15, act=15 - pass",
    "frames": [openhour, stall, stallT],
    "gaps": stall_gaps,
    "explanation": [
        {"type": "he", "text": he("משנים את האובייקט שהמשתמש קיבל, ושואלים שוב את הדוכן. אם ~getOpens מחזירה עותק, שעת הפתיחה בדוכן לא השתנתה.")},
        {"type": "code", "text": "t.setMinute(40);              // changes the copy only\ns.getOpens().getMinute()      // 15"},
    ],
}, {"kind": "brute", "frames": [openhour, stall, stallT], "gaps": stall_gaps}))


# ================================================================ distractor lines (verified in Java)
S = {n: spec for n, (_, spec) in enumerate(Q, 1)}
note(Q, 3, "exp = 100             // the last valid value stays -> exp=100, act=150 - Error",
     with_gap(S[3], 2, "100"),
     "after setTempo(150) : exp=150, act=150 - pass\nafter setTempo(250) : exp=100, act=150 - Error")
note(Q, 5, "r1 better r3: true   // equal places, 3 < 3 -> exp=true, act=false - Error",
     with_gap(S[5], 3, "true"),
     "r1 better r2 : exp=true, act=true - pass\nr2 better r1 : exp=false, act=false - pass\n"
     "r1 better r3 : exp=true, act=false - Error")
note(Q, 6, "exp == act         // two objects -> act=Eilat, 2 stamps - Error",
     with_gap(S[6], 2, post_gaps[2][1]), "postcard text : exp=Eilat, 2 stamps, act=Eilat, 2 stamps - Error")
note(Q, 8, "p1 x: 13                    // p1 does not move -> exp=13, act=5 - Error",
     with_gap(S[8], 3, "13"),
     "p2 x : exp=13, act=13 - pass\np2 y : exp=4, act=4 - pass\np1 x : exp=13, act=5 - Error")
note(Q, 9, "p = new Projector(95);    // the constructor checks both limits -> exp=50, act=50 - pass",
     [proj, tester("Projector", projBody + "\n" + proj_extra[3])],
     "setLight(10) : exp=10, act=10 - pass\nsetLight(90) : exp=90, act=90 - pass\n"
     "setLight(40) : exp=40, act=40 - pass\nsetLight(5) : exp=40, act=40 - pass\nextra : exp=50, act=50 - pass")
note(Q, 10, "t.getMinute()                 // the copy -> exp=15, act=40 - Error",
     with_gap(S[10], 2, "t.getMinute()"), "getOpens aliasing : exp=15, act=40 - Error")


if __name__ == "__main__":
    bad = run_all(Q, OUT, "02", he("בדיקות אוטומטיות — קריאה וכתיבה של תוכנית בדיקות"))
    sys.exit(1 if bad else 0)
