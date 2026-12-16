"""Build and verify autoTests_4.12_01.json.

Every question is defined by its Java frames (one class per frame, the class
under test first, the <Class>Tester last). Completion questions use [[n]]
placeholders; every combination of options is compiled and run.
Run: python3 build_01.py  (writes the JSON next to this script)
"""
import itertools
from concurrent.futures import ThreadPoolExecutor
import json
import os
import re
import subprocess
import sys
import tempfile

os.environ.pop("JAVA_TOOL_OPTIONS", None)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "autoTests_4.12_01.json")
R = "‏"   # RLM, written as ~ in Hebrew text
L = "‎"   # LRM, written as ^ in Hebrew text
NB = " "


def he(s):
    return s.replace("~", R).replace("^", L)


def run_java(frames):
    """Compile every frame as its own file, run the last class. Returns output or None."""
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
        names = []
        for src in frames:
            name = re.search(r"class (\w+)", src).group(1)
            names.append(name)
            with open(os.path.join(d, name + ".java"), "w") as f:
                f.write(src)
        c = subprocess.run(["javac"] + [n + ".java" for n in names], cwd=d,
                           capture_output=True, text=True)
        if c.returncode != 0:
            return None
        r = subprocess.run(["java", names[-1]], cwd=d, capture_output=True, text=True)
        return r.stdout.rstrip("\n") if r.returncode == 0 else "RUNTIME:" + r.stderr


def fill(frames, gaps, combo):
    out = []
    for fr in frames:
        for gid, val in zip(gaps, combo):
            fr = fr.replace("[[%d]]" % gid, val)
        out.append(fr)
    return out


ASSERT_INT = """    public static void assertEquals(String msg, int exp, int act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }"""
ASSERT_BOOL = ASSERT_INT.replace("int exp, int act", "boolean exp, boolean act")


def tester(cls, body, asserts=ASSERT_INT):
    lines = "\n".join("        " + ln if ln else "" for ln in body.split("\n"))
    return ("public class %sTester {\n    public static void main(String [] args) {\n%s\n    }\n\n%s\n}"
            % (cls, lines, asserts))


Q = []   # (json question, verification spec)

# ---------------------------------------------------------------- 1 Robot
robot = """public class Robot {
    public static final int MIN_SPEED = 1;
    public static final int MAX_SPEED = 10;
    public static final int DEF_SPEED = 3;

    private int _speed;

    public Robot(int speed) {
        if (speed >= MIN_SPEED && speed <= MAX_SPEED) {
            _speed = speed;
        } else {
            _speed = DEF_SPEED;
        }
    }

    public int getSpeed() {
        return _speed;
    }
}"""
robotT = tester("Robot", 'Robot r = new Robot(5);\nassertEquals("robot speed", 5, r.getSpeed());')
Q.append(({
    "type": "multichoice",
    "topic": he("פלט של ~assertEquals"),
    "text": "מה יהיה הפלט של התוכנית?",
    "code": [robot, robotT],
    "options": [
        {"type": "code", "text": "robot speed : exp=5, act=5 - pass"},
        {"type": "code", "text": "robot speed : exp=5, act=5 - Error"},
        {"type": "code", "text": "robot speed : exp=5, act=3 - Error"},
        {"type": "code", "text": "exp=5, act=5 - pass"},
    ],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("השיטה מדפיסה את ההודעה, את הערך הצפוי ואת הערך בפועל, ואחריהם ~pass כשהם שווים. 5 בטווח, ולכן נשמר.")},
        {"type": "code", "text": "msg = \"robot speed\"\nexp = 5    // expected\nact = 5    // r.getSpeed()"},
    ],
}, {"kind": "mc_output", "frames": [robot, robotT]}))

