"""
ar_checks.py
------------
What the translation of the writing questions (translate_codeQ.py) and the Arabic page
(build.py) share, without the translation core: the Hebrew text sent for a question, its
fingerprint, code markers, and the checks of a translation.

A question in exercises_ar.json (by class name):
    {"hash": "...", "title": "...", "represents": "<the full sentence>", "desc": "...",
     "reqs": ["...", ...]}
A question with tester (4.12) has also, when its Hebrew has them:
    "table": {"head": ["...", ...], "rows": [["...", ...], ...]}, "topics": ["...", ...]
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
# a term with no Hebrew word in the course, written in the sentence as it is (approved, 4.12);
# the same in Arabic
LATIN_TERMS = {"aliasing"}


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
    out = {"title": e["title_he"].strip(), "represents": represents_he(e, cls),
           "desc": e["desc_he"].strip(), "reqs": [r.strip() for r in e["reqs_he"]]}
    if e.get("tester"):               # only here: the fingerprint of any other question stays as it was
        if e.get("table"):
            out["table"] = {"head": [c.strip() for c in e["table"]["head"]],
                            "rows": [[c.strip() for c in row] for row in e["table"]["rows"]]}
        if e.get("topics_he"):
            out["topics"] = [t.strip() for t in e["topics_he"]]
    return out


def english(e, cls):
    return {"title": e["title_en"].strip(), "represents": f"The class {cls} represents {e['represents_en'].strip()}.",
            "desc": e["desc_en"].strip(), "reqs": [" ".join(r.split()) for r in e["reqs_en"]]}


def he_hash(e, cls):
    """A fingerprint of the Hebrew of a question: a change means a new translation."""
    return hashlib.sha1(json.dumps(hebrew(e, cls), ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def map_strings(fields, change):
    """The fields with change(name, text) in place of every string. The names: title, represents,
    desc, reqs 1..n, table head 1..n, table row 3 column 1 (without the column #), topics 1..n."""
    out = {k: change(k, fields.get(k, "")) for k in ("title", "represents", "desc")}
    out["reqs"] = [change(f"reqs {n}", r) for n, r in enumerate(fields.get("reqs", []), 1)]
    if "table" in fields:
        t = fields["table"]
        out["table"] = {"head": [change(f"table head {n}", c) for n, c in enumerate(t["head"], 1)],
                        "rows": [[change(f"table row {k} column {n}", c) for n, c in enumerate(row, 1)]
                                 for k, row in enumerate(t["rows"], 1)]}
    if "topics" in fields:
        out["topics"] = [change(f"topics {n}", t) for n, t in enumerate(fields["topics"], 1)]
    return out


def strings(fields):
    """(name, text) of every string of a question, in the names of map_strings."""
    out = []
    map_strings(fields, lambda name, text: out.append((name, text)))
    return out


def fixed_cell(name, text):
    """A cell of the table with no Hebrew outside its code (code, a number, empty): it is not sent, and
    it is the same in Arabic."""
    return name.startswith("table ") and not HEB_LETTER.search(_outside_code(text))


def to_send(fields):
    """What the model gets: the fields, with the table as {"row 3 column 1": text} - only the cells
    that have Hebrew."""
    out = {k: v for k, v in fields.items() if k != "table"}
    if "table" in fields:
        out["table"] = {n[len("table "):]: t for n, t in strings(fields)
                        if n.startswith("table ") and not fixed_cell(n, t)}
    return out


def from_answer(he, ar):
    """The fields of the translation from the answer in the form of to_send."""
    out = {k: ar[k] for k in he if k != "table"}
    if "table" in he:
        cells = ar["table"]
        out["table"] = map_strings(he, lambda n, t: t if not n.startswith("table ") or fixed_cell(n, t)
                                   else cells[n[len("table "):]])["table"]
    return out


def walk(v, change):
    """change on every string inside lists and dicts."""
    if isinstance(v, str):
        return change(v)
    if isinstance(v, list):
        return [walk(x, change) for x in v]
    if isinstance(v, dict):
        return {k: walk(x, change) for k, x in v.items()}
    return v


def mask_code(fields):
    """The fields with every <code>...</code> as a numbered mark ⟦C1⟧, and the marks.
    The code never goes through the model."""
    codes = {}

    def mark(m):
        codes[f"⟦C{len(codes) + 1}⟧"] = m.group()
        return f"⟦C{len(codes)}⟧"

    return walk(fields, lambda s: CODE.sub(mark, s)), codes


def unmask(fields, codes):
    return walk(fields, lambda s: MARK.sub(lambda m: codes.get(m.group(), m.group()), s))


def _outside_code(s):
    return re.sub(r"<[^>]+>", " ", CODE.sub(" ", MARK.sub(" ", s)))


def shape_errors(he, ar, tag):
    """The Arabic has the fields of the Hebrew, with the same number of items in each."""
    missing = [k for k in he if k not in ar]
    if missing:
        return [f"{tag}: missing fields {', '.join(missing)}"]
    errs = []
    for k, what in (("reqs", "requirements"), ("topics", "topics")):
        if k in he and (not isinstance(ar[k], list) or len(ar[k]) != len(he[k])):
            errs.append(f"{tag}: {len(ar[k]) if isinstance(ar[k], list) else '?'} {what}, the Hebrew has {len(he[k])}")
    if "table" in he:
        h, a = he["table"], ar["table"]
        if not isinstance(a, dict) or not all(isinstance(a.get(k), list) for k in ("head", "rows")):
            errs.append(f"{tag} table: needs head and rows")
        elif len(a["rows"]) != len(h["rows"]):
            errs.append(f"{tag} table: {len(a['rows'])} rows, the Hebrew has {len(h['rows'])}")
        else:
            for k, (x, y) in enumerate(zip([h["head"]] + h["rows"], [a["head"]] + a["rows"])):
                if not isinstance(y, list) or len(x) != len(y):
                    errs.append(f"{tag} table {f'row {k}' if k else 'head'}: "
                                f"{len(y) if isinstance(y, list) else '?'} cells, the Hebrew has {len(x)}")
    return errs


def check(he, ar, tag):
    """Errors of a translation (he: hebrew(), ar: the entry of exercises_ar.json).
    Each error names the question and the field."""
    errs = shape_errors(he, ar, tag)
    if errs:
        return errs
    for (name, h), (_, a) in zip(strings(he), strings(ar)):
        where = f"{tag} {name}"
        if not isinstance(a, str):
            errs.append(f"{where}: not a string")
            continue
        if fixed_cell(name, h):
            if a != h:
                errs.append(f"{where}: {a!r} - a cell with only code or a number stays as in the Hebrew, {h!r}")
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
        latin = [w for w in latin if w.rstrip(".") not in LATIN_TERMS]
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
