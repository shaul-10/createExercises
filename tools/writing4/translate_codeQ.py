"""
translate_codeQ.py
---------------
Translates the writing questions of unit 4 (tools/writing4) from Hebrew to Arabic, through
the shared translation core (tools/translate/core_link.py -> translate-he-ar/core.py and
glossary.csv, read-only). Writes <chapter>/writing/exercises_ar.json; build.py then writes
the Arabic page next to the Hebrew one.

    python3 tools/writing4/translate_codeQ.py units/unit4 --dry-run   # the plan and the cost
    python3 tools/writing4/translate_codeQ.py units/unit4             # translate (the API)
    python3 tools/writing4/translate_codeQ.py units/unit4 --check     # check the translations

The folder: a unit (every 4.X/writing inside), a chapter, or its writing folder.

- One call per question. Sent: the title, the full first sentence ("The class X
  represents ...": in Arabic the word changes with its place in the sentence), the
  description and the requirements. The English goes next to it, for understanding only.
- Every <code>...</code> becomes a numbered mark ⟦C1⟧ and is put back after the model: the
  code never goes through it.
- The glossary terms: those found in the text (core.filter_glossary) and the exercises' base
  set, without units/unitN/writing_translation.json "skip_terms" ("*": every question, or a
  class name) - there the word has another meaning. A two-word term with ה in its second word
  ("שיטות האחזור") is also looked for in a copy of the text without ה at the start of words.
- The same Hebrew string gets the same Arabic everywhere (the first translation, in the
  order of the chapters; what is already in the files comes first).
- A question is translated again only when it is new or its Hebrew changed (a fingerprint
  in the file): a manual correction of another question stays.
- After each question: the checks of ar_checks.check (errors) and the glossary terms of the
  text missing in the Arabic (warnings). The file is written after every question.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "translate")]
import ar_checks  # noqa: E402
import build  # noqa: E402

OUT_NAME = "exercises_ar.json"
SKIP_NAME = "writing_translation.json"


def chapters(folder):
    """The writing folders under folder, in chapter order."""
    p = Path(folder).resolve()
    if (p / "exercises.py").is_file():
        return [p]
    if (p / "writing/exercises.py").is_file():
        return [p / "writing"]
    found = [w.parent for w in p.glob("*/writing/exercises.py")]
    return sorted(found, key=lambda w: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", w.parent.name)])


def skip_terms(writing):
    """{"*": [...], "Cls": [...]} from the unit's writing_translation.json (or empty)."""
    for d in (writing.parent.parent, writing.parent, writing):
        f = d / SKIP_NAME
        if f.is_file():
            return json.loads(f.read_text("utf-8")).get("skip_terms", {})
    return {}


def load_out(writing):
    f = writing / OUT_NAME
    if f.is_file():
        return json.loads(f.read_text("utf-8"))
    return {"about": "Arabic of the writing questions, by class name (tools/writing4/translate_codeQ.py). "
                     "'hash' is the fingerprint of the Hebrew: a manual correction is kept until it changes.",
            "questions": {}}


def save_out(writing, data):
    (writing / OUT_NAME).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")


def plain(fields):
    """The text of a question for the glossary search: without code."""
    return " ".join(ar_checks.CODE.sub(" ", s) for _, s in ar_checks.strings(fields))


def terms_for(core_link, glossary, fields, cls, skip):
    text = plain(fields)
    terms = core_link.filter_terms(text, glossary)
    # a two-word term with ה in its second word: also in the text without ה at the start of words
    no_he = re.sub(r"(?<![\u05d0-\u05ea])([ובלכמש]?)ה(?=[\u05d0-\u05ea]{2})", r"\1", text)
    have = {e["hebrew"] for e in terms}
    terms += [e for e in core_link.filter_terms(no_he, glossary, with_core=False)
              if " " in e["hebrew"] and e["hebrew"] not in have]
    drop = set(skip.get("*", [])) | set(skip.get(cls, []))
    return [e for e in terms if e["hebrew"] not in drop]


def format_terms(terms):
    labels = [f"{e['hebrew']} ({e['english']})" if e.get("english") else e["hebrew"] for e in terms]
    width = max((len(x) for x in labels), default=0)
    return "\n".join(f"- {x.ljust(width)} -> {e['arabic']}" for x, e in zip(labels, terms))


