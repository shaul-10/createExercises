"""
translate_json.py
=================
Translates a PPTX-extracted JSON file from Hebrew to Arabic using OpenAI API.
Works on the output of extract_pptx_to_json.py.

Translation logic (per paragraph):
    Step 1 - Translate each Hebrew run individually (code/English runs are kept as-is)
    Step 2 - Reassemble the full paragraph in Hebrew and Arabic and verify meaning matches
    Step 3 - If mismatch: translate the full paragraph as one unit and re-split into runs
    Step 4 - (only with --qa) log every paragraph to a QA Excel file

CHANGELOG:
    v10 Workflow release: the deck itself is the only deliverable.
        - The glossary is now prepared BEFORE translation, from all the unit's
          decks, so it is READ-ONLY by default: no per-slide new-term detection
          (one API call per slide saved) and glossary.csv is never rewritten.
          --update-glossary restores the v9 behaviour.
        - The teacher no longer reviews a QA Excel - they correct the Arabic
          deck directly. <name>_qa.xlsx and <name>_ar_qa_rows.json are written
          only with --qa.
        - Translation itself is unchanged: run-by-run translation, the strict
          leftover-Hebrew retry, verify_paragraph() and the unified fallback
          all still run. The leftover-Hebrew list is still printed at the end.
    v9  Model migration + two v8 follow-ups.
        - MODEL moved from gpt-4o to gpt-5.6-terra. gpt-4o is deprecated and its
          sunset date is 2026-10-23; the pipeline would simply stop working.
          Terra is $2.00/$12.00 per 1M vs 4o's $2.50/$10.00 — near-identical cost
          for a current-generation model. Verified on OpenAI's model page that
          Terra is served on v1/chat/completions, so the call site did not have
          to move to the Responses API.
        - GPT-5.x is a REASONING family and rejects sampling parameters: sending
          temperature or top_p at all is an error, whatever the value. Locked
          decision #7 (temperature=0 / 0.3) therefore cannot hold for these
          models. call_llm_with_retry() now builds its kwargs per model:
          temperature for classic models, reasoning_effort for reasoning models.
          Switching back to gpt-4o restores the old behaviour with no code edit.
        - Reasoning tokens bill at the OUTPUT rate, so REASONING_EFFORT is set to
          "low" and reasoning/cached tokens are now reported separately. Cached
          input is billed at 10%, and the cost summary accounts for it.
        - Added a preflight check: one tiny API call validates model and
          parameters before 300+ paragraphs are attempted.
        - v8 follow-up 1: REVIEW is now raised only if the FINAL assembled
          paragraph still contains Hebrew. v8 flagged a paragraph whose leftover
          Hebrew was later repaired by the QA fallback (1 of 21 on unit 2.6), so
          the count over-reported. The repair is still noted in the QA row.
        - v8 follow-up 2: the summary said "paragraph(s)" while counting route
          RECORDS; one paragraph can hit two routes. Both numbers are now shown.
        NOT CHANGED, deliberately: filter_glossary still does not handle Hebrew
        prefixes (ה/ב/ל/ו/ש/מ/כ). Held back so this run measures the model.
    v8  Correctness release. Two bugs found by diffing the v7 output of unit 2.6
        against the teacher's corrected deck (130 edits over 53 of 66 slides).
        - Hebrew detection now tests LETTERS (05D0-05EA), not the whole Hebrew
          Unicode block (0590-05FF). The old range included U+05BE MAQAF, the
          Hebrew hyphen, so a run whose entire content was "-" was classified as
          translatable Hebrew and sent to the API; the model replied with an
          apology message which was written into the deck (slide 37). The same
          wrong test appeared in FIVE places, including has_leftover_hebrew(),
          where a maqaf in otherwise-correct Arabic output triggered a wasted
          strict retry (slide 21). All five now call has_hebrew_letters().
        - Leftover Hebrew is now ENFORCED, not just detected. v7 had two escape
          routes and 22 of 465 Hebrew runs (4.7%) reached the deck untranslated:
          (a) the strict retry printed a warning and continued with the broken
          text; (b) the unified QA fallback validated the split parts but never
          validated text_ar_unified itself before writing it to the first run.
          Both now mark the paragraph "REVIEW (hebrew leftover)", record it in
          the LEFTOVER registry, colour it orange in the QA Excel and list it in
          the end-of-run summary. Detection was never the problem; enforcement
          was. This bug predates v7 - the block is byte-identical in v5 and v6.
        NOT CHANGED IN v8, deliberately: MODEL is still gpt-4o, and
        filter_glossary still does not handle Hebrew prefixes (ה/ב/ל/ו/ש/מ/כ).
        Both were held back so that the next run measures THESE two fixes alone.
        See the v8 backlog in the maintenance doc.
    v7  Cost + glossary-quality release.
        - Glossary is filtered per paragraph instead of sent in full on every call
          (filter_glossary / normalize_he), with an optional fixed core set
          controlled by USE_CORE_GLOSSARY.
        - verify_paragraph() no longer receives a glossary at all.
        - New-term detection moved from once-per-paragraph to once-per-SLIDE,
          runs BEFORE that slide is translated, and sends only the Hebrew column.
        - New terms must now pass reject_new_term(): technical, ambiguous in
          Arabic, long enough, contains Hebrew, not a variant of an existing term.
        - Real token usage and an estimated cost are printed at the end of a run.
        KNOWN ISSUE: the morphological-variant rule in reject_new_term() compares
        Hebrew only, so unrelated look-alikes are wrongly treated as duplicates
        (מערך/מערכת, מחשב/מחשבון, מחלק/מחלקה). Fix: also require the Arabic to
        be similar before declaring a variant. Not yet applied.
    v6  Previous version (resume support, spacing fixes, punctuation normalization).

Usage:
    python translate_json.py <input.json> [glossary.csv] [output.json] [--update-glossary] [--qa]

Arguments:
    input.json      JSON file produced by extract_pptx_to_json.py
    glossary.csv    The shared master glossary: hebrew,english,arabic,approved
    output.json     Output JSON with text_translated filled  (default: input_ar.json)
    --update-glossary   detect new terms per slide and append them to glossary.csv
    --qa                write the QA Excel (and the qa_rows file used to resume it)

Output files:
    <name>_ar.json          Translated JSON — input for rebuild_pptx_from_json.py
    glossary.csv            updated in place, only with --update-glossary
    <name>_qa.xlsx          QA Excel, only with --qa

Setup:
    pip install openai openpyxl
    export OPENAI_API_KEY="sk-..."

Notes:
    - Runs with lang=en-US and font Courier New are treated as code and never translated
    - Classic models run at temperature=0; reasoning models (the default) reject
      temperature and run with REASONING_EFFORT instead
    - The glossary is loaded at startup, but each API call receives ONLY the terms
      that appear in the text being translated (plus an optional fixed core set).
      Sending all ~320 terms on every call was the dominant cost in this script.
    - verify_paragraph() receives no glossary at all — it checks meaning, not terms
    - New technical terms are detected once per SLIDE, not once per paragraph
    - Real token usage is read from the API response and a cost estimate is printed
"""

import csv
import json
import os
import sys
import time
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openai import OpenAI

# ─── Configuration ────────────────────────────────────────────────────────────
VERSION = "v10"  # printed at start and end of every run — see CHANGELOG in the docstring

API_KEY = os.environ.get("OPENAI_API_KEY", "")

# ─── Model selection ──────────────────────────────────────────────────────────
# Override without editing this file:  export TRANSLATE_MODEL=gpt-4o
# That is the intended way to A/B one model against another on the same deck —
# run twice, change nothing but the environment variable.
MODEL = os.environ.get("TRANSLATE_MODEL", "gpt-5.6-terra")

# Classic (non-reasoning) models accept temperature. The GPT-5.x / GPT-6 and
# o-series reasoning families REJECT it: the presence of the parameter is the
# error, regardless of its value, and the call fails with HTTP 400.
REASONING_MODEL_PREFIXES = ("gpt-5", "gpt-6", "o1", "o3", "o4")


def model_is_reasoning(model_name: str) -> bool:
    """True if the model belongs to a reasoning family (no sampling params)."""
    return model_name.lower().startswith(REASONING_MODEL_PREFIXES)


SUPPORTS_TEMPERATURE = not model_is_reasoning(MODEL)

# Used only when SUPPORTS_TEMPERATURE is True.
TEMPERATURE = 0

# Used only when SUPPORTS_TEMPERATURE is False.
# One of: none, low, medium (default), high, xhigh, max.
# Reasoning tokens bill at the OUTPUT rate, which is 6x the input rate on Terra,
# so effort is not a free dial. Translating against a supplied glossary is not a
# reasoning task; "low" is the starting point. Raise it only if the
# leftover-Hebrew count shows the model is actually struggling.
REASONING_EFFORT = os.environ.get("TRANSLATE_REASONING_EFFORT", "low")

