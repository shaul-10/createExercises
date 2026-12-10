"""
Regression test of the translators against the shared core (translate-he-ar).
Run it after every update of core.py or glossary.csv. No API calls, no cost.

    venv/bin/python tools/tests/test_translate.py            # check
    venv/bin/python tools/tests/test_translate.py --update   # accept the current state

What it checks
1. core: the names the translators use exist, and the version is printed.
2. Glossary filtering: for every Hebrew question in units/ (writing XML: one CDATA
   block; closed JSON: one question), the terms sent equal the saved list.
3. Prompts: translate_xml and translate_questions are run on the 3.3 examples with a
   fake client (tools/tests/fake_openai.py). Every request (messages and parameters)
   must equal the saved one.
4. Behaviour: the fake run writes an XML that parses and passes
   verify_translate_xml_results.py, a JSON with the same structure, and the Excel file.
   --dry-run never creates a client.

2 and 3 compare with tools/tests/translate_golden.json. A difference is printed term by
term or line by line. If it is expected (a new core version, a glossary change),
review it and run with --update, then commit the new golden file with a note.
"""
import contextlib
import difflib
import io
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "tests"), str(ROOT / "tools" / "translate")]
import core_link                      # noqa: E402
from core_link import core            # noqa: E402
import translate_xml                  # noqa: E402
import translate_questions as tq      # noqa: E402
from fake_openai import FakeClient    # noqa: E402

GOLDEN = ROOT / "tools" / "tests" / "translate_golden.json"
XML_EXAMPLE = ROOT / "units/unit3/3.3/examples/useObject_3.3_codeQ_heb.xml"
JSON_EXAMPLE = ROOT / "units/unit3/3.3/examples/useObject_3.3_02.json"

failures = []

# The model parameters are compared only with core's defaults: TRANSLATE_MODEL or
# TRANSLATE_REASONING_EFFORT in the environment change them on purpose.
DEFAULT_PARAMS = not (os.environ.get("TRANSLATE_MODEL") or os.environ.get("TRANSLATE_REASONING_EFFORT"))


def fail(msg):
    failures.append(msg)
    print("FAIL:", msg)


# ── 1. core API ─────────────────────────────────────────────────────────────
USED = ["CORE_VERSION", "MODEL", "API_KEY", "USAGE", "SUPPORTS_TEMPERATURE", "REASONING_EFFORT",
        "PRICE_IS_KNOWN", "load_glossary", "filter_glossary", "call_llm_with_retry",
        "preflight_check", "estimate_cost", "parse_model_json", "has_hebrew_letters",
        "has_leftover_hebrew", "normalize_arabic_punctuation"]
missing = [n for n in USED if not hasattr(core, n)]
if missing:
    fail(f"core {getattr(core, 'CORE_VERSION', '?')} lacks: {', '.join(missing)}")
print(f"core {core.CORE_VERSION} from {core_link.CORE_DIR}, model {core.MODEL}"
      f"{'' if DEFAULT_PARAMS else ' (set in the environment: parameters not compared)'}")

glossary = core.load_glossary(core_link.GLOSSARY_PATH)


# ── 2. filtering on all Hebrew material in units/ ───────────────────────────
def hebrew_units():
    """(id, text) for every question in units/: XML CDATA blocks and JSON questions."""
    for p in sorted(ROOT.glob("units/**/*_heb.xml")):
        for k, (_, _, content) in enumerate(translate_xml.extract_cdata_blocks(p.read_text("utf-8")), 1):
            _, _, texts, _ = translate_xml.question_plan(content, [])
            if texts:
                yield f"{p.relative_to(ROOT)}#{k}", " ".join(texts)
    for p in sorted(ROOT.glob("units/**/*.json")):
        if p.stem.endswith("_ar"):
            continue
        try:
            qs = tq.load_questions(p)
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        for k, q in enumerate(qs if isinstance(qs, list) else [], 1):
            if isinstance(q, dict):
                yield f"{p.relative_to(ROOT)}#{k}", tq.collect_text(q)


filtering = {uid: [e["hebrew"] for e in core_link.filter_terms(text, glossary)]
             for uid, text in hebrew_units()}


# ── 3. prompts, with a fake client ──────────────────────────────────────────
def requests_of(client):
    return [{k: v for k, v in r.items() if k == "messages" or DEFAULT_PARAMS}
            for r in client.requests]