def build_prompt(masked, english, terms, strict=False):
    en = "\n".join([f"title: {english['title']}", english["represents"]]
                   + ([english["desc"]] if english["desc"] else [])
                   + [f"{n}. {r}" for n, r in enumerate(english["reqs"], 1)])
    glossary = ("\n\nMANDATORY COMPUTER SCIENCE GLOSSARY - use these exact Arabic translations, but a term "
                "applies ONLY when its meaning in English (in parentheses) is its meaning in the sentence:\n"
                + format_terms(terms)) if terms else ""
    strict_rule = ("\n- CRITICAL: a previous attempt left Hebrew words untranslated. Translate EVERY Hebrew word."
                   if strict else "")
    return f"""You are a professional translator from Hebrew to Arabic, specializing in programming
education for high school students (a Java course).

Translate the Hebrew JSON object below to Arabic: an exercise that asks to write a class.

STRICT RULES:
- Translate every string: title, represents (a full sentence), desc, and each item of reqs
- Keep every mark like ⟦C1⟧ exactly as it is, once, in the right place in the sentence: it stands
  for a piece of Java code
- Keep HTML tags such as <p> and <strong> as they are
- Keep the numbers as they are, in Western digits (0-9)
- Keep the same number of items in reqs, in the same order
- No Latin letters outside the marks; no hyphen right before an operator
- Always use the standard question mark "?" - never "؟"
- Arabic must be natural and appropriate for high school students; address the students in the plural,
  as the Hebrew does
- Return ONLY valid JSON with the same keys, no markdown, no explanation{strict_rule}

The same exercise in English, for understanding only (do not translate it, do not copy it):
{en}{glossary}

Input:
{json.dumps(masked, ensure_ascii=False)}"""


def translate_question(core, client, fields, english, terms):
    """The Arabic fields (marks put back), or raises ValueError."""
    masked, codes = ar_checks.mask_code(fields)
    for strict in (False, True):
        messages = [{"role": "user", "content": build_prompt(masked, english, terms, strict)}]
        raw = core.call_llm_with_retry(client, messages).choices[0].message.content
        try:
            ar = core.parse_model_json(raw)
        except json.JSONDecodeError:
            if strict:
                raise ValueError(f"the answer is not JSON: {raw[:200]!r}")
            continue
        if not isinstance(ar, dict) or any(k not in ar for k in ar_checks.FIELDS):
            if strict:
                raise ValueError(f"the answer lacks fields: {str(ar)[:200]}")
            continue
        if not strict and any(core.has_hebrew_letters(s) for _, s in ar_checks.strings(ar) if isinstance(s, str)):
            continue                                            # once more, strictly
        break
    # a missing or doubled mark is left for ar_checks.check: it shows as code that differs
    return ar_checks.unmask({k: ar[k] for k in ar_checks.FIELDS}, codes)


def same_strings(canon, he, ar):
    """The same Hebrew string -> the first Arabic it got."""
    out = dict(ar)
    out["reqs"] = list(ar["reqs"])
    for (name, h), (_, a) in zip(ar_checks.strings(he), ar_checks.strings(ar)):
        if not h:
            continue
        if h in canon:
            a = canon[h]
            if name.startswith("reqs "):
                out["reqs"][int(name.split()[1]) - 1] = a
            else:
                out[name] = a
        else:
            canon[h] = a
    return out


def plan(folder):
    """[(writing, ch, [(cls, e, todo)])] - todo: the question needs a translation."""
    result = []
    for w in chapters(folder):
        ch, exs = build.load(str(w))
        later = [e["cls"] for e in exs if e.get("tester")]
        if later:                      # 4.12: the table, the topics and the fixed strings are not translated yet
            print(f"NOT TRANSLATED {ch['chapter']}: {', '.join(later)} - a question with tester is not supported yet")
        exs = [e for e in exs if not e.get("tester")]
        done = load_out(w)["questions"]
        items = [(e["cls"], e, done.get(e["cls"], {}).get("hash") != ar_checks.he_hash(e, e["cls"])) for e in exs]
        result.append((w, ch, items))
    return result


def check_all(folder, glossary=None, core_link=None):
    """Errors (and glossary warnings) of the translations in the files; questions not translated."""
    errors, warnings, untranslated = [], [], []
    for w, ch, items in plan(folder):
        done = load_out(w)["questions"]
        skip = skip_terms(w)
        for cls, e, todo in items:
            tag = f"{ch['chapter']} {cls}"
            if todo:
                untranslated.append(tag)
                continue
            he = ar_checks.hebrew(e, cls)
            errors += ar_checks.check(he, done[cls], tag)
            if glossary is not None:
                warnings += glossary_warnings(core_link, glossary, he, done[cls], cls, skip, tag)
    return errors, warnings, untranslated