# Retry settings for OpenAI rate limit errors
RETRY_MAX_ATTEMPTS = 5      # max retries per API call
RETRY_BASE_DELAY   = 10     # seconds to wait on first retry (doubles each time)

# Auto-save interval — save progress every N paragraphs
AUTOSAVE_EVERY = 20

# ─── Glossary injection strategy ──────────────────────────────────────────────
# The glossary is NOT sent in full on every API call any more. Each call receives
# only the terms that actually appear in the text being translated, plus (optionally)
# a small fixed "core" set. Sending all ~320 terms every time cost ~6,500 input
# tokens per call for ~60 tokens of useful signal.
#
# USE_CORE_GLOSSARY: substring matching cannot catch morphological variants that
# change the word pattern (e.g. glossary "הדפסה" vs text "נדפיס" — same root,
# different form). The core set guarantees the most common CS terms are always
# present regardless of matching. Set to False to send matched terms only.
USE_CORE_GLOSSARY = True

# Hebrew final letters (sofit) mapped to their regular forms. Needed because
# "מערכים" does NOT contain "מערך" — the final kaf (ך) and regular kaf (כ) are
# different Unicode characters. Both sides are normalized before comparison.
HEBREW_FINALS = str.maketrans("ךםןףץ", "כמנפצ")

# Fonts that indicate code — runs using these fonts are never translated
CODE_FONTS = {"Courier New", "Consolas", "Lucida Console", "Monaco"}

# ─── Hebrew detection range ───────────────────────────────────────────────────
# Hebrew LETTERS only, alef (05D0) through tav (05EA). Final forms (ךםןףץ) are
# inside this range, so nothing is lost by narrowing it.
#
# Do NOT widen this back to the full Hebrew block 0590-05FF. That block also
# contains punctuation and cantillation marks — in particular U+05BE MAQAF (־),
# the Hebrew hyphen, which appears in ordinary source text. Under the old range
# a run whose entire content was a single maqaf counted as "Hebrew to translate"
# and was sent to the API. The model, given no actual words, answered with an
# apology in English, and that sentence was written into the deck (unit 2.6,
# slide 37). The same character in translated OUTPUT also made
# has_leftover_hebrew() report a false positive, costing a pointless strict
# retry (slide 21).
HEBREW_LETTER_FIRST = "\u05d0"
HEBREW_LETTER_LAST  = "\u05ea"

# Arabic block 0600-06FF is used as-is and is not affected by any of the above.
ARABIC_FIRST = "\u0600"
ARABIC_LAST  = "\u06ff"


def has_hebrew_letters(text: str) -> bool:
    """
    True if the text contains at least one Hebrew LETTER.

    The single Hebrew-detection primitive for this script. Every place that used
    to inline `any("\\u0590" <= c <= "\\u05ff" ...)` now calls this instead —
    there were five such places in v7 and they must not drift apart again.
    """
    if not text:
        return False
    return any(HEBREW_LETTER_FIRST <= c <= HEBREW_LETTER_LAST for c in text)


def has_arabic(text: str) -> bool:
    """True if the text contains at least one Arabic character."""
    if not text:
        return False
    return any(ARABIC_FIRST <= c <= ARABIC_LAST for c in text)

# ─── New-term acceptance criteria (detect_new_glossary_terms) ─────────────────
# A term earns a glossary entry only if it is a genuine technical term whose
# Arabic rendering needs to be pinned down. These rules reject the rest BEFORE
# anything reaches the CSV, so the teacher's approval queue stays meaningful.
#
# NOTE: the third criterion discussed for this project — "recurs across several
# presentations" — is deliberately NOT enforced here. A single run only ever sees
# one presentation, so the script cannot know. Enforcing it would require staging
# candidates in a separate file with a per-presentation counter.

# Hebrew terms shorter than this are rejected: they are almost always common
# words, and short strings cause false substring matches in filter_glossary()
# (e.g. "ערך" firing inside "מערכים").
MIN_HEBREW_TERM_LEN = 4

# A candidate that differs from an existing term by only a few characters is
# treated as a morphological variant of it (prefix ה/ב/ל/ו, plural suffix, etc.)
# and rejected — "הפלט" when "פלט" exists, "תנאים" when "תנאי" exists.
# Only applied when the shorter term is at least MORPH_MIN_LEN characters, so
# legacy 2-3 letter entries don't reject legitimate longer candidates.
MORPH_MAX_DIFF = 3
MORPH_MIN_LEN  = 4

# General Hebrew vocabulary that shows up constantly in CS teaching material but
# is not technical terminology. Pinning a mandatory Arabic translation on these
# makes the output stilted. Edit freely — this list is meant to grow.
GENERAL_VOCAB_BLOCKLIST = {
    "דוגמה", "דוגמא", "תרגיל", "שאלה", "תשובה", "פתרון", "הסבר", "הערה",
    "למשל", "כלומר", "לדוגמה", "שימו לב", "שים לב", "נכון", "שגוי",
    "התחלה", "סוף", "ראשון", "אחרון", "הבא", "הקודם", "חלק", "מקרה",
    "אפשרות", "אפשרי", "צורה", "אופן", "דרך", "שלב", "שימוש", "בעיה",
    "נתון", "נתונים", "גודל", "קטן", "גדול", "מספר", "כמות", "רשימה",
    "מטרה", "סיכום", "תהליך", "פעולה", "משימה",
}

# ─── Token usage / cost tracking ──────────────────────────────────────────────
# Populated by call_llm_with_retry() from the API's own usage report, so the
# cost printed at the end is measured, not estimated from guessed token counts.
#
# (input, output, cached_input) in USD per 1M tokens.
# Cached input is the discounted rate for a repeated prompt prefix.
#
# VERIFY AGAINST https://developers.openai.com/api/docs/pricing BEFORE TRUSTING
# THE PRINTED COST. These change often — Terra and Luna were both cut in July
# 2026 and Sol again in August. Only the gpt-5.6-terra row below was read off
# OpenAI's own model page; the others are carried over or secondhand.
MODEL_PRICING = {
    "gpt-5.6-terra": (2.00, 12.00, 0.20),   # verified on OpenAI's model page
    "gpt-5.6-sol":   (4.00, 20.00, 0.40),   # VERIFY — sources disagree ($5/$30 pre-cut)
    "gpt-5.6-luna":  (0.20,  1.20, 0.02),   # VERIFY — not read from OpenAI directly
    "gpt-4o":        (2.50, 10.00, 1.25),   # legacy; sunset 2026-10-23
}

# Fall back to Terra's rates for an unlisted model rather than crashing — the
# cost line is a report, never a reason to abort a working translation run.
_prices = MODEL_PRICING.get(MODEL, MODEL_PRICING["gpt-5.6-terra"])
PRICE_INPUT_PER_1M, PRICE_OUTPUT_PER_1M, PRICE_CACHED_INPUT_PER_1M = _prices
PRICE_IS_KNOWN = MODEL in MODEL_PRICING

# reasoning_tokens are a SUBSET of completion_tokens (already billed at the
# output rate) — tracked separately so their share is visible, not added twice.
# cached_tokens are a subset of prompt_tokens, billed at the cached rate.
USAGE = {
    "calls": 0,
    "prompt_tokens": 0,
    "completion_tokens": 0,
    "reasoning_tokens": 0,
    "cached_tokens": 0,
}

# Candidate terms rejected by reject_new_term(), reported in the final summary.
REJECTED = {"count": 0, "reasons": []}

# Paragraphs that reached the end of translation still containing Hebrew letters.
# v7 detected this and printed a warning that was swallowed by a 900-line log;
# 22 of 465 Hebrew runs (4.7%) shipped to the teacher untranslated. Recording it
# here makes the failure survive to the end-of-run summary, and the matching QA
# row is marked "REVIEW (hebrew leftover)" so the teacher can find it too.
#
# "count" counts RECORDS, and one paragraph can break on two routes at once —
# so "paragraphs" is tracked separately. v8 printed the record count under a
# "paragraph(s)" label and disagreed with its own status column (22 vs 21).
# Each item: (slide, shape_id, para_index, route, hebrew_snippet, arabic_snippet)
LEFTOVER = {"count": 0, "items": [], "paragraphs": set()}


def record_leftover(slide, shape_id, para_index, route, he, ar):
    """Registers one paragraph that still contains Hebrew after translation."""
    LEFTOVER["count"] += 1
    LEFTOVER["paragraphs"].add((slide, shape_id, para_index))
    LEFTOVER["items"].append((slide, shape_id, para_index, route,
                              (he or "")[:60], (ar or "")[:60]))