# ---------------------------------------------------------------- 2 Toaster
toaster = """public class Toaster {
    public static final int MIN_LEVEL = 1;
    public static final int MAX_LEVEL = 6;
    public static final int DEF_LEVEL = 3;

    private int _level;

    public Toaster(int level) {
        if (level >= MIN_LEVEL && level <= MAX_LEVEL) {
            _level = level;
        } else {
            _level = DEF_LEVEL;
        }
    }

    public int getLevel() {
        return _level;
    }
}"""
toasterT_shown = """public class ToasterTester {
    public static void main(String [] args) {
        Toaster t = new Toaster(4);
        assertEquals("toaster level", 4, t.getLevel());
    }

    // missing line
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }
}"""
toaster_opts = [
    "public static void assertEquals(String msg, int exp, int act) {",
    "public void assertEquals(String msg, int exp, int act) {",
    "public static int assertEquals(String msg, int exp, int act) {",
    "public static void assertEquals(int exp, int act, String msg) {",
]
Q.append(({
    "type": "multichoice",
    "topic": he("הצהרת ~assertEquals"),
    "text": he("בתוכנית הבדיקות חסרה שורה, במקום ההערה ~missing line.\nאיזו שורה תאפשר לתוכנית להתקמפל?"),
    "code": [toaster, toasterT_shown],
    "options": toaster_opts,
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("~main סטטית, ולכן מזמנת בלי אובייקט רק שיטה סטטית. השיטה רק מדפיסה — ~void. סדר הפרמטרים כמו בזימון.")},
        {"type": "code", "text": "assertEquals(\"toaster level\", 4, t.getLevel());\n//           String msg,     exp, act"},
    ],
}, {"kind": "mc_compile", "frames": [toaster, toasterT_shown],
    "slot": "    // missing line", "options": toaster_opts}))

# ---------------------------------------------------------------- 3 Canoe
canoe = """public class Canoe {
    public static final int MIN_SEATS = 1;
    public static final int MAX_SEATS = 4;
    public static final int DEF_SEATS = 2;

    private int _seats;

    public Canoe(int seats) {
        if (seats >= MIN_SEATS && seats <= MAX_SEATS) {
            _seats = seats;
        } else {
            _seats = DEF_SEATS;
        }
    }

    public int getSeats() {
        return _seats;
    }
}"""
canoeCheck = tester("Canoe", "\n".join(
    'System.out.println("Canoe(%d) seats " + new Canoe(%d).getSeats());' % (v, v)
    for v in (0, 1, 2, 3, 4, 5)), "")
Q.append(({
    "type": "multichoice",
    "topic": "קצוות הטווח בטבלת בדיקות",
    "text": he("בטבלת הבדיקות של הבנאי חסרות שתי בדיקות של ערכים בקצוות הטווח החוקי.\nאילו ערכים של ~seats יש לבדוק בהן?"),
    "code": canoe,
    "options": [{"type": "code", "text": "seats: %s" % s} for s in ("1, 4", "0, 5", "2, 3", "1, 2")],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("קצוות הטווח הם הערך הקטן והגדול ביותר שעדיין חוקיים. 0 ו-5 קרובים לקצוות, אבל מחוץ לטווח — הם בדיקות אחרות בטבלה.")},
        {"type": "code", "text": "new Canoe(1)    // seats 1\nnew Canoe(4)    // seats 4\nnew Canoe(5)    // seats 2, out of range"},
    ],
}, {"kind": "check_lines", "frames": [canoe, canoeCheck],
    "expect": "Canoe(0) seats 2\nCanoe(1) seats 1\nCanoe(2) seats 2\nCanoe(3) seats 3\nCanoe(4) seats 4\nCanoe(5) seats 2"}))

