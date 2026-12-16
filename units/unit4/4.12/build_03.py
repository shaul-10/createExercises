"""Build and verify autoTests_4.12_03.json (helpers come from build_01.py).
Run: python3 build_03.py
"""
import json
import os
import sys

from build_01 import (ASSERT_BOOL, ASSERT_INT, HERE, he, note, run_all, run_java, tester, to_json,
                      verify, with_gap)

OUT = os.path.join(HERE, "autoTests_4.12_03.json")
ALLPASS = he("השלימו את הערכים הצפויים כך שכל הבדיקות יעברו (ידפיסו ~pass).")


# ================================================================ class builders
def hourmin(parts, validated=False, before_bug=False):
    """HourMin with the requested methods, in a fixed order."""
    s = "public class HourMin {\n"
    if validated:
        s += """    public static final int MIN_HOUR = 0;
    public static final int MAX_HOUR = 23;
    public static final int DEF_HOUR = 0;
    public static final int MIN_MINUTE = 0;
    public static final int MAX_MINUTE = 59;
    public static final int DEF_MINUTE = 0;

"""
    s += "    private int _hour;\n    private int _minute;\n\n"
    if validated:
        s += """    public HourMin(int hour, int minute) {
        if (hour >= MIN_HOUR && hour <= MAX_HOUR) {
            _hour = hour;
        } else {
            _hour = DEF_HOUR;
        }
        if (minute >= MIN_MINUTE && minute <= MAX_MINUTE) {
            _minute = minute;
        } else {
            _minute = DEF_MINUTE;
        }
    }
"""
    else:
        s += """    public HourMin(int hour, int minute) {
        _hour = hour;
        _minute = minute;
    }
"""
    body = {
        "copy": """    public HourMin(HourMin other) {
        _hour = other._hour;
        _minute = other._minute;
    }
""",
        "getHour": """    public int getHour() {
        return _hour;
    }
""",
        "getMinute": """    public int getMinute() {
        return _minute;
    }
""",
        "setMinute": """    public void setMinute(int minute) {
        if (minute >= 0 && minute <= 59) {
            _minute = minute;
        }
    }
""",
        "equals": """    public boolean equals(HourMin other) {
        return _hour == other._hour && _minute == other._minute;
    }
""",
        "before": ("""    public boolean before(HourMin other) {
        return _hour < other._hour;
    }
""" if before_bug else """    public boolean before(HourMin other) {
        return _hour < other._hour || (_hour == other._hour && _minute < other._minute);
    }
"""),
        "toString": """    public String toString() {
        String h = _hour < 10 ? "0" + _hour : "" + _hour;
        String m = _minute < 10 ? "0" + _minute : "" + _minute;
        return h + ":" + m;
    }
""",
    }
    for p in ("copy", "getHour", "getMinute", "setMinute", "equals", "before", "toString"):
        if p in parts:
            s += "\n" + body[p]
    return s + "}"


def shift(parts, ctor="copy", setter="copy", getter="copy", validated=False, int_ctor=False):
    s = "public class Shift {\n"
    if validated:
        s += """    public static final int MIN_DURATION = 30;
    public static final int MAX_DURATION = 600;
    public static final int DEF_DURATION = 480;

"""
    s += "    private String _name;\n    private HourMin _start;\n    private int _duration;\n\n"
    assign = "_start = new HourMin(start);" if ctor == "copy" else "_start = start;"
    if validated:
        s += """    public Shift(String name, HourMin start, int duration) {
        _name = name;
        %s
        if (validDuration(duration)) {
            _duration = duration;
        } else {
            _duration = DEF_DURATION;
        }
    }
""" % assign
    else:
        s += """    public Shift(String name, HourMin start, int duration) {
        _name = name;
        %s
        _duration = duration;
    }
""" % assign
    if int_ctor:
        s += """
    public Shift(String name, int hour, int minute, int duration) {
        _name = name;
        _start = new HourMin(hour, minute);
        _duration = duration;
    }
"""
    body = {
        "getStart": """    public HourMin getStart() {
        return %s;
    }
""" % ("new HourMin(_start)" if getter == "copy" else "_start"),
        "setStart": """    public void setStart(HourMin start) {
        %s
    }
""" % ("_start = new HourMin(start);" if setter == "copy" else "_start = start;"),
        "getDuration": """    public int getDuration() {
        return _duration;
    }
""",
        "setDuration": """    public void setDuration(int duration) {
        if (validDuration(duration)) {
            _duration = duration;
        }
    }
""",
        "getEnd": """    public HourMin getEnd() {
        int total = _start.getHour() * 60 + _start.getMinute() + _duration;
        return new HourMin(total / 60, total % 60);
    }
""",
        "overlaps": """    public boolean overlaps(Shift other) {
        if (_start.before(other._start)) {
            return other._start.before(getEnd());
        }
        return other._start.before(_start) && _start.before(other.getEnd());
    }
""",
        "valid": """    private boolean validDuration(int duration) {
        return duration >= MIN_DURATION && duration <= MAX_DURATION;
    }
""",
    }
    order = ["getStart", "setStart", "getDuration", "setDuration", "getEnd", "overlaps"]
    if validated:
        order.append("valid")
    for p in order:
        if p in parts or p == "valid":
            s += "\n" + body[p]
    return s + "}"


