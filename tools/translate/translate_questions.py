"""
translate_questions.py
----------------------
Translates a JSON file of closed questions from Hebrew to Arabic, using the OpenAI
API through the shared translation core (core_link.py). Writes an Arabic JSON
file and an Excel review file next to the input.

One question = one call. The question object is sent as JSON with the relevant
glossary terms; fields of type "code" are kept unchanged.

From core (v2): model (TRANSLATE_MODEL), temperature or reasoning_effort, retry on
rate limits, token usage and cost, glossary loading (glossary.csv of translate-he-ar)
and filtering, JSON parsing of the answer, Arabic punctuation (؟ -> ?).
The base set of terms is EXERCISE_CORE_TERMS (core_link.py).

New compared with translate_questions_06:
- Glossary filtering is core.filter_glossary (start of a word, optional prefix
  letter) plus the exercises' base set, instead of the script's own matching.
- No built-in glossary, no column auto-detection: the course glossary.csv format.
- The API key comes only from OPENAI_API_KEY. A preflight call checks the model.
- --dry-run prints the plan and a cost estimate without calling the API.
- An answer that still contains Hebrew is reported.
- The code is copied back from the Hebrew after translation (keep_code): code, also
  as an array of frames, codeLines with "---" frame marks, gaps, output, code blocks
  of the explanation. The model cannot change it.

Output (next to the input file):
    <name>_ar.json       {"questionsAr": [...]}  — for the quiz builder
    <name>_review.xlsx   Hebrew and Arabic side by side, an empty "Correction" column
                         (read back by json_updater_from_excel.html), a "Glossary" sheet

Usage:
    python3 translate_questions.py useStatic_3.1_01.json --dry-run
    python3 translate_questions.py useStatic_3.1_01.json
    python3 translate_questions.py --check-glossary
Requirements: openai, openpyxl (not needed for --dry-run / --check-glossary)
"""

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core_link
from core_link import core

TEMPERATURE = 0   # used only by classic models; core decides


# ─── Text of a question ──────────────────────────────────────────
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


def map_strings(obj, fn):
    """Applies fn to every translatable string (code fields are left alone)."""
    if isinstance(obj, str):
        return fn(obj)
    if isinstance(obj, dict):
        if obj.get("type") == "code":
            return obj
        return {k: (v if k in ("code", "codeSnippet", "snippet") else map_strings(v, fn))
                for k, v in obj.items()}
    if isinstance(obj, list):
        return [map_strings(v, fn) for v in obj]
    return obj


def question_terms(question, glossary, full_glossary=False, include_unapproved=False):
    """The glossary terms sent with this question."""
    if full_glossary:
        return [e for e in glossary if e["approved"] or include_unapproved]
    return core_link.filter_terms(collect_text(question), glossary,
                                  approved_only=not include_unapproved)


def format_glossary(glossary: list) -> str:
    """Formats the glossary as aligned prompt lines, with English for context."""
    if not glossary:
        return ""
    labels = [f"{e['hebrew']} ({e['english']})" if e.get("english") else e["hebrew"]
              for e in glossary]
    width = max(len(l) for l in labels)
    return "\n".join(f"- {l.ljust(width)} -> {e['arabic']}"
                     for l, e in zip(labels, glossary))


def check_glossary_usage(glossary: list, he_q: dict, ar_q: dict) -> list:
    """
    Terms found in the Hebrew question whose Arabic is missing in the output.
    Only terms that occur in the question are checked, not the base set.
    """
    found = core_link.filter_terms(collect_text(he_q), glossary, with_core=False)
    ar_text = collect_text(ar_q)
    return [e["hebrew"] for e in found if e["arabic"] not in ar_text]


# ─── Translation ─────────────────────────────────────────────────
def build_prompt(question: dict, glossary: list) -> str:
    glossary_block = ""
    if glossary:
        glossary_block = (
            "\n\nMANDATORY COMPUTER SCIENCE GLOSSARY — always use these exact "
            "Arabic translations (English is given only to disambiguate):\n"
            + format_glossary(glossary)
        )

    return f"""You are a professional translator from Hebrew to Arabic,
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


def translate_question(client, question: dict, glossary: list) -> dict:
    """Translates a single question from Hebrew to Arabic."""
    response = core.call_llm_with_retry(
        client, [{"role": "user", "content": build_prompt(question, glossary)}], TEMPERATURE)
    ar_q = core.parse_model_json(response.choices[0].message.content)
    return map_strings(ar_q, core.normalize_arabic_punctuation)


CODE_FIELDS = ("code", "codeLines", "gaps", "output")


def keep_code(he_q: dict, ar_q: dict) -> dict:
    """
    Puts the code back from the Hebrew question, whatever the model returned:
    code (a string, or an array of frames), codeLines (with "---" frame marks), gaps,
    output, and explanation blocks of type "code" (by position).
    """
    ar_q = dict(ar_q)
    for key in CODE_FIELDS:
        if key in he_q:
            ar_q[key] = he_q[key]
    he_exp, ar_exp = he_q.get("explanation"), ar_q.get("explanation")
    if isinstance(he_exp, list) and isinstance(ar_exp, list) and len(he_exp) == len(ar_exp):
        ar_q["explanation"] = [h if isinstance(h, dict) and h.get("type") == "code" else a
                               for h, a in zip(he_exp, ar_exp)]
    return ar_q


def translate_one(client, question, glossary, full_glossary=False, include_unapproved=False):
    """Translate one question. Returns (ar_question, n_terms, problems)."""
    active = question_terms(question, glossary, full_glossary, include_unapproved)
    ar_q = keep_code(question, translate_question(client, question, active))
    problems = check_glossary_usage(glossary, question, ar_q)
    if core.has_leftover_hebrew(collect_text(ar_q)):
        problems = ["HEBREW LEFT"] + problems
    return ar_q, len(active), problems


def estimate(questions, glossary, full_glossary=False, include_unapproved=False):
    """(prompt tokens, completion tokens) — rough estimate for a list of questions."""
    t_in = t_out = 0
    for q in questions:
        active = question_terms(q, glossary, full_glossary, include_unapproved)
        t_in += core_link.estimate_tokens(build_prompt(q, active))
        t_out += round(core_link.estimate_tokens(json.dumps(q, ensure_ascii=False, indent=2)) * 1.1)
    return t_in, t_out


def load_questions(path: Path):
    """The Hebrew questions of a file: a list, or {"questionsHe": [...]}, or {"questions": [...]}."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return data.get("questionsHe") or data.get("questions") or []
    return []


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


