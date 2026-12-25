"""
testprog.py — a question in which the student writes the test program (4.12). The class is given and
the student writes, completes or corrects <Class>Tester. Used by build.py for an exercise with the
key tester; there is no run file <Class>User. The key focused has no meaning here (writes says it all).

Files:
    src/<Class>/<Class>.java            the class under test, correct (a story: prev/<Class>.java in its place)
    src/<Class>/<Class>Tester.java      the solution
    src/<Class>/start/<Class>Tester.java  the program the student starts from, without a comment above the
                                        class (the tool writes it). Left out: made from the solution, the
                                        members of writes with an empty body (level 3: only main declared)
    src/<Class>/start/<Class>.java      only with changed: the class as the student gets it, with the bug

EX = [dict(
    cls="Voucher", level=2, story=None, title_he=..., represents_he=..., desc_he=..., reqs_he=..., (and _en)
    given=["Money", "CalDate"], given_show={...},      # as in 4.7; given_show also for the class itself
    tester="write",                    # "write", "complete" or "fix" (a wrong test program): the heading
    writes=["main", "assertEquals"],   # what the student writes or corrects in the test program: a name (all
                                       # its overloads) or one overload, "assertEquals(String, int, int)"
    changed=["winner()"],              # the given class has a bug, and the student corrects it here
    bugs=[dict(name="setExpiry keeps the object", old="new CalDate(expiry)", new="expiry",
               member="setExpiry(CalDate)",     # optional: look for old only in this member
               caught_by="test #9")],           # optional: the start of the line that must be an Error
    student_bug="setExpiry keeps the object",   # the bug of the class that the student downloads
                                       # (<Class>_bug.zip); not with changed
    table=dict(head=[...], rows=[[...], ...]),  # Hebrew HTML; a row for every line that the solution prints,
                                       # the expected value in the last column. The column # is added
    topics_he=[...],                   # in place of table: the topics that the tests must cover. One of the
                                       # two is required when the student writes main (not in "fix")
    shown=[1, 2, 3],                   # the lines of the real output in the question, from 1 as in the table
                                       # (default: the first 3)
    tested=["setExpiry(CalDate)"],     # wrong_solutions.py changes only these members (default: all)
)]

Checks, all in Java: the solution prints only "msg : exp=..., act=... - pass" lines on the correct class; the
start program compiles and does not look finished; every bug gives an Error (the bugs are applied to the
correct class, also with changed); a wrong assertEquals (== on strings, always pass) prints something else
than the solution, on the correct class or on one with a bug.
"""
import html
import io
import os
import re
import zipfile
from concurrent.futures import ThreadPoolExecutor

import javaparse
import tester

KINDS = ("write", "complete", "fix")
NOT_HERE = ("steps", "examples", "base", "javadoc", "code", "docpage", "given_new", "same_result")
LINE = re.compile(r"^\S.*? : exp=(.*), act=(.*) - (pass|Error)$")
COMMENT = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])+\'|(//[^\n]*|/\*.*?\*/)', re.S)
LITERAL_ERROR = re.compile(r'"([^"\n]*)Error([^"\n]*)"')
STRING_EQUALS = re.compile(r"\b(\w+)\.equals\((\w+)\)")
HEADING_EN = {"write": "Write the test program {user} according to the following requirements:",
              "complete": "Complete the test program {user} according to the following requirements:",
              "fix": "Correct the test program {user} according to the following requirements:"}
BUG_EN = "The class {cls} is given ({cls}.java), and it has a bug."
TABLE_EN = "The test table is in the question: write a test for every row."
TOPICS_EN = "The topics that the tests must cover are in the question."
CHECK_EN = ("Check yourself:",
            "1. With the given {cls}.java every line ends with - pass.\n"
            "2. Extract {cls}_bug.zip and copy your {user}.java to the folder {cls}_bug, next to the {cls}.java "
            "that is in it. Run {user} there: this {cls}.java has a bug, and at least one line must end with - Error.")
CHECK_FIX_EN = ("Check yourself:",
                "1. Before you correct {cls}.java, at least one line ends with - Error.\n"
                "2. After you correct it, every line ends with - pass.")