# Default glossary if no CSV is provided
DEFAULT_GLOSSARY = [
    {"hebrew": "מערך", "english": "array", "arabic": "مصفوفة", "approved": False},
    {"hebrew": "אינדקס", "english": "index", "arabic": "فهرس", "approved": False},
    {"hebrew": "איבר", "english": "element", "arabic": "عنصر", "approved": False},
    {"hebrew": "אורך", "english": "length", "arabic": "طول", "approved": False},
    {"hebrew": "שיטה סטטית", "english": "static method", "arabic": "دالة ساكنة", "approved": False},
    {"hebrew": "שיטה", "english": "method", "arabic": "دالة", "approved": False},
    {"hebrew": "לולאה", "english": "loop", "arabic": "حلقة", "approved": False},
    {"hebrew": "חריגה", "english": "exception", "arabic": "استثناء", "approved": False},
    {"hebrew": "ערך ברירת מחדל", "english": "default value", "arabic": "القيمة الافتراضية", "approved": False},
    {"hebrew": "קבוע", "english": "constant", "arabic": "ثابت", "approved": False},
    {"hebrew": "הצהרה", "english": "declaration", "arabic": "تعريف", "approved": False},
    {"hebrew": "השמה", "english": "assignment", "arabic": "إسناد", "approved": False},
    {"hebrew": "סוגריים מסולסלים", "english": "curly braces", "arabic": "أقواس معقوصة", "approved": False},
    {"hebrew": "סוגריים מרובעים", "english": "square brackets", "arabic": "أقواس مربعة", "approved": False},
    {"hebrew": "שגיאת קומפילציה", "english": "compile error", "arabic": "خطأ في الترجمة", "approved": False},
    {"hebrew": "שגיאת ריצה", "english": "runtime error", "arabic": "خطأ في التشغيل", "approved": False},
    {"hebrew": "זיכרון", "english": "memory", "arabic": "ذاكرة", "approved": False},
    {"hebrew": "כתובת", "english": "address", "arabic": "عنوان", "approved": False},
    {"hebrew": "מספר שלם", "english": "integer", "arabic": "عدد صحيح", "approved": False},
    {"hebrew": "מספר ממשי", "english": "real number", "arabic": "عدد حقيقي", "approved": False},
    {"hebrew": "סכום", "english": "sum", "arabic": "مجموع", "approved": False},
    {"hebrew": "ממוצע", "english": "average", "arabic": "متوسط", "approved": False},
    {"hebrew": "מקסימום", "english": "maximum", "arabic": "أكبر قيمة", "approved": False},
    {"hebrew": "מינימום", "english": "minimum", "arabic": "أصغر قيمة", "approved": False},
    {"hebrew": "ספירה", "english": "count", "arabic": "عدّ", "approved": False},
    {"hebrew": "משתנה", "english": "variable", "arabic": "متغير", "approved": False},
    {"hebrew": "פונקציה", "english": "function", "arabic": "دالة", "approved": False},
    {"hebrew": "מחלקה", "english": "class", "arabic": "صنف", "approved": False},
    {"hebrew": "אובייקט", "english": "object", "arabic": "كائن", "approved": False},
    {"hebrew": "תוכנית", "english": "program", "arabic": "برنامج", "approved": False},
    {"hebrew": "קומפיילר", "english": "compiler", "arabic": "مترجم", "approved": False},
    {"hebrew": "פלט", "english": "output", "arabic": "مخرجات", "approved": False},
    {"hebrew": "קלט", "english": "input", "arabic": "مدخلات", "approved": False},
    {"hebrew": "תנאי", "english": "condition", "arabic": "شرط", "approved": False},
    {"hebrew": "ביטוי", "english": "expression", "arabic": "تعبير", "approved": False},
    {"hebrew": "פעולה אריתמטית", "english": "arithmetic op", "arabic": "عملية حسابية", "approved": False},
    {"hebrew": "הדפסה", "english": "print", "arabic": "طباعة", "approved": False},
    {"hebrew": "מחרוזת", "english": "string", "arabic": "سلسلة نصية", "approved": False},
    {"hebrew": "תו", "english": "character", "arabic": "حرف", "approved": False},
    {"hebrew": "בוליאני", "english": "boolean", "arabic": "منطقي", "approved": False},
    {"hebrew": "ערך", "english": "value", "arabic": "قيمة", "approved": False},
    {"hebrew": "טיפוס", "english": "type", "arabic": "نوع", "approved": False},
]
# ─────────────────────────────────────────────────────────────────────────────


def is_untranslated_run(run: dict) -> bool:
    """
    Returns True if this run should NOT be translated.
    Covers: code (Courier New font), pure English, numbers, symbols.
    Detection is based on character content — not font name or lang attribute,
    since lang can be missing (inherited) and font names vary.
    A run is untranslated if it contains no Hebrew and no Arabic characters.
    """
    font = run.get("font_name") or ""
    text = run.get("text", "").strip()

    # Empty or whitespace-only
    if not text:
        return True

    # Code font — always untranslated regardless of content
    if font in CODE_FONTS:
        return True

    # If text contains no Hebrew and no Arabic — untranslated (English, numbers,
    # symbols, and standalone Hebrew punctuation such as the maqaf "־").
    if not has_hebrew_letters(text) and not has_arabic(text):
        return True

    return False


def load_glossary(csv_path: Path) -> list[dict]:
    """
    Loads glossary from CSV file. Returns list of dicts:
    {"hebrew": ..., "english": ..., "arabic": ..., "approved": True/False}

    Backward compatible: old files with only 3 columns (no approved column)
    are treated as already approved=True, since they were presumably already
    in use/reviewed. Only newly discovered terms are marked approved=False.
    """
    if not csv_path.exists():
        return [dict(entry) for entry in DEFAULT_GLOSSARY]

    glossary = []
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 3 and row[0].strip() and not row[0].startswith("#"):
                if len(row) >= 4 and row[3].strip():
                    approved = row[3].strip().upper() in ("TRUE", "1", "YES")
                else:
                    approved = True  # legacy row without the column — assume already reviewed
                glossary.append({
                    "hebrew":  row[0].strip(),
                    "english": row[1].strip(),
                    "arabic":  row[2].strip(),
                    "approved": approved,
                })
    return glossary


def save_glossary(csv_path: Path, glossary: list[dict]):
    """Saves glossary to CSV file, including the approved column."""
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["# hebrew", "english", "arabic", "approved"])
        for entry in glossary:
            writer.writerow([
                entry["hebrew"],
                entry["english"],
                entry["arabic"],
                "TRUE" if entry.get("approved") else "FALSE",
            ])


def glossary_to_prompt_text(glossary: list[dict]) -> str:
    """Formats glossary as text block for inclusion in prompts."""
    lines = []
    for entry in glossary:
        lines.append(f"  {entry['hebrew']} ({entry['english']}) -> {entry['arabic']}")
    return "\n".join(lines)


def glossary_hebrew_only_text(glossary: list[dict]) -> str:
    """
    Formats the glossary as a bare comma-separated list of Hebrew terms.
    Used by detect_new_glossary_terms(), which only needs to know WHICH terms
    already exist — it never needs their English or Arabic columns. Dropping
    those two columns cuts this block to roughly a third of the full format.
    """
    return ", ".join(entry["hebrew"] for entry in glossary)


def normalize_he(text: str) -> str:
    """Converts Hebrew final letters to their regular form for matching."""
    return text.translate(HEBREW_FINALS)


def has_hebrew(text: str) -> bool:
    """
    Returns True if the text contains any Hebrew letter.
    Kept as a named alias because reject_new_term() reads better with it.
    """
    return has_hebrew_letters(text)


def reject_new_term(he: str, en: str, ar: str, glossary: list[dict]) -> str | None:
    """
    Deterministic gate for a candidate glossary term proposed by the LLM.
    Returns a short rejection reason, or None if the term should be accepted.

    Runs in addition to (not instead of) the criteria stated in the prompt —
    the model follows instructions inconsistently, these rules do not.
    """
    if not he or not ar:
        return "missing hebrew or arabic"

    # A glossary entry can only ever fire on text that gets translated, and runs
    # with no Hebrew are never translated (see is_untranslated_run). An entry
    # like "CPU" or "int" is therefore dead weight at best, and at worst tells
    # the model to translate an English identifier that must stay unchanged.
    if not has_hebrew(he):
        return "no Hebrew — English/code identifiers are never translated"

    if len(he) < MIN_HEBREW_TERM_LEN:
        return f"too short (<{MIN_HEBREW_TERM_LEN} chars) — likely a common word"

    if he in GENERAL_VOCAB_BLOCKLIST:
        return "general vocabulary, not a technical term"

    he_n = normalize_he(he)

    for entry in glossary:
        other = entry["hebrew"]
        other_n = normalize_he(other)

        if he_n == other_n:
            return f"already in glossary as '{other}'"

        # Morphological variant: one contains the other and they are nearly the
        # same length ("הפלט" vs "פלט"). A real compound like "שיטה סטטית" vs
        # "שיטה" differs by much more and is allowed through.
        short, long_ = (he_n, other_n) if len(he_n) <= len(other_n) else (other_n, he_n)
        if (
            len(short) >= MORPH_MIN_LEN
            and short in long_
            and len(long_) - len(short) <= MORPH_MAX_DIFF
        ):
            return f"morphological variant of existing '{other}'"

    return None


