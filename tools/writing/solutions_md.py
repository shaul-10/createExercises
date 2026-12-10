"""Write useObject_3.3_codeQ_solutions.md: reference solution and real run output per exercise."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exercises import EX

outputs = json.load(open(os.path.join(HERE, "outputs.json")))
LEVEL = {"basic": "בסיסי", "intermediate": "ביניים", "advanced": "מתקדם"}
FORM = {"A": "א׳ – שיטה וטסטר", "B": "ב׳ – שיטה ותוכנית ראשית"}

md = ["# פתרונות עזר — שאלות כתיבה, פרק 3.3 (useObject)", "",
      "כל הפתרונות הורצו ב-Java 21. בצורה א׳ מופיע פלט הטסטר עם הפתרון (כל הטסטים `V PASS`). "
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
open(os.path.join(HERE, "useObject_3.3_codeQ_solutions.md"), "w").write("\n".join(md))
print("written")
