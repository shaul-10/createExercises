"""
translate_questions.py
----------------------
Translates a JSON file of questions from Hebrew to Arabic using OpenAI API.
Generates an Arabic JSON file + Excel review file.

The computer-science glossary is supplied as an external CSV file, so it can be
maintained without touching the code.

Usage:
    python3 translate_questions.py while_level01.json -g glossary.csv
    python3 translate_questions.py --check-glossary glossary.csv

Requirements:
    pip install openai openpyxl

Set API Key - option 1 (environment variable, recommended):
    export OPENAI_API_KEY="sk-..."

Set API Key - option 2 (directly in code, see API_KEY below):
    API_KEY = "sk-..."
"""

import csv
import json
import re
import sys
import os
from pathlib import Path

from openai import OpenAI
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

# ─── API Key ─────────────────────────────────────────────────────
API_KEY = os.environ.get("OPENAI_API_KEY", "")
# If no environment variable, insert key here:
# API_KEY = "sk-..."
# ─────────────────────────────────────────────────────────────────

MODEL = "gpt-4o"

# Column-name synonyms used to auto-detect the glossary layout
COLUMN_NAMES = {
    "he":       {"he", "hebrew", "heb", "עברית", "מונח", "term"},
    "en":       {"en", "english", "eng", "אנגלית"},
    "ar":       {"ar", "arabic", "arab", "ערבית", "translation", "תרגום"},
    "approved": {"approved", "approve", "status", "ok", "מאושר", "אישור"},
}
TRUE_VALUES = {"true", "1", "yes", "y", "v", "x", "כן", "מאושר", "ok"}

HEB = "\u0590-\u05ea"           # Hebrew letters
PREFIX = "והבלכמשׁכש"            # common Hebrew clitic prefixes

# Minimal fallback glossary, used when no --glossary CSV is supplied.
DEFAULT_GLOSSARY = [
    {"he": "מערך", "en": "array", "ar": "مصفوفة"},
    {"he": "אינדקס", "en": "index", "ar": "فهرس"},
    {"he": "איבר", "en": "element", "ar": "عنصر"},
    {"he": "אורך", "en": "length", "ar": "طول"},
    {"he": "שיטה סטטית", "en": "static method", "ar": "دالة ساكنة"},
    {"he": "שיטה", "en": "method", "ar": "دالة"},
    {"he": "לולאה", "en": "loop", "ar": "حلقة"},
    {"he": "חריגה", "en": "exception", "ar": "استثناء"},
    {"he": "משתנה", "en": "variable", "ar": "متغير"},
    {"he": "לולאת while", "en": "while loop", "ar": "حلقة while"},
    {"he": "תנאי", "en": "condition", "ar": "شرط"},
    {"he": "מספר שלם", "en": "integer", "ar": "عدد صحيح"},
    {"he": "סכום", "en": "sum", "ar": "مجموع"},
    {"he": "ממוצע", "en": "average", "ar": "معدل"},
    {"he": "מקסימום", "en": "maximum", "ar": "أكبر قيمة"},
    {"he": "מינימום", "en": "minimum", "ar": "أصغر قيمة"},
    {"he": "ספירה", "en": "count", "ar": "عدّ"},
]


