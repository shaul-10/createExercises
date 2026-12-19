# Sample chapter 4.6 for the regression test of tools/writing4: JavaDoc exercises.
# prev/Seat.java is the Seat handed over by the 4.2 sample (toString already has JavaDoc).
CHAPTER = dict(
    keyword="sample",
    chapter="4.6",
    topic_he="ממשק משתמש API",
    topic_en="API",
    forbidden=["equals", "this"],
)

EX = [
    dict(
        cls="Seat", story="Seat", level=1, javadoc=True,
        title_he="מושב באולם – תיעוד", title_en="Seat – documentation",
        text_he="""<p>כתבו הערות תיעוד למחלקה <code dir="ltr">Seat</code>: למחלקה עצמה, לקבועים, לבנאי
ולכל שיטה ציבורית שאין לה עדיין הערת תיעוד.</p>""",
        jd="""Write JavaDoc comments for the class Seat: the class itself, the constants, the
constructor and every public method that has no JavaDoc comment yet.""",
        steps=["Seat s1 = new Seat(5, 12)",
               ("s1.getRow()", "5")],
        examples=[0, 1],
    ),
    dict(
        cls="Lamp", level=1, javadoc=True,
        title_he="מנורה", title_en="Lamp",
        text_he="""<p>למנורה יש רמת עוצמה, בין 0 לרמה המקסימלית (10). רמה מחוץ לטווח נשמרת כ-0.</p>
<p>השלימו את הבנאי ואת השיטה שמחזירה את הרמה, וכתבו הערות תיעוד למחלקה, לקבוע, לבנאי ולשיטה.</p>""",
        jd="""A lamp has a brightness level, from 0 to the maximal level (10). A level out of
range is kept as 0.

Complete the constructor and the method that returns the level, and write JavaDoc
comments for the class, the constant, the constructor and the method.""",
        steps=["Lamp a = new Lamp(7)",
               ("a.getLevel()", "7"),
               "Lamp b = new Lamp(12)",
               ("b.getLevel()", "0")],
        examples=[0, 1, 2, 3],
    ),
]