def errors(out):
    return [ln for ln in out.split("\n") if ln.endswith(" - Error")]


def extra_test_check(frames_fn, opts, fixed_fn):
    """Base program all pass; among the options, only the first adds an Error line.
    On the fixed class every option passes (so its expected value is right)."""
    base = run_java(frames_fn(""))
    res, fixed = [], []
    ok = base is not None and not errors(base)
    for o in opts:
        out = run_java(frames_fn(o))
        res.append(out is not None and len(errors(out)) == 1)
        out = run_java(fixed_fn(o))
        fixed.append(out is not None and not errors(out))
    ok = ok and res == [True, False, False, False] and all(fixed)
    return ok, "base=%r\nerrors per option=%s\nall pass on fixed class=%s" % (base, res, fixed)


Q = []

# ---------------------------------------------------------------- 1 constructor aliasing (MC output)
hm1 = hourmin(["copy", "getMinute", "setMinute"])
sh1 = shift(["getStart"], ctor="alias")
sh1T = tester("Shift", """HourMin t = new HourMin(11, 45);
Shift s = new Shift("morning", t, 240);
t.setMinute(20);
assertEquals("constructor aliasing", 45, s.getStart().getMinute());""")
Q.append(({
    "type": "multichoice",
    "topic": he("בדיקת ~aliasing בבנאי"),
    "text": "מה יהיה הפלט של תוכנית הבדיקות?",
    "code": [hm1, sh1, sh1T],
    "options": [
        {"type": "code", "text": "constructor aliasing : exp=45, act=20 - Error"},
        {"type": "code", "text": "constructor aliasing : exp=45, act=45 - pass"},
        {"type": "code", "text": "constructor aliasing : exp=20, act=20 - pass"},
        {"type": "code", "text": "constructor aliasing : exp=45, act=11 - Error"},
    ],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("הבנאי שומר את ~t עצמו ולא עותק, ולכן שינוי ~t אצל המשתמש משנה גם את שעת ההתחלה של המשמרת.")},
        {"type": "code", "text": "_start = start;                 // the same object as t\n_start = new HourMin(start);    // fixed: a copy"},
    ],
}, {"kind": "mc_output", "frames": [hm1, sh1, sh1T]}))

# ---------------------------------------------------------------- 2 setter aliasing (gapselect)
hm2 = hourmin(["copy", "getHour", "getMinute", "setMinute"])
sh2 = shift(["getStart", "setStart"], setter="alias")
sh2T = tester("Shift", """HourMin t = new HourMin(11, 45);
Shift s = new Shift("evening", new HourMin(16, 0), 240);
[[1]]
[[2]]
assertEquals("setStart aliasing", 45, [[3]]);""")
sh2_gaps = {1: ["s.setStart(t);", "s.getStart(t);", "setStart(t);", "s.setStart(new HourMin(t));"],
            2: ["t.setMinute(20);", "t.setMinute(45);", "s.getStart().setMinute(20);", "t.getMinute(20);"],
            3: ["s.getStart().getMinute()", "s.getStart().getHour()", "s.getStart.getMinute()", "s.getMinute()"]}
