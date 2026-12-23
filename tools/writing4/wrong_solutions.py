"""Runs wrong solutions against the run files of a chapter: do the checks catch likely mistakes?

    python3 tools/writing4/wrong_solutions.py units/unit4/4.X/writing      (after build.py: ALL OK)

For every exercise in build/solutions/ it makes one change at a time in <Class>.java and runs <Class>User:
  static    all the private fields are static
  operator  one operator is replaced (<= and <, && and ||, / and *, ...)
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

SWAP = {"<=": "<", "<": "<=", ">=": ">", ">": ">=", "&&": "||", "||": "&&", "==": "!=",
        "*": "/", "/": "*", "%": "/", "+": "-", "-": "+"}
EQUALS = re.compile(r"(~+|[\w.]+(?:\([^()\n]*\))?)\.equals\(([^()\n]*(?:\([^()\n]*\))?[^()\n]*)\)")
OPERATOR = re.compile(r"<=|>=|==|&&|\|\||(?<= )[<>*/%+-](?= )")
os.environ.pop("JAVA_TOOL_OPTIONS", None)


def variants(source):
    """(description, wrong source) for every change."""
    yield "static fields", re.sub(r"private (?=\w+ _\w+;)", "private static ", source)
    masked = re.sub(r'"(?:\\.|[^"\n])*"|\'(?:\\.|[^\'\n])\'|//[^\n]*|/\*.*?\*/',
                    lambda m: re.sub(r"[^\n]", "~", m.group()), source, flags=re.S)
    lines = source.split("\n")
    for m in OPERATOR.finditer(masked):
        number = source[:m.start()].count("\n")
        if m.group() in "+-" and '"' in lines[number]:
            continue                                    # joining strings
        yield (f"line {number + 1}: {m.group()} -> {SWAP[m.group()]}    {lines[number].strip()}",
               source[:m.start()] + SWAP[m.group()] + source[m.end():])
    # comparing objects (strings) with == in place of equals
    for m in EQUALS.finditer(masked):
        number = source[:m.start()].count("\n")
        left, right = source[m.start(1):m.end(1)], source[m.start(2):m.end(2)]
        yield (f"line {number + 1}: equals -> ==    {lines[number].strip()}",
               source[:m.start()] + f"({left} == {right})" + source[m.end():])


def run(job):
    cls, what, source, folder = job
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
    try:
        given = [f"{cls}User.java"] + (["DocCheck.java"] if os.path.isfile(f"{folder}/DocCheck.java") else [])
        for name in given:                         # the run file, and the documentation checker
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


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = os.path.join(sys.argv[1], "build", "solutions")
    jobs = []
    for user in sorted(glob.glob(folder + "/*User.java")):
        cls = os.path.basename(user)[:-len("User.java")]
        with open(f"{folder}/{cls}.java", encoding="utf-8") as f:
            jobs += [(cls, what, source, folder) for what, source in variants(f.read())]
    if not jobs:
        sys.exit(f"no solutions in {folder} - run build.py first")
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as pool:
        results = list(pool.map(run, jobs))
    for (cls, what, _, _), result in zip(jobs, results):
        if result not in ("caught", "no compile"):
            print(f"{result}  {cls}  {what}")
    for cls in sorted({j[0] for j in jobs}):
        mine = [r for (c, _, _, _), r in zip(jobs, results) if c == cls]
        if all(r == "no compile" for r in mine):
            print(f"WARNING  {cls}  none of its {len(mine)} wrong solutions compiles - nothing was checked "
                  "(a file missing from the run?)")
    real = [r for r in results if r != "no compile"]
    print(f"{len(real)} wrong solutions: {real.count('caught')} caught, {real.count('SURVIVED')} survived"
          f"{', NO OUTPUT: ' + str(real.count('no output')) if 'no output' in real else ''}")


if __name__ == "__main__":
    main()
