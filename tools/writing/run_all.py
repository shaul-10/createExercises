"""Compile and run every exercise of a chapter.

Usage: python3 tools/writing/run_all.py <chapter folder>

Form A: the skeleton must print X FAIL in every test (except tests whose expected value
        equals the skeleton's default return value; a check of a random value always
        fails with the skeleton), and the reference solution must print V PASS everywhere.
Form B: every run is made twice (echo wrapper, and plain stdin or noecho) and compared.
        Examples of the method (parts=True) are run against the solution: all V PASS.
Random: the solution is compiled again with a stand-in Random (fake/Random.java) that goes
        over every possible sequence of nextInt values. The set of results must equal the
        expected set (every value reachable, and only valid values). For a program
        (random_main) every combination is run and checked, and the sample runs shown in
        the question are taken from these runs.
        The check of each program run is MAIN_CHECK[class] in the chapter's exercises.py.
Results go to <chapter>/outputs.json.
"""
import json, os, re, shutil, subprocess, sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import chapter
HERE, CH = chapter.load()
EX, MAIN_CHECK = CH.EX, CH.MAIN_CHECK
import javagen
javagen.JAVADOC_TITLE = CH.CHAPTER["javadoc_title"]
from javagen import source, check_class

env = dict(os.environ)
env.pop("JAVA_TOOL_OPTIONS", None)
WORK = os.path.join(HERE, "work")
shutil.rmtree(WORK, ignore_errors=True)
for d in ("sol", "skel", "inputs", "enum"):
    os.makedirs(os.path.join(WORK, d))


def javac(files, out_dir):
    r = subprocess.run(["javac", "-cp", out_dir, "-d", out_dir] + files, capture_output=True, text=True, env=env)
    if r.returncode:
        print(r.stderr)
        sys.exit("COMPILE ERROR")


def java(args, stdin=None):
    r = subprocess.run(["java"] + args, stdin=stdin, capture_output=True, text=True, env=env)
    return r.stdout, r.stderr


sol_dir, skel_dir, in_dir, enum_dir = (os.path.join(WORK, d) for d in ("sol", "skel", "inputs", "enum"))
for ex in EX:
    open(os.path.join(sol_dir, ex["cls"] + ".java"), "w").write(source(ex, True, []))
    open(os.path.join(skel_dir, ex["cls"] + ".java"), "w").write(source(ex, False, []))
javac([os.path.join(sol_dir, ex["cls"] + ".java") for ex in EX] + [os.path.join(TOOLS, "Run.java")], sol_dir)
javac([os.path.join(skel_dir, ex["cls"] + ".java") for ex in EX], skel_dir)

# ------------------------------------------------------------ stand-in Random
shutil.copy(os.path.join(TOOLS, "fake", "Random.java"), enum_dir)
enum_files = [os.path.join(enum_dir, "Random.java")]
for ex in EX:
    if ex.get("random"):
        src = source(ex, True, []).replace("import java.util.Random;\n", "")
        p = os.path.join(enum_dir, ex["cls"] + ".java")
        open(p, "w").write(src)
        enum_files.append(p)
        call = ex["random"]["call"]
        h = f"Enum_{ex['cls']}"
        open(os.path.join(enum_dir, h + ".java"), "w").write(
            "import java.util.*;\n"
            f"public class {h} {{\n"
            "    public static void main(String [] args) {\n"
            "        Set<String> seen = new TreeSet<>();\n"
            "        int runs = 0;\n"
            "        do {\n"
            "            Random.reset();\n"
            f"            seen.add(String.valueOf({ex['cls']}.{call}));\n"
            "            runs++;\n"
            "        } while (Random.advance());\n"
            '        System.out.println("RUNS:" + runs);\n'
            "        for (String s : seen) {\n"
            '            System.out.println("V:" + s);\n'
            "        }\n"
            "    }\n"
            "}\n")
        enum_files.append(os.path.join(enum_dir, h + ".java"))
    if ex.get("random_main"):
        h = f"EnumMain_{ex['cls']}"
        open(os.path.join(enum_dir, h + ".java"), "w").write(
            "import java.io.*;\n"
            f"public class {h} {{\n"
            "    public static void main(String [] args) {\n"
            "        PrintStream orig = System.out;\n"
            "        do {\n"
            "            Random.reset();\n"
            "            ByteArrayOutputStream b = new ByteArrayOutputStream();\n"
            "            System.setOut(new PrintStream(b));\n"
            f"            {ex['cls']}.main(new String[0]);\n"
            "            System.setOut(orig);\n"
            '            orig.println("##" + Random.trace());\n'
            "            orig.print(b.toString());\n"
            "        } while (Random.advance());\n"
            "    }\n"
            "}\n")
        enum_files.append(os.path.join(enum_dir, h + ".java"))
javac(enum_files, enum_dir)

for ex in EX:
    if ex.get("random_main") and ex["cls"] not in MAIN_CHECK:
        sys.exit(f"{ex['cls']} has random_main but no MAIN_CHECK entry in exercises.py")