Q.append(({
    "type": "gapselect",
    "topic": he("בדיקת ~aliasing ב-~setter"),
    "text": he("השלימו את בדיקת ה-~aliasing של ~setStart כך שתדפיס את הפלט:"),
    "output": "setStart aliasing : exp=45, act=20 - Error",
    "frames": [hm2, sh2, sh2T],
    "gaps": sh2_gaps,
    "explanation": [
        {"type": "he", "text": he("מעבירים את ~t ל-~setStart, משנים את ~t ושואלים את המשמרת. ~act=20 מראה שה-~setter שמר את ~t עצמו.")},
        {"type": "code", "text": "s.setStart(t);              // _start = t\nt.setMinute(20);            // the shift changes too\ns.getStart().getMinute()    // 20, expected 45"},
    ],
}, {"kind": "brute", "frames": [hm2, sh2, sh2T], "gaps": sh2_gaps}))

# ---------------------------------------------------------------- 3 overlaps, same start (MC)
hm3 = hourmin(["copy", "getHour", "getMinute", "before"])
sh3 = shift(["getEnd", "overlaps"])
sh3_body = """Shift a = new Shift("a", new HourMin(8, 0), 240);
Shift b = new Shift("b", new HourMin(10, 0), 240);
Shift c = new Shift("c", new HourMin(13, 0), 120);
assertEquals("a overlaps b", true, a.overlaps(b));
assertEquals("b overlaps a", true, b.overlaps(a));
assertEquals("a overlaps c", false, a.overlaps(c));"""
sh3T = tester("Shift", sh3_body, ASSERT_BOOL)
sh3_opts = [
    'Shift d = new Shift("d", new HourMin(8, 0), 60);\nassertEquals("a overlaps d", true, a.overlaps(d));',
    'Shift d = new Shift("d", new HourMin(12, 0), 60);\nassertEquals("a overlaps d", false, a.overlaps(d));',
    'Shift d = new Shift("d", new HourMin(9, 0), 60);\nassertEquals("a overlaps d", true, a.overlaps(d));',
    'Shift d = new Shift("d", new HourMin(14, 0), 60);\nassertEquals("c overlaps d", true, c.overlaps(d));',
]


def check_overlaps():
    fixed = sh3.replace("return other._start.before(_start) && _start.before(other.getEnd());",
                        "return _start.before(other.getEnd());")
    assert fixed != sh3
    return extra_test_check(lambda o: [hm3, sh3, tester("Shift", sh3_body + ("\n" + o if o else ""), ASSERT_BOOL)],
                            sh3_opts,
                            lambda o: [hm3, fixed, tester("Shift", sh3_body + "\n" + o, ASSERT_BOOL)])


Q.append(({
    "type": "multichoice",
    "topic": "בדיקה שחושפת באג",
    "text": he("בשיטה ~overlaps יש באג, אבל כל הבדיקות בתוכנית מדפיסות ~pass.\nאיזו בדיקה, אם תתווסף בסוף ~main, תדפיס ~Error?"),
    "code": [hm3, sh3, sh3T],
    "options": [{"type": "code", "text": o} for o in sh3_opts],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("כששתי המשמרות מתחילות באותה שעה, שני התנאים ב-~overlaps נותנים ~false. רק בדיקה עם שעת התחלה זהה חושפת את המקרה.")},
        {"type": "code", "text": "a.overlaps(d)                  // 08:00 and 08:00\n_start.before(other._start)    // false\nother._start.before(_start)    // false"},
    ],
}, {"kind": "custom", "fn": check_overlaps}))

# ---------------------------------------------------------------- 4 before checks the hour only (MC)
hm4 = hourmin(["before"], before_bug=True)
hm4_body = """HourMin t1 = new HourMin(9, 30);
HourMin t2 = new HourMin(11, 15);
assertEquals("t1 before t2", true, t1.before(t2));
assertEquals("t2 before t1", false, t2.before(t1));
assertEquals("t1 before t1", false, t1.before(t1));"""
hm4T = tester("HourMin", hm4_body, ASSERT_BOOL)
hm4_opts = [
    'assertEquals("x", true, new HourMin(10, 30).before(new HourMin(10, 45)));',
    'assertEquals("x", false, new HourMin(10, 45).before(new HourMin(10, 30)));',
    'assertEquals("x", true, new HourMin(8, 50).before(new HourMin(9, 10)));',
    'assertEquals("x", false, new HourMin(12, 0).before(new HourMin(11, 59)));',
]


