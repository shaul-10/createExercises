"""
build_quiz.py — build the practice quiz pages of closed questions, without a browser.
Does what quiz_builder_tool.html does, for a whole folder at once. No API calls.

    python3 tools/closed/build_quiz.py units/unit4            # every chapter folder below it
    python3 tools/closed/build_quiz.py units/unit4/4.1        # one chapter

For every X.json (not *_ar.json) that has an X_ar.json next to it, writes X.html in the
same folder, from java_quiz_template.html:
    classObject_4.1_01.json + classObject_4.1_01_ar.json  ->  classObject_4.1_01.html

Values (taken from the file name, <topic>_<N.X>_<NN>.json):
- level NN; colour by the level (1 purple, 2 orange, 3 red, 4 green; other: red)
- title "Practice unit N.X" (English, not translated): Hebrew home title, Hebrew quiz screen
  and Arabic quiz screen. The Arabic home title stays empty, so the home screen does not
  show the title twice (as in unit 3).
- description: "<n> שאלות עם הסברים מפורטים" / "<n in Arabic-Indic digits> أسئلة مع شرح مفصّل",
  n = number of questions in the file
- icon 💻

Skipped and reported: an X.json without X_ar.json; a file that is not a question file
(no questionsHe array, e.g. htmls.json of the writing exercises). An X.json whose
Arabic file has a different number of questions is an error (nothing written for it).
Safe to run again: the pages are rebuilt and overwritten. publish/ is never touched.

The questions are inserted as JSON.stringify(q, null, 2) would write them, with "</"
written as "<\\/" so that a "</script>" inside a question cannot end the script.
Exit code 0 when no errors (skipped files are not errors), 1 otherwise.
"""
import json
import os
import re
import sys

TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "java_quiz_template.html")

# the colour table of quiz_builder_tool.html (C)
COLORS = {
    1: {"main": "#7F77DD", "light": "#EEEDFE", "dark": "#3C3489", "border": "#CECBF6"},
    2: {"main": "#D4900A", "light": "#FFF3CD", "dark": "#856404", "border": "#FAC775"},
    3: {"main": "#C0392B", "light": "#FCE8E8", "dark": "#8B1A1A", "border": "#F5C0C0"},
    4: {"main": "#27AE60", "light": "#E8F8EE", "dark": "#1A5E35", "border": "#9FE1CB"},
}
ICON = "💻"
NAME = re.compile(r"_(\d+\.\d+)_(\d+)$")
ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
SKIP_DIRS = {"work", "skeletons", "solutions", "node_modules"}


def normalize(questions):
    """normalizeQuestions() of quiz_builder_tool.html."""
    out = []
    for idx, q in enumerate(questions):
        if "question" in q and "answers" in q:                    # format B
            letters = ["A", "B", "C", "D"]
            correct = q.get("correct") or "A"
            exp = q["explanation"] if isinstance(q.get("explanation"), str) else ""
            out.append({
                "topic": q.get("topic") or f"שאלה {idx + 1}",
                "textParts": [{"type": "he", "text": q["question"]}],
                "code": q.get("code") or "",
                "options": [q["answers"].get(l) or "" for l in letters],
                "answer": letters.index(correct) if correct in letters else 0,
                "explanation": [{"type": "he", "text": exp}] if exp else [],
            })
            continue
        if not q.get("textParts") and q.get("text"):               # format A
            q = {**q, "textParts": [{"type": "he", "text": q["text"]}]}
        out.append(q)
    return out


def questions_of(data, key):
    """d[key] || d.questions || d — as the builder reads a file."""
    q = data
    if isinstance(data, dict):
        q = data.get(key) or data.get("questions") or data
    return q if isinstance(q, list) else None


def js_json(value):
    """JSON.stringify(value, null, 2), safe inside <script>."""
    return json.dumps(value, ensure_ascii=False, indent=2).replace("</", "<\\/")


def sub1(pattern, text, value, flags=0):
    """Replace the first match by a fixed string ($ and \\ in it are not special)."""
    return re.sub(pattern, lambda m: value, text, count=1, flags=flags)


