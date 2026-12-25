"""
build.py — the writing exercises of a unit 4 chapter: skeletons, run files, Java checks,
the Hebrew page, the reference solutions and the story files. No browser, no API.

    python3 tools/writing4/build.py units/unit4/4.1/writing

The folder holds:
    exercises.py              CHAPTER and EX (format below)
    src/<Class>/<Class>.java  the full solution of every exercise (one folder per exercise)
    prev/<Story>.java         a story class handed over by the previous chapter (from 4.2)
    given/<Name>.java         a class given to the student (from 4.7)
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
    same_result=["Ticket(int, int, int)"],  # members of changed that are only written in another way (the
                              # range check moves to a new private helper): no check can fail with
                              # the old code, and all of them must pass with it. The run file does not
                              # tell the student whether this was done
    base="Seat",              # 4.8, a continuation in which the student writes in two classes: new members
                              # also in the base class. prev/Seat.java as handed over, src/Seat/Seat.java
                              # with the new members. Its skeleton: prev and the new members with an empty
                              # body and their JavaDoc; in the interface after a line '// Seat'
    given_new={"Money": ["Money(Money)"]},  # 4.8: given/Money.java = the file handed over by the last
                              # chapter and these members; it is handed over to the next chapter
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
A question in which the student writes the test program (4.12, the key tester): testprog.py.
Exit code 0 when everything passes.
"""
import importlib.util
import html
import json
import hashlib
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
import testprog  # noqa: E402
import tester  # noqa: E402

FORBIDDEN_NAMES = {"Time", "Movie", "Backpack", "Event", "Flight", "User", "Tester", "EventUser",
                   "FlightUser", "TimeTester", "Plan", "Client", "Customer", "Account"}
FIRST_STAGE_CHAPTERS = {"4.1", "4.7"}   # a story starts here (4.7: the composite class)
REQUIRED_CHAPTER = ("keyword", "chapter", "topic_he", "topic_en")
REQUIRED_EX = ("cls", "level", "title_he", "title_en", "represents_he", "represents_en",
               "desc_he", "desc_en", "reqs_he", "reqs_en", "steps")
OLD_TEXT_FIELDS = ("text_he", "jd")
HEADING = {"he": {"complete": "השלימו את המחלקה לפי הדרישות הבאות:",
                  "write": "כתבו את המחלקה לפי הדרישות הבאות:",
                  "fix": "תקנו את המחלקה לפי הדרישות הבאות:"},
           "en": {"complete": "Complete the class according to the following requirements:",
                  "write": "Write the class according to the following requirements:",
                  "fix": "Correct the class according to the following requirements:"}}
GIVEN_EN = "The class {g} is given ({g}.java): use it, do not change it."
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
        errs += [f"EX {i}: missing {k}" for k in REQUIRED_EX if k not in e
                 and not (k == "steps" and e.get("tester"))]
        if e.get("level") not in (1, 2, 3):
            errs.append(f"EX {i}: level must be 1, 2 or 3")
    if errs:
        raise BuildError("\n".join(errs))
    return ch, ex


# ── Java ──

# many short runs: a light JVM (quick compiler only, one GC thread); the output is the same
JVM = ["-XX:TieredStopAtLevel=1", "-XX:+UseSerialGC"]
JVM_J = ["-J" + x for x in JVM]


def run_java(files, main_cls):
    """files: {name: content}. Returns (compiled, output or compiler errors)."""
    # only for test_writing4.py: a folder, new in every run of the test, where the result of a run
    # is kept, so that builds with exactly the same files do not run them again. Never set in a real build
    cache = os.environ.get("WRITING4_TEST_CACHE")
    if not cache:
        return _run_java(files, main_cls)
    key = hashlib.sha256(json.dumps([main_cls, sorted(files.items())]).encode()).hexdigest()
    path = os.path.join(cache, key)
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            return tuple(json.load(f))
    result = _run_java(files, main_cls)
    with tempfile.NamedTemporaryFile("w", dir=cache, delete=False, encoding="utf-8") as f:
        json.dump(result, f)
    os.replace(f.name, path)               # whole or not at all: builds run at the same time
    return result