def glossary_warnings(core_link, glossary, he, ar, cls, skip, tag):
    found = core_link.filter_terms(plain(he), glossary, with_core=False)
    drop = set(skip.get("*", [])) | set(skip.get(cls, []))
    text = plain(ar)
    return [f"{tag}: the glossary term {e['hebrew']} -> {e['arabic']} is not in the translation"
            for e in found if e["hebrew"] not in drop and e["arabic"] not in text]


def main(argv=None, client=None):
    ap = argparse.ArgumentParser(description="Translate the unit 4 writing questions to Arabic.")
    ap.add_argument("folder", help="a unit folder, a chapter folder or its writing folder")
    ap.add_argument("--dry-run", action="store_true", help="the plan and a cost estimate, no API")
    ap.add_argument("--check", action="store_true", help="check the translations in the files, no API")
    args = ap.parse_args(argv)
    import core_link
    from core_link import core
    core_link.run_header()
    glossary = core_link.load_glossary()

    if args.check:
        errors, warnings, untranslated = check_all(args.folder, glossary, core_link)
        for x in warnings:
            print("WARNING", x)
        for x in errors:
            print("ERROR  ", x)
        if untranslated:
            print(f"not translated ({len(untranslated)}): {', '.join(untranslated)}")
        print(f"{len(errors)} errors, {len(warnings)} warnings")
        return 1 if errors else 0

    work = plan(args.folder)
    todo = [(w, ch, cls, e) for w, ch, items in work for cls, e, t in items if t]
    total = sum(len(items) for _, _, items in work)
    print(f"{len(work)} chapters, {total} questions: {len(todo)} to translate, {total - len(todo)} up to date")
    for w, ch, items in work:
        n = sum(t for _, _, t in items)
        print(f"  {ch['chapter']}: {n} of {len(items)}" + (f"  ({', '.join(c for c, _, t in items if t)})" if n else ""))
    est_in = est_out = chars = 0
    for w, ch, cls, e in todo:
        he = ar_checks.hebrew(e, cls)
        masked, _ = ar_checks.mask_code(he)
        terms = terms_for(core_link, glossary, he, cls, skip_terms(w))
        est_in += core_link.estimate_tokens(build_prompt(masked, ar_checks.english(e, cls), terms))
        body = json.dumps(masked, ensure_ascii=False)
        chars += len(plain(he))
        est_out += core_link.estimate_tokens(body)
    if todo:
        print(f"Hebrew text to translate: ~{chars:,} characters")
        core_link.print_estimate(est_in, est_out)
    if args.dry_run or not todo:
        return 0

    client = client or core_link.make_client()
    canon = {}
    for w, ch, items in work:                          # what is in the files first
        done = load_out(w)["questions"]
        for cls, e, t in items:
            if not t:
                for (_, h), (_, a) in zip(ar_checks.strings(ar_checks.hebrew(e, cls)), ar_checks.strings(done[cls])):
                    canon.setdefault(h, a)
    n_err = n_warn = 0
    for w, ch, cls, e in todo:
        tag = f"{ch['chapter']} {cls}"
        he = ar_checks.hebrew(e, cls)
        skip = skip_terms(w)
        terms = terms_for(core_link, glossary, he, cls, skip)
        try:
            ar = translate_question(core, client, he, ar_checks.english(e, cls), terms)
        except ValueError as x:
            print(f"ERROR   {tag}: {x} - not written")
            n_err += 1
            continue
        ar = same_strings(canon, he, ar)
        data = load_out(w)
        data["questions"][cls] = {"hash": ar_checks.he_hash(e, cls), **ar}
        save_out(w, data)
        errs = ar_checks.check(he, ar, tag)
        warns = glossary_warnings(core_link, glossary, he, ar, cls, skip, tag)
        n_err += len(errs)
        n_warn += len(warns)
        print(f"{tag}: {'OK' if not errs else str(len(errs)) + ' errors'}")
        for x in warns:
            print("  WARNING", x)
        for x in errs:
            print("  ERROR  ", x)
    core_link.print_cost()
    print(f"{n_err} errors, {n_warn} warnings" + (" - fix the errors in exercises_ar.json (build.py does not "
                                                  "write the Arabic page with them)" if n_err else ""))
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
