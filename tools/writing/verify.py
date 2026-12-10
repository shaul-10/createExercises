"""Checklist verification of a chapter's <name>_heb.xml (instructions/writing_exercises.md).
Run run_all.py and build.py first.

Usage: python3 tools/writing/verify.py <chapter folder>
Chapter-specific rules come from CHAPTER in exercises.py: class_prefix, allowed_methods,
forbid_loops, forbidden."""
import base64, json, os, re, subprocess, sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chapter
HERE, CH = chapter.load()
EX, C = CH.EX, CH.CHAPTER
import javagen
javagen.JAVADOC_TITLE = C["javadoc_title"]
from javagen import example_lines, api_lines

xml_path = os.path.join(HERE, C["name"] + "_heb.xml")
outputs = json.load(open(os.path.join(HERE, "outputs.json")))
root = ET.parse(xml_path).getroot()
errs = []
HEB = re.compile("[\u0590-\u05ff]")
ARABIC = re.compile("[\u0600-\u06ff]")
INVIS = re.compile("[\u200e\u200f\u202a-\u202e\u2066-\u2069]")
P_TAG = r"<(?:p|li|h4)(?:\s[^>]*)?>(.*?)</(?:p|li|h4)>"
# methods allowed in this chapter without a documentation snippet
BASE_ALLOWED = set(C["allowed_methods"])

raw = open(xml_path, encoding="utf-8").read()
if "<n>" in raw:
    errs.append("<n> tag found")
for bad in C["forbidden"]:
    if bad in raw:
        errs.append(f"{bad} mentioned")
if INVIS.search(raw):
    errs.append("invisible direction characters found")
if ARABIC.search(raw):
    errs.append("Arabic found")

qs = root.findall("question")
print("questions:", len(qs))
if len(qs) != len(EX):
    errs.append("question count")
env = dict(os.environ); env.pop("JAVA_TOOL_OPTIONS", None)
skel_dir = os.path.join(HERE, "work", "skel_check"); os.makedirs(skel_dir, exist_ok=True)
levels = {}

