"""
translate_xml_04.py
-------------------
(supersedes translate_xml.py and translate_xml_03.py)
Translates Moodle XML question files from Hebrew to Arabic (or any target language)
using the OpenAI API.

Changes from v03
----------------
Three fixes, all for one root cause: a segment beginning with a newline was sent
as "[3] \n<text>", which the model read as an empty item 3 and returned "[3] "
with nothing in it. The empty string was then written over the question text.
Two questions in Vars_2.1 lost their entire body this way, with no error.
7. Whitespace is collapsed before numbering, so every item is a single line.
8. An empty result is treated as a failure: that segment is retried on its own,
   and only if the retry also fails is the Hebrew kept, with a visible WARNING.
   An empty string is never written into the output.
9. restore_edges() puts the original leading/trailing whitespace back after
   translation, fixing text glued to inline tags ("الفئةVars08_TripFuelCost.java").

Changes from v1
---------------
1. `openai` is imported lazily, so --help and --dry-run work without the package.
2. --key is optional; falls back to the OPENAI_API_KEY environment variable.
3. --input accepts several files in one run.
4. load_glossary handles the shared master CSV format:
   utf-8-sig BOM, "# hebrew,english,arabic,approved" header, '#' comment rows,
   2/3/4 column rows, and the `approved` column.
5. The glossary is no longer substituted into the Hebrew text before sending.
   Instead, the terms relevant to the current question are sent to the model as a
   mandatory glossary block (see CLAUDE_GLOSSARY_FILTERING_PORT.md sections 3-5).
   Filtering unit = one CDATA block = one question.
   The old behaviour is still available via --legacy-glossary.
6. Token usage and an estimated cost are accumulated and printed at the end.

Output: <name>_ar.xml  ("_heb" in the input name is replaced, not appended to)

Requirements:
    pip install openai

Usage:
    python3 translate_xml_04.py --input questions.xml
    python3 translate_xml_04.py --input a.xml b.xml c.xml --glossary glossary.csv
    python3 translate_xml_04.py --input *.xml --glossary glossary.csv --dry-run
"""

import argparse
import csv
import os
import re
import sys

# ──────────────────────────────────────────────
# 0. Configuration
# ──────────────────────────────────────────────

MODEL = "gpt-4.1"
TEMPERATURE = 0.1
BATCH_SIZE = 20

# Master switch for the always-sent core term set.
# See CLAUDE_GLOSSARY_FILTERING_PORT.md section 4.
# Start with True to establish a quality baseline; try False afterwards on the
# same input file, so the comparison is clean.
USE_CORE_GLOSSARY = True

# This script has no DEFAULT_GLOSSARY, so the core set is defined explicitly.
# IMPORTANT: only the Hebrew column comes from this constant. The Arabic value is
# always taken from the live glossary CSV, so a reviewed translation always wins.
# Terms listed here that are absent from the CSV are simply skipped.
CORE_TERMS_HE = [
    "תוכנית ראשית", "מחלקה", "שיטה סטטית", "שיטה", "משתנה", "טיפוס",
    "מספר שלם", "מספר ממשי", "מספר", "ערך", "השמה", "אופרטור",
    "קלט", "פלט", "קליטה", "הדפסה", "המרה", "תנאי", "ביטוי בוליאני",
    "לולאה", "מחרוזת", "תו", "פסוקית", "משתמש", "שאלה",
]

# Estimated pricing, USD per 1M tokens. VERIFY against the provider's current
# pricing page before trusting the printed figure — it is an estimate only.
PRICE_IN_PER_1M = 2.00
PRICE_OUT_PER_1M = 8.00

USAGE = {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0}

# Hebrew final letters (sofit) mapped to their regular forms. Needed because
# "משתנים" does NOT contain "משתנה" as a substring in the general case, and
# "מערכים" does not contain "מערך" — the final kaf and regular kaf are different
# Unicode characters. Both sides are normalized before comparison.
HEBREW_FINALS = str.maketrans("ךםןףץ", "כמנפצ")

# Single-letter Hebrew prefixes that may precede a glossary term.
HEBREW_PREFIXES = "בלכמוהש"


