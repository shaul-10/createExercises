"""Verify a closed-question JSON in Java: run MC code, substitute options, brute-force gap questions.
usage: python3 -u verify.py file.json   (reads file.json.verify.json)"""
import itertools, json, os, re, shutil, subprocess, sys, tempfile
from collections import Counter

os.environ.pop("JAVA_TOOL_OPTIONS", None)
NB = " "
CLASS = re.compile(r"\bclass\s+(\w+)")


def run_frames(frames, extra_main=None, stdin=None):
    """frames: list of class sources. Returns ('CE', msg) or ('OK', stdout)."""
    d = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
    try:
        srcs = list(frames) + ([extra_main] if extra_main else [])
        main = None
        for s in srcs:
            name = CLASS.search(s).group(1)
            with open(os.path.join(d, name + ".java"), "w") as f:
                f.write(s)
            if "static void main" in s:
                main = name
        c = subprocess.run("javac -nowarn *.java", shell=True, cwd=d, capture_output=True, text=True)
        if c.returncode:
            err = [l for l in c.stderr.splitlines() if "error:" in l]
            return "CE", err[0].split("error:", 1)[1].strip() if err else c.stderr
        if not main:
            return "OK", ""
        r = subprocess.run(["java", "-cp", d, main], capture_output=True, text=True, timeout=20, input=stdin)
        if r.returncode:
            return "RE", r.stderr.splitlines()[0] if r.stderr else "?"
        return "OK", r.stdout.rstrip("\n")
    finally:
        shutil.rmtree(d)


def frames_of_code(code):
    return code if isinstance(code, list) else [code]


def clean(t):
    return t.replace(NB, " ")


def split_frames(lines):
    fr, cur = [], []
    for ln in lines:
        if ln == "---":
            fr.append(cur); cur = []
        else:
            cur.append(ln)
    fr.append(cur)
    return fr


def brute(q, v=None):
    v = v or {}
    want = q["output"]
    if q["type"] == "gapselect":
        gaps = q["gaps"]
        opts = [g["options"] for g in gaps]
        ans = tuple(g["answer"] for g in gaps)

        def build(combo):
            src = "\n".join(q["codeLines"])
            for g, o in zip(gaps, combo):
                src = src.replace(f"[[{g['id']}]]", o)
            return src.split("\n---\n")
    else:
        blanks = [l["blank"] for l in q["codeLines"] if l != "---" and l["blank"]]
        opts = [b["options"] for b in blanks]
        ans = tuple(b["answer"] for b in blanks)

        def build(combo):
            it = iter(combo)
            out = []
            for l in q["codeLines"]:
                if l == "---":
                    out.append("---")
                else:
                    out.append(l["before"] + (next(it) if l["blank"] else "") + l["after"])
            return "\n".join(out).split("\n---\n")
    sols, summary, n = [], Counter(), 0
    def job(combo):
        fr = build(combo)
        for k, src in (v.get("frames") or {}).items():
            fr[int(k)] = src
        return combo, run_frames(fr, stdin=v.get("stdin"))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex:
        results = list(ex.map(job, itertools.product(*opts)))
    for combo, (st, out) in results:
        n += 1
        key = out if st == "OK" else st
        summary[key.replace("\n", " | ")] += 1
        if st == "OK" and out == want:
            sols.append(combo)
    ok = sols == [ans]
    print(f"   brute force: {n} combos, {len(sols)} solution(s) {'OK' if ok else 'FAIL ' + str(sols)}")
    for k, v in summary.most_common():
        print(f"      {v:3d} x {k[:110]}")
    return ok


def main():
    path = sys.argv[1]
    qs = json.load(open(path))["questionsHe"]
    ver = json.load(open(path + ".verify.json"))
    allok = True
    for i, (q, v) in enumerate(zip(qs, ver), 1):
        print(f"Q{i} {q['type']}")
        if q["type"] != "multichoice":
            allok &= brute(q, v)
            continue
        frames = [clean(f) for f in frames_of_code(q["code"])]
        if v["kind"] == "count":
            c = v["cls"]
            fr = []
            for f in frames:
                if re.search(r"class " + c + r" \{", f):
                    f = f.replace("public class " + c + " {", "public class " + c + " {\n    public static int count = 0;", 1)
                    f = re.sub(r"(public " + c + r"\([^)]*\) \{)", r"\1 count++;", f)
                if "static void main" in f:
                    i = f.rstrip().rfind("}")
                    i = f[:i].rfind("}")
                    f = f[:i] + "    System.out.println(" + c + ".count);\n    " + f[i:]
                fr.append(f)
            st, out = run_frames(fr)
            ok = st == "OK" and out == str(v["expect"]) and q["options"][0] == str(v["expect"])
            print(f"   {st}: count {out!r}  {'OK' if ok else 'FAIL'}")
            allok &= ok
        elif v["kind"] == "check":
            src = "\n---\n".join(frames)
            for a, b in v["replace"]:
                assert src.count(a) == 1, a
                src = src.replace(a, b)
            st, out = run_frames(src.split("\n---\n"))
            ok = st == "OK" and out == v["expect"]
            print(f"   check {st}: {out!r}  {'OK' if ok else 'FAIL'}")
            allok &= ok
        elif v["kind"] == "bug":
            res = []
            for o in q["options"]:
                t = clean(o["text"] if isinstance(o, dict) else o)
                t = "\n".join(v["indent"] + l for l in t.split("\n"))
                bug = [f.replace(v["place"], t) for f in frames]
                fix = [f.replace(v["fix"][0], v["fix"][1]) for f in bug]
                assert bug != fix
                res.append((run_frames(bug), run_frames(fix)))
            for b, f in res:
                print(f"   buggy {b!r}  fixed {f!r}")
            ok = res[0][0] != res[0][1] and all(b == f for b, f in res[1:]) and all(x[0] == "OK" for r in res for x in r)
            print("   ", "OK" if ok else "FAIL")
            allok &= ok
        elif v["kind"] == "run":
            st, out = run_frames(frames)
            exp = clean(q["options"][0]["text"] if isinstance(q["options"][0], dict) else q["options"][0])
            ok = st == "OK" and out == exp
            print(f"   {st}: {out!r}  {'OK' if ok else 'FAIL'}")
            others = [clean(o["text"] if isinstance(o, dict) else o) for o in q["options"][1:]]
            if out in others:
                print("   FAIL: output equals a distractor"); ok = False
            allok &= ok
        else:
            res = []
            for o in q["options"]:
                t = clean(o["text"] if isinstance(o, dict) else o)
                t = "\n".join(v["indent"] + l for l in t.split("\n"))
                fr = [f.replace(v["place"], t) for f in frames]
                res.append(run_frames(fr, v.get("main")))
            for r in res:
                print(f"   {r[0]}: {r[1]!r}")
            if v["expect"] == "only0fails":
                ok = res[0][0] == "CE" and all(r[0] == "OK" for r in res[1:])
            else:
                ok = res[0] == ("OK", q["output"]) and all(r != ("OK", q["output"]) for r in res[1:])
            print("   ", "OK" if ok else "FAIL")
            allok &= ok
    print("ALL OK" if allok else "SOME FAILED")


main()
