"""
The page of a chapter's writing exercises: the structure of the 3.3 page
(units/unit3/3.3/examples/useObject_3.3_codeQ_heb.html), with several files per exercise.
The fixed strings are in STRINGS (Hebrew now; Arabic is added with the translation).
"""
import base64
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "page_template.html")

STRINGS = {
    "he": {
        "lang": "he",
        "title": "תרגילי כתיבה ליחידה {chapter}",
        "subtitle": "Java א – מבוא למדעי המחשב  |  {n} שאלות ברמת קושי עולה",
        "width": "רוחב", "narrow": "צר", "medium": "בינוני", "wide": "רחב", "full": "מלא",
        "code": "קוד", "dark": "כהה", "light": "בהיר",
        "toc": "תוכן עניינים",
        "footer": "הקבצים מוטמעים בדף — ההורדה פועלת גם ללא חיבור לאינטרנט",
        "levels": {1: "רמה 1 – בסיסי", 2: "רמה 2 – ביניים", 3: "רמה 3 – מתקדם"},
        "question": "שאלה",
        "sep": ", ",
        "interface": "הממשק:",
        "given": "המחלקה {cls} נתונה, ואין לשנות אותה. הממשק שלה:",
        "given_part": "המחלקה {cls} נתונה, ואין לשנות אותה. חלק מהממשק שלה:",
        "doc_page": "דף התיעוד של המחלקה:",
        "examples": "דוגמאות ריצה:",
        "show": "הצגת שלד הקוד",
        "to_top": "↑ חזרה לתוכן העניינים",
        "story": "סיפור",
        "download": "הורידו את הקבצים {files} לסביבת העבודה, השלימו את המחלקה {cls} והריצו את {user}.",
        "doc_check": "את ההערות בודקים בשתי דרכים: הריצו את {user}, שבודקת שיש הערה לכל רכיב ושהתגיות מלאות. "
                     "אחר כך צרו את דף התיעוד (ב-BlueJ: <span dir=\"ltr\">Documentation</span>) וקראו אותו: "
                     "האם מי שרואה רק את הדף יודע איך להשתמש במחלקה, ומה קורה כשהערך לא חוקי?",
        "first_stage": "מחלקה זו תמשיך איתנו גם בפרקים הבאים, ובהם נוסיף לה שיטות.",
        "continuation": "זו מחלקת המשך: הקובץ {cls_file} כבר כולל את הפתרון מהפרק הקודם, ואליו מוסיפים את "
                        "מה שנדרש בפרק הזה. הקבצים החדשים מחליפים את הקבצים {cls_file} ו-{user_file} מהפרק הקודם.",
        # 4.12: the student writes the test program (testprog.py; TEST_KEYS)
        "heading_tests": {"write": "כתבו את תוכנית הבדיקות {user} לפי הדרישות הבאות:",
                          "complete": "השלימו את תוכנית הבדיקות {user} לפי הדרישות הבאות:",
                          "fix": "תקנו את תוכנית הבדיקות {user} לפי הדרישות הבאות:"},
        "given_bug": "המחלקה {cls} נתונה, ויש בה באג. הממשק שלה:",
        "given_bug_part": "המחלקה {cls} נתונה, ויש בה באג. חלק מהממשק שלה:",
        "table": "טבלת הבדיקות:",
        "topics_tests": "הבדיקות צריכות לכסות את הנושאים האלה:",
        "run_first": "דוגמת ריצה (הבדיקות הראשונות):",
        "run_some": "דוגמת ריצה (חלק מהבדיקות):",
        "run_all": "דוגמת ריצה:",
        "download_tests": {
            "write": "הורידו את הקבצים {files} לסביבת העבודה, כתבו את תוכנית הבדיקות {user} והריצו אותה.",
            "complete": "הורידו את הקבצים {files} לסביבת העבודה, השלימו את תוכנית הבדיקות {user} והריצו אותה.",
            "fix": "הורידו את הקבצים {files} לסביבת העבודה, הריצו את תוכנית הבדיקות {user} ותקנו אותה."},
        "check": "בדקו את עצמכם:",
        "check_good": "הריצו את {user} עם הקובץ {cls_file} הנתון: כל השורות צריכות להסתיים ב-{ok}.",
        "check_zip": "הורידו את {zip} וחלצו אותו (לא מריצים מתוך קובץ ה- {zip_word} עצמו). העתיקו את {user_file} שלכם "
                     "לתיקייה {dir}, ליד הקובץ {cls_file} שנמצא בה, והריצו משם. בקובץ {cls_file} שבתיקייה הזו יש באג: "
                     "לפחות שורה אחת צריכה להסתיים ב-{error}.",
        "check_before": "לפני שמתקנים את {cls_file}: לפחות שורה אחת צריכה להסתיים ב-{error}.",
        "check_after": "אחרי שמתקנים את {cls_file}: כל השורות צריכות להסתיים ב-{ok}.",
    },
    # Arabic: units/unit4/writing_strings_ar.md - a DRAFT until the teacher approves it; every fixed
    # string of the Arabic page is here (also the heading of the requirements and the topics)
    "ar": {
        "lang": "ar",
        "title": "تمارين كتابة للوحدة {chapter}",
        "subtitle": "Java أ – مقدمة في علم الحاسوب  |  عدد الأسئلة: {n}، بمستوى صعوبة متصاعد",
        "width": "العرض", "narrow": "ضيّق", "medium": "متوسط", "wide": "واسع", "full": "كامل",
        "code": "الكود", "dark": "داكن", "light": "فاتح",
        "toc": "المحتويات",
        "footer": "الملفات مضمّنة في الصفحة — التنزيل يعمل أيضًا بدون اتصال بالإنترنت",
        "levels": {1: "المستوى 1 – أساسي", 2: "المستوى 2 – متوسط", 3: "المستوى 3 – متقدم"},
        "question": "سؤال",
        "sep": "، ",
        "interface": "الواجهة:",
        # given, given_part, heading fix, topics 4.7-4.12: a draft (24.12.2026). No Arabic page that
        # uses them is published before the teacher approves (units/unit4/writing_strings_ar.md)
        "given": "الفئة {cls} معطاة، ولا يجوز تغييرها. واجهتها:",
        "given_part": "الفئة {cls} معطاة، ولا يجوز تغييرها. جزء من واجهتها:",
        "doc_page": "صفحة التوثيق للفئة:",
        "examples": "أمثلة تشغيل:",
        "show": "عرض هيكل الكود",
        "to_top": "↑ العودة إلى المحتويات",
        "story": "قصة",
        "download": "نزّلوا الملفات {files} إلى بيئة التطوير، أكملوا الفئة {cls} وشغّلوا {user}.",
        "doc_check": "نفحص التعليقات بطريقتين: شغّلوا {user}، التي تفحص أنّ لكل مكوّن تعليقًا وأنّ الوسوم كاملة. "
                     "بعد ذلك أنشئوا صفحة التوثيق (في <span dir=\"ltr\">BlueJ: Documentation</span>) واقرؤوها: "
                     "هل يعرف من يرى الصفحة فقط كيف يستخدم الفئة، وماذا يحدث عندما تكون القيمة غير صالحة?",
        "first_stage": "سترافقنا هذه الفئة في الفصول القادمة أيضًا، وسنضيف إليها عمليات.",
        "continuation": "هذه فئة متابعة: الملف {cls_file} يتضمّن حلّ الفصل السابق، ونضيف إليه ما هو مطلوب في "
                        "هذا الفصل. الملفات الجديدة تحلّ محلّ الملفين {cls_file} و- {user_file} من الفصل السابق.",
        "heading": {"complete": "أكملوا الفئة وفق المتطلبات التالية:",
                    "write": "اكتبوا الفئة وفق المتطلبات التالية:",
                    "fix": "صحّحوا الفئة وفق المتطلبات التالية:"},
        "topics": {"4.1": "الفئات والكائنات", "4.2": "صلاحية الكائن", "4.3": "المقارنة بين الكائنات",
                   "4.4": "العلاقات بين الكائنات", "4.5": "عمليات الكائن", "4.6": "واجهة المستخدم API",
                   "4.7": "فئة مركّبة", "4.8": "عمليات الاسترجاع", "4.9": "عمليات التعيين",
                   "4.10": "العلاقات بين الكائنات المركّبة", "4.11": "عمليات الكائن المركّب",
                   "4.12": "فحوصات أوتوماتيكية"},
        # 4.12: a draft (25.12.2026), like given
        "heading_tests": {
            "write": "اكتبوا برنامج الفحوصات {user} وفق المتطلبات التالية:",
            "complete": "أكملوا برنامج الفحوصات {user} وفق المتطلبات التالية:",
            "fix": "صحّحوا برنامج الفحوصات {user} وفق المتطلبات التالية:"},
        "given_bug": "الفئة {cls} معطاة، وفيها خطأ برمجي. واجهتها:",
        "given_bug_part": "الفئة {cls} معطاة، وفيها خطأ برمجي. جزء من واجهتها:",
        "table": "جدول الفحوصات:",
        "topics_tests": "يجب أن تغطّي الفحوصات المواضيع التالية:",
        "run_first": "مثال تشغيل (الفحوصات الأولى):",
        "run_some": "مثال تشغيل (جزء من الفحوصات):",
        "run_all": "مثال تشغيل:",
        "download_tests": {
            "write": "نزّلوا الملفات {files} إلى بيئة التطوير، اكتبوا برنامج الفحوصات {user} وشغّلوه.",
            "complete": "نزّلوا الملفات {files} إلى بيئة التطوير، أكملوا برنامج الفحوصات {user} وشغّلوه.",
            "fix": "نزّلوا الملفات {files} إلى بيئة التطوير، شغّلوا برنامج الفحوصات {user} وصحّحوه."},
        "check": "افحصوا أنفسكم:",
        "check_good": "شغّلوا {user} مع الملف {cls_file} المعطى: يجب أن تنتهي جميع الأسطر بـ {ok}.",
        "check_zip": "نزّلوا {zip} وفكّوا ضغطه (لا نشغّل من داخل ملف {zip_word} نفسه). انسخوا {user_file} الخاص "
                     "بكم إلى المجلد {dir}، بجانب الملف {cls_file} الموجود فيه، وشغّلوا من هناك. في الملف "
                     "{cls_file} الذي في هذا المجلد يوجد خطأ برمجي: يجب أن ينتهي سطر واحد على الأقل بـ {error}.",
        "check_before": "قبل تصحيح {cls_file}: يجب أن ينتهي سطر واحد على الأقل بـ {error}.",
        "check_after": "بعد تصحيح {cls_file}: يجب أن تنتهي جميع الأسطر بـ {ok}.",
    },
}
TEST_KEYS = ("heading_tests", "given_bug", "given_bug_part", "table", "topics_tests", "run_first", "run_some", "run_all",
             "download_tests", "check", "check_good", "check_zip", "check_before", "check_after")