def core_glossary(glossary: list[dict]) -> list[dict]:
    """
    Returns the subset of the live glossary considered "core" — the basic CS
    terms that are always sent regardless of whether they match the text.

    The core set is defined by the Hebrew terms in DEFAULT_GLOSSARY, but the
    Arabic values are taken from the LIVE glossary, never from DEFAULT_GLOSSARY.
    That matters: the master CSV may hold a reviewed translation that differs
    from the built-in default (e.g. אינדקס is "مكان" in the CSV but "فهرس" in
    DEFAULT_GLOSSARY), and the reviewed one must win.

    To change which terms are core, edit the DEFAULT_GLOSSARY list above.
    """
    core_he = {entry["hebrew"] for entry in DEFAULT_GLOSSARY}
    return [e for e in glossary if e["hebrew"] in core_he]


def filter_glossary(text: str, glossary: list[dict]) -> list[dict]:
    """
    Returns only the glossary entries relevant to the given Hebrew text:
    every entry whose Hebrew term appears in the text as a substring (after
    final-letter normalization on both sides), plus the core set when
    USE_CORE_GLOSSARY is enabled.

    Matching is on the multi-word term as a whole, not word-by-word, so
    compound entries like "ערך ברירת מחדל" and "שיטה סטטית" are still found.
    Order and de-duplication follow the original glossary order.
    """
    norm_text = normalize_he(text)

    keep_he = {
        e["hebrew"] for e in glossary
        if e["hebrew"] and normalize_he(e["hebrew"]) in norm_text
    }
    if USE_CORE_GLOSSARY:
        keep_he |= {e["hebrew"] for e in core_glossary(glossary)}

    seen = set()
    result = []
    for e in glossary:
        if e["hebrew"] in keep_he and e["hebrew"] not in seen:
            seen.add(e["hebrew"])
            result.append(e)
    return result


def build_call_kwargs(messages, temperature=None) -> dict:
    """
    Assembles the keyword arguments for one chat-completions call.

    The whole point of this function is that reasoning models and classic models
    take DIFFERENT parameters, and sending the wrong one is a hard 400, not a
    warning. Classic models get `temperature`; reasoning models must not receive
    it at all — omitted, not set to some safe value — and get `reasoning_effort`
    instead. Keeping this in one place means switching MODEL is a config change,
    not a code change.
    """
    kwargs = {"model": MODEL, "messages": messages}

    if SUPPORTS_TEMPERATURE:
        kwargs["temperature"] = temperature if temperature is not None else TEMPERATURE
    elif REASONING_EFFORT:
        # `temperature` is deliberately absent here. The caller's requested
        # temperature (e.g. 0.3 on a strict retry) has no equivalent on a
        # reasoning model and is simply dropped — see translate_run().
        kwargs["reasoning_effort"] = REASONING_EFFORT

    return kwargs


def call_llm_with_retry(client, messages, temperature=None):
    """
    Calls the OpenAI API with automatic retry on rate limit errors (429).
    Waits with exponential backoff between retries.
    """
    delay = RETRY_BASE_DELAY
    for attempt in range(1, RETRY_MAX_ATTEMPTS + 1):
        try:
            response = client.chat.completions.create(
                **build_call_kwargs(messages, temperature)
            )
            # Record real token usage as reported by the API, so the cost
            # summary at the end is measured rather than guessed.
            USAGE["calls"] += 1
            usage = getattr(response, "usage", None)
            if usage is not None:
                USAGE["prompt_tokens"]     += getattr(usage, "prompt_tokens", 0) or 0
                USAGE["completion_tokens"] += getattr(usage, "completion_tokens", 0) or 0

                # Sub-counts. Present on reasoning models and on any model with
                # prompt caching; absent elsewhere, hence the defensive getattr.
                cdet = getattr(usage, "completion_tokens_details", None)
                if cdet is not None:
                    USAGE["reasoning_tokens"] += getattr(cdet, "reasoning_tokens", 0) or 0
                pdet = getattr(usage, "prompt_tokens_details", None)
                if pdet is not None:
                    USAGE["cached_tokens"] += getattr(pdet, "cached_tokens", 0) or 0
            return response
        except Exception as e:
            err = str(e)
            if "429" in err or "rate_limit" in err.lower():
                if attempt < RETRY_MAX_ATTEMPTS:
                    print(f"\n    [rate limit] Waiting {delay}s before retry {attempt}/{RETRY_MAX_ATTEMPTS - 1}...")
                    time.sleep(delay)
                    delay *= 2
                else:
                    print(f"\n    [rate limit] Max retries reached, giving up.")
                    raise
            else:
                raise
    return None


def preflight_check(client) -> bool:
    """
    Sends one minimal request to confirm the model name and the parameter set
    are accepted, BEFORE committing to hundreds of paragraphs.

    Worth the fraction of a cent: the failure this catches (wrong model id, or
    temperature sent to a reasoning model) is a 400 on the very first real call,
    and without this check the operator sees it only after the run has started.
    """
    mode = (f"temperature={TEMPERATURE}" if SUPPORTS_TEMPERATURE
            else f"reasoning_effort={REASONING_EFFORT}")
    print(f"Preflight: {MODEL} ({mode}) ...", end=" ")
    try:
        call_llm_with_retry(client, [{"role": "user", "content": "Reply with: ok"}])
    except Exception as e:
        print("FAILED")
        print(f"\n  The API rejected the request: {e}")
        print(f"\n  Things to check:")
        print(f"    - Is '{MODEL}' a valid model id for your account?")
        print(f"    - Reasoning models reject 'temperature' entirely. This script")
        print(f"      decides by name prefix {REASONING_MODEL_PREFIXES};")
        print(f"      it currently treats '{MODEL}' as "
              f"{'CLASSIC (sends temperature)' if SUPPORTS_TEMPERATURE else 'REASONING (sends reasoning_effort)'}.")
        print(f"    - Override the model with:  export TRANSLATE_MODEL=<id>")
        return False
    print("ok")
    return True


def normalize_arabic_punctuation(text: str) -> str:
    """
    Enforces consistent punctuation regardless of what the LLM produced.
    The LLM is instructed via the prompt to use the standard "?" instead of
    the Arabic "؟", but even at temperature=0 this is not 100% reliable —
    so we also normalize deterministically here as a safety net.
    """
    if not text:
        return text
    return text.replace("؟", "?")


def has_leftover_hebrew(text: str) -> bool:
    """
    Returns True if a TRANSLATED text still contains Hebrew letters, i.e. the
    translation is incomplete.

    Letters only. A maqaf ("־") legitimately survives translation as ordinary
    punctuation; under the old full-block test it counted as leftover Hebrew and
    triggered a strict retry on text that was in fact correct.
    """
    return has_hebrew_letters(text)


def paragraph_is_translated(para: dict) -> bool:
    """
    Returns True if a paragraph should be treated as already translated and
    can be skipped when resuming an interrupted run.

    Prefers the explicit "_translated" flag, which this version of the script
    sets on every paragraph it successfully processes. Falls back to
    inferring completion from run content for JSON files produced by an
    older version of the script (before this flag existed) — a run counts as
    done if it has a non-empty text_translated, or if its own source text
    was empty to begin with (nothing to translate there in the first place).
    This lets a partially-completed output from before this feature existed
    still be resumed without re-translating everything.
    """
    if para.get("_translated"):
        return True

    for run in para["runs"]:
        text_translated = run.get("text_translated")
        if text_translated is None:
            return False
        if text_translated == "" and run.get("text", "").strip() != "":
            return False

    return True


def translate_run(client: OpenAI, text: str, glossary: list[dict], strict_retry: bool = False) -> str:
    """
    Translates a single Hebrew run to Arabic.
    strict_retry: used when a first attempt left Hebrew words untranslated.
    Adds explicit emphasis on translating every word.

    On a CLASSIC model the retry also raises the temperature to 0.3, because at
    temperature=0 the model is deterministic and re-sending an identical prompt
    would reproduce the identical incomplete answer.

    On a REASONING model that lever does not exist — temperature cannot be sent
    at all. The requested 0.3 is silently dropped by build_call_kwargs(). The
    retry still differs from the first attempt because the prompt itself is
    stronger, and reasoning models are not deterministic across calls anyway, so
    a plain re-ask can succeed on its own. If leftover Hebrew turns out to be
    common on such a model, the lever to reach for is REASONING_EFFORT, not
    temperature.
    """
    glossary_text = glossary_to_prompt_text(glossary)

    completeness_rule = ""
    if strict_retry:
        completeness_rule = (
            "\n- CRITICAL: a previous attempt left some Hebrew words untranslated. "
            "Make sure EVERY Hebrew word is translated — including short words like "
            "conjunctions (e.g. \u05d5-, \u05d0\u05ea, \u05e9\u05dc) and words at the "
            "very end of the text. Do not skip any word.\n"
        )

    prompt = f"""You are a professional Hebrew-to-Arabic translator specializing in
computer science education for high school students.

Translate the following Hebrew text to Arabic.

STRICT RULES:
- Translate ONLY the Hebrew words
- Keep any English words, code keywords, or technical identifiers UNCHANGED
- Use natural Arabic appropriate for high school students
- Return ONLY the translated text, no explanation, no markdown
- Always use the standard question mark "?" — NEVER use the Arabic question mark "؟"{completeness_rule}
MANDATORY GLOSSARY — always use these exact Arabic translations:
{glossary_text}

Hebrew text to translate:
{text}"""

    response = call_llm_with_retry(
        client,
        [{"role": "user", "content": prompt}],
        temperature=0.3 if strict_retry else None,
    )
    return normalize_arabic_punctuation(response.choices[0].message.content.strip())


