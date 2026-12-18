"""Verify a closed-question JSON by running Java.
MC: run the code and print the output.  gapselect/cloze: every combination, count matches."""
import json, os, re, subprocess, sys, tempfile, itertools
from collections import Counter

os.environ.pop("JAVA_TOOL_OPTIONS", None)
CLASS = re.compile(r"\bclass\s+(\w+)")


def run(frames, stdin=""):
    d = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
    main = None
    for f in frames:
        name = CLASS.search(f).group(1)
        open(os.path.join(d, name + ".java"), "w").write(f)
        if "static void main" in f:
            main = name
    c = subprocess.run("javac *.java", shell=True, cwd=d, capture_output=True, text=True)
    if c.returncode:
        return "COMPILE ERROR: " + c.stderr.strip().split("\n")[0]
    if not main:
        return "COMPILED (no main)"
    r = subprocess.run(["java", "-cp", d, main], input=stdin, capture_output=True, text=True, timeout=20)
    if r.returncode:
        return "RUNTIME ERROR: " + r.stderr.strip().split("\n")[0]
    return r.stdout.rstrip("\n")


def frames_of_lines(lines):
    text = "\n".join(lines)
    return [f.strip("\n") for f in text.split("\n---\n")]


def gap_combos(q):
    ids = [g["id"] for g in q["gaps"]]
    for combo in itertools.product(*[g["options"] for g in q["gaps"]]):
        lines = []
        for ln in q["codeLines"]:
            for i, v in zip(ids, combo):
                ln = ln.replace(f"[[{i}]]", v)
            lines.append(ln)
        yield combo, frames_of_lines(lines), tuple(g["answer"] for g in q["gaps"])


def cloze_combos(q):
    blanks = [l["blank"] for l in q["codeLines"] if isinstance(l, dict) and l["blank"]]
    for combo in itertools.product(*[b["options"] for b in blanks]):
        it = iter(combo)
        lines = []
        for l in q["codeLines"]:
            if l == "---":
                lines.append("---")
            elif l["blank"]:
                lines.append(l["before"] + next(it) + l["after"])
            else:
                lines.append(l["before"])
        yield combo, frames_of_lines(lines), tuple(b["answer"] for b in blanks)


def main():
    data = json.load(open(sys.argv[1]))
    only = set(int(x) for x in sys.argv[2:])
    for n, q in enumerate(data["questionsHe"], 1):
        if only and n not in only:
            continue
        print(f"===== Q{n} {q['type']}")
        if q["type"] == "multichoice":
            code = q["code"] if isinstance(q["code"], list) else [q["code"]]
            print(run(code))
            continue
        gen = gap_combos(q) if q["type"] == "gapselect" else cloze_combos(q)
        exp = q["output"]
        total, matches, outs = 0, [], Counter()
        for combo, frames, ans in gen:
            total += 1
            o = run(frames)
            outs[o if not o.startswith("COMPILE") else "COMPILE ERROR"] += 1
            if o == exp:
                matches.append(combo)
        print(f"{total} combos; matches: {matches}; answer: {ans}")
        print("OK" if matches == [ans] else "!!! PROBLEM")
        for o, c in outs.most_common():
            print(f"  [{c}] {o!r}")


if __name__ == "__main__":
    main()