# only in a page with a question of 4.12
TEST_CSS = """
  .table-wrap { overflow-x: auto; margin: 6px 0 14px; }
  .test-table { border-collapse: collapse; width: 100%; min-width: 620px; }
  .test-table th, .test-table td {
    border: 1px solid #d8e4f0; padding: 7px 10px; text-align: right; vertical-align: top;
    font-size: 0.9rem; line-height: 1.6;
  }
  .test-table th { background: #f0f7ff; color: #1F4E79; }
  .test-table td:first-child { text-align: center; }
  .test-table code { display: inline-block; max-width: 100%; text-align: left; }
  .card-body ul { margin-bottom: 10px; padding-inline-start: 1.6em; }
"""
LEVEL_COLORS = {1: "#27ae60", 2: "#e67e22", 3: "#c0392b"}

# ── Java syntax colouring (the classes of the 3.3 page: j-kw j-type j-str j-num j-cm) ──
KEYWORDS = set("""abstract boolean break byte case catch char class continue default do double else
enum extends final finally float for if implements import instanceof int interface long new package
private protected public return short static super switch this throw throws try void while true false
null""".split())
TOKEN = re.compile(r"""
    (?P<doc>/\*\*.*?\*/)            # JavaDoc: shown plain, as in the 3.3 page
  | (?P<cm>//[^\n]*|/\*.*?\*/)
  | (?P<str>"(?:\\.|[^"\\\n])*")   # a string, escapes included (\" does not end it)
  | (?P<chr>'(?:\\.|[^'\\\n])+')
  | (?P<num>\b\d+(?:\.\d+)?\b)
  | (?P<id>[A-Za-z_]\w*)
""", re.S | re.X)


