"""
validate.py — structural check of a closed-question JSON file (instructions/closed_questions.md 5.4).

    python3 tools/closed/validate.py units/unit4/4.1/classObject_4.1_01.json [more.json ...]

Checks structure only. Values, outputs and the single solution of every gap question are
verified by running Java (closed_questions.md 5.1-5.2).

What it checks, per question:
- 10 questions; type multichoice / gapselect / cloze
- multichoice: answer 0, 4 options, no duplicates; a code option (no Hebrew, not a plain
  word or number) written as {"type": "code", "text": ...}; no Hebrew in code options
- gapselect: [[n]] ids match gaps; >= 3 options per gap, no duplicates, answer among them
- cloze: >= 3 options per blank, no duplicates, answer among them
- no Hebrew in code, codeLines, output, explanation code blocks
- every line of output / explanation code / code option has a Latin letter (or one word)
- main, when present: public static void main(String [] args) {
- a line starting with if / else / } else ends with {
- one RLM (U+200F) at the start of every Latin run in Hebrew text (topic, text, text2,
  options); a run is Latin words joined by spaces/ASCII punctuation, e.g. "‏line A".
  A run may open with brackets or quotes, the RLM before them: "‏(end.before(start))".
  A run that opens with "@" (JavaDoc tags) or "_" (fields) needs RLM+LRM: "‏‎@param", "‏‎_start"
- LRM (U+200E) after a call like Math.abs(x) in Hebrew text
- Hebrew explanation blocks: 15-25 words (outside 12-30: error; 12-14 or 26-30: warning)

Several classes (unit 4 on): every class in a frame of its own.
- code: a string (one frame) or an array of strings (one frame per class)
- codeLines: the element "---" starts a new frame (gapselect and cloze)
- a frame with more than one "class X" is an error; with several frames, every frame
  must declare a class (its name is shown as the file name above the frame)
- a class without main is allowed (e.g. "which constructor does not compile")

Exit code 0 when no errors (warnings allowed), 1 otherwise.
"""
import json
import os
import re
import sys

HEB = re.compile("[א-ת]")
ARB = re.compile("[\u0600-\u06ff]")
LAT = re.compile("[A-Za-z]")
RLM, LRM = "‏", "‎"
FRAME_MARK = "---"
MAIN = "public static void main(String [] args) {"
CLASS = re.compile(r"\bclass\s+([A-Za-z_]\w*)")
RUN_OPENERS = "@([{\"'"
CALL = re.compile(r"[A-Za-z_][\w.]*\([^()\n]*\)")


def lines_have_latin(text):
    return [ln for ln in text.split("\n") if ln.strip() and not LAT.search(ln) and len(ln.split()) > 1]


def check_frames(frames, err, q):
    """frames: list of code texts. Classes per frame, main, if/else braces, Hebrew."""
    if not frames:
        return
    for k, f in enumerate(frames, 1):
        where = f"frame {k}" if len(frames) > 1 else "code"
        if HEB.search(f):
            err(f"{q}: Hebrew in {where}")
        names = CLASS.findall(f)
        if len(names) > 1:
            err(f"{q}: {where} has {len(names)} classes ({', '.join(names)}) — "
                f"one class per frame (code as an array / '---' in codeLines)")
        if len(frames) > 1 and not names:
            err(f"{q}: {where} declares no class (needed for the file name above it)")
        for ln in f.split("\n"):
            s = ln.strip()
            if re.match(r"(\}\s*)?(if|else)\b", s) and not s.endswith("{"):
                err(f"{q}: if/else line without {{: {s!r}")
    joined = "\n".join(frames)
    if "main(" in joined and MAIN not in joined:
        err(f"{q}: non-standard main (must be {MAIN!r})")


def split_lines(code_lines, err, q):
    """codeLines -> list of frames (lists of lines), checking the '---' marks."""
    frames = [[]]
    for i, ln in enumerate(code_lines):
        if ln == FRAME_MARK:
            if i == 0 or i == len(code_lines) - 1 or code_lines[i - 1] == FRAME_MARK:
                err(f"{q}: '---' at the start, at the end or twice in a row")
            frames.append([])
        else:
            frames[-1].append(ln)
    return frames


