"""Verify the 4.12 tester exercises (exercises.py) in Java, until tools/writing4 supports them.
Run: python3 verify_tests.py [Class ...]     (unset JAVA_TOOL_OPTIONS first)

The layout follows the tool: src/<Class>/<Class>.java (prev/Rental.java for the story),
src/<Class>/<Class>Tester.java (the reference), start/<Class>Tester.java only when needed,
src/Duel/start/Duel.java (the given class with the bug). Nothing is written to src/.

Checks, per exercise:
1. The reference on the correct class: every line is "msg : exp=..., act=... - pass".
2. The start tester (start/ file, or the reference with the members in writes emptied) compiles,
   and its output is not a finished solution: no output, an Error line, or fewer lines.
3. Every bug (old found exactly once, in member when given): the reference prints an Error line,
   starting with caught_by when given.
4. student_bug is one of the bugs. Duel: start/Duel.java differs from Duel.java only in the members
   in changed, the reference prints Error on it, and pass only on the correct class.
5. When the student writes assertEquals: every overload catches at least one bug.
6. The table: one row for each output line; the exp= value appears in the last column of its row.
7. Wrong assertEquals (String with ==, always pass): output differs from the reference.
"""
import html
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exercises import EX  # noqa: E402

LINE = re.compile(r"^(.+) : exp=(.*), act=(.*) - (pass|Error)$")
TYPES = re.compile(r"\b(public|private|protected)\s+[^;{=()]*?\b(\w+)\s*\(([^)]*)\)\s*\{")


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return f.read()


def run(files, main):
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
        names = []
        for src in files:
            name = re.search(r"public class (\w+)", src).group(1)
            names.append(name + ".java")
            with open(os.path.join(d, name + ".java"), "w", encoding="utf-8") as f:
                f.write(src)
        env = {k: v for k, v in os.environ.items() if k != "JAVA_TOOL_OPTIONS"}
        c = subprocess.run(["javac"] + names, cwd=d, capture_output=True, text=True, env=env)
        if c.returncode:
            return None, c.stderr
        r = subprocess.run(["java", main], cwd=d, capture_output=True, text=True, env=env, timeout=30)
        return r.stdout.rstrip("\n"), r.stderr


def lines_of(out):
    return out.split("\n") if out else []


def errors(out):
    return [x for x in lines_of(out) if x.endswith(" - Error")]


def members(src):
    """{signature: (start, end)} for every method and constructor; signature like 'use(Money)'."""
    found = {}
    for m in TYPES.finditer(src):
        params = [p.strip() for p in m.group(3).split(",") if p.strip()]
        types = [re.sub(r"\s+\w+$", "", p).replace(" ", "") for p in params]
        sig = "%s(%s)" % (m.group(2), ", ".join(types))
        depth, i = 0, m.end() - 1
        while True:
            depth += {"{": 1, "}": -1}.get(src[i], 0)
            i += 1
            if depth == 0:
                break
        found[sig] = (m.start(), i)
    return found


def apply_bug(src, bug, cls):
    lo, hi = 0, len(src)
    if bug.get("member"):
        ms = members(src)
        if bug["member"] not in ms:
            raise SystemExit("%s / %s: no member %s (%s)" % (cls, bug["name"], bug["member"], sorted(ms)))
        lo, hi = ms[bug["member"]]
    part = src[lo:hi]
    if part.count(bug["old"]) != 1:
        raise SystemExit("%s / %s: old text appears %d times" % (cls, bug["name"], part.count(bug["old"])))
    return src[:lo] + part.replace(bug["old"], bug["new"]) + src[hi:]


def empty_members(tester, writes):
    """The reference tester with the bodies of the members in writes emptied."""
    ms = members(tester)
    chosen = [s for s in ms if s in writes or s.split("(")[0] in writes]
    for sig in sorted(chosen, key=lambda s: -ms[s][0]):
        a, b = members(tester)[sig]
        head = tester[a:tester.index("{", a) + 1]
        tester = tester[:a] + head + "\n    }" + tester[b:]
    return tester


def tag_overloads(tester):
    """Each assertEquals prints - Error@<signature>, to see which overload caught a bug."""
    ms = members(tester)
    for sig in sorted([s for s in ms if s.startswith("assertEquals(")], key=lambda s: -ms[s][0]):
        a, b = ms[sig]
        body = tester[a:b].replace('" - Error"', '" - Error@%s"' % sig)
        tester = tester[:a] + body + tester[b:]
    return tester


def plain(cell):
    return html.unescape(re.sub(r"<[^>]+>", "", cell))


