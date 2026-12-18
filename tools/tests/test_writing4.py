"""
Regression test of tools/writing4 (unit 4 writing exercises). No browser, no API.

    python3 tools/tests/test_writing4.py

1. The sample chapter (tools/tests/writing4_sample) builds: every file is written, the
   skeletons are as expected, the story file is handed over.
2. Known broken cases must FAIL (a check that never fails proves nothing): a wrong
   solution, a skeleton that passes, a loop, a field without _, Hebrew in Java, Latin
   outside <code> in the question, a forbidden class name, a step that reads a field,
   an example index out of range, a chapter-forbidden word.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "tools/tests/writing4_sample"
BUILD = ROOT / "tools/writing4/build.py"
os.environ.pop("JAVA_TOOL_OPTIONS", None)
fails = []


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
    change(d)
    code, out = run(d)
    ok = code != 0 and re.search(must_say, out) is not None
    expect(f"broken: {name}", ok, out)
    expect(f"broken: {name} — nothing written", not (d / "writing/build").exists())


def edit(path, a, b_):
    s = path.read_text("utf-8")
    assert a in s, (path, a)
    path.write_text(s.replace(a, b_, 1), "utf-8")


src = lambda d, c: d / f"writing/src/{c}/{c}.java"   # noqa: E731
ex = lambda d: d / "writing/exercises.py"              # noqa: E731

broken("wrong solution", lambda d: edit(src(d, "Seat"), '" seat "', '" place "'), r"the solution fails")
broken("skeleton passes", lambda d: edit(ex(d), "\"row 1 seat 3\"')", "\"row 1 seat 3\"'), ('\"ab\".length()', '2')"),
       r"skeleton passes a check that should fail")
broken("loop", lambda d: edit(src(d, "Seat"), "_row = row;", "_row = row;\n        while (false) { }"), r"a loop")
broken("field without _", lambda d: edit(src(d, "Quill"), "private char _nib;", "private char nib;"),
       r"must be private and start with _")
broken("Hebrew in Java", lambda d: edit(src(d, "Seat"), '"row "', '"שורה "'), r"Hebrew in a Java file")
broken("Latin outside <code>", lambda d: edit(ex(d), "מושב באולם מזוהה", "Seat באולם מזוהה"),
       r"Latin text outside <code>")
broken("forbidden class name", lambda d: (src(d, "Seat").parent.rename(d / "writing/src/Event"),
                                          edit(ex(d), 'cls="Seat", story="Seat"', 'cls="Event", story=None')),
       r"not allowed")
broken("step reads a field", lambda d: edit(ex(d), '("s1.toString()"', '("s1._row + \\"\\""'), r"uses a field")
broken("example out of range", lambda d: edit(ex(d), "examples=[0, 1],\n    ),\n    dict(\n        cls=\"Kiln\"",
                                              "examples=[0, 9],\n    ),\n    dict(\n        cls=\"Kiln\""),
       r"step indexes")
broken("chapter-forbidden word", lambda d: edit(src(d, "Seat"), "    public String toString() {",
                                                "    public int getRow() {\n        return _row;\n    }\n\n"
                                                "    public String toString() {"), r"beyond the chapter")

print(f"\n{'ALL WRITING4 CHECKS PASSED' if not fails else f'{len(fails)} FAILED'}")
sys.exit(1 if fails else 0)
