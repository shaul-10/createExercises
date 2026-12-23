"""
ar_checks.py
------------
What the translation of the writing questions (translate_codeQ.py) and the Arabic page
(build.py) share, without the translation core: the Hebrew text sent for a question, its
fingerprint, code markers, and the checks of a translation.

A question in exercises_ar.json (by class name):
    {"hash": "...", "title": "...", "represents": "<the full sentence>", "desc": "...",
     "reqs": ["...", ...]}
"""
import hashlib
import json
import re

HEB_LETTER = re.compile("[\u05d0-\u05ea]")
INVISIBLE = re.compile("[\u200e\u200f\u202a-\u202e\u2066-\u2069]")
CODE = re.compile(r"<code\b[^>]*>.*?</code>", re.S)
MARK = re.compile(r"⟦C(\d+)⟧")
NUMBER = re.compile(r"\d+(?:\.\d+)?")
OPERATOR = (r"(?:==|!=|&lt;=|&gt;=|<=|>=|&amp;&amp;|&&|\|\||%|\*|/|=|&lt;|&gt;|<(?![A-Za-z/])|>|!(?!=)|"
            r"\+(?!\d)|-(?!\d))")
FIELDS = ("title", "represents", "desc", "reqs")


def hyphen_op(letters):
    """A letter of these, a hyphen attached to it, and right after it an operator (any HTML
    tags between are skipped): ו-%, ב-<code>==</code>, و-<code>%</code>."""
    return re.compile(rf"[{letters}]-(?:<[A-Za-z][^>]*>\s*)*" + OPERATOR)


HYPHEN_OP_HE = hyphen_op("\u05d0-\u05ea")
HYPHEN_OP_AR = hyphen_op("\u0620-\u064a")


def represents_he(e, cls):
    """The full first sentence, as on the Hebrew page (the word changes with its place)."""
    return f'המחלקה <code dir="ltr">{cls}</code> מייצגת {e["represents_he"].strip()}.'


def hebrew(e, cls):
    """The Hebrew fields of a question, as they are translated."""
    return {"title": e["title_he"].strip(), "represents": represents_he(e, cls),
            "desc": e["desc_he"].strip(), "reqs": [r.strip() for r in e["reqs_he"]]}


def english(e, cls):
    return {"title": e["title_en"].strip(), "represents": f"The class {cls} represents {e['represents_en'].strip()}.",
            "desc": e["desc_en"].strip(), "reqs": [" ".join(r.split()) for r in e["reqs_en"]]}


def he_hash(e, cls):
    """A fingerprint of the Hebrew of a question: a change means a new translation."""
    return hashlib.sha1(json.dumps(hebrew(e, cls), ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def strings(fields):
    """(name, text) of every string of a question: title, represents, desc, reqs 1..n."""
    out = [(k, fields.get(k, "")) for k in ("title", "represents", "desc")]
    return out + [(f"reqs {n}", r) for n, r in enumerate(fields.get("reqs", []), 1)]


def mask_code(fields):
    """The fields with every <code>...</code> as a numbered mark ⟦C1⟧, and the marks.
    The code never goes through the model."""
    codes = {}

    def mark(m):
        codes[f"⟦C{len(codes) + 1}⟧"] = m.group()
        return f"⟦C{len(codes)}⟧"

    masked = {k: CODE.sub(mark, v) if isinstance(v, str) else [CODE.sub(mark, x) for x in v]
              for k, v in fields.items()}
    return masked, codes


def unmask(fields, codes):
    def put(s):
        return MARK.sub(lambda m: codes.get(m.group(), m.group()), s)
    return {k: put(v) if isinstance(v, str) else [put(x) for x in v] for k, v in fields.items()}


def _outside_code(s):
    return re.sub(r"<[^>]+>", " ", CODE.sub(" ", MARK.sub(" ", s)))


def check(he, ar, tag):
    """Errors of a translation (he: hebrew(), ar: the entry of exercises_ar.json).
    Each error names the question and the field."""
    errs = []
    missing = [k for k in FIELDS if k not in ar]
    if missing:
        return [f"{tag}: missing fields {', '.join(missing)}"]
    if not isinstance(ar["reqs"], list) or len(ar["reqs"]) != len(he["reqs"]):
        return [f"{tag}: {len(ar['reqs']) if isinstance(ar['reqs'], list) else '?'} requirements, "
                f"the Hebrew has {len(he['reqs'])}"]
    for (name, h), (_, a) in zip(strings(he), strings(ar)):
        where = f"{tag} {name}"
        if not isinstance(a, str):
            errs.append(f"{where}: not a string")
            continue
        if HEB_LETTER.search(a):
            errs.append(f"{where}: Hebrew letters left")
        if MARK.search(a):
            errs.append(f"{where}: a code mark was not put back ({MARK.search(a).group()})")
        hc, ac = CODE.findall(h), CODE.findall(a)
        if sorted(hc) != sorted(ac):
            lost = [c for c in hc if hc.count(c) > ac.count(c)]
            extra = [c for c in ac if ac.count(c) > hc.count(c)]
            errs.append(f"{where}: the code differs from the Hebrew"
                        + (f" - missing {sorted(set(lost))}" if lost else "")
                        + (f" - extra/doubled {sorted(set(extra))}" if extra else ""))
        if len(re.findall(r"<strong\b", h)) != len(re.findall(r"<strong\b", a)):
            errs.append(f"{where}: a different number of <strong>")
        if sorted(NUMBER.findall(_outside_code(h))) != sorted(NUMBER.findall(_outside_code(a))):
            errs.append(f"{where}: numbers outside the code differ: {NUMBER.findall(_outside_code(h))} / "
                        f"{NUMBER.findall(_outside_code(a))}")
        latin = re.findall(r"[A-Za-z][A-Za-z0-9_.()]*", _outside_code(a))
        if latin:
            errs.append(f"{where}: Latin text outside <code>: {latin}")
        if INVISIBLE.search(a):
            errs.append(f"{where}: invisible direction marks")
        m = HYPHEN_OP_AR.search(a)
        if m:
            errs.append(f"{where}: a hyphen attached to an operator ({re.sub(r'<[^>]+>', '', m.group())!r})")
        if "؟" in a:
            errs.append(f"{where}: the Arabic question mark ؟ (use ?)")
    return errs
