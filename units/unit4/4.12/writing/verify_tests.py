"""Verify the 4.12 test-program exercises in Java, until the writing tool supports them.
Run: python3 verify_tests.py [Class ...]     (unset JAVA_TOOL_OPTIONS first)

For every exercise in SPEC:
1. The reference <Class>Tester on the correct class: every line is "msg : exp=..., act=... - pass".
2. The starting tester (start/<Class>Tester.java) compiles; its output is not a finished solution
   (no output, an Error line, or fewer lines than the reference).
3. Every buggy variant of the class: the reference tester prints at least one " - Error" line
   (and, when given, the Error is in the named test).
4. bug/<Class>.java (the file the student downloads) is written from the variant "student_bug".
   For Duel the given class itself has the bug: start/Duel.java is written from it.
5. Wrong assertEquals (String with ==, always pass): the output differs from the reference,
   on the correct class or on the student's bug file.
"""
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
LINE = re.compile(r"^.+ : exp=.*, act=.* - (pass|Error)$")
UNIT = os.path.dirname(os.path.dirname(HERE))


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


BASE = {
    "Money": os.path.join(HERE, "given", "Money.java"),
    "CalDate": os.path.join(HERE, "given", "CalDate.java"),
    "Card": os.path.join(UNIT, "4.8", "stories", "Card.java"),
    "Point": os.path.join(UNIT, "4.8", "stories", "Point.java"),
    "Version": os.path.join(UNIT, "4.6", "stories", "Version.java"),
}