def check_before():
    fixed = hourmin(["before"])
    return extra_test_check(lambda o: [hm4, tester("HourMin", hm4_body + ("\n" + o if o else ""), ASSERT_BOOL)],
                            hm4_opts,
                            lambda o: [fixed, tester("HourMin", hm4_body + "\n" + o, ASSERT_BOOL)])


Q.append(({
    "type": "multichoice",
    "topic": he("בדיקות שעוברות על מחלקה עם באג"),
    "text": he("בשיטה ~before יש באג, אבל כל הבדיקות בתוכנית מדפיסות ~pass.\nאיזו בדיקה, אם תתווסף בסוף ~main, תדפיס ~Error?"),
    "code": [hm4, hm4T],
    "options": [{"type": "code", "text": o} for o in hm4_opts],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("~before משווה רק שעות. רק כשהשעות שוות והדקה קטנה יותר, התשובה הנכונה ~true והמחלקה מחזירה ~false.")},
        {"type": "code", "text": "10:30 before 10:45      // expected true\n_hour < other._hour     // 10 < 10 is false"},
    ],
}, {"kind": "custom", "fn": check_before}))

# ---------------------------------------------------------------- 5 error in the test code (MC)
hm5 = hourmin(["getHour", "getMinute"], validated=True)
hm5_lines = [
    'HourMin t = new HourMin(0, 0);       // test #1',
    'assertEquals("test #1 hour", 0, t.getHour());',
    'assertEquals("test #1 minute", 0, t.getMinute());',
    't = new HourMin(23, 59);             // test #2',
    'assertEquals("test #2 hour", 23, t.getHour());',
    'assertEquals("test #2 minute", 23, t.getMinute());',
    't = new HourMin(25, 70);             // test #3',
    'assertEquals("test #3 hour", 0, t.getHour());',
    'assertEquals("test #3 minute", 0, t.getMinute());',
]
hm5T = tester("HourMin", "\n".join(hm5_lines))
hm5_opts = [hm5_lines[5], hm5_lines[7], hm5_lines[8], hm5_lines[4]]


def check_test_error():
    out = run_java([hm5, hm5T])
    errs = errors(out) if out else None
    fixed = run_java([hm5, tester("HourMin", "\n".join(hm5_lines).replace('minute", 23', 'minute", 59'))])
    ok = errs is not None and len(errs) == 1 and errs[0].startswith("test #2 minute") and not errors(fixed)
    return ok, "errors=%r\nfixed=%r" % (errs, fixed)


Q.append(({
    "type": "multichoice",
    "topic": "תקלה בתוכנית הבדיקות",
    "text": he("המחלקה ~HourMin תקינה, אבל בהרצת תוכנית הבדיקות שורה אחת מדפיסה ~Error.\nאיזו בדיקה שגויה?"),
    "code": [hm5, hm5T],
    "options": [{"type": "code", "text": o} for o in hm5_opts],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("ב-~new HourMin(23, 59)^ הדקה היא 59, והצפי 23 הוא טעות בתוכנית. ב-~new HourMin(25, 70)^ שני הערכים לא חוקיים, והצפי 0 נכון.")},
        {"type": "code", "text": "new HourMin(23, 59)    // minute 59\nnew HourMin(25, 70)    // hour 0, minute 0"},
    ],
}, {"kind": "custom", "fn": check_test_error}))

# ---------------------------------------------------------------- 6 assertEquals for HourMin (cloze)
sh6 =shift(["getStart", "getEnd"])
sh6T = """public class ShiftTester {
    public static void main(String [] args) {
        Shift s = new Shift("noon", new HourMin(10, 45), 90);
        assertEquals("shift end", new HourMin(12, 15), [[1]]);
    }

    public static void assertEquals(String msg, [[2]]) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println([[3]] ? " - pass" : " - Error");
    }
}"""
sh6_gaps = {1: ["s.getEnd()", "s.getStart()", "s.getEnd", "s"],
            2: ["HourMin exp, HourMin act", "Shift exp, Shift act", "int exp, int act", "String exp, String act"],
            3: ["exp.equals(act)", "exp == act", "!exp.equals(act)", "exp.toString() == act.toString()"]}
