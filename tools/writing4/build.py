"""
build.py — the writing exercises of a unit 4 chapter: skeletons, run files, Java checks,
the Hebrew page, the reference solutions and the story files. No browser, no API.

    python3 tools/writing4/build.py units/unit4/4.1/writing

The folder holds:
    exercises.py              CHAPTER and EX (format below)
    src/<Class>/<Class>.java  the full solution of every exercise (one folder per exercise)
    prev/<Story>.java         a story class handed over by the previous chapter (from 4.2)
Written:
    build/skeletons/          the files the student gets: <Class>.java and <Class>User.java
    build/solutions/          the solution and the same run file
    build/<keyword>_<N.X>_codeQ_heb.html      the page (not kept in git)
    build/<keyword>_<N.X>_codeQ_solutions.md  reference solutions with the real output
    ../stories/<Story>.java   the verified solution of every story class, for the next chapter

CHAPTER = dict(keyword="classObject", chapter="4.1", topic_he="...", topic_en="...",
               forbidden=["equals", ...],    # words not allowed in a solution (chapter limits)
               forbidden_re=[r"\bget[A-Z]"])  # patterns (regular expressions) not allowed
EX = [dict(
    cls="Seat",               # the class the student writes; the run file is SeatUser
    story="Seat",             # the story (continuation chain) or None. In 4.1 and 4.7 the story
                              # starts; in any other chapter it continues prev/<Story>.java:
                              # the file stays exactly as it is and the new methods are added
                              # with an empty body (level 3: not declared)
    changed=["Seat(int, int)"],  # a continuation: members of prev that this chapter changes
                              # (or {"Seat(int, int)": "add the validity check"}, the TODO note).
                              # The skeleton shows the old code with a TODO line; a check must
                              # fail when only this member has its old code
    level=1,                  # 1 basic: fields and declarations given · 2 intermediate:
                              # declarations given · 3 advanced: only 'public class Seat {}'
    title_he="...", title_en="...",
    # the question (unit4_shared.md 4.10), composed by the tool: [story sentence] "The class
    # Seat represents ...", the description, "Complete (Write) the class according to the
    # following requirements:" and a numbered list. Hebrew for the page (HTML, code inside a
    # sentence in <code dir="ltr">), English for the comment at the top of the run file.
    represents_he="מושב באולם תיאטרון",  represents_en="a seat in a theatre hall",
                              # without the class name and without a final point
    desc_he="<p>...</p>",     desc_en="...",     # the description ("" when there is none)
    reqs_he=["...", ...],     reqs_en=["...", ...],   # the requirements, one item each,
                              # the same number in both; in a continuation also the changes
    steps=[...],              # see tester.py: statements and (expression, expected) checks
    examples=[0, 1],          # steps shown in the question and in the run file comment
    constants=True,           # constants given in the skeleton (levels 1-2)
    javadoc=False,            # 4.6: JavaDoc is part of the exercise (True: every member; a list such
                              # as ["class", "Seat(int, int)", "DEF_ROW"]: only these members, the
                              # others show the solution's JavaDoc) - the skeleton has a TODO line
                              # in place of each JavaDoc (the class, constructors, public methods
                              # and constants; what came with prev stays); the solution must have
                              # it all (@author, @version, @param, @return) and pass javadoc -Xdoclint
    code=None,                # "given" (4.6, from the code to the documentation): the skeleton has all the
                              # solution's code (constants, fields, bodies, helpers) and a TODO line
                              # only in place of the JavaDoc; the checks pass, the DocCheck lines
                              # fail; heading "complete". Only with javadoc, not in a continuation
    docpage=False,            # 4.6: show in the question the documentation page of the solution
                              # (what javadoc shows: the class, constants, constructors, methods
                              # with their parameters and return value); the solution must have
                              # all the JavaDoc. With it, usually interface=False
    helpers=False,            # private helper methods in the skeleton (levels 1-2): False - not
                              # given; True - given with their code; "declare" - declared with
                              # an empty body and TODO (the helper is part of the exercise)
    interface=True,           # show the interface in the question
)]

Checks (the build stops with a list of errors, nothing is written):
- Java 17 runs: the solution passes every check (V PASS); the skeleton compiles and fails
  every check whose expected value is not the default; at level 3 the run file compiles
  against the interface only.
- content: no Hebrew in Java; main(String [] args); braces after if/else; public or
  private on every member; fields private with _; constants public static final in
  capitals; parameters without _; no loops, arrays, null, Random, Math.round, extends,
  exceptions, static fields that are not constants; the chapter's forbidden strings;
  checks use only the public interface.
- names: not a forbidden name (unit4_shared.md 4.1), unique in the chapter.
- question text: no invisible direction marks, Latin only inside <code>/<pre>, no "-5".
Exit code 0 when everything passes.
"""
import importlib.util
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ar_checks  # noqa: E402
import javaparse  # noqa: E402
import page  # noqa: E402
import tester  # noqa: E402