# ---------------------------------------------------------------- 4 Tide
tide = """public class Tide {
    private int _height;

    public Tide(int height) {
        _height = height;
    }

    public boolean higher(Tide other) {
        return _height > other._height;
    }
}"""
tideT = tester("Tide", 'Tide t1 = new Tide(120);\nTide t2 = new Tide(90);\nassertEquals("t1 higher t2", false, t1.higher(t2));', ASSERT_BOOL)
Q.append(({
    "type": "multichoice",
    "topic": he("בדיקה של ~boolean"),
    "text": "מה יהיה הפלט של התוכנית?",
    "code": [tide, tideT],
    "options": [
        {"type": "code", "text": "t1 higher t2 : exp=false, act=true - Error"},
        {"type": "code", "text": "t1 higher t2 : exp=false, act=false - pass"},
        {"type": "code", "text": "t1 higher t2 : exp=true, act=true - pass"},
        {"type": "code", "text": "t1 higher t2 : exp=true, act=false - Error"},
    ],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("120 גבוה מ-90, ולכן ~higher מחזירה ~true. המחלקה תקינה — הערך הצפוי שנכתב בבדיקה הוא השגוי.")},
        {"type": "code", "text": "exp = false    // written in the test\nact = true     // t1.higher(t2)"},
    ],
}, {"kind": "mc_output", "frames": [tide, tideT]}))

# ---------------------------------------------------------------- 5 ParkingSpot
spot = """public class ParkingSpot {
    public static final int MIN_FLOOR = 0;
    public static final int MAX_FLOOR = 5;
    public static final int DEF_FLOOR = 1;
    public static final int MIN_SPOT = 1;
    public static final int MAX_SPOT = 40;
    public static final int DEF_SPOT = 10;

    private int _floor;
    private int _spot;

    public ParkingSpot(int floor, int spot) {
        if (floor >= MIN_FLOOR && floor <= MAX_FLOOR) {
            _floor = floor;
        } else {
            _floor = DEF_FLOOR;
        }
        if (spot >= MIN_SPOT && spot <= MAX_SPOT) {
            _spot = spot;
        } else {
            _spot = DEF_SPOT;
        }
    }

    public int getFloor() {
        return _floor;
    }

    public int getSpot() {
        return _spot;
    }
}"""
spotCheck = tester("ParkingSpot", 'ParkingSpot p = new ParkingSpot(7, 25);\nSystem.out.println("floor " + p.getFloor() + ", spot " + p.getSpot());', "")
Q.append(({
    "type": "multichoice",
    "topic": "תוצאה צפויה לבנאי",
    "text": he("בטבלת הבדיקות של הבנאי יש בדיקה של ~new ParkingSpot(7, 25)^.\nמהי התוצאה הצפויה שתירשם בטבלה?"),
    "code": spot,
    "options": [
        {"type": "code", "text": "floor 1, spot 25"},
        {"type": "code", "text": "floor 1, spot 10"},
        {"type": "code", "text": "floor 5, spot 25"},
        {"type": "code", "text": "floor 7, spot 25"},
    ],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("כל תכונה נבדקת לחוד: הקומה 7 מחוץ לטווח ומוחלפת בברירת המחדל, והמקום 25 חוקי ונשמר.")},
        {"type": "code", "text": "floor 7  -> DEF_FLOOR = 1\nspot 25  -> 25    // MIN_SPOT..MAX_SPOT"},
    ],
}, {"kind": "check_lines", "frames": [spot, spotCheck], "expect": "floor 1, spot 25"}))

# ---------------------------------------------------------------- 6 Bench (cloze)
bench = """public class Bench {
    public static final int MIN_SEATS = 2;
    public static final int MAX_SEATS = 6;
    public static final int DEF_SEATS = 4;

    private int _seats;

    public Bench(int seats) {
        if (seats >= MIN_SEATS && seats <= MAX_SEATS) {
            _seats = seats;
        } else {
            _seats = DEF_SEATS;
        }
    }

    public int getSeats() {
        return _seats;
    }

    public void setSeats(int seats) {
        if (seats >= MIN_SEATS && seats <= MAX_SEATS) {
            _seats = seats;
        }
    }
}"""
benchT = tester("Bench", 'Bench b = [[3]];\n[[1]]\nassertEquals("bench invalid seats", [[2]], b.getSeats());')
bench_gaps = {1: ["b.setSeats(9);", "b.getSeats(9);", "setSeats(9);", "Bench.setSeats(9);"],
              2: ["3", "9", "6", "4"],
              3: ["new Bench(3)", "Bench(3)", "new Bench()", "new Bench(3, 9)"]}