# getStart (distractor of blank 1) returns a copy, so HourMin needs a copy constructor
hm6 =hourmin(["copy", "getHour", "getMinute", "equals", "toString"])
Q.append(({
    "type": "cloze",
    "topic": he("העמסה של ~assertEquals לסוג מחלקה"),
    "text": "השלימו את תוכנית הבדיקות כך שתדפיס את הפלט:",
    "output": "shift end : exp=12:15, act=12:15 - pass",
    "frames": [hm6, sh6, sh6T],
    "gaps": sh6_gaps,
    "explanation": [
        {"type": "he", "text": he("הצפי והערך בפועל הם מסוג ~HourMin. משווים תוכן ב-~equals, וההדפסה מפעילה את ~toString. ~== משווה כתובות ונותן ~Error.")},
        {"type": "code", "text": "exp.equals(act)    // true: 12:15 and 12:15"},
    ],
}, {"kind": "brute", "frames": [hm6, sh6, sh6T], "gaps": sh6_gaps}))

# ---------------------------------------------------------------- 7 long trace (MC output)
hm7 = hourmin(["copy", "getHour", "getMinute", "setMinute"])
sh7 = shift(["getStart", "setStart", "getDuration", "setDuration", "getEnd"], validated=True)
sh7T = tester("Shift", """HourMin t = new HourMin(9, 0);
Shift s = new Shift("day", t, 700);
assertEquals("test #1 duration", 700, s.getDuration());
t.setMinute(30);
assertEquals("test #2 start minute", 30, s.getStart().getMinute());
s.setDuration(120);
assertEquals("test #3 end hour", 11, s.getEnd().getHour());
s.setStart(t);
assertEquals("test #4 end minute", 0, s.getEnd().getMinute());""")
L1 = ["test #1 duration : exp=700, act=480 - Error", "test #1 duration : exp=700, act=700 - pass"]
L2 = ["test #2 start minute : exp=30, act=0 - Error", "test #2 start minute : exp=30, act=30 - pass"]
L3 = "test #3 end hour : exp=11, act=11 - pass"
L4 = ["test #4 end minute : exp=0, act=30 - Error", "test #4 end minute : exp=0, act=0 - pass"]
Q.append(({
    "type": "multichoice",
    "topic": "מעקב אחרי תוכנית בדיקות",
    "text": "מה יהיה הפלט של תוכנית הבדיקות?",
    "code": [hm7, sh7, sh7T],
    "options": [
        {"type": "code", "text": "\n".join([L1[0], L2[0], L3, L4[0]])},
        {"type": "code", "text": "\n".join([L1[1], L2[0], L3, L4[0]])},
        {"type": "code", "text": "\n".join([L1[0], L2[1], L3, L4[0]])},
        {"type": "code", "text": "\n".join([L1[0], L2[0], L3, L4[1]])},
    ],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("700 מחוץ לטווח ומוחלף ב-480. הבנאי שמר עותק, ולכן שינוי ~t לא משפיע. אחרי ~setStart(t)^ ההתחלה 09:30 והסיום 11:30.")},
        {"type": "code", "text": "new Shift(\"day\", t, 700)    // 09:00, duration 480\nt.setMinute(30);             // the shift stays 09:00\ns.setStart(t);               // 09:30 + 120 -> 11:30"},
    ],
}, {"kind": "mc_output", "frames": [hm7, sh7, sh7T]}))