FORBIDDEN_NAMES = {"Time", "Movie", "Backpack", "Event", "Flight", "User", "Tester", "EventUser",
                   "FlightUser", "TimeTester", "Plan", "Client", "Customer", "Account"}
FIRST_STAGE_CHAPTERS = {"4.1", "4.7"}   # a story starts here (4.7: the composite class)
REQUIRED_CHAPTER = ("keyword", "chapter", "topic_he", "topic_en")
REQUIRED_EX = ("cls", "level", "title_he", "title_en", "represents_he", "represents_en",
               "desc_he", "desc_en", "reqs_he", "reqs_en", "steps")
OLD_TEXT_FIELDS = ("text_he", "jd")
HEADING = {"he": {"complete": "השלימו את המחלקה לפי הדרישות הבאות:",
                  "write": "כתבו את המחלקה לפי הדרישות הבאות:"},
           "en": {"complete": "Complete the class according to the following requirements:",
                  "write": "Write the class according to the following requirements:"}}
HEB = re.compile("[\u0590-\u05ff]")
INVISIBLE = re.compile("[\u200e\u200f\u202a-\u202e\u2066-\u2069]")
JAVA_ENV = {k: v for k, v in os.environ.items() if k != "JAVA_TOOL_OPTIONS"}


class BuildError(Exception):
    pass


# ── loading ──

def load(folder):
    path = os.path.join(folder, "exercises.py")
    if not os.path.isfile(path):
        raise BuildError(f"not found: {path}")
    spec = importlib.util.spec_from_file_location("exercises", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ch, ex = getattr(mod, "CHAPTER", None), getattr(mod, "EX", None)
    if not isinstance(ch, dict) or not isinstance(ex, list):
        raise BuildError("exercises.py must define CHAPTER (dict) and EX (list)")
    errs = [f"CHAPTER: missing {k}" for k in REQUIRED_CHAPTER if k not in ch]
    for i, e in enumerate(ex, 1):
        old = [k for k in OLD_TEXT_FIELDS if k in e]
        if old:
            errs.append(f"EX {i} ({e.get('cls', '?')}): {' and '.join(old)} are no longer supported - the question "
                        "is composed from represents_he/en, desc_he/en and reqs_he/en "
                        "(unit4_shared.md 4.10; tools/README.md, writing4)")
            continue
        errs += [f"EX {i}: missing {k}" for k in REQUIRED_EX if k not in e]
        if e.get("level") not in (1, 2, 3):
            errs.append(f"EX {i}: level must be 1, 2 or 3")
    if errs:
        raise BuildError("\n".join(errs))
    return ch, ex


# ── Java ──

def run_java(files, main_cls):
    """files: {name: content}. Returns (compiled, output or compiler errors)."""
    with tempfile.TemporaryDirectory() as d:
        for name, content in files.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(content)
        c = subprocess.run(["javac", "-encoding", "UTF-8"] + sorted(files), cwd=d,
                           capture_output=True, text=True, env=JAVA_ENV)
        if c.returncode:
            return False, c.stderr.strip()
        r = subprocess.run(["java", "-cp", d, main_cls], cwd=d, capture_output=True, text=True,
                           env=JAVA_ENV, timeout=30)
        return True, (r.stdout + (("\n[stderr]\n" + r.stderr) if r.stderr.strip() else "")).rstrip("\n")


DOC_CHECK_SRC = open(os.path.join(HERE, "DocCheck.java"), encoding="utf-8").read()
DOC_HEADER = "Documentation of "


def split_doc(out):
    """The output of a run: (the lines of the steps, the DocCheck lines)."""
    lines = out.split("\n")
    k = next((i for i, line in enumerate(lines) if line.startswith(DOC_HEADER)), None)
    if k is None:
        return out, []
    return "\n".join(lines[:k]), lines[k + 1:]


STATIC_FIELD = re.compile(r"^(\s*)private (?!static\b|final\b)(?=[\w<>\[\], ]+ _\w+\s*[;=])", re.M)


def static_fields(src):
    """The solution with every private field static, or None when it has no field."""
    out, n = STATIC_FIELD.subn(r"\1private static ", src)
    return out if n else None


def javadoc_check(cls, src):
    """javadoc -Xdoclint on the solution (closed_questions.md 5.1): no warnings, no errors."""
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, cls + ".java"), "w", encoding="utf-8") as f:
            f.write(src)
        r = subprocess.run(["javadoc", "-quiet", "-Xdoclint:all,-missing", "-author", "-version",
                            "-encoding", "UTF-8", "-d", os.path.join(d, "doc"), cls + ".java"],
                           cwd=d, capture_output=True, text=True, env=JAVA_ENV)
        out = (r.stdout + r.stderr).strip()
        if r.returncode or out:
            return [f"javadoc -Xdoclint: {line}" for line in out.split("\n") if line.strip()] or \
                   [f"javadoc failed (exit {r.returncode})"]
    return []


