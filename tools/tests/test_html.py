"""
Smoke test of the HTML tools in Chromium (Playwright). No API calls.

    /home/shaul/createExercises/venv/bin/python /home/shaul/createExercises/tools/tests/test_html.py
    ... test_html.py --root <worktree>     # test the tools of another checkout

Chromium cannot start inside the sandbox, so this exact command (main checkout path)
is listed in sandbox.excludedCommands in .claude/settings.json. --root lets that copy
test the tools of a worktree before they are merged.
Each tool is opened from disk, the 3.3 example files are loaded into it, and the test
checks that the page shows them, that the main button produces its file, and that no
JavaScript error was raised. Needs Playwright with Chromium (see tools/README.md).
Two tools load a library from a CDN (xlsx: cdn.jsdelivr.net, jszip: cdnjs.cloudflare.com);
without network access to it that tool is reported as SKIPPED, not failed.
"""
import json
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
if "--root" in sys.argv:
    ROOT = Path(sys.argv[sys.argv.index("--root") + 1]).resolve()
print(f"tools: {ROOT / 'tools'}")
TOOLS = ROOT / "tools"
EX = ROOT / "units/unit3/3.3/examples"
XML = EX / "useObject_3.3_codeQ_heb.xml"
JSON_HE = EX / "useObject_3.3_02.json"
JSON_AR = EX / "useObject_3.3_02_ar.json"
CDN = ("cdn.jsdelivr.net", "cdnjs.cloudflare.com")

TOPIC_HE = json.loads(JSON_HE.read_text("utf-8"))["questionsHe"][0]["topic"]
results = []


def report(name, ok, note=""):
    results.append((name, ok))
    print(f"{'PASS' if ok is True else 'SKIP' if ok is None else 'FAIL'}  {name}"
          + (f" — {note}" if note else ""))


def open_tool(browser, rel):
    page = browser.new_page(accept_downloads=True)
    errors, cdn_failed = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("requestfailed", lambda r: cdn_failed.append(r.url) if any(h in r.url for h in CDN) else None)
    # fonts are cosmetic: answer them empty so the test needs no network for them
    page.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, body="", content_type="text/css"))
    page.goto((TOOLS / rel).as_uri())
    page.wait_for_load_state("load")
    return page, errors, cdn_failed


def download(page, click):
    with page.expect_download(timeout=10000) as d:
        click()
    path = Path(tempfile.mkdtemp()) / d.value.suggested_filename
    d.value.save_as(path)
    return path


def check(browser, name, rel, run):
    page, errors, cdn_failed = open_tool(browser, rel)
    try:
        note = run(page)
        if cdn_failed:
            report(name, None, f"library not loaded (network): {cdn_failed[0]}")
        elif errors:
            report(name, False, "JavaScript error: " + errors[0])
        else:
            report(name, True, note or "")
    except Exception as e:  # noqa: BLE001
        if cdn_failed:
            report(name, None, f"library not loaded (network): {cdn_failed[0]}")
        else:
            report(name, False, f"{type(e).__name__}: {str(e).splitlines()[0]}"
                   + (f"; JS: {errors[0]}" if errors else ""))
    finally:
        page.close()


def xml_preview(page):
    page.set_input_files("#file-input", str(XML))
    page.wait_for_function("document.body.innerText.includes('UseObject01_Longer')", timeout=5000)


def xml_extractor(page):
    page.set_input_files("#file-input", str(XML))
    page.wait_for_function("document.body.innerText.includes('UseObject13_HighCard.java')", timeout=5000)


def xml_to_html(page):
    page.set_input_files("#file-input", str(XML))
    page.wait_for_selector("#btn-export", state="visible", timeout=5000)
    out = download(page, lambda: page.click("#btn-export"))
    text = out.read_text("utf-8")
    assert "UseObject01_Longer" in text, "exported page lacks the questions"
    return f"exported {out.name}, {len(text):,} chars"


def json_preview(page):
    page.set_input_files("#file-input", str(JSON_HE))
    page.wait_for_function(f"document.body.innerText.includes({json.dumps(TOPIC_HE)})", timeout=5000)


FRAMES = ROOT / "tools/tests/fixtures/frames_he.json"   # several classes, one frame each


def json_preview_frames(page):
    page.set_input_files("#file-input", str(FRAMES))
    page.wait_for_selector(".question-card", timeout=5000)
    cards = page.query_selector_all(".question-card")
    assert len(cards) == 3, f"{len(cards)} cards"
    for k, card in enumerate(cards, 1):
        blocks = card.query_selector_all(".code-block")
        files = [f.inner_text() for f in card.query_selector_all(".code-file")]
        assert len(blocks) == 2, f"question {k}: {len(blocks)} code frames, not 2"
        assert files == ["Dog.java", "DogUser.java"], f"question {k}: file names {files}"
    assert page.query_selector_all(".gap-answer"), "gap answers not shown"
    # gap options: one per line, not wrapped (request of chapter 4.1)
    for row in page.query_selector_all(".gap-row"):
        boxes = [o.bounding_box() for o in row.query_selector_all(".gap-opt")]
        tops = [b["y"] for b in boxes]
        assert tops == sorted(tops) and len(set(tops)) == len(tops), "gap options not one per line"
        assert all(b["height"] < 30 for b in boxes), "a gap option is wrapped"
    return "3 question types, 2 frames each, file names shown, gap options one per line"


