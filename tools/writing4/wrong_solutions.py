"""Runs wrong solutions against the run files of a chapter: do the checks catch likely mistakes?

    python3 tools/writing4/wrong_solutions.py units/unit4/4.X/writing      (after build.py: ALL OK)

For every exercise in build/solutions/ it makes one change at a time in <Class>.java and runs <Class>User:
  static    all the private fields are static
  operator  one operator is replaced (<= and <, && and ||, / and *, ...)
  equals    a.equals(b) -> (a == b)
  new       two neighbouring arguments of new X(a, b, ...) or this(a, b, ...) swapped (what does not compile is skipped)
  copy      return new X(_f) or new X(_f.getA(), _f.getB()) -> return _f (the object itself, no copy)
            _f = new X(p) or new X(p.getA(), p.getB()) -> _f = p (a setter or a constructor that keeps
            the object it gets; also _f = new X(other._f) -> _f = other._f)
  copy constructor (a constructor that gets an object of its own class): one assignment left out, or
            copied from another field of the same type
In a question with a base class (base, 4.8) both classes are changed, one at a time.
The given classes of the exercise (given/) are compiled with it. In a focused question only the
members the student writes or corrects are changed (the rest is given in the start file).
In a question with tester (4.12) the class under test is changed, and the test program of the solution runs
on it; tested=[...] in exercises.py chooses the members to change.
A line SURVIVED means that every check printed V PASS (- pass) for the wrong solution. Go over each one: add a
check, or decide that the change is not a mistake (the same result for every input). A report only,
not an error: some changes are equivalent. (build.py itself already fails when the static-fields
version survives.)

Written by the unit 4 writing control session (22.12.2026), adopted into tools/writing4.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
import javaparse  # noqa: E402

SWAP = {"<=": "<", "<": "<=", ">=": ">", ">": ">=", "&&": "||", "||": "&&", "==": "!=",
        "*": "/", "/": "*", "%": "/", "+": "-", "-": "+"}
EQUALS = re.compile(r"(~+|[\w.]+(?:\([^()\n]*\))?)\.equals\(([^()\n]*(?:\([^()\n]*\))?[^()\n]*)\)")
NEW = re.compile(r"\b(new\s+\w+|this)\s*\(")
OPERATOR = re.compile(r"<=|>=|==|&&|\|\||(?<= )[<>*/%+-](?= )")
os.environ.pop("JAVA_TOOL_OPTIONS", None)


def new_args(masked, start):
    """The spans of the top-level arguments of the call whose '(' is at start, or []."""
    depth, spans, begin = 0, [], start + 1
    for i in range(start, len(masked)):
        c = masked[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                spans.append((begin, i))
                return [(a, b) for a, b in spans if masked[a:b].strip()]
        elif c == "," and depth == 1:
            spans.append((begin, i))
            begin = i + 1
    return []


RETURN_NEW = re.compile(r"\breturn\s+new\s+\w+\s*(\()")
FIELD_VALUE = re.compile(r"(_\w+)(?:\.\w+\(\))?$")
KEEP_NEW = re.compile(r"^[ \t]*(_\w+)\s*=\s*new\s+\w+\s*(\()", re.M)
# a parameter, a field of it (other._seat), or a method / field of one of them (seat.getRow(), other._row)
OBJECT_VALUE = re.compile(r"([a-z]\w*(?:\._\w+(?=\.\w+\(\)$|$))?)(?:\.\w+\(\))?$")


def one_root(masked, args, pattern):
    """The one object that all the arguments come from, or None."""
    roots = [pattern.match(masked[a:b].strip()) for a, b in args]
    return roots[0].group(1) if roots and all(roots) and len({r.group(1) for r in roots}) == 1 else None


def copy_variants(source, masked):
    """(position, description, wrong source): the object itself in place of a copy, and mistakes in
    a copy constructor."""
    for m in RETURN_NEW.finditer(masked):
        args = new_args(masked, m.start(1))
        field = one_root(masked, args, FIELD_VALUE)
        end = masked.index(";", m.end())
        if not field or masked[args[-1][1] + 1:end].strip():
            continue
        yield (m.start(), f"{source[m.start():end + 1]} -> return {field};",
               source[:m.start()] + f"return {field};" + source[end + 1:])
    for m in KEEP_NEW.finditer(masked):
        args = new_args(masked, m.start(2))
        end = masked.index(";", m.end())
        # _seat = new Seat(other._row, other._number): from other; one argument other._seat: that object
        obj = one_root(masked, args, OBJECT_VALUE) or one_root(masked, args, re.compile(r"([a-z]\w*)\._\w+$"))
        if obj and not masked[args[-1][1] + 1:end].strip():
            yield (m.start(1), f"{source[m.start(1):end + 1]} -> {m.group(1)} = {obj};",
                   source[:m.start(1)] + f"{m.group(1)} = {obj};" + source[end + 1:])
    cls, _, ms, _, _ = javaparse.members(source)
    fields = {f.name: f.code.split("=")[0].split(";")[0].split()[-2] for f in ms if f.kind == "field"}
    for c in ms:
        params = c.short_sig().split("(", 1)[1][:-1] if c.is_block and c.is_constructor(cls) else ""
        if params != cls:
            continue
        other = c.head.rsplit(")", 1)[0].split()[-1]
        at = source.index(c.code)
        for m in re.finditer(rf"^[ \t]*(_\w+)\s*=\s*([^;]*\b{re.escape(other)}\b[^;]*);[ \t]*\n",
                             masked[at:at + len(c.code)], re.M):
            line = source[at + m.start():at + m.end()].strip()
            pos = at + m.start()
            yield pos, f"copy constructor without {line}", source[:pos] + source[at + m.end():]
            name = m.group(1)
            if not re.fullmatch(rf"{re.escape(other)}\.\w+(\(\))?", m.group(2).strip()):
                continue                                # a computed value, not one field
            for f, t in fields.items():
                if f != name and t == fields.get(name):
                    a, b = at + m.start(2), at + m.end(2)
                    yield pos, f"copy constructor: {line} -> {name} = {other}.{f};", \
                        source[:a] + f"{other}.{f}" + source[b:]


def variants(source, frozen=()):
    """(description, wrong source) for every change. frozen: spans (start, end) of the source
    that the student does not write (a focused question): no change there."""
    inside = lambda pos: any(a <= pos < b for a, b in frozen)  # noqa: E731
    if not frozen:
        yield "static fields", re.sub(r"private (?=\w+ _\w+;)", "private static ", source)
    masked = re.sub(r'"(?:\\.|[^"\n])*"|\'(?:\\.|[^\'\n])\'|//[^\n]*|/\*.*?\*/',
                    lambda m: re.sub(r"[^\n]", "~", m.group()), source, flags=re.S)
    lines = source.split("\n")
    for m in NEW.finditer(masked):
        if inside(m.start()):
            continue
        number = source[:m.start()].count("\n")
        args = new_args(masked, m.end() - 1)
        for (a1, b1), (a2, b2) in zip(args, args[1:]):
            x, y = source[a1:b1].strip(), source[a2:b2].strip()
            if x == y:
                continue
            swapped = source[:a1] + source[a1:b1].replace(x, y, 1) + "," + source[a2:b2].replace(y, x, 1) + source[b2:]
            yield f"line {number + 1}: {' '.join(m.group(1).split())}(... {x}, {y} ...) swapped    {lines[number].strip()}", swapped
    for pos, what, wrong in copy_variants(source, masked):
        if not inside(pos):
            yield f"line {source[:pos].count(chr(10)) + 1}: {' '.join(what.split())}", wrong
    for m in OPERATOR.finditer(masked):
        if inside(m.start()):
            continue
        number = source[:m.start()].count("\n")
        if m.group() in "+-" and '"' in lines[number]:
            continue                                    # joining strings
        yield (f"line {number + 1}: {m.group()} -> {SWAP[m.group()]}    {lines[number].strip()}",
               source[:m.start()] + SWAP[m.group()] + source[m.end():])
    # comparing objects (strings) with == in place of equals
    for m in EQUALS.finditer(masked):
        if inside(m.start()):
            continue
        number = source[:m.start()].count("\n")
        left, right = source[m.start(1):m.end(1)], source[m.start(2):m.end(2)]
        yield (f"line {number + 1}: equals -> ==    {lines[number].strip()}",
               source[:m.start()] + f"({left} == {right})" + source[m.end():])


def run_file(folder, cls):
    """<Class>User, or <Class>Tester when the student writes the tests (4.12: the program of the solution)."""
    return cls + ("Tester" if os.path.isfile(f"{folder}/{cls}Tester.java") else "User")


def run(job):
    cls, what, source, folder, extra, target = job
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
    try:
        user = run_file(folder, cls)
        given = ([f"{user}.java"] + (["DocCheck.java"] if os.path.isfile(f"{folder}/DocCheck.java") else [])
                 + [g + ".java" for g in [cls] + extra if g != target])
        for name in given:                         # the run file, the documentation checker, the given classes
            shutil.copy(f"{folder}/{name}", tmp)
        with open(f"{tmp}/{target}.java", "w", encoding="utf-8") as out:
            out.write(source)
        c = subprocess.run(["javac", *build.JVM_J, f"{target}.java"] + given,
                           cwd=tmp, capture_output=True, text=True)
        if c.returncode:
            return "no compile"
        try:
            r = subprocess.run(["java", *build.JVM, user],
                               cwd=tmp, capture_output=True, text=True, timeout=20)
        except subprocess.TimeoutExpired:
            return "caught"
        checks = r.stdout.split("Documentation of ")[0]   # the checks, without the DocCheck lines
        if "X FAIL" in checks or " - Error" in checks or r.returncode:
            return "caught"
        return "SURVIVED" if "V PASS" in checks or " - pass" in checks else "no output"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def frozen_spans(writing, e, source):
    """A focused question: the spans of the members given unchanged in the start file."""
    if e.get("tester"):                            # only the members that the tests are about
        tested = {javaparse.norm_sig(x) for x in e.get("tested", [])}
        return [(source.index(m.code), source.index(m.code) + len(m.code)) for m in javaparse.members(source)[2]
                if tested and m.short_sig() not in tested]
    if not e.get("focused"):
        return ()
    return same_members(os.path.join(writing, "src", e["cls"], "start", e["cls"] + ".java"), source)


def same_members(start, source):
    """The spans of the members of source that are the same in the file start."""
    norm = lambda t: " ".join(t.split())  # noqa: E731
    have = {m.short_sig(): norm(m.code) for m in javaparse.members(open(start, encoding="utf-8").read())[2]}
    spans = []
    for m in javaparse.members(source)[2]:
        if have.get(m.short_sig()) == norm(m.code):
            k = source.find(m.code)
            spans.append((k, k + len(m.code)))
    return spans or [(0, 0)]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = os.path.join(sys.argv[1], "build", "solutions")
    exercises = {e["cls"]: e for e in build.load(sys.argv[1])[1]}
    jobs = []
    for cls in sorted(re.sub(r"(User|Tester)\.java$", "", os.path.basename(f))
                      for f in glob.glob(folder + "/*User.java") + glob.glob(folder + "/*Tester.java")):
        if cls not in exercises:
            continue                               # a given class or DocCheck, not an exercise
        e = exercises[cls]
        with open(f"{folder}/{cls}.java", encoding="utf-8") as f:
            source = f.read()
        base = e.get("base")
        extra = list(e.get("given", [])) + ([base] if base else [])
        jobs += [(cls, what, wrong, folder, extra, cls)
                 for what, wrong in variants(source, frozen_spans(sys.argv[1], e, source))]
        if base:                                   # what the student writes in the base class
            with open(f"{folder}/{base}.java", encoding="utf-8") as f:
                source = f.read()
            jobs += [(cls, f"{base}.java {what}", wrong, folder, extra, base) for what, wrong in
                     variants(source, same_members(os.path.join(sys.argv[1], "prev", base + ".java"), source))]
    if not jobs and not any(os.path.isfile(f"{folder}/{c}.java") for c in exercises):
        sys.exit(f"no solutions in {folder} - run build.py first")
    for cls in exercises:
        if os.path.isfile(f"{folder}/{cls}.java") and not any(j[0] == cls for j in jobs):
            print(f"NOTE     {cls}  no change to try in the code the student writes")
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as pool:
        results = list(pool.map(run, jobs))
    for (cls, what, *_), result in zip(jobs, results):
        if result not in ("caught", "no compile"):
            print(f"{result}  {cls}  {what}")
    for cls in sorted({j[0] for j in jobs}):
        mine = [r for (c, *_), r in zip(jobs, results) if c == cls]
        if all(r == "no compile" for r in mine):
            print(f"WARNING  {cls}  none of its {len(mine)} wrong solutions compiles - nothing was checked "
                  "(a file missing from the run?)")
    real = [r for r in results if r != "no compile"]
    print(f"{len(real)} wrong solutions: {real.count('caught')} caught, {real.count('SURVIVED')} survived"
          f"{', NO OUTPUT: ' + str(real.count('no output')) if 'no output' in real else ''}")


if __name__ == "__main__":
    main()