SPEC = {
    "Duel": dict(
        base=["Card"],
        student_bug="winner returns my card itself",
        bug_is_given=True,      # the given class (start/Duel.java) is this variant
        bugs={
            "winner returns my card itself": ("        return new Card(_mine);\n    }\n\n    /**\n     * Returns a new duel",
                                              "        return _mine;\n    }\n\n    /**\n     * Returns a new duel"),
            "winner returns their card itself": ("return new Card(_theirs);\n        }", "return _theirs;\n        }"),
            "getMine returns the field": ("    public Card getMine() {\n        return new Card(_mine);",
                                          "    public Card getMine() {\n        return _mine;"),
            "getTheirs returns the field": ("    public Card getTheirs() {\n        return new Card(_theirs);",
                                            "    public Card getTheirs() {\n        return _theirs;"),
            "constructor keeps mine": ("_mine = new Card(mine);", "_mine = mine;"),
            "constructor keeps theirs": ("_theirs = new Card(theirs);", "_theirs = theirs;"),
            "winner by value only": ("if (_theirs.higher(_mine)) {", "if (_theirs.getValue() > _mine.getValue()) {"),
            "swap keeps the order": ("return new Duel(_theirs, _mine);", "return new Duel(_mine, _theirs);"),
            "swap changes this duel": ("        return new Duel(_theirs, _mine);",
                                       "        Card c = _mine;\n        _mine = _theirs;\n        _theirs = c;\n        return this;"),
        }),
    "Kite": dict(
        base=["Point"],
        student_bug="setHeight without the upper limit",
        bugs={
            "setHeight without the upper limit": ("        if (height >= MIN_HEIGHT && height <= MAX_HEIGHT) {\n            _height = height;\n        }\n    }\n\n    /**\n     * Checks",
                                                  "        if (height >= MIN_HEIGHT) {\n            _height = height;\n        }\n    }\n\n    /**\n     * Checks"),
            "isHigherThan with >=": ("return _height > other._height;", "return _height >= other._height;"),
            "getPlace returns the field": ("return new Point(_place);", "return _place;"),
            "default height MIN_HEIGHT": ("_height = DEF_HEIGHT;", "_height = MIN_HEIGHT;"),
        }),
    "Locker": dict(
        base=["Point"],
        student_bug="code: < instead of <= at MAX_CODE",
        bugs={
            "number: > instead of >= at MIN_NUMBER": ("number >= MIN_NUMBER", "number > MIN_NUMBER"),
            "number: < instead of <= at MAX_NUMBER": ("number <= MAX_NUMBER", "number < MAX_NUMBER"),
            "code: > instead of >= at MIN_CODE": ("code >= MIN_CODE", "code > MIN_CODE"),
            "code: < instead of <= at MAX_CODE": ("code <= MAX_CODE", "code < MAX_CODE"),
            "number gets DEF_CODE": ("_number = DEF_NUMBER;", "_number = DEF_CODE;"),
            "setCode without the check": ("        if (validCode(code)) {\n            _code = code;\n        }\n",
                                          "        _code = code;\n"),
            "constructor ignores the code check": ("        if (validCode(code)) {\n            _code = code;\n        } else {\n            _code = DEF_CODE;\n        }\n",
                                                   "        _code = code;\n"),
        }),
    "Badge": dict(
        base=["Version"],
        student_bug="app compared with ==",
        bugs={
            "app compared with ==": ("_app.equals(other._app)", "_app == other._app"),
            "equals ignores the app": ("return _app.equals(other._app) && _version.equals(other._version);",
                                       "return _version.equals(other._version);"),
            "equals ignores the version": ("return _app.equals(other._app) && _version.equals(other._version);",
                                           "return _app.equals(other._app);"),
            "equals compares the major part only": ("_version.equals(other._version)",
                                                    "_version.getMajor() == other._version.getMajor()"),
            "newerThan true for an equal version": ("return _version.isNewerThan(other._version);",
                                                    "return !_version.isOlderThan(other._version);"),
            "newerThan reversed": ("return _version.isNewerThan(other._version);",
                                   "return _version.isOlderThan(other._version);"),
            "newerThan by the major part only": ("return _version.isNewerThan(other._version);",
                                                 "return _version.getMajor() > other._version.getMajor();"),
        }),
    "Tent": dict(
        base=["Point"],
        student_bug="moveTo changes this tent",
        bugs={
            "moveTo changes this tent": ("        return new Tent(x, y, _beds);",
                                         "        _place = new Point(x, y);\n        return this;"),
            "moveTo keeps y": ("return new Tent(x, y, _beds);", "return new Tent(x, _place.getY(), _beds);"),
            "beds without the check": ("        if (beds >= MIN_BEDS && beds <= MAX_BEDS) {\n            _beds = beds;\n        } else {\n            _beds = DEF_BEDS;\n        }\n",
                                       "        _beds = beds;\n"),
            "constructor swaps x and y": ("_place = new Point(x, y);\n        if", "_place = new Point(y, x);\n        if"),
        }),
    "Rental": dict(
        base=["CalDate"],
        cls_path=os.path.join(UNIT, "4.11", "stories", "Rental.java"),
        student_bug="getStart returns the field",
        bugs={
            "constructor keeps the date": ("        _start = new CalDate(start);\n        if",
                                           "        _start = start;\n        if"),
            "getStart returns the field": ("return new CalDate(_start);", "return _start;"),
            "setStart keeps the date": ("    public void setStart(CalDate start) {\n        _start = new CalDate(start);",
                                        "    public void setStart(CalDate start) {\n        _start = start;"),
        },
        must_catch={"constructor keeps the date": "test #2", "getStart returns the field": "test #3",
                    "setStart keeps the date": "test #5"}),
}


def run(files, main):
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
        names = []
        for src in files:
            name = re.search(r"public class (\w+)", src).group(1)
            names.append(name + ".java")
            write(os.path.join(d, name + ".java"), src)
        env = {k: v for k, v in os.environ.items() if k != "JAVA_TOOL_OPTIONS"}
        c = subprocess.run(["javac"] + names, cwd=d, capture_output=True, text=True, env=env)
        if c.returncode:
            return None, c.stderr
        r = subprocess.run(["java", main], cwd=d, capture_output=True, text=True, env=env, timeout=30)
        return r.stdout.rstrip("\n"), r.stderr


