"""
core.py
=======
Shared base of the Hebrew -> Arabic translators (course 11203).

Used by pptx_pipeline/pptx_translate.py and by the docx_pipeline scripts
(docx_translate, docx_make_glossary, docx_learn_corrections). Everything here
is format-independent: model selection and API parameters, retry, token and
cost tracking, the glossary (load / save / filter / new-term gate), Hebrew and
Arabic detection, and Arabic punctuation normalisation.

Anything that knows about slides, shapes, runs or Word blocks belongs in the
pipeline folders, not here.

CHANGELOG:
    v1  Split out of translate_json.py v10 (now pptx_pipeline/pptx_translate.py
        v11). The code was moved unchanged; only this header is new.
"""

import csv
import os
import time
from pathlib import Path

CORE_VERSION = "v1"

# ─── Configuration ────────────────────────────────────────────────────────────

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