tmp = Path(tempfile.mkdtemp(prefix="test_translate_"))
xml_in = tmp / XML_EXAMPLE.name
xml_in.write_text(XML_EXAMPLE.read_text("utf-8"), "utf-8")
xml_out = Path(translate_xml.build_output_path(str(xml_in), "ar"))
cx = FakeClient()
stats = {"segments": 0, "calls": 0, "glossary_terms": 0, "warnings": 0, "est_in": 0, "est_out": 0}
with contextlib.redirect_stdout(io.StringIO()):
    translate_xml.translate_xml_file(str(xml_in), str(xml_out), cx, "ar", glossary, stats=stats)

json_in = tmp / JSON_EXAMPLE.name
json_in.write_text(JSON_EXAMPLE.read_text("utf-8"), "utf-8")
cq = FakeClient()
he_qs = tq.load_questions(json_in)
ar_qs = [tq.translate_one(cq, q, glossary)[0] for q in he_qs]
json_out, excel_out = tq.write_outputs(json_in, he_qs, ar_qs, glossary)

current = {"core_version": core.CORE_VERSION, "filtering": filtering,
           "xml_requests": requests_of(cx), "questions_requests": requests_of(cq)}

# ── 4. behaviour ────────────────────────────────────────────────────────────
ET.parse(xml_out)
if stats["warnings"]:
    fail(f"translate_xml: {stats['warnings']} warning(s) with the fake client")
r = subprocess.run([sys.executable, str(ROOT / "tools/translate/verify_translate_xml_results.py"),
                    "-q", str(xml_in), str(xml_out)], capture_output=True, text=True)
if r.returncode:
    fail("verify_translate_xml_results on the fake translation:\n" + r.stdout[-1500:] + r.stderr[-500:])
ar_json = json.loads(json_out.read_text("utf-8"))["questionsAr"]
if len(ar_json) != len(he_qs) or any(set(a) != set(h) for a, h in zip(ar_json, he_qs)):
    fail("translate_questions: Arabic JSON structure differs from the Hebrew")
if any(core.has_leftover_hebrew(tq.collect_text(q)) for q in ar_json):
    fail("translate_questions: Hebrew left in the fake translation")
if not excel_out.exists():
    fail("translate_questions: no Excel file")
for script, extra in (("translate_xml.py", ["--input", str(xml_in)]),
                      ("translate_questions.py", [str(json_in)])):
    env = dict(os.environ, OPENAI_API_KEY="")
    r = subprocess.run([sys.executable, str(ROOT / "tools/translate" / script), "--dry-run"] + extra,
                       capture_output=True, text=True, env=env)
    if r.returncode or "Dry run" not in r.stdout:
        fail(f"{script} --dry-run failed:\n{r.stdout[-800:]}{r.stderr[-800:]}")

# ── compare with the golden file ────────────────────────────────────────────
if "--update" in sys.argv:
    GOLDEN.write_text(json.dumps(current, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"golden file written: {GOLDEN.relative_to(ROOT)}  "
          f"({len(filtering)} questions, {len(current['xml_requests'])} + "
          f"{len(current['questions_requests'])} requests)")
    sys.exit(1 if failures else 0)

if not GOLDEN.exists():
    sys.exit("no golden file — run once with --update")
golden = json.loads(GOLDEN.read_text("utf-8"))
if golden["core_version"] != core.CORE_VERSION:
    print(f"note: golden file made with core {golden['core_version']}, now {core.CORE_VERSION}")

for uid in sorted(set(golden["filtering"]) | set(filtering)):
    old, new = golden["filtering"].get(uid), filtering.get(uid)
    if old != new:
        if old is None or new is None:
            fail(f"filtering: {uid} {'new' if old is None else 'gone'}")
        else:
            fail(f"filtering {uid}: +{sorted(set(new) - set(old))} -{sorted(set(old) - set(new))}"
                 + ("" if set(old) != set(new) else " (order)"))

for key in ("xml_requests", "questions_requests"):
    old, new = golden[key], current[key]
    if not DEFAULT_PARAMS:
        old = [{"messages": r["messages"]} for r in old]
    if len(old) != len(new):
        fail(f"{key}: {len(old)} requests saved, {len(new)} now")
    for n, (a, b) in enumerate(zip(old, new), 1):
        if a == b:
            continue
        sa = json.dumps(a, ensure_ascii=False, indent=1).splitlines()
        sb = json.dumps(b, ensure_ascii=False, indent=1).splitlines()
        diff = "\n".join(list(difflib.unified_diff(sa, sb, "saved", "now", lineterm="", n=1))[:40])
        fail(f"{key} #{n} differs:\n{diff}")

print(f"{len(filtering)} questions filtered, "
      f"{len(current['xml_requests'])} + {len(current['questions_requests'])} requests compared")
print("ALL TRANSLATION CHECKS PASSED" if not failures else f"{len(failures)} FAILURE(S)")
sys.exit(1 if failures else 0)
