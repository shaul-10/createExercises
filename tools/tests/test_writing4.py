"""
Regression test of tools/writing4 (unit 4 writing exercises). No browser, no API.

    python3 tools/tests/test_writing4.py

1. The sample chapter (tools/tests/writing4_sample) builds: every file is written, the
   skeletons are as expected, the story file is handed over.
2. Known broken cases must FAIL (a check that never fails proves nothing): a wrong
   solution, a skeleton that passes, a loop, a field without _, Hebrew in Java, Latin
   outside <code> in the question, a forbidden class name, a step that reads a field,
   an example index out of range, a chapter-forbidden word.
The broken cases are independent builds: they run five at a time in the background, and their
results are printed at the end. Everything else runs in order in the main thread.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "tools/tests/writing4_sample"
BUILD = ROOT / "tools/writing4/build.py"
os.environ.pop("JAVA_TOOL_OPTIONS", None)
os.environ["WRITING4_TEST_CACHE"] = tempfile.mkdtemp()      # build.run_java: the same files run once
fails = []
pool = ThreadPoolExecutor(5)
waiting = []                                      # (future of (code, out), report function)


def run(folder):
    r = subprocess.run([sys.executable, str(BUILD), str(folder / "writing")], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def copy():
    d = Path(tempfile.mkdtemp()) / "4.1"
    shutil.copytree(SAMPLE, d)
    return d


def expect(name, cond, detail=""):
    print(("PASS  " if cond else "FAIL  ") + name)
    if not cond:
        fails.append(name)
        if detail:
            print("      " + detail.replace("\n", "\n      "))


def later(d, change, report):
    """A broken case in the background: change the copy d, build it; report(code, out) at the end."""
    def job():
        change(d)
        return run(d)
    waiting.append((pool.submit(job), report))


# 1. the sample builds
d = copy()
code, out = run(d)
expect("sample chapter builds (ALL OK)", code == 0 and out.rstrip().endswith("ALL OK"), out)
b = d / "writing/build"
names = sorted(p.name for p in (b / "skeletons").iterdir())
expect("skeletons written", names == ["Kiln.java", "KilnUser.java", "Quill.java", "QuillUser.java",
                                       "Seat.java", "SeatUser.java"], str(names))
seat = (b / "skeletons/Seat.java").read_text("utf-8") if (b / "skeletons/Seat.java").exists() else ""
expect("level 1 skeleton: fields kept, bodies empty",
       "private int _row;" in seat and "_row = row;" not in seat and 'return "";' in seat, seat)
kiln = (b / "skeletons/Kiln.java").read_text("utf-8") if (b / "skeletons/Kiln.java").exists() else ""
expect("level 2 skeleton: no fields, constant kept, helper not given",
       "_model" not in kiln and "MAX_TEMP = 1300" in kiln and "mark()" not in kiln, kiln)
quill = (b / "skeletons/Quill.java").read_text("utf-8") if (b / "skeletons/Quill.java").exists() else ""
expect("level 3 skeleton: only the class", quill.split() == ["public", "class", "Quill", "{", "}"], quill)
expect("story handed over", (d / "stories/Seat.java").read_text("utf-8") ==
       (d / "writing/src/Seat/Seat.java").read_text("utf-8"))
page = next(b.glob("*_heb.html"), None)
html = page.read_text("utf-8") if page else ""
expect("page written, 3 cards, 6 embedded files",
       html.count('class="question-card"') == 3 and html.count('"n":') == 6)
expect("page: a string with \\\" is coloured as one string",
       '<span class="j-str">&quot;Quill [F] \\&quot;blue\\&quot;&quot;</span>' in html)
md = next(b.glob("*_solutions.md"), None)
expect("solutions file with real output", md is not None and "V PASS" in md.read_text("utf-8"))


# 2. broken cases
def broken(name, change, must_say):
    d = copy()

    def report(code, out):
        expect(f"broken: {name}", code != 0 and re.search(must_say, out) is not None, out)
        expect(f"broken: {name} — nothing written", not (d / "writing/build").exists())
    later(d, change, report)


def edit(path, a, b_):
    s = path.read_text("utf-8")
    assert a in s, (path, a)
    path.write_text(s.replace(a, b_, 1), "utf-8")


src = lambda d, c: d / f"writing/src/{c}/{c}.java"   # noqa: E731
ex = lambda d: d / "writing/exercises.py"              # noqa: E731

broken("wrong solution", lambda d: edit(src(d, "Seat"), '" seat "', '" place "'), r"the solution fails")
broken("skeleton passes", lambda d: edit(ex(d), "\"row 1 seat 3\"')", "\"row 1 seat 3\"'), ('\"ab\".length()', '2')"),
       r"skeleton passes a check that should fail")
expect("skeleton: a method returning its own class returns this",
       "public Kiln hotter(int degrees) {\n        // TODO: write your code here\n        return this;\n    }" in kiln, kiln)
import importlib  # noqa: E402
sys.path.insert(0, str(ROOT / "tools/writing4"))
jp = importlib.import_module("javaparse")
m_other = jp.members("public class A {\n    public B make() {\n        return new B();\n    }\n}\n")[2][0]
B_SRC = ("public class B {\n    private int _n;\n\n    public B(int n, String s, char c, boolean b, double x, short k) {\n"
         "        _n = n;\n    }\n\n    public B() {\n        _n = 1;\n    }\n}\n")
expect("skeleton: a method returning a given class returns its first constructor with default values",
       "return new B(0, \"\", ' ', false, 0.0, (short) 0);" in jp.empty_body(m_other, "A", {"B": B_SRC}),
       jp.empty_body(m_other, "A", {"B": B_SRC}))


def java_error(given):
    try:
        return "no error: " + jp.empty_body(m_other, "A", given)
    except jp.JavaError as x:
        return str(x)


for what, given, say in (
        ("not a given class", {}, "returns B, which is not a given class"),
        ("a constructor with an object parameter", {"B": B_SRC.replace("int n,", "A n,")}, "B(A, String, char, boolean, double, short) has a parameter of type A"),
        ("no public constructor", {"B": "public class B {\n    private int _n;\n}\n"}, "has no public constructor")):
    expect(f"skeleton: a clear error - {what}", say in java_error(given), java_error(given))
broken("this in a solution (forbidden)", lambda d: edit(src(d, "Kiln"), "_model = model;", "this._model = model;"),
       r"'this' is beyond the chapter")
broken("loop", lambda d: edit(src(d, "Seat"), "_row = row;", "_row = row;\n        while (false) { }"), r"a loop")
broken("field without _", lambda d: edit(src(d, "Quill"), "private char _nib;", "private char nib;"),
       r"must be private and start with _")
broken("Hebrew in Java", lambda d: edit(src(d, "Seat"), '"row "', '"שורה "'), r"Hebrew in a Java file")
broken("Latin outside <code> (a requirement)", lambda d: edit(ex(d), "בנאי שמקבל את מספר השורה", "Seat שמקבל את מספר השורה"),
       r"reqs_he 1: Latin text outside <code>")
broken("old text_he/jd", lambda d: edit(ex(d), 'represents_he="מושב באולם תיאטרון", represents_en="a seat in a theatre hall",',
                                        'text_he="<p>x</p>", jd="x",'),
       r"text_he and jd are no longer supported")
broken("represents_he with a final point", lambda d: edit(ex(d), 'represents_he="נוצת כתיבה"', 'represents_he="נוצת כתיבה."'),
       r"represents_he ends with a point")
broken("represents with the class name", lambda d: edit(ex(d), 'represents_en="a writing quill"', 'represents_en="a Quill"'),
       r"represents_en contains the class name")
broken("Hebrew in reqs_en", lambda d: edit(ex(d), '"The method toString, as in the example."', '"השיטה toString."'),
       r"Hebrew in reqs_en 2")
broken("requirement counts differ", lambda d: edit(ex(d), '"The method toString, as in the example."]', ']'),
       r"reqs_he has 2 requirements, reqs_en 1")
broken("no requirements", lambda d: edit(ex(d), 'reqs_he=["בנאי שמקבל צבע דיו וסוג חוד.",',
                                         'reqs_he=[], unused=["בנאי שמקבל צבע דיו וסוג חוד.",'),
       r"reqs_he must be a list of at least one requirement")
broken("forbidden class name", lambda d: (src(d, "Seat").parent.rename(d / "writing/src/Event"),
                                          edit(ex(d), 'cls="Seat", story="Seat"', 'cls="Event", story=None')),
       r"not allowed")
broken("step reads a field", lambda d: edit(ex(d), '("s1.toString()"', '("s1._row + \\"\\""'), r"uses a field")
broken("example out of range", lambda d: edit(ex(d), "examples=[0, 1],\n    ),\n    dict(\n        cls=\"Kiln\"",
                                              "examples=[0, 9],\n    ),\n    dict(\n        cls=\"Kiln\""),
       r"step indexes")
broken("static fields survive (no recheck of the first object)",
       lambda d: edit(ex(d), '''               ("s1 == s2", "false"),
               ("s1.toString()", '"row 5 seat 12"')],''', '''               ("s1 == s2", "false")],'''),
       r"Seat: every check passes when the fields are static")
# the examples alone, in order (unit4_shared: the question is understood from them)
broken("examples without the line that creates the object",
       lambda d: edit(ex(d), "examples=[0, 1],\n    ),\n    dict(\n        cls=\"Kiln\"",
                      "examples=[1],\n    ),\n    dict(\n        cls=\"Kiln\""),
       r"Seat: the example lines alone \(steps 1\) do not compile .*variable s1")
broken("examples without the line that changes the object",
       lambda d: edit(ex(d), '''               "Seat s2 = new Seat(1, 3)",
               ("s2.toString()", '"row 1 seat 3"'),
               ("s1 == s2", "false"),
               ("s1.toString()", '"row 5 seat 12"')],
        examples=[0, 1],''', '''               "s1 = new Seat(1, 3)",
               ("s1.toString()", '"row 1 seat 3"'),
               "Seat s2 = new Seat(5, 12)",
               ("s1.toString()", '"row 1 seat 3"')],
        examples=[0, 1, 3],'''),
       r"Seat: the example lines alone \(steps 0, 1, 3\): the solution fails: s1.toString\(\)")
broken("toString asked for and not in the examples",
       lambda d: edit(ex(d), "examples=[0, 1],\n    ),\n    dict(\n        cls=\"Kiln\"",
                      "examples=[0],\n    ),\n    dict(\n        cls=\"Kiln\""),
       r"Seat: the question asks for toString, and no example line shows it")
broken("a hyphen attached to an operator in the Hebrew text",
       lambda d: edit(ex(d), 'reqs_he=["בנאי שמקבל את מספר השורה ואת מספר המושב.",',
                      'reqs_he=["בנאי שמקבל את מספר השורה ואת מספר המושב (משווים ב-<code dir=\\"ltr\\">==</code>).",'),
       r"Seat reqs_he 1: a hyphen attached to an operator \('ב-=='\)")
sys.path.insert(0, str(ROOT / "tools/writing4"))
import build as build_mod  # noqa: E402
hy = {t: bool(build_mod.text_checks("t", t)) for t in (
    "השארית ב-%", 'ו-<code dir="ltr">&amp;&amp;</code>', 'ב-<code dir="ltr">&lt;=</code>',
    'ה- <code dir="ltr">%</code>', 'ב-<code dir="ltr">toString</code>', "ה-<code>5</code>")}
expect("text: a hyphen attached to an operator (and not to a word, a number or 'ה- %')",
       hy == {"השארית ב-%": True, 'ו-<code dir="ltr">&amp;&amp;</code>': True, 'ב-<code dir="ltr">&lt;=</code>': True,
              'ה- <code dir="ltr">%</code>': False, 'ב-<code dir="ltr">toString</code>': False, "ה-<code>5</code>": False}, hy)
broken("examples not in increasing order",
       lambda d: edit(ex(d), "examples=[0, 1],\n    ),\n    dict(\n        cls=\"Kiln\"",
                      "examples=[1, 0],\n    ),\n    dict(\n        cls=\"Kiln\""),
       r"Seat: examples must be in increasing order")
hy2 = {t: bool(build_mod.text_checks("t", t)) for t in (
    "ה-<strong>שיטה</strong> החדשה", "ה-<em>קבוע</em>", 'ה-<strong><code dir="ltr">%</code></strong>')}
expect("text: a hyphen before an HTML tag (strong, em) is not an operator",
       hy2 == {"ה-<strong>שיטה</strong> החדשה": False, "ה-<em>קבוע</em>": False,
               'ה-<strong><code dir="ltr">%</code></strong>': True}, hy2)
broken("chapter-forbidden word", lambda d: edit(src(d, "Seat"), "    public String toString() {",
                                                "    public int getRow() {\n        return _row;\n    }\n\n"
                                                "    public String toString() {"), r"beyond the chapter")

kiln_user = (b / "skeletons/KilnUser.java").read_text("utf-8") if (b / "skeletons/KilnUser.java").exists() else ""
expect("run file: the composed English text, the list right under the heading",
       " * The class Kiln represents a ceramics kiln.\n" in kiln_user
       and " * Complete the class according to the following requirements:\n * 1. Define the fields.\n" in kiln_user
       and " * 4. The method hotter, which returns a new kiln of the same model, hotter by the given\n *    degrees" in kiln_user,
       kiln_user)
quill_user = (b / "skeletons/QuillUser.java").read_text("utf-8") if (b / "skeletons/QuillUser.java").exists() else ""
expect("run file level 3: Write the class", "Write the class according to the following requirements:" in quill_user, quill_user)
expect("page: the composed Hebrew text, in order",
       re.search(r'<p>המחלקה <code dir="ltr">Quill</code> מייצגת נוצת כתיבה\.</p>\s*<p>לנוצה יש[^<]*</p>\s*'
                 r'<p>כתבו את המחלקה לפי הדרישות הבאות:</p>\s*<ol>\s*<li>בנאי שמקבל', html) is not None
       and "<p>השלימו את המחלקה לפי הדרישות הבאות:</p>" in html)
seat_user = (b / "skeletons/SeatUser.java").read_text("utf-8") if (b / "skeletons/SeatUser.java").exists() else ""
expect("run file: an operator expression in parentheses (s1 == s2)",
       '"s1 == s2 ==> false    Actual: " + (s1 == s2)' in seat_user and "((s1 == s2) == false" in seat_user, seat_user)
expect("page: the expression as written", "s1 == s2 ==&gt; false" in html or "s1 == s2 ==> false" in html)
expect("4.1 page: the first-stage sentence of a story", "מחלקה זו תמשיך איתנו גם בפרקים הבאים" in html)


# 3. a continuation question (4.2 sample: prev/Seat.java + new methods)
SAMPLE42 = ROOT / "tools/tests/writing4_sample_4.2"


def copy42():
    d = Path(tempfile.mkdtemp()) / "4.2"
    shutil.copytree(SAMPLE42, d)
    return d


d = copy42()
code, out = run(d)
expect("4.2 continuation builds", code == 0 and "(continuation of prev)" in out, out)
prev = (d / "writing/prev/Seat.java").read_text("utf-8")
skel = (d / "writing/build/skeletons/Seat.java").read_text("utf-8") if code == 0 else ""
prev_lines = prev.rstrip().split("\n")[:-1]          # without the closing brace
it = iter(skel.split("\n"))
expect("4.2 skeleton: prev kept line by line, in order", all(any(l == x for x in it) for l in prev_lines), skel)
expect("4.2 skeleton: new methods with empty bodies",
       "public int getRow() {\n        // TODO" in skel and "_row = row;\n        }" not in skel.split("setRow")[-1], skel)
story = (d / "stories/Seat.java").read_text("utf-8") if code == 0 else ""
expect("4.2 story handed over in the layout of the skeleton",
       story.split("public Seat(")[0] == skel.split("public Seat(")[0], story)
page42 = next((d / "writing/build").glob("*_heb.html"), None)
expect("4.2 page: the continuation sentence", page42 is not None and "זו מחלקת המשך" in page42.read_text("utf-8"))


ws = subprocess.run([sys.executable, str(ROOT / "tools/writing4/wrong_solutions.py"), str(d / "writing")],
                    capture_output=True, text=True)
expect("wrong_solutions.py on the 4.2 sample: a report, the known survivors",
       ws.returncode == 0 and "SURVIVED  Seat  line" in ws.stdout and re.search(r"\d+ wrong solutions: \d+ caught, 2 survived", ws.stdout),
       ws.stdout + ws.stderr)


sys.path.insert(0, str(ROOT / "tools/writing4"))
import wrong_solutions  # noqa: E402
eq_src = ('public class A {\n    String _n;\n    boolean same(A o) {\n'
          '        return _n.equals(o.getName()) && "x".equals(_n); // b.equals(c)\n    }\n}')
eq = [v.split("\n")[3].strip() for desc, v in wrong_solutions.variants(eq_src) if "equals -> ==" in desc]
expect("wrong_solutions: equals -> == (a call, a string literal; not in a comment)",
       eq == ['return (_n == o.getName()) && "x".equals(_n); // b.equals(c)',
              'return _n.equals(o.getName()) && ("x" == _n); // b.equals(c)'], eq)


expect("4.2 skeleton and story: new constants at the top, a blank line before the fields",
       skel.startswith("public class Seat {\n    public static final int MIN_ROW = 1;\n")
       and "    public static final int DEF_ROW = 1;\n\n    private int _row;\n    private int _number;\n\n" in skel
       and story.startswith("public class Seat {\n    public static final int MIN_ROW = 1;\n"), skel + story)
sys.path.insert(0, str(ROOT / "tools/writing4"))
import javaparse  # noqa: E402
P = """public class Box {
    public static final int MAX_W = 9;

    private int _w;

    public Box(int w) {
        _w = w;
    }
}
"""
S = """public class Box {
    public static final int MAX_W = 9;
    public static final int MIN_W = 1;

    private int _w;
    private int _h;

    public Box(int w) {
        _w = w;
    }

    public int area() {
        return _w * _h;
    }
}
"""
got = javaparse.continuation(P, S, 1, fill=True)[0]
expect("continuation: a new constant after the constants of prev, a new field after its fields", got == S, got)
P2 = "public class Box {\n    private int _w;\n\n    public Box(int w) {\n        _w = w;\n    }\n}\n"
S2 = ("public class Box {\n    public static final int MAX_W = 9;\n\n    private int _w;\n\n"
      "    public Box(int w) {\n        _w = w;\n    }\n}\n")
got2 = javaparse.continuation(P2, S2, 1, fill=True, changed=())[0]
expect("continuation: the first constant at the top with one blank line", got2 == S2, got2)


def broken42(name, change, must_say):
    later(copy42(), change, lambda code, out: expect(
        f"broken 4.2: {name}", code != 0 and re.search(must_say, out) is not None, out))


src42 = lambda d: d / "writing/src/Seat/Seat.java"    # noqa: E731
broken42("the solution changes the given part",
         lambda d: edit(src42(d), 'return "row " + _row', 'return "Row " + _row'), r"differs from prev")
broken42("prev missing", lambda d: (d / "writing/prev/Seat.java").unlink(), r"needs prev/Seat.java")


def use_steps(d, steps):
    f = d / "writing/exercises.py"
    t = f.read_text("utf-8")
    f.write_text(re.sub(r"steps=\[.*?\],\n        examples", "steps=[" + steps + "],\n        examples", t, flags=re.S), "utf-8")


def setter_only(d, steps):
    """The only new public method is a setter: it can be used only in a statement."""
    f = src42(d)
    t = f.read_text("utf-8")
    f.write_text(re.sub(r"\n    public int getRow\(\) \{.*?\n    \}\n", "", t, count=1, flags=re.S), "utf-8")
    use_steps(d, steps)


SETTER = ("'Seat s1 = new Seat(5, 12)', 's1.setRow(%s)', ('s1.toString()', '\"row %s seat 12\"'), "
          "'Seat s2 = new Seat(40, 3)', ('s2.toString()', '\"row 1 seat 3\"'), ('s1.toString()', '\"row %s seat 12\"')")
broken42("no step uses a new method",
         lambda d: use_steps(d, (SETTER % (7, 5, 5)).replace("'s1.setRow(7)'", "'Seat s3 = new Seat(1, 1)'")),
         r"no check uses a new method")
broken42("a new method is used only after the last check",
         lambda d: use_steps(d, (SETTER % (7, 5, 5)).replace("'s1.setRow(7)', ", "") + ", 's1.setRow(7)'"),
         r"no check uses a new method")
d = copy42()
later(d, lambda d: setter_only(d, SETTER % (7, 7, 7)), lambda code, out: expect(
    "4.2: the only new method is a setter, checked with toString after it: builds", code == 0, out))
broken42("the only new method is a setter, and no check needs it", lambda d: setter_only(d, SETTER % (40, 5, 5)),
         r"'setRow\(int\)' \(the student writes it\): no check fails when it is empty")
expect("4.2 skeleton: helpers=\"declare\" - the helper declared with TODO",
       "private boolean validRow(int row) {\n        // TODO: write your code here\n        return false;\n    }" in skel, skel)
expect("4.2 story: the helper with its code", "return row >= MIN_ROW && row <= MAX_ROW;" in story, story)
expect("4.2 skeleton: changed constructor = old body + TODO",
       "public Seat(int row, int number) {\n        // TODO: add the validity check\n        _row = row;" in skel, skel)
expect("4.2 story: the changed constructor with its new code", "_row = DEF_ROW;" in story, story)
ex42 = lambda d: d / "writing/exercises.py"    # noqa: E731
CH = 'changed={"Seat(int, int)": "add the validity check"},'
broken42("changed member not in prev",
         lambda d: edit(ex42(d), '"Seat(int, int)": "add', '"Seat(int)": "add'), r"not a member of prev")
broken42("changed member not changed",
         lambda d: edit(ex42(d), CH, 'changed={"Seat(int, int)": "x", "toString()": "y"},'),
         r"'toString\(\)' is the same")
broken42("changed without changed=", lambda d: edit(ex42(d), CH, ""),
         r"'public Seat\(int row, int number\)' differs from prev")
broken42("no check fails with the old code",
         lambda d: edit(ex42(d), '"Seat s2 = new Seat(40, 3)",\n               ("s2.getRow()", "1")',
                        '"Seat s2 = new Seat(4, 3)",\n               ("s2.getRow()", "4")'),
         r"no check fails with its old code")
broken42("forbidden_re", lambda d: edit(src42(d), "    public int getRow() {",
                                        "    public boolean before(Seat s) {\n        return true;\n    }\n\n"
                                        "    public int getRow() {"), r"forbidden_re")



# 4. JavaDoc (4.6 sample: a continuation that adds JavaDoc, and an independent exercise)
SAMPLE46 = ROOT / "tools/tests/writing4_sample_4.6"


def copy46():
    d = Path(tempfile.mkdtemp()) / "4.6"
    shutil.copytree(SAMPLE46, d)
    return d


d = copy46()
code, out = run(d)
expect("4.6 JavaDoc chapter builds", code == 0 and "javadoc -Xdoclint clean" in out, out)
sk = (d / "writing/build/skeletons/Seat.java").read_text("utf-8") if code == 0 else ""
TODO = "// TODO: write a JavaDoc comment"
expect("4.6 skeleton: TODO above the class, the constants, the constructor, getRow, setRow",
       sk.count(TODO) == 7 and sk.startswith(TODO + "\npublic class Seat {"), sk)
expect("4.6 skeleton: the JavaDoc that came with prev stays", "* @return the row and the seat number" in sk, sk)
expect("4.6 skeleton: no JavaDoc of the solution leaks", "@param" not in sk and "@author" not in sk, sk)
lamp = (d / "writing/build/skeletons/Lamp.java").read_text("utf-8") if code == 0 else ""
expect("4.6 independent: TODO lines, no JavaDoc", lamp.count(TODO) == 4 and "/**" not in lamp, lamp)
st = (d / "stories/Seat.java").read_text("utf-8") if code == 0 else ""
expect("4.6 story: the solution with its JavaDoc",
       st == (SAMPLE46 / "writing/src/Seat/Seat.java").read_text("utf-8"), st)


seat_user46 = (d / "writing/build/skeletons/SeatUser.java").read_text("utf-8") if code == 0 else ""
expect("4.6 run file: DocCheck for the members the student documents (not toString, given with prev)",
       'DocCheck.check("Seat", "class", "MIN_ROW", "MAX_ROW", "DEF_ROW", "Seat(int, int)", "getRow()", "setRow(int)");'
       in seat_user46, seat_user46)
expect("4.6: DocCheck.java with the skeletons and on the page",
       (d / "writing/build/skeletons/DocCheck.java").exists() and "DocCheck: 7 members" in out, out)


def doccheck(java, members):
    """Compile a class with DocCheck.java and run DocCheck on it: the printed lines."""
    t = Path(tempfile.mkdtemp())
    shutil.copy(ROOT / "tools/writing4/DocCheck.java", t)
    (t / "Box.java").write_text(java, "utf-8")
    args = ", ".join(f'"{m}"' for m in ["Box"] + members)
    (t / "Main.java").write_text("public class Main { public static void main(String[] a) { DocCheck.check(%s); } }" % args)
    env = dict(os.environ)
    env.pop("JAVA_TOOL_OPTIONS", None)
    subprocess.run(["javac", "-J-XX:TieredStopAtLevel=1", "-J-XX:+UseSerialGC", "DocCheck.java", "Box.java", "Main.java"], cwd=t, check=True, env=env)
    return subprocess.run(["java", "-XX:TieredStopAtLevel=1", "-XX:+UseSerialGC", "Main"], cwd=t, capture_output=True, text=True, env=env).stdout


BOX = """/**
 * A box.
 * @author Java course
 * @version 1
 */
