"""
translate_xml.py
----------------
Translates Moodle XML question files (writing exercises) from Hebrew to Arabic,
using the OpenAI API through the shared translation core (core_link.py).

What is translated: plain Hebrew text in the CDATA of each question.
What is kept: HTML tags, <pre> blocks (code, run examples), lines with -> or -->,
@@PLUGINFILE@@ references, and the attached Java files (outside CDATA).

How (unchanged from translate_xml_04):
- One CDATA block = one question. The glossary is filtered once per question, on
  all its Hebrew text, and the same subset is used for every call of that question.
- The Hebrew segments are sent numbered ([1] text), up to BATCH_SIZE per call.
  Whitespace is collapsed first, so every item is one line.
- An empty answer is a failure: that segment is retried alone, and if it fails
  again the Hebrew is kept with a visible WARNING. An empty string is never written.
- restore_edges() puts back the original leading / trailing whitespace.

From core (v2): model (TRANSLATE_MODEL), temperature or reasoning_effort, retry on
rate limits, token usage and cost, glossary loading and filtering, Arabic
punctuation (؟ -> ?). The base set of terms is EXERCISE_CORE_TERMS (core_link.py).

New compared with translate_xml_04:
- A segment that still contains Hebrew after translation is retried alone, like an
  empty one; if Hebrew is still left, the translation is kept with a WARNING.
- The API key comes only from OPENAI_API_KEY (no --key). A preflight call checks
  the model before the run. --dry-run prints a cost estimate.
- --legacy-glossary was removed.

Output: <name>_ar.xml  ("_heb" in the input name is replaced, not appended to)

Usage:
    python3 translate_xml.py --input questions_heb.xml --dry-run
    python3 translate_xml.py --input a_heb.xml b_heb.xml
    python3 translate_xml.py --input a_heb.xml --glossary other_glossary.csv
"""

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core_link
from core_link import core

# ──────────────────────────────────────────────
# 0. Configuration
# ──────────────────────────────────────────────

# Used only by classic models (core decides; reasoning models get reasoning_effort).
TEMPERATURE = 0.1
BATCH_SIZE = 20


# ──────────────────────────────────────────────
# 1. Glossary block in the prompt
# ──────────────────────────────────────────────
def glossary_prompt_block(entries):
    """Format a glossary subset for the system prompt."""
    if not entries:
        return ""
    lines = "\n".join(f"{e['hebrew']} = {e['arabic']}" for e in entries)
    return ("\n\nMANDATORY GLOSSARY — use exactly these translations for these terms:\n"
            + lines)


# ──────────────────────────────────────────────
# 2. Extract translatable segments from CDATA
# ──────────────────────────────────────────────
def extract_cdata_blocks(xml_text):
    """Return list of (start, end, content) for all CDATA sections."""
    pattern = re.compile(r'<!\[CDATA\[(.*?)\]\]>', re.DOTALL)
    return [(m.start(), m.end(), m.group(1)) for m in pattern.finditer(xml_text)]


def split_html_into_segments(html):
    """
    Split HTML into a list of (is_translatable, text) tuples.
    Translatable = plain text outside tags and outside <pre> blocks.
    Not translatable = HTML tags, <pre>...</pre> blocks, lines with -> or -->
    """
    segments = []
    pre_pattern = re.compile(r'<pre[^>]*>.*?</pre>', re.DOTALL | re.IGNORECASE)
    last = 0
    for m in pre_pattern.finditer(html):
        _split_non_pre(html[last:m.start()], segments)
        segments.append((False, m.group(0)))       # pre block: do not translate
        last = m.end()
    _split_non_pre(html[last:], segments)
    return segments


def _split_non_pre(text, segments):
    """Split text (outside pre blocks) into tag vs plain-text segments."""
    tag_pattern = re.compile(r'(<[^>]+>)')
    for part in tag_pattern.split(text):
        if not part:
            continue
        if tag_pattern.match(part):
            segments.append((False, part))         # HTML tag
        elif '→' in part or '-->' in part or '@@PLUGINFILE@@' in part:
            segments.append((False, part))         # run example / plugin file ref
        else:
            segments.append((True, part))