# ──────────────────────────────────────────────
# 1. Glossary
# ──────────────────────────────────────────────
def load_glossary(path):
    """
    Load the shared master glossary CSV.

    Handles: utf-8-sig (Excel BOM), a header line starting with '#', further '#'
    comment rows, CRLF line endings, and rows with 2, 3 or 4 columns.

    2 columns -> hebrew, arabic
    3 columns -> hebrew, english, arabic          (approved assumed True)
    4 columns -> hebrew, english, arabic, approved

    Returns: list of {"hebrew": str, "arabic": str}, original file order preserved.
    """
    glossary = []
    if not path:
        return glossary
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            for row in csv.reader(f):
                if not row:
                    continue
                first = row[0].strip()
                if not first or first.startswith("#"):
                    continue                       # header / comment / Excel #NAME? junk
                if len(row) >= 4:
                    he, ar, approved = row[0], row[2], row[3]
                elif len(row) == 3:
                    he, ar, approved = row[0], row[2], "TRUE"
                elif len(row) == 2:
                    he, ar, approved = row[0], row[1], "TRUE"
                else:
                    continue
                he, ar = he.strip(), ar.strip()
                if not he or not ar:
                    continue
                if approved.strip().upper() in ("FALSE", "0", "NO"):
                    continue
                glossary.append({"hebrew": he, "arabic": ar})
    except FileNotFoundError:
        print(f"Warning: glossary file not found: {path}")
        return []

    if not glossary:
        print(f"Warning: glossary loaded 0 usable terms from {path} — check the file format")
        return []

    print(f"Loaded {len(glossary)} approved glossary terms from {path}")
    short = [e["hebrew"] for e in glossary if len(e["hebrew"]) <= 3]
    if short:
        print(f"  Note: {len(short)} very short terms may over-match: {', '.join(short[:12])}")
    return glossary


def normalize_he(text):
    """Convert Hebrew final letters to their regular form, for matching only."""
    return text.translate(HEBREW_FINALS)


def term_in_text(term, norm_text):
    """
    True if `term` appears in `norm_text` at a word start, optionally after a
    single Hebrew prefix letter (ב ל כ מ ו ה ש) or a prefix + ה.

    This avoids the worst mid-word false positives of plain substring matching
    (e.g. "מחלק" inside "התחלקות"). Suffixes are still allowed, so plural and
    possessive forms match. See CLAUDE_GLOSSARY_FILTERING_PORT.md pitfall 2.
    """
    t = normalize_he(term)
    if not t:
        return False
    pattern = r'(?<![\u0590-\u05FF])[' + HEBREW_PREFIXES + r']?[\u05D4]?' + re.escape(t)
    return re.search(pattern, norm_text) is not None


def core_glossary(glossary):
    """
    The subset of the live glossary considered core: always sent regardless of
    whether it matches the text. Hebrew terms come from CORE_TERMS_HE, but the
    Arabic values come from the live glossary, never from the constant.
    """
    core_he = set(CORE_TERMS_HE)
    return [e for e in glossary if e["hebrew"] in core_he]


def filter_glossary(text, glossary):
    """
    Return only the glossary entries relevant to `text`: every entry whose Hebrew
    term appears in the text (after final-letter normalization on both sides,
    matched at a word start), plus the core set when USE_CORE_GLOSSARY is on.

    Matching is on the whole multi-word term, so compounds like "שיטה סטטית" are
    still found. Output preserves the original glossary order, so prompts stay
    stable across calls and remain diffable.
    """
    if not glossary:
        return []
    norm_text = normalize_he(text)

    keep_he = {e["hebrew"] for e in glossary if term_in_text(e["hebrew"], norm_text)}
    if USE_CORE_GLOSSARY:
        keep_he |= {e["hebrew"] for e in core_glossary(glossary)}

    seen, result = set(), []
    for e in glossary:
        if e["hebrew"] in keep_he and e["hebrew"] not in seen:
            seen.add(e["hebrew"])
            result.append(e)
    return result