def verify_paragraph(client: OpenAI, text_he: str, text_ar: str) -> tuple[bool, str]:
    """
    Asks the LLM whether the Hebrew and Arabic paragraphs have the same meaning.
    Returns (is_match: bool, explanation: str)

    Deliberately takes NO glossary: this check is about semantic equivalence
    between two paragraphs, not about terminology consistency. The glossary was
    already enforced when the runs were translated, and including it here only
    added thousands of input tokens per paragraph without affecting the verdict.
    """
    prompt = f"""You are a professional Hebrew-Arabic translation reviewer specializing in
computer science education.

Compare these two paragraphs and decide if they convey the SAME meaning:

Hebrew:
{text_he}

Arabic:
{text_ar}

Respond with ONLY a JSON object in this exact format:
{{"match": true, "note": "brief explanation"}}

- match: true if meaning is equivalent, false if there is a significant difference
- note: one short sentence explaining your decision (in English)"""

    response = call_llm_with_retry(client, [{"role": "user", "content": prompt}])

    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()

    if not raw:
        print(f"\n    [verify_paragraph] WARNING: empty response from LLM, assuming mismatch")
        return False, "LLM returned empty response"

    try:
        result = json.loads(raw)
        return result.get("match", False), result.get("note", "")
    except json.JSONDecodeError as e:
        print(f"\n    [verify_paragraph] WARNING: could not parse JSON: {e}")
        print(f"    Raw response was: {repr(raw[:200])}")
        return False, f"JSON parse error: {e} | raw: {raw[:100]}"


def translate_full_paragraph(client: OpenAI, text_he: str, glossary: list[dict]) -> str:
    """Translates an entire paragraph as one unit (fallback when run-level fails QA)."""
    glossary_text = glossary_to_prompt_text(glossary)

    prompt = f"""You are a professional Hebrew-to-Arabic translator specializing in
computer science education for high school students.

Translate the following Hebrew paragraph to Arabic.

STRICT RULES:
- Translate ONLY the Hebrew words
- Keep any English words, code keywords, numbers, and technical identifiers UNCHANGED
- Keep the same sentence structure and order as the original
- Use natural Arabic appropriate for high school students
- Return ONLY the translated text, no explanation, no markdown
- Always use the standard question mark "?" — NEVER use the Arabic question mark "؟"

MANDATORY GLOSSARY — always use these exact Arabic translations:
{glossary_text}

Hebrew paragraph:
{text_he}"""

    response = call_llm_with_retry(client, [{"role": "user", "content": prompt}])
    return normalize_arabic_punctuation(response.choices[0].message.content.strip())


def split_unified_translation_into_runs(
    client: OpenAI,
    runs: list[dict],
    unified_ar: str,
    glossary: list[dict]
) -> list[str]:
    """
    When a unified paragraph translation is used (QA fallback),
    asks the LLM to split it back into the same number of translatable runs.
    Returns a list of Arabic strings, one per translatable run.
    """
    translatable = [(i, r) for i, r in enumerate(runs) if not is_untranslated_run(r)]
    if len(translatable) == 1:
        return [unified_ar]

    run_texts = [r["text"] for _, r in translatable]

    prompt = f"""The following Arabic text is a translation of a Hebrew paragraph
that was made up of {len(translatable)} separate text segments.

Arabic translation (full paragraph):
{unified_ar}

Original Hebrew segments (in order):
{json.dumps(run_texts, ensure_ascii=False, indent=2)}

Split the Arabic translation back into exactly {len(translatable)} segments,
matching the structure of the Hebrew segments.
Keep code/English words unchanged.

Return ONLY a JSON array of {len(translatable)} strings, no explanation:
["segment1", "segment2", ...]"""

    response = call_llm_with_retry(client, [{"role": "user", "content": prompt}])

    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()

    if not raw:
        print(f"\n    [split_runs] WARNING: empty response, using unified translation in first run")
        return [unified_ar] + [""] * (len(translatable) - 1)

    try:
        parts = json.loads(raw)
        if len(parts) != len(translatable):
            print(f"\n    [split_runs] WARNING: expected {len(translatable)} segments, got {len(parts)}, using fallback")
            return [unified_ar] + [""] * (len(translatable) - 1)
        return parts
    except json.JSONDecodeError as e:
        print(f"\n    [split_runs] WARNING: could not parse JSON: {e}")
        print(f"    Raw response was: {repr(raw[:200])}")
        return [unified_ar] + [""] * (len(translatable) - 1)


def detect_new_glossary_terms(
    client: OpenAI,
    text_he: str,
    glossary: list[dict]
) -> list[dict]:
    """
    Asks the LLM if there are any new CS technical terms in the text
    not already in the glossary. Returns list of new term dicts, each marked
    approved=False so the teacher can review and confirm them later.

    Called ONCE PER SLIDE (on all of that slide's Hebrew text joined together),
    not once per paragraph. Term discovery does not benefit from paragraph-level
    granularity, and this cuts what used to be ~1/3 of all API calls down to one
    call per slide.

    The prompt sends only the Hebrew column of the glossary — the model needs to
    know which terms are already covered, not how they were translated — which
    makes this block roughly a third the size of the full three-column format.
    """
    known_terms = glossary_hebrew_only_text(glossary)

    prompt = f"""You are a computer science terminology expert.

Review this Hebrew text from a CS education presentation:
{text_he}

Terms already covered by the glossary (do NOT return any of these):
{known_terms}

Identify any NEW computer science technical terms in the text that are NOT already
in the list above.

A term qualifies ONLY IF BOTH of these are true:

1. AMBIGUOUS IN ARABIC — a competent translator could reasonably render it in
   more than one way, and fixing a single choice is what keeps the course
   consistent. If there is only one obvious Arabic word for it, it does not
   need a glossary entry.

2. GENUINELY TECHNICAL — it carries a specific computer-science meaning, not a
   general Hebrew word that happens to appear in a technical sentence.

REJECT, do not return:
- Common words: דוגמה, שאלה, פתרון, בעיה, שלב, גודל, מספר, נכון, למשל
- Inflections or definite forms of terms already listed: הפלט, תנאים, מערכים
- English or code identifiers: CPU, int, main, System.out, a++, i, x
- Whole phrases or sentence fragments — single terms or short compounds only
- Anything already in the list above, in any grammatical form

Prefer returning an empty array over returning a weak term. Precision matters
far more than coverage here: every term you return becomes a MANDATORY
translation for the rest of the course, and a human has to review it.

Return ONLY a JSON array of new terms (can be empty):
[
  {{"hebrew": "...", "english": "...", "arabic": "..."}},
  ...
]

If no new terms found, return: []"""

    response = call_llm_with_retry(client, [{"role": "user", "content": prompt}])

    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()

    if not raw:
        return []

    try:
        new_terms = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"\n    [glossary] WARNING: could not parse JSON: {e}")
        print(f"    Raw response was: {repr(raw[:200])}")
        return []

    # Deterministic gate. The prompt above asks for the same thing, but the model
    # complies unevenly — these checks do not.
    result = []
    accepted_so_far = []
    for term in new_terms:
        he = term.get("hebrew", "").strip()
        en = term.get("english", "").strip()
        ar = term.get("arabic", "").strip()

        # Check against the live glossary AND against terms accepted earlier in
        # this same batch, so one batch cannot introduce two variants of a term.
        reason = reject_new_term(he, en, ar, glossary + accepted_so_far)
        if reason:
            REJECTED["count"] += 1
            REJECTED["reasons"].append((he or "(empty)", reason))
            continue

        entry = {"hebrew": he, "english": en, "arabic": ar, "approved": False}
        result.append(entry)
        accepted_so_far.append(entry)

    return result