# ─── Glossary loading ────────────────────────────────────────────
def _read_text(path: Path) -> str:
    for enc in ("utf-8-sig", "utf-8", "cp1255"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Cannot decode '{path}' (tried utf-8, utf-8-sig, cp1255).")


def _sniff_delimiter(sample: str) -> str:
    best, best_count = ",", sample.count(",")
    for cand in (";", "\t"):
        if sample.count(cand) > best_count:
            best, best_count = cand, sample.count(cand)
    return best


def _map_header(row: list) -> dict:
    """Maps a header row to column indexes. Returns {} if it isn't a header."""
    mapping = {}
    for idx, cell in enumerate(row):
        name = cell.strip().lstrip("#").strip().lower()
        for key, synonyms in COLUMN_NAMES.items():
            if name in synonyms and key not in mapping:
                mapping[key] = idx
    # A real header must at least identify Hebrew and Arabic
    return mapping if {"he", "ar"} <= set(mapping) else {}


def load_glossary(path: Path, overrides: dict = None,
                  include_unapproved: bool = False) -> tuple:
    """
    Loads a glossary CSV. Returns (entries, stats).

    Each entry: {"he": ..., "en": ..., "ar": ..., "approved": bool}

    Layout is auto-detected from a header row, which may be commented out:
        # hebrew,english,arabic,approved
        מערך,array,مصفوفة,TRUE

    - Column order and count are free; columns are matched by name.
    - Without a header, the first two columns are assumed to be Hebrew, Arabic.
    - An "approved" column filters the glossary (only TRUE rows are used,
      unless --include-unapproved is given).
    - Lines starting with # (other than the header) are ignored.
    - Comma / semicolon / tab separators, utf-8 / utf-8-sig / cp1255 encodings.
    """
    overrides = overrides or {}
    raw = _read_text(path)
    delimiter = _sniff_delimiter(raw[:4096])
    rows = list(csv.reader(raw.splitlines(), delimiter=delimiter))

    cols, header_row = {}, -1
    for i, row in enumerate(rows[:5]):
        if not row or not any(c.strip() for c in row):
            continue
        found = _map_header(row)
        if found:
            cols, header_row = found, i
            break

    if not cols:
        cols = {"he": 0, "ar": 1}
    cols.update(overrides)  # explicit --*-col wins
    if cols.get("en") in (cols.get("he"), cols.get("ar")):
        cols.pop("en", None)  # avoid showing the same column twice

    entries, seen = [], {}
    stats = {"rows": 0, "unapproved": 0, "duplicates": 0, "malformed": 0,
             "columns": dict(cols), "header": header_row >= 0}

    for i, row in enumerate(rows):
        if i == header_row:
            continue
        if not row or not any(c.strip() for c in row):
            continue
        if row[0].lstrip().startswith("#"):
            continue

        def get(key):
            idx = cols.get(key)
            return row[idx].strip() if idx is not None and idx < len(row) else ""

        he, ar, en = get("he"), get("ar"), get("en")
        if not he or not ar:
            stats["malformed"] += 1
            print(f"  warning: line {i + 1} — missing Hebrew or Arabic, skipped")
            continue

        approved = True
        if "approved" in cols:
            approved = get("approved").lower() in TRUE_VALUES
        if not approved and not include_unapproved:
            stats["unapproved"] += 1
            continue

        if he in seen:
            stats["duplicates"] += 1
            if seen[he] != ar:
                print(f"  warning: line {i + 1} — '{he}' already mapped to "
                      f"'{seen[he]}', ignoring '{ar}'")
            continue

        seen[he] = ar
        entries.append({"he": he, "en": en, "ar": ar, "approved": approved})
        stats["rows"] += 1

    if not entries:
        raise ValueError(f"No usable term pairs found in '{path}'.")
    return entries, stats


def export_glossary(entries: list, path: Path):
    """Writes a glossary to CSV — useful as a starting template."""
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["hebrew", "english", "arabic", "approved"])
        for e in entries:
            writer.writerow([e["he"], e.get("en", ""), e["ar"],
                             "TRUE" if e.get("approved", True) else "FALSE"])


# ─── Term matching ───────────────────────────────────────────────
_pattern_cache = {}


def term_pattern(term: str):
    """
    Builds a boundary-aware regex for a term, so that 'ערך' does not match
    inside 'מערך' and 'C' does not match inside 'Cat'.
    Hebrew terms may carry a single clitic prefix (ה/ו/ב/ל/כ/מ/ש).
    """
    if term in _pattern_cache:
        return _pattern_cache[term]

    esc = re.escape(term)
    if re.match(f"^[{HEB}]", term):
        pat = f"(?<![{HEB}])[{PREFIX}]?{esc}(?![{HEB}])"
    elif term[0].isalnum():
        pat = rf"(?<![A-Za-z0-9_]){esc}(?![A-Za-z0-9_])"
    else:
        pat = esc  # symbols such as % ++ --

    compiled = re.compile(pat)
    _pattern_cache[term] = compiled
    return compiled