def touches(expr, names, cls):
    """Does a step use one of the new methods (or a new constructor)?"""
    return any(re.search(rf"\.{n}\s*\(" if n != cls else rf"\bnew\s+{n}\s*\(", expr) for n in names)


def mutators(src, cls):
    """The public methods that return a value and also change a field - directly or through
    another method of the class. A check that calls one is computed twice in the run file
    (once printed, once compared), so the field changes twice."""
    _, _, ms, _, _ = javaparse.members(src)
    fields = [m.name for m in ms if m.kind in ("field", "constant")]
    methods = [m for m in ms if m.is_block and not m.is_constructor(cls)]
    assign = re.compile(r"(?:\+\+|--)\s*(?:\w+\.)?(?:%s)\b|\b(?:%s)\s*(?:[-+*/%%]?=(?!=)|\+\+|--)"
                        % ("|".join(map(re.escape, fields)), "|".join(map(re.escape, fields)))) if fields else None
    changes = {m.name for m in methods if assign and assign.search(code_only(m.code.split("{", 1)[1]))}
    grown = True
    while grown:                          # through another method of the class
        grown = False
        for m in methods:
            body = code_only(m.code.split("{", 1)[1])
            if m.name not in changes and any(re.search(rf"\b{re.escape(n)}\s*\(", body) for n in changes):
                changes.add(m.name)
                grown = True
    return {m.name for m in methods if m.public and m.name in changes and m.return_type(cls) not in (None, "void")}


def check_run(out, steps, want_pass, new_names=None, cls=None):
    """Compare a run with the steps. want_pass: True (solution) / None (skeleton).
    new_names (a continuation): only a check of a new method must fail in the skeleton;
    the given part of the class already works."""
    errs = []
    lines = out.split("\n") if out else []
    if len(lines) != len(steps):
        return [f"{len(lines)} output lines, {len(steps)} steps expected:\n{out}"]
    for line, step in zip(lines, steps):
        lab = tester.label(step)
        if not tester.is_check(step):
            if line != lab:
                errs.append(f"printed {line!r}, expected {lab!r}")
            continue
        if not line.startswith(lab + "    Actual: "):
            errs.append(f"line {line!r} does not start with {lab!r}")
        passed = line.endswith("    V PASS")
        if not passed and not line.endswith("    X FAIL"):
            errs.append(f"no PASS/FAIL at the end of {line!r}")
        if want_pass and not passed:
            errs.append(f"the solution fails: {line}")
        if want_pass is None and passed and step[1] not in javaparse.DEFAULT_LITERALS:
            if new_names is None or touches(step[0], new_names, cls):
                errs.append(f"the skeleton passes a check that should fail: {line}")
    return errs


# ── content checks ──

def code_only(src):
    """Java without comments and string/char literals (for searching constructs)."""
    return re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])+\'', " ", src, flags=re.S)


def java_checks(name, src):
    errs = []
    if HEB.search(src):
        errs.append(f"{name}: Hebrew in a Java file")
    code = code_only(src)
    for ln in code.split("\n"):
        s = ln.strip()
        if re.match(r"(\}\s*)?(if|else)\b", s) and not s.endswith("{"):
            errs.append(f"{name}: if/else without braces: {s!r}")
    for pat, what in [(r"\bfor\s*\(|\bwhile\s*\(|\bdo\s*\{", "a loop"), (r"\bnull\b", "null"),
                      (r"\bRandom\b", "Random"), (r"Math\s*\.\s*round", "Math.round"),
                      (r"\bextends\b|\bimplements\b", "inheritance"),
                      (r"\bthrow\b|\btry\b|\bcatch\b|\bthrows\b", "exceptions")]:
        if re.search(pat, code):
            errs.append(f"{name}: {what} is not allowed in unit 4")
    if re.search(r"\[", code.replace("String [] args", "")):
        errs.append(f"{name}: arrays are not allowed in unit 4")
    if "main(" in code and "public static void main(String [] args)" not in src:
        errs.append(f"{name}: main must be 'public static void main(String [] args)'")
    return errs