def quiz_builder_frames(page):
    page.set_input_files("#fi-html", str(TOOLS / "closed/java_quiz_template.html"))
    page.set_input_files("#fi-he", str(FRAMES))
    page.wait_for_selector("#gen-btn:not([disabled])", timeout=5000)
    out = download(page, lambda: page.click("#gen-btn"))
    quiz = page.context.browser.new_page()
    errs = []
    quiz.on("pageerror", lambda e: errs.append(str(e)))
    quiz.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, body="", content_type="text/css"))
    quiz.goto(out.as_uri())
    quiz.wait_for_load_state("load")
    quiz.click("button.lang-btn >> nth=0")          # start the Hebrew quiz
    seen = []
    for k in range(3):   # questions are shown one at a time
        quiz.wait_for_selector("#app-he .code-file", timeout=5000)   # frames: code-/gap-code-/cloze-block
        seen.append([f.inner_text() for f in quiz.query_selector_all("#app-he .code-file")])
        opt = quiz.query_selector("#app-he .opt")
        if opt:
            opt.click()
        else:
            for sel in quiz.query_selector_all("#app-he select"):
                sel.select_option(index=1)
            quiz.click("#app-he .gap-check-btn")
        if k < 2:
            quiz.click("#app-he .next-btn")
    quiz.close()
    assert not errs, f"built quiz: JavaScript error: {errs[0]}"
    assert all(s == ["Dog.java", "DogUser.java"] for s in seen), f"frames per question: {seen}"
    return "built quiz shows 2 frames in all 3 question types"


def quiz_builder(page):
    page.set_input_files("#fi-html", str(TOOLS / "closed/java_quiz_template.html"))
    page.set_input_files("#fi-he", str(JSON_HE))
    page.set_input_files("#fi-ar", str(JSON_AR))
    page.wait_for_selector("#gen-btn:not([disabled])", timeout=5000)
    out = download(page, lambda: page.click("#gen-btn"))
    # the built quiz must open without errors and show the first question
    quiz = page.context.browser.new_page()
    errs = []
    quiz.on("pageerror", lambda e: errs.append(str(e)))
    quiz.route("**/fonts.googleapis.com/**", lambda r: r.fulfill(status=200, body="", content_type="text/css"))
    quiz.goto(out.as_uri())
    quiz.wait_for_load_state("load")
    assert not errs, f"built quiz: JavaScript error: {errs[0]}"
    assert TOPIC_HE in quiz.content(), "built quiz lacks the first question"
    quiz.close()
    return f"built {out.name}, opened it"


def json_updater(page):
    import openpyxl
    he = json.loads(JSON_HE.read_text("utf-8"))["questionsHe"]
    ar = json.loads(JSON_AR.read_text("utf-8"))["questionsAr"]
    sys.path.insert(0, str(TOOLS / "translate"))
    from translate_questions import save_excel   # noqa: E402  (needs core, read-only)
    tmp = Path(tempfile.mkdtemp())
    xl = tmp / "review.xlsx"
    save_excel(he, ar, str(xl))
    wb = openpyxl.load_workbook(xl)
    wb.active.cell(row=2, column=10, value="CORRECTED-TEXT")
    wb.save(xl)
    page.set_input_files("#fi-json", str(JSON_AR))
    page.set_input_files("#fi-xl", str(xl))
    page.wait_for_selector("#gen-btn:not([disabled])", timeout=5000)
    page.click("#gen-btn")
    out = download(page, lambda: page.click(".dl-btn"))
    assert "CORRECTED-TEXT" in out.read_text("utf-8"), "correction not applied"
    return "correction applied"


with sync_playwright() as p:
    browser = p.chromium.launch()
    check(browser, "xml_preview_tool", "writing/xml_preview_tool.html", xml_preview)
    check(browser, "xml_java_extractor_tool", "writing/xml_java_extractor_tool.html", xml_extractor)
    check(browser, "xml_to_html_tool", "html/xml_to_html_tool.html", xml_to_html)
    check(browser, "quiz_json_preview_tool", "closed/quiz_json_preview_tool.html", json_preview)
    # java_quiz_template.html is filled by quiz_builder_tool; the built quiz is opened there
    check(browser, "quiz_builder_tool + java_quiz_template", "closed/quiz_builder_tool.html", quiz_builder)
    check(browser, "json_updater_from_excel", "translate/json_updater_from_excel.html", json_updater)
    check(browser, "frames: quiz_json_preview_tool", "closed/quiz_json_preview_tool.html", json_preview_frames)
    check(browser, "frames: quiz_builder_tool + template", "closed/quiz_builder_tool.html", quiz_builder_frames)
    browser.close()

failed = sum(ok is False for _, ok in results)
skipped = sum(ok is None for _, ok in results)
print(f"\n{len(results) - failed - skipped} passed, {skipped} skipped, {failed} failed")
sys.exit(1 if failed else 0)
