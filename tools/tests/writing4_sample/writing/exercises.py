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
        text_he="""<p>מושב באולם מזוהה לפי מספר שורה ומספר מושב בשורה.</p>
<p>השלימו את הבנאי ואת השיטה <code dir="ltr">toString</code> במחלקה <code dir="ltr">Seat</code>.</p>""",
        jd="""A seat in a hall has a row number and a seat number in the row.

Complete the constructor and the method toString.""",
        steps=["Seat s1 = new Seat(5, 12)",
               ("s1.toString()", '"row 5 seat 12"'),
               "Seat s2 = new Seat(1, 3)",
               ("s2.toString()", '"row 1 seat 3"'),
               ("s1 == s2", "false")],
        examples=[0, 1],
    ),
    dict(
        cls="Kiln", level=2,
        title_he="תנור קרמיקה", title_en="Kiln",
        text_he="""<p>לתנור קרמיקה יש דגם וטמפרטורה. כשהטמפרטורה היא המקסימלית, התיאור מסתיים
ב-<code dir="ltr">(max)</code>.</p>
<p>הגדירו את התכונות והשלימו את הבנאי ואת <code dir="ltr">toString</code>.
השיטה <code dir="ltr">hotter</code> מחזירה תנור חדש מאותו דגם, חם יותר במספר המעלות שהתקבל, אבל לא יותר
מהטמפרטורה המקסימלית. התנור המקורי לא משתנה.</p>""",
        jd="""A kiln has a model and a temperature. At the maximal temperature the description
ends with (max).

Define the fields and complete the constructor and toString.
hotter returns a new kiln of the same model, hotter by the given degrees but not above
the maximal temperature. The original kiln does not change.""",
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
        text_he="""<p>כתבו את המחלקה <code dir="ltr">Quill</code>: לנוצה יש צבע דיו (מחרוזת) וסוג חוד (תו).</p>""",
        jd="""Write the class Quill: a quill has an ink colour (a string) and a nib (a char).""",
        steps=['Quill q1 = new Quill("blue", \'F\')',
               ("q1.toString()", '"Quill [F] \\"blue\\""')],
        examples=[0, 1],
    ),
]