def highlight(src):
    out, pos = [], 0
    for m in TOKEN.finditer(src):
        out.append(html.escape(src[pos:m.start()]))
        t, kind = m.group(), m.lastgroup
        e = html.escape(t)
        if kind == "doc":
            out.append(e)
        elif kind == "cm":
            out.append(f'<span class="j-cm">{e}</span>')
        elif kind in ("str", "chr"):
            out.append(f'<span class="j-str">{e}</span>')
        elif kind == "num":
            out.append(f'<span class="j-num">{e}</span>')
        elif t in KEYWORDS:
            out.append(f'<span class="j-kw">{e}</span>')
        elif t[0].isupper():
            out.append(f'<span class="j-type">{e}</span>')
        else:
            out.append(e)
        pos = m.end()
    out.append(html.escape(src[pos:]))
    return "".join(out)


def pre(text):
    return f'<pre>{html.escape(text)}</pre>'


def missing_strings(lang, modes=(), given=False, tests=()):
    """The fixed strings a page needs that the language does not have yet (a new string is
    added in Hebrew first; the Arabic comes after the teacher). tests: the kinds of the questions of 4.12."""
    S = STRINGS[lang]
    need = [k for k in STRINGS["he"] if k not in ("heading", "topics") + TEST_KEYS] if lang != "he" else []
    if not given:
        need = [k for k in need if k not in ("given", "given_part")]
    out = [k for k in need if k not in S]
    out += [f"heading {m}" for m in sorted(set(modes)) if m not in S.get("heading", {})]
    if tests and lang != "he":
        out += [k for k in TEST_KEYS if k not in S]
        out += [f"{k} {t}" for k in ("heading_tests", "download_tests") if k in S for t in sorted(set(tests)) if t not in S[k]]
    return out