Q.append(({
    "type": "cloze",
    "topic": he("בדיקת ~setter עם ערך לא חוקי"),
    "text": he("הבדיקה מנסה לקבוע 9 מושבים — ערך מחוץ לטווח.\nהשלימו את התוכנית כך שתתקמפל והבדיקה תעבור (תדפיס ~pass)."),
    "frames": [bench, benchT],
    "gaps": bench_gaps,
    "explanation": [
        {"type": "he", "text": he("~setSeats מתעלמת מבקשה מחוץ לטווח, ולכן הצפי הוא הערך שהיה לפני הזימון — לא 9 ולא ברירת המחדל.")},
        {"type": "code", "text": "new Bench(3)      // seats 3\nb.setSeats(9);    // ignored, seats 3"},
    ],
}, {"kind": "allpass", "frames": [bench, benchT], "gaps": bench_gaps, "lines": 1}))

# ---------------------------------------------------------------- 7 Guitar
guitar = """public class Guitar {
    private String _model;
    private int _strings;

    public Guitar(String model, int strings) {
        _model = model;
        _strings = strings;
    }

    public String toString() {
        return _model + " " + _strings + " strings";
    }
}"""
ASSERT_STR_EQ = """    public static void assertEquals(String msg, String exp, String act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }"""
guitarT = tester("Guitar", 'Guitar g = new Guitar("Ivy", 6);\nassertEquals("guitar text", "Ivy 6 strings", g.toString());', ASSERT_STR_EQ)
Q.append(({
    "type": "multichoice",
    "topic": he("השוואת ~String בבדיקה"),
    "text": "מה יהיה הפלט של התוכנית?",
    "code": [guitar, guitarT],
    "options": [
        {"type": "code", "text": "guitar text : exp=Ivy 6 strings, act=Ivy 6 strings - Error"},
        {"type": "code", "text": "guitar text : exp=Ivy 6 strings, act=Ivy 6 strings - pass"},
        {"type": "code", "text": "guitar text : exp=Ivy 6 strings, act=Guitar@1b6d3586 - Error"},
        "אין פלט — התוכנית לא מתקמפלת",
    ],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("~toString בונה מחרוזת חדשה, ו-~== משווה כתובות. התוכן זהה אבל הבדיקה נכשלת — מחרוזות משווים ב-~equals.")},
        {"type": "code", "text": "exp == act         // false: two objects\nexp.equals(act)    // true: same text"},
    ],
}, {"kind": "mc_output", "frames": [guitar, guitarT]}))

