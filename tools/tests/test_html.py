"""
Smoke test of the HTML tools in Chromium (Playwright). No API calls.

    /home/shaul/createExercises/venv/bin/python /home/shaul/createExercises/tools/tests/test_html.py
    ... test_html.py --root <worktree>     # test the tools of another checkout
    ... test_html.py --quiz units/unit4     # also check every quiz page built by build_quiz.py
    ... test_html.py --writing units/unit4  # also check every writing page (tools/writing4)

--quiz <folder>: every X.html below the folder that has X.json and X_ar.json is opened;
it must raise no JavaScript error, hold the questions of both files unchanged, show every
question in Hebrew and in Arabic, and show a question of several classes in frames.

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
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
if "--root" in sys.argv:
    ROOT = Path(sys.argv[sys.argv.index("--root") + 1]).resolve()
QUIZ_DIR = Path(sys.argv[sys.argv.index("--quiz") + 1]).resolve() if "--quiz" in sys.argv else None
WRITING_DIR = Path(sys.argv[sys.argv.index("--writing") + 1]).resolve() if "--writing" in sys.argv else None
print(f"tools: {ROOT / 'tools'}")
TOOLS = ROOT / "tools"
EX = ROOT / "units/unit3/3.3/examples"
XML = EX / "useObject_3.3_codeQ_heb.xml"
JSON_HE = EX / "useObject_3.3_02.json"
JSON_AR = EX / "useObject_3.3_02_ar.json"
CDN = ("cdn.jsdelivr.net", "cdnjs.cloudflare.com")

TOPIC_HE = json.loads(JSON_HE.read_text("utf-8"))["questionsHe"][0]["topic"]
results = []
LOAD_SKIP = {"page_template.html"}   # tools/writing4: a template with placeholders, not a page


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


# ── built quiz pages (build_quiz.py) ──
sys.path.insert(0, str(TOOLS / "closed"))
import build_quiz  # noqa: E402

FRAMES_AR = ROOT / "tools/tests/fixtures/frames_ar.json"


def frames_of(q):
    """Number of code frames a question should show (1 when no code)."""
    if isinstance(q.get("code"), list):
        return len(q["code"])
    if isinstance(q.get("codeLines"), list):
        return q["codeLines"].count("---") + 1
    return 1


def walk_quiz(page, lang, questions):
    """Go over every question of one language; returns the file names shown per question."""
    page.click(f"button.lang-btn >> nth={0 if lang == 'he' else 1}")
    shown = []
    for k in range(len(questions)):
        page.wait_for_selector(f"#exp-{lang}", state="attached", timeout=5000)
        shown.append([f.inner_text() for f in page.query_selector_all(f"#app-{lang} .code-file")])
        opt = page.query_selector(f"#app-{lang} .opt")
        if opt:
            opt.click()
        else:
            for sel in page.query_selector_all(f"#app-{lang} select"):
                sel.select_option(index=1)
            page.click(f"#app-{lang} .gap-check-btn")
        if k < len(questions) - 1:
            page.click(f"#nxt-{lang}")
    return shown


def built_quiz(he_path, ar_path):
    """A check of one built page: data intact, all questions in both languages, frames."""
    he = build_quiz.questions_of(json.loads(Path(he_path).read_text("utf-8")), "questionsHe")
    ar = build_quiz.questions_of(json.loads(Path(ar_path).read_text("utf-8")), "questionsAr")

    def run(page):
        for lang, qs in (("He", he), ("Ar", ar)):
            data = page.evaluate(f"questions{lang}")
            assert data == build_quiz.normalize(qs), f"questions{lang} in the page differ from the JSON"
        for lang, qs in (("he", he), ("ar", ar)):
            page.reload()
            page.wait_for_load_state("load")
            shown = walk_quiz(page, lang, qs)
            for k, (q, files) in enumerate(zip(qs, shown), 1):
                want = frames_of(q)
                assert len(files) == (want if want > 1 else 0), \
                    f"{lang} question {k}: {len(files)} file names, {want} frames expected"
        multi = sum(frames_of(q) > 1 for q in he)
        return f"{len(he)} + {len(ar)} questions" + (f", {multi} with frames in both languages" if multi else "")
    return run


def build_fixture():
    """Build the frames fixture pair with build_quiz.py in a temporary chapter folder."""
    d = Path(tempfile.mkdtemp()) / "9.1"
    d.mkdir()
    (d / "frames_9.1_02.json").write_text(FRAMES.read_text("utf-8"), "utf-8")
    (d / "frames_9.1_02_ar.json").write_text(FRAMES_AR.read_text("utf-8"), "utf-8")
    r = subprocess.run([sys.executable, str(TOOLS / "closed/build_quiz.py"), str(d)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return d / "frames_9.1_02.html", d / "frames_9.1_02.json", d / "frames_9.1_02_ar.json"


def builder_equals_build_quiz(page):
    """quiz_builder_tool.html and build_quiz.render() give the same page for the same values."""
    template = (TOOLS / "closed/java_quiz_template.html").read_text("utf-8")
    page.set_input_files("#fi-html", str(TOOLS / "closed/java_quiz_template.html"))
    page.set_input_files("#fi-he", str(FRAMES))
    page.set_input_files("#fi-ar", str(FRAMES_AR))
    vals = {"title-he": "Practice unit 9.1", "title-ar": "", "sub-he": "3 שאלות עם הסברים מפורטים",
            "sub-ar": "٣ أسئلة مع شرح مفصّل", "icon": "💻"}
    for k, v in vals.items():
        page.fill(f"#{k}", v)
    page.click("#lo2")
    page.wait_for_selector("#gen-btn:not([disabled])", timeout=5000)
    got = download(page, lambda: page.click("#gen-btn")).read_text("utf-8")
    he = build_quiz.normalize(json.loads(FRAMES.read_text("utf-8"))["questionsHe"])
    ar = build_quiz.normalize(json.loads(FRAMES_AR.read_text("utf-8"))["questionsAr"])
    want = build_quiz.render(template, he, ar, "02", vals["title-he"], vals["title-ar"], vals["title-ar"],
                             vals["sub-he"], vals["sub-ar"], vals["icon"])
    if got != want:
        i = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
        raise AssertionError(f"pages differ at char {i}: builder {got[i-40:i+40]!r} / build_quiz {want[i-40:i+40]!r}")
    return f"identical pages ({len(got):,} chars), including $& and </script> in a question"


# ── writing pages of unit 4 (tools/writing4/build.py) ──

def writing_page(html_path):
    """A page built by tools/writing4/build.py: no JS error, one card per question, every
    download link gives exactly the skeleton file next to it (build/skeletons/)."""
    skel_dir = Path(html_path).parent / "skeletons"

    def run(page):
        cards = page.query_selector_all(".question-card")
        links = page.query_selector_all(".download-p a[download], .self-check a[download]")   # self-check: 4.12
        want = sorted(p.name for p in skel_dir.iterdir())
        assert len(cards) * 2 <= len(links), f"{len(cards)} cards, {len(links)} links"
        got = []
        for a in links:
            # the content of every link through fetch (Chromium throttles many downloads in a
            # row: a click download of each of 14+ links timed out at random links)
            name = a.get_attribute("download")
            data = bytes(page.evaluate("async h => Array.from(new Uint8Array("
                                       "await (await fetch(h)).arrayBuffer()))", a.get_attribute("href")))
            assert data == (skel_dir / name).read_bytes(), f"{name}: link content differs from the skeleton"
            got.append(name)
        assert sorted(set(got)) == want, f"links {sorted(set(got))} / skeletons {want}"   # DocCheck.java: in every JavaDoc card
        for a in {links[0], links[-1]}:     # a real click download: the first and the last link
            name = a.get_attribute("download")
            path = download(page, lambda: a.click())
            assert path.read_bytes() == (skel_dir / name).read_bytes(), f"{name}: download differs from the skeleton"
        shown = page.query_selector_all("details.code-details")
        zips = [n for n in got if n.endswith(".zip")]     # the class with the bug: its code is not shown
        assert len(shown) == len(links) - len(zips), f"{len(shown)} code sections, {len(links)} files, {len(zips)} zip"
        note = f", {len(zips)} zip" if zips else ""
        for name in zips:
            cls = name[:-len("_bug.zip")]
            with zipfile.ZipFile(skel_dir / name) as z:
                files = {n: z.read(n) for n in z.namelist()}
            assert f"{cls}_bug/{cls}.java" in files and not any(n.endswith(("Tester.java", "User.java")) for n in files), \
                f"{name}: {sorted(files)}"
            for n, data in files.items():
                same = data == (skel_dir / Path(n).name).read_bytes()
                assert same != (n == f"{cls}_bug/{cls}.java"), f"{name}: {n} {'has no bug' if same else 'differs from the file on the page'}"
            assert files[f"{cls}_bug/{cls}.java"].decode() not in page.content()
        if page.query_selector(".test-table"):             # a narrow screen: the table scrolls, not the page
            size = page.viewport_size
            page.set_viewport_size({"width": 375, "height": 700})
            wide = page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")
            t = page.evaluate("Array.from(document.querySelectorAll('.table-wrap')).map(w => w.scrollWidth > w.clientWidth)")
            page.set_viewport_size(size)
            assert wide[0] <= wide[1] and all(t), f"narrow screen: page {wide}, tables scroll: {t}"
            note += f", {len(t)} tables scroll on a narrow screen"
        if str(html_path).endswith("_ar.html"):           # the same files as the Hebrew page
            he = Path(str(html_path)[:-len("_ar.html")] + "_heb.html")
            assert he.is_file(), f"no Hebrew page next to {Path(html_path).name}"
            assert embedded(he) == embedded(Path(html_path)), "the embedded files differ from the Hebrew page"
            note += ", the same files as the Hebrew page"
        return f"{len(cards)} cards, {len(links)} files = skeletons (fetch), 2 click downloads{note}"
    return run


def embedded(path):
    t = Path(path).read_text("utf-8")
    return t.split('id="embedded-files" type="application/json">')[1].split("</script>")[0]


# the Arabic sentence of the sample: code inside it, an Arabic comma after code, و- before code
AR_REQ = ('العملية <code dir="ltr">toString</code>، التي تعيد نصًا مثل و- <code dir="ltr">row 5 seat 12</code>.')


def writing_ar_direction(page):
    """In Chromium, right to left: the word before the code is to its right, the Arabic comma
    after the code is to its left, and و- is to the right of the code after it."""
    r = page.evaluate("""() => {
        const li = [...document.querySelectorAll('.card-body li')].find(x => x.textContent.includes('row 5 seat 12'));
        if (!li) return null;
        const [c1, c2] = li.querySelectorAll('code');
        const rect = (node, s, e) => { const g = document.createRange(); g.setStart(node, s); g.setEnd(node, e);
                                       return g.getBoundingClientRect(); };
        const t0 = li.firstChild, t1 = c1.nextSibling;
        const wa = t1.textContent.indexOf('و-');
        return {word: rect(t0, 0, t0.textContent.trimEnd().length), c1: c1.getBoundingClientRect(),
                comma: rect(t1, 0, 1), waw: rect(t1, wa, wa + 2), c2: c2.getBoundingClientRect(),
                commaText: t1.textContent[0]};
    }""")
    assert r, "no Arabic requirement with the code row 5 seat 12"
    assert r["commaText"] == "،", f"after the code: {r['commaText']!r}"
    assert r["word"]["left"] >= r["c1"]["right"] - 1, f"the word before the code is not to its right: {r}"
    assert r["comma"]["right"] <= r["c1"]["left"] + 1, f"the Arabic comma is not to the left of the code: {r}"
    assert r["waw"]["left"] >= r["c2"]["right"] - 1, f"و- is not to the right of the code after it: {r}"
    return "code in an Arabic sentence, ، after code, و- before code: in place"


def build_writing_sample(sample="writing4_sample", chapter="4.1"):
    d = Path(tempfile.mkdtemp()) / chapter
    import shutil
    shutil.copytree(ROOT / "tools/tests" / sample, d)
    env = {k: v for k, v in __import__("os").environ.items() if k != "JAVA_TOOL_OPTIONS"}
    r = subprocess.run([sys.executable, str(TOOLS / "writing4/build.py"), str(d / "writing")],
                       capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    return next((d / "writing/build").glob("*_heb.html"))


def writing_ar_table(page):
    """4.12 in Chromium: the first column of the Arabic table is on the right, the code in it left to right."""
    r = page.evaluate("""() => {
        const t = document.querySelector('.test-table');
        if (!t) return null;
        const th = [...t.querySelectorAll('th')].map(x => x.getBoundingClientRect().left);
        const code = [...t.querySelectorAll('code')];
        return {th, dir: getComputedStyle(t).direction, codes: code.length,
                ltr: code.every(c => getComputedStyle(c).direction === 'ltr')};
    }""")
    assert r, "no table"
    assert r["dir"] == "rtl" and r["th"] == sorted(r["th"], reverse=True) and r["codes"] and r["ltr"], str(r)
    return f"the table right to left, {r['codes']} codes in it left to right"


def build_writing_sample_ar(sample="writing4_sample", chapter="4.1"):
    """The sample translated with the fake client (no API), in 4.1 one requirement set by hand for the
    direction checks; built: the Arabic page."""
    import contextlib
    import io
    import json
    import shutil
    d = Path(tempfile.mkdtemp()) / chapter
    shutil.copytree(ROOT / "tools/tests" / sample, d)
    sys.path[:0] = [str(TOOLS / "writing4"), str(TOOLS / "tests")]
    import translate_codeQ
    from fake_openai import FakeClient
    with contextlib.redirect_stdout(io.StringIO()):
        assert translate_codeQ.main([str(d)], client=FakeClient()) == 0, "fake translation failed"
    f = d / "writing/exercises_ar.json"
    data = json.loads(f.read_text("utf-8"))
    if chapter == "4.1":
        data["questions"]["Seat"]["reqs"][1] = AR_REQ
    f.write_text(json.dumps(data, ensure_ascii=False), "utf-8")
    env = {k: v for k, v in __import__("os").environ.items() if k != "JAVA_TOOL_OPTIONS"}
    r = subprocess.run([sys.executable, str(TOOLS / "writing4/build.py"), str(d / "writing")],
                       capture_output=True, text=True, env=env)
    assert r.returncode == 0 and "arabic:    /" in r.stdout, r.stdout + r.stderr
    return next((d / "writing/build").glob("*_ar.html"))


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
    # every HTML tool opens without a JavaScript error (a broken script is caught at once)
    for h in sorted(TOOLS.rglob("*.html")):
        rel = h.relative_to(TOOLS)
        if rel.name in LOAD_SKIP or "tests" in rel.parts:
            continue
        check(browser, f"loads: {rel}", str(rel), lambda page: "no JavaScript error")
    check(browser, "xml_preview_tool", "writing/xml_preview_tool.html", xml_preview)
    check(browser, "xml_java_extractor_tool", "writing/xml_java_extractor_tool.html", xml_extractor)
    check(browser, "xml_to_html_tool", "html/xml_to_html_tool.html", xml_to_html)
    check(browser, "quiz_json_preview_tool", "closed/quiz_json_preview_tool.html", json_preview)
    # java_quiz_template.html is filled by quiz_builder_tool; the built quiz is opened there
    check(browser, "quiz_builder_tool + java_quiz_template", "closed/quiz_builder_tool.html", quiz_builder)
    check(browser, "json_updater_from_excel", "translate/json_updater_from_excel.html", json_updater)
    check(browser, "frames: quiz_json_preview_tool", "closed/quiz_json_preview_tool.html", json_preview_frames)
    check(browser, "frames: quiz_builder_tool + template", "closed/quiz_builder_tool.html", quiz_builder_frames)
    check(browser, "build_quiz.py = quiz_builder_tool", "closed/quiz_builder_tool.html", builder_equals_build_quiz)
    try:
        html, he, ar = build_fixture()
        check(browser, "build_quiz.py: frames page (he + ar)", str(html), built_quiz(he, ar))
    except AssertionError as e:
        report("build_quiz.py: frames page (he + ar)", False, f"build failed: {e}")
    try:
        wp = build_writing_sample()
        check(browser, "writing4: sample page", str(wp), writing_page(wp))
    except AssertionError as e:
        report("writing4: sample page", False, f"build failed: {e}")
    try:
        wp = build_writing_sample("writing4_sample_4.12", "4.12")
        check(browser, "writing4: 4.12 sample page", str(wp), writing_page(wp))
    except AssertionError as e:
        report("writing4: 4.12 sample page", False, f"build failed: {e}")
    try:
        ap = build_writing_sample_ar()
        check(browser, "writing4: Arabic sample page", str(ap), writing_page(ap))
        check(browser, "writing4: Arabic page direction", str(ap), writing_ar_direction)
    except AssertionError as e:
        report("writing4: Arabic sample page", False, f"build failed: {e}")
    try:
        ap = build_writing_sample_ar("writing4_sample_4.12", "4.12")
        check(browser, "writing4: 4.12 Arabic sample page", str(ap), writing_page(ap))
        check(browser, "writing4: 4.12 Arabic table direction", str(ap), writing_ar_table)
    except AssertionError as e:
        report("writing4: 4.12 Arabic sample page", False, f"build failed: {e}")
    if WRITING_DIR:
        wpages = sorted(WRITING_DIR.rglob("writing/build/*_codeQ_*.html"))
        if not wpages:
            report(f"--writing {WRITING_DIR}", False, "no built writing pages (writing/build/*_codeQ_*.html)")
        for h in wpages:
            check(browser, f"writing page {h.relative_to(WRITING_DIR)}", str(h), writing_page(h))
    if QUIZ_DIR:
        pages = [h for h in sorted(QUIZ_DIR.rglob("*.html"))
                 if h.with_suffix(".json").is_file() and h.with_name(h.stem + "_ar.json").is_file()]
        if not pages:
            report(f"--quiz {QUIZ_DIR}", False, "no built quiz pages (X.html with X.json and X_ar.json)")
        for h in pages:
            check(browser, f"quiz page {h.relative_to(QUIZ_DIR)}", str(h),
                  built_quiz(h.with_suffix(".json"), h.with_name(h.stem + "_ar.json")))
    browser.close()

failed = sum(ok is False for _, ok in results)
skipped = sum(ok is None for _, ok in results)
print(f"\n{len(results) - failed - skipped} passed, {skipped} skipped, {failed} failed")
sys.exit(1 if failed else 0)
