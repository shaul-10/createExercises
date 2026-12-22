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
        represents_he="מושב באולם תיאטרון", represents_en="a seat in a theatre hall",
        desc_he="", desc_en="",
        reqs_he=["הערת תיעוד למחלקה עצמה.",
                 "הערות תיעוד לקבועים ולבנאי.",
                 "הערת תיעוד לכל שיטה ציבורית שאין לה עדיין הערת תיעוד."],
        reqs_en=["A JavaDoc comment for the class itself.",
                 "JavaDoc comments for the constants and the constructor.",
                 "A JavaDoc comment for every public method that has none yet."],
        steps=["Seat s1 = new Seat(5, 12)",
               ("s1.getRow()", "5"),
               "Seat s2 = new Seat(9, 1)",
               ("s1.getRow()", "5")],
        examples=[0, 1],
    ),
    dict(
        cls="Lamp", level=1, javadoc=True,
        title_he="מנורה", title_en="Lamp",
        represents_he="מנורה", represents_en="a lamp",
        desc_he="למנורה יש רמת עוצמה, בין 0 לרמה המקסימלית (10). רמה מחוץ לטווח נשמרת כ-0.",
        desc_en="A lamp has a brightness level, from 0 to the maximal level (10). A level out of range is kept as 0.",
        reqs_he=["בנאי שמקבל את הרמה.", "שיטה שמחזירה את הרמה.",
                 "הערות תיעוד למחלקה, לקבוע, לבנאי ולשיטה."],
        reqs_en=["A constructor that gets the level.", "A method that returns the level.",
                 "JavaDoc comments for the class, the constant, the constructor and the method."],
        steps=["Lamp a = new Lamp(7)",
               ("a.getLevel()", "7"),
               "Lamp b = new Lamp(12)",
               ("b.getLevel()", "0"),
               ("a.getLevel()", "7")],
        examples=[0, 1, 2, 3],
    ),
]
