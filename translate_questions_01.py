"""
translate_questions.py
----------------------
מתרגם קובץ JSON של שאלות מעברית לערבית באמצעות OpenAI API
ומייצר קובץ JSON ערבי + קובץ Excel לבדיקה.

שימוש:
    python3 translate_questions.py while_level01.json

דרישות:
    pip install openai openpyxl

הגדרת API Key — אפשרות 1 (משתנה סביבה, מומלץ):
    export OPENAI_API_KEY="sk-..."

הגדרת API Key — אפשרות 2 (ישירות בקוד, שורה 25):
    API_KEY = "sk-..."
"""

import json
import sys
import os
from pathlib import Path

from openai import OpenAI
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

# ─── הגדרת API Key ───────────────────────────────────────────────
API_KEY = os.environ.get("OPENAI_API_KEY", "")
# אם אין משתנה סביבה, הכנס את ה-key כאן:
# API_KEY = "sk-..."
# ─────────────────────────────────────────────────────────────────

MODEL = "gpt-4o-mini"  # מהיר וזול — מספיק לתרגום


def translate_question(client, question: dict) -> dict:
    """מתרגם שאלה אחת מעברית לערבית."""
    prompt = f"""You are a professional translator from Hebrew to Arabic, 
specializing in programming education for high school students.

Translate the following JSON question object from Hebrew to Arabic.

STRICT RULES:
- Keep all fields with type "code" UNCHANGED — do not translate code
- Translate: topic, text, options (array items), explanation items with type "he"
- Keep the exact same JSON structure
- Arabic must be natural and appropriate for high school students
- Return ONLY valid JSON, no markdown, no explanation

Input:
{json.dumps(question, ensure_ascii=False, indent=2)}"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )

    raw = response.choices[0].message.content.strip()
    # נקה markdown אם יש
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)


def save_excel(he_questions: list, ar_questions: list, output_path: str):
    """שומר קובץ Excel עם עברית, ערבית ועמודת תיקון."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "תרגום"

    # עיצוב כותרות
    headers = [
        "מספר שאלה", "נושא עברית", "נושא ערבית",
        "טקסט עברית", "טקסט ערבית",
        "תשובה נכונה עברית", "תשובה נכונה ערבית",
        "כל התשובות עברית", "כל התשובות ערבית",
        "תיקון"
    ]
    col_widths = [12, 18, 18, 30, 30, 20, 20, 35, 35, 30]

    header_fill = PatternFill("solid", fgColor="EEEDFE")
    fix_fill = PatternFill("solid", fgColor="FFF3CD")
    header_font = Font(bold=True, color="3C3489")
    fix_font = Font(bold=True, color="856404")

    for col, (h, w) in enumerate(zip(headers, col_widths), 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = fix_fill if h == "תיקון" else header_fill
        cell.font = fix_font if h == "תיקון" else header_font
        cell.alignment = Alignment(horizontal="right", vertical="center")
        ws.column_dimensions[cell.column_letter].width = w

    ws.row_dimensions[1].height = 20

    # מילוי שורות
    for i, (hq, aq) in enumerate(zip(he_questions, ar_questions), 2):
        he_ans = hq.get("options", [""])[hq.get("answer", 0)]
        ar_ans = aq.get("options", [""])[aq.get("answer", 0)]

        row = [
            i - 1,
            hq.get("topic", ""),
            aq.get("topic", ""),
            hq.get("text", ""),
            aq.get("text", ""),
            he_ans,
            ar_ans,
            " | ".join(hq.get("options", [])),
            " | ".join(aq.get("options", [])),
            ""  # עמודת תיקון — ריקה
        ]

        for col, val in enumerate(row, 1):
            cell = ws.cell(row=i, column=col, value=val)
            cell.alignment = Alignment(horizontal="right", vertical="top", wrap_text=True)

        ws.row_dimensions[i].height = 40

    # הקפאת שורת כותרות
    ws.freeze_panes = "A2"

    wb.save(output_path)


def main():
    if len(sys.argv) < 2:
        print("שימוש: python3 translate_questions.py <קובץ_json>")
        print("דוגמה: python3 translate_questions.py while_level01.json")
        sys.exit(1)

    if not API_KEY:
        print("שגיאה: לא הוגדר OPENAI_API_KEY")
        print("הרץ: export OPENAI_API_KEY='sk-...'")
        print("או הכנס את ה-key ישירות בשורה 25 בקוד")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    if not input_path.exists():
        print(f"שגיאה: הקובץ '{input_path}' לא נמצא")
        sys.exit(1)

    # טעינת JSON
    with open(input_path, encoding="utf-8") as f:
        data = json.load(f)

    he_questions = data.get("questionsHe") or data.get("questions") or data
    if not isinstance(he_questions, list) or not he_questions:
        print("שגיאה: לא נמצאו שאלות בקובץ")
        sys.exit(1)

    print(f"נטענו {len(he_questions)} שאלות מ-{input_path.name}")

    client = OpenAI(api_key=API_KEY)
    ar_questions = []

    for i, q in enumerate(he_questions, 1):
        print(f"מתרגם שאלה {i}/{len(he_questions)}...", end=" ", flush=True)
        try:
            ar_q = translate_question(client, q)
            ar_questions.append(ar_q)
            print("✓")
        except Exception as e:
            print(f"✗ שגיאה: {e}")
            sys.exit(1)

    # שמירת קבצים
    base = input_path.stem
    json_out = input_path.parent / f"{base}_ar.json"
    excel_out = input_path.parent / f"{base}_review.xlsx"

    with open(json_out, "w", encoding="utf-8") as f:
        json.dump({"questionsAr": ar_questions}, f, ensure_ascii=False, indent=2)

    save_excel(he_questions, ar_questions, str(excel_out))

    print(f"\nהושלם בהצלחה!")
    print(f"  JSON ערבית: {json_out}")
    print(f"  Excel לבדיקה: {excel_out}")


if __name__ == "__main__":
    main()