def detect_slide_glossary_terms(
    client: OpenAI,
    slide: dict,
    glossary: list[dict]
) -> list[dict]:
    """
    Runs new-term detection once for an entire slide and appends anything found
    to the glossary in place. Returns the list of newly added terms.

    Runs BEFORE the slide's paragraphs are translated, so terms discovered here
    are available to that same slide's translations — previously, detection ran
    after each paragraph and could only help later ones.
    """
    text_he = "\n".join(
        run["text"]
        for shape in slide["shapes"]
        for para in shape["paragraphs"]
        for run in para["runs"]
    )

    if not has_hebrew_letters(text_he):
        return []

    new_terms = detect_new_glossary_terms(client, text_he, glossary)
    if new_terms:
        glossary.extend(new_terms)
    return new_terms


def translate_paragraph(
    client: OpenAI,
    slide_number: int,
    shape_id: str,
    shape_name: str,
    para: dict,
    glossary: list[dict],
    qa_rows: list[dict]
) -> dict:
    """
    Translates all runs in a paragraph.
    Applies QA check and falls back to unified translation if needed.
    Appends a row to qa_rows for the Excel report.
    Returns updated paragraph dict with text_translated filled.

    The `glossary` argument is the full master glossary. It is filtered ONCE here
    down to the terms relevant to this paragraph, and only that subset is passed
    to the translation calls below. Filtering happens per call to this function
    (not once for the whole run) so that terms discovered by
    detect_new_glossary_terms() on earlier slides are picked up automatically.
    """
    runs = para["runs"]

    # Hebrew source text of the whole paragraph — needed up front to select the
    # relevant glossary terms. (Also reused as text_he in Step 2 below.)
    text_he = "".join(r["text"] for r in runs)
    para_glossary = filter_glossary(text_he, glossary)

    # Escape routes for untranslated Hebrew, collected as they happen and acted
    # on once at the end of this function. v7 printed a warning at each site and
    # carried on, so the damage only surfaced when the teacher read the deck.
    leftover_routes = []

    # Step 1: Translate each Hebrew run individually
    for i, run in enumerate(runs):
        if is_untranslated_run(run):
            # Keep as-is, but add spaces on edges adjacent to Hebrew/Arabic runs
            # to prevent English words from merging with surrounding Arabic text
            text = run["text"]
            prev_is_hebrew = (i > 0) and not is_untranslated_run(runs[i - 1])
            next_is_hebrew = (i < len(runs) - 1) and not is_untranslated_run(runs[i + 1])
            if prev_is_hebrew and not text.startswith(" "):
                text = " " + text
            if next_is_hebrew and not text.endswith(" "):
                text = text + " "
            run["text_translated"] = text
        else:
            original_text = run["text"]
            translated = translate_run(client, original_text, para_glossary)

            # Defensive retry: the LLM sometimes leaves a trailing/stray Hebrew
            # word untranslated inside an otherwise-translated run. If any
            # Hebrew remains, retry with a stronger prompt + higher temperature —
            # retrying with the identical prompt at temperature=0 would just
            # reproduce the same incomplete result.
            if has_leftover_hebrew(translated):
                retry_translated = translate_run(client, original_text, para_glossary, strict_retry=True)
                translated = retry_translated
                if has_leftover_hebrew(retry_translated):
                    # Route (a). The strict retry is the last automatic remedy
                    # available, so the text is kept — but the paragraph is now
                    # flagged for human review instead of merely logged.
                    print(f"\n    [translate_run] Hebrew leftover persists after retry: {repr(translated[:80])}")
                    leftover_routes.append(("retry exhausted", original_text, retry_translated))

            # Preserve the original run's leading/trailing whitespace pattern.
            # The LLM response is .strip()-ped internally, which can silently
            # drop a meaningful boundary space that existed between this run
            # and its neighbor (e.g. two adjacent Hebrew/Arabic runs with no
            # punctuation between them) — reapply it here deterministically.
            if original_text.startswith(" ") and not translated.startswith(" "):
                translated = " " + translated
            if original_text.endswith(" ") and not translated.endswith(" "):
                translated = translated + " "

            run["text_translated"] = translated

    # Step 1b: Deduplicate boundary spaces. Two independent mechanisms above can
    # each add a space at the same run boundary (e.g. a translatable run's
    # preserved trailing space AND its untranslated neighbor's leading space),
    # producing a double space like "مخرجات،  CPU". Collapse any such pair down
    # to exactly one space, keeping ownership on the earlier run.
    for i in range(len(runs) - 1):
        cur_text = runs[i]["text_translated"]
        nxt_text = runs[i + 1]["text_translated"]
        if cur_text.endswith(" ") and nxt_text.startswith(" "):
            runs[i + 1]["text_translated"] = nxt_text.lstrip(" ")
            if not runs[i]["text_translated"].endswith(" "):
                runs[i]["text_translated"] += " "

    # Step 2: Assemble the Arabic paragraph (text_he was already built above)
    text_ar_runs = "".join(r["text_translated"] for r in runs)

    # Skip QA for paragraphs with no Hebrew content.
    # (Named para_has_hebrew, not has_hebrew: a local of that name would shadow
    # the module-level has_hebrew() function for the whole of this function.)
    para_has_hebrew = has_hebrew_letters(text_he)
    if not para_has_hebrew:
        qa_rows.append({
            "slide": slide_number,
            "shape_id": shape_id,
            "shape_name": shape_name,
            "para_index": para["para_index"],
            "text_he": text_he,
            "text_ar_runs": text_ar_runs,
            "text_ar_unified": "",
            "status": "skipped (no Hebrew)",
            "note": "",
        })
        return para

    # Step 3: Verify meaning match
    match, note = verify_paragraph(client, text_he, text_ar_runs)

    status = "pass"
    text_ar_unified = ""

    if not match:
        translatable_indices = [i for i, r in enumerate(runs) if not is_untranslated_run(r)]

        if translatable_indices:
            # Step 4: Fallback — re-translate only the Hebrew content of the
            # translatable runs, joined together (NOT the full paragraph).
            # Untranslated (English/code) runs are deliberately excluded here:
            # they already have correct text_translated from Step 1, and
            # re-including their text inside the unified translation would
            # duplicate it once both are placed back into the paragraph.
            text_he_translatable = "".join(runs[i]["text"] for i in translatable_indices)
            text_ar_unified = normalize_arabic_punctuation(
                translate_full_paragraph(client, text_he_translatable, para_glossary)
            )

            parts = split_unified_translation_into_runs(client, runs, text_ar_unified, para_glossary)
            parts = [normalize_arabic_punctuation(p) for p in parts]

            # Validate the split: must have the right number of parts, and none
            # of them may still contain leftover Hebrew (a sign the split LLM call
            # garbled the text instead of cleanly dividing the translation).
            split_is_valid = (
                len(parts) == len(translatable_indices)
                and not any(has_leftover_hebrew(p) for p in parts)
            )

            # Route (b). v7 validated `parts` but never validated
            # text_ar_unified itself, and then wrote exactly that unvalidated
            # string into the first run whenever the split failed. Six slides of
            # unit 2.6 (6, 21, 27, 33, 38, 43) shipped Hebrew through here.
            # Check it once, here, so BOTH branches below are covered: a
            # unified text with leftover Hebrew is bad whether it is split or not.
            if has_leftover_hebrew(text_ar_unified):
                leftover_routes.append(
                    ("unified fallback", text_he_translatable, text_ar_unified)
                )

            if split_is_valid:
                for idx, run_idx in enumerate(translatable_indices):
                    runs[run_idx]["text_translated"] = parts[idx]
            else:
                # Safe fallback: put the full unified translation in the FIRST
                # translatable run and leave the rest empty. This guarantees no
                # mixed-language or duplicated text, even if it means losing
                # intra-paragraph formatting differences (e.g. partial bold).
                first_idx = translatable_indices[0]
                runs[first_idx]["text_translated"] = text_ar_unified
                for run_idx in translatable_indices[1:]:
                    runs[run_idx]["text_translated"] = ""
                note += " | split validation failed - unified translation placed in first run only"
        else:
            text_ar_unified = ""

        status = "fail->fixed"

    # ─── Final leftover-Hebrew gate ───────────────────────────────────────────
    # Re-assemble the paragraph from whatever the steps above actually left in
    # the runs — the QA fallback may have rewritten them — and test the result.
    #
    # The FINAL text is what decides, not the intermediate routes. v8 raised
    # REVIEW as soon as any route reported leftover Hebrew, which over-counted:
    # on unit 2.6 one paragraph was flagged even though the unified QA fallback
    # had already repaired it (21 flagged, 20 genuinely broken). A number that
    # is only approximately right stops being read, so the routes are now
    # evidence for HOW a paragraph broke, and the final text decides WHETHER.
    text_ar_final = "".join(r["text_translated"] for r in runs)

    if has_leftover_hebrew(text_ar_final):
        if not leftover_routes:
            # No route claimed it: something outside the two known paths left
            # Hebrew behind. Record it anyway — that is the point of a backstop.
            leftover_routes.append(("final assembly", text_he, text_ar_final))

        routes = ", ".join(sorted({r[0] for r in leftover_routes}))
        for route, he_part, ar_part in leftover_routes:
            record_leftover(slide_number, shape_id, para["para_index"],
                            route, he_part, ar_part)
        status += " + REVIEW (hebrew leftover)"
        note = (note + " | " if note else "") + f"UNTRANSLATED HEBREW REMAINS via: {routes}"
    elif leftover_routes:
        # Detected mid-flight, repaired before the end. Not a failure, but worth
        # recording in the QA row: it marks a paragraph the model struggled with.
        routes = ", ".join(sorted({r[0] for r in leftover_routes}))
        note = (note + " | " if note else "") + f"leftover Hebrew during translation was repaired ({routes})"

    text_ar_runs = text_ar_final

    # NOTE: new-term detection used to run here, once per paragraph. It now runs
    # once per slide from main(), before that slide's paragraphs are translated —
    # see detect_slide_glossary_terms().

    qa_rows.append({
        "slide": slide_number,
        "shape_id": shape_id,
        "shape_name": shape_name,
        "para_index": para["para_index"],
        "text_he": text_he,
        "text_ar_runs": text_ar_runs,
        "text_ar_unified": text_ar_unified,
        "status": status,
        "note": note,
    })

    return para