def class_checks(name, src, cls):
    errs = []
    try:
        c, header, ms, tail, footer = javaparse.members(src)
    except javaparse.JavaError as e:
        return [f"{name}: {e}"]
    if c != cls:
        errs.append(f"{name}: the class is {c}, expected {cls}")
    for m in ms:
        what = m.signature()
        if not ({"public", "private"} & set(m.mods)):
            errs.append(f"{name}: '{what}' must be public or private")
        if m.kind == "constant":
            if not (m.public and re.fullmatch(r"[A-Z][A-Z0-9_]*", m.name)):
                errs.append(f"{name}: constant '{what}' must be public static final, in capitals")
        elif m.kind == "field":
            fname = m.name
            if "static" in m.mods:
                errs.append(f"{name}: static field '{what}' (only constants may be static)")
            if "private" not in m.mods or not fname.startswith("_"):
                errs.append(f"{name}: field '{what}' must be private and start with _")
        else:
            params = m.head[m.head.find("(") + 1:m.head.rfind(")")]
            for p in filter(None, (x.strip() for x in params.split(","))):
                if p.split()[-1].startswith("_"):
                    errs.append(f"{name}: parameter '{p}' starts with _")
    return errs


def compose(e, cls, write, lang):
    """The question text of an exercise: 'The class X represents ...', the description, the
    heading and the numbered requirements. he: HTML for the page; en: the run file comment."""
    heading = HEADING[lang]["write" if write else "complete"]
    if lang == "he":
        desc = e["desc_he"].strip()
        if desc and not desc.startswith("<"):
            desc = f"<p>{desc}</p>"
        return "\n".join([f'<p>המחלקה <code dir="ltr">{cls}</code> מייצגת {e["represents_he"].strip()}.</p>']
                         + ([desc] if desc else []) + [f"<p>{heading}</p>", "<ol>"]
                         + [f"<li>{r.strip()}</li>" for r in e["reqs_he"]] + ["</ol>"])
    parts = [f"The class {cls} represents {e['represents_en'].strip()}."]
    if e["desc_en"].strip():
        parts.append(e["desc_en"].strip())
    parts.append(heading)
    parts.append("\n".join(f"{k}. {' '.join(r.split())}" for k, r in enumerate(e["reqs_en"], 1)))
    return "\n\n".join(parts)


def wording_checks(tag, e, cls):
    """The fields of the question (unit4_shared.md 4.10)."""
    errs = []
    for k in ("reqs_he", "reqs_en"):
        if not isinstance(e[k], (list, tuple)) or not e[k] or not all(isinstance(r, str) and r.strip() for r in e[k]):
            errs.append(f"{tag}: {k} must be a list of at least one requirement")
    if not errs and len(e["reqs_he"]) != len(e["reqs_en"]):
        errs.append(f"{tag}: reqs_he has {len(e['reqs_he'])} requirements, reqs_en {len(e['reqs_en'])}")
    for k in ("represents_he", "represents_en"):
        v = e[k].strip()
        if not v:
            errs.append(f"{tag}: {k} is empty")
        elif v.endswith("."):
            errs.append(f"{tag}: {k} ends with a point (the tool adds it)")
        if re.search(rf"\b{re.escape(cls)}\b", v):
            errs.append(f"{tag}: {k} contains the class name (the tool writes 'The class {cls} represents')")
    for k in ("represents_en", "desc_en"):
        if HEB.search(e[k]):
            errs.append(f"{tag}: Hebrew in {k}")
    for n, r in enumerate(e["reqs_en"] if isinstance(e["reqs_en"], (list, tuple)) else [], 1):
        if HEB.search(r):
            errs.append(f"{tag}: Hebrew in reqs_en {n}")
    errs += text_checks(f"{tag} represents_he", e["represents_he"])
    errs += text_checks(f"{tag} desc_he", e["desc_he"])
    for n, r in enumerate(e["reqs_he"] if isinstance(e["reqs_he"], (list, tuple)) else [], 1):
        errs += text_checks(f"{tag} reqs_he {n}", r)
    return errs


# a Hebrew prefix with a hyphen attached to an operator (also inside <code>): ו-%, ב-<code>==</code>
HYPHEN_OP = ar_checks.HYPHEN_OP_HE


def text_checks(label, text):
    errs = []
    if INVISIBLE.search(text):
        errs.append(f"{label}: invisible direction marks in the question text (use <code dir=\"ltr\">)")
    plain = re.sub(r"<(code|pre)\b[^>]*>.*?</\1>", " ", text, flags=re.S)
    plain = re.sub(r"<[^>]+>", " ", plain)
    for w in re.findall(r"[A-Za-z][A-Za-z0-9_.()]*", plain):
        errs.append(f"{label}: Latin text outside <code>: {w!r}")
    if re.search(r"(^|[\s(])-\d", plain):
        errs.append(f"{label}: a negative number in the text: write 'מינוס 5'")
    for m in HYPHEN_OP.finditer(text):
        errs.append(f"{label}: a hyphen attached to an operator ({html.unescape(re.sub(r'<[^>]+>', '', m.group()))!r})"
                    " - write a space after the hyphen: 'ה- %'")
    return errs


# ── build ──