# ──────────────────────────────────────────────
# 3. Translate with the model
# ──────────────────────────────────────────────
def build_messages(texts, target_lang, glossary_subset):
    """The chat messages for one batch of Hebrew segments."""
    # Collapse internal whitespace so every item is a single line. A segment that
    # begins with a newline would otherwise be sent as "[3] \n<text>", which the
    # model reads as an empty item 3 followed by unnumbered text — and returns
    # "[3] " with nothing in it. The original edge whitespace is put back later by
    # restore_edges(); whitespace inside HTML text is not significant anyway.
    cleaned = [re.sub(r'\s+', ' ', t).strip() for t in texts]
    glossary_block = glossary_prompt_block(glossary_subset)
    numbered = "\n".join(f"[{i+1}] {t}" for i, t in enumerate(cleaned))

    lang_names = {"ar": "Arabic", "en": "English", "fr": "French"}
    lang_name = lang_names.get(target_lang, target_lang)

    system_prompt = f"""You are a professional translator specializing in technical and educational content.
Translate the numbered Hebrew text segments below into {lang_name}.

Rules:
- Translate ONLY the text after the number and bracket, e.g. [1] text
- Translate ALL Hebrew words into {lang_name}, including Hebrew words that describe programming concepts.
  For example: the Hebrew word for "static" must become the {lang_name} word for "static" (e.g. Arabic: ساكنة), NOT the English word "static".
  The same applies to all Hebrew descriptive words such as "method", "loop", "integer", "boolean", etc.
- Keep actual Java code, method signatures, and identifiers exactly as-is (e.g. public static void, int, boolean, method names with parentheses).
  These appear verbatim in the source text and must remain unchanged.
- Keep HTML entities (&times; &radic; &sup2; &ndash; &amp;) and mathematical formulas exactly as they appear, in their original left-to-right order.
- Always insert a space between translated {lang_name} text and any adjacent Java code snippet.
- Keep mathematical symbols and operators as-is
- Return ONLY the numbered translations, one per line, in the same format: [1] translation
- Do not add explanations or extra text{glossary_block}"""

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": numbered},
    ]


def translate_batch(client, texts, target_lang, glossary_subset):
    """
    Send a batch of Hebrew strings to the model and return (results, failed, leftover).
    `glossary_subset` is already filtered for the question this batch belongs to.
    failed:   indexes with an empty or missing answer (the Hebrew is kept for now)
    leftover: indexes whose answer still contains Hebrew letters
    """
    if not texts:
        return [], [], []

    response = core.call_llm_with_retry(
        client, build_messages(texts, target_lang, glossary_subset), TEMPERATURE)
    result_text = (response.choices[0].message.content or "").strip()

    result_map = {}
    for line in result_text.split("\n"):
        m = re.match(r'\[(\d+)\]\s*(.*)', line.strip())
        if m:
            result_map[int(m.group(1)) - 1] = m.group(2).strip()

    # A missing OR empty result means the segment was not translated. Never let an
    # empty string through: that silently deletes the question text.
    results, failed, leftover = [], [], []
    for i in range(len(texts)):
        value = result_map.get(i, "")
        if value.strip():
            if target_lang == "ar":
                value = core.normalize_arabic_punctuation(value)
            results.append(value)
            if core.has_leftover_hebrew(value):
                leftover.append(i)
        else:
            results.append(texts[i])          # keep Hebrew for now
            failed.append(i)
    return results, failed, leftover


# ──────────────────────────────────────────────
# 4. Translate one CDATA block (= one question)
# ──────────────────────────────────────────────
def restore_edges(original, translated):
    """
    Re-attach the original segment's leading and trailing whitespace.

    The model returns trimmed lines and the numbered-response parser strips them
    again, so a segment like "הורידו את המחלקה " loses its trailing space and the
    translation ends up glued to the next inline tag:
        "قم بتنزيل الفئة<strong><a ...>Vars08_TripFuelCost.java</a>"
    which renders as one run-on word. Whitespace between text and inline markup is
    meaningful in HTML, so it is restored from the source rather than guessed.
    """
    lead = re.match(r'\s*', original).group(0)
    trail = re.search(r'\s*$', original).group(0)
    return lead + translated.strip() + trail


def question_plan(cdata_content, glossary):
    """Segments of one question, the indexes and texts to translate, and its glossary."""
    segments = split_html_into_segments(cdata_content)
    real_indices = [i for i, (translatable, text) in enumerate(segments)
                    if translatable and core.has_hebrew_letters(text)]
    real_texts = [segments[i][1] for i in real_indices]
    # Filter the glossary ONCE per question, on all its Hebrew text combined, and
    # reuse that subset for every batch — so a question stays internally consistent.
    question_glossary = core_link.filter_terms(" ".join(real_texts), glossary) if real_texts else []
    return segments, real_indices, real_texts, question_glossary