public class Box {
    /** The widest box. */
    public static final int MAX_W = 9;
    private int _w;

    /**
     * Creates a box.
     * @param w the width
     */
    public Box(int w) {
        _w = w;
    }

    /**
     * Returns the area of a square of this width.
     * @return the area
     */
    public int area() {
        return _w * _w;
    }
}
"""
ALL = ["class", "MAX_W", "Box(int)", "area()"]
o = doccheck(BOX, ALL)
expect("DocCheck: a documented class - every line V PASS", o.count("V PASS") == 8 and "X FAIL" not in o, o)
o = doccheck(BOX.replace(" * @version 1\n", ""), ALL)
expect("DocCheck: a missing tag", "class Box : @version    X FAIL" in o and o.count("X FAIL") == 1, o)
o = doccheck(BOX.replace("@param w the width", "@param width the width"), ALL)
expect("DocCheck: a wrong parameter name", "Box(int w) : @param w    X FAIL" in o and o.count("X FAIL") == 1, o)
o = doccheck(BOX.replace("/** The widest box. */", "/** */"), ALL)
expect("DocCheck: an empty comment", "MAX_W : has a description    X FAIL" in o and o.count("X FAIL") == 1, o)
o = doccheck(BOX.replace("     * @return the area\n", "     * @return\n"), ALL)
expect("DocCheck: a tag without text", "area() : @return    X FAIL" in o, o)
o = doccheck(BOX, ["volume()"])
expect("DocCheck: a member that is not in the file", "volume() : not found in Box.java    X FAIL" in o, o)
t = Path(tempfile.mkdtemp())
shutil.copy(ROOT / "tools/writing4/DocCheck.java", t)
(t / "Main.java").write_text('public class Main { public static void main(String[] a) { DocCheck.check("Nothing", "class"); } }')
env = dict(os.environ)
env.pop("JAVA_TOOL_OPTIONS", None)
subprocess.run(["javac", "-J-XX:TieredStopAtLevel=1", "-J-XX:+UseSerialGC", "DocCheck.java", "Main.java"], cwd=t, check=True, env=env)
r = subprocess.run(["java", "-XX:TieredStopAtLevel=1", "-XX:+UseSerialGC", "Main"], cwd=t, capture_output=True, text=True, env=env)
page46 = next((d / "writing/build").glob("*_heb.html"), None)
expect("4.6 page: the sentence about checking the comments, with the run file",
       page46 is not None and 'הריצו את <code dir="ltr">LampUser</code>, שבודקת שיש הערה לכל רכיב'
       in page46.read_text("utf-8"))
# a class in a package, run from the project folder and from the classes folder (IntelliJ, Eclipse ...)
pk = Path(tempfile.mkdtemp())
(pk / "src/shop").mkdir(parents=True)
(pk / "src/shop/Box.java").write_text("package shop;\n" + BOX, "utf-8")
(pk / "src/shop/DocCheck.java").write_text("package shop;\n" + (ROOT / "tools/writing4/DocCheck.java").read_text("utf-8"), "utf-8")
(pk / "src/shop/Main.java").write_text('package shop;\npublic class Main { public static void main(String[] a) { '
                                       'DocCheck.check("Box", "class", "MAX_W", "Box(int)", "area()"); } }', "utf-8")
envp = dict(os.environ)
envp.pop("JAVA_TOOL_OPTIONS", None)
subprocess.run(["javac", "-J-XX:TieredStopAtLevel=1", "-J-XX:+UseSerialGC", "-d", "out"] + [f"src/shop/{n}.java" for n in ("Box", "DocCheck", "Main")],
               cwd=pk, check=True, env=envp)
for where in (pk, pk / "out"):
    o = subprocess.run(["java", "-XX:TieredStopAtLevel=1", "-XX:+UseSerialGC", "-cp", str(pk / "out"), "shop.Main"], cwd=where, capture_output=True, text=True, env=envp).stdout
    expect(f"DocCheck: a class in a package, run from {where.relative_to(pk) if where != pk else 'the project'}",
           o.count("V PASS") == 8, o)
o = doccheck(BOX.replace("    public int area() {", "    // TODO: write a JavaDoc comment\n\n    public int area() {"), ALL)
expect("DocCheck: the TODO line left between the comment and the declaration", "X FAIL" not in o and o.count("V PASS") == 8, o)
o = doccheck(BOX.replace("/** The widest box. */", "/**/"), ALL)
expect("DocCheck: /**/ - X FAIL, no exception", "MAX_W : has a description    X FAIL" in o and "Exception" not in o, o)
o = doccheck(BOX.replace("     * @return the area\n", "     * @return\n     *     the area\n"), ALL)
expect("DocCheck: the text of a tag on the next line", "area() : @return    V PASS" in o, o)
o = doccheck(BOX.replace("    /** The widest box. */\n    public static", "    /** The widest box. */ public static"), ALL)
expect("DocCheck: the comment on the line of the declaration", "MAX_W : has a description    V PASS" in o, o)
o = doccheck(BOX.replace("     * @return the area\n", "     * @return\n     * @see Box\n"), ALL)
expect("DocCheck: a tag followed by another tag has no text", "area() : @return    X FAIL" in o, o)
# two chapters open in one folder (VS Code), the classes outside it: no guessing
ws = Path(tempfile.mkdtemp())
for ch, w in (("ch5", BOX.replace("@param w the width", "@param x the width")), ("ch6", BOX)):
    (ws / ch).mkdir()
    (ws / ch / "Box.java").write_text(w, "utf-8")
cl = Path(tempfile.mkdtemp())
shutil.copy(ROOT / "tools/writing4/DocCheck.java", ws / "ch6")
(ws / "ch6/Main.java").write_text('public class Main { public static void main(String[] a) { DocCheck.check("Box", "class"); } }')
envw = dict(os.environ)
envw.pop("JAVA_TOOL_OPTIONS", None)
subprocess.run(["javac", "-J-XX:TieredStopAtLevel=1", "-J-XX:+UseSerialGC", "-d", str(cl), "ch6/Box.java", "ch6/DocCheck.java", "ch6/Main.java"], cwd=ws, check=True, env=envw)
o = subprocess.run(["java", "-XX:TieredStopAtLevel=1", "-XX:+UseSerialGC", "-cp", str(cl), "Main"], cwd=ws, capture_output=True, text=True, env=envw).stdout
expect("DocCheck: two files with the name - a clear message, nothing checked",
       "more than one Box.java" in o and "ch5" in o and "ch6" in o and "PASS" not in o and "FAIL" not in o, o)
(ws / "ch5/Box.java").unlink()
o = subprocess.run(["java", "-XX:TieredStopAtLevel=1", "-XX:+UseSerialGC", "-cp", str(cl), "Main"], cwd=ws, capture_output=True, text=True, env=envw).stdout
expect("DocCheck: a file in a subfolder - checked, with its path", "(the file checked: " in o and "ch6" in o
       and "class Box : has a description    V PASS" in o, o)
import time  # noqa: E402
t0 = time.time()
o = subprocess.run(["java", "-XX:TieredStopAtLevel=1", "-XX:+UseSerialGC", "-cp", str(cl), "Main"], cwd=ROOT, capture_output=True, text=True, env=envw).stdout
expect(f"DocCheck: not found from a big folder - short ({time.time() - t0:.1f}s)",
       time.time() - t0 < 10 and "Box.java was not found" in o, o)
expect("DocCheck: no source file - a clear message, no exception",
       r.returncode == 0 and "Nothing.java was not found" in r.stdout and not r.stderr.strip(), r.stdout + r.stderr)


def broken46(name, change, must_say):
    later(copy46(), change, lambda code, out: expect(
        f"broken 4.6: {name}", code != 0 and re.search(must_say, out) is not None, out))


# javadoc=[...]: only these members with TODO, the others with the solution's JavaDoc
dl = copy46()
edit(dl / "writing/exercises.py", 'cls="Seat", story="Seat", level=1, javadoc=True,',
     'cls="Seat", story="Seat", level=1, javadoc=["Seat( int,int )", "DEF_ROW", "getRow()"],')
code, out = run(dl)
skl = (dl / "writing/build/skeletons/Seat.java").read_text("utf-8") if code == 0 else ""
expect("javadoc=[...]: TODO only for the listed members",
       code == 0 and skl.count("// TODO: write a JavaDoc comment") == 3
       and "// TODO: write a JavaDoc comment\n    public static final int DEF_ROW" in skl
       and "/** The last row. */\n    public static final int MAX_ROW" in skl
       and skl.startswith("/**\n * A seat in a theatre hall") and "@param row the new row" in skl, out + skl)
usl = (dl / "writing/build/skeletons/SeatUser.java").read_text("utf-8") if code == 0 else ""
expect("javadoc=[...]: DocCheck only for the listed members",
       'DocCheck.check("Seat", "Seat(int, int)", "DEF_ROW", "getRow()");' in usl, usl)
expect("javadoc=[...]: the story with the full JavaDoc",
       code == 0 and (dl / "stories/Seat.java").read_text("utf-8")
       == (SAMPLE46 / "writing/src/Seat/Seat.java").read_text("utf-8"))
broken46("javadoc=[...] with a member that does not exist",
         lambda d: edit(d / "writing/exercises.py", 'level=1, javadoc=True,\n        title_he="מושב',
                        'level=1, javadoc=["getSeat()"],\n        title_he="מושב'), r"getSeat\(\) - not a documented member")
broken46("javadoc=[...] with a member whose JavaDoc came with prev",
         lambda d: edit(d / "writing/exercises.py", 'level=1, javadoc=True,\n        title_he="מושב',
                        'level=1, javadoc=["toString()"],\n        title_he="מושב'), r"toString\(\) - its JavaDoc came with prev")


# docpage=True: the documentation page of the solution in the question
dp = copy46()
edit(dp / "writing/exercises.py", 'cls="Lamp", level=1, javadoc=True,', 'cls="Lamp", level=1, javadoc=True, docpage=True, interface=False,')
code, out = run(dp)
pg = next((dp / "writing/build").glob("*_heb.html")).read_text("utf-8") if code == 0 else ""
expect("docpage: the documentation page in the question (LTR, every member)",
       code == 0 and pg.count('class="doc-page" dir="ltr"') == 1 and "Class Lamp" in pg
       and "<code>public static final int MAX_LEVEL</code>" in pg and "<code>level</code> - the brightness level" in pg
       and "Returns:" in pg and "Version:</b> 4.6" in pg, out)
broken46("docpage with a solution whose JavaDoc is not complete",
         lambda d: (edit(d / "writing/exercises.py", 'cls="Lamp", level=1, javadoc=True,', 'cls="Lamp", level=1, docpage=True,'),
                    edit(d / "writing/src/Lamp/Lamp.java", "     * @return the brightness level\n", "")),
         r"getLevel\(\)': no @return")


# code="given": the code is given, the student writes only the JavaDoc
cg = copy46()
edit(cg / "writing/exercises.py", 'cls="Lamp", level=1, javadoc=True,', 'cls="Lamp", level=2, javadoc=True, code="given",')
code, out = run(cg)
skg = (cg / "writing/build/skeletons/Lamp.java").read_text("utf-8") if code == 0 else ""
expect('code="given": the skeleton is the solution\'s code with TODO in place of the JavaDoc',
       code == 0 and skg.count("// TODO: write a JavaDoc comment") == 4 and "_level = level;" in skg
       and "private int _level;" in skg and "/**" not in skg
       and "skeleton = the solution's code with JavaDoc TODO lines (checks V PASS)" in out, out + skg)
pgg = next((cg / "writing/build").glob("*_heb.html")).read_text("utf-8") if code == 0 else ""
expect('code="given": the heading is "complete"', "השלימו את המחלקה" in pgg)
broken46('code="given" without javadoc',
         lambda d: edit(d / "writing/exercises.py", 'cls="Lamp", level=1, javadoc=True,', 'cls="Lamp", level=1, code="given",'),
         r'code="given" is for a class that is not a continuation, with javadoc')
broken46("a checked method that returns a value and changes a field",
         lambda d: edit(d / "writing/src/Lamp/Lamp.java", "        return _level;\n",
                        "        _level = _level + 0;\n        return _level;\n"),
         r"calls getLevel\(\), which returns a value and also changes a field")


# wrong_solutions on a javadoc exercise: DocCheck.java goes with the run file
w46 = copy46()
code, out = run(w46)
ws46 = subprocess.run([sys.executable, str(ROOT / "tools/writing4/wrong_solutions.py"), str(w46 / "writing")],
                      capture_output=True, text=True, env=env).stdout if code == 0 else ""
expect("wrong_solutions on the 4.6 sample (javadoc): the wrong solutions compile and are counted",
       "8 wrong solutions: 3 caught, 5 survived" in ws46 and "WARNING" not in ws46, ws46)
(w46 / "writing/build/solutions/DocCheck.java").unlink(missing_ok=True)
ws46 = subprocess.run([sys.executable, str(ROOT / "tools/writing4/wrong_solutions.py"), str(w46 / "writing")],
                      capture_output=True, text=True, env=env).stdout if code == 0 else ""
expect("wrong_solutions: a class whose wrong solutions never compile - a warning, not silence",
       "WARNING  Lamp  none of its 4 wrong solutions compiles" in ws46 and "WARNING  Seat" in ws46, ws46)


seat46 = lambda d: d / "writing/src/Seat/Seat.java"    # noqa: E731
lamp46 = lambda d: d / "writing/src/Lamp/Lamp.java"    # noqa: E731
broken46("a method without JavaDoc",
         lambda d: edit(seat46(d), "    /**\n     * Returns the row.\n     * @return the row\n     */\n", ""),
         r"'public int getRow\(\)': no JavaDoc comment")
broken46("no @param", lambda d: edit(lamp46(d), "     * @param level the brightness level\n", ""),
         r"no @param level")
broken46("@param with a wrong name (javadoc -Xdoclint)",
         lambda d: edit(lamp46(d), "@param level the", "@param lvl the"), r"no @param level[\s\S]*Xdoclint")
broken46("no @author", lambda d: edit(lamp46(d), " * @author Java course\n", ""), r"no @author")
broken46("the code of prev changed", lambda d: edit(seat46(d), "return _row;", "return _row + 0;"),
         r"differs from prev")
broken46("a JavaDoc of prev changed",
         lambda d: edit(seat46(d), "such as: row 5 seat 12", "for example row 5 seat 12"), r"differs from prev")


# ── translation to Arabic (translate_codeQ.py) and the Arabic page: a fake client, no API ──
sys.path[:0] = [str(ROOT / "tools/writing4"), str(ROOT / "tools/tests")]
import contextlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import ar_checks  # noqa: E402
import translate_codeQ  # noqa: E402
from fake_openai import FakeClient  # noqa: E402


def translate(d, *args):
    c = FakeClient()
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = translate_codeQ.main([str(d), *args], client=c)
    return rc, c, out.getvalue()


def ar_json(d):
    return json.loads((d / "writing/exercises_ar.json").read_text("utf-8"))


tr = copy()
(tr.parent / "writing_translation.json").write_text(json.dumps({"skip_terms": {"*": ["מספר"], "Kiln": ["טמפרטורה"]}}), "utf-8")
edit(ex(tr), "אבל לא יותר מהטמפרטורה המקסימלית.", "אבל לא יותר מהטמפרטורה המקסימלית (כמו שיטות האחזור).")
rc, c, out = translate(tr.parent, "--dry-run")
expect("translate --dry-run: the plan and a cost, no client", rc == 0 and not c.requests
       and "3 questions: 3 to translate" in out and "Estimate:" in out, out)
rc, c, out = translate(tr.parent)
data = ar_json(tr)["questions"] if rc == 0 else {}
expect("translate: one call per question, every question written with its fingerprint",
       rc == 0 and len(c.requests) == 3 and sorted(data) == ["Kiln", "Quill", "Seat"]
       and all(data[k]["hash"] for k in data), out)
prompts = [r["messages"][-1]["content"] for r in c.requests]
seat_p = next(p for p in prompts if "Seat" in p.split("Input:")[0])
kiln_p = next(p for p in prompts if "Kiln" in p.split("Input:")[0])
expect("translate: the full first sentence, code as marks only, the English for understanding",
       '"represents": "המחלקה ⟦C1⟧ מייצגת מושב באולם תיאטרון."' in seat_p and "<code" not in seat_p.split("Input:")[1]
       and "The class Seat represents a seat in a theatre hall." in seat_p, seat_p)
expect("translate: skip_terms are not sent (every question, and by class)",
       "\n- מספר (" not in seat_p and "\n- טמפרטורה (" not in kiln_p and "\n- בנאי (" in kiln_p, kiln_p)
expect("translate: a two-word term with ה in the second word (שיטות האחזור)", "\n- שיטות אחזור " in kiln_p, kiln_p)
expect("translate: the code put back in the Arabic",
       data.get("Seat", {}).get("reqs", ["", ""])[1].count('<code dir="ltr">') == 2
       and '<code dir="ltr">Seat</code>' in data.get("Seat", {}).get("represents", ""), str(data.get("Seat")))
code, out = run(tr)
arp = tr / "writing/build/sample_4.1_codeQ_ar.html"
expect("build: the Arabic page next to the Hebrew one", code == 0 and arp.is_file() and "arabic:    " in out, out)
arh = arp.read_text("utf-8") if arp.is_file() else ""
heh = (tr / "writing/build/sample_4.1_codeQ_heb.html").read_text("utf-8") if code == 0 else ""
files = lambda h: h.split('id="embedded-files" type="application/json">')[1].split("</script>")[0]  # noqa: E731
expect("Arabic page: lang ar, the fixed strings, the same embedded files as the Hebrew page",
       '<html lang="ar"' in arh and "أكملوا الفئة وفق المتطلبات التالية:" in arh and "الفئات والكائنات" in arh
       and "نزّلوا الملفات" in arh and arh and files(arh) == files(heh))
rc, c, out = translate(tr.parent)
expect("translate again: nothing to do, no call", rc == 0 and not c.requests and "0 to translate" in out, out)
# a manual correction stays; a changed question is translated again; the same Hebrew - the same Arabic
d0 = ar_json(tr)
d0["questions"]["Seat"]["title"] = "مقعد في القاعة"
d0["questions"]["Kiln"]["reqs"][2] = 'العملية <code dir="ltr">toString</code>.'
(tr / "writing/exercises_ar.json").write_text(json.dumps(d0, ensure_ascii=False), "utf-8")
edit(ex(tr), "'השיטה <code dir=\"ltr\">toString</code>, לפי הדוגמה.'", "'השיטה <code dir=\"ltr\">toString</code>.'")
rc, c, out = translate(tr.parent)
d1 = ar_json(tr)["questions"]
expect("translate after a change: only that question, a manual correction of another stays",
       rc == 0 and len(c.requests) == 1 and "Quill" in c.requests[0]["messages"][-1]["content"].split("Input:")[0]
       and d1["Seat"]["title"] == "مقعد في القاعة", out)
expect("translate: the same Hebrew string gets the same Arabic (the one already in the files)",
       d1["Quill"]["reqs"][1] == 'العملية <code dir="ltr">toString</code>.', str(d1["Quill"]))
# the Arabic page is not written with a problem; the Hebrew page is; an older Arabic page goes
edit(ex(tr), "בנאי שמקבל צבע דיו וסוג חוד.", "בנאי שמקבל צבע דיו וסוג של חוד.")
code, out = run(tr)
expect("build: Hebrew changed since the translation - the Hebrew page, no Arabic page (the older removed)",
       code == 0 and "Quill: the Hebrew changed since the translation" in out and not arp.exists()
       and (tr / "writing/build/sample_4.1_codeQ_heb.html").is_file(), out)
translate(tr.parent)
bad = ar_json(tr)
bad["questions"]["Seat"]["reqs"][1] = 'العملية <code dir="ltr">toString</code> שלום.'
(tr / "writing/exercises_ar.json").write_text(json.dumps(bad, ensure_ascii=False), "utf-8")
code, out = run(tr)
expect("build: an error in a translation - no Arabic page, the error with the question and the field",
       code == 0 and not arp.exists() and "Seat reqs 2: Hebrew letters left" in out
       and "the code differs from the Hebrew - missing ['<code dir=\"ltr\">row 5 seat 12</code>']" in out, out)
rc, c, out = translate(tr.parent, "--check")
expect("translate --check: the errors, no call", rc == 1 and not c.requests and "ERROR   4.1 Seat reqs 2" in out, out)

# the checks of a translation
he = {"title": "מושב", "represents": 'המחלקה <code dir="ltr">Seat</code> מייצגת מושב.', "desc": "בין 1 ל-30.",
      "reqs": ['השיטה <code dir="ltr">f</code> מחזירה <strong>תמיד</strong> 5.']}
ok = {"title": "مقعد", "represents": 'الفئة <code dir="ltr">Seat</code> تمثّل مقعدًا.', "desc": "بين 1 و 30.",
      "reqs": ['العملية <code dir="ltr">f</code> تعيد <strong>دائمًا</strong> 5.']}
expect("checks: a good translation has no error", ar_checks.check(he, ok, "Q") == [], ar_checks.check(he, ok, "Q"))
cases = {
    "Hebrew letters left": dict(ok, title="مقعد שלום"),
    "a code mark was not put back": dict(ok, title="مقعد ⟦C3⟧"),
    "the code differs from the Hebrew - extra/doubled": dict(ok, represents=ok["represents"] + ' <code dir="ltr">Seat</code>'),
    "numbers outside the code differ": dict(ok, desc="بين 1 و 31."),
    "Latin text outside <code>": dict(ok, desc="بين 1 و 30 Seat."),
    "invisible direction marks": dict(ok, desc="بين 1 و\u200f 30."),
    "a hyphen attached to an operator": dict(ok, reqs=['العملية <code dir="ltr">f</code> و-<code>%</code> <strong>دائمًا</strong> 5.']),
    "the Arabic question mark": dict(ok, title="مقعد؟"),
    "a different number of <strong>": dict(ok, reqs=['العملية <code dir="ltr">f</code> تعيد دائمًا 5.']),
    "requirements, the Hebrew has 1": dict(ok, reqs=ok["reqs"] * 2),
}
got = {k: any(k in x for x in ar_checks.check(he, v, "Q")) for k, v in cases.items()}
expect("checks: each error is found", all(got.values()), str(got))


# ── 4.7: given classes (given/), focused questions (start/), a correction ──
SAMPLE47 = ROOT / "tools/tests/writing4_sample_4.7"


def copy47(stories=True):
    d = Path(tempfile.mkdtemp()) / "4.7"
    shutil.copytree(SAMPLE47, d)
    if stories:                                  # the chapter before hands Seat over, unchanged
        (d.parent / "4.6/stories").mkdir(parents=True)
        shutil.copy(SAMPLE47 / "writing/given/Seat.java", d.parent / "4.6/stories/Seat.java")
    return d


def broken47(name, change, must_say):
    later(copy47(), change, lambda code, out: expect(
        f"broken 4.7: {name}", code != 0 and re.search(must_say, out) is not None, out))


d47 = copy47()
code, out = run(d47)
expect("4.7 sample: ALL OK (a given class, a focused question, a correction)", code == 0 and "ALL OK" in out, out)
b47 = d47 / "writing/build"
sk = lambda n: (b47 / "skeletons" / n).read_text("utf-8") if (b47 / "skeletons" / n).exists() else ""  # noqa: E731
expect("4.7: the given classes, unchanged, with the skeletons and the solutions",
       all(sk(g + ".java") == (SAMPLE47 / f"writing/given/{g}.java").read_text("utf-8")
           and (b47 / "solutions" / f"{g}.java").exists() for g in ("Seat", "Point")))
expect("4.7: a method returning a given class returns new Seat(0, 0) in the skeleton",
       "public Seat getSeat() {\n        // TODO: write your code here\n        return new Seat(0, 0);\n    }" in sk("Ticket.java")
       and "Ticket (story, first stage): level 2, 5 checks, solution V PASS, skeleton X FAIL, given: Seat" in out,
       sk("Ticket.java") + out)
expect("4.7 focused: the constructor to write, where it is in the solution; the rest as in start/",
       sk("Frame.java").startswith("public class Frame {\n    private Point _topLeft;\n    private Point _bottomRight;\n\n"
                                   "    public Frame(Point topLeft, Point bottomRight) {\n        // TODO: write your code here\n    }\n\n"
                                   "    public int width() {\n        return _bottomRight.getX() - _topLeft.getX();"), sk("Frame.java"))
expect("4.7 correction: the wrong code of start/ with the TODO note",
       "// TODO: this method returns the wrong point - correct it\n        return new Point((_start.getY()" in sk("Segment.java"),
       sk("Segment.java"))
segu = sk("SegmentUser.java")
expect("4.7 run file: the given class sentence and the heading 'Correct the class'",
       "The class Point is given (Point.java): use it, do not change it." in segu
       and "Correct the class according to the following requirements:" in segu, segu)
p47 = next(b47.glob("*_heb.html")).read_text("utf-8") if code == 0 else ""
expect("4.7 page: Point (in two questions) embedded once, a link in each",
       p47.count('"n": "Point.java"') == 1 and p47.count('download="Point.java"') == 2, str(p47.count('"n": "Point.java"')))
expect("4.7 page: the given frame - all the interface, or the members chosen (given_show)",
       'המחלקה <code dir="ltr">Point</code> נתונה, ואין לשנות אותה. הממשק שלה:' in p47
       and 'המחלקה <code dir="ltr">Seat</code> נתונה, ואין לשנות אותה. חלק מהממשק שלה:' in p47
       and "public int getNumber()" not in p47 and "תקנו את המחלקה לפי הדרישות הבאות:" in p47)
broken47("a given class missing", lambda d: (d / "writing/given/Point.java").unlink(), r"given: missing given/Point.java")
broken47("a story base class changed (not as handed over by 4.6)",
         lambda d: edit(d / "writing/given/Seat.java", "return _row;", "return _row + 0;"),
         r"given/Seat.java differs from .*4.6/stories/Seat.java")
broken47("given_show with a member that does not exist",
         lambda d: edit(ex(d), '"getRow()", "toString()"]', '"getRow()", "getSeat()"]'), r"given_show Seat: getSeat\(\) - not a public member")
broken47("a class in src/<Class>/ other than the exercise",
         lambda d: shutil.copy(d / "writing/given/Point.java", d / "writing/src/Frame/Point.java"),
         r"Point.java in src/Frame/ - a given class goes in given/")
broken47("focused: start/ differs from the solution in a member not to write or correct",
         lambda d: edit(d / "writing/src/Frame/start/Frame.java", "return _bottomRight.getY() - _topLeft.getY();",
                        "return _topLeft.getY() - _bottomRight.getY();"), r"Frame: .*differs from start/Frame.java")
broken47("focused: a member to write that no check needs",
         lambda d: edit(d / "writing/src/Frame/Frame.java", "    public int height() {",
                        "    public int area() {\n        return width() * height();\n    }\n\n    public int height() {"),
         r"'area\(\)' \(the student writes it\): no check fails when it is empty")
broken47("focused: no start file", lambda d: shutil.rmtree(d / "writing/src/Frame/start"),
         r"a focused question needs src/Frame/start/Frame.java")
ws47 = subprocess.run([sys.executable, str(ROOT / "tools/writing4/wrong_solutions.py"), str(d47 / "writing")],
                      capture_output=True, text=True).stdout if code == 0 else ""
expect("wrong_solutions 4.7: the given classes compiled, new X(a, b) swapped, focused: only what the student writes",
       "6 wrong solutions: 6 caught, 0 survived" in ws47 and "NOTE     Frame" in ws47, ws47)
wsrc = (b47 / "solutions/Segment.java").read_text("utf-8") if code == 0 else ""
wv = [desc for desc, _ in __import__("wrong_solutions").variants(wsrc)]
expect("wrong_solutions: the swap of two arguments of new Point(...)", any("new Point(" in x and "swapped" in x for x in wv), str(wv))
# names.py: a given class with the name of an exercise class of another chapter
nm = copy47(stories=False)
shutil.copytree(SAMPLE, nm.parent / "4.1")
edit(ex(nm), 'given=["Point"],\n        title_he="מסגרת"', 'given=["Point", "Kiln"],\n        title_he="מסגרת"')
nr = subprocess.run([sys.executable, str(ROOT / "tools/writing4/names.py"), str(nm.parent)], capture_output=True, text=True)
expect("names.py: a given class may repeat; not the name of an exercise class",
       nr.returncode == 1 and "Kiln: a given class (4.7) and an exercise class (4.1)" in nr.stdout
       and "Point:" not in nr.stdout, nr.stdout)
tk = b47 / "skeletons"
subprocess.run(["javac", "-J-XX:TieredStopAtLevel=1", "-J-XX:+UseSerialGC", "-d", str(d47 / "out"), "Ticket.java", "TicketUser.java", "Seat.java"], cwd=tk, check=True)
o = subprocess.run(["java", "-XX:TieredStopAtLevel=1", "-XX:+UseSerialGC", "-cp", str(d47 / "out"), "TicketUser"], capture_output=True, text=True)
expect("4.7: the skeleton runs to the end - every check printed, no exception",
       o.returncode == 0 and not o.stderr and o.stdout.count("V PASS") + o.stdout.count("X FAIL") == 5
       and "X FAIL" in o.stdout, o.stdout + o.stderr)
broken47("a method returns a given class whose first constructor gets an object",
         lambda d: (edit(d / "writing/given/Seat.java", "    public Seat(int row, int number) {",
                         "    public Seat(Seat other) {\n        _row = other._row;\n        _number = other._number;\n    }\n\n"
                         "    public Seat(int row, int number) {"),
                    shutil.copy(d / "writing/given/Seat.java", d.parent / "4.6/stories/Seat.java")),
         r"public Seat getSeat\(\): no default object of Seat .*Seat\(Seat\) has a parameter of type Seat")
# the Arabic page: the given class, the correction; a chapter whose fixed strings are missing
ar47 = copy47()
translate(ar47)
code, out = run(ar47)
arp = next((ar47 / "writing/build").glob("*_ar.html"), None)
arh = arp.read_text("utf-8") if arp else ""
expect("4.7 Arabic page: the given class, a part of its interface, the correction heading, the topic",
       code == 0 and 'الفئة <code dir="ltr">Point</code> معطاة، ولا يجوز تغييرها. واجهتها:' in arh
       and 'الفئة <code dir="ltr">Seat</code> معطاة، ولا يجوز تغييرها. جزء من واجهتها:' in arh
       and "صحّحوا الفئة وفق المتطلبات التالية:" in arh and "فئة مركّبة" in arh, out)
page_mod = importlib.import_module("page")
was = page_mod.STRINGS["ar"]
page_mod.STRINGS["ar"] = {**{k: v for k, v in was.items() if k != "given"}, "heading": {"complete": "x"}}
expect("Arabic page: a fixed string without Arabic is reported (the page is not written)",
       page_mod.missing_strings("ar", ["complete", "fix"], True) == ["given", "heading fix"]
       and page_mod.missing_strings("ar", ["complete"], False) == [], str(page_mod.missing_strings("ar", ["fix"], True)))
page_mod.STRINGS["ar"] = was


# ── 4.8: a continuation in two classes (base), a given class with a new member (given_new) ──
SAMPLE48 = ROOT / "tools/tests/writing4_sample_4.8"


def copy48():
    d = Path(tempfile.mkdtemp()) / "4.8"
    shutil.copytree(SAMPLE48, d)
    before = d.parent / "4.7/stories"
    before.mkdir(parents=True)
    shutil.copy(d / "handed_over/Money.java", before)
    for n in ("Seat", "Ticket", "Product"):
        shutil.copy(d / f"writing/prev/{n}.java", before)
    return d


def broken48(name, change, must_say):
    later(copy48(), change, lambda code, out: expect(
        f"broken 4.8: {name}", code != 0 and re.search(must_say, out) is not None, out))


seat48 = lambda d: d / "writing/src/Seat/Seat.java"    # noqa: E731
d48 = copy48()
code, out = run(d48)
expect("4.8 sample: ALL OK (two classes, aliasing steps, a given class with a new member)",
       code == 0 and "also in Seat: Seat(Seat)" in out and "ALL OK" in out, out)
b48 = d48 / "writing/build"
rd = lambda f: f.read_text("utf-8") if f.exists() else ""  # noqa: E731
CTOR_END = "        _row = row;\n        _number = number;\n    }\n"
COPY_DOC = ("\n    /**\n     * Constructs a copy of another seat.\n     * @param other the seat to copy\n     */\n"
            "    public Seat(Seat other) {\n")
prev48 = rd(d48 / "writing/prev/Seat.java")
expect("4.8 base skeleton: prev unchanged, the new constructor with its JavaDoc and an empty body",
       rd(b48 / "skeletons/Seat.java") == prev48.replace(CTOR_END, CTOR_END + COPY_DOC
                                                         + "        // TODO: write your code here\n    }\n", 1)
       and prev48.count(CTOR_END) == 1, rd(b48 / "skeletons/Seat.java"))
tu = rd(b48 / "skeletons/TicketUser.java")
expect("4.8 interface: the members of Ticket, then // Seat and the new member only",
       " *   public int getPrice()\n *   // Seat\n *   public Seat(Seat other)\n *\n * Examples:" in tu, tu)
p48 = next(b48.glob("*_heb.html"), None)
p48 = p48.read_text("utf-8") if p48 else ""
expect("4.8 page: Seat.java for download in the question of Ticket, no 'given' sentence for it",
       p48.count('download="Seat.java"') == 1 and p48.count('"n": "Seat.java"') == 1
       and 'המחלקה <code dir="ltr">Seat</code> נתונה' not in p48)
expect("4.8 stories: both classes of the question, and the given class with its new member",
       rd(d48 / "stories/Seat.java") == rd(seat48(d48)) and "getSeat" in rd(d48 / "stories/Ticket.java")
       and rd(d48 / "stories/Money.java") == rd(d48 / "writing/given/Money.java"), out)
md48 = next(b48.glob("*_solutions.md"), None)
expect("4.8 solutions file: the base class too", md48 is not None and "_number = other._number;" in md48.read_text("utf-8"))
ws48 = subprocess.run([sys.executable, str(ROOT / "tools/writing4/wrong_solutions.py"), str(d48 / "writing")],
                      capture_output=True, text=True)
expect("wrong_solutions 4.8: both classes, every one caught", "10 wrong solutions: 10 caught, 0 survived" in ws48.stdout,
       ws48.stdout + ws48.stderr)
v48 = [x.split(": ", 1)[1] for x, _ in wrong_solutions.variants(
    rd(seat48(d48)), wrong_solutions.same_members(str(d48 / "writing/prev/Seat.java"), rd(seat48(d48))))]
expect("wrong_solutions: a copy constructor - an assignment left out, or from the wrong field; not in the old part",
       v48 == ["copy constructor without _row = other._row;", "copy constructor: _row = other._row; -> _row = other._number;",
               "copy constructor without _number = other._number;",
               "copy constructor: _number = other._number; -> _number = other._row;"], str(v48))
GET = "public class A {\n    private Seat _s;\n    private int _n;\n\n    public Seat getS() {\n        return %s;\n    }\n}\n"
v48 = {x: any("-> return _s;" in y for y, _ in wrong_solutions.variants(GET % x)) for x in (
    "new Seat(_s)", "new Seat(_s.getRow(), _s.getNumber())", "new Seat(_s.getRow(), _n)", "new Seat(_s).getNext()")}
expect("wrong_solutions: a getter that returns the object itself (only when it returns a copy of one field)",
       list(v48.values()) == [True, True, False, False], str(v48))
nr = subprocess.run([sys.executable, str(ROOT / "tools/writing4/names.py"), str(d48.parent)], capture_output=True, text=True)
expect("names.py: the base class is a story name", nr.returncode == 0 and "3 stories" in nr.stdout, nr.stdout)
l3 = copy48()
edit(ex(l3), 'story="Ticket", level=1', 'story="Ticket", level=3')
code, out = run(l3)
expect("4.8 level 3: the getters not declared, the constructor of Seat declared",
       code == 0 and "getSeat" not in rd(l3 / "writing/build/skeletons/Ticket.java")
       and "public Seat(Seat other) {\n        // TODO" in rd(l3 / "writing/build/skeletons/Seat.java"), out)

broken48("prev of the base class is not the file handed over",
         lambda d: edit(d / "writing/prev/Seat.java", "return _row;", "return _row + 0;"),
         r"prev/Seat.java differs from .*4.7/stories/Seat.java")
broken48("the base solution changes the old part",
         lambda d: edit(seat48(d), "return _row;", "return _row + 0;"), r"base Seat: 'public int getRow\(\)' differs from prev")
broken48("the base solution adds nothing",
         lambda d: shutil.copy(d / "writing/prev/Seat.java", seat48(d)), r"base Seat: .* adds no public member")
broken48("no JavaDoc on the new constructor of a documented base class",
         lambda d: edit(seat48(d), "    /**\n     * Constructs a copy of another seat.\n     * @param other the seat to copy\n     */\n", ""),
         r"base Seat: .*Seat\(Seat")
broken48("no check needs the copy constructor",
         lambda d: edit(d / "writing/src/Ticket/Ticket.java", "return new Seat(_seat);",
                        "return new Seat(_seat.getRow(), _seat.getNumber());"),
         r"'Seat\(Seat\)' of Seat \(the student writes it\): no check fails when it is empty")
broken48("only a check that two default objects pass uses getSeat",
         lambda d: (edit(ex(d), '("s.toString()", \'"row 5 seat 12"\')', '("t1.toString()", \'"row 5 seat 12 price 80"\')'),
                    edit(ex(d), '("s.toString()", \'"row 9 seat 12"\')', '("s.getRow()", "9")')),
         r"'getSeat\(\)' \(the student writes it\): no check fails when it is empty")
broken48("the getter returns the object itself (aliasing)",
         lambda d: edit(d / "writing/src/Ticket/Ticket.java", "return new Seat(_seat);", "return _seat;"), r"the solution fails")
broken48("a forbidden word in the new part of the base class",
         lambda d: edit(seat48(d), "        _row = other._row;\n        _number = other._number;\n    }\n",
                        "        _row = other._row;\n        _number = other._number;\n        if (other.equals(other)) {\n"
                        "            _row = other._row;\n        }\n    }\n"), r"'equals' is beyond the chapter")
broken48("the base class is also given in another question",
         lambda d: (edit(ex(d), 'given=["Money"]', 'given=["Money", "Seat"]'),
                    shutil.copy(seat48(d), d / "writing/given/Seat.java"),
                    edit(ex(d), 'given_new={"Money": ["Money(Money)"]}',
                         'given_new={"Money": ["Money(Money)"], "Seat": ["Seat(Seat)"]}')),
         r"base: Seat is also given \(Product\)")
broken48("a base class in a focused question", lambda d: edit(ex(d), 'story="Ticket", level=1', "story=None, level=1"),
         r"base is only for a continuation question")
broken48("a new member of a given class that is not declared",
         lambda d: edit(ex(d), ', given_new={"Money": ["Money(Money)"]}', ""), r"given/Money.java differs from .*declared in given_new")
broken48("a given class changed in more than the declared member",
         lambda d: edit(d / "writing/given/Money.java", "return _shekels;", "return _shekels + 0;"),
         r"differs from .*4.7/stories/Money.java in more than the members of given_new \(Money\(Money\)\)")
broken48("given_new with a member that is not in the file",
         lambda d: edit(ex(d), '["Money(Money)"]', '["getAgorot()"]'), r"given_new: getAgorot\(\) is not in the file")
broken48("given_new with a member that was there before",
         lambda d: edit(ex(d), '["Money(Money)"]', '["Money(Money)", "getShekels()"]'), r"given_new: getShekels\(\) is already in")
MONEY_COPY = ("\n    public Money(Money other) {\n        _shekels = other._shekels;\n        _agorot = other._agorot;\n    }\n")
broken48("given_new: the new constructor after the methods",
         lambda d: (edit(d / "writing/given/Money.java", MONEY_COPY, ""),
                    edit(d / "writing/given/Money.java", 'return _shekels + " shekels " + _agorot;\n    }\n',
                         'return _shekels + " shekels " + _agorot;\n    }\n' + MONEY_COPY)),
         r"given_new: the constructor Money\(Money\) must come right after the last constructor")
broken48("given_new: the new constructor before the old one",
         lambda d: (edit(d / "writing/given/Money.java", MONEY_COPY, ""),
                    edit(d / "writing/given/Money.java", "    private int _agorot;\n", "    private int _agorot;\n" + MONEY_COPY)),
         r"given_new: the constructor Money\(Money\) must come right after the last constructor")
broken48("given_new without a file handed over",
         lambda d: (d.parent / "4.7/stories/Money.java").unlink(), r"given_new: no file handed over by an earlier chapter")

# a new constructor in a continuation: after the last constructor, also when that one is changed
PC = ("public class A {\n    private int _n;\n\n    public A(int n) {\n        _n = n;\n    }\n\n"
      "    public int get() {\n        return _n;\n    }\n}\n")
SC = PC.replace("_n = n;", "_n = n + 1;")[:-2] + (
    "\n    public void set(int n) {\n        _n = n;\n    }\n\n    public A(A other) {\n        _n = other._n;\n    }\n}\n")
ORDER = ["A(int)", "A(A)", "get()", "set(int)"]
got = [javaparse.continuation(PC, SC, lv, fill=fl, changed=["A(int)"]) for lv, fl in ((1, False), (1, True), (3, False))]
sigs = [[m.short_sig() for m in javaparse.members(g[0])[2] if m.is_block] for g in got]
expect("continuation: a new constructor after the last one, new methods at the end (skeleton, solution, level 3)",
       sigs == [ORDER, ORDER, ["A(int)", "get()"]] and not any(g[2] for g in got)
       and "    }\n\n    public A(A other) {\n        _n = other._n;\n    }\n\n    public int get()" in got[1][0], str(sigs) + got[1][0])
PN = "public class A {\n    private int _n;\n\n    public int get() {\n        return _n;\n    }\n}\n"
got = javaparse.continuation(PN, PN.replace("    public int get", "    public A() {\n        _n = 1;\n    }\n\n    public int get"),
                             1, fill=True)[0]
expect("continuation: the first constructor of the class, after the fields",
       got == PN.replace("    public int get", "    public A() {\n        _n = 1;\n    }\n\n    public int get"), got)

# a focused question: the last members of the class left out - no blank line before the last }
SOLF = "public class A {\n    private int _n;\n\n    public A() {\n        _n = 1;\n    }\n\n    public int get() {\n        return _n;\n    }\n}\n"
expect("focused level 3: no blank line before the closing brace",
       build_mod.in_solution_order(SOLF, "public class A {\n    private int _n;\n}\n")
       == "public class A {\n    private int _n;\n}\n", build_mod.in_solution_order(SOLF, "public class A {\n    private int _n;\n}\n"))


# ── 4.9: a second constructor, setters that keep a copy, a change with the same results ──
SAMPLE49 = ROOT / "tools/tests/writing4_sample_4.9"


def copy49():
    d = Path(tempfile.mkdtemp()) / "4.9"
    shutil.copytree(SAMPLE49, d)
    return d


def broken49(name, change, must_say):
    later(copy49(), change, lambda code, out: expect(
        f"broken 4.9: {name}", code != 0 and re.search(must_say, out) is not None, out))


tick49 = lambda d: d / "writing/src/Ticket/Ticket.java"    # noqa: E731
THIS = "this(seat.getRow(), seat.getNumber(), price);"
COPIES = "_seat = new Seat(seat);\n        _price = price;"
outs = {}
for lv in (1, 2, 3):
    for body in (THIS, COPIES):
        d = copy49()
        edit(ex(d), 'story="Ticket", level=1', f'story="Ticket", level={lv}')
        if body != THIS:
            edit(tick49(d), THIS, body)
        outs[lv, body] = (*run(d), d)
expect("4.9: a second constructor, with this(...) and with a copy, builds at every level",
       all(c == 0 and "ALL OK" in o for c, o, _ in outs.values()), "\n".join(o for c, o, _ in outs.values() if c))
d49 = outs[1, THIS][2]
sk49 = rd(d49 / "writing/build/skeletons/Ticket.java")
expect("4.9 skeleton: the first constructor with its old code and the note, the second one empty right after it",
       "        // TODO: check the price with validPrice\n        _seat = new Seat(row, number);\n        if (price >= MIN_PRICE) {" in sk49
       and "    }\n\n    public Ticket(Seat seat, int price) {\n        // TODO: write your code here\n    }\n\n    public Seat getSeat()" in sk49
       and "validPrice(int" not in sk49, sk49)
sk49 = rd(outs[3, THIS][2] / "writing/build/skeletons/Ticket.java")
expect("4.9 skeleton level 3: the second constructor is not declared, the first one has the note",
       "Ticket(Seat" not in sk49 and "// TODO: check the price with validPrice" in sk49, sk49)
sk49 = rd(d49 / "writing/build/skeletons/Frame.java")
expect("4.9 focused: the constructor to correct, with its wrong code",
       "// TODO: correct this code\n        _corner = corner;" in sk49, sk49)
ws49 = subprocess.run([sys.executable, str(ROOT / "tools/writing4/wrong_solutions.py"), str(d49 / "writing")],
                      capture_output=True, text=True)
expect("wrong_solutions 4.9: the known survivor only (getSeat, given with prev)",
       "9 wrong solutions: 8 caught, 1 survived" in ws49.stdout and "SURVIVED  Ticket  line 22: return new Seat(_seat);" in ws49.stdout,
       ws49.stdout + ws49.stderr)
KEEP = "public class A {\n    private Seat _s;\n\n    public void setS(Seat seat, Seat b, int n) {\n        _s = new Seat(%s);\n    }\n}\n"
v49 = {x: [y.split("_s = ")[-1] for y, _ in wrong_solutions.variants(KEEP % x) if "-> _s = " in y] for x in (
    "seat", "seat.getRow(), seat.getNumber()", "other._row, other._number", "other._s", "other._s.getRow(), other._s.getNumber()",
    "seat.getRow(), n", "seat.getRow(), b.getNumber()", "1, 1")}
expect("wrong_solutions: a setter or a constructor that keeps the object it gets",
       [v49[k] for k in list(v49)[:5]] == [["seat;"], ["seat;"], ["other;"], ["other._s;"], ["other._s;"]]
       and not any(v49[k] for k in list(v49)[5:]), str(v49))
v49 = [x for x, _ in wrong_solutions.variants(rd(tick49(d49))) if "this(" in x]
expect("wrong_solutions: two neighbouring arguments of this(...) swapped", len(v49) == 2
       and "this(... seat.getRow(), seat.getNumber() ...) swapped" in v49[0], str(v49))

broken49("the second constructor is not used in the steps",
         lambda d: edit(ex(d), '"Ticket t1 = new Ticket(s, 80)"', '"Ticket t1 = new Ticket(5, 12, 80)"'),
         r"'Ticket\(Seat, int\)' \(the student writes it\): no check fails when it is empty")
broken49("a setter that keeps the object it gets", lambda d: edit(tick49(d), "_seat = new Seat(seat);", "_seat = seat;"),
         r"the solution fails")
broken49("a change with the same results, not declared",
         lambda d: edit(ex(d), '        same_result=["Ticket(int, int, int)"],\n', ""),
         r"changed 'Ticket\(int, int, int\)': no check fails with its old code from prev .*same_result")
broken49("same_result, but the results are not the same",
         lambda d: (edit(d / "writing/prev/Ticket.java", "price >= MIN_PRICE", "price > 0")),
         r"same_result 'Ticket\(int, int, int\)': a check fails with its old code from prev")
broken49("same_result of a member that is not in changed",
         lambda d: edit(ex(d), 'same_result=["Ticket(int, int, int)"]', 'same_result=["getSeat()"]'),
         r"same_result: getSeat\(\) - not in changed")
broken49("the correction of a constructor: no check of the copy",
         lambda d: edit(ex(d), '               "c.setRow(8)",\n', '               "c.setRow(2)",\n'),
         r"changed 'Frame\(Seat, int\)': no check fails with its old code from start/Frame.java")

# ── 4.12: the student writes the test program (testprog.py) ──
SAMPLE412 = ROOT / "tools/tests/writing4_sample_4.12"
tst = lambda d, c, f, sub="": d / f"writing/src/{c}/{sub}{f}.java"  # noqa: E731


def copy412(only=None):
    """The sample, or only one of its questions (the broken cases: a shorter build)."""
    d = Path(tempfile.mkdtemp()) / "4.12"
    shutil.copytree(SAMPLE412, d)
    (d.parent / "4.11/stories").mkdir(parents=True)
    shutil.copy(SAMPLE412 / "writing/prev/Rental.java", d.parent / "4.11/stories/Rental.java")
    if only:
        with open(ex(d), "a", encoding="utf-8") as f:
            f.write(f'\nEX = [e for e in EX if e["cls"] == "{only}"]\n')
    return d


def broken412(name, only, change, must_say):
    d = copy412(only)
    later(d, change, lambda code, out: expect(
        f"broken 4.12: {name}", code != 0 and re.search(must_say, out) is not None
        and not (d / "writing/build").exists() and "Traceback" not in out, out))


d412 = copy412()
code, out = run(d412)
expect("4.12 sample: the five kinds of test programs build", code == 0 and "ALL OK" in out, out)
b412 = d412 / "writing/build"
sk412 = lambda n: rd(b412 / "skeletons" / f"{n}.java") if (b412 / "skeletons" / f"{n}.java").exists() else ""  # noqa: E731
names = sorted(p.name for p in (b412 / "skeletons").iterdir()) if code == 0 else []
expect("4.12: no run file User, a zip for every question but Duel",
       not any(n.endswith("User.java") for n in names)
       and [n for n in names if n.endswith(".zip")] == ["Kite_bug.zip", "Rental_bug.zip", "Tent_bug.zip", "Voucher_bug.zip"]
       and not list((b412 / "solutions").glob("*.zip")), str(names))
expect("4.12 start program from the solution: main and the methods assertEquals empty",
       "    public static void main(String [] args) {\n        // TODO: write a test for every row of the test table\n    }\n\n"
       "    public static void assertEquals(String msg, int exp, int act) {\n        // TODO: write your code here\n    }" in sk412("VoucherTester")
       and "new Voucher" not in sk412("VoucherTester"), sk412("VoucherTester"))
expect("4.12 start program: the tests written, assertEquals empty; a start file with an example; a wrong program",
       'assertEquals("test #11 getPlace aliasing"' in sk412("KiteTester") and "exp.equals(act)" not in sk412("KiteTester")
       and "// TODO: aliasing tests" in sk412("RentalTester") and 'exp == act ? " - pass"' in sk412("TentTester"))
expect("4.12 the comment above the program: the task, how to use the zip, the real output",
       "Extract Voucher_bug.zip and copy your VoucherTester.java" in sk412("VoucherTester")
       and "test #2 amount MIN_SHEKELS : exp=10.00, act=10.00 - pass" in sk412("VoucherTester")
       and "The class Duel is given (Duel.java), and it has a bug." in sk412("DuelTester")
       and "_bug.zip" not in sk412("DuelTester") and "Correct the test program TentTester" in sk412("TentTester"))
expect("4.12: the student gets Duel with the bug, the solution has it corrected",
       "return _mine;" in sk412("Duel") and "return _mine;" not in rd(b412 / "solutions/Duel.java"))
expect("4.12: no class is handed over", not (d412 / "stories").exists())
import zipfile  # noqa: E402
unz = Path(tempfile.mkdtemp())
if (b412 / "skeletons/Voucher_bug.zip").exists():
    with zipfile.ZipFile(b412 / "skeletons/Voucher_bug.zip") as z:
        z.extractall(unz)
files = sorted(str(p.relative_to(unz)) for p in unz.rglob("*") if p.is_file())
expect("4.12 zip: one folder, the class with the bug and its base classes, no test program",
       files == ["Voucher_bug/CalDate.java", "Voucher_bug/Money.java", "Voucher_bug/Voucher.java"], str(files))
if files:                                         # what the student does: copy the program there and run it
    shutil.copy(b412 / "solutions/VoucherTester.java", unz / "Voucher_bug")
    r = subprocess.run("javac *.java && java VoucherTester", shell=True, cwd=unz / "Voucher_bug", capture_output=True, text=True)
    expect("4.12 zip: the test program compiles in the folder and finds the bug",
           [x.split(" : ")[0] for x in r.stdout.split("\n") if x.endswith(" - Error")] == ["test #11 isValidOn expiry day"],
           r.stdout + r.stderr)
p412 = rd(next(b412.glob("*_heb.html"))) if code == 0 else ""
expect("4.12 page: the table (19 + 6 rows), the topics, the three headings, the zip not shown as code",
       p412.count("<tr><td>") == 25 and p412.count('class="test-table"') == 2 and "הבדיקות צריכות לכסות" in p412
       and all(x in p412 for x in ("כתבו את תוכנית", "השלימו את תוכנית", "תקנו את תוכנית"))
       and 'download="Voucher_bug.zip"' in p412 and "day.before(_expiry)" not in p412)
expect("4.12 page: a class with a bug, and how the student checks the program",
       'המחלקה <code dir="ltr">Duel</code> נתונה, ויש בה באג.' in p412 and p412.count('class="self-check"') == 5
       and p412.count("וחלצו אותו") == 4 and p412.count("לפני שמתקנים") == 1)
expect("4.12 page: check yourself says pass and Error without the hyphen of the output",
       p412.count('להסתיים ב-<code dir="ltr">pass</code>.') == 5 and p412.count('להסתיים ב-<code dir="ltr">Error</code>.') == 5)
expect("a page without 4.12 has nothing of it", "test-table" not in html and "self-check" not in html)
if code == 0:
    first_zip = (b412 / "skeletons/Voucher_bug.zip").read_bytes()
    run(d412)
    expect("4.12 zip: the same bytes in every build", (b412 / "skeletons/Voucher_bug.zip").read_bytes() == first_zip)
ws412 = subprocess.run([sys.executable, str(ROOT / "tools/writing4/wrong_solutions.py"), str(d412 / "writing")],
                       capture_output=True, text=True)
expect("wrong_solutions 4.12: the class under test is changed; Rental: only the members in tested",
       "40 wrong solutions: 35 caught, 5 survived" in ws412.stdout and "WARNING" not in ws412.stdout
       and "Rental" not in ws412.stdout, ws412.stdout + ws412.stderr)
nr = subprocess.run([sys.executable, str(ROOT / "tools/writing4/names.py"), str(d412.parent)], capture_output=True, text=True)
expect("names.py: <Class>Tester is a name of the exercise", nr.returncode == 0 and "5 exercises, 9 class names" in nr.stdout, nr.stdout)

# 4.12 in Arabic: the table and the topics, the fixed terms (the fake client)
expect("fingerprint: the table and the topics only in a question with tester",
       ar_checks.he_hash(dict(title_he="א", represents_he="ב", desc_he="", reqs_he=["ג"], table={"head": ["ד"], "rows": [["ה"]]},
                              topics_he=["ו"]), "A")
       == ar_checks.he_hash(dict(title_he="א", represents_he="ב", desc_he="", reqs_he=["ג"]), "A") == "7cb1417e4404c73c")
real = {p.parent.parent.name: p for p in (ROOT / "units/unit4").glob("4.*/writing/exercises_ar.json")
        if p.parent.parent.name in ("4.1", "4.2", "4.3", "4.4", "4.5", "4.6")}
if real:                                          # the translations that were paid for stay up to date
    out = translate(ROOT / "units/unit4", "--dry-run")[2]
    expect("translate --dry-run on unit 4: 4.1-4.6 are up to date (their fingerprints did not change)",
           all(f"  {ch}: 0 of 14" in out for ch in real), out)
(d412.parent / "writing_translation.json").write_text(json.dumps({"terms": {
    "*": {"הבנאי": "المُنشئ", "עותק": "نسخة", "מחיר": "ثمن", "ו-false אחרת": "وfalse خلاف ذلك", "aliasing": "aliasing", "קלף": "بطاقة"},
    "Duel": {"קלף": "ورقة لعب"}}}, ensure_ascii=False), "utf-8")
edit(ex(d412), "topics_he=[", 'topics_he=["בדיקת aliasing: מחזירה " + c("true") + ", ו-" + c("false") + " אחרת.", ')
rc, c, out = translate(d412, "--dry-run")
expect("translate --dry-run 4.12: the questions with tester are in the plan", rc == 0 and not c.requests
       and "5 questions: 5 to translate" in out, out)
rc, c, out = translate(d412)
data = ar_json(d412)["questions"] if (d412 / "writing/exercises_ar.json").exists() else {}
ps = {k: next((m for m in (r["messages"][-1]["content"] for r in c.requests) if f"The class {k} represents" in m), "")
      for k in ("Voucher", "Duel", "Kite")}
expect("translate 4.12: one call per question, no errors", rc == 0 and len(c.requests) == 5 and len(data) == 5, out)
sent = json.loads(ps["Voucher"].split("\nInput:\n")[1]) if ps["Voucher"] else {"table": {}}
expect("translate 4.12: only the cells with Hebrew are sent, code as marks",
       sent["table"].get("head 1") == "מה בודקים" and sent["table"].get("row 14 column 1") == "הסכום אחרי התשלום"
       and "row 14 column 2" not in sent["table"] and "row 14 column 3" not in sent["table"] and "row 1 column 2" not in sent["table"]
       and all(re.search("[א-ת]", v) and "<code" not in v for v in sent["table"].values()), str(sent["table"]))
t = data.get("Voucher", {}).get("table", {"head": [], "rows": []})
expect("translate 4.12: the table in the same structure, cells of code and empty cells as they were",
       len(t["head"]) == 3 and len(t["rows"]) == 19 and t["rows"][13][1:] == ["", '<code dir="ltr">29.70</code>']
       and re.search("[א-ת]", str(t)) is None and '<code dir="ltr">m.setShekels(5)</code>' in str(t["rows"]), str(t))
expect("translate 4.12: the topics; no table or topics where the Hebrew has none",
       len(data.get("Duel", {}).get("topics", [])) >= 3 and "table" not in data.get("Duel", {})
       and not {"table", "topics"} & set(data.get("Kite", {"table": 1})), str(data.get("Duel")))
expect("translate 4.12: aliasing without <code> stays, and the model is told so",
       "aliasing" in str(data.get("Duel", {}).get("topics")) and "except the word aliasing" in ps["Duel"]
       and "except the word" not in ps["Voucher"], ps["Duel"])
fixed = lambda p: p.split("FIXED TRANSLATIONS")[1].split("\nInput:")[0] if "FIXED TRANSLATIONS" in p else ""  # noqa: E731
expect("fixed terms: found after a prefix, the class before *, not where the word is not in the text",
       "\n- קלף -> ورقة لعب\n" in fixed(ps["Duel"]) + "\n" and "بطاقة" not in ps["Duel"] and "קלף" not in fixed(ps["Voucher"]), ps["Duel"])
expect("fixed terms: before the glossary (one Arabic for the word)",
       "- מחיר -> ثمن" in fixed(ps["Voucher"]) and "- מחיר (" not in ps["Voucher"], ps["Voucher"])
expect("fixed terms: Java inside a term is sent as its mark in the text",
       re.search(r"- ו-(⟦C\d+⟧) אחרת -> و\1 خلاف ذلك", fixed(ps["Duel"])) is not None and "- aliasing -> aliasing" in fixed(ps["Duel"]),
       fixed(ps["Duel"]))
expect("fixed terms: missing in the translation - a warning, not an error",
       "WARNING 4.12 Duel: the fixed term קלף -> ورقة لعب is not in the translation" in out and "0 errors" in out, out)
if data:
    w = translate_codeQ.term_warnings(importlib.import_module("core_link"), [],
                                      {"title": "קלף", "represents": "", "desc": "", "reqs": ["ו-<code>false</code> אחרת"]},
                                      {"title": "وَرَقة لعب", "represents": "", "desc": "", "reqs": ["و<code>false</code> خلاف ذلك"]},
                                      set(), {"קלף": "ورقة لعب", "ו-false אחרת": "وfalse خلاف ذلك"}, "Q")
    expect("fixed terms: found in the translation without vowel marks and tags", w == [], str(w))
code, out = run(d412)
a412 = rd(next(b412.glob("*_ar.html"))) if code == 0 and list(b412.glob("*_ar.html")) else ""
h412 = rd(next(b412.glob("*_heb.html"))) if code == 0 else ""
expect("4.12 Arabic page: written, no Hebrew letter left in it", a412 and re.search("[א-ת]", a412.split("<body")[-1].split("<script")[0]) is None,
       out + str(re.findall(".{30}[א-ת]+.{30}", a412.split("<body")[-1].split("<script")[0])[:3]))
expect("4.12 Arabic page: the table, the topics, the headings, the zip, the same files as the Hebrew page",
       a412.count("<tr><td>") == 25 and a412.count("جدول الفحوصات:") == 2 and "يجب أن تغطّي الفحوصات المواضيع التالية:" in a412
       and all(x in a412 for x in ('اكتبوا برنامج الفحوصات <code dir="ltr">VoucherTester</code> وفق', "أكملوا برنامج", "صحّحوا برنامج"))
       and "وفيها خطأ برمجي" in a412 and a412.count("وفكّوا ضغطه") == 4 and a412.count('class="self-check"') == 5
       and all(emb(a412) == emb(h412) and emb(a412) for emb in [lambda h: h.split('id="embedded-files"')[1].split("</script>")[0]]))
bad_cases = {                                      # (question, change) -> the error, with the place
    "Voucher table row 14 column 1: Hebrew letters left": lambda q: q["Voucher"]["table"]["rows"][13].__setitem__(0, "سعر שלום"),
    "Voucher table row 14 column 3: '29.70' - a cell with only code": lambda q: q["Voucher"]["table"]["rows"][13].__setitem__(2, "29.70"),
    "Voucher table row 14 column 2: 'x' - a cell with only code": lambda q: q["Voucher"]["table"]["rows"][13].__setitem__(1, "x"),
    "Voucher table row 3 column 2: the code differs": lambda q: q["Voucher"]["table"]["rows"][2].__setitem__(1, "مبلغ"),
    "Voucher table row 5: 2 cells, the Hebrew has 3": lambda q: q["Voucher"]["table"]["rows"][4].pop(),
    "Voucher table: 18 rows, the Hebrew has 19": lambda q: q["Voucher"]["table"]["rows"].pop(),
    "Duel topics 2: Latin text outside <code>: ['copy']": lambda q: q["Duel"]["topics"].__setitem__(1, "copy"),
    "Duel: 1 topics, the Hebrew has": lambda q: q["Duel"].__setitem__("topics", ["س"]),
    "Voucher: missing fields table": lambda q: q["Voucher"].pop("table"),
}
got = {}
if data:
    hes = {e["cls"]: ar_checks.hebrew(e, e["cls"]) for e in translate_codeQ.build.load(str(d412 / "writing"))[1]}
    for want, change in bad_cases.items():
        q = json.loads(json.dumps(data))
        change(q)
        errs = [x for k in hes for x in ar_checks.check(hes[k], q[k], k)]
        got[want] = len(errs) == 1 and want in errs[0] or errs
expect("checks of a table and topics: each error with its row and column", got and all(v is True for v in got.values()), str(got))
testprog_mod = importlib.import_module("testprog")
L = ["test #1 a : exp=80, act=80 - pass"]
expect("the expected value in the last column of the Arabic table, also after an attached letter",
       testprog_mod.table_errors({"rows": [["س", "القيمة و80"]]}, L) == []
       and "table row 1" in str(testprog_mod.table_errors({"rows": [["80", "القيمة 180"]]}, L)))

broken412("the solution fails on the correct class", "Kite", lambda d: edit(tst(d, "Kite", "KiteTester"), '"green"', '"red"'),
          r"the solution fails on the correct class: test #2")
broken412("another output format", "Kite", lambda d: edit(tst(d, "Kite", "KiteTester"), '" : exp="', '": exp="'),
          r"not 'msg : exp=")
broken412("a bug that no test finds", "Kite", lambda d: edit(ex(d), 'old="_height > other._height", new="_height >= other._height"',
                                                             'old="_height = DEF_HEIGHT", new="_height = 50"'),
          r"bug 'isHigherThan with >=': the solution prints no Error line")
broken412("the old text of a bug appears twice", "Voucher",
          lambda d: edit(ex(d), 'member="setExpiry(CalDate)", old', "old"), r"appears 2 times in the class .*member=")
broken412("the old text of a bug does not appear", "Kite", lambda d: edit(ex(d), "&& height <= MAX", "&& height < MAX"),
          r"appears 0 times in setHeight\(int\)")
broken412("a bug found by another test", "Rental", lambda d: edit(ex(d), 'caught_by="test #3"', 'caught_by="test #5"'),
          r"must be caught by 'test #5', but the Error lines are: test #3")
broken412("caught_by: test #1 is not test #10", "Duel", lambda d: edit(ex(d), 'caught_by="test #10"', 'caught_by="test #1"'),
          r"must be caught by 'test #1', but")
d = copy412("Rental")
later(d, lambda d: edit(ex(d), 'caught_by="test #3"', 'caught_by=" test #3 "'), lambda code, out: expect(
    "4.12: spaces around caught_by do not matter", code == 0, out))
broken412("a bug that does not compile", "Tent", lambda d: edit(ex(d), "new Tent(x, _place.getY(), _beds)", "new Tent(x)"),
          r"bug 'moveTo keeps y' does not compile")
broken412("no bug that shows assertEquals of boolean always printing pass", "Kite",
          lambda d: edit(ex(d), 'old="_height > other._height", new="_height >= other._height"',
                         'old="_color + ", new="_color + _color + "'),
          r"assertEquals\(String, boolean, boolean\) that always prints pass: prints the same")
broken412("strings compared with == in the solution", "Kite",
          lambda d: edit(tst(d, "Kite", "KiteTester"), "exp.equals(act)", "exp == act"), r"the solution fails on the correct class")
broken412("a table with a row missing", "Rental",
          lambda d: edit(ex(d), '                  [c("getReturnDate"), "", c("06/04/2027")]]', "                  ]"),
          r"table: 5 rows, and the solution prints 6 lines")
broken412("a wrong expected value in the table", "Rental", lambda d: edit(ex(d), "החודש נשאר 3", "החודש נשאר 33"),
          r"table row 3: the expected value '3'")
broken412("Latin text outside code in the table", "Rental", lambda d: edit(ex(d), "החודש נשאר 3", "month נשאר 3"),
          r"table row 3: Latin text outside")
broken412("neither a table nor topics", "Duel", lambda d: edit(ex(d), "topics_he=", "unused="), r"table .* or topics_he .* is missing")
broken412("a start program that looks finished", "Rental",
          lambda d: (shutil.copy(tst(d, "Rental", "RentalTester"), tst(d, "Rental", "RentalTester", "start/")),
                     edit(tst(d, "Rental", "RentalTester", "start/"), "d.setDay(20);", "d.setDay(21);"),
                     edit(tst(d, "Rental", "RentalTester", "start/"), "/**\n * Automated", "/*\n * Automated"),
                     tst(d, "Rental", "RentalTester", "start/").write_text(
                         "public class" + rd(tst(d, "Rental", "RentalTester", "start/")).split("public class", 1)[1], "utf-8")),
          r"the start program already looks finished")
broken412("the start program with a comment above the class", "Tent",
          lambda d: edit(tst(d, "Tent", "TentTester", "start/"), "public class", "/** Four mistakes. */\npublic class"),
          r"start/TentTester.java: a comment above the class")
broken412("the start program changes what the student does not write", "Tent",
          lambda d: edit(tst(d, "Tent", "TentTester", "start/"), 'println(exp == act ? " - pass" : " - Error");',
                         'println(exp <= act ? " - pass" : " - Error");'),
          r"assertEquals\(String, int, int\) differs from the solution, and it is not in writes")
broken412("fix without the wrong program", "Tent", lambda d: shutil.rmtree(d / "writing/src/Tent/start"),
          r"missing src/Tent/start/TentTester.java")
broken412("the given class with a second difference", "Duel",
          lambda d: edit(tst(d, "Duel", "Duel", "start/"), "return new Duel(_theirs, _mine);", "return new Duel(_mine, _theirs);"),
          r"start/Duel.java differs from the correct class in more than changed")
broken412("a comment tells where the bug is", "Duel",
          lambda d: edit(tst(d, "Duel", "Duel", "start/"), "return _mine;", "return _mine; // no copy"),
          r"its comments differ from the correct class")
broken412("a comment in the class with the bug that the student downloads", "Kite",
          lambda d: edit(ex(d), 'old=" && height <= MAX_HEIGHT", new=""', 'old=" && height <= MAX_HEIGHT", new=" /* no limit */"'),
          r"student_bug .*it changes a comment")
broken412("student_bug is not in bugs", "Kite", lambda d: edit(ex(d), 'student_bug="setHeight without the upper limit"',
                                                             'student_bug="no such bug"'), r"student_bug: 'no such bug' is not a name in bugs")
broken412("the story class is not the one handed over", "Rental",
          lambda d: edit(d / "writing/prev/Rental.java", "public class Rental {", "public class Rental {\n"),
          r"prev/Rental.java differs from .*4.11/stories/Rental.java")
broken412("shown counts the lines from 1", "Kite", lambda d: edit(ex(d), "shown=[1, 2, 5]", "shown=[0, 1]"),
          r"shown must be line numbers of the output, 1 to 11")
broken412("steps in a question with tester", "Kite", lambda d: edit(ex(d), "shown=[1, 2, 5]", 'steps=["int x = 1"]'),
          r"steps: not in a question with tester")

# the broken cases, in the order of the file
for future, report in waiting:
    report(*future.result())

print(f"\n{'ALL WRITING4 CHECKS PASSED' if not fails else f'{len(fails)} FAILED'}")
sys.exit(1 if fails else 0)