# ---------------------------------------------------------------- 8 expected values after a sequence (cloze, all pass)
hm8 = hourmin(["copy", "getHour", "getMinute", "setMinute"])
sh8 = shift(["getStart", "getDuration", "setDuration", "getEnd"], validated=True)
sh8T = tester("Shift", """HourMin t = new HourMin(14, 10);
Shift s = new Shift("late", t, 300);
t.setMinute(40);
s.setDuration(20);
assertEquals("start minute", [[1]], s.getStart().getMinute());
assertEquals("duration", [[2]], s.getDuration());
assertEquals("end hour", [[3]], s.getEnd().getHour());""")
sh8_gaps = {1: ["10", "40", "0", "14"], 2: ["300", "20", "480", "30"], 3: ["19", "14", "22", "20"]}
Q.append(({
    "type": "cloze",
    "topic": "ערכים צפויים אחרי רצף פעולות",
    "text": ALLPASS,
    "frames": [hm8, sh8, sh8T],
    "gaps": sh8_gaps,
    "explanation": [
        {"type": "he", "text": he("הבנאי שמר עותק של ~t, ולכן הדקה נשארת 10. המשך 20 קטן מ-~MIN_DURATION ולא נקבע. 14:10 ועוד 300 דקות הם 19:10.")},
        {"type": "code", "text": "t.setMinute(40);      // the shift stays 14:10\ns.setDuration(20);    // ignored, duration 300\ns.getEnd()            // 19:10"},
    ],
}, {"kind": "allpass", "frames": [hm8, sh8, sh8T], "gaps": sh8_gaps, "lines": 3}))

# ---------------------------------------------------------------- 9 getter aliasing test (gapselect)
hm9 = hourmin(["copy", "getHour", "getMinute", "setMinute"])
sh9 = shift(["getStart"])
sh9T = tester("Shift", """Shift s = new Shift("noon", new HourMin(12, 30), 60);
HourMin t = [[1]];
[[2]]
assertEquals("t minute", 50, t.getMinute());
assertEquals("getStart aliasing", 30, [[3]]);""")
sh9_gaps = {1: ["s.getStart()", "s._start", "s.getStart", "s"],
            2: ["t.setMinute(50);", "s.getStart().setMinute(50);", "t.setMinute(30);", "t.getMinute(50);"],
            3: ["s.getStart().getMinute()", "t.getMinute()", "s.getStart().getHour()", "s.getStart.getMinute()"]}
Q.append(({
    "type": "gapselect",
    "topic": he("בדיקת ~aliasing ב-~getter"),
    "text": he("השלימו את בדיקת ה-~aliasing של ~getStart כך שתדפיס את הפלט:"),
    "output": "t minute : exp=50, act=50 - pass\ngetStart aliasing : exp=30, act=30 - pass",
    "frames": [hm9, sh9, sh9T],
    "gaps": sh9_gaps,
    "explanation": [
        {"type": "he", "text": he("~t מקבל עותק של שעת ההתחלה. שינוי ~t משנה רק את העותק: הבדיקה הראשונה מראה שהוא השתנה, והשנייה שהמשמרת לא.")},
        {"type": "code", "text": "HourMin t = s.getStart();    // a copy\nt.setMinute(50);             // t is 12:50\ns.getStart().getMinute()     // 30"},
    ],
}, {"kind": "brute", "frames": [hm9, sh9, sh9T], "gaps": sh9_gaps}))

# ---------------------------------------------------------------- 10 where to test aliasing (MC, verbal)
hm10 = hourmin(["copy", "getHour", "getMinute"])
sh10 = shift(["getStart", "setStart", "getEnd"], int_ctor=True)
hm10_run = hourmin(["copy", "getHour", "getMinute", "setMinute"])
ALIAS_TESTS = """HourMin t = new HourMin(11, 45);
Shift s1 = new Shift("a", t, 60);
t.setMinute(20);
assertEquals("constructor", 45, s1.getStart().getMinute());
HourMin u = new HourMin(11, 45);
Shift s2 = new Shift("b", 8, 0, 60);
s2.setStart(u);
u.setMinute(20);
assertEquals("setStart", 45, s2.getStart().getMinute());
Shift s3 = new Shift("c", 8, 30, 60);
s3.getStart().setMinute(50);
assertEquals("getStart", 30, s3.getStart().getMinute());
Shift s4 = new Shift("d", 8, 30, 60);
s4.getEnd().setMinute(50);
assertEquals("getEnd", 30, s4.getEnd().getMinute());
Shift s5 = new Shift("e", 8, 30, 60);
assertEquals("int constructor", 30, s5.getStart().getMinute());"""