TODO_TABLE = "write a test for every row of the test table"
TODO_TOPICS = "write the tests of all the topics"


def lines_of(out):
    return out.split("\n") if out else []


def errors_of(out):
    return [x for x in lines_of(out) if LINE.match(x) and x.endswith(" - Error")]


def comments(src):
    return [" ".join(m.group(1).split()) for m in COMMENT.finditer(src) if m.group(1)]


def head(text):
    return "\n".join(text.split("\n")[:4])


def apply_bug(src, bug):
    """The class with the bug, or a JavaError."""
    if not isinstance(bug, dict) or not all(isinstance(bug.get(k), str) for k in ("name", "old", "new")) \
            or not bug["old"] or set(bug) - {"name", "old", "new", "member", "caught_by"}:
        raise javaparse.JavaError(f"bugs: {bug!r} - needs name, old and new (and may have member, caught_by)")
    scope, where = src, "the class"
    if bug.get("member"):
        m = javaparse.find_member(src, javaparse.norm_sig(bug["member"]))
        if m is None:
            raise javaparse.JavaError(f"bug '{bug['name']}': no member {bug['member']}")
        scope, where = m.code, bug["member"]
    n = scope.count(bug["old"])
    if n != 1:
        more = "; member=... looks in one member only" if n and not bug.get("member") else ""
        raise javaparse.JavaError(f"bug '{bug['name']}': the old text appears {n} times in {where} "
                                  f"(it must appear once{more})")
    if bug["old"] == bug["new"]:
        raise javaparse.JavaError(f"bug '{bug['name']}': old and new are the same")
    return src.replace(scope, scope.replace(bug["old"], bug["new"]), 1)


def without_doc(src):
    """The program without the comment above the class."""
    return src[re.search(r"^public\s+class\b", src, re.M).start():]


def written(sol, writes):
    """The members of the solution that the student writes. A name stands for all its overloads."""
    ms, out = [m for m in javaparse.members(sol)[2] if m.is_block], []
    if not isinstance(writes, (list, tuple)) or not writes:
        raise javaparse.JavaError('writes must be a list, such as ["main", "assertEquals"]')
    for w in writes:
        hit = [m for m in ms if (m.short_sig() == javaparse.norm_sig(w) if "(" in w else m.name == w)]
        if not hit:
            raise javaparse.JavaError(f"writes: {w} is not in the solution (its methods: "
                                      f"{', '.join(m.short_sig() for m in ms)})")
        out += [m for m in hit if m not in out]
    return out


def start_program(sol, mine, level, note):
    """The start program made from the solution: the members of mine with an empty body; at level 3 only
    main is declared."""
    out = without_doc(sol)
    for m in mine:
        if level == 3 and m.name != "main":
            whole = ((m.comment.strip("\n") + "\n") if m.comment.strip() else "") + m.code.strip("\n")
            out = out.replace(whole, "", 1)
            continue
        empty = javaparse.empty_body(m, "")
        if m.name == "main" and note:
            empty = empty.replace("write your code here", note)
        out = out.replace(m.code, empty, 1)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return re.sub(r"\n\n+\}\s*$", "\n}\n", out)


def start_errors(start, sol, mine, name):
    """The start program is the solution, but for what the student writes."""
    if start[:re.search(r"^public\s+class\b", start, re.M).start()].strip():
        return [f"{name}: a comment above the class - the tool writes it (leave it out)"]
    norm = lambda m: "\n".join(x.rstrip() for x in m.code.strip("\n").split("\n"))  # noqa: E731
    want = {m.short_sig(): norm(m) for m in javaparse.members(sol)[2]}
    have = {m.short_sig(): norm(m) for m in javaparse.members(start)[2]}
    names = {m.short_sig() for m in mine}
    errs = [f"{name}: {x} is not in the solution" for x in have if x not in want]
    errs += [f"{name}: {x} is missing (it is not in writes)" for x in want if x not in have and x not in names]
    for x in have:
        if x in want and x not in names and have[x] != want[x]:
            errs.append(f"{name}: {x} differs from the solution, and it is not in writes")
        if x in names and have[x] == want[x]:
            errs.append(f"{name}: {x} is in writes, but it is already the same as in the solution")
    return errs