def doc_text(text):
    """JavaDoc text as HTML: escaped, {@code x} and <code>x</code> as code."""
    t = html.escape(text, quote=False)
    t = re.sub(r"\{@code\s+(.*?)\}", r"<code>\1</code>", t)
    return re.sub(r"&lt;code&gt;(.*?)&lt;/code&gt;", r"<code>\1</code>", t)


def doc_page(m):
    """The documentation page of a class (javaparse.doc_model), as javadoc shows it: in English,
    left to right, one block for each member (no table)."""
    out = ['<div class="doc-page" dir="ltr" lang="en">',
           f'<div class="doc-title">Class {html.escape(m["cls"])}</div>',
           f'<div class="doc-desc">{doc_text(m["desc"])}</div>']
    for name, values in (("Author", m["author"]), ("Version", m["version"])):
        if values:
            out.append(f'<div class="doc-tag"><b>{name}:</b> {doc_text(", ".join(values))}</div>')
    for title, items in (("Fields", m["fields"]), ("Constructors", m["ctors"]), ("Methods", m["methods"])):
        if not items:
            continue
        out.append(f'<div class="doc-section">{title}</div>')
        for it in items:
            out.append('<div class="doc-member">')
            out.append(f'<div class="doc-sig"><code>{html.escape(it["sig"])}</code></div>')
            out.append(f'<div class="doc-desc">{doc_text(it["desc"])}</div>')
            if it["params"]:
                out.append('<div class="doc-tag"><b>Parameters:</b></div>')
                out += [f'<div class="doc-param"><code>{html.escape(p)}</code> - {doc_text(t)}</div>'
                        for p, t in it["params"]]
            if it["ret"] is not None:
                out.append(f'<div class="doc-tag"><b>Returns:</b></div><div class="doc-param">{doc_text(it["ret"])}</div>')
            out.append('</div>')
    out.append('</div>')
    return "\n".join(out)