def glossary_prompt_block(entries):
    """Format a glossary subset for the system prompt."""
    if not entries:
        return ""
    lines = "\n".join(f"{e['hebrew']} = {e['arabic']}" for e in entries)
    return ("\n\nMANDATORY GLOSSARY — use exactly these translations for these terms:\n"
            + lines)


def apply_glossary(text, glossary):
    """
    Legacy behaviour (--legacy-glossary): substitute Arabic into the Hebrew text
    before sending it to the model.

    Kept only for comparison runs. It has no word boundaries and no final-letter
    normalization, so on real unit-2 material it corrupts words from the inside
    (e.g. "הפלט" -> "ה" + Arabic). Prefer the filtered-prompt mode.
    """
    for e in glossary:
        text = text.replace(e["hebrew"], e["arabic"])
    return text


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
# 3. Translate with GPT
# ──────────────────────────────────────────────
def translate_batch(client, texts, target_lang, glossary_subset, legacy_glossary=False):
    """
    Send a batch of Hebrew strings to the model and return the translations in order.
    `glossary_subset` is already filtered for the question this batch belongs to.
    """
    if not texts:
        return []

    # Collapse internal whitespace so every item is a single line. A segment that
    # begins with a newline would otherwise be sent as "[3] \n<text>", which the
    # model reads as an empty item 3 followed by unnumbered text — and returns
    # "[3] " with nothing in it. The original edge whitespace is put back later by
    # restore_edges(); whitespace inside HTML text is not significant anyway.
    cleaned = [re.sub(r'\s+', ' ', t).strip() for t in texts]

    if legacy_glossary:
        texts_for_api = [apply_glossary(t, glossary_subset) for t in cleaned]
        glossary_block = ""
    else:
        texts_for_api = list(cleaned)
        glossary_block = glossary_prompt_block(glossary_subset)

    numbered = "\n".join(f"[{i+1}] {t}" for i, t in enumerate(texts_for_api))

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

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": numbered},
        ],
        temperature=TEMPERATURE,
    )

    USAGE["calls"] += 1
    usage = getattr(response, "usage", None)
    if usage is not None:
        USAGE["prompt_tokens"] += getattr(usage, "prompt_tokens", 0) or 0
        USAGE["completion_tokens"] += getattr(usage, "completion_tokens", 0) or 0

    result_text = response.choices[0].message.content.strip()

    result_map = {}
    for line in result_text.split("\n"):
        m = re.match(r'\[(\d+)\]\s*(.*)', line.strip())
        if m:
            result_map[int(m.group(1)) - 1] = m.group(2).strip()

    # A missing OR empty result means the segment was not translated. Never let an
    # empty string through: that silently deletes the question text.
    results, failed = [], []
    for i in range(len(texts)):
        value = result_map.get(i, "")
        if value.strip():
            results.append(value)
        else:
            results.append(texts[i])          # keep Hebrew for now
            failed.append(i)
    return results, failed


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