def build(folder):
    folder = os.path.abspath(folder)
    ch, exs = load(folder)
    chapter_dir = os.path.dirname(folder)
    errors, report, built, static_jobs, example_jobs = [], [], [], [], []
    seen = {}
    for i, e in enumerate(exs, 1):
        cls = e["cls"]
        tag = f"{cls}"
        user = cls + "User"
        if cls in FORBIDDEN_NAMES:
            errors.append(f"{tag}: the name {cls} is not allowed (unit4_shared.md 4.1)")
        if cls in seen:
            errors.append(f"{tag}: the class appears twice in the chapter")
        seen[cls] = True
        src_dir = os.path.join(folder, "src", cls)
        sol_path = os.path.join(src_dir, cls + ".java")
        if not os.path.isfile(sol_path):
            errors.append(f"{tag}: missing {os.path.relpath(sol_path, folder)}")
            continue
        extra = sorted(f for f in os.listdir(src_dir) if f.endswith(".java") and f != cls + ".java")
        if extra:
            errors.append(f"{tag}: given classes ({', '.join(extra)}) are not supported yet (stage 4.7)")
            continue
        sol = open(sol_path, encoding="utf-8").read()
        story = e.get("story")
        prev_path = os.path.join(folder, "prev", f"{story}.java") if story else None
        continuation = bool(story) and ch["chapter"] not in FIRST_STAGE_CHAPTERS
        if continuation and not os.path.isfile(prev_path):
            errors.append(f"{tag}: a continuation question needs {os.path.relpath(prev_path, folder)} "
                          f"(git show <branch of the previous chapter>:units/unit4/<N.X>/stories/{story}.java)")
            continue
        steps = e["steps"]
        examples = e.get("examples", [])
        if any(not isinstance(x, int) or not 0 <= x < len(steps) for x in examples):
            errors.append(f"{tag}: examples must be step indexes")
            continue
        if any(a >= b for a, b in zip(examples, examples[1:])):
            errors.append(f"{tag}: examples must be in increasing order (the page shows them as written, "
                          f"and they run in the order of steps): {examples}")
        if tester.n_checks(steps) == 0:
            errors.append(f"{tag}: no checks in steps")
        for s in steps:
            if "._" in (s[0] if tester.is_check(s) else s):
                errors.append(f"{tag}: a step uses a field ({tester.label(s)}): only the public interface")
        new_names, old_variants, doc_members = None, [], []
        jdoc = e.get("javadoc", False)
        given_code = e.get("code") == "given"
        if e.get("code") not in (None, "given"):
            errors.append(f'{tag}: code must be "given" (or left out)')
            continue
        if given_code and (not jdoc or continuation):
            errors.append(f'{tag}: code="given" is for a class that is not a continuation, with javadoc '
                          "(the student writes only the comments)")
            continue
        if e.get("helpers", False) not in (False, True, "declare"):
            errors.append(f"{tag}: helpers must be False, True or \"declare\"")
            continue
        try:
            if continuation:
                prev = open(prev_path, encoding="utf-8").read()
                changed = e.get("changed", ())
                skel, new_names, perr = javaparse.continuation(prev, sol, e["level"], e.get("constants", True),
                                                               e.get("helpers", False), changed=changed,
                                                               javadoc=jdoc)
                errors += [f"{tag}: {x}" for x in perr]
                if perr:
                    continue
                # the solution in the layout of the skeleton: this is what is run and handed over
                sol = javaparse.continuation(prev, sol, 1, fill=True, changed=changed, javadoc=jdoc)[0]
                # for each changed member: the solution with that member's old code from prev
                old_variants = []
                for sig in changed:
                    old_m, new_m = javaparse.find_member(prev, sig), javaparse.find_member(sol, sig)
                    old_variants.append((sig, sol.replace(new_m.code, old_m.code, 1)))
                if not new_names and not changed and not jdoc:
                    errors.append(f"{tag}: the solution adds no public method to prev and changes nothing")
                elif not new_names:
                    pass
                elif not any(tester.is_check(st) and touches(st[0], new_names, cls) for st in steps):
                    errors.append(f"{tag}: no check uses a new method ({', '.join(sorted(new_names))})")
            elif given_code:
                skel = sol                        # the code is given: only the JavaDoc is the exercise
            else:
                skel = javaparse.skeleton(sol, e["level"], e.get("constants", True), e.get("helpers", False))
            if jdoc:
                # JavaDoc is the exercise: TODO lines in its place (what came with prev stays)
                given = set()
                if continuation:
                    _, p_header, p_ms, _, _ = javaparse.members(prev)
                    given = {m.short_sig() for m in p_ms if javaparse.has_javadoc(m.comment)}
                    given |= {"class"} if javaparse.class_doc(p_header) else set()
                all_keys = javaparse.doc_keys(sol, cls)
                if jdoc is True:
                    todo = [k for k in all_keys if k not in given]
                else:
                    # javadoc=[...]: only these with TODO; the others show the solution's JavaDoc
                    todo = [javaparse.norm_sig(k) for k in jdoc]
                    bad = [k for k in todo if k not in all_keys]
                    if bad:
                        raise javaparse.JavaError(
                            f"javadoc: {', '.join(bad)} - not a documented member "
                            f"(members: {', '.join(all_keys)})")
                    bad = [k for k in todo if k in given]
                    if bad:
                        raise javaparse.JavaError(f"javadoc: {', '.join(bad)} - its JavaDoc came with prev")
                    skel = javaparse.copy_docs(skel, sol, [k for k in all_keys if k not in todo])
                skel = javaparse.javadoc_todo(skel, [k for k in all_keys if k not in todo])
                doc_members = todo
            iface = javaparse.interface(sol)
            stub = javaparse.interface_stub(sol)
            changing = mutators(sol, cls)
            for st in steps:
                if not tester.is_check(st):
                    continue
                for n in sorted(changing):
                    if re.search(rf"\.{re.escape(n)}\s*\(", st[0]):
                        errors.append(f"{tag}: the check '{tester.label(st)}' calls {n}(), which returns a value "
                                      "and also changes a field - the run file computes a checked expression "
                                      "twice. Save the result in a variable in a statement step "
                                      f"(int r = ....{n}(...);) and check the variable")
        except javaparse.JavaError as x:
            errors.append(f"{tag}: {x}")
            continue
        title_en = f"{ch['topic_en']} – {e['title_en']}"
        werr = wording_checks(tag, e, cls)
        errors += werr
        if werr:
            continue
        write = e["level"] == 3 and not continuation and not given_code
        text_he = compose(e, cls, write, "he")
        user_src = tester.user_file(user, title_en, compose(e, cls, write, "en"), iface, steps, examples,
                                    doc_check=(cls, doc_members) if doc_members else None)
        errors += java_checks(cls + ".java", sol) + java_checks(user + ".java", user_src)
        errors += class_checks(cls + ".java", sol, cls)
        for word in ch.get("forbidden", []):
            if re.search(rf"\b{re.escape(word)}\b", code_only(sol)):
                errors.append(f"{tag}: '{word}' is beyond the chapter (CHAPTER forbidden)")
        for pat in ch.get("forbidden_re", []):
            m = re.search(pat, code_only(sol))
            if m:
                errors.append(f"{tag}: '{m.group()}' is beyond the chapter (CHAPTER forbidden_re {pat!r})")
        if jdoc or e.get("docpage"):
            errors += [f"{tag}: {x}" for x in javaparse.javadoc_missing(sol)]
            errors += [f"{tag}: {x}" for x in javadoc_check(cls, sol)]

        # Java runs (with DocCheck.java when the documentation is checked)
        extra = {"DocCheck.java": DOC_CHECK_SRC} if doc_members else {}
        ok, out = run_java({cls + ".java": sol, user + ".java": user_src, **extra}, user)
        if not ok:
            errors.append(f"{tag}: the solution does not compile with the run file:\n{out}")
            continue
        out, doc_lines = split_doc(out)
        errors += [f"{tag}: {x}" for x in check_run(out, steps, True)]
        errors += [f"{tag}: the solution fails a documentation check: {d.strip()}"
                   for d in doc_lines if not d.endswith("    V PASS")]
        sol_out = out
        # the examples alone, in order: the question must be understood from them
        shown = sorted(set(examples))
        if shown:
            ex_steps = [steps[i] for i in shown]
            ex_user = tester.user_file(user, title_en, "", iface, ex_steps, list(range(len(ex_steps))))
            example_jobs.append((tag, shown, ex_steps, {cls + ".java": sol, user + ".java": ex_user}, user))
        needs_tostring = (any(m.name == "toString" and m.public and m.is_block for m in javaparse.members(sol)[2])
                          and (not continuation or "toString" in (new_names or ())
                               or any(javaparse.norm_sig(c) == "toString()" for c in changed)))
        if needs_tostring and not any(".toString(" in tester.label(steps[i]) for i in shown):
            errors.append(f"{tag}: the question asks for toString, and no example line shows it - "
                          "add a check of toString() to examples")
        static_sol = static_fields(sol)
        if static_sol:
            static_jobs.append((tag, {cls + ".java": static_sol, user + ".java": user_src, **extra}, user))
        if e["level"] in (1, 2) or given_code:
            ok, out = run_java({cls + ".java": skel, user + ".java": user_src, **extra}, user)
            if not ok:
                errors.append(f"{tag}: the skeleton does not compile with the run file:\n{out}")
            else:
                out, doc_lines = split_doc(out)
                if given_code:                    # the code works: every check passes already
                    errors += [f"{tag}: the skeleton (given code): {x}" for x in check_run(out, steps, True)]
                else:
                    errors += [f"{tag}: {x}" for x in check_run(out, steps, None, new_names, cls)]
                errors += [f"{tag}: the skeleton passes a documentation check: {d.strip()}"
                           for d in doc_lines if not d.endswith("    X FAIL")]
        else:
            ok, out = run_java({cls + ".java": stub, user + ".java": user_src, **extra}, user)
            if not ok:
                errors.append(f"{tag}: the run file does not compile against the interface:\n{out}")
        for sig, variant in (old_variants if continuation else []):
            ok, out = run_java({cls + ".java": variant, user + ".java": user_src, **extra}, user)
            if not ok:
                errors.append(f"{tag}: the solution with the old '{sig}' of prev does not compile:\n{out}")
            elif "X FAIL" not in split_doc(out)[0]:
                errors.append(f"{tag}: changed '{sig}': no check fails with its old code from prev "
                              "(add a check of the new behaviour)")
        kind = " (continuation of prev)" if continuation else " (story, first stage)" if story else ""
        report.append(f"{tag}{kind}: level {e['level']}, {tester.n_checks(steps)} checks, solution V PASS, "
                      + ("skeleton = the solution's code with JavaDoc TODO lines (checks V PASS)" if given_code
                         else "skeleton = prev with JavaDoc TODO lines" if continuation and jdoc and not new_names
                         and not old_variants else "skeleton X FAIL" if e["level"] < 3
                         else "run file compiles against the interface")
                      + (", JavaDoc complete, javadoc -Xdoclint clean" if jdoc else "")
                      + (f", DocCheck: {len(doc_members)} members (solution V PASS, skeleton X FAIL)"
                         if doc_members else ""))
        built.append(dict(ex=e, cls=cls, user=user, sol=sol, skel=skel, user_src=user_src, text_he=text_he,
                          iface=iface, out=sol_out, continuation=continuation, doc=bool(doc_members),
                          write=write))
    # a likely mistake must be caught: the solution with static fields (in parallel, at the end)
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as pool:
        for (tag, shown, ex_steps, files, user), (ok, out) in zip(
                example_jobs, pool.map(lambda j: run_java(j[3], j[4]), example_jobs)):
            where = f"{tag}: the example lines alone (steps {', '.join(map(str, shown))})"
            if not ok:
                lines = out.split("\n")
                first = next((ln.split("error:", 1)[1].strip() for ln in lines if "error:" in ln), out.strip()[:200])
                sym = next((ln.strip() for ln in lines if ln.strip().startswith("symbol:")), "")
                first += f" ({sym})" if sym else ""
                errors.append(f"{where} do not compile - a line that creates or changes an object is "
                              f"missing from examples: {first}")
                continue
            errors += [f"{where}: {x}" for x in check_run(split_doc(out)[0], ex_steps, True)]
        for (tag, files, user), (ok, out) in zip(static_jobs,
                                                 pool.map(lambda j: run_java(j[1], j[2]), static_jobs)):
            out = split_doc(out)[0] if ok else out
            if ok and "X FAIL" not in out and "V PASS" in out and "[stderr]" not in out:
                errors.append(f"{tag}: every check passes when the fields are static (a likely mistake) - "
                              "add a check that reads the first object again at the end of steps")
    if errors:
        raise BuildError("\n".join(errors))

    # write
    out_dir = os.path.join(folder, "build")
    for sub in ("skeletons", "solutions"):
        shutil.rmtree(os.path.join(out_dir, sub), ignore_errors=True)
        os.makedirs(os.path.join(out_dir, sub))
    built.sort(key=lambda b: b["ex"]["level"])           # page order: by level (stable)
    questions = []
    for b in built:
        e = b["ex"]
        doc = {"DocCheck": DOC_CHECK_SRC} if b["doc"] else {}
        for sub, files in (("skeletons", {b["cls"]: b["skel"], b["user"]: b["user_src"], **doc}),
                           ("solutions", {b["cls"]: b["sol"], b["user"]: b["user_src"], **doc})):
            for name, content in files.items():
                with open(os.path.join(out_dir, sub, name + ".java"), "w", encoding="utf-8") as f:
                    f.write(content)
        questions.append(dict(
            cls=b["cls"], user=b["user"], level=e["level"], story=e.get("story"),
            topic=ch["topic_he"], topic_en=ch["topic_en"], title=e["title_he"], title_en=e["title_en"],
            text=b["text_he"], iface=b["iface"] if e.get("interface", True) else [],
            examples=[tester.label(e["steps"][i]) for i in e.get("examples", [])],
            files=[(b["cls"] + ".java", b["skel"]), (b["user"] + ".java", b["user_src"])]
            + ([("DocCheck.java", DOC_CHECK_SRC)] if b["doc"] else []),
            docpage=javaparse.doc_model(b["sol"]) if e.get("docpage") else None,
            doc_check=b["doc"], continuation=b["continuation"], first_stage=bool(e.get("story")) and not b["continuation"]))
    base = f"{ch['keyword']}_{ch['chapter']}_codeQ"
    html_path = os.path.join(out_dir, base + "_heb.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(page.page(ch["chapter"], questions, "he"))
    arabic = arabic_page(folder, ch, built, questions, os.path.join(out_dir, base + "_ar.html"))
    md = [f"# פרק {ch['chapter']} ({ch['keyword']}) — פתרונות עזר לשאלות הכתיבה", "",
          "**לא עולה למאגר הפרסום.**", ""]
    for n, b in enumerate(built, 1):
        md += [f"## שאלה {n} – {b['ex']['title_he']} (`{b['cls']}`, רמה {b['ex']['level']})", "",
               "```java", b["sol"].rstrip(), "```", "", "פלט אמיתי של `" + b["user"] + "`:", "",
               "```", b["out"], "```", ""]
    md_path = os.path.join(out_dir, base + "_solutions.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    stories = []
    for b in built:
        story = b["ex"].get("story")
        if story:
            if story != b["cls"]:
                raise BuildError(f"{b['cls']}: story {story} — the story class must have the story's name")
            d = os.path.join(chapter_dir, "stories")
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, story + ".java"), "w", encoding="utf-8") as f:
                f.write(b["sol"])
            stories.append(story)
    return report, html_path, md_path, stories, arabic