def ltr(text):
    return f'<code dir="ltr">{html.escape(text)}</code>'


def download_links(S, names, file_index):
    return S["sep"].join(
        f'<strong><a href="#dl-{file_index[name]}" download="{name}" style="text-decoration: underline;">{name}</a></strong>'
        for name in names)


def test_parts(q, S, file_index):
    """4.12: two lists of HTML - after the text (the test table or the topics), and at the end of the
    question (the run, the files to download, check yourself)."""
    t, cls, user = q["tests"], q["cls"], q["user"]
    top, end = [], []
    if t["table"]:
        cells = lambda tag, row: "".join(f"<{tag}>{c}</{tag}>" for c in row)  # noqa: E731
        top += [f'<p><strong>{S["table"]}</strong></p>',
                '<div class="table-wrap" tabindex="0"><table class="test-table">',
                f"<thead><tr>{cells('th', ['#'] + list(t['table']['head']))}</tr></thead>", "<tbody>"]
        top += [f"<tr>{cells('td', [str(k)] + list(row))}</tr>" for k, row in enumerate(t["table"]["rows"], 1)]
        top += ["</tbody>", "</table></div>"]
    elif t["topics"]:
        top += [f'<p><strong>{S["topics_tests"]}</strong></p>', "<ul>"]
        top += [f"<li>{x.strip()}</li>" for x in t["topics"]] + ["</ul>"]
    if t["shown"]:
        run = S["run_all" if t["all"] else "run_first" if t["first"] else "run_some"]
        end += [f"<p><strong>{run}</strong></p>", pre("\n".join(t["shown"]))]
    names = dict(user=ltr(user), user_file=ltr(user + ".java"), cls_file=ltr(cls + ".java"), dir=ltr(cls + "_bug"),
                 ok=ltr("pass"), error=ltr("Error"), zip_word='<span dir="ltr">zip</span>',
                 zip=download_links(S, [z for z, _ in q["zips"]], file_index))
    end.append('<p class="download-p">' + S["download_tests"][t["kind"]].format(
        files=download_links(S, [f for f, _ in q["files"]], file_index), user=names["user"]) + "</p>")
    items = ("check_before", "check_after") if t["bug"] else ("check_good", "check_zip")
    end += [f'<p><strong>{S["check"]}</strong></p>', '<ol class="self-check">']
    end += [f"<li>{S[k].format(**names)}</li>" for k in items] + ["</ol>"]
    return top, end


