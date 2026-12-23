# Sample chapter 4.7 for the regression test of tools/writing4 (fictional exercises):
# given classes (given/), a composite story class, a focused question that completes a
# constructor, and a focused question that corrects a method.
CHAPTER = dict(
    keyword="sample",
    chapter="4.7",
    topic_he="מחלקה מורכבת",
    topic_en="A Composite Class",
)

EX = [
    dict(
        cls="Ticket", story="Ticket", level=2, given=["Seat"],
        given_show={"Seat": ["Seat(int, int)", "getRow()", "toString()"]},
        title_he="כרטיס להצגה", title_en="Ticket",
        represents_he="כרטיס להצגה באולם", represents_en="a ticket to a show in a hall",
        desc_he='לכרטיס יש מושב (עצם מהמחלקה <code dir="ltr">Seat</code>) ומחיר.',
        desc_en="A ticket has a seat (an object of the class Seat) and a price.",
        reqs_he=["הגדירו את התכונות.",
                 "בנאי שמקבל מושב ומחיר.",
                 'השיטות <code dir="ltr">getSeat</code> ו- <code dir="ltr">getPrice</code>.',
                 'השיטה <code dir="ltr">toString</code>, שמחזירה מחרוזת כמו <code dir="ltr">row 5 seat 12 price 80</code>.'],
        reqs_en=["Define the fields.",
                 "A constructor that gets a seat and a price.",
                 "The methods getSeat and getPrice.",
                 "The method toString, which returns a string such as: row 5 seat 12 price 80"],
        steps=["Seat s = new Seat(5, 12)",
               "Ticket t = new Ticket(s, 80)",
               ("t.getPrice()", "80"),
               ("t.toString()", '"row 5 seat 12 price 80"'),
               ("t.getSeat().getRow()", "5"),
               "Ticket t2 = new Ticket(new Seat(1, 3), 50)",
               ("t2.getPrice()", "50"),
               ("t.getPrice()", "80")],
        examples=[0, 1, 2, 3],
    ),
    dict(
        cls="Frame", level=1, focused=True, given=["Point"],
        title_he="מסגרת", title_en="Frame",
        represents_he="מסגרת מלבנית על המסך", represents_en="a rectangular frame on the screen",
        desc_he='המסגרת נקבעת לפי שתי נקודות (עצמים מהמחלקה <code dir="ltr">Point</code>): הפינה השמאלית '
                "העליונה והפינה הימנית התחתונה.",
        desc_en="The frame is set by two points (objects of the class Point): the top left corner and the "
                "bottom right corner.",
        reqs_he=["הבנאי, שמקבל את שתי הפינות ושומר אותן בתכונות."],
        reqs_en=["The constructor, which gets the two corners and keeps them in the fields."],
        steps=["Frame f = new Frame(new Point(1, 2), new Point(7, 10))",
               ("f.width()", "6"),
               ("f.height()", "8"),
               "Frame g = new Frame(new Point(0, 0), new Point(2, 2))",
               ("g.width()", "2"),
               ("f.width()", "6")],
        examples=[0, 1, 2],
    ),
    dict(
        cls="Segment", level=1, focused=True, given=["Point"],
        given_show={"Point": ["Point(int, int)", "getX()", "getY()"]},
        changed={"midpoint()": "this method returns the wrong point - correct it"},
        title_he="קטע", title_en="Segment",
        represents_he="קטע בין שתי נקודות", represents_en="a segment between two points",
        desc_he='הקטע נקבע לפי נקודת התחלה ונקודת סיום (עצמים מהמחלקה <code dir="ltr">Point</code>).',
        desc_en="The segment is set by a start point and an end point (objects of the class Point).",
        reqs_he=['השיטה <code dir="ltr">midpoint</code> צריכה להחזיר את הנקודה שבמרכז הקטע, אבל היא מחזירה נקודה '
                 "אחרת."],
        reqs_en=["The method midpoint should return the point in the middle of the segment, but it returns "
                 "another point."],
        steps=["Segment s = new Segment(new Point(0, 0), new Point(4, 10))",
               ("s.midpoint().getX()", "2"),
               ("s.midpoint().getY()", "5"),
               "Segment s2 = new Segment(new Point(6, 6), new Point(6, 6))",
               ("s2.midpoint().getX()", "6"),
               ("s.midpoint().getX()", "2")],
        examples=[0, 1, 2],
    ),
]