def collect_text(obj) -> str:
    """
    Collects translatable strings from a nested JSON object.
    Fields marked as code are skipped — code is never translated, and matching
    glossary terms inside it only creates noise.
    """
    if isinstance(obj, str):
        return obj
    if isinstance(obj, dict):
        if obj.get("type") == "code":
            return ""
        parts = []
        for key, value in obj.items():
            if key in ("code", "codeSnippet", "snippet"):
                continue
            parts.append(collect_text(value))
        return " ".join(parts)
    if isinstance(obj, list):
        return " ".join(collect_text(v) for v in obj)
    return ""


def relevant_glossary(glossary: list, question: dict) -> list:
    """
    Keeps the terms that actually appear in the question.
    Longer terms win: 'שיטה סטטית' suppresses a 'שיטה' match at the same spot,
    but a standalone 'שיטה' elsewhere is still kept.
    """
    haystack = collect_text(question)
    ordered = sorted(glossary, key=lambda e: len(e["he"]), reverse=True)

    taken, matched = [], []
    for entry in ordered:
        spans = [m.span() for m in term_pattern(entry["he"]).finditer(haystack)]
        fresh = [s for s in spans
                 if not any(t[0] <= s[0] and s[1] <= t[1] for t in taken)]
        if fresh:
            taken.extend(fresh)
            matched.append(entry)

    # Restore the original glossary order for a stable prompt
    order = {id(e): i for i, e in enumerate(glossary)}
    return sorted(matched, key=lambda e: order[id(e)])


def format_glossary(glossary: list) -> str:
    """Formats the glossary as aligned prompt lines, with English for context."""
    if not glossary:
        return ""
    labels = [f"{e['he']} ({e['en']})" if e.get("en") else e["he"] for e in glossary]
    width = max(len(l) for l in labels)
    return "\n".join(f"- {l.ljust(width)} -> {e['ar']}"
                     for l, e in zip(labels, glossary))


def check_glossary_usage(glossary: list, he_q: dict, ar_q: dict) -> list:
    """Returns terms that appeared in Hebrew but whose Arabic is missing in the output."""
    ar_text = collect_text(ar_q)
    return [e["he"] for e in glossary if e["ar"] not in ar_text]


