"""
translate_all.py
----------------
Batch wrapper around translate_questions.py.

Scans a folder for question JSON files, skips the ones that were already
translated, and translates only what is left. Safe to re-run: adding new
question files and running it again translates only the new ones.

A file is SKIPPED when:
    - its name ends with _ar.json          (it is itself a translation)
    - a matching <name>_ar.json exists     (already translated)
    - it contains no questions array       (not a question file)

Translation, glossary, model and cost: translate_questions.py and core_link.py
(the shared core of translate-he-ar).

Usage:
    python3 translate_all.py units/unit4/4.1 --dry-run
    python3 translate_all.py units/unit4/4.1

Requirements:
    translate_questions.py and core_link.py in the same folder as this script.
    pip install openai openpyxl
    export OPENAI_API_KEY="sk-..."
"""

import json
import sys
from pathlib import Path

# Reuse everything from the single-file translator
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import translate_questions as tq
except ImportError:
    print("Error: translate_questions.py must be in the same folder as this script.")
    sys.exit(1)
import core_link


SUFFIX = "_ar"


def load_questions(path: Path):
    """Returns ("ok", questions), or ("skip"/"error", reason)."""
    try:
        questions = tq.load_questions(path)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        return ("error", f"invalid JSON — {e}")

    if not isinstance(questions, list) or not questions:
        return ("skip", "no questions array")
    if not all(isinstance(q, dict) for q in questions):
        return ("skip", "questions are not objects")
    return ("ok", questions)


def scan_folder(folder: Path, recursive: bool, force: bool):
    """Splits the JSON files in a folder into (to_translate, skipped)."""
    pattern = "**/*.json" if recursive else "*.json"
    todo, skipped = [], []

    for path in sorted(folder.glob(pattern)):
        if path.stem.endswith(SUFFIX):
            skipped.append((path, "is a translation"))
            continue

        target = path.parent / f"{path.stem}{SUFFIX}.json"
        if target.exists() and not force:
            skipped.append((path, f"already translated -> {target.name}"))
            continue

        status, payload = load_questions(path)
        if status != "ok":
            skipped.append((path, payload))
            continue

        todo.append((path, payload))

    return todo, skipped


def translate_file(client, path: Path, questions: list, glossary: list,
                   full_glossary: bool, include_unapproved: bool):
    """
    Translates one file. Writes the outputs only after all questions succeeded,
    so a failure never leaves a half-written translation behind.
    Returns (ok: bool, message: str, warnings: list).
    """
    ar_questions, warnings = [], []
    total = len(questions)

    for i, q in enumerate(questions, 1):
        print(f"    question {i}/{total}...", end=" ", flush=True)
        try:
            ar_q, n_terms, problems = tq.translate_one(client, q, glossary, full_glossary,
                                                       include_unapproved)
        except Exception as e:
            print("FAILED")
            return False, f"question {i}: {e}", warnings

        ar_questions.append(ar_q)
        if problems:
            warnings.append((i, problems))
            print(f"done ({n_terms} terms) — check: {', '.join(problems)}")
        else:
            print(f"done ({n_terms} terms)")

    json_out, excel_out = tq.write_outputs(path, questions, ar_questions, glossary)

    return True, f"{json_out.name} + {excel_out.name}", warnings


def print_help():
    print("""
translate_all.py — batch translator for a folder of question files
==================================================================

WHAT IT DOES:
    Scans a folder for question JSON files and translates only the ones that
    have not been translated yet. Re-running it after adding new question
    files translates just the new ones — nothing is redone or overwritten.

    A file is skipped when its name ends with _ar.json, when a matching
    <name>_ar.json already exists, or when it holds no questions array.


HOW TO RUN
----------

    python3 translate_all.py <folder> [options]

    <folder>   Folder holding the question JSON files.
               Optional — defaults to the folder you are running from.

Example:

    python3 translate_all.py units/unit4/4.1 --dry-run

The script first prints the plan — which files will be translated and which
are skipped and why — and asks for confirmation before spending any API calls.
Add --dry-run to see the plan and a cost estimate, and stop there.


OUTPUT (per translated file, saved next to the source file):
    <name>_ar.json       Arabic JSON — ready to use in the quiz builder
    <name>_review.xlsx   Excel for review, with a "Correction" column


OPTIONS
-------
    -g, --glossary <csv>   Glossary CSV. Default: glossary.csv of translate-he-ar
                           (see core_link.py).
    --dry-run              Show the plan and a cost estimate, and exit. No API
                           calls, no files written, no API key needed.
    -y, --yes              Skip the confirmation prompt.
    -f, --force            Re-translate files that already have an _ar.json,
                           overwriting the previous output.
    -r, --recursive        Also scan subfolders.
    --include-unapproved   Also use glossary rows whose "approved" is FALSE.
    --full-glossary        Send the entire glossary with every question.
    --stop-on-error        Abort the whole run if a file fails.
                           Default: report it, move on to the next file.
    -h, --help, -?         Show this help message


SETUP (one time only)
---------------------
    export OPENAI_API_KEY="sk-..."          (never in a file)
    export TRANSLATE_MODEL=<model id>       (optional; default in core.py)
""")