def translate_cdata(client, cdata_content, target_lang, glossary,
                    legacy_glossary=False, dry_run=False, stats=None):
    """Translate all Hebrew text segments in a CDATA block."""
    segments = split_html_into_segments(cdata_content)

    hebrew_pattern = re.compile(r'[\u0590-\u05FF]')
    real_indices = [i for i, (translatable, text) in enumerate(segments)
                    if translatable and hebrew_pattern.search(text)]
    real_texts = [segments[i][1] for i in real_indices]

    if not real_texts:
        return cdata_content

    # Filter the glossary ONCE per question, on all its Hebrew text combined, and
    # reuse that subset for every batch — so a question stays internally consistent.
    # See CLAUDE_GLOSSARY_FILTERING_PORT.md section 5.1.
    question_glossary = filter_glossary(" ".join(real_texts), glossary)

    n_calls = (len(real_texts) + BATCH_SIZE - 1) // BATCH_SIZE
    if stats is not None:
        stats["segments"] += len(real_texts)
        stats["calls"] += n_calls
        stats["glossary_terms"] += len(question_glossary) * n_calls

    print(f"    {len(real_texts)} segments, {n_calls} call(s), "
          f"{len(question_glossary)}/{len(glossary)} glossary terms")

    if dry_run:
        return cdata_content

    translated_texts = []
    for start in range(0, len(real_texts), BATCH_SIZE):
        batch = real_texts[start:start + BATCH_SIZE]
        out, failed = translate_batch(client, batch, target_lang,
                                      question_glossary, legacy_glossary)
        # Retry anything that came back empty, one segment per call. A lone segment
        # cannot be confused with its neighbours, so this almost always succeeds.
        for i in failed:
            retry_out, retry_failed = translate_batch(client, [batch[i]], target_lang,
                                                      question_glossary, legacy_glossary)
            if retry_failed:
                print(f"    WARNING: segment not translated, kept in Hebrew: "
                      f"{batch[i].strip()[:60]}...")
            else:
                out[i] = retry_out[0]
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
                       legacy_glossary=False, dry_run=False, stats=None):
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
                                             legacy_glossary, dry_run, stats)
        new_cdata = f"<![CDATA[{translated_content}]]>"
        result = result[:start + offset] + new_cdata + result[end + offset:]
        offset += len(new_cdata) - (end - start)

    if dry_run:
        print("Dry run: no file written")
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
               "  python3 translate_xml_04.py --input Vars_2.1_codeQuestions_heb.xml \\\n"
               "                              --glossary glossary.csv\n"
               "The API key may be given with --key or via the OPENAI_API_KEY "
               "environment variable.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", required=True, nargs="+",
                        help="One or more input XML files")
    parser.add_argument("--key", default=None,
                        help="OpenAI API key (default: $OPENAI_API_KEY)")
    parser.add_argument("--lang", default="ar",
                        help="Target language code (default: ar)")
    parser.add_argument("--glossary", default=None,
                        help="Glossary CSV (hebrew,english,arabic,approved)")
    parser.add_argument("--legacy-glossary", action="store_true",
                        help="Substitute glossary terms into the text instead of "
                             "sending them in the prompt (v1 behaviour, not recommended)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Report segment, call and glossary counts without "
                             "calling the API or writing files")
    args = parser.parse_args()

    missing = [p for p in args.input if not os.path.exists(p)]
    if missing:
        print("Error: input file(s) not found:")
        for p in missing:
            print(f"  {p}")
        sys.exit(1)

    glossary = load_glossary(args.glossary)
    if args.legacy_glossary and glossary:
        print("Warning: --legacy-glossary substitutes terms mid-word and can corrupt "
              "Hebrew words. Use for comparison runs only.")

    client = None
    if not args.dry_run:
        api_key = args.key or os.environ.get("OPENAI_API_KEY")
        if not api_key:
            print("Error: no API key. Pass --key or set OPENAI_API_KEY.")
            sys.exit(1)
        try:
            from openai import OpenAI
        except ImportError:
            print("Error: the 'openai' package is not installed. Run: pip install openai")
            print("       (--help and --dry-run work without it.)")
            sys.exit(1)
        client = OpenAI(api_key=api_key)

    stats = {"segments": 0, "calls": 0, "glossary_terms": 0}
    outputs = []
    for path in args.input:
        out = build_output_path(path, args.lang)
        translate_xml_file(path, out, client, args.lang, glossary,
                           args.legacy_glossary, args.dry_run, stats)
        outputs.append(out)

    print("\n" + "=" * 60)
    print(f"Files:    {len(args.input)}")
    print(f"Segments: {stats['segments']}")
    print(f"API calls: {stats['calls']}")
    if stats["calls"]:
        print(f"Avg glossary terms per call: {stats['glossary_terms'] / stats['calls']:.1f} "
              f"of {len(glossary)}")
    if args.dry_run:
        print("\nDry run — nothing sent, nothing written.")
        return

    cost = (USAGE["prompt_tokens"] / 1_000_000 * PRICE_IN_PER_1M
            + USAGE["completion_tokens"] / 1_000_000 * PRICE_OUT_PER_1M)
    print(f"Tokens:   {USAGE['prompt_tokens']} in / {USAGE['completion_tokens']} out")
    print(f"Estimated cost: ${cost:.2f}  (estimate — verify current {MODEL} pricing)")
    print("\nDone. Translated files:")
    for o in outputs:
        print(f"  {o}")


if __name__ == "__main__":
    main()