# ─── Translation ─────────────────────────────────────────────────
def translate_question(client, question: dict, glossary: list) -> dict:
    """Translates a single question from Hebrew to Arabic."""
    glossary_block = ""
    if glossary:
        glossary_block = (
            "\n\nMANDATORY COMPUTER SCIENCE GLOSSARY — always use these exact "
            "Arabic translations (English is given only to disambiguate):\n"
            + format_glossary(glossary)
        )

    prompt = f"""You are a professional translator from Hebrew to Arabic,
specializing in programming education for high school students.

Translate the following JSON question object from Hebrew to Arabic.

STRICT RULES:
- Keep all fields with type "code" UNCHANGED — do not translate code
- Translate: topic, text, options (array items), explanation items with type "he"
- Keep the exact same JSON structure
- Arabic must be natural and appropriate for high school students
- Return ONLY valid JSON, no markdown, no explanation{glossary_block}

Input:
{json.dumps(question, ensure_ascii=False, indent=2)}"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    raw = response.choices[0].message.content.strip()
    # Remove markdown if present
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)


def option_to_string(option):
    """Converts an option (string or object) to a string."""
    if isinstance(option, str):
        return option
    elif isinstance(option, dict) and "text" in option:
        return option["text"]
    else:
        return str(option)


def safe_answer(q: dict) -> str:
    """Returns the correct answer text, tolerating a missing/invalid index."""
    options = q.get("options", [])
    idx = q.get("answer", 0)
    if isinstance(idx, int) and 0 <= idx < len(options):
        return option_to_string(options[idx])
    return ""


# ─── Excel output ────────────────────────────────────────────────
def save_excel(he_questions: list, ar_questions: list, output_path: str,
               glossary: list = None):
    """Saves an Excel file with Hebrew, Arabic and a correction column."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Translation"

    headers = [
        "Question #", "Topic (Hebrew)", "Topic (Arabic)",
        "Text (Hebrew)", "Text (Arabic)",
        "Correct Answer (Hebrew)", "Correct Answer (Arabic)",
        "All Options (Hebrew)", "All Options (Arabic)",
        "Correction"
    ]
    col_widths = [12, 18, 18, 30, 30, 20, 20, 35, 35, 30]

    header_fill = PatternFill("solid", fgColor="EEEDFE")
    fix_fill    = PatternFill("solid", fgColor="FFF3CD")
    header_font = Font(bold=True, color="3C3489")
    fix_font    = Font(bold=True, color="856404")

    for col, (h, w) in enumerate(zip(headers, col_widths), 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = fix_fill if h == "Correction" else header_fill
        cell.font = fix_font if h == "Correction" else header_font
        cell.alignment = Alignment(horizontal="right", vertical="center")
        ws.column_dimensions[cell.column_letter].width = w

    ws.row_dimensions[1].height = 20

    for i, (hq, aq) in enumerate(zip(he_questions, ar_questions), 2):
        he_options_str = " | ".join(option_to_string(o) for o in hq.get("options", []))
        ar_options_str = " | ".join(option_to_string(o) for o in aq.get("options", []))

        row = [
            i - 1,
            hq.get("topic", ""),
            aq.get("topic", ""),
            hq.get("text", ""),
            aq.get("text", ""),
            safe_answer(hq),
            safe_answer(aq),
            he_options_str,
            ar_options_str,
            ""  # Correction column — empty
        ]

        for col, val in enumerate(row, 1):
            cell = ws.cell(row=i, column=col, value=val)
            cell.alignment = Alignment(horizontal="right", vertical="top", wrap_text=True)

        ws.row_dimensions[i].height = 40

    ws.freeze_panes = "A2"

    # Second sheet — the glossary that was used for this run
    if glossary:
        gs = wb.create_sheet("Glossary")
        for col, h in enumerate(["Hebrew", "English", "Arabic"], 1):
            cell = gs.cell(row=1, column=col, value=h)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="right")
            gs.column_dimensions[cell.column_letter].width = 28
        for r, e in enumerate(glossary, 2):
            gs.cell(row=r, column=1, value=e["he"]).alignment = Alignment(horizontal="right")
            gs.cell(row=r, column=2, value=e.get("en", "")).alignment = Alignment(horizontal="left")
            gs.cell(row=r, column=3, value=e["ar"]).alignment = Alignment(horizontal="right")
        gs.freeze_panes = "A2"

    wb.save(output_path)


