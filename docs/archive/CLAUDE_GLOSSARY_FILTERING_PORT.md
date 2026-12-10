# Claude Instructions — Porting the Glossary-Filtering Optimization to Another Translation Script

**Purpose of this file.** A second translation script in this project (for questions /
exercises) still sends the whole glossary on every API call. This file describes the
optimization already implemented and measured in `translate_json.py` v7, so the same
change can be applied there.

This file is **self-contained**. It does not require reading `translate_json.py` or
`CLAUDE_TRANSLATE_JSON_MAINTENANCE.md`. Everything needed to implement the change is
below, including the code.

**Read Section 6 before writing any code.** Several of the pitfalls listed there were
found the hard way and are not obvious from the code alone.

---

## 1. The problem

The naive design loads the glossary once at startup and pastes all of it into every
prompt:

```python
glossary_text = glossary_to_prompt_text(glossary)   # ALL ~320 terms
prompt = f"""...
MANDATORY GLOSSARY — always use these exact Arabic translations:
{glossary_text}

Hebrew text to translate:
{text}"""
```

With ~320 terms this block is roughly **6,500 input tokens per call**, carrying maybe
60 tokens of signal — the handful of terms that actually appear in the text being
translated. Everything else is paid for and ignored.

The cost is multiplied by the number of calls. In the PPTX script that was ~875 calls
for one presentation. The estimated cost of a single 228-paragraph deck was **$12–20**.

**Two things make this worse than it first looks:**

1. It scales with glossary growth. Every term the teacher approves makes every future
   call more expensive, forever. The glossary is meant to grow across the course.
2. It is paid on calls that cannot use it at all — a verification call that only
   compares two texts for meaning does not need terminology at all, but was being
   charged for the full glossary anyway.

---

## 2. The fix, in one sentence

Send each API call **only the glossary terms that actually appear in the text that call
is about**, plus a small fixed core set — and send **no glossary at all** to calls that
do not translate.

Measured on a real 321-term glossary:

| Mode | Terms sent per call | Approx. characters | Saving |
|---|---|---|---|
| Full glossary on every call | 321 | ~13,000 | — |
| Filtered, core set ON | ~42 | ~1,300 | ~90% |
| Filtered, core set OFF | ~5 | ~120 | ~99% |

Measured on a real run of the PPTX script after the change: 875 calls, 494,310 input
tokens, 11,953 output tokens, **$1.36 total** (gpt-4o at $2.50/$10 per 1M).

Note the ratio: input tokens are ~41x output tokens. In a glossary-carrying translation
script, essentially all the money is in the prompt, not in the generated text. That is
why this specific optimization matters more than anything else.

---

## 3. The code to copy

All of it. These are independent of the PPTX data model and can be pasted as-is.

### 3.1 Constants

```python
# Master switch for the always-sent core term set. See Section 4.
USE_CORE_GLOSSARY = True

# Hebrew final letters (sofit) mapped to their regular forms. Needed because
# "מערכים" does NOT contain "מערך" — the final kaf (ך) and regular kaf (כ) are
# different Unicode characters. Both sides are normalized before comparison.
HEBREW_FINALS = str.maketrans("ךםןףץ", "כמנפצ")
```

### 3.2 Normalization

```python
def normalize_he(text: str) -> str:
    """Converts Hebrew final letters to their regular form for matching."""
    return text.translate(HEBREW_FINALS)
```

This is small and easy to skip. **Do not skip it.** Without it, `filter_glossary`
silently fails on the single most common case in Hebrew technical text: a glossary
term appearing in the plural or with a suffix. `מערך` will not be found inside
`מערכים`. The bug is invisible — nothing errors, the term is simply never sent, and
the model translates it however it likes.

### 3.3 The core set

```python
def core_glossary(glossary: list[dict]) -> list[dict]:
    """
    Returns the subset of the live glossary considered "core" — the basic terms
    that are always sent regardless of whether they match the text.

    The core set is defined by the Hebrew terms in DEFAULT_GLOSSARY, but the
    Arabic values are taken from the LIVE glossary, never from DEFAULT_GLOSSARY.
    That matters: the master CSV may hold a reviewed translation that differs
    from the built-in default, and the reviewed one must win.
    """
    core_he = {entry["hebrew"] for entry in DEFAULT_GLOSSARY}
    return [e for e in glossary if e["hebrew"] in core_he]
```

`DEFAULT_GLOSSARY` is the built-in fallback list (42 entries in the PPTX script) used
when no CSV exists. It does double duty here as the definition of "core". If the second
script has its own `DEFAULT_GLOSSARY`, reuse it the same way. If it has none, define an
explicit set of core Hebrew terms instead — but keep the rule that **only the Hebrew
column comes from the constant; the Arabic must come from the live glossary.**

