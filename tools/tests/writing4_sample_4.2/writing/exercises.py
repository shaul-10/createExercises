# Sample chapter 4.2 for the regression test of tools/writing4: a continuation question.
# prev/Seat.java is the Seat of the 4.1 sample, handed over (as from ../stories of 4.1).
CHAPTER = dict(
    keyword="sample",
    chapter="4.2",
    topic_he="חוקיות, getters ו-setters",
    topic_en="Validity, getters and setters",
    forbidden=["equals"],
    forbidden_re=[r"\bbefore[A-Z]?\w*\s*\("],
)

EX = [
    dict(
        cls="Seat", story="Seat", level=1,
        changed={"Seat(int, int)": "add the validity check"},
        helpers="declare",
        title_he="מושב באולם – שורה", title_en="Seat – row",
        represents_he="מושב באולם תיאטרון", represents_en="a seat in a theatre hall",
        desc_he="", desc_en="",
        reqs_he=["הוסיפו קבועים לטווח השורות (1 עד 30) ולשורת ברירת המחדל (1).",
                 "עדכנו את הבנאי: שורה מחוץ לטווח נשמרת כשורת ברירת המחדל.",
                 "הוסיפו שיטה שמחזירה את השורה.",
                 "הוסיפו שיטה שמשנה את השורה רק כשהערך בטווח."],
        reqs_en=["Add constants for the range of rows (1 to 30) and for the default row (1).",
                 "Update the constructor: a row out of range is kept as the default row.",
                 "Add a getter for the row.",
                 "Add a setter that changes the row only when the value is in range."],
        steps=["Seat s1 = new Seat(5, 12)",
               ("s1.getRow()", "5"),
               "s1.setRow(7)",
               ("s1.getRow()", "7"),
               "s1.setRow(40)",
               ("s1.getRow()", "7"),
               ("s1.toString()", '"row 7 seat 12"'),
               "Seat s2 = new Seat(40, 3)",
               ("s2.getRow()", "1"),
               ("s1.getRow()", "7")],
        examples=[0, 1, 2, 3],
    ),
]