def print_help():
    print("""
translate_questions.py — Hebrew to Arabic question translator
=============================================================

WHAT IT DOES:
    Reads a JSON file of Hebrew questions, translates each question to Arabic
    with the OpenAI API, and writes two files next to the input file:
    an Arabic JSON ready for the quiz builder, and an Excel file for review.


HOW TO RUN
----------

    python3 translate_questions.py <json_file> [-g <glossary.csv>] [options]

This is the only command needed to produce a translation. Example:

    python3 translate_questions.py while_level01.json -g glossary.csv

Without -g, a small built-in glossary is used instead of a CSV file.

The run prints which glossary columns were detected before the first API call,
so you can stop it with Ctrl+C if the mapping looks wrong.


OUTPUT (saved in the same folder as the input file):
    <name>_ar.json       Arabic JSON — ready to use in the quiz builder
    <name>_review.xlsx   Excel for review: Hebrew and Arabic side by side,
                         an empty "Correction" column, and a "Glossary" sheet


OPTIONS
-------
    -g, --glossary <csv>   CSV file with a Hebrew->Arabic terminology table.
                           The terms are injected into the translation prompt.
    --include-unapproved   Also use rows whose "approved" column is FALSE.
                           Default: only TRUE rows are used.
    --full-glossary        Send the entire glossary with every question.
                           Default: only the terms that actually appear in the
                           question are sent — cheaper and more accurate.
    --he-col N             Override the detected column numbers (1-based),
    --ar-col N             e.g. --he-col 1 --ar-col 3
    --en-col N             Needed only if auto-detection gets it wrong.
    --approved-col N
    -h, --help, -?         Show this help message


UTILITY COMMANDS (optional — these do not translate anything)
-------------------------------------------------------------
    --check-glossary <csv>
        Loads the glossary, prints which columns were detected and how many
        terms are in use, then exits. No API key needed, no files written.
        Handy after editing the glossary — especially after re-saving it from
        Excel, which can change the encoding or the separator.

            python3 translate_questions.py --check-glossary glossary.csv

    --export-glossary <csv>
        Writes the built-in glossary to a CSV file, as a starting template.

            python3 translate_questions.py --export-glossary my_glossary.csv


GLOSSARY CSV FORMAT
-------------------
    # hebrew,english,arabic,approved
    מערך,array,مصفوفة,TRUE
    לולאה,loop,حلقة,TRUE

    Columns are matched by their header names, so order and count are free;
    a plain two-column hebrew,arabic file works too. The header may be
    commented out with #, and so may any other line. Rows marked FALSE in
    the "approved" column are skipped by default.

    Comma / semicolon / tab separators and utf-8, utf-8-sig and cp1255
    encodings are all supported, so a file saved from Excel works as-is.

    The english column is optional. When present it is sent to the model as
    disambiguation context — useful when two Hebrew terms share one Arabic
    translation.


SETUP (one time only)
---------------------
    1. Activate the virtual environment:
           source venv/bin/activate
    2. Install dependencies:
           pip install openai openpyxl
    3. Set your OpenAI API key:
           export OPENAI_API_KEY="sk-..."


EXAMPLES
--------
    Translate with your glossary:
        python3 translate_questions.py while_level01.json -g glossary.csv

    Translate a file in another folder:
        python3 translate_questions.py ../questions/for_level02.json -g glossary.csv

    Include terms not yet approved:
        python3 translate_questions.py while_level01.json -g glossary.csv --include-unapproved

    Verify the glossary file only:
        python3 translate_questions.py --check-glossary glossary.csv
""")


def report_glossary(entries: list, stats: dict, path: Path):
    """Prints a summary of a loaded glossary."""
    cols = ", ".join(f"{k}=col{v + 1}" for k, v in sorted(stats["columns"].items()))
    print(f"Glossary: {path.name}")
    print(f"  Columns detected : {cols}"
          f"{'' if stats['header'] else '  (no header — positional fallback)'}")
    print(f"  Terms in use     : {stats['rows']}")
    if stats["unapproved"]:
        print(f"  Skipped (FALSE)  : {stats['unapproved']}  "
              f"(use --include-unapproved to include them)")
    if stats["duplicates"]:
        print(f"  Duplicates       : {stats['duplicates']}")
    if stats["malformed"]:
        print(f"  Malformed rows   : {stats['malformed']}")


def take_value(args, flag):
    """Extracts '--flag value' from args, returning the value or None."""
    if flag not in args:
        return None
    i = args.index(flag)
    if i + 1 >= len(args):
        print(f"Error: {flag} requires a value.")
        sys.exit(1)
    value = args[i + 1]
    del args[i:i + 2]
    return value