def save_qa_excel(qa_rows: list[dict], output_path: Path):
    """Saves the QA review Excel file."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Translation QA"

    headers = [
        "Slide", "Shape ID", "Shape Name", "Para",
        "Hebrew (original)", "Arabic (run-by-run)", "Arabic (unified)",
        "Status", "Note"
    ]
    col_widths = [8, 10, 20, 6, 40, 40, 40, 16, 35]

    header_fill  = PatternFill("solid", fgColor="EEEDFE")
    pass_fill    = PatternFill("solid", fgColor="D4EDDA")
    fail_fill    = PatternFill("solid", fgColor="F8D7DA")
    skip_fill    = PatternFill("solid", fgColor="FFF3CD")
    review_fill  = PatternFill("solid", fgColor="FFD8A8")   # orange: Hebrew left in the output
    header_font  = Font(bold=True, color="3C3489")

    for col, (h, w) in enumerate(zip(headers, col_widths), 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[cell.column_letter].width = w

    ws.row_dimensions[1].height = 22

    for i, row in enumerate(qa_rows, 2):
        status = row.get("status", "")

        # REVIEW is tested FIRST: such a status also contains "pass" or "fail",
        # and a paragraph that still holds Hebrew must never be painted green.
        if "REVIEW" in status:
            row_fill = review_fill
        elif "pass" in status:
            row_fill = pass_fill
        elif "fail" in status:
            row_fill = fail_fill
        elif "skip" in status:
            row_fill = skip_fill
        else:
            row_fill = None

        values = [
            row["slide"],
            row["shape_id"],
            row["shape_name"],
            row["para_index"],
            row["text_he"],
            row["text_ar_runs"],
            row["text_ar_unified"],
            row["status"],
            row["note"],
        ]

        for col, val in enumerate(values, 1):
            cell = ws.cell(row=i, column=col, value=val)
            cell.alignment = Alignment(horizontal="right", vertical="top", wrap_text=True)
            if row_fill:
                cell.fill = row_fill

        ws.row_dimensions[i].height = 50

    ws.freeze_panes = "A2"
    wb.save(output_path)


def print_help():
    print("""
translate_json.py — Hebrew to Arabic PPTX JSON translator
==========================================================

USAGE:
    python translate_json.py <input.json> [glossary.csv] [output.json] [--update-glossary] [--qa]

ARGUMENTS:
    input.json      JSON file produced by extract_pptx_to_json.py
    glossary.csv    Path to the SHARED master glossary CSV, prepared before translation.
                     Read-only unless --update-glossary is given.
    output.json     Output path for translated JSON  (optional — defaults to input_ar.json)

FLAGS (both off by default):
    --update-glossary   Detect new technical terms once per slide (one extra API call
                        per slide) and append them to glossary.csv with approved=FALSE.
                        The file is rewritten in place.
    --qa                Write <name>_qa.xlsx and <name>_ar_qa_rows.json.

OUTPUT FILES:
    <name>_ar.json  Translated JSON — input for rebuild_pptx_from_json.py
    glossary.csv    only with --update-glossary — the SAME file, updated in place
    <name>_qa.xlsx  only with --qa — green=pass, red=fail->fixed, yellow=skipped,
                     orange=REVIEW (Hebrew left in the output)

TRANSLATION LOGIC (per paragraph):
    1. Each Hebrew run is translated individually (English/code runs are kept as-is)
    2. The full paragraph is assembled and verified for meaning consistency
    3. If mismatch: full paragraph is re-translated and split back into runs
    4. With --qa: every paragraph is logged to the QA Excel file

GLOSSARY INJECTION (cost control):
    The master glossary is NOT sent in full on every call. Each paragraph gets only
    the terms whose Hebrew appears in its text (matched as a substring, with Hebrew
    final letters normalized so "מערכים" still matches "מערך"), plus a fixed core
    set of basic CS terms.
    The core set exists because substring matching cannot catch morphological
    variants that change the word pattern - glossary "הדפסה" vs text "נדפיס" is the
    same root but will not match. Set USE_CORE_GLOSSARY = False at the top of this
    file to send matched terms only (cheaper, slightly less consistent).
    Typical result: ~1,300 characters of glossary per call with the core set on,
    versus ~13,000 before.

RATE LIMIT HANDLING:
    - Retries automatically on OpenAI 429 errors (up to 5 attempts, exponential backoff)
    - Progress is auto-saved every 20 paragraphs so a crash does not lose all work

REQUIREMENTS:
    Python 3.10+
    pip install openai openpyxl

API KEY (required — set once per terminal session):
    Windows:   set OPENAI_API_KEY=sk-...
    Mac/Linux: export OPENAI_API_KEY=sk-...

EXAMPLES:
    python translate_json.py presentation.json glossary.csv
    python translate_json.py presentation.json glossary.csv presentation_ar.json
    python translate_json.py presentation.json glossary.csv --qa --update-glossary