def changed_errors(start, sol, changed, name):
    """With changed: the class the student gets is the correct class, but for these members."""
    out, errs = start, []
    if not isinstance(changed, (list, tuple)):
        return ['changed must be a list, such as ["winner()"]']
    for sig in changed:
        a, b = (javaparse.find_member(s, javaparse.norm_sig(sig)) for s in (start, sol))
        if a is None or b is None:
            errs.append(f"changed: no member {sig} in {name if a is None else 'the correct class'}")
        elif a.code == b.code:
            errs.append(f"changed: {sig} is the same in {name} and in the correct class")
        else:
            out = out.replace(a.code, b.code, 1)
    if errs:
        return errs
    if [x.rstrip() for x in out.split("\n")] != [x.rstrip() for x in sol.split("\n")]:
        return [f"{name} differs from the correct class in more than changed ({', '.join(changed)})"]
    if comments(start) != comments(sol):
        return [f"{name}: its comments differ from the correct class (a comment must not tell where the bug is)"]
    return []


def table_format(b, table):
    if not isinstance(table, dict) or set(table) != {"head", "rows"} or not table["head"] or not table["rows"]:
        return ["table must be dict(head=[...], rows=[[...], ...])"]
    errs = []
    for k, row in enumerate([table["head"]] + list(table["rows"])):
        what = f"table row {k}" if k else "table head"
        if not isinstance(row, (list, tuple)) or not all(isinstance(c, str) for c in row) or len(row) != len(table["head"]):
            errs.append(f"{what}: {len(table['head'])} cells expected (strings)")
            continue
        for c in row:
            errs += b.text_checks(what, c)
    return errs


def table_errors(table, lines):
    """The table against the real output of the solution: a row for every line, its expected value in
    the last column."""
    if len(lines) != len(table["rows"]):
        return [f"table: {len(table['rows'])} rows, and the solution prints {len(lines)} lines (a row for every line)"]
    errs = []
    for k, (row, line) in enumerate(zip(table["rows"], lines), 1):
        exp = " ".join(LINE.match(line).group(1).split())
        cell = " ".join(html.unescape(re.sub(r"<[^>]+>", "", row[-1])).split())
        # ASCII: a Hebrew or Arabic letter may be attached to the value (و80)
        if exp and not re.search(rf"(?<![\w.]){re.escape(exp)}(?!\w|\.\d)", cell, re.ASCII):
            errs.append(f"table row {k}: the expected value {exp!r} of the line {line!r} "
                        f"is not in the last column ({cell!r})")
    return errs


def wrong_asserts(sol, mine):
    """(what, wrong program) for every assertEquals that the student writes."""
    out = []
    for m in mine:
        if m.name != "assertEquals":
            continue
        code, n = LITERAL_ERROR.subn(r'"\1pass\2"', m.code)
        if not n:
            raise javaparse.JavaError(f"{m.short_sig()}: no text with Error in it")
        out.append((f"{m.short_sig()} that always prints pass", sol.replace(m.code, code, 1)))
        if m.short_sig() == "assertEquals(String, String, String)":
            code, n = STRING_EQUALS.subn(r"(\1 == \2)", m.code)
            if not n:
                raise javaparse.JavaError(f"{m.short_sig()}: the strings are not compared with exp.equals(act)")
            out.append((f"{m.short_sig()} that compares with ==", sol.replace(m.code, code, 1)))
    return out