def compose_ar(ar, write):
    """The Arabic question text, from exercises_ar.json, in the structure of compose(.., "he")."""
    desc = ar["desc"].strip()
    if desc and not desc.startswith("<"):
        desc = f"<p>{desc}</p>"
    heading = page.STRINGS["ar"]["heading"]["write" if write else "complete"]
    return "\n".join([f"<p>{ar['represents'].strip()}</p>"] + ([desc] if desc else [])
                     + [f"<p>{heading}</p>", "<ol>"] + [f"<li>{r.strip()}</li>" for r in ar["reqs"]] + ["</ol>"])


def arabic_page(folder, ch, built, questions, path):
    """When exercises_ar.json exists: the Arabic page, the same as the Hebrew one but its text.
    A question without a translation, with Hebrew that changed since, or with an error in its
    translation: the Arabic page is not written (an older one is removed) and they are listed.
    Returns None (no translations), {"path": ...} or {"problems": [...]}."""
    src = os.path.join(folder, "exercises_ar.json")
    if not os.path.isfile(src):
        return None
    import json
    try:
        done = json.load(open(src, encoding="utf-8")).get("questions", {})
    except (json.JSONDecodeError, AttributeError) as x:
        done, problems = {}, [f"exercises_ar.json cannot be read: {x}"]
    else:
        problems = []
    topic = page.STRINGS["ar"]["topics"].get(ch["chapter"])
    if topic is None:
        problems.append(f"no Arabic topic for chapter {ch['chapter']} (page.py, STRINGS['ar']['topics'])")
    ar_questions = []
    for b, q in zip(built, questions):
        cls, e = b["cls"], b["ex"]
        ar = done.get(cls)
        if ar is None:
            problems.append(f"{cls}: not translated")
            continue
        if ar.get("hash") != ar_checks.he_hash(e, cls):
            problems.append(f"{cls}: the Hebrew changed since the translation")
            continue
        errs = ar_checks.check(ar_checks.hebrew(e, cls), ar, cls)
        if errs:
            problems += errs
            continue
        ar_questions.append(dict(q, title=ar["title"], topic=topic, text=compose_ar(ar, b["write"])))
    if problems:
        if os.path.isfile(path):
            os.remove(path)                       # an older Arabic page would not match the Hebrew one
        return {"problems": problems}
    with open(path, "w", encoding="utf-8") as f:
        f.write(page.page(ch["chapter"], ar_questions, "ar"))
    return {"path": path}


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if len(sys.argv) == 2 else 2)
    try:
        report, html_path, md_path, stories, arabic = build(sys.argv[1])
    except BuildError as e:
        print("ERRORS — nothing written:\n" + "\n".join("  " + l for l in str(e).split("\n")))
        sys.exit(1)
    print("\n".join(report))
    print(f"\npage:      {html_path}")
    if arabic and "path" in arabic:
        print(f"arabic:    {arabic['path']}")
    elif arabic:
        print("arabic:    NOT WRITTEN (the Hebrew page is) - run tools/writing4/translate_codeQ.py, or fix "
              "exercises_ar.json:\n" + "\n".join("             " + x for x in arabic["problems"]))
    print(f"solutions: {md_path}")
    if stories:
        print("stories:   " + ", ".join(f"../stories/{s}.java" for s in stories))
    print("ALL OK")


if __name__ == "__main__":
    main()