# ---------------------------------------------------------------- 8 Rocket (cloze)
rocket = """public class Rocket {
    public static final int MIN_FUEL = 0;
    public static final int MAX_FUEL = 100;
    public static final int DEF_FUEL = 50;

    private int _fuel;

    public Rocket(int fuel) {
        if (fuel >= MIN_FUEL && fuel <= MAX_FUEL) {
            _fuel = fuel;
        } else {
            _fuel = DEF_FUEL;
        }
    }

    public int getFuel() {
        return _fuel;
    }
}"""
rocketT = """public class RocketTester {
    public static void main(String [] args) {
        Rocket r1 = new Rocket(80);
        assertEquals("rocket fuel", 80, r1.getFuel());
        Rocket r2 = new Rocket(120);
        assertEquals("rocket default", 50, [[3]]);
    }

    public static void assertEquals(String msg, int exp, int act) {
        [[1]]
        [[2]]
    }
}"""
rocket_gaps = {
    1: ['System.out.print(msg + " : exp=" + exp + ", act=" + act);',
        'System.out.println(msg + " : exp=" + exp + ", act=" + act);',
        'System.out.print(" : exp=" + exp + ", act=" + act);',
        'System.out.print(msg + " : exp=" + exp + act);'],
    2: ['System.out.println(exp == act ? " - pass" : " - Error");',
        'System.out.println(exp != act ? " - pass" : " - Error");',
        'System.out.println(exp = act ? " - pass" : " - Error");',
        'System.out.println(act ? " - pass" : " - Error");'],
    3: ["r2.getFuel()", "r1.getFuel()", "r2.getFuel", "r2._fuel"],
}
Q.append(({
    "type": "cloze",
    "topic": he("מימוש ~assertEquals"),
    "text": "השלימו את תוכנית הבדיקות כך שתדפיס את הפלט:",
    "output": "rocket fuel : exp=80, act=80 - pass\nrocket default : exp=50, act=50 - pass",
    "frames": [rocket, rocketT],
    "gaps": rocket_gaps,
    "explanation": [
        {"type": "he", "text": he("~print משאירה את הדיווח באותה שורה, ו-~println מסיימת אותה. ~pass מודפס כשהצפוי והערך בפועל שווים.")},
        {"type": "code", "text": "print(msg + ...)    // rocket fuel : exp=80, act=80\nprintln(... - pass)  // same line, then a new line"},
    ],
}, {"kind": "brute", "frames": [rocket, rocketT], "gaps": rocket_gaps}))

# ---------------------------------------------------------------- 9 Helmet (gapselect)
helmet = """public class Helmet {
    public static final int MIN_SIZE = 50;
    public static final int MAX_SIZE = 62;
    public static final int DEF_SIZE = 56;

    private int _size;

    public Helmet(int size) {
        if (size >= MIN_SIZE && size <= MAX_SIZE) {
            _size = size;
        } else {
            _size = DEF_SIZE;
        }
    }

    public int getSize() {
        return _size;
    }
}"""
helmetT = tester("Helmet", 'Helmet h = new Helmet(70);\nassertEquals("helmet size", [[1]], [[2]]);',
                 ASSERT_INT.replace("public static void", "[[3]]"))
helmet_gaps = {1: ["56", "70", "62", "50"],
               2: ["h.getSize()", "h._size", "h.getSize", "Helmet.getSize()"],
               3: ["public static void", "public void", "public static int", "public static boolean"]}
Q.append(({
    "type": "gapselect",
    "topic": he("בדיקת בנאי דרך ~getter"),
    "text": he("השלימו את תוכנית הבדיקות כך שתתקמפל והבדיקה תעבור (תדפיס ~pass)."),
    "frames": [helmet, helmetT],
    "gaps": helmet_gaps,
    "explanation": [
        {"type": "he", "text": he("70 מחוץ לטווח, ולכן הצפי הוא ~DEF_SIZE. את הערך בפועל מקבלים מה-~getter — התכונה פרטית, ו-~getSize שייכת לאובייקט.")},
        {"type": "code", "text": "new Helmet(70)    // size DEF_SIZE = 56\nh.getSize()       // act = 56"},
    ],
}, {"kind": "allpass", "frames": [helmet, helmetT], "gaps": helmet_gaps, "lines": 1}))

# ---------------------------------------------------------------- 10 Puzzle (gapselect)
puzzle = """public class Puzzle {
    private int _pieces;
    private String _theme;

    public Puzzle(int pieces, String theme) {
        _pieces = pieces;
        _theme = theme;
    }

    public boolean equals(Puzzle other) {
        return _pieces == other._pieces && _theme.equals(other._theme);
    }
}"""
puzzleT = """public class PuzzleTester {
    public static void main(String [] args) {
        Puzzle p1 = new Puzzle(500, "sea");
        Puzzle p2 = new Puzzle(500, "sea");
        assertEquals("p1 equals p2", [[2]]);
    }

    public static void assertEquals(String msg, [[1]]) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println([[3]] ? " - pass" : " - Error");
    }
}"""
puzzle_gaps = {1: ["boolean exp, boolean act", "int exp, int act", "String exp, String act", "boolean exp, int act"],
               2: ["true, p1.equals(p2)", "\"true\", p1.equals(p2)", "true, p1 == p2", "p1.equals(p2)"],
               3: ["exp == act", "exp != act", "exp.equals(act)", "exp && !act"]}
