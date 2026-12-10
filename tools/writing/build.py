"""Build <name>_heb.xml from the chapter's exercises.py and the real run outputs.
Run run_all.py first (it writes outputs.json).

Usage: python3 tools/writing/build.py <chapter folder>
The HTML structure, headings and <pre> style are the same as in units 3.2 and 3.3."""
import base64, json, os, sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chapter
HERE, CH = chapter.load()
EX, C = CH.EX, CH.CHAPTER
import javagen
javagen.JAVADOC_TITLE = C["javadoc_title"]
from javagen import source, example_lines, api_lines

OUTPUTS = json.load(open(os.path.join(HERE, "outputs.json")))
XML_NAME = C["name"] + "_heb.xml"

PRE = '<pre style="text-align: left; direction: ltr; background:#f4f4f4; padding:8px; border-radius:4px;">'
P = '<p dir="rtl" style="text-align: right;">'
ICON = ('<h3 dir="rtl"><img src="https://www.freeiconspng.com/uploads/bluej-icon-png-0.png" '
        'alt="BlueJ" width="50" height="50" class="img-responsive atto_image_button_text-bottom"></h3>')
ORD = ["הראשונה", "השנייה", "השלישית"]
COUNT = {2: "שתי", 3: "שלוש"}


def para(text):
    return [P + "\n" + text + "\n</p>", ""]


def html_question(n, ex, runs):
    many = len(ex["methods"]) > 1
    parts = [ICON, "", f'<h4 dir="rtl" style="text-align: right;">שאלה {n} – {C["topic_he"]} – {ex["he"]}</h4>', ""]
    parts += [P + ("כתבו שתי שיטות סטטיות:" if many else "כתבו שיטה סטטית:") + "</p>",
              PRE + "\n".join(m["decl"] for m in ex["methods"]) + "</pre>", ""]
    if ex.get("parts"):
        parts += [P + ("<strong>חלק א׳ – השיטות</strong>" if many else "<strong>חלק א׳ – השיטה</strong>") + "</p>", ""]
    for t in ex["body"]:
        parts += para(t)
    if ex.get("rules"):
        items = "\n".join(f"<li>{r}</li>" for r in ex["rules"])
        parts += [f'<ul dir="rtl" style="text-align: right;">\n{items}\n</ul>', ""]
    for t in ex.get("body_after_rules", []):
        parts += para(t)
    if ex.get("api"):
        parts += [P + "<strong>מתוך התיעוד:</strong></p>", PRE + "\n".join(api_lines(ex)) + "</pre>", ""]
    if ex["form"] == "A" or ex.get("parts"):
        parts += [P + "<strong>דוגמאות ריצה:</strong></p>", PRE + "\n".join(example_lines(ex)) + "</pre>", ""]
    if ex.get("parts"):
        parts += [P + "<strong>חלק ב׳ – התוכנית הראשית</strong></p>", ""]
    for t in ex.get("body2", []):
        parts += para(t)
    cls = ex["cls"]
    link = (f'<strong><a href="@@PLUGINFILE@@/{cls}.java" download="{cls}.java" '
            f'style="text-decoration: underline;">{cls}.java</a></strong>')
    what = "השלימו את השיטות" if many else "השלימו את השיטה"
    if ex["form"] == "A":
        parts.append(P + f"\nהורידו את המחלקה {link} לסביבת העבודה, {what} והריצו את התוכנית הראשית.\n</p>")
    elif ex.get("random_main"):
        parts += [P + "<strong>דוגמאות ריצה של התוכנית:</strong></p>",
                  P + f"הערכים המוגרלים משתנים מריצה לריצה. הנה {COUNT[len(runs)]} ריצות לדוגמה:</p>"]
        for r in runs:
            parts.append(PRE + r["output"] + "</pre>")
        parts.append("")
        parts.append(P + f"\nהורידו את המחלקה {link} לסביבת העבודה, {what}, "
                         "כתבו את התוכנית הראשית והריצו אותה כמה פעמים.\n</p>")
    else:
        multi = len(runs) > 1
        for i, r in enumerate(runs):
            if i == 0:
                parts.append(P + "<strong>נתוני הקלט:</strong></p>")
            else:
                parts.append(P + "הריצו את התוכנית שוב עם נתוני הקלט הבאים:</p>")
            parts += [PRE + "\n".join(r["input"]) + "</pre>", ""]
            head = f"הפלט הנדרש בריצה {ORD[i]}:" if multi else "הפלט הנדרש:"
            parts += [P + f"<strong>{head}</strong></p>", PRE + r["output"] + "</pre>", ""]
        parts.append(P + f"\nהורידו את המחלקה {link} לסביבת העבודה, {what}, "
                         "כתבו את התוכנית הראשית והריצו אותה.\n</p>")
    return "\n".join(parts)


def build():
    out = ['<?xml version="1.0" encoding="UTF-8"?>', "<quiz>", ""]
    skeletons, solutions, htmls = {}, {}, {}
    for n, ex in enumerate(EX, 1):
        runs = OUTPUTS[ex["cls"]] if ex["form"] == "B" else None
        src = source(ex, False, runs)
        skeletons[ex["cls"]] = src
        solutions[ex["cls"]] = source(ex, True, runs)
        html = html_question(n, ex, runs)
        htmls[ex["cls"]] = html
        b64 = base64.b64encode(src.encode("utf-8")).decode("ascii")
        out.append(f"<!-- {ex['cls']}.java -->")
        out.append(f"""<question type="description">
    <name>
      <text>Q{n} – {C['topic_en']} – {ex['en']}</text>
    </name>
    <questiontext format="html">
      <text><![CDATA[{html}]]></text>
      <file name="{ex['cls']}.java" path="/" encoding="base64">{b64}</file>
    </questiontext>
    <generalfeedback format="html">
      <text></text>
    </generalfeedback>
    <defaultgrade>0</defaultgrade>
    <penalty>0</penalty>
    <hidden>0</hidden>
  </question>
""")
    out.append("</quiz>\n")
    path = os.path.join(HERE, XML_NAME)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    ET.parse(path)
    for d, files in (("skeletons", skeletons), ("solutions", solutions)):
        os.makedirs(os.path.join(HERE, d), exist_ok=True)
        for cls, s in files.items():
            open(os.path.join(HERE, d, cls + ".java"), "w").write(s)
    json.dump(htmls, open(os.path.join(HERE, "htmls.json"), "w"), ensure_ascii=False, indent=1)
    print("built", path, "questions:", len(EX))


if __name__ == "__main__":
    build()