out, ok = {}, True
for ex in EX:
    cls = ex["cls"]
    # ---- random enumeration of the method
    if ex.get("random"):
        stdout, stderr = java(["-cp", enum_dir, f"Enum_{cls}"])
        if stderr:
            print("STDERR enum", cls, stderr); ok = False
        lines = stdout.rstrip("\n").split("\n")
        runs_n = int(lines[0].split(":")[1])
        seen = {l[2:] for l in lines[1:]}
        exp = ex["random"]["expect"]
        if seen != exp:
            print("RANDOM SET MISMATCH", cls, "extra:", sorted(seen - exp)[:5], "missing:", sorted(exp - seen)[:5])
            ok = False
        print(f"== {cls}: {runs_n} nextInt combinations, {len(seen)} different results, "
              f"{'equal to' if seen == exp else 'DIFFERENT from'} the expected set ==")
        out[cls + "#random"] = dict(combinations=runs_n, results=len(seen))
    if ex["form"] == "A":
        defaults = {m["decl"].split("(")[0].split()[-1]: m["default"] for m in ex["methods"]}
        res = {}
        for kind, d in (("solution", sol_dir), ("skeleton", skel_dir)):
            stdout, stderr = java(["-cp", d, cls])
            if stderr:
                print("STDERR", cls, kind, stderr); ok = False
            res[kind] = stdout.rstrip("\n")
        sol_lines = res["solution"].split("\n")
        sk_lines = res["skeleton"].split("\n")
        if len(sol_lines) != len(ex["tests"]) or not all(l.endswith("V PASS") for l in sol_lines):
            print("SOLUTION FAILS", cls); ok = False
        for t, line in zip(ex["tests"], sk_lines):
            if isinstance(t, dict):
                expect_pass = False
            else:
                expect_pass = t[1] == defaults[t[0].split("(")[0]]
            if line.endswith("V PASS") != expect_pass:
                print("SKELETON UNEXPECTED", cls, line); ok = False
        out[cls] = res
        print(f"== {cls} (solution) ==\n{res['solution']}\n")
        continue
    # ---------------------------------------------------------------- form B
    if ex.get("tests"):
        name = f"Check_{cls}"
        open(os.path.join(sol_dir, name + ".java"), "w").write(check_class(ex, name))
        javac([os.path.join(sol_dir, name + ".java")], sol_dir)
        stdout, stderr = java(["-cp", sol_dir, name])
        lines = stdout.rstrip("\n").split("\n")
        if stderr or len(lines) != len(ex["tests"]) or not all(l.endswith("V PASS") for l in lines):
            print("EXAMPLES FAIL", cls, stdout, stderr); ok = False
        out[cls + "#examples"] = stdout.rstrip("\n")
        print(f"== {cls} (examples of the methods) ==\n{stdout}")
    out[cls] = []
    if ex.get("random_main"):
        stdout, stderr = java(["-cp", enum_dir, f"EnumMain_{cls}"])
        if stderr:
            print("STDERR enum main", cls, stderr); ok = False
        runs = {}
        for block in stdout.split("##")[1:]:
            head, text = block.split("\n", 1)
            runs[head] = text.rstrip("\n")
        bad = [k for k, v in runs.items() if not MAIN_CHECK[cls](json.loads(k), v)]
        if bad:
            print("MAIN CHECK FAILS", cls, bad[:5]); ok = False
        print(f"== {cls}: main run with all {len(runs)} combinations, {len(bad)} wrong ==")
        for choice in ex["random_runs"]:
            key = str(choice).replace(" ", "").replace(",", ", ")
            out[cls].append({"input": [], "output": runs[key], "choices": choice})
            print(f"== {cls} sample {choice} ==\n{runs[key]}\n")
    for i, lines in enumerate(ex.get("runs", []), 1):
        inp = os.path.join(in_dir, f"{cls}_{i}.txt")
        open(inp, "w").write("\n".join(lines) + "\n")
        echo, e1 = java(["-cp", sol_dir, "Run", cls, inp])
        if ex["pipe"]:
            with open(inp) as fin:
                plain, e2 = java(["-cp", sol_dir, cls], stdin=fin)
        else:
            plain, e2 = java(["-cp", sol_dir, "Run", cls, inp, "noecho"])
        if e1 or e2:
            print("STDERR", cls, i, e1, e2); ok = False
        rebuilt = echo
        for v in lines:
            idx = rebuilt.find(v + "\n")
            rebuilt = rebuilt[:idx] + rebuilt[idx + len(v) + 1:]
        if rebuilt != plain:
            print("MISMATCH", cls, i, repr(rebuilt), repr(plain)); ok = False
        transcript = echo.rstrip("\n")
        out[cls].append({"input": lines, "output": transcript})
        print(f"== {cls} run {i} ==\n{transcript}\n")
    # skeleton must compile and run without output
    stdout, stderr = java(["-cp", skel_dir, cls])
    if stdout or stderr:
        print("SKELETON OUTPUT", cls, stdout, stderr); ok = False

json.dump(out, open(os.path.join(HERE, "outputs.json"), "w"), indent=1, ensure_ascii=False)
print("ALL OK" if ok else "PROBLEMS FOUND")