# ─── Output ──────────────────────────────────────────────────────
def save_excel(he_questions: list, ar_questions: list, output_path: str,
               glossary: list = None):
    """Saves an Excel file with Hebrew, Arabic and a correction column."""
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment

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
            gs.cell(row=r, column=1, value=e["hebrew"]).alignment = Alignment(horizontal="right")
            gs.cell(row=r, column=2, value=e.get("english", "")).alignment = Alignment(horizontal="left")
            gs.cell(row=r, column=3, value=e["arabic"]).alignment = Alignment(horizontal="right")
        gs.freeze_panes = "A2"

    wb.save(output_path)


def write_outputs(path: Path, he_questions, ar_questions, glossary):
    """Writes <name>_ar.json and <name>_review.xlsx next to the input. Returns both paths."""
    json_out = path.parent / f"{path.stem}_ar.json"
    excel_out = path.parent / f"{path.stem}_review.xlsx"
    with open(json_out, "w", encoding="utf-8") as f:
        json.dump({"questionsAr": ar_questions}, f, ensure_ascii=False, indent=2)
    save_excel(he_questions, ar_questions, str(excel_out),
               [e for e in glossary if e["approved"]])
    return json_out, excel_out


# ─── Main ────────────────────────────────────────────────────────
def main():
    p = argparse.ArgumentParser(
        description="Translate a JSON file of closed questions from Hebrew to Arabic.",
        epilog="The API key is read from OPENAI_API_KEY; the model from TRANSLATE_MODEL "
               "(default in core.py).\nFor a whole folder: translate_all.py.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input", nargs="?", help="Hebrew question JSON file")
    p.add_argument("-g", "--glossary", default=None,
                   help=f"Glossary CSV (default: {core_link.GLOSSARY_PATH})")
    p.add_argument("--dry-run", action="store_true",
                   help="Show terms per question and a cost estimate; no API call, no files")
    p.add_argument("--check-glossary", action="store_true",
                   help="Load the glossary, print a summary and exit")
    p.add_argument("--include-unapproved", action="store_true",
                   help="Also send terms marked approved=FALSE")
    p.add_argument("--full-glossary", action="store_true",
                   help="Send the whole glossary with every question (expensive)")
    args = p.parse_args()

    if args.check_glossary:
        glossary = core_link.load_glossary(args.glossary)
        for e in glossary[:5]:
            print(f"  {e['hebrew']} ({e['english']}) -> {e['arabic']}")
        base = [t for t in core_link.EXERCISE_CORE_TERMS
                if t not in {e["hebrew"] for e in glossary}]
        print(f"Base set: {len(core_link.EXERCISE_CORE_TERMS)} terms, "
              f"{len(base)} not in the glossary{': ' + ', '.join(base) if base else ''}")
        return
    if not args.input:
        p.error("no input JSON file given")

    input_path = Path(args.input)
    if not input_path.exists():
        sys.exit(f"Error: file '{input_path}' not found.")
    he_questions = load_questions(input_path)
    if not isinstance(he_questions, list) or not he_questions:
        sys.exit("Error: no questions found in file.")

    core_link.run_header()
    glossary = core_link.load_glossary(args.glossary)
    print(f"Loaded {len(he_questions)} questions from {input_path.name}\n")

    if args.dry_run:
        for i, q in enumerate(he_questions, 1):
            n = len(question_terms(q, glossary, args.full_glossary, args.include_unapproved))
            print(f"  question {i}: {n} terms")
        core_link.print_estimate(*estimate(he_questions, glossary, args.full_glossary,
                                           args.include_unapproved))
        print("\nDry run — nothing sent, nothing written.")
        return

    client = core_link.make_client()
    ar_questions, warnings = [], []
    for i, q in enumerate(he_questions, 1):
        print(f"Translating question {i}/{len(he_questions)}...", end=" ", flush=True)
        try:
            ar_q, n_terms, problems = translate_one(client, q, glossary, args.full_glossary,
                                                    args.include_unapproved)
        except Exception as e:
            print(f"ERROR: {e}")
            sys.exit(1)
        ar_questions.append(ar_q)
        if problems:
            warnings.append((i, problems))
            print(f"done ({n_terms} terms) — check: {', '.join(problems)}")
        else:
            print(f"done ({n_terms} terms)")

    json_out, excel_out = write_outputs(input_path, he_questions, ar_questions, glossary)
    print(f"\nDone!")
    print(f"  Arabic JSON : {json_out}")
    print(f"  Excel review: {excel_out}")
    core_link.print_cost()

    if warnings:
        print(f"\nCheck {len(warnings)} question(s) — glossary term missing in the "
              f"Arabic, or Hebrew left:")
        for num, terms in warnings:
            print(f"  Question {num}: {', '.join(terms)}")


if __name__ == "__main__":
    main()