def errors(out):
    return [x for x in (out or "").split("\n") if x.endswith(" - Error")]


def check(cls):
    spec = SPEC[cls]
    src = os.path.join(HERE, "src", cls)
    good = read(spec.get("cls_path") or os.path.join(src, cls + ".java"))
    tester = read(src, cls + "Tester.java")
    start = read(src, "start", cls + "Tester.java")
    base = [read(BASE[b]) for b in spec["base"]]
    main = cls + "Tester"
    bad = 0

    def variant(name):
        old, new = spec["bugs"][name]
        n = good.count(old)
        if n != 1:
            raise SystemExit("%s / %s: the old text appears %d times" % (cls, name, n))
        return good.replace(old, new)

    print("=" * 20, cls)
    out, err = run(base + [good, tester], main)
    lines = out.split("\n") if out else []
    ok = bool(lines) and all(LINE.match(x) and x.endswith(" - pass") for x in lines)
    print("1. reference on the correct class: %s (%d lines)%s" % ("OK" if ok else "FAIL", len(lines),
                                                                 "" if out is not None else "\n" + err))
    print("\n".join("   " + x for x in lines))
    bad += not ok
    ref_lines = len(lines)

    sout, serr = run(base + [good, start], main)
    slines = sout.split("\n") if sout else []
    ok = sout is not None and (not sout or errors(sout) or len(slines) < ref_lines)
    print("2. start tester compiles, not a finished solution: %s (%d lines, %d Error)%s"
          % ("OK" if ok else "FAIL", len(slines), len(errors(sout)), "" if sout is not None else "\n" + serr))
    if sout:
        print("\n".join("   " + x for x in slines))
    bad += not ok

    print("3. buggy variants:")
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda n: (n, run(base + [variant(n), tester], main)), spec["bugs"]))
    for name, (out, err) in results:
        errs = errors(out)
        need = spec.get("must_catch", {}).get(name)
        ok = out is not None and errs and (need is None or any(e.startswith(need + " ") for e in errs))
        bad += not ok
        print("   %-40s %s  %s" % (name, "CAUGHT" if ok else "SURVIVED",
                                   errs[0] if errs else (err[:150] if out is None else "")))

    bug_src = variant(spec["student_bug"])
    if spec.get("bug_is_given"):
        write(os.path.join(src, "start", cls + ".java"), bug_src)
        print("4. start/%s.java (the given class) written from: %s" % (cls, spec["student_bug"]))
    else:
        os.makedirs(os.path.join(src, "bug"), exist_ok=True)
        write(os.path.join(src, "bug", cls + ".java"), bug_src)
        print("4. bug/%s.java written from: %s" % (cls, spec["student_bug"]))
    bout, _ = run(base + [bug_src, tester], main)
    print("\n".join("   " + x for x in errors(bout)))

    wrongs = {
        "String compared with ==": tester.replace("exp.equals(act) ? ", "exp == act ? "),
        "always pass": tester.replace('? " - pass" : " - Error"', '? " - pass" : " - pass"'),
    }
    for wname, wt in wrongs.items():
        if wt == tester:
            print("5. wrong assertEquals (%s): not applicable" % wname)
            continue
        o1, _ = run(base + [good, wt], main)
        o2, _ = run(base + [bug_src, wt], main)
        r1, _ = run(base + [good, tester], main)
        ok = (o1, o2) != (r1, bout)
        bad += not ok
        print("5. wrong assertEquals (%s): %s" % (wname, "differs from the reference" if ok else "SAME OUTPUT"))
    print("%s: %s" % (cls, "OK" if not bad else "FAILURES %d" % bad))
    return bad


if __name__ == "__main__":
    names = sys.argv[1:] or list(SPEC)
    total = sum(check(n) for n in names)
    print("ALL OK" if not total else "FAILURES: %d" % total)
    sys.exit(1 if total else 0)