### 3.4 The filter

```python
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
```

Two details that are deliberate: matching is on the **whole multi-word term**, so
compounds still match; and the output preserves the **original glossary order**, so
prompts stay stable across calls and remain diffable.

### 3.5 The Hebrew-only format

```python
def glossary_hebrew_only_text(glossary: list[dict]) -> str:
    """
    Formats the glossary as a bare comma-separated list of Hebrew terms.
    Used where the model only needs to know WHICH terms already exist — never
    how they were translated. Dropping the English and Arabic columns cuts this
    block to roughly a third of the full three-column format.
    """
    return ", ".join(entry["hebrew"] for entry in glossary)
```

Use this for a new-term-detection call, if the second script has one. Such a call asks
"which terms here are not yet covered" — it needs the list of known Hebrew terms and
nothing else.

---

## 4. Why the core set exists

Substring matching cannot catch morphological variants that change the word pattern,
only those that extend it. Glossary `הדפסה` does **not** match text `נדפיס` — same
root, different binyan, no shared substring. Filtering alone would therefore silently
drop terms that are genuinely present in the text.

The core set is the mitigation: the most common domain terms are sent on every call
regardless of matching, so the basics can never be missed. This was verified against
real material, not assumed.

It is also where most of the remaining cost lives. With the core set ON, ~42 terms go
out on every single call — that is the bulk of the input tokens in the measured run
above. `USE_CORE_GLOSSARY = False` cuts cost by roughly another 3–4x, at the price of
losing that safety net.

**Recommendation for the second script: start with `USE_CORE_GLOSSARY = True`.** Get
the quality baseline first. Only try `False` afterwards, on the same input file, so the
comparison is clean.

---

## 5. Where to apply it — classify every API call first

The change is not "filter the glossary". It is "decide, per call, what that call needs".
Before editing, list every API call the second script makes and put each one in one of
three buckets:

| Call type | What it gets | Why |
|---|---|---|
| **Translates Hebrew text** | `filter_glossary(text, glossary)` | Only terms present in that text can matter |
| **Checks / compares / verifies** | **Nothing** | It judges meaning, not terminology. The glossary was already enforced when the text was translated |
| **Detects new terms** | `glossary_hebrew_only_text(glossary)` | It needs to know which terms exist, not their translations |

The middle row is easy to miss and is pure profit — in the PPTX script it removed a
full-glossary block from roughly a quarter of all calls with no quality effect
whatsoever, because that call never used the terminology in the first place.

### 5.1 Choosing the filtering unit

Filter **once per logical unit**, and pass the resulting subset to every call about
that unit.

In the PPTX script the unit is a paragraph. It concatenates the Hebrew of all runs in
the paragraph, filters once on that combined text, and hands the same subset to each
per-run translation call:

```python
text_he = "".join(r["text"] for r in runs)
para_glossary = filter_glossary(text_he, glossary)
# ... then every call about this paragraph receives para_glossary
```

**For a questions script the unit is one question, not one field.** Concatenate all the
translatable Hebrew of the question — stem, options, correct answer, explanation,
hint, whatever the schema holds — filter once on that combined string, then reuse that
subset for every field's translation call.

This matters for correctness, not just speed. If the stem says `מערך` and an option
says only `הוא`, filtering the option in isolation would send it no terms at all, and
the option could be translated with different terminology than the stem it belongs to.
Filtering on the whole question keeps a question internally consistent.

### 5.2 Filter per unit, not once per file

Call `filter_glossary` inside the per-unit function, not once at startup. If the script
discovers and appends new terms mid-run, per-unit filtering picks them up automatically
for everything that follows. A single filter at startup would freeze the glossary at
its opening state.

---

## 6. Pitfalls

**1. Skipping `normalize_he`.** Covered in 3.2. This is the one that silently destroys
the value of the change.

**2. Substring matching has no word boundaries.** `ערך` fires inside `מערכים`, `סוג`
inside `סוגריים`, `תו` inside `תוכנית` and `כתובת`. The consequence is over-inclusion:
irrelevant terms get sent, costing a few tokens. Harmless for cost, but it can inject a
misleading instruction — a `תו` (character) entry firing on `תוכנית` tells the model to
apply an unrelated term. A proper fix is to match at a word start or after a Hebrew
prefix letter (ב, ל, כ, מ, ו, ה, ש); this is not implemented in v7. In the PPTX script
it was handled instead by removing the worst offenders from the glossary.