def check(ex):
    cls = ex["cls"]
    src = os.path.join(HERE, "src", cls)
    good = read(HERE, "prev", cls + ".java") if ex.get("story") else read(src, cls + ".java")
    tester = read(src, cls + "Tester.java")
    base = [read(HERE, "given", g + ".java") for g in ex["given"]]
    main = cls + "Tester"
    bugs = {b["name"]: b for b in ex["bugs"]}
    bad = 0
    print("=" * 20, cls, "(tester=%s, writes=%s)" % (ex["tester"], ex["writes"]))

    out, err = run(base + [good, tester], main)
    ref = lines_of(out)
    ok = bool(ref) and all(LINE.match(x) and x.endswith(" - pass") for x in ref)
    bad += not ok
    print("1. reference on the correct class: %s (%d lines)%s" % ("OK" if ok else "FAIL", len(ref),
                                                                 "" if out is not None else "\n" + err))
    for i, x in enumerate(ref):
        print("   %s%s" % ("*" if i in ex.get("shown", []) else " ", x))

    start_path = os.path.join(src, "start", cls + "Tester.java")
    has_start = os.path.exists(start_path)
    start = read(start_path) if has_start else empty_members(tester, ex["writes"])
    if has_start and start.lstrip().startswith("/*"):
        bad += 1
        print("   FAIL: start/%sTester.java begins with a comment (the tool writes the description)" % cls)
    sout, serr = run(base + [good, start], main)
    sl = lines_of(sout)
    ok = sout is not None and (not sout or errors(sout) or len(sl) < len(ref))
    bad += not ok
    print("2. start tester (%s): %s (%d lines, %d Error)%s" % ("start/ file" if has_start else "derived",
          "OK" if ok else "FAIL", len(sl), len(errors(sout)), "" if sout is not None else "\n" + serr))

    tagged = tag_overloads(tester)
    print("3. bugs:")
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda b: (b, run(base + [apply_bug(good, b, cls), tagged], main)), ex["bugs"]))
    caught_by_overload = set()
    for b, (o, e) in results:
        errs = [x for x in lines_of(o) if " - Error@" in x]
        for x in errs:
            caught_by_overload.add(x.split(" - Error@")[1])
        need = b.get("caught_by")
        ok = o is not None and errs and (need is None or any(x.startswith(need) for x in errs))
        bad += not ok
        first = errs[0].split(" - Error@")[0] if errs else (e[:150] if o is None else "")
        print("   %-40s %s  %s" % (b["name"], "CAUGHT" if ok else "SURVIVED", first))

    if ex.get("student_bug"):
        ok = ex["student_bug"] in bugs
        bad += not ok
        print("4. student_bug: %s %s" % (ex["student_bug"], "OK" if ok else "NOT IN bugs"))
    if ex.get("changed"):
        given_bad = read(src, "start", cls + ".java")
        mg, mb = members(good), members(given_bad)
        same = set(mg) == set(mb) and all(
            good[slice(*mg[s])] == given_bad[slice(*mb[s])] for s in mg if s not in ex["changed"])
        diff_in = [s for s in ex["changed"] if good[slice(*mg[s])] != given_bad[slice(*mb[s])]]
        go, _ = run(base + [given_bad, tester], main)
        ok = same and diff_in == ex["changed"] and bool(errors(go))
        bad += not ok
        print("4. start/%s.java differs only in %s, Error on it: %s" % (cls, ex["changed"], "OK" if ok else "FAIL"))
        print("\n".join("   " + x for x in errors(go)))

    if any(w.startswith("assertEquals") for w in ex["writes"]):
        overloads = [s for s in members(tester) if s.startswith("assertEquals(")]
        wanted = [s for s in overloads if "assertEquals" in ex["writes"] or s in ex["writes"]]
        for s in wanted:
            ok = s in caught_by_overload
            bad += not ok
            print("5. overload %s catches a bug: %s" % (s, "OK" if ok else "NO"))

    if "table" in ex:
        rows = ex["table"]["rows"]
        ok = len(rows) == len(ref) and all(len(r) == len(ex["table"]["head"]) for r in rows)
        print("6. table: %d rows, %d output lines: %s" % (len(rows), len(ref), "OK" if ok else "FAIL"))
        bad += not ok
        for i, (r, x) in enumerate(zip(rows, ref), 1):
            exp = LINE.match(x).group(2)
            if exp not in plain(r[-1]):
                bad += 1
                print("   row %d: exp=%s not in the last column: %s" % (i, exp, plain(r[-1])))
    elif "topics_he" in ex:
        print("6. topics_he: %d topics" % len(ex["topics_he"]))

    for g, shown in ex.get("given_show", {}).items():
        known = set(members(good if g == cls else read(HERE, "given", g + ".java")))
        missing = [m for m in shown if m not in known]
        bad += bool(missing) or (g not in ex["given"] and g != cls)
        print("8. given_show %s: %s" % (g, "OK" if not missing and (g in ex["given"] or g == cls) else "MISSING %s" % missing))
    for k in ("title_he", "title_en", "desc_he", "desc_en", "reqs_he", "reqs_en"):
        if not ex.get(k):
            bad += 1
            print("9. missing text: %s" % k)
    if len(ex.get("reqs_he", [])) != len(ex.get("reqs_en", [])):
        bad += 1
        print("9. reqs_he and reqs_en differ in length")

    stud = apply_bug(good, bugs[ex["student_bug"]], cls) if ex.get("student_bug") else read(src, "start", cls + ".java")
    bout, _ = run(base + [stud, tester], main)
    wrongs = {"String compared with ==": tester.replace("exp.equals(act) ? ", "exp == act ? "),
              "always pass": tester.replace('? " - pass" : " - Error"', '? " - pass" : " - pass"')}
    for wname, wt in wrongs.items():
        if wt == tester:
            print("7. wrong assertEquals (%s): not applicable" % wname)
            continue
        o1, _ = run(base + [good, wt], main)
        o2, _ = run(base + [stud, wt], main)
        ok = (o1, o2) != (out, bout)
        bad += not ok
        print("7. wrong assertEquals (%s): %s" % (wname, "differs from the reference" if ok else "SAME OUTPUT"))
    print("%s: %s" % (cls, "OK" if not bad else "FAILURES %d" % bad))
    return bad


if __name__ == "__main__":
    names = sys.argv[1:]
    todo = [e for e in EX if not names or e["cls"] in names]
    total = sum(check(e) for e in todo)
    print("ALL OK" if not total else "FAILURES: %d" % total)
    sys.exit(1 if total else 0)