def bug_zip(cls, files):
    """<Class>_bug.zip: a folder with the class that has the bug and its base classes. The same bytes in
    every build (a fixed date, not compressed)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(f"{cls}_bug/{name}", (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o644 << 16
            z.writestr(info, files[name].encode("utf-8"))
    return buf.getvalue()


def text_he(e, cls, user, heading):
    desc = e["desc_he"].strip()
    if desc and not desc.startswith("<"):
        desc = f"<p>{desc}</p>"
    code = f'<code dir="ltr">{user}</code>'
    return "\n".join([f'<p>המחלקה <code dir="ltr">{cls}</code> מייצגת {e["represents_he"].strip()}.</p>']
                     + ([desc] if desc else []) + [f"<p>{heading.format(user=code)}</p>", "<ol>"]
                     + [f"<li>{r.strip()}</li>" for r in e["reqs_he"]] + ["</ol>"])


def program_doc(b, e, cls, user, title, shown, which):
    """The comment above the program the student gets."""
    names = dict(cls=cls, user=user)
    parts = [f"The class {cls} represents {e['represents_en'].strip()}."]
    if e["desc_en"].strip():
        parts.append(e["desc_en"].strip())
    parts.append(BUG_EN.format(**names) if e.get("changed") else b.GIVEN_EN.format(g=cls))
    parts += [b.GIVEN_EN.format(g=g) for g in e.get("given", [])]
    parts.append(HEADING_EN[e["tester"]].format(**names))
    parts.append("\n".join(f"{k}. {' '.join(r.split())}" for k, r in enumerate(e["reqs_en"], 1)))
    if e.get("table") or e.get("topics_he"):
        parts.append(TABLE_EN if e.get("table") else TOPICS_EN)
    parts += [x.format(**names) for x in (CHECK_FIX_EN if e.get("changed") else CHECK_EN)]
    doc = tester.doc_comment(title, "\n\n".join(parts))
    if shown:
        doc += [" *", f" * Example of a run{which}:"]
        doc += [f" * {s}" for s in shown]
    return "\n".join(doc + [" */"]) + "\n"


def question(b, folder, chapter_dir, ch, e):
    """b: the module build. Returns (the built question or None, errors, report line)."""
    try:
        return _question(b, folder, chapter_dir, ch, e, e["cls"], e["cls"] + "Tester")
    except javaparse.JavaError as x:
        return None, [str(x)], ""


def java_files(d):
    return {f for f in os.listdir(d) if f.endswith(".java")} if os.path.isdir(d) else set()


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as f:
        return f.read()


def _question(b, folder, chapter_dir, ch, e, cls, user):
    def fail(*errs):
        return None, list(errs), ""

    kind, changed = e["tester"], e.get("changed")
    if kind not in KINDS:
        return fail(f"tester must be one of {', '.join(KINDS)}")
    bad = [k for k in NOT_HERE if e.get(k)]
    if bad:
        return fail(f"{', '.join(bad)}: not in a question with tester")

    # the files
    c_file, t_file = cls + ".java", user + ".java"
    src_dir = os.path.join(folder, "src", cls)
    start_dir = os.path.join(src_dir, "start")
    in_src, in_start = java_files(src_dir), java_files(start_dir)
    story = e.get("story")
    if story and story != cls:
        return fail(f"story {story} - the story class must have the story's name")
    extra = sorted(in_src - {c_file, t_file}) + sorted("start/" + f for f in in_start - {c_file, t_file})
    if extra:
        return fail(f"{', '.join(extra)} in src/{cls}/ - only {c_file}, {t_file} and start/ (a given class goes in given/)")
    if story and c_file in in_src:
        return fail(f"src/{cls}/{c_file}: the class of a story comes from prev/{c_file}, unchanged")
    cls_path = os.path.join(folder, "prev", c_file) if story else os.path.join(src_dir, c_file)
    missing = [os.path.relpath(p, folder) for p in (cls_path, os.path.join(src_dir, t_file)) if not os.path.isfile(p)]
    if kind == "fix" and t_file not in in_start:
        missing.append(f"src/{cls}/start/{t_file} (the wrong program that the student corrects)")
    if missing:
        return fail(f"missing {', '.join(missing)}")
    if bool(changed) != (c_file in in_start):
        return fail(f"changed and src/{cls}/start/{c_file} go together: the class with the bug that the student corrects")
    good, sol = read(cls_path), read(src_dir, t_file)
    if story:
        handed = b.handed_over(chapter_dir, cls)
        if handed and read(handed) != good:
            return fail(f"prev/{c_file} differs from {os.path.relpath(handed, folder)} (the file handed over, unchanged)")
    show = e.get("given_show", {})
    given, errs = b.given_classes(folder, chapter_dir,
                                  dict(e, given_show={g: v for g, v in show.items() if g != cls}), cls)
    errs += [f"given: {g} - a test program is not given" for g in given if g.endswith("Tester")]
    for name, src in ((cls, good), (user, sol)):
        errs += b.java_checks(name + ".java", src) + b.class_checks(name + ".java", src, name)
    if errs:
        return fail(*errs)
    ms = javaparse.members(good)[2]
    public, blocks = {m.short_sig() for m in ms if m.public}, {m.short_sig() for m in ms if m.is_block}
    errs += [f"given_show {cls}: {x} - not a public member" for x in show.get(cls, []) if javaparse.norm_sig(x) not in public]
    errs += [f"tested: {x} is not a method or a constructor of {cls}" for x in e.get("tested", [])
             if javaparse.norm_sig(x) not in blocks]
    buggy = read(start_dir, c_file) if changed else None              # the class as the student gets it
    if changed:
        errs += changed_errors(buggy, good, changed, f"start/{c_file}")

    # what the student writes, and the text that says what to test
    mine = written(sol, e.get("writes"))
    table, topics = e.get("table"), e.get("topics_he")
    if table and topics:
        errs.append("table or topics_he, not both")
    if not table and not topics and kind != "fix" and any(m.name == "main" for m in mine):
        errs.append("the student writes main: table (the tests to write) or topics_he (what they must cover) is missing")
    if table:
        errs += table_format(b, table)
    if topics and (not isinstance(topics, (list, tuple)) or not all(isinstance(t, str) and t.strip() for t in topics)):
        errs.append("topics_he must be a list of strings")
    elif topics:
        for k, t in enumerate(topics, 1):
            errs += b.text_checks(f"topics_he {k}", t)
    if t_file in in_start:
        start = read(start_dir, t_file)
        serr = b.java_checks(f"start/{t_file}", start) + b.class_checks(f"start/{t_file}", start, user)
        errs += serr or start_errors(start, sol, mine, f"start/{t_file}")
    else:
        start = start_program(sol, mine, e["level"], TODO_TABLE if table else TODO_TOPICS if topics else None)
    code = b.code_only(sol)
    errs += [f"'{w}' is beyond the chapter (CHAPTER forbidden)" for w in ch.get("forbidden", [])
             if re.search(rf"\b{re.escape(w)}\b", code)]
    errs += [f"beyond the chapter (CHAPTER forbidden_re {p!r})" for p in ch.get("forbidden_re", []) if re.search(p, code)]

    # the bugs, on the correct class
    bugs = {}
    for bug in e.get("bugs") or []:
        try:
            src = apply_bug(good, bug)
        except javaparse.JavaError as x:
            errs.append(str(x))
            continue
        if bug["name"] in bugs:
            errs.append(f"bugs: two with the name '{bug['name']}'")
        bugs[bug["name"]] = (bug, src)
    if not e.get("bugs"):
        errs.append("bugs is missing: the wrong versions of the class that the tests must catch")
    student = e.get("student_bug")
    if changed and student:
        errs.append("student_bug: not with changed (the class that the student gets already has a bug)")
    elif not changed and student not in {x.get("name") for x in e.get("bugs") or [] if isinstance(x, dict)}:
        errs.append(f"student_bug: {student!r} is not a name in bugs")
    elif not changed and student in bugs and comments(bugs[student][1]) != comments(good):
        errs.append(f"student_bug '{student}': it changes a comment of the class (a comment must not tell where the bug is)")
    errs += [x.lstrip(": ") for x in b.wording_checks("", e, cls)]
    if errs:
        return fail(*errs)

    # Java
    base = {g + ".java": s for g, s in given.items()}

    def run(cls_src, program):
        return b.run_java({**base, c_file: cls_src, t_file: program}, user)

    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as pool:
        f_sol, f_start = pool.submit(run, good, sol), pool.submit(run, buggy or good, start)
        f_given = pool.submit(run, buggy, sol) if changed else None
        f_bugs = {n: pool.submit(run, src, sol) for n, (_, src) in bugs.items()}
        ok, out = f_sol.result()
        if not ok:
            return fail(f"the solution does not compile:\n{out}")
        lines = lines_of(out)
        errs += [f"the solution prints a line that is not 'msg : exp=..., act=... - pass': {x!r}"
                 for x in lines if not LINE.match(x)]
        errs += [f"the solution fails on the correct class: {x}" for x in errors_of(out)]
        if not lines:
            errs.append("the solution prints nothing")
        if errs:
            return fail(*errs)
        ok, got = f_start.result()
        if not ok:
            errs.append(f"the start program does not compile:\n{got}")
        elif kind == "fix" and not errors_of(got):
            errs.append("fix: the wrong program prints no Error on the class")
        elif got and not errors_of(got) and "[stderr]" not in got and len(lines_of(got)) >= len(lines):
            errs.append("the start program already looks finished: as many lines as the solution, and no Error")
        bug_out = {}
        for n, (bug, _) in bugs.items():
            ok, got = f_bugs[n].result()
            bug_out[n] = got
            hits, by = errors_of(got) if ok else [], bug.get("caught_by")
            if not ok:
                errs.append(f"bug '{n}' does not compile:\n{head(got)}")
            elif not hits:
                errs.append(f"bug '{n}': the solution prints no Error line - a test is missing")
            elif by and not any(re.match(re.escape(by.strip()) + r"(?!\w)", x) for x in hits):
                errs.append(f"bug '{n}' must be caught by '{by}', but the Error lines are: {' | '.join(hits)}")
        if changed:
            ok, student_out = f_given.result()
            if not ok:
                errs.append(f"start/{c_file} does not compile:\n{head(student_out)}")
            elif not errors_of(student_out):
                errs.append(f"changed: the solution prints no Error on start/{c_file}")
        else:
            student_out = bug_out[student]

        def not_seen(wrong):
            """Why a wrong program is not caught, or "" when it prints something else than the solution."""
            for src, right in [(good, out)] + [(bugs[n][1], bug_out[n]) for n in bugs]:
                ok, got = run(src, wrong)
                if not ok:
                    return "does not compile:\n" + head(got)
                if got != right:
                    return ""
            return ("prints the same as the solution, on the correct class and with every bug "
                    "(add a bug that a test with this assertEquals catches)")

        if not errs:
            wrong = wrong_asserts(sol, mine)
            errs += [f"{what}: {why}" for (what, _), why in
                     zip(wrong, pool.map(lambda w: not_seen(w[1]), wrong)) if why]
    if table and not errs:
        errs += table_errors(table, lines)
    shown = e.get("shown", list(range(1, min(3, len(lines)) + 1)))
    if not isinstance(shown, (list, tuple)) or any(not isinstance(k, int) or not 1 <= k <= len(lines) for k in shown) \
            or list(shown) != sorted(set(shown)):
        errs.append(f"shown must be line numbers of the output, 1 to {len(lines)}, in increasing order")
    if errs:
        return fail(*errs)

    first = list(shown) == list(range(1, len(shown) + 1))
    which = "" if len(shown) == len(lines) else " (the first tests)" if first else " (some of the tests)"
    doc = program_doc(b, e, cls, user, f"{ch['topic_en']} – {e['title_en']}", [lines[k - 1] for k in shown], which)
    zipped = None if changed else bug_zip(cls, {**base, c_file: bugs[student][1]})
    n_err = len(errors_of(student_out))
    built = dict(ex=e, cls=cls, user=user, sol=good, skel=buggy or good, user_src=sol, out=out, given=given, mode=kind,
                 continuation=False, doc=False, base=None, iface=[],
                 tests=dict(kind=kind, skel=doc + without_doc(start), zip=zipped, table=table, topics=topics,
                            bug=bool(changed), shown=[lines[k - 1] for k in shown], first=first,
                            all=len(shown) == len(lines), student_out=student_out))
    return built, [], (f"{user} (the student writes the tests, {kind}): level {e['level']}, {len(lines)} tests, "
                       f"solution - pass, {len(bugs)} bugs caught, "
                       + (f"start/{c_file}: {n_err} Error" if changed else f"{cls}_bug.zip ({student}): {n_err} Error")
                       + (f", given: {', '.join(given)}" if given else ""))