def translate_cdata(client, cdata_content, target_lang, glossary, dry_run=False, stats=None):
    """Translate all Hebrew text segments in a CDATA block."""
    segments, real_indices, real_texts, question_glossary = question_plan(cdata_content, glossary)
    if not real_texts:
        return cdata_content

    batches = [real_texts[s:s + BATCH_SIZE] for s in range(0, len(real_texts), BATCH_SIZE)]
    if stats is not None:
        stats["segments"] += len(real_texts)
        stats["calls"] += len(batches)
        stats["glossary_terms"] += len(question_glossary) * len(batches)
        for batch in batches:
            msgs = build_messages(batch, target_lang, question_glossary)
            stats["est_in"] += sum(core_link.estimate_tokens(m["content"]) for m in msgs)
            stats["est_out"] += round(core_link.estimate_tokens(msgs[1]["content"]) * 1.3)

    print(f"    {len(real_texts)} segments, {len(batches)} call(s), "
          f"{len(question_glossary)} glossary terms")

    if dry_run:
        return cdata_content

    translated_texts = []
    for batch in batches:
        out, failed, leftover = translate_batch(client, batch, target_lang, question_glossary)
        # Retry anything that came back empty or still in Hebrew, one segment per call.
        # A lone segment cannot be confused with its neighbours.
        for i in failed + leftover:
            r_out, r_failed, r_left = translate_batch(client, [batch[i]], target_lang,
                                                      question_glossary)
            if r_failed:
                if i in failed:
                    print(f"    WARNING: segment not translated, kept in Hebrew: "
                          f"{batch[i].strip()[:60]}...")
                    if stats is not None:
                        stats["warnings"] += 1
                continue                       # leftover case: keep the first answer
            out[i] = r_out[0]
            if r_left:
                print(f"    WARNING: Hebrew left in the translation: {out[i][:60]}...")
                if stats is not None:
                    stats["warnings"] += 1
        translated_texts.extend(out)

    translated_texts = [restore_edges(o, t) for o, t in zip(real_texts, translated_texts)]

    translation_map = dict(zip(real_indices, translated_texts))
    return "".join(translation_map.get(i, text) for i, (_, text) in enumerate(segments))


# ──────────────────────────────────────────────
# 5. Translate a full XML file
# ──────────────────────────────────────────────
def build_output_path(input_path, lang):
    """questions_heb.xml -> questions_ar.xml   |   questions.xml -> questions_ar.xml"""
    base, ext = os.path.splitext(input_path)
    if base.endswith("_heb"):
        base = base[:-4]
    elif base.endswith("_he"):
        base = base[:-3]
    return f"{base}_{lang}{ext}"


def translate_xml_file(input_path, output_path, client, target_lang, glossary,
                       dry_run=False, stats=None):
    print(f"\nReading: {input_path}")
    with open(input_path, "r", encoding="utf-8") as f:
        xml_text = f.read()

    cdata_blocks = extract_cdata_blocks(xml_text)
    print(f"Found {len(cdata_blocks)} CDATA blocks (questions) to process")

    result = xml_text
    offset = 0
    for i, (start, end, content) in enumerate(cdata_blocks):
        print(f"  Question {i+1}/{len(cdata_blocks)}:")
        translated_content = translate_cdata(client, content, target_lang, glossary,
                                             dry_run, stats)
        new_cdata = f"<![CDATA[{translated_content}]]>"
        result = result[:start + offset] + new_cdata + result[end + offset:]
        offset += len(new_cdata) - (end - start)

    if dry_run:
        return

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(result)
    print(f"Output written: {output_path}")


# ──────────────────────────────────────────────
# 6. Main
# ──────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Translate Moodle XML question files from Hebrew to Arabic.",
        epilog="Example:\n"
               "  python3 translate_xml.py --input useObject_3.3_codeQ_heb.xml --dry-run\n"
               "The API key is read from OPENAI_API_KEY; the model from TRANSLATE_MODEL\n"
               "(default in core.py).",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", required=True, nargs="+",
                        help="One or more input XML files")
    parser.add_argument("--lang", default="ar",
                        help="Target language code (default: ar)")
    parser.add_argument("--glossary", default=None,
                        help=f"Glossary CSV (default: {core_link.GLOSSARY_PATH})")
    parser.add_argument("--dry-run", action="store_true",
                        help="Report segments, calls, glossary terms and a cost estimate "
                             "without calling the API or writing files")
    args = parser.parse_args()

    missing = [p for p in args.input if not os.path.exists(p)]
    if missing:
        print("Error: input file(s) not found:")
        for p in missing:
            print(f"  {p}")
        sys.exit(1)

    core_link.run_header()
    glossary = core_link.load_glossary(args.glossary)
    client = None if args.dry_run else core_link.make_client()

    stats = {"segments": 0, "calls": 0, "glossary_terms": 0, "warnings": 0,
             "est_in": 0, "est_out": 0}
    outputs = []
    for path in args.input:
        out = build_output_path(path, args.lang)
        translate_xml_file(path, out, client, args.lang, glossary, args.dry_run, stats)
        outputs.append(out)

    print("\n" + "=" * 60)
    print(f"Files:    {len(args.input)}")
    print(f"Segments: {stats['segments']}")
    print(f"Calls:    {stats['calls']} (+ retries)")
    if stats["calls"]:
        print(f"Avg glossary terms per call: {stats['glossary_terms'] / stats['calls']:.1f}")
    if args.dry_run:
        core_link.print_estimate(stats["est_in"], stats["est_out"])
        print("\nDry run — nothing sent, nothing written.")
        return

    core_link.print_cost()
    if stats["warnings"]:
        print(f"\n{stats['warnings']} WARNING(s) above — check those segments.")
    print("\nDone. Translated files:")
    for o in outputs:
        print(f"  {o}")
    print("Next: python3 verify_translate_xml_results.py <heb.xml> <ar.xml>")


if __name__ == "__main__":
    main()
