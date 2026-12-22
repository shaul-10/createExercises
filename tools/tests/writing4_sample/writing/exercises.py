# Sample chapter for the regression test of tools/writing4 (fictional exercises).
CHAPTER = dict(
    keyword="sample",
    chapter="4.1",
    topic_he="מחלקות ואובייקטים",
    topic_en="Classes and Objects",
    forbidden=["equals", "this"],   # this: the skeleton may use it, the solution not
    forbidden_re=[r"\bget[A-Z]", r"\bset[A-Z]"],   # no getters or setters yet
)

EX = [
    dict(
        cls="Seat", story="Seat", level=1,
        title_he="מושב באולם", title_en="Seat",
        represents_he="מושב באולם תיאטרון", represents_en="a seat in a theatre hall",
        desc_he="מושב מזוהה לפי מספר שורה ומספר מושב בשורה.",
        desc_en="A seat has a row number and a seat number in the row.",
        reqs_he=["בנאי שמקבל את מספר השורה ואת מספר המושב.",
                 'השיטה <code dir="ltr">toString</code>, שמחזירה מחרוזת כמו <code dir="ltr">row 5 seat 12</code>.'],
        reqs_en=["A constructor that gets the row number and the seat number.",
                 "The method toString, which returns a string such as: row 5 seat 12"],
        steps=["Seat s1 = new Seat(5, 12)",
               ("s1.toString()", '"row 5 seat 12"'),
               "Seat s2 = new Seat(1, 3)",
               ("s2.toString()", '"row 1 seat 3"'),
               ("s1 == s2", "false"),
               ("s1.toString()", '"row 5 seat 12"')],
        examples=[0, 1],
    ),
    dict(
        cls="Kiln", level=2,
        title_he="תנור קרמיקה", title_en="Kiln",
        represents_he="תנור קרמיקה", represents_en="a ceramics kiln",
        desc_he="""לתנור יש דגם וטמפרטורה. כשהטמפרטורה היא המקסימלית, התיאור מסתיים
ב-<code dir="ltr">(max)</code>.""",
        desc_en="A kiln has a model and a temperature. At the maximal temperature the description ends with (max).",
        reqs_he=["הגדירו את התכונות.",
                 "בנאי שמקבל דגם וטמפרטורה.",
                 'השיטה <code dir="ltr">toString</code>.',
                 'השיטה <code dir="ltr">hotter</code>, שמחזירה תנור חדש מאותו דגם, חם יותר במספר המעלות שהתקבל, '
                 "אבל לא יותר מהטמפרטורה המקסימלית. התנור המקורי לא משתנה."],
        reqs_en=["Define the fields.",
                 "A constructor that gets a model and a temperature.",
                 "The method toString.",
                 "The method hotter, which returns a new kiln of the same model, hotter by the given degrees "
                 "but not above the maximal temperature. The original kiln does not change."],
        steps=['Kiln k1 = new Kiln("K10", 900)',
               ("k1.toString()", '"K10 900C"'),
               'Kiln k2 = new Kiln("Pro", Kiln.MAX_TEMP)',
               ("k2.toString()", '"Pro 1300C (max)"'),
               "Kiln k3 = k1.hotter(100)",
               ("k3.toString()", '"K10 1000C"'),
               ("k1.toString()", '"K10 900C"'),
               ("k1.hotter(500).toString()", '"K10 1300C (max)"')],
        examples=[0, 1, 2, 3],
        helpers=False,
    ),
    dict(
        cls="Quill", level=3,
        title_he="נוצת כתיבה", title_en="Quill",
        represents_he="נוצת כתיבה", represents_en="a writing quill",
        desc_he="לנוצה יש צבע דיו (מחרוזת) וסוג חוד (תו).",
        desc_en="A quill has an ink colour (a string) and a nib (a char).",
        reqs_he=["בנאי שמקבל צבע דיו וסוג חוד.",
                 'השיטה <code dir="ltr">toString</code>, לפי הדוגמה.'],
        reqs_en=["A constructor that gets an ink colour and a nib.",
                 "The method toString, as in the example."],
        steps=['Quill q1 = new Quill("blue", \'F\')',
               ("q1.toString()", '"Quill [F] \\"blue\\""'),
               'Quill q2 = new Quill("red", \'M\')',
               ("q1.toString()", '"Quill [F] \\"blue\\""')],
        examples=[0, 1],
    ),
]
