# Sample chapter 4.8 for the regression test of tools/writing4 (fictional exercises): a story
# question in which the student also writes a copy constructor in the base class (base), and one
# whose given base class has a new member since the last chapter (given_new).
# handed_over/Money.java: what the chapter before hands over (the test copies it to 4.7/stories).
CHAPTER = dict(
    keyword="sample",
    chapter="4.8",
    topic_he="שיטות אחזור",
    topic_en="Getters",
    forbidden=["equals"],     # in the old part of Seat it stays; what the student writes is checked
)

EX = [
    dict(
        cls="Ticket", story="Ticket", level=1, base="Seat",
        title_he="כרטיס להצגה", title_en="Ticket",
        represents_he="כרטיס להצגה באולם", represents_en="a ticket to a show in a hall",
        desc_he='לכרטיס יש מושב (עצם מהמחלקה <code dir="ltr">Seat</code>) ומחיר.',
        desc_en="A ticket has a seat (an object of the class Seat) and a price.",
        reqs_he=['הוסיפו למחלקה <code dir="ltr">Seat</code> בנאי העתקה.',
                 'השיטה <code dir="ltr">getSeat</code>, שמחזירה עותק של המושב.',
                 'השיטה <code dir="ltr">getPrice</code>.'],
        reqs_en=["Add a copy constructor to the class Seat.",
                 "The method getSeat, which returns a copy of the seat.",
                 "The method getPrice."],
        steps=["Ticket t1 = new Ticket(5, 12, 80)",
               "Seat s = t1.getSeat()",
               ("s.toString()", '"row 5 seat 12"'),
               ("t1.getPrice()", "80"),
               ("s.equals(t1.getSeat())", "true"),
               ("t1.getSeat() == t1.getSeat()", "false"),
               "s.setRow(9)",
               ("s.toString()", '"row 9 seat 12"'),
               ("t1.toString()", '"row 5 seat 12 price 80"'),
               "Ticket t2 = new Ticket(1, 3, 50)",
               ("t2.getPrice()", "50"),
               ("t1.getPrice()", "80")],
        examples=[0, 1, 2, 6, 7, 8],
    ),
    dict(
        cls="Product", story="Product", level=2, given=["Money"], given_new={"Money": ["Money(Money)"]},
        title_he="מוצר בחנות", title_en="Product",
        represents_he="מוצר בחנות", represents_en="a product in a shop",
        desc_he='למוצר יש שם ומחיר (עצם מהמחלקה <code dir="ltr">Money</code>). למחלקה '
                '<code dir="ltr">Money</code> נוסף בנאי העתקה.',
        desc_en="A product has a name and a price (an object of the class Money). The class Money now has a "
                "copy constructor.",
        reqs_he=['השיטה <code dir="ltr">getPrice</code>, שמחזירה עותק של המחיר.'],
        reqs_en=["The method getPrice, which returns a copy of the price."],
        steps=['Product p1 = new Product("Milk", 6, 90)',
               "Money m = p1.getPrice()",
               ("m.toString()", '"6 shekels 90"'),
               "m.setShekels(9)",
               ("p1.toString()", '"Milk: 6 shekels 90"'),
               'Product p2 = new Product("Bread", 8, 50)',
               ("p2.getPrice().toString()", '"8 shekels 50"'),
               ("p1.getPrice().toString()", '"6 shekels 90"')],
        examples=[0, 1, 2, 3, 4],
    ),
]