def hebrew_field_checks(text, field, err, q, rtl=HEB):
    if not text or not rtl.search(text):
        return
    # One RLM at the start of every Latin run ("‏line A" is one run: words joined by
    # spaces or ASCII punctuation, with no Hebrew between them). The run may open with
    # brackets or quotes: the mark goes before them ("‏(end.before(start))").
    # A run that opens with "@" needs RLM+LRM ("‏‎@param"): checked in Chromium, with
    # RLM alone the "@" is shown on the wrong side ("param@"); with LRM after it, right.
    # The same for a run that opens with "_" ("‏‎_start"; measured in chapter 4.8).
    for m in re.finditer(r"[A-Za-z][A-Za-z0-9_.]*", text):
        s = m.start()
        u = s
        while u > 0 and text[u - 1] == "_":
            u -= 1              # leading underscores: _start, __x
        if u > 0 and (text[u - 1].isalnum() or text[u - 1] == "."):
            continue            # inside a longer token: MAX_VALUE, obj._x
        p = u
        while p > 0 and text[p - 1] in RUN_OPENERS:
            p -= 1              # brackets, quotes, @ that open the run
        if p < s and p > 0 and (text[p - 1].isalnum() or text[p - 1] in "_."):
            continue            # an argument inside a call: abs(x)
        j = p - 1
        while j >= 0 and text[j] in " \t":
            j -= 1
        if j >= 0 and j < p - 1 and text[j].isascii() and not text[j].isspace():
            continue            # continues a Latin run after a space
        word = text[p:m.end()]
        lead = "@" if "@" in text[p:s] else "_" if "_" in text[p:s] else ""
        if lead:
            if text[max(0, p - 2):p] != RLM + LRM:
                err(f"{q}: {field}: {word!r} needs RLM+LRM before it (RLM alone shows the {lead} on the wrong side)")
        elif not (p > 0 and text[p - 1] == RLM) and text[max(0, p - 2):p] != RLM + LRM:
            err(f"{q}: {field}: Latin word without RLM before it: {word!r}")
    for m in CALL.finditer(text):
        e = m.end()
        while e < len(text) and text[e] in ")]":
            e += 1              # the call closes an outer bracket: the LRM may follow it
        if text[m.end():m.end() + 1] != LRM and text[e:e + 1] != LRM:
            err(f"{q}: {field}: call without LRM after it: {m.group()!r}")


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, list):
        for y in x:
            yield from strings(y)
    elif isinstance(x, dict):
        for y in x.values():
            yield from strings(y)


CODE_KEYS = ("type", "code", "codeLines", "gaps", "output", "answer")


def pair_checks(path, ar_qs, err):
    """X_ar.json against X.json, when it is there: same questions, same code and answers
    (translate_questions copies the code back from the Hebrew)."""
    he_path = re.sub(r"_ar\.json$", ".json", path)
    if he_path == path or not os.path.isfile(he_path):
        return
    with open(he_path, encoding="utf-8") as f:
        he_qs = json.load(f).get("questionsHe", [])
    if len(he_qs) != len(ar_qs):
        err(f"{len(ar_qs)} Arabic questions, {len(he_qs)} in {os.path.basename(he_path)}")
        return
    for i, (h, a) in enumerate(zip(he_qs, ar_qs), 1):
        for k in CODE_KEYS:
            if h.get(k) != a.get(k):
                err(f"q{i}: {k} differs from {os.path.basename(he_path)}")
        ho, ao = h.get("options", []), a.get("options", [])
        if len(ho) != len(ao) or any(isinstance(x, dict) and x != y for x, y in zip(ho, ao)):
            err(f"q{i}: options (number or code options) differ from {os.path.basename(he_path)}")
        he_code = [b for b in h.get("explanation", []) if b.get("type") == "code"]
        ar_code = [b for b in a.get("explanation", []) if b.get("type") == "code"]
        if he_code != ar_code:
            err(f"q{i}: explanation code blocks differ from {os.path.basename(he_path)}")