def main():
    args = sys.argv[1:]

    if not args or args[0] in ("-h", "--help", "-?"):
        print_help()
        sys.exit(0)

    # Column overrides (1-based on the command line, 0-based internally)
    overrides = {}
    for flag, key in (("--he-col", "he"), ("--ar-col", "ar"),
                      ("--en-col", "en"), ("--approved-col", "approved")):
        val = take_value(args, flag)
        if val is not None:
            if not val.isdigit() or int(val) < 1:
                print(f"Error: {flag} expects a column number (1 or higher).")
                sys.exit(1)
            overrides[key] = int(val) - 1

    include_unapproved = "--include-unapproved" in args
    if include_unapproved:
        args.remove("--include-unapproved")
    full_glossary = "--full-glossary" in args
    if full_glossary:
        args.remove("--full-glossary")

    # --export-glossary runs on its own, no API key needed
    export_path = take_value(args, "--export-glossary")
    if export_path:
        export_glossary(DEFAULT_GLOSSARY, Path(export_path))
        print(f"Built-in glossary written to: {export_path} "
              f"({len(DEFAULT_GLOSSARY)} terms)")
        sys.exit(0)

    # --check-glossary validates a file, no API key needed
    check_path = take_value(args, "--check-glossary")
    if check_path:
        p = Path(check_path)
        if not p.exists():
            print(f"Error: file '{p}' not found.")
            sys.exit(1)
        try:
            entries, stats = load_glossary(p, overrides, include_unapproved)
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)
        report_glossary(entries, stats, p)
        print("\nFirst 5 terms:")
        for e in entries[:5]:
            en = f" ({e['en']})" if e.get("en") else ""
            print(f"  {e['he']}{en} -> {e['ar']}")
        sys.exit(0)

    glossary_path = take_value(args, "--glossary") or take_value(args, "-g")

    positional = [a for a in args if not a.startswith("-")]
    unknown = [a for a in args if a.startswith("-")]
    if unknown:
        print(f"Error: unknown option '{unknown[0]}'. Use --help.")
        sys.exit(1)
    if not positional:
        print("Error: no input JSON file given. Use --help.")
        sys.exit(1)

    if not API_KEY:
        print("Error: OPENAI_API_KEY is not set.")
        print("Run: export OPENAI_API_KEY='sk-...'")
        print("Or insert the key directly in the API_KEY line of the script.")
        sys.exit(1)

    input_path = Path(positional[0])
    if not input_path.exists():
        print(f"Error: file '{input_path}' not found.")
        sys.exit(1)

    # Load glossary
    if glossary_path:
        gp = Path(glossary_path)
        if not gp.exists():
            print(f"Error: glossary file '{gp}' not found.")
            sys.exit(1)
        try:
            glossary, stats = load_glossary(gp, overrides, include_unapproved)
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)
        report_glossary(glossary, stats, gp)
    else:
        glossary = DEFAULT_GLOSSARY
        print(f"Glossary: {len(glossary)} built-in terms "
              f"(use -g <csv> to supply your own)")

    with open(input_path, encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        he_questions = data
    else:
        he_questions = data.get("questionsHe") or data.get("questions") or []
    if not isinstance(he_questions, list) or not he_questions:
        print("Error: no questions found in file.")
        sys.exit(1)

    print(f"Loaded {len(he_questions)} questions from {input_path.name}\n")

    client = OpenAI(api_key=API_KEY)
    ar_questions = []
    warnings = []
    used_terms = set()

    for i, q in enumerate(he_questions, 1):
        active = glossary if full_glossary else relevant_glossary(glossary, q)
        used_terms.update(e["he"] for e in active)
        print(f"Translating question {i}/{len(he_questions)} "
              f"({len(active)} terms)...", end=" ", flush=True)
        try:
            ar_q = translate_question(client, q, active)
            ar_questions.append(ar_q)
            missing = check_glossary_usage(active, q, ar_q)
            if missing:
                warnings.append((i, missing))
                print(f"done — check: {', '.join(missing)}")
            else:
                print("done")
        except Exception as e:
            print(f"ERROR: {e}")
            sys.exit(1)

    base = input_path.stem
    json_out  = input_path.parent / f"{base}_ar.json"
    excel_out = input_path.parent / f"{base}_review.xlsx"

    with open(json_out, "w", encoding="utf-8") as f:
        json.dump({"questionsAr": ar_questions}, f, ensure_ascii=False, indent=2)

    save_excel(he_questions, ar_questions, str(excel_out), glossary)

    print(f"\nDone!")
    print(f"  Arabic JSON : {json_out}")
    print(f"  Excel review: {excel_out}")
    print(f"  Glossary terms actually matched: {len(used_terms)}/{len(glossary)}")

    if warnings:
        print(f"\nGlossary check — {len(warnings)} question(s) may not follow "
              f"the glossary:")
        for num, terms in warnings:
            print(f"  Question {num}: {', '.join(terms)}")


if __name__ == "__main__":
    main()