def render(template, he, ar, level, title_he, title_ar_home, title_ar_quiz, sub_he, sub_ar, icon=ICON):
    """The replacements of generate() in quiz_builder_tool.html, in the same order.
    he, ar: normalized question lists. level: "01". The questions go in last."""
    h = template
    c = COLORS.get(int(level), COLORS[3]) if level.isdigit() else COLORS[3]
    h = h.replace("LEVEL_NUMBER", level)
    h = h.replace("LEVEL_COLOR_MAIN", c["main"])
    h = h.replace("LEVEL_COLOR_LIGHT", c["light"])
    h = h.replace("LEVEL_COLOR_DARK", c["dark"])
    h = h.replace("LEVEL_COLOR_BORDER", c["border"])
    h = sub1(r'<div class="home-icon">.*?</div>', h, f'<div class="home-icon">{icon}</div>')
    h = sub1(r'<div class="home-title-he">.*?</div>', h, f'<div class="home-title-he">{title_he}</div>', re.S)
    h = sub1(r'<div class="home-title-ar">.*?</div>', h, f'<div class="home-title-ar">{title_ar_home}</div>', re.S)
    h = sub1(r'<span class="he">.*?</span>', h, f'<span class="he">{sub_he}</span>', re.S)
    h = h.replace("QUIZ_TITLE_HE", title_he)
    h = h.replace("QUIZ_TITLE_AR", title_ar_quiz)
    h = sub1(r'<span class="ar">.*?</span>', h, f'<span class="ar">{sub_ar}</span>', re.S)
    h = sub1(r"const questionsHe = \[\s*// הכנס שאלות כאן\s*\];", h, f"const questionsHe = {js_json(he)};")
    h = sub1(r"const questionsAr = \[\s*// הכנס שאלות כאן\s*\];", h, f"const questionsAr = {js_json(ar)};")
    return h


def build_one(he_path, template):
    """Returns (status, message). status: built / skipped / error."""
    base = he_path[:-len(".json")]
    name = os.path.basename(base)
    try:
        he_data = json.load(open(he_path, encoding="utf-8"))
    except ValueError as e:
        return "error", f"not valid JSON: {e}"
    if not (isinstance(he_data, dict) and isinstance(he_data.get("questionsHe"), list)):
        return "skipped", "not a question file"
    ar_path = base + "_ar.json"
    if not os.path.isfile(ar_path):
        return "skipped", f"no {os.path.basename(ar_path)} (not translated yet)"
    m = NAME.search(name)
    if not m:
        return "error", "name is not <topic>_<N.X>_<NN>.json"
    chapter, level = m.group(1), m.group(2)
    try:
        ar_q = questions_of(json.load(open(ar_path, encoding="utf-8")), "questionsAr")
    except ValueError as e:
        return "error", f"{os.path.basename(ar_path)}: not valid JSON: {e}"
    he_q = questions_of(he_data, "questionsHe")
    if ar_q is None:
        return "error", f"{os.path.basename(ar_path)}: no questionsAr array"
    if len(ar_q) != len(he_q):
        return "error", f"{len(he_q)} Hebrew questions, {len(ar_q)} Arabic"
    title = f"Practice unit {chapter}"
    n = len(he_q)
    page = render(template, normalize(he_q), normalize(ar_q), level,
                  title_he=title, title_ar_home="", title_ar_quiz=title,
                  sub_he=f"{n} שאלות עם הסברים מפורטים",
                  sub_ar=f"{str(n).translate(ARABIC_DIGITS)} أسئلة مع شرح مفصّل")
    out = base + ".html"
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    return "built", f"-> {os.path.basename(out)} (level {level}, {n} questions)"


def question_files(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if not x.startswith(".") and x not in SKIP_DIRS)
        for f in sorted(files):
            if f.endswith(".json") and not f.endswith("_ar.json"):
                yield os.path.join(d, f)


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if len(sys.argv) == 2 else 2)
    root = sys.argv[1]
    if not os.path.isdir(root):
        sys.exit(f"not a folder: {root}")
    if "publish" in os.path.abspath(root).split(os.sep):
        sys.exit("build_quiz.py does not write into publish/")
    template = open(TEMPLATE, encoding="utf-8").read()
    count = {"built": 0, "skipped": 0, "error": 0}
    for path in question_files(root):
        status, msg = build_one(path, template)
        count[status] += 1
        print(f"{status.upper():8} {os.path.relpath(path, root)}  {msg}")
    print(f"\n{count['built']} built, {count['skipped']} skipped, {count['error']} errors")
    sys.exit(1 if count["error"] else 0)


if __name__ == "__main__":
    main()