def _run_java(files, main_cls):
    with tempfile.TemporaryDirectory() as d:
        for name, content in files.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(content)
        c = subprocess.run(["javac", *JVM_J, "-encoding", "UTF-8"] + sorted(files), cwd=d,
                           capture_output=True, text=True, env=JAVA_ENV)
        if c.returncode:
            return False, c.stderr.strip()
        r = subprocess.run(["java", *JVM, "-cp", d, main_cls], cwd=d, capture_output=True, text=True,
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
        r = subprocess.run(["javadoc", *JVM_J, "-quiet", "-Xdoclint:all,-missing", "-author", "-version",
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


def given_classes(folder, chapter_dir, e, cls):
    """The given classes of an exercise (given=["Seat"]): {name: source} from given/<Name>.java,
    one place for the chapter. A story base class must be the same as the file handed over by
    the last earlier chapter (../<N.X>/stories/<Name>.java). Returns (sources, errors)."""
    names = e.get("given", [])
    if not isinstance(names, (list, tuple)) or not all(isinstance(g, str) for g in names):
        return {}, ['given must be a list of class names, such as ["Seat"]']
    out, errs = {}, []
    added = e.get("given_new", {})
    if not isinstance(added, dict) or not all(isinstance(v, (list, tuple)) and v for v in added.values()):
        return {}, ['given_new must be {"Money": ["Money(Money)"]}']
    errs += [f"given_new: {g} is not in given" for g in added if g not in names]
    for g in names:
        path = os.path.join(folder, "given", g + ".java")
        if g == cls:
            errs.append(f"given: {g} is the class of the exercise")
            continue
        if not os.path.isfile(path):
            errs.append(f"given: missing {os.path.relpath(path, folder)}")
            continue
        src = open(path, encoding="utf-8").read()
        if not re.search(rf"^public\s+class\s+{re.escape(g)}\b", src, re.M):
            errs.append(f"given/{g}.java: no 'public class {g}'")
            continue
        story = handed_over(chapter_dir, g)
        if g in added:
            errs += [f"given/{g}.java: {x}" for x in
                     given_new_errors(src, story and open(story, encoding="utf-8").read(), added[g],
                                      story and os.path.relpath(story, folder))]
        elif story and open(story, encoding="utf-8").read() != src:
            errs.append(f"given/{g}.java differs from {os.path.relpath(story, folder)} (the story base class: "
                        "the file handed over, unchanged; members added in this chapter are declared in given_new)")
        out[g] = src
    show = e.get("given_show", {})
    for g, sigs in (show.items() if isinstance(show, dict) else []):
        if g not in names:
            errs.append(f"given_show: {g} is not in given")
        if g not in out:
            continue
        known = {m.short_sig() for m in javaparse.members(out[g])[2] if m.public}
        bad = [x for x in sigs if javaparse.norm_sig(x) not in known]
        if bad:
            errs.append(f"given_show {g}: {', '.join(bad)} - not a public member (members: {', '.join(sorted(known))})")
    return out, errs


def given_new_errors(src, before, sigs, before_name):
    """given_new: is src exactly the file handed over (before) and the members sigs? The new members
    are taken out of src, with their comments, and the rest must be the same text."""
    if not before:
        return ["given_new: no file handed over by an earlier chapter to compare with (leave given_new out)"]
    sigs = [javaparse.norm_sig(x) for x in sigs]
    try:
        had = {m.short_sig() for m in javaparse.members(before)[2]}
        ms = {m.short_sig(): m for m in javaparse.members(src)[2]}
    except javaparse.JavaError as x:
        return [str(x)]
    errs = [f"given_new: {x} is not in the file" for x in sigs if x not in ms]
    errs += [f"given_new: {x} is already in {before_name}" for x in sigs if x in had]
    # the order of a class: constants, fields, constructors, methods - a new constructor after the last one
    name = javaparse.members(src)[0]
    blocks = [m for m in javaparse.members(src)[2] if m.is_block]
    ctors = [m.is_constructor(name) for m in blocks]
    for k, m in enumerate(blocks):
        if m.short_sig() in sigs and ctors[k]:
            old_after = any(ctors[j] and blocks[j].short_sig() not in sigs for j in range(k + 1, len(blocks)))
            if old_after or not all(ctors[:k]):
                errs.append(f"given_new: the constructor {m.short_sig()} must come right after the last constructor "
                            "(the order: constants, fields, constructors, methods)")
    if errs:
        return errs
    rest = src
    for x in sigs:
        whole = ((ms[x].comment.strip("\n") + "\n") if ms[x].comment.strip() else "") + ms[x].code.strip("\n")
        if rest.count(whole) != 1:
            return [f"given_new: {x} cannot be told apart in the file"]
        rest = rest.replace(whole, "", 1)
    flat = lambda t: [ln.rstrip() for ln in t.split("\n") if ln.strip()]  # noqa: E731
    if flat(rest) != flat(before):
        return [f"differs from {before_name} in more than the members of given_new ({', '.join(sigs)})"]
    return []


def base_class(folder, chapter_dir, e, cls):
    """base="Seat" (4.8): the student also writes new members in the base class.
    Returns (dict(name, prev, sol, skel, new), errors); sol in the layout of the skeleton."""
    name = e["base"]
    if not isinstance(name, str) or name == cls:
        return None, ["base must be the name of another class, such as \"Seat\""]
    prev_path = os.path.join(folder, "prev", name + ".java")
    sol_path = os.path.join(folder, "src", name, name + ".java")
    errs = [f"base: missing {os.path.relpath(p, folder)}" for p in (prev_path, sol_path) if not os.path.isfile(p)]
    if name in e.get("given", []):
        errs.append(f"base: {name} is also in given")
    if errs:
        return None, errs
    prev, sol = (open(p, encoding="utf-8").read() for p in (prev_path, sol_path))
    story = handed_over(chapter_dir, name)
    if story and open(story, encoding="utf-8").read() != prev:
        errs.append(f"prev/{name}.java differs from {os.path.relpath(story, folder)} (the file handed over, unchanged)")
    skel, new_names, perr = javaparse.continuation(prev, sol, 1, given={name: sol})
    errs += [f"base {name}: {x}" for x in perr]
    if not perr and not new_names:
        errs.append(f"base {name}: src/{name}/{name}.java adds no public member to prev")
    if errs:
        return None, errs
    sol = javaparse.continuation(prev, sol, 1, fill=True)[0]
    have = {m.signature() for m in javaparse.members(prev)[2]}
    new = [m for m in javaparse.members(sol)[2] if m.signature() not in have]
    if javaparse.class_doc(javaparse.members(prev)[1]):       # a documented class: its new members too
        errs += [f"base {name}: {x}" for x in javaparse.javadoc_missing(sol) + javadoc_check(name, sol)]
    return dict(name=name, prev=prev, sol=sol, skel=skel, new=new), errs


def handed_over(chapter_dir, name):
    """stories/<name>.java of the last chapter before this one (../4.6/stories/Seat.java), or None."""
    unit, here = os.path.dirname(chapter_dir), os.path.basename(chapter_dir)
    key = lambda c: [int(x) for x in re.findall(r"\d+", c)]  # noqa: E731
    earlier = [c for c in os.listdir(unit) if re.fullmatch(r"\d+\.\d+", c) and key(c) < key(here)
               and os.path.isfile(os.path.join(unit, c, "stories", name + ".java"))] if re.fullmatch(r"\d+\.\d+", here) else []
    return os.path.join(unit, max(earlier, key=key), "stories", name + ".java") if earlier else None


def given_iface(src, show=None):
    """The interface lines of a given class (javaparse.interface), only the members in show."""
    _, _, ms, _, _ = javaparse.members(src)
    keep = {javaparse.norm_sig(x) for x in show} if show else None
    out = []
    for m in ms:
        if not m.public or (keep is not None and m.short_sig() not in keep):
            continue
        if m.kind == "constant":
            out.append(m.code.strip().rstrip(";"))
        elif m.kind == "method":
            out.append(m.signature())
    return out


def failed(out):
    """A run of the checks failed: an X FAIL, or it stopped with an exception."""
    steps = split_doc(out)[0]
    return "X FAIL" in steps or "[stderr]" in steps


def in_solution_order(sol, skel):
    """A focused question: the skeleton (made like a continuation, new members at the end) with
    the members in the order of the solution. A member of the solution that the skeleton does
    not declare is left out."""
    k = {m.short_sig(): m for m in javaparse.members(skel)[2]}
    out = sol
    for m in javaparse.members(sol)[2]:
        if m.short_sig() in k:
            out = out.replace(m.code, k[m.short_sig()].code, 1)
        else:
            whole = ((m.comment.rstrip("\n") + "\n") if m.comment.strip() else "") + m.code
            out = out.replace(whole, "", 1)
    out = re.sub(r"\n{3,}", "\n\n", out).replace("{\n\n\n", "{\n")
    return re.sub(r"\n\n+\}\s*$", "\n}\n", out)            # the last members left out: no blank line before }


def written_variants(sol, start, cls, given):
    """A focused question: for each member the student writes (in the solution, not in the start
    file), the solution with that member empty."""
    have = {m.short_sig() for m in javaparse.members(start)[2]}
    out = []
    for m in javaparse.members(sol)[2]:
        if m.is_block and m.short_sig() not in have:
            out.append((m.short_sig(), sol.replace(m.code, javaparse.empty_body(m, cls, given), 1)))
    return out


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


def object_methods(sol, prev, cls, classes):
    """The methods the student writes (not in prev) that return an object of another class of the
    question (getSeat): in the skeleton they return a default object."""
    have = {m.signature() for m in javaparse.members(prev)[2]} if prev else set()
    return [m for m in javaparse.members(sol)[2]
            if m.is_block and m.public and m.return_type(cls) in classes and m.signature() not in have]


def check_run(out, steps, want_pass, new_names=None, cls=None, objects=()):
    """Compare a run with the steps. want_pass: True (solution) / None (skeleton).
    objects: names of methods that return a default object in the skeleton (object_methods). Two
    default objects are equal, so a check with one of them that expects true may pass there
    (s.equals(t1.getSeat())); build() makes sure that another check fails when only it is empty.
    new_names (a continuation): only a check of a new method must fail in the skeleton;
    the given part of the class already works."""
    errs = []
    crashed = want_pass is None and "\n[stderr]\n" in "\n" + out
    if crashed:                       # the skeleton stopped (null from a given class): what it printed
        out = ("\n" + out).split("\n[stderr]\n")[0].strip("\n")
    lines = out.split("\n") if out else []
    if len(lines) != len(steps) and not (crashed and len(lines) < len(steps)):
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
            if step[1] == "true" and touches(step[0], objects, None):
                continue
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


def compose(e, cls, mode, lang):
    """The question text of an exercise: 'The class X represents ...', the description, the
    heading (mode: "complete", "write" or "fix") and the numbered requirements. he: HTML for the
    page (the given classes are shown by page.py); en: the run file comment."""
    heading = HEADING[lang][mode]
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
    parts += [GIVEN_EN.format(g=g) for g in e.get("given", [])]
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
        if w.rstrip(".") in ar_checks.LATIN_TERMS:
            continue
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
        if e.get("tester"):               # 4.12: the student writes the test program (testprog.py)
            b, terr, line = testprog.question(sys.modules[__name__], folder, chapter_dir, ch, e)
            errors += [f"{tag}: {x}" for x in terr]
            if b:
                report.append(line)
                built.append(b)
            continue
        src_dir = os.path.join(folder, "src", cls)
        sol_path = os.path.join(src_dir, cls + ".java")
        if not os.path.isfile(sol_path):
            errors.append(f"{tag}: missing {os.path.relpath(sol_path, folder)}")
            continue
        extra = sorted(f for f in os.listdir(src_dir) if f.endswith(".java") and f != cls + ".java")
        if extra:
            errors.append(f"{tag}: {', '.join(extra)} in src/{cls}/ - a given class goes in given/ "
                          f"(one place for the chapter) and in the exercise: given=[...]")
            continue
        given_src, gerr = given_classes(folder, chapter_dir, e, cls)
        errors += [f"{tag}: {x}" for x in gerr]
        if gerr:
            continue
        focused = bool(e.get("focused"))
        start_path = os.path.join(src_dir, "start", cls + ".java")
        if focused and e.get("story"):
            errors.append(f"{tag}: a focused question is not a story question")
            continue
        if focused and not os.path.isfile(start_path):
            errors.append(f"{tag}: a focused question needs {os.path.relpath(start_path, folder)} - the code "
                          "the student gets: the solution without the members to write, with the wrong code "
                          "of the members to correct (changed)")
            continue
        sol = open(sol_path, encoding="utf-8").read()
        story = e.get("story")
        prev_path = os.path.join(folder, "prev", f"{story}.java") if story else None
        continuation = bool(story) and ch["chapter"] not in FIRST_STAGE_CHAPTERS
        if continuation and not os.path.isfile(prev_path):
            errors.append(f"{tag}: a continuation question needs {os.path.relpath(prev_path, folder)} "
                          f"(git show <branch of the previous chapter>:units/unit4/<N.X>/stories/{story}.java)")
            continue
        base = None
        if e.get("base"):
            if not continuation:
                errors.append(f"{tag}: base is only for a continuation question")
                continue
            try:
                base, berr = base_class(folder, chapter_dir, e, cls)
            except javaparse.JavaError as x:
                berr = [f"base: {x}"]
            errors += [f"{tag}: {x}" for x in berr]
            if berr:
                continue
        other_src = {**given_src, **({base["name"]: base["sol"]} if base else {})}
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
        based = continuation or focused        # the skeleton is a given file with members added / changed
        if given_code and (not jdoc or based):
            errors.append(f'{tag}: code="given" is for a class that is not a continuation, with javadoc '
                          "(the student writes only the comments)")
            continue
        if e.get("helpers", False) not in (False, True, "declare"):
            errors.append(f"{tag}: helpers must be False, True or \"declare\"")
            continue
        try:
            if based:
                prev = open(prev_path if continuation else start_path, encoding="utf-8").read()
                changed = e.get("changed", ())
                if focused and not isinstance(changed, dict):
                    changed = {c: "correct this code" for c in changed}
                skel, new_names, perr = javaparse.continuation(prev, sol, e["level"], e.get("constants", True),
                                                               e.get("helpers", False), changed=changed,
                                                               javadoc=jdoc, given=other_src)
                errors += [f"{tag}: {x if continuation else x.replace('prev', 'start/' + cls + '.java')}"
                           for x in perr]
                if perr:
                    continue
                if focused:
                    skel = in_solution_order(sol, skel)   # the members where they are in the solution
                else:
                    # the solution in the layout of the skeleton: this is what is run and handed over
                    sol = javaparse.continuation(prev, sol, 1, fill=True, changed=changed, javadoc=jdoc)[0]
                # for each changed member: the solution with that member's old code from prev
                old_variants = []
                for sig in changed:
                    old_m, new_m = javaparse.find_member(prev, sig), javaparse.find_member(sol, sig)
                    old_variants.append((sig, sol.replace(new_m.code, old_m.code, 1)))
                if not new_names and not changed and not jdoc:
                    errors.append(f"{tag}: the solution adds no public method to "
                                  f"{'prev' if continuation else 'the start file'} and changes nothing")
                elif not new_names:
                    pass
                elif not any(touches(st[0] if tester.is_check(st) else st, new_names, cls)
                             and any(tester.is_check(x) for x in steps[k:]) for k, st in enumerate(steps)):
                    # a check of a new method, or a statement that uses it (a setter, a new
                    # constructor) with a check after it
                    errors.append(f"{tag}: no check uses a new method ({', '.join(sorted(new_names))})")
            elif given_code:
                skel = sol                        # the code is given: only the JavaDoc is the exercise
            else:
                skel = javaparse.skeleton(sol, e["level"], e.get("constants", True), e.get("helpers", False),
                                          given=other_src)
            if jdoc:
                # JavaDoc is the exercise: TODO lines in its place (what came with prev stays)
                given = set()
                if based:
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
            if base:
                iface += [f"// {base['name']}"] + [m.signature() for m in base["new"] if m.public]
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
        write = e["level"] == 3 and not based and not given_code
        mode = "fix" if focused and changed else "write" if write else "complete"
        text_he = compose(e, cls, mode, "he")
        user_src = tester.user_file(user, title_en, compose(e, cls, mode, "en"), iface, steps, examples,
                                    doc_check=(cls, doc_members) if doc_members else None)
        errors += java_checks(cls + ".java", sol) + java_checks(user + ".java", user_src)
        errors += class_checks(cls + ".java", sol, cls)
        if base:
            errors += java_checks(base["name"] + ".java", base["sol"])
            errors += class_checks(base["name"] + ".java", base["sol"], base["name"])
        # the chapter's limits: the class, and what the student writes in the base class
        written = code_only("\n".join([sol] + ([m.code for m in base["new"]] if base else [])))
        for word in ch.get("forbidden", []):
            if re.search(rf"\b{re.escape(word)}\b", written):
                errors.append(f"{tag}: '{word}' is beyond the chapter (CHAPTER forbidden)")
        for pat in ch.get("forbidden_re", []):
            m = re.search(pat, written)
            if m:
                errors.append(f"{tag}: '{m.group()}' is beyond the chapter (CHAPTER forbidden_re {pat!r})")
        if jdoc or e.get("docpage"):
            errors += [f"{tag}: {x}" for x in javaparse.javadoc_missing(sol)]
            errors += [f"{tag}: {x}" for x in javadoc_check(cls, sol)]

        # Java runs (with DocCheck.java when the documentation is checked)
        extra = {**({"DocCheck.java": DOC_CHECK_SRC} if doc_members else {}),
                 **{g + ".java": src for g, src in other_src.items()}}
        # the skeleton and the interface: with the base class as the student gets it
        base_file = base["name"] + ".java" if base else None
        extra_skel = {**extra, **({base_file: base["skel"]} if base else {})}
        extra_stub = {**extra, **({base_file: javaparse.interface_stub(base["sol"])} if base else {})}
        objects = object_methods(sol, prev if based else None, cls, other_src)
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
            example_jobs.append((tag, shown, ex_steps, {cls + ".java": sol, user + ".java": ex_user,
                                                        **{g + ".java": v for g, v in other_src.items()}}, user))
        needs_tostring = (any(m.name == "toString" and m.public and m.is_block for m in javaparse.members(sol)[2])
                          and (not based or "toString" in (new_names or ())
                               or any(javaparse.norm_sig(c) == "toString()" for c in changed)))
        if needs_tostring and not any(".toString(" in tester.label(steps[i]) for i in shown):
            errors.append(f"{tag}: the question asks for toString, and no example line shows it - "
                          "add a check of toString() to examples")
        static_sol = static_fields(sol)
        if static_sol:
            static_jobs.append((tag, {cls + ".java": static_sol, user + ".java": user_src, **extra}, user))
        if e["level"] in (1, 2) or given_code:
            ok, out = run_java({cls + ".java": skel, user + ".java": user_src, **extra_skel}, user)
            if not ok:
                errors.append(f"{tag}: the skeleton does not compile with the run file:\n{out}")
            else:
                out, doc_lines = split_doc(out)
                if given_code:                    # the code works: every check passes already
                    errors += [f"{tag}: the skeleton (given code): {x}" for x in check_run(out, steps, True)]
                else:
                    errors += [f"{tag}: {x}" for x in check_run(out, steps, None, new_names, cls,
                                                                     [m.name for m in objects])]
                errors += [f"{tag}: the skeleton passes a documentation check: {d.strip()}"
                           for d in doc_lines if not d.endswith("    X FAIL")]
        else:
            ok, out = run_java({cls + ".java": stub, user + ".java": user_src, **extra_stub}, user)
            if not ok:
                errors.append(f"{tag}: the run file does not compile against the interface:\n{out}")
        same_result = {javaparse.norm_sig(x) for x in e.get("same_result", [])}
        bad = same_result - {javaparse.norm_sig(sig) for sig, _ in (old_variants if based else [])}
        if bad:
            errors.append(f"{tag}: same_result: {', '.join(sorted(bad))} - not in changed")
        src_name = "prev" if continuation else "start/" + cls + ".java"
        for sig, variant in (old_variants if based else []):
            ok, out = run_java({cls + ".java": variant, user + ".java": user_src, **extra}, user)
            if not ok:
                errors.append(f"{tag}: the solution with the old '{sig}' of {src_name} does not compile:\n{out}")
            elif javaparse.norm_sig(sig) in same_result:
                if failed(out):
                    errors.append(f"{tag}: same_result '{sig}': a check fails with its old code from {src_name} - "
                                  "the result is not the same, leave it out of same_result")
            elif not failed(out):
                errors.append(f"{tag}: changed '{sig}': no check fails with its old code from {src_name} "
                              "(add a check of the new behaviour; when it is only written in another way, "
                              "with the same results: same_result)")
        for sig, variant in (written_variants(sol, prev, cls, given_src) if focused else []):
            ok, out = run_java({cls + ".java": variant, user + ".java": user_src, **extra}, user)
            if ok and not failed(out):
                errors.append(f"{tag}: '{sig}' (the student writes it): no check fails when it is empty "
                              "(add a check that uses it)")
        # one part missing: a method that returns an object, and in a question with a base class each
        # new member of the base class, and everything the student writes in the class of the question
        parts = [] if focused else [(f"'{m.short_sig()}'", {cls + ".java": sol.replace(
            m.code, javaparse.empty_body(m, cls, other_src), 1)}) for m in objects]
        if continuation:              # a second constructor: the steps may use only the first one;
            # a setter: only a check after it can fail
            had = {m.signature() for m in javaparse.members(prev)[2]}
            parts += [(f"'{m.short_sig()}'", {cls + ".java": sol.replace(m.code, javaparse.empty_body(m, cls), 1)})
                      for m in javaparse.members(sol)[2]
                      if m.is_block and m.public and m.signature() not in had
                      and (m.is_constructor(cls) or m.return_type(cls) == "void")]
        if base:
            parts += [(f"'{sig}' of {base['name']}", {base_file: variant}) for sig, variant in
                      written_variants(base["sol"], base["prev"], base["name"], {})]
            parts.append((f"the part of {cls}", {cls + ".java": javaparse.continuation(
                prev, sol, 1, True, True, changed=changed, given=other_src)[0]}))
        for what, files in parts:
            ok, out = run_java({cls + ".java": sol, user + ".java": user_src, **extra, **files}, user)
            if not ok:
                errors.append(f"{tag}: the solution without {what} does not compile:\n{out}")
            elif not failed(out):
                errors.append(f"{tag}: {what} (the student writes it): no check fails when it is empty "
                              "(add a check that uses it)")
        kind = (" (continuation of prev)" if continuation else " (focused: start file)" if focused
                else " (story, first stage)" if story else "")
        report.append(f"{tag}{kind}: level {e['level']}, {tester.n_checks(steps)} checks, solution V PASS, "
                      + ("skeleton = the solution's code with JavaDoc TODO lines (checks V PASS)" if given_code
                         else "skeleton = prev with JavaDoc TODO lines" if continuation and jdoc and not new_names
                         and not old_variants else "skeleton X FAIL" if e["level"] < 3
                         else "run file compiles against the interface")
                      + (", JavaDoc complete, javadoc -Xdoclint clean" if jdoc else "")
                      + (f", given: {', '.join(given_src)}" if given_src else "")
                      + (f", also in {base['name']}: {', '.join(m.short_sig() for m in base['new'])}" if base else "")
                      + (f", DocCheck: {len(doc_members)} members (solution V PASS, skeleton X FAIL)"
                         if doc_members else ""))
        built.append(dict(ex=e, cls=cls, user=user, sol=sol, skel=skel, user_src=user_src, text_he=text_he,
                          iface=iface, out=sol_out, continuation=continuation, doc=bool(doc_members),
                          mode=mode, given=given_src, base=base))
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
    # a class has one version in the chapter: it is one file on the page and in stories/
    bases = [e["base"] for e in exs if e.get("base")]
    for name in sorted(set(bases)):
        users = [e["cls"] for e in exs if e.get("base") == name]
        if len(users) > 1:
            errors.append(f"base: {name} is the base of {len(users)} questions ({', '.join(users)})")
        if name in seen:
            errors.append(f"base: {name} is also the class of a question")
        users = [e["cls"] for e in exs if name in e.get("given", [])]
        if users:
            errors.append(f"base: {name} is also given ({', '.join(users)}) - that file would show the solution")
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
        if b.get("tests"):
            questions.append(test_question(ch, b, out_dir))
            continue
        doc = {**({"DocCheck": DOC_CHECK_SRC} if b["doc"] else {}), **b["given"]}   # unchanged, in every question
        base = b["base"]
        for sub, files in (("skeletons", {b["cls"]: b["skel"], b["user"]: b["user_src"], **doc,
                                          **({base["name"]: base["skel"]} if base else {})}),
                           ("solutions", {b["cls"]: b["sol"], b["user"]: b["user_src"], **doc,
                                          **({base["name"]: base["sol"]} if base else {})})):
            for name, content in files.items():
                with open(os.path.join(out_dir, sub, name + ".java"), "w", encoding="utf-8") as f:
                    f.write(content)
        questions.append(dict(
            cls=b["cls"], user=b["user"], level=e["level"], story=e.get("story"),
            topic=ch["topic_he"], topic_en=ch["topic_en"], title=e["title_he"], title_en=e["title_en"],
            text=b["text_he"], iface=b["iface"] if e.get("interface", True) else [],
            examples=[tester.label(e["steps"][i]) for i in e.get("examples", [])],
            files=[(b["cls"] + ".java", b["skel"])] + ([(base["name"] + ".java", base["skel"])] if base else [])
            + [(b["user"] + ".java", b["user_src"])]
            + [(g + ".java", src) for g, src in b["given"].items()]
            + ([("DocCheck.java", DOC_CHECK_SRC)] if b["doc"] else []),
            given=[(g, given_iface(src, e.get("given_show", {}).get(g)), bool(e.get("given_show", {}).get(g)))
                   for g, src in b["given"].items()],
            docpage=javaparse.doc_model(b["sol"]) if e.get("docpage") else None,
            doc_check=b["doc"], continuation=b["continuation"], first_stage=bool(e.get("story")) and not b["continuation"]))
    file_base = f"{ch['keyword']}_{ch['chapter']}_codeQ"
    html_path = os.path.join(out_dir, file_base + "_heb.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(page.page(ch["chapter"], questions, "he"))
    arabic = arabic_page(folder, ch, built, questions, os.path.join(out_dir, file_base + "_ar.html"))
    md = [f"# פרק {ch['chapter']} ({ch['keyword']}) — פתרונות עזר לשאלות הכתיבה", "",
          "**לא עולה למאגר הפרסום.**", ""]
    for n, b in enumerate(built, 1):
        md += [f"## שאלה {n} – {b['ex']['title_he']} (`{b['cls']}`, רמה {b['ex']['level']})", "",
               "```java", b["sol"].rstrip(), "```", ""]
        if b["base"]:
            md += [f"`{b['base']['name']}.java`:", "", "```java", b["base"]["sol"].rstrip(), "```", ""]
        if b.get("tests"):
            md += [f"`{b['user']}.java`:", "", "```java", b["user_src"].rstrip(), "```", ""]
        md += ["פלט אמיתי של `" + b["user"] + "`:", "",
               "```", b["out"], "```", ""]
        if b.get("tests"):
            md += ["השורות עם `Error` על המחלקה עם הבאג שהתלמיד מקבל:", "",
                   "```", "\n".join(testprog.errors_of(b["tests"]["student_out"])), "```", ""]
    md_path = os.path.join(out_dir, file_base + "_solutions.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    stories = []
    for b in built:
        story = None if b.get("tests") else b["ex"].get("story")          # 4.12 changes no story class
        if story:
            if story != b["cls"]:
                raise BuildError(f"{b['cls']}: story {story} — the story class must have the story's name")
            over = {story: b["sol"], **({b["base"]["name"]: b["base"]["sol"]} if b["base"] else {})}
        else:
            over = {}
        over.update({g: b["given"][g] for g in b["ex"].get("given_new", {})})     # with its new members
        for name, content in over.items():
            d = os.path.join(chapter_dir, "stories")
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, name + ".java"), "w", encoding="utf-8") as f:
                f.write(content)
            if name not in stories:
                stories.append(name)
    return report, html_path, md_path, stories, arabic


def test_question(ch, b, out_dir):
    """Writes the files of a question with tester (testprog.py) and returns the question for the page."""
    e, t, cls, user = b["ex"], b["tests"], b["cls"], b["user"]
    zips = {f"{cls}_bug.zip": t["zip"]} if t["zip"] else {}       # for the student: with the skeletons
    given = {g + ".java": src for g, src in b["given"].items()}
    for sub, files in (("skeletons", {user + ".java": t["skel"], cls + ".java": b["skel"], **given, **zips}),
                       ("solutions", {user + ".java": b["user_src"], cls + ".java": b["sol"], **given})):
        for name, content in files.items():
            with open(os.path.join(out_dir, sub, name), "wb") as f:
                f.write(content if isinstance(content, bytes) else content.encode("utf-8"))
    show = e.get("given_show", {})
    return dict(
        cls=cls, user=user, level=e["level"], story=e.get("story"), topic=ch["topic_he"], topic_en=ch["topic_en"],
        title=e["title_he"], title_en=e["title_en"], iface=[], examples=[],
        text=testprog.text_he(e, cls, user, page.STRINGS["he"]["heading_tests"][t["kind"]]),
        files=[(user + ".java", t["skel"]), (cls + ".java", b["skel"])] + list(given.items()), zips=list(zips.items()),
        given=[(g, given_iface(src, show.get(g)), bool(show.get(g)))
               for g, src in [(cls, b["sol"])] + list(b["given"].items())], tests=t)


def compose_ar(ar, heading):
    """The Arabic question text, from exercises_ar.json, in the structure of compose(.., "he")
    (and of testprog.text_he)."""
    desc = ar["desc"].strip()
    if desc and not desc.startswith("<"):
        desc = f"<p>{desc}</p>"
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
    missing = page.missing_strings("ar", [b["mode"] for b in built if not b.get("tests")],
                                   any(b["given"] or b.get("tests") for b in built),
                                   [b["tests"]["kind"] for b in built if b.get("tests")])
    problems += [f"no Arabic yet for the fixed string {k} (page.py, STRINGS['ar'])" for k in missing]
    topic = page.STRINGS["ar"]["topics"].get(ch["chapter"])
    if topic is None:
        problems.append(f"no Arabic topic for chapter {ch['chapter']} (page.py, STRINGS['ar']['topics'])")
    ar_questions = []
    for b, q in zip(built, questions):
        cls, e = b["cls"], b["ex"]
        t = b.get("tests")
        ar = done.get(cls)
        if ar is None:
            problems.append(f"{cls}: not translated")
            continue
        if ar.get("hash") != ar_checks.he_hash(e, cls):
            problems.append(f"{cls}: the Hebrew changed since the translation")
            continue
        errs = ar_checks.check(ar_checks.hebrew(e, cls), ar, cls)
        if t and t["table"] and not errs:
            errs = [f"{cls} {x}" for x in testprog.table_errors(ar["table"], testprog.lines_of(b["out"]))]
        if errs:
            problems += errs
            continue
        if missing:
            continue                              # reported above: the page is not written
        S = page.STRINGS["ar"]
        heading = (S["heading_tests"][t["kind"]].format(user=f'<code dir="ltr">{b["user"]}</code>') if t
                   else S["heading"][b["mode"]])
        ar_questions.append(dict(q, title=ar["title"], topic=topic, text=compose_ar(ar, heading),
                                 **({"tests": dict(t, table=ar.get("table"), topics=ar.get("topics"))} if t else {})))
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