Q.append(({
    "type": "gapselect",
    "topic": he("העמסה של ~assertEquals ל-~boolean"),
    "text": "השלימו את תוכנית הבדיקות כך שתדפיס את הפלט:",
    "output": "p1 equals p2 : exp=true, act=true - pass",
    "frames": [puzzle, puzzleT],
    "gaps": puzzle_gaps,
    "explanation": [
        {"type": "he", "text": he("~equals מחזירה ~boolean, ולכן גם הצפי והפרמטרים מסוג ~boolean. ~== משווה כתובות של שני אובייקטים נפרדים ונותן ~false.")},
        {"type": "code", "text": "p1.equals(p2)    // true: same content\np1 == p2         // false: two objects"},
    ],
}, {"kind": "brute", "frames": [puzzle, puzzleT], "gaps": puzzle_gaps}))


# ================================================================ verification
def verify(q, spec):
    k = spec["kind"]
    if k == "mc_output":
        out = run_java(spec["frames"])
        exp = q["options"][0]["text"]
        others = [o["text"] if isinstance(o, dict) else o for o in q["options"][1:]]
        ok = out == exp and out not in others
        return ok, "output=%r" % out
    if k == "check_lines":
        out = run_java(spec["frames"])
        return out == spec["expect"], "output=%r" % out
    if k == "mc_compile":
        res = []
        for opt in spec["options"]:
            fr = [f.replace(spec["slot"], "    " + opt) for f in spec["frames"]]
            res.append(run_java(fr) is not None)
        return res == [True, False, False, False], "compiles=%s" % res
    if k == "custom":
        return spec["fn"]()
    if k in ("brute", "allpass"):
        # brute: exactly one combination prints q["output"].
        # allpass: no output is shown (it would reveal the expected values);
        # exactly one combination compiles and prints spec["lines"] lines, all "- pass".
        ids = sorted(spec["gaps"])
        hits, summary = [], {}
        combos = list(itertools.product(*[spec["gaps"][i] for i in ids]))
        with ThreadPoolExecutor(max_workers=8) as pool:
            outs = list(pool.map(lambda c: run_java(fill(spec["frames"], ids, c)), combos))
        for combo, out in zip(combos, outs):
            key = "COMPILE_ERROR" if out is None else out
            summary[key] = summary.get(key, 0) + 1
            if k == "brute":
                good = out == q["output"]
            else:
                ls = out.split("\n") if out else []
                good = len(ls) == spec["lines"] and all(x.endswith(" - pass") for x in ls)
            if good:
                hits.append(combo)
        answer = tuple(spec["gaps"][i][0] for i in ids)
        detail = "%d combos, hits=%s\n" % (sum(summary.values()), hits)
        detail += "\n".join("   %3d  %r" % (n, o[:90]) for o, n in sorted(summary.items(), key=lambda x: -x[1]))
        return hits == [answer], detail
    raise ValueError(k)


def with_gap(spec, gid, val):
    """The program of a completion question with every blank correct except gid = val."""
    ids = sorted(spec["gaps"])
    combo = [val if i == gid else spec["gaps"][i][0] for i in ids]
    return fill(spec["frames"], ids, combo)