def validate(path):
    errors, warnings = [], []
    err, warn = errors.append, warnings.append
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    lang = "ar" if isinstance(data, dict) and "questionsAr" in data else "he"
    qs = data.get("questions" + lang.capitalize()) if isinstance(data, dict) else None
    if not isinstance(qs, list):
        return ["no questionsHe / questionsAr array"], []
    if len(qs) != 10:
        err(f"{len(qs)} questions, not 10")
    rtl = ARB if lang == "ar" else HEB
    if lang == "ar":
        pair_checks(path, qs, err)

    for i, q in enumerate(qs, 1):
        Q = f"q{i}"
        if lang == "ar":
            left = sorted({m for s in strings(q) for m in HEB.findall(s)})
            if left:
                err(f"{Q}: Hebrew letters left in the Arabic question ({''.join(left)})")
        t = q.get("type", "multichoice")
        if t not in ("multichoice", "gapselect", "cloze"):
            err(f"{Q}: bad type {t!r}")
            continue

        # code (multichoice): a string or an array of strings
        code = q.get("code")
        if code is not None:
            if isinstance(code, str):
                frames = [code] if code else []
            elif isinstance(code, list) and code and all(isinstance(c, str) and c.strip() for c in code):
                frames = code
            else:
                err(f"{Q}: code must be a string or a non-empty array of strings")
                frames = []
            check_frames(frames, err, Q)

        if q.get("output"):
            if HEB.search(q["output"]):
                err(f"{Q}: Hebrew in output")
            for ln in lines_have_latin(q["output"]):
                err(f"{Q}: output line without a Latin letter: {ln!r}")

        for b in q.get("explanation", []):
            if b.get("type") == "code":
                if HEB.search(b["text"]):
                    err(f"{Q}: Hebrew in explanation code")
                for ln in lines_have_latin(b["text"]):
                    err(f"{Q}: explanation code line without a Latin letter: {ln!r}")
            else:
                w = len(b["text"].split())
                if lang == "ar":
                    pass                        # the word range is for the Hebrew text
                elif not 12 <= w <= 30:
                    err(f"{Q}: explanation of {w} words (15-25)")
                elif not 15 <= w <= 25:
                    warn(f"{Q}: explanation of {w} words (15-25)")
                hebrew_field_checks(b["text"], "explanation", err, Q, rtl)

        for fld in ("topic", "text", "text2"):
            hebrew_field_checks(q.get(fld), fld, err, Q, rtl)

        if t == "multichoice":
            if q.get("answer") != 0:
                err(f"{Q}: answer is not 0")
            opts = q.get("options", [])
            if len(opts) != 4:
                err(f"{Q}: {len(opts)} options, not 4")
            norm = [o.get("text", "") if isinstance(o, dict) else o for o in opts]
            if len(set(norm)) != len(norm):
                err(f"{Q}: duplicate options")
            for o in opts:
                if isinstance(o, str):
                    if "\n" in o:
                        err(f"{Q}: multi-line string option (use a code option)")
                    if rtl.search(o):            # a text option ("אין פלט", "لا توجد مخرجات")
                        hebrew_field_checks(o, "option", err, Q, rtl)
                    elif not (re.match(r"^[A-Za-z]", o) or re.fullmatch(r"-?\d+(\.\d+)?", o)):
                        err(f"{Q}: code option must be an object: {o!r}")
                else:
                    if HEB.search(o.get("text", "")):
                        err(f"{Q}: Hebrew in code option")
                    for ln in lines_have_latin(o.get("text", "")):
                        err(f"{Q}: code option line without a Latin letter: {ln!r}")

        if t == "gapselect":
            cl = q.get("codeLines", [])
            if not all(isinstance(ln, str) for ln in cl):
                err(f"{Q}: gapselect codeLines must be strings")
                continue
            check_frames(["\n".join(f) for f in split_lines(cl, err, Q)], err, Q)
            ids = sorted(g["id"] for g in q.get("gaps", []))
            found = sorted(int(x) for x in re.findall(r"\[\[(\d+)\]\]", "\n".join(cl)))
            if ids != found:
                err(f"{Q}: gap ids {ids} do not match [[n]] in codeLines {found}")
            for g in q.get("gaps", []):
                o = g.get("options", [])
                if len(o) < 3 or len(set(o)) != len(o):
                    err(f"{Q}: gap {g.get('id')}: under 3 options or duplicates")
                if g.get("answer") not in o:
                    err(f"{Q}: gap {g.get('id')}: answer not among the options")

        if t == "cloze":
            cl = q.get("codeLines", [])
            if not all(ln == FRAME_MARK or isinstance(ln, dict) for ln in cl):
                err(f"{Q}: cloze codeLines must be objects (or the '---' mark)")
                continue
            frames = split_lines(cl, err, Q)
            check_frames(["\n".join((ln.get("before") or "") + (ln.get("after") or "") for ln in f)
                          for f in frames], err, Q)
            blanks = [ln["blank"] for ln in cl if isinstance(ln, dict) and ln.get("blank")]
            if not blanks:
                err(f"{Q}: cloze without blanks")
            for b in blanks:
                o = b.get("options", [])
                if len(o) < 3 or len(set(o)) != len(o):
                    err(f"{Q}: blank: under 3 options or duplicates")
                if b.get("answer") not in o:
                    err(f"{Q}: blank: answer not among the options")
    return errors, warnings


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if len(sys.argv) > 1 else 2)
    bad = 0
    for path in sys.argv[1:]:
        errors, warnings = validate(path)
        print(f"{path}: {'OK' if not errors else f'{len(errors)} ERROR(S)'}"
              + (f", {len(warnings)} warning(s)" if warnings else ""))
        for e in errors:
            print("  ERROR  ", e)
        for w in warnings:
            print("  warning", w)
        bad += bool(errors)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
