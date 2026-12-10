"""
core_link.py
------------
The link between the exercise translators (translate_xml.py, translate_questions.py,
translate_all.py) and the shared translation core of the translate-he-ar project.

core.py and glossary.csv live in that project and are READ-ONLY from here: a change
there is requested through the user, never edited from this repo. The folder is
/home/shaul/translate-he-ar by default; override with TRANSLATE_CORE_DIR.

From core the translators take: the model (TRANSLATE_MODEL, default in core),
temperature / reasoning_effort, retry on rate limits, token usage and cost,
loading and filtering the glossary. They keep their own prompts and their own way
of splitting the text.

This module adds what is specific to the exercises:
    EXERCISE_CORE_TERMS  the base set of terms always sent with every call
                         (from translate_xml_04; the Arabic comes from the glossary)
    filter_terms()       core.filter_glossary with that base set
    make_client()        API key from the environment only, lazy openai import,
                         preflight check
    estimate_tokens()    rough token count, for the cost estimate before a run
    print_cost()         tokens and cost after a run
"""

import math
import os
import sys
from pathlib import Path

CORE_DIR = Path(os.environ.get("TRANSLATE_CORE_DIR", "/home/shaul/translate-he-ar"))
GLOSSARY_PATH = CORE_DIR / "glossary.csv"

if not (CORE_DIR / "core.py").is_file():
    sys.exit(f"Error: core.py not found in {CORE_DIR} (set TRANSLATE_CORE_DIR)")
sys.path.insert(0, str(CORE_DIR))
import core  # noqa: E402  (path set above)

# The base set of the exercises: sent with every call, whether or not the term is
# found in the text. Hebrew only; a term missing from glossary.csv is not sent.
EXERCISE_CORE_TERMS = (
    "תוכנית ראשית", "מחלקה", "שיטה סטטית", "שיטה", "משתנה", "טיפוס",
    "מספר שלם", "מספר ממשי", "מספר", "ערך", "השמה", "אופרטור",
    "קלט", "פלט", "קליטה", "הדפסה", "המרה", "תנאי", "ביטוי בוליאני",
    "לולאה", "מחרוזת", "תו", "פסוקית", "משתמש", "שאלה",
)


def load_glossary(path=None):
    """All rows of the glossary (core.load_glossary). Missing file: exit with a message."""
    p = Path(path) if path else GLOSSARY_PATH
    try:
        glossary = core.load_glossary(p)
    except FileNotFoundError as e:
        sys.exit(f"Error: {e}")
    approved = sum(1 for e in glossary if e["approved"])
    print(f"Glossary: {p}  ({approved} approved of {len(glossary)} terms)")
    return glossary


def filter_terms(text, glossary, approved_only=True, with_core=True):
    """The terms to send for this text: matched terms + the exercises' base set."""
    return core.filter_glossary(text, glossary, approved_only=approved_only,
                                core_terms=EXERCISE_CORE_TERMS if with_core else ())


def run_header():
    """One line printed at the start of every run."""
    mode = (f"temperature" if core.SUPPORTS_TEMPERATURE
            else f"reasoning_effort={core.REASONING_EFFORT}")
    print(f"core {core.CORE_VERSION} · model {core.MODEL} ({mode})"
          f"{'' if core.PRICE_IS_KNOWN else ' · price unknown, cost uses Terra rates'}")


def make_client():
    """OpenAI client with the key from OPENAI_API_KEY only, after a preflight call."""
    if not core.API_KEY:
        sys.exit("Error: OPENAI_API_KEY is not set.  Run: export OPENAI_API_KEY='sk-...'")
    try:
        from openai import OpenAI
    except ImportError:
        sys.exit("Error: the 'openai' package is not installed (pip install openai). "
                 "--help and --dry-run work without it.")
    client = OpenAI(api_key=core.API_KEY)
    if not core.preflight_check(client):
        sys.exit(1)
    return client


def estimate_tokens(text):
    """Rough token count for Hebrew / Arabic / code text: about 3 characters per token."""
    return math.ceil(len(text) / 3)


def print_estimate(prompt_tokens, completion_tokens):
    """Cost estimate before a run (dry-run), at the current model's prices."""
    cost_in, cost_out = core.estimate_cost(
        {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens})
    print(f"Estimate: ~{prompt_tokens:,} tokens in, ~{completion_tokens:,} out, "
          f"~${cost_in + cost_out:.2f} with {core.MODEL}")
    note = "rough (±50%)"
    if not core.SUPPORTS_TEMPERATURE:
        note += "; reasoning tokens not included, they bill at the output rate"
    print(f"          {note}")


def print_cost():
    """Real tokens and cost after a run (core.USAGE)."""
    u = core.USAGE
    cost_in, cost_out = core.estimate_cost()
    print(f"API calls: {u['calls']}   tokens: {u['prompt_tokens']:,} in "
          f"({u['cached_tokens']:,} cached) / {u['completion_tokens']:,} out "
          f"({u['reasoning_tokens']:,} reasoning)")
    print(f"Estimated cost: ${cost_in + cost_out:.2f}  ({core.MODEL}"
          f"{'' if core.PRICE_IS_KNOWN else ', price unknown — Terra rates used'})")