def card(q, n, lang, file_index):
    """q: dict with cls, user, level, story, title, title_en, text, iface, examples, files
    [(name, content)], continuation. file_index: name -> index in the embedded list."""
    S = STRINGS[lang]
    title = f"{S['question']} {n} – {q['topic']} – {q['title']}"
    en = f"Q{n} – {q['topic_en']} – {q['title_en']}"
    story = f'<span class="story-tag">{S["story"]}: {html.escape(q["story"])}</span>' if q.get("story") else ""
    body = [q["text"].strip()]
    if q.get("continuation"):
        body.insert(0, '<p class="story-note">' + S["continuation"].format(
            cls_file=f'<code dir="ltr">{q["cls"]}.java</code>', user_file=f'<code dir="ltr">{q["user"]}.java</code>') + "</p>")
    elif q.get("first_stage"):
        body.insert(0, f'<p class="story-note">{S["first_stage"]}</p>')
    if q.get("docpage"):
        body += [f'<p><strong>{S["doc_page"]}</strong></p>', doc_page(q["docpage"])]
    end = []
    if q.get("tests"):
        top, end = test_parts(q, S, file_index)
        body += top
    if q["iface"]:
        body += [f'<p><strong>{S["interface"]}</strong></p>', pre("\n".join(q["iface"]))]
    for g, lines, part in q.get("given", []):
        bug = "_bug" if q.get("tests") and q["tests"]["bug"] and g == q["cls"] else ""
        head = S["given" + bug + ("_part" if part else "")].format(cls='<code dir="ltr">' + g + "</code>")
        body += [f"<p><strong>{head}</strong></p>", pre("\n".join(lines))]
    if q["examples"]:
        body += [f'<p><strong>{S["examples"]}</strong></p>', pre("\n".join(q["examples"]))]
    if end:
        body += end
    else:
        body.append('<p class="download-p">' + S["download"].format(
            files=download_links(S, [name for name, _ in q["files"]], file_index),
            cls=ltr(q["cls"]), user=ltr(q["user"])) + "</p>")
    if q.get("doc_check"):
        body.append('<p class="story-note">' + S["doc_check"].format(user=f'<code dir="ltr">{q["user"]}</code>') + "</p>")
    details = "\n".join(
        f'      <details class="code-details">\n        <summary>{S["show"]} – <span dir="ltr">{name}</span></summary>\n'
        f'        <pre class="java-src">{highlight(content)}</pre>\n      </details>'
        for name, content in q["files"])
    return f"""
<div class="question-card" id="q{n}">
  <div class="card-header">
    <div class="q-badge">{n}</div>
    <div class="card-titles">
      <h3>{html.escape(title)}{story}</h3>
      <span class="q-en">{html.escape(en)}</span>
    </div>
  </div>
  <div class="card-body">
{chr(10).join(body)}
    <div class="card-foot">
{details}
      <a class="to-top" href="#top">{S['to_top']}</a>
    </div>
  </div>
</div>
"""


def page(chapter, questions, lang="he"):
    """questions: in page order (by level). Returns the HTML."""
    S = STRINGS[lang]
    files, index = [], {}
    for q in questions:
        for name, content in q["files"] + q.get("zips", []):
            data = content if isinstance(content, bytes) else content.encode("utf-8")
            if name in index:
                if base64.b64decode(files[index[name]]["b"]) == data:
                    continue                                    # the same file (DocCheck.java): embedded once
                raise ValueError(f"file {name} appears in two questions")
            index[name] = len(files)
            files.append({"n": name, "b": base64.b64encode(data).decode()})
    toc, cards, level = [], [], None
    for n, q in enumerate(questions, 1):
        toc.append(f'<a href="#q{n}">{S["question"]} {n} – {html.escape(q["topic"])} – {html.escape(q["title"])}</a>')
        if q["level"] != level:
            level = q["level"]
            cards.append(f'\n<div class="level-divider" style="background:{LEVEL_COLORS[level]};">{S["levels"][level]}</div>')
        cards.append(card(q, n, lang, index))
    title = S["title"].format(chapter=chapter)
    out = open(TEMPLATE, encoding="utf-8").read()
    if any(q.get("tests") for q in questions):
        out = out.replace("</style>", TEST_CSS + "</style>", 1)
    values = {
        "LANG": S["lang"], "TITLE": html.escape(title),
        "SUBTITLE": html.escape(S["subtitle"].format(n=len(questions))),
        "S_WIDTH": S["width"], "S_NARROW": S["narrow"], "S_MEDIUM": S["medium"], "S_WIDE": S["wide"],
        "S_FULL": S["full"], "S_CODE": S["code"], "S_DARK": S["dark"], "S_LIGHT": S["light"],
        "S_TOC": S["toc"], "S_FOOTER": S["footer"],
        "TOC": "\n".join(toc), "CARDS": "".join(cards),
        "FILES": json.dumps(files, ensure_ascii=False).replace("</", "<\\/"),
    }
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", v)
    if "{{" in out:
        raise ValueError("unfilled placeholder in the page template")
    return out