def check_where():
    variants = {
        "correct": shift(["getStart", "setStart", "getEnd"], int_ctor=True),
        "constructor": shift(["getStart", "setStart", "getEnd"], int_ctor=True, ctor="alias"),
        "setStart": shift(["getStart", "setStart", "getEnd"], int_ctor=True, setter="alias"),
        "getStart": shift(["getStart", "setStart", "getEnd"], int_ctor=True, getter="alias"),
    }
    T = tester("Shift", ALIAS_TESTS)
    res = {}
    for name, cls in variants.items():
        out = run_java([hm10_run, cls, T])
        res[name] = [e.split(" :")[0] for e in errors(out)] if out else None
    ok = (res["correct"] == [] and res["constructor"] == ["constructor"]
          and res["setStart"] == ["setStart"] and res["getStart"] == ["getStart"])
    return ok, "errors per variant=%r" % res


Q.append(({
    "type": "multichoice",
    "topic": he("איפה צריך בדיקות ~aliasing"),
    "text": he("באילו שיטות של ~Shift צריך לבדוק ~aliasing?"),
    "code": [hm10, sh10],
    "options": [
        {"type": "code", "text": "Shift(String name, HourMin start, int duration)\nsetStart(HourMin start)\ngetStart()"},
        {"type": "code", "text": "getStart()"},
        {"type": "code", "text": "Shift(String name, int hour, int minute, int duration)\nsetStart(HourMin start)\ngetStart()"},
        {"type": "code", "text": "Shift(String name, HourMin start, int duration)\ngetStart()\ngetEnd()"},
    ],
    "answer": 0,
    "explanation": [
        {"type": "he", "text": he("~aliasing אפשרי כשאובייקט עובר בין המשתמש לתכונה: פרמטר שנשמר או תכונה שמוחזרת. ~getEnd יוצרת אובייקט חדש, ובבנאי השני אין אובייקט מהמשתמש.")},
        {"type": "code", "text": "_start = new HourMin(start);    // constructor, setStart\nreturn new HourMin(_start);     // getStart"},
    ],
}, {"kind": "custom", "fn": check_where}))


# ================================================================ distractor lines (verified in Java)
S = {n: spec for n, (_, spec) in enumerate(Q, 1)}
note(Q, 2, "s.setStart(new HourMin(t));    // a copy hides the bug -> exp=45, act=45 - pass",
     with_gap(S[2], 1, "s.setStart(new HourMin(t));"), "setStart aliasing : exp=45, act=45 - pass")
note(Q, 3, "d starts 12:00                 // a ends 12:00, no overlap -> exp=false, act=false - pass",
     [hm3, sh3, tester("Shift", sh3_body + "\n" + sh3_opts[1], ASSERT_BOOL)],
     "a overlaps b : exp=true, act=true - pass\nb overlaps a : exp=true, act=true - pass\n"
     "a overlaps c : exp=false, act=false - pass\na overlaps d : exp=false, act=false - pass")
note(Q, 4, "10:45 before 10:30      // expected false, the bug also gives false -> pass",
     [hm4, tester("HourMin", hm4_body + "\n" + hm4_opts[1], ASSERT_BOOL)],
     "t1 before t2 : exp=true, act=true - pass\nt2 before t1 : exp=false, act=false - pass\n"
     "t1 before t1 : exp=false, act=false - pass\nx : exp=false, act=false - pass")
note(Q, 6, "exp == act         // two objects -> exp=12:15, act=12:15 - Error",
     with_gap(S[6], 3, "exp == act"), "shift end : exp=12:15, act=12:15 - Error")
note(Q, 8, "exp = 40              // the shift keeps a copy of t -> exp=40, act=10 - Error",
     with_gap(S[8], 1, "40"),
     "start minute : exp=40, act=10 - Error\nduration : exp=300, act=300 - pass\nend hour : exp=19, act=19 - pass")
note(Q, 9, "s.getStart().setMinute(50);  // changes another copy -> t minute act=30 - Error",
     with_gap(S[9], 2, "s.getStart().setMinute(50);"),
     "t minute : exp=50, act=30 - Error\ngetStart aliasing : exp=30, act=30 - pass")


if __name__ == "__main__":
    bad = run_all(Q, OUT, "03", he("בדיקות אוטומטיות — מחלקה מורכבת, איתור באגים ומעקב"))
    sys.exit(1 if bad else 0)