def apply_notes(q):
    """Distractor lines for the explanation. Each note is (line, frames, expected output or None
    for a compile error). The output is verified in Java, then the line is appended to the code
    part of the explanation."""
    notes = q.pop("notes", [])
    ok, detail = True, []
    for line, frames, expected in notes:
        out = run_java(frames)
        good = out == expected
        ok = ok and good
        detail.append("   note %s: %r" % ("OK" if good else "FAIL got", out if not good else line))
        code = [e for e in q["explanation"] if e["type"] == "code"][-1]
        code["text"] += "\n" + line
    return ok, "\n".join(detail)


def run_all(Q, out_path, level, topic):
    bad = 0
    for n, (q, spec) in enumerate(Q, 1):
        ok, detail = verify(q, spec)
        ok2, detail2 = apply_notes(q)
        print("Q%d %s %s\n%s%s" % (n, q["type"], "OK" if ok and ok2 else "FAIL", detail,
                                   "\n" + detail2 if detail2 else ""), flush=True)
        bad += not (ok and ok2)
    data = {"level": level, "topic": topic, "questionsHe": [to_json(q) for q, _ in Q]}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("written", out_path, "failures:", bad)
    return bad


def to_json(q):
    q = dict(q)
    frames = q.pop("frames", None)
    gaps = q.pop("gaps", None)
    if q["type"] == "multichoice":
        return q
    text = "\n---\n".join(frames)
    # renumber the blanks by order of appearance in the code
    seen = [int(x) for x in re.findall(r"\[\[(\d+)\]\]", text)]
    remap = {old: new for new, old in enumerate(dict.fromkeys(seen), 1)}
    text = re.sub(r"\[\[(\d+)\]\]", lambda m: "[[%d]]" % remap[int(m.group(1))], text)
    gaps = {remap[i]: v for i, v in gaps.items()}
    lines = text.split("\n")
    if q["type"] == "gapselect":
        q["codeLines"] = ["---" if ln == "---" else ln for ln in lines]
        q["gaps"] = [{"id": i, "options": gaps[i], "answer": gaps[i][0]} for i in sorted(gaps)]
    else:
        cl = []
        for ln in lines:
            if ln == "---":
                cl.append("---")
                continue
            m = re.search(r"\[\[(\d+)\]\]", ln)
            if m:
                i = int(m.group(1))
                cl.append({"before": ln[:m.start()], "blank": {"options": gaps[i], "answer": gaps[i][0]},
                           "after": ln[m.end():]})
            else:
                cl.append({"before": ln, "blank": None, "after": ""})
        q["codeLines"] = cl
    q["code"] = None
    order = ["type", "topic", "text", "output", "code", "codeLines", "gaps", "explanation"]
    return {k: q[k] for k in order if k in q}


# ================================================================ distractor lines (verified in Java)
def note(Q, n, line, frames, expected):
    Q[n - 1][0].setdefault("notes", []).append((line, frames, expected))


S = {n: spec for n, (_, spec) in enumerate(Q, 1)}
note(Q, 6, "exp = 4           // not DEF_SEATS: the setter keeps 3 -> exp=4, act=3 - Error",
     with_gap(S[6], 2, "4"), "bench invalid seats : exp=4, act=3 - Error")
note(Q, 8, "println(msg + ...)  // \" - pass\" moves to its own line",
     with_gap(S[8], 1, rocket_gaps[1][1]),
     "rocket fuel : exp=80, act=80\n - pass\nrocket default : exp=50, act=50\n - pass")
note(Q, 9, "exp = 70          // out of range -> exp=70, act=56 - Error",
     with_gap(S[9], 1, "70"), "helmet size : exp=70, act=56 - Error")
note(Q, 10, "true, p1 == p2   // two objects -> exp=true, act=false - Error",
     with_gap(S[10], 2, "true, p1 == p2"), "p1 equals p2 : exp=true, act=false - Error")


if __name__ == "__main__":
    bad = run_all(Q, OUT, "01", he("בדיקות אוטומטיות — ~assertEquals, טבלת בדיקות ובדיקות בסיסיות"))
    sys.exit(1 if bad else 0)
