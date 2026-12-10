"""Write <name>_solutions.md: reference solution and real run output per exercise.
Run run_all.py first (it writes outputs.json).

Usage: python3 tools/writing/solutions_md.py <chapter folder>"""
import json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chapter
HERE, CH = chapter.load()
EX, C = CH.EX, CH.CHAPTER

env = dict(os.environ); env.pop("JAVA_TOOL_OPTIONS", None)
ver = subprocess.run(["java", "-version"], capture_output=True, text=True, env=env).stderr
JAVA = re.search(r'version "(\d+)', ver).group(1)

outputs = json.load(open(os.path.join(HERE, "outputs.json")))
LEVEL = {"basic": "בסיסי", "intermediate": "ביניים", "advanced": "מתקדם"}
FORM = {"A": "א׳ – שיטה וטסטר", "B": "ב׳ – שיטה ותוכנית ראשית"}

md = [f"# פתרונות עזר — שאלות כתיבה, {C['title_he']}", "",
      f"כל הפתרונות הורצו ב-Java {JAVA}. בצורה א׳ מופיע פלט הטסטר עם הפתרון (כל הטסטים `V PASS`). "
      "בצורה ב׳ מופיע התמליל של כל ריצה, כפי שהופק בעטיפת ההד. "
      "בשיטה שמגרילה, הערכים בפלט הטסטר הם מריצה אחת, והם משתנים מריצה לריצה. "
      "בנוסף, הפתרון הורץ עם תחליף ל-`Random` על כל צירופי הערכים של `nextInt`, וקבוצת התוצאות "
      "שווה בדיוק לקבוצה הצפויה.", ""]
for n, ex in enumerate(EX, 1):
    md += [f"## {n}. `{ex['cls']}` — {LEVEL[ex['level']]}, צורה {FORM[ex['form']]}", "", "```java"]
    for k, m in enumerate(ex["methods"]):
        if k:
            md.append("")
        md.append(m["decl"] + " {")
        md += [("    " + l).rstrip() for l in m["sol"]]
        md.append("}")
    if ex["form"] == "B":
        md += ["", "public static void main(String [] args) {"] + [("    " + l).rstrip() for l in ex["main_sol"]] + ["}"]
    md += ["```", ""]
    r = outputs.get(ex["cls"] + "#random")
    if r:
        md += [f"אימות ההגרלה: {r['combinations']} צירופים של `nextInt`, {r['results']} תוצאות שונות — "
               "כולן תקינות, וכל ערך אפשרי מתקבל.", ""]
    if ex["form"] == "A":
        md += ["פלט הטסטר עם הפתרון:", "", "```", outputs[ex["cls"]]["solution"], "```", ""]
    else:
        if outputs.get(ex["cls"] + "#examples"):
            md += ["דוגמאות השיטה, מול הפתרון:", "", "```", outputs[ex["cls"] + "#examples"], "```", ""]
        for i, run in enumerate(outputs[ex["cls"]], 1):
            note = f" (ערכי `nextInt`: {run['choices']})" if run.get("choices") else ""
            md += [f"ריצה {i}{note}:", "", "```", run["output"], "```", ""]
path = os.path.join(HERE, C["name"] + "_solutions.md")
open(path, "w").write("\n".join(md))
print("written", path)
