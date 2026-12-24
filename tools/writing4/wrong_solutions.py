"""Runs wrong solutions against the run files of a chapter: do the checks catch likely mistakes?

    python3 tools/writing4/wrong_solutions.py units/unit4/4.X/writing      (after build.py: ALL OK)

For every exercise in build/solutions/ it makes one change at a time in <Class>.java and runs <Class>User:
  static    all the private fields are static
  operator  one operator is replaced (<= and <, && and ||, / and *, ...)
  equals    a.equals(b) -> (a == b)
  new       two neighbouring arguments of new X(a, b, ...) swapped (what does not compile is skipped)
The given classes of the exercise (given/) are compiled with it. In a focused question only the
members the student writes or corrects are changed (the rest is given in the start file).
A line SURVIVED means that every check printed V PASS for the wrong solution. Go over each one: add a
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
NEW = re.compile(r"\bnew\s+(\w+)\s*\(")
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
            yield f"line {number + 1}: new {m.group(1)}(... {x}, {y} ...) swapped    {lines[number].strip()}", swapped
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


def run(job):
    cls, what, source, folder, extra = job
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
    try:
        given = ([f"{cls}User.java"] + (["DocCheck.java"] if os.path.isfile(f"{folder}/DocCheck.java") else [])
                 + [g + ".java" for g in extra])
        for name in given:                         # the run file, the documentation checker, the given classes
            shutil.copy(f"{folder}/{name}", tmp)
        with open(f"{tmp}/{cls}.java", "w", encoding="utf-8") as out:
            out.write(source)
        c = subprocess.run(["javac", "-J-XX:TieredStopAtLevel=1", f"{cls}.java"] + given,
                           cwd=tmp, capture_output=True, text=True)
        if c.returncode:
            return "no compile"
        try:
            r = subprocess.run(["java", "-XX:TieredStopAtLevel=1", f"{cls}User"],
                               cwd=tmp, capture_output=True, text=True, timeout=20)
        except subprocess.TimeoutExpired:
            return "caught"
        checks = r.stdout.split("Documentation of ")[0]   # the checks, without the DocCheck lines
        if "X FAIL" in checks or r.returncode:
            return "caught"
        return "SURVIVED" if "V PASS" in checks else "no output"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def frozen_spans(writing, e, source):
    """A focused question: the spans of the members given unchanged in the start file."""
    if not e.get("focused"):
        return ()
    start = os.path.join(writing, "src", e["cls"], "start", e["cls"] + ".java")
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
    for user in sorted(glob.glob(folder + "/*User.java")):
        cls = os.path.basename(user)[:-len("User.java")]
        if cls not in exercises:
            continue                               # a given class or DocCheck, not an exercise
        e = exercises[cls]
        with open(f"{folder}/{cls}.java", encoding="utf-8") as f:
            source = f.read()
        jobs += [(cls, what, wrong, folder, e.get("given", []))
                 for what, wrong in variants(source, frozen_spans(sys.argv[1], e, source))]
    if not jobs and not any(os.path.isfile(f"{folder}/{c}.java") for c in exercises):
        sys.exit(f"no solutions in {folder} - run build.py first")
    for cls in exercises:
        if os.path.isfile(f"{folder}/{cls}.java") and not any(j[0] == cls for j in jobs):
            print(f"NOTE     {cls}  no change to try in the code the student writes")
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as pool:
        results = list(pool.map(run, jobs))
    for (cls, what, _, _, _), result in zip(jobs, results):
        if result not in ("caught", "no compile"):
            print(f"{result}  {cls}  {what}")
    for cls in sorted({j[0] for j in jobs}):
        mine = [r for (c, _, _, _, _), r in zip(jobs, results) if c == cls]
        if all(r == "no compile" for r in mine):
            print(f"WARNING  {cls}  none of its {len(mine)} wrong solutions compiles - nothing was checked "
                  "(a file missing from the run?)")
    real = [r for r in results if r != "no compile"]
    print(f"{len(real)} wrong solutions: {real.count('caught')} caught, {real.count('SURVIVED')} survived"
          f"{', NO OUTPUT: ' + str(real.count('no output')) if 'no output' in real else ''}")


if __name__ == "__main__":
    main()