""")


def main():
    # Flags may appear anywhere; everything else is positional, as before v10.
    known_flags = {"--update-glossary", "--qa"}
    flags = {a for a in sys.argv[1:] if a in known_flags}
    args  = [a for a in sys.argv[1:] if a not in known_flags]

    if not args or args[0] in ("-h", "--help", "-?"):
        print_help()
        sys.exit(0)

    unknown = [a for a in args if a.startswith("--")]
    if unknown:
        print(f"Error: unknown option(s): {' '.join(unknown)}  (known: {', '.join(sorted(known_flags))})")
        sys.exit(1)

    update_glossary = "--update-glossary" in flags
    write_qa        = "--qa" in flags

    if not API_KEY:
        print("Error: OPENAI_API_KEY is not set.")
        print("Run: export OPENAI_API_KEY='sk-...'")
        sys.exit(1)

    input_path = Path(args[0])
    if not input_path.exists():
        print(f"Error: file '{input_path}' not found.")
        sys.exit(1)

    # Determine glossary and output paths
    glossary_path = Path(args[1]) if len(args) > 1 else input_path.parent / f"{input_path.stem}_glossary.csv"
    output_path   = Path(args[2]) if len(args) > 2 else input_path.parent / f"{input_path.stem}_ar.json"
    qa_path       = input_path.parent / f"{input_path.stem}_qa.xlsx"
    qa_rows_path  = output_path.parent / f"{output_path.stem}_qa_rows.json"

    # Resume support: if a previous run already produced (even a partial)
    # output file, continue from THAT instead of the original input, so
    # paragraphs that were already translated (and already cost API credits)
    # are not re-translated. paragraph_is_translated() decides per-paragraph
    # whether to skip it.
    resuming = output_path.exists()
    if resuming:
        print(f"Found existing output '{output_path.name}' — resuming, already-translated paragraphs will be skipped.")
        with open(output_path, encoding="utf-8") as f:
            slides_data = json.load(f)
    else:
        with open(input_path, encoding="utf-8") as f:
            slides_data = json.load(f)

    glossary = load_glossary(glossary_path)
    print(f"Loaded {len(glossary)} glossary terms from {glossary_path.name if glossary_path.exists() else '(defaults)'}")

    client   = OpenAI(api_key=API_KEY)
    if not glossary_path.exists():
        print(f"WARNING: glossary '{glossary_path}' not found — translating with the small built-in default glossary.")

    qa_rows  = []   # always collected in memory: the end-of-run counts use them
    if write_qa and resuming and qa_rows_path.exists():
        with open(qa_rows_path, encoding="utf-8") as f:
            qa_rows = json.load(f)
        print(f"Loaded {len(qa_rows)} QA row(s) saved from a previous run.")

    total_paras = sum(
        len(shape["paragraphs"])
        for slide in slides_data
        for shape in slide["shapes"]
    )

    already_done = sum(
        1
        for slide in slides_data
        for shape in slide["shapes"]
        for para in shape["paragraphs"]
        if paragraph_is_translated(para)
    )
    if already_done:
        print(f"{already_done}/{total_paras} paragraphs already translated — they will be skipped, no API calls made for them.")
        if write_qa and not qa_rows:
            print("  NOTE: no saved QA rows were found for them (older run, or QA file not yet introduced),")
            print("        so the final QA Excel will only cover paragraphs translated in THIS run.")

    print(f"\ntranslate_json.py {VERSION}")
    mode = (f"temperature={TEMPERATURE}" if SUPPORTS_TEMPERATURE
            else f"reasoning_effort={REASONING_EFFORT}")
    print(f"Model: {MODEL}  ({'classic' if SUPPORTS_TEMPERATURE else 'reasoning'}, {mode})")
    print(f"Glossary: {'read + update (--update-glossary)' if update_glossary else 'read-only'}"
          f"   QA Excel: {'on (--qa)' if write_qa else 'off'}")
    if not PRICE_IS_KNOWN:
        print(f"  note: no MODEL_PRICING entry for this model — the cost estimate will be wrong.")

    if not preflight_check(client):
        print("\nAborting before any paragraph was translated. Nothing was changed.")
        sys.exit(1)

    print(f"Translating {total_paras} paragraphs across {len(slides_data)} slides...")
    print(f"Auto-save every {AUTOSAVE_EVERY} paragraphs -> {output_path}\n")
    done = 0
    total_new_terms = 0

    def autosave():
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(slides_data, f, ensure_ascii=False, indent=2)
        if write_qa:
            with open(qa_rows_path, "w", encoding="utf-8") as f:
                json.dump(qa_rows, f, ensure_ascii=False, indent=2)

    for slide in slides_data:
        slide_num = slide["slide_number"]

        # Run new-term detection ONCE for this slide, but only if the slide
        # actually has work left — a fully-translated slide on a resumed run
        # should not cost an API call.
        slide_has_work = any(
            not paragraph_is_translated(para)
            for shape in slide["shapes"]
            for para in shape["paragraphs"]
        )
        if update_glossary and slide_has_work:
            try:
                new_terms = detect_slide_glossary_terms(client, slide, glossary)
                if new_terms:
                    total_new_terms += len(new_terms)
                    print(f"  Slide {slide_num}: {len(new_terms)} new glossary term(s) -> "
                          + ", ".join(t["hebrew"] for t in new_terms))
            except Exception as e:
                # Term detection is an enhancement, not a requirement — never let
                # it abort a translation run that is otherwise working.
                print(f"  Slide {slide_num}: term detection failed ({e}) — continuing.")

        for shape in slide["shapes"]:
            for para in shape["paragraphs"]:
                done += 1

                if paragraph_is_translated(para):
                    para["_translated"] = True
                    continue

                print(f"  [{done}/{total_paras}] Slide {slide_num} | Shape {shape['shape_id']} | Para {para['para_index']}", end=" ")
                try:
                    translate_paragraph(
                        client, slide_num,
                        shape["shape_id"], shape["shape_name"],
                        para, glossary, qa_rows
                    )
                    para["_translated"] = True
                    last = qa_rows[-1]["status"]
                    print(f"-> {last}")
                except Exception as e:
                    print(f"-> ERROR: {e}")
                    # Auto-save progress before exiting so work is not lost
                    print(f"  Saving progress ({done - 1} paragraphs completed)...")
                    autosave()
                    if update_glossary:
                        save_glossary(glossary_path, glossary)
                    sys.exit(1)

                # Auto-save every N paragraphs
                if done % AUTOSAVE_EVERY == 0:
                    autosave()
                    print(f"  [autosave] {done}/{total_paras} paragraphs saved.")

    # Final save
    autosave()

    if update_glossary:
        save_glossary(glossary_path, glossary)
    if write_qa:
        save_qa_excel(qa_rows, qa_path)

    # Counted so the four buckets are mutually exclusive and sum to len(qa_rows).
    # REVIEW is checked first: its status string also contains "pass" or "fixed",
    # and counting such a paragraph as a pass is exactly how v7 hid this problem.
    review = sum(1 for r in qa_rows if "REVIEW" in r["status"])
    passed = sum(1 for r in qa_rows if r["status"] == "pass")
    fixed  = sum(1 for r in qa_rows if "fixed" in r["status"] and "REVIEW" not in r["status"])
    skipped= sum(1 for r in qa_rows if "skip" in r["status"])
    pending_terms = sum(1 for e in glossary if not e.get("approved"))

    # Cached input bills at the reduced rate; the rest at the standard rate.
    cached     = min(USAGE["cached_tokens"], USAGE["prompt_tokens"])
    uncached   = USAGE["prompt_tokens"] - cached
    cost_in    = (uncached / 1_000_000 * PRICE_INPUT_PER_1M
                  + cached / 1_000_000 * PRICE_CACHED_INPUT_PER_1M)
    # reasoning_tokens are already inside completion_tokens — not added again.
    cost_out   = USAGE["completion_tokens"] / 1_000_000 * PRICE_OUTPUT_PER_1M

    print(f"\nDone!")
    print(f"  pass:    {passed}")
    print(f"  fixed:   {fixed}")
    print(f"  skipped: {skipped}")
    print(f"  REVIEW (hebrew leftover): {review}")
    if update_glossary:
        print(f"  new glossary terms: {total_new_terms}")

    # The headline number for this release. v8 exists to drive it to zero; if it
    # is not zero, the deck is NOT ready to send to the teacher.
    if LEFTOVER["count"]:
        n_paras = len(LEFTOVER["paragraphs"])
        print(f"\n!! UNTRANSLATED HEBREW REACHED THE OUTPUT — {n_paras} paragraph(s), "
              f"{LEFTOVER['count']} record(s).")
        print(f"   This number must match 'REVIEW (hebrew leftover)' above.")
        print(f"   The teacher will see Hebrew in these places in the deck."
              + (" Orange rows in the QA Excel." if write_qa else ""))
        by_route = {}
        for slide, shape_id, para_index, route, he, ar in LEFTOVER["items"]:
            by_route.setdefault(route, []).append((slide, shape_id, para_index, he, ar))
        for route, items in by_route.items():
            print(f"\n   via {route}  ({len(items)}):")
            for slide, shape_id, para_index, he, ar in items:
                print(f"     slide {slide:>3} | shape {shape_id} | para {para_index}")
                print(f"       he: {he}")
                print(f"       ar: {ar}")
    else:
        print(f"\n  No untranslated Hebrew reached the output.")
    if REJECTED["count"]:
        print(f"  candidate terms rejected: {REJECTED['count']}")
        shown = {}
        for he, reason in REJECTED["reasons"]:
            shown.setdefault(reason, []).append(he)
        for reason, terms in shown.items():
            sample = ", ".join(terms[:6]) + (" ..." if len(terms) > 6 else "")
            print(f"     {len(terms):3d}  {reason}  ->  {sample}")
    mode = (f"temperature={TEMPERATURE}" if SUPPORTS_TEMPERATURE
            else f"reasoning_effort={REASONING_EFFORT}")
    print(f"\nAPI usage ({MODEL}, {mode}, script {VERSION}):")
    print(f"  calls:            {USAGE['calls']}")
    print(f"  input tokens:     {USAGE['prompt_tokens']:,}"
          + (f"  (of which cached: {USAGE['cached_tokens']:,})" if USAGE["cached_tokens"] else ""))
    print(f"  output tokens:    {USAGE['completion_tokens']:,}"
          + (f"  (of which reasoning: {USAGE['reasoning_tokens']:,})" if USAGE["reasoning_tokens"] else ""))
    print(f"  estimated cost:   ${cost_in + cost_out:.2f}  "
          f"(in ${cost_in:.2f} / out ${cost_out:.2f})")
    print(f"  core glossary:    {'ON' if USE_CORE_GLOSSARY else 'OFF'}")
    if not PRICE_IS_KNOWN:
        print(f"  WARNING: no price entry for '{MODEL}' — the cost above uses")
        print(f"           gpt-5.6-terra rates and is almost certainly wrong.")
    print(f"  NOTE: cost uses the MODEL_PRICING table at the top of this file —")
    print(f"        verify it against OpenAI's current pricing page.")
    print(f"\n  Translated JSON : {output_path}")
    if update_glossary:
        print(f"  Glossary CSV    : {glossary_path}  ({len(glossary)} terms total, {pending_terms} not approved)")
    else:
        print(f"  Glossary CSV    : {glossary_path}  (read-only, {len(glossary)} terms)")
    if write_qa:
        print(f"  QA Excel        : {qa_path}")


if __name__ == "__main__":
    main()