def main():
    args = sys.argv[1:]

    # No arguments, or an explicit help flag — show the help screen
    if not args or args[0] in ("-h", "--help", "-?"):
        print_help()
        sys.exit(0)

    dry_run        = "--dry-run" in args
    assume_yes     = any(a in args for a in ("-y", "--yes"))
    force          = any(a in args for a in ("-f", "--force"))
    recursive      = any(a in args for a in ("-r", "--recursive"))
    full_glossary  = "--full-glossary" in args
    include_unappr = "--include-unapproved" in args
    stop_on_error  = "--stop-on-error" in args

    flags = {"--dry-run", "-y", "--yes", "-f", "--force", "-r", "--recursive",
             "--full-glossary", "--include-unapproved", "--stop-on-error"}
    args = [a for a in args if a not in flags]

    glossary_path = None
    for flag in ("--glossary", "-g"):
        if flag in args:
            i = args.index(flag)
            if i + 1 >= len(args):
                print(f"Error: {flag} requires a value.")
                sys.exit(1)
            glossary_path = args[i + 1]
            del args[i:i + 2]

    unknown = [a for a in args if a.startswith("-")]
    if unknown:
        print(f"Error: unknown option '{unknown[0]}'. Use --help.")
        sys.exit(1)

    positional = [a for a in args if not a.startswith("-")]
    folder = Path(positional[0]) if positional else Path(".")
    if not folder.is_dir():
        print(f"Error: '{folder}' is not a folder.")
        sys.exit(1)

    # ─── Plan ────────────────────────────────────────────────────
    todo, skipped = scan_folder(folder, recursive, force)

    print(f"Scanning: {folder.resolve()}"
          f"{' (including subfolders)' if recursive else ''}\n")

    if skipped:
        print(f"Skipping {len(skipped)} file(s):")
        for path, reason in skipped:
            print(f"  - {path.name:<32} {reason}")
        print()

    if not todo:
        print("Nothing to translate — every question file already has a "
              "translation.")
        print("Use --force to re-translate them anyway.")
        sys.exit(0)

    total_questions = sum(len(q) for _, q in todo)
    print(f"To translate — {len(todo)} file(s), {total_questions} question(s):")
    for path, questions in todo:
        print(f"  - {path.name:<32} {len(questions)} questions")
    print()

    # ─── Glossary and estimate ───────────────────────────────────
    core_link.run_header()
    glossary = core_link.load_glossary(glossary_path)
    all_questions = [q for _, qs in todo for q in qs]
    core_link.print_estimate(*tq.estimate(all_questions, glossary, full_glossary,
                                          include_unappr))
    print()

    if dry_run:
        print("Dry run — nothing was translated.")
        sys.exit(0)

    if not assume_yes:
        answer = input(f"Translate {len(todo)} file(s), "
                       f"{total_questions} question(s)? [y/N] ").strip().lower()
        if answer not in ("y", "yes"):
            print("Cancelled.")
            sys.exit(0)
        print()

    # ─── Run ─────────────────────────────────────────────────────
    client = core_link.make_client()
    done, failed, all_warnings = [], [], []

    for n, (path, questions) in enumerate(todo, 1):
        print(f"[{n}/{len(todo)}] {path.name}")
        ok, message, warnings = translate_file(client, path, questions,
                                               glossary, full_glossary, include_unappr)
        if ok:
            done.append((path, message))
            print(f"    -> {message}\n")
            if warnings:
                all_warnings.append((path.name, warnings))
        else:
            failed.append((path, message))
            print(f"    -> FAILED: {message}\n")
            if stop_on_error:
                print("Stopping (--stop-on-error).")
                break

    # ─── Summary ─────────────────────────────────────────────────
    print("=" * 60)
    print(f"Translated : {len(done)} file(s)")
    for path, message in done:
        print(f"  {path.name} -> {message}")
    if failed:
        print(f"Failed     : {len(failed)} file(s)")
        for path, message in failed:
            print(f"  {path.name}: {message}")
        print("  These files were left untranslated — re-run to retry them.")

    core_link.print_cost()

    if all_warnings:
        print("\nCheck these questions — glossary term missing in the Arabic, "
              "or Hebrew left:")
        for name, warnings in all_warnings:
            for num, terms in warnings:
                print(f"  {name} question {num}: {', '.join(terms)}")

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