**3. Very short glossary entries.** Directly follows from pitfall 2 — a 2–3 character
Hebrew entry will fire almost everywhere. If the second script has its own glossary
file, audit it for short entries before trusting the filter.

**4. Taking core Arabic values from the constant.** `core_glossary` must read the
Arabic from the live glossary. Pulling it from `DEFAULT_GLOSSARY` would quietly
override the teacher's reviewed translations with the built-in defaults on every call
— the most damaging possible failure here, because the output would look fine.

**5. Losing cost visibility.** Route every API call through a single wrapper that
accumulates `response.usage`, and print the totals at the end. Without this there is no
way to confirm the optimization worked, or to notice a regression later. The PPTX
script uses:

```python
USAGE = {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0}
# inside the single API wrapper, after a successful response:
USAGE["calls"] += 1
usage = getattr(response, "usage", None)
if usage is not None:
    USAGE["prompt_tokens"]     += getattr(usage, "prompt_tokens", 0) or 0
    USAGE["completion_tokens"] += getattr(usage, "completion_tokens", 0) or 0
```

Price constants are hand-entered per model — verify them against the provider's
current pricing page, and label the printed figure as an estimate.

**6. Changing anything else at the same time.** Do not switch model, prompt wording, or
temperature in the same edit. If quality shifts, it must be attributable. Land the
filtering change alone, measure, then consider anything else.

---

## 7. Verifying the change before running it on real data

There is no test suite. Run this against the second script, adapting names and paths.
It needs no API key and costs nothing.

```python
import importlib.util, sys, types
sys.modules['openai'] = types.SimpleNamespace(OpenAI=object)   # import without the package
spec = importlib.util.spec_from_file_location("t", "the_other_script.py")
t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)

g = t.load_glossary("glossary.csv")
print("terms loaded:", len(g))

# 1. Final-letter normalization — MUST return מערך
print([e["hebrew"] for e in t.filter_glossary("במערכים", g)])

# 2. Multi-word compounds must still match
print([e["hebrew"] for e in t.filter_glossary("ערך ברירת מחדל של המשתנה", g)])

# 3. Size sanity: filtered must be far smaller than the whole glossary
sub = t.filter_glossary("נחשב את סכום האיברים במערך", g)
print(f"{len(sub)} of {len(g)} terms sent")

# 4. Core-off behaviour
t.USE_CORE_GLOSSARY = False
print(len(t.filter_glossary("נחשב את סכום האיברים במערך", g)))
t.USE_CORE_GLOSSARY = True
```

Expected: check 1 contains `מערך`; check 2 contains the compound entry, not just its
first word; check 3 is roughly the size of the core set plus a few; check 4 is a small
single-digit number.

Then run `ast.parse` on the file, and do one real run on the **smallest available input
file** before touching a full one. Compare the printed cost against a pre-change run of
the same file if one exists.

---

## 8. What NOT to copy from the PPTX script

- **Run-level translation and the run/paragraph data model.** Specific to PPTX, where
  formatting can change mid-paragraph. A questions script has its own structure.
- **`is_untranslated_run`, `CODE_FONTS`, the spacing-fix logic, RTL handling.** All
  PPTX-specific.
- **`reject_new_term` and its morphological-variant rule.** Useful only if the second
  script also discovers new terms — and it has a known bug: it compares Hebrew only, so
  unrelated look-alikes are wrongly rejected as duplicates (`מערך`/`מערכת`,
  `מחשב`/`מחשבון`, `מחלק`/`מחלקה`). If ported, require the Arabic to be similar too
  before declaring a variant. Also note `MORPH_MIN_LEN = 4` means the rule never fires
  when the existing term is 3 characters, so `הפלט` is accepted even though `פלט`
  exists — contrary to the comment above that constant.

---

## 9. Shared-file rules

If the second script writes to the **same** `glossary.csv`, these apply to it too:

- Encoding `utf-8-sig` (BOM — Windows Excel needs it). Header line
  `# hebrew,english,arabic,approved`.
- The filename is **never versioned**. It is a live file; a version number would create
  ambiguity about which copy is active. Scripts are versioned, the glossary is not.
- `load_glossary` skips any row starting with `#`. Opening the CSV in Excel can turn an
  entry that looks like a formula into `#NAME?`, which then vanishes from the glossary
  with no error message. When a term "stops working", check this first.
- Rows with only 3 columns are treated as `approved=True` for backward compatibility.
  A save that drops the fourth column therefore silently approves everything.
- Both scripts writing the same file means the last writer wins. Do not run them
  concurrently on the same glossary.