for n, (q, ex) in enumerate(zip(qs, EX), 1):
    cls = ex["cls"]
    levels[ex["level"]] = levels.get(ex["level"], 0) + 1
    if q.find("name/text").text != f"Q{n} – {C['topic_en']} – {ex['en']}":
        errs.append(f"Q{n}: bad name")
    if not re.fullmatch(rf"{C['class_prefix']}{n:02d}_[A-Z]\w+", cls):
        errs.append(f"Q{n}: class name / number")
    qt = q.find("questiontext")
    f = qt.find("file")
    if f is None or f.get("name") != cls + ".java":
        errs.append(f"Q{n}: file missing inside questiontext"); continue
    src = base64.b64decode(f.text).decode("utf-8")
    html = qt.find("text").text
    sol = open(os.path.join(HERE, "solutions", cls + ".java")).read()
    code = re.sub(r"/\*.*?\*/", "", sol, flags=re.S)
    code = re.sub(r"//.*", "", code)
    code = re.sub(r'"(?:\\.|[^"\\])*"', '""', code)
    body_code = code.split("public static void main")[0] if ex["form"] == "A" else code
    if q.find("defaultgrade").text != "0":
        errs.append(f"Q{n}: defaultgrade")
    if HEB.search(src) or HEB.search(sol):
        errs.append(f"Q{n}: Hebrew in Java")
    if f"public class {cls} " not in src:
        errs.append(f"Q{n}: class name mismatch")
    if "public static void main(String [] args) {" not in src:
        errs.append(f"Q{n}: main signature")
    for imp in ("Scanner", "Random"):
        used = re.search(rf"new {imp}\(", code) is not None
        if (f"import java.util.{imp};" in src) != used:
            errs.append(f"Q{n}: import of {imp} does not match the need")
    if re.search(r"new Random\(\s*[^)\s]", code):
        errs.append(f"Q{n}: Random with a seed")
    if f'href="@@PLUGINFILE@@/{cls}.java" download="{cls}.java"' not in html:
        errs.append(f"Q{n}: download link")
    # methods used: only the chapter's methods, or ones with a documentation snippet
    allowed = BASE_ALLOWED | {re.search(r"(\w+)\(", a.split("\n")[0]).group(1) for a in ex.get("api", [])}
    for meth in set(re.findall(r"\.(\w+)\(", code)):
        if meth not in allowed:
            errs.append(f"Q{n}: method {meth} not in the chapter and without documentation")
    for a in ex.get("api", []):
        name = re.search(r"(\w+)\(", a.split("\n")[0]).group(1)
        if not re.search(rf"\.{name}\(", body_code):
            errs.append(f"Q{n}: documented method {name} not used in the solution")
    if ex.get("api"):
        if "<strong>מתוך התיעוד:</strong>" not in html or "\n".join(api_lines(ex)) not in html:
            errs.append(f"Q{n}: documentation snippet missing in HTML")
        if " * Documentation:\n" + "\n".join((" *   " + a).rstrip() for a in api_lines(ex)) not in src:
            errs.append(f"Q{n}: documentation snippet missing in JavaDoc")
        for a in ex["api"]:
            first = a.split("\n")[0]
            if not first.startswith("public "):
                errs.append(f"Q{n}: documentation declaration without public")
            if "Parameters:" not in a and "Returns:" not in a:
                errs.append(f"Q{n}: documentation without Parameters/Returns")
    # Random: drawn inside the method, enumerated, no exact drawn value shown
    for m in ex["methods"]:
        body = "\n".join(m["sol"])
        if "nextInt(" in body and "rnd.nextInt" in body and "Random rnd = new Random();" not in body:
            errs.append(f"Q{n}: Random object not created inside {m['decl']}")
    if "new Random()" in code:
        if not ex.get("random") or cls + "#random" not in outputs:
            errs.append(f"Q{n}: random method not enumerated")
        for l in example_lines(ex):
            call, exp = l.split(" ==> ")
            if call.split("(")[0] == ex["random"]["call"].split("(")[0] and \
                    re.fullmatch(r'-?\d+|".*"|\'.\'|true|false', exp):
                errs.append(f"Q{n}: exact random value in example {l}")
    # TODO areas: only the default return
    for m in ex["methods"]:
        body = src.split(m["decl"] + " {\n")[1].split("\n    }\n")[0]
        want = "        // TODO: write your method here"
        if m["default"] is not None:
            want += f"\n        return {m['default']};"
        if body != want:
            errs.append(f"Q{n}: TODO area of {m['decl']}")
        if "<pre" not in html or m["decl"] not in html:
            errs.append(f"Q{n}: declaration missing in HTML")
        if not re.match(r"(public|private) static ", m["decl"]):
            errs.append(f"Q{n}: declaration without public static")
    if sum(m["decl"].startswith("private") for e in EX for m in e["methods"]) > 1 and n == 1:
        errs.append("more than one private helper in the chapter")
    pres = re.findall(r"<pre[^>]*>(.*?)</pre>", html, re.S)
    # odd length: an exercise that cuts a string in half needs an odd word and a one-char word
    if "length() / 2" in body_code:
        args = [s for t in ex["tests"] if not isinstance(t, dict) for s in re.findall(r'"([^"]*)"', t[0])]
        if not any(len(s) % 2 == 1 and len(s) > 1 for s in args) or not any(len(s) == 1 for s in args):
            errs.append(f"Q{n}: no odd-length or one-char test")
    if ex["form"] == "A" or ex.get("parts"):
        exs = "\n".join(example_lines(ex))
        if exs not in pres:
            errs.append(f"Q{n}: examples block in HTML")
        if "\n".join(" *   " + l for l in example_lines(ex)) not in src:
            errs.append(f"Q{n}: examples in JavaDoc")
        tester_src = src if ex["form"] == "A" else open(os.path.join(HERE, "work", "sol", f"Check_{cls}.java")).read()
        for l in example_lines(ex):
            if not re.fullmatch(r"\w+\(.*\) ==> \S.*", l):
                errs.append(f"Q{n}: example format {l}")
            label = f'System.out.println("{l.replace(chr(34), chr(92) + chr(34))}    Actual: "'
            if label not in tester_src:
                errs.append(f"Q{n}: example not in tester: {l}")
    if ex["form"] == "A":
        if len(ex["tests"]) < 4:
            errs.append(f"Q{n}: fewer than 4 tests")
        if "Tests - do not change" not in src:
            errs.append(f"Q{n}: tester banner")
        if "Scanner" in sol:
            errs.append(f"Q{n}: Scanner in form A")
    else:
        for r in outputs[cls]:
            if r["output"] not in pres or (r["input"] and "\n".join(r["input"]) not in pres):
                errs.append(f"Q{n}: run block missing/different in HTML")
            if "\n".join(" *   " + l for l in r["output"].split("\n")) not in src:
                errs.append(f"Q{n}: output missing/different in JavaDoc")
        if ex.get("random_main") and "הערכים המוגרלים משתנים מריצה לריצה" not in html:
            errs.append(f"Q{n}: random program without the note on changing values")
        main_body = src.split("public static void main(String [] args) {\n")[1]
        if main_body != "        // TODO: write your program here\n\n    }\n}\n":
            errs.append(f"Q{n}: main TODO not empty")
    inputs = ["\n".join(r["input"]) for r in outputs[cls]] if ex["form"] == "B" else []
    for p in pres:
        for line in p.split("\n"):
            if p in inputs:
                continue
            if line.startswith(" "):
                errs.append(f"Q{n}: leading space in pre: {line!r}")
            if line and not re.search(r"[A-Za-z]", line):
                errs.append(f"Q{n}: pre line without a Latin letter: {line!r}")
    # direction rules in Hebrew text
    for par in re.findall(P_TAG, html, re.S):
        stripped = re.sub(r'<code dir="ltr">.*?</code>', "", par)
        stripped = re.sub(r"<a [^>]*>.*?</a>", "", stripped, flags=re.S)
        stripped = re.sub(r"<[^>]+>", "", stripped)
        if not HEB.search(stripped):
            continue
        if re.search(r"[A-Za-z]", stripped):
            errs.append(f"Q{n}: Latin outside <code>: {stripped.strip()[:80]}")
        if re.search(r"(?<![\w-])-\d", stripped):
            errs.append(f"Q{n}: negative number in Hebrew text")
        if re.search(r"\d+\s*,\s*\d+", stripped):
            errs.append(f"Q{n}: comma separated numbers in Hebrew text")
        if re.match(r"\s*\d", stripped):
            errs.append(f"Q{n}: Hebrew line starts with a digit")
        if "חתימה" in stripped or "שבור" in stripped:
            errs.append(f"Q{n}: terminology")
    # reference solution rules
    if C["forbid_loops"] and re.search(r"\b(for|while|do)\b", code):
        errs.append(f"Q{n}: loop in solution")
    for bad in C["forbidden"]:
        if bad in code:
            errs.append(f"Q{n}: {bad} in solution")
    for m in re.finditer(r"\b(if|else)\b", code):
        tail = code[m.end():]
        if m.group(1) == "if":
            depth = 0
            for k in range(tail.index("("), len(tail)):
                depth += tail[k] == "("; depth -= tail[k] == ")"
                if depth == 0:
                    break
            if not tail[k + 1:].lstrip().startswith("{"):
                errs.append(f"Q{n}: if without braces")
        else:
            nxt = tail.lstrip()
            if not (nxt.startswith("{") or nxt.startswith("if")):
                errs.append(f"Q{n}: else without braces")
    # a method calling another student method: advanced only
    names = [m["decl"].split("(")[0].split()[-1] for m in ex["methods"]]
    calls_other = any(re.search(rf"\b{o}\(", "\n".join(m["sol"])) for m in ex["methods"] for o in names
                      if o != m["decl"].split("(")[0].split()[-1])
    if calls_other and ex["level"] != "advanced":
        errs.append(f"Q{n}: method calling a student method below the advanced level")
    open(os.path.join(skel_dir, cls + ".java"), "w").write(src)

if sum(m["decl"].startswith("private") for e in EX for m in e["methods"]) > 1:
    errs.append("more than one private helper in the chapter")
print("levels:", levels)
r = subprocess.run(["javac", "-d", skel_dir] + [os.path.join(skel_dir, x) for x in os.listdir(skel_dir) if x.endswith(".java")],
                   capture_output=True, text=True, env=env)
if r.returncode:
    errs.append("skeletons do not compile: " + r.stderr)

print("\n".join(errs) if errs else "ALL CHECKS PASSED")
