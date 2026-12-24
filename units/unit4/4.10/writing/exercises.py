# Chapter 4.10 — Composite object relations: the writing exercises (tools/writing4/build.py).
# Four story questions (relations added to the composite classes of 4.9) and three focused questions.
# Stage A: the focused questions. The story questions come after the classes of 4.9 arrive.
# The base classes are final: Point, Card from 4.8/stories (with a copy constructor), Version from 4.6/stories.
CHAPTER = dict(
    keyword="compositeRelations",
    chapter="4.10",
    topic_he="יחסים בין אובייקטים מורכבים",
    topic_en="Composite object relations",
    forbidden=["overlap", "difference", "getEndTime"],
)


def c(code):
    return f'<code dir="ltr">{code}</code>'


SHOW = {
    "Point": ["Point(int, int)", "toString()", "equals(Point)"],
    "Version": ["Version(int, int, int)", "toString()", "equals(Version)", "isNewerThan(Version)"],
    "Card": ["Card(int, char)", "toString()", "equals(Card)"],
}


def given(cls):
    return dict(given=[cls], given_show={cls: SHOW[cls]})


EX = [
    # ── level 1 ──
    dict(
        cls="MapPin", level=1, focused=True, **given("Point"),
        changed={"equals(MapPin)": "this method does not work as required"},
        title_he="סימון על מפה", title_en="MapPin",
        represents_he="סימון של מקום על מפה", represents_en="a pin that marks a place on a map",
        desc_he=f"לסימון יש שם ומקום על המפה (אובייקט מהמחלקה {c('Point')}). המחלקה {c('MapPin')} כתובה, אבל "
                f"השיטה {c('equals')} לא עובדת כנדרש: לפעמים היא מחזירה {c('false')} לשני סימונים עם אותו שם ואותו "
                "מקום.",
        desc_en="A pin has a name and a place on the map (an object of the class Point). The class MapPin is "
                "written, but the method equals does not work as required: sometimes it returns false for two pins "
                "with the same name and the same place.",
        reqs_he=[f"השיטה {c('equals')} צריכה להחזיר {c('true')} כששני הסימונים זהים בשם ובמקום, ו- {c('false')} "
                 "אחרת.",
                 "יש בשיטה שתי טעויות. מצאו אותן ותקנו אותן. אל תשנו את שאר המחלקה."],
        reqs_en=["The method equals should return true when the two pins have the same name and the same place, "
                 "and false otherwise.",
                 "The method has two mistakes. Find them and correct them. Do not change the rest of the class."],
        steps=['MapPin p1 = new MapPin("Cafe", 30, 45)',
               'String part = "Ca"',
               'MapPin p2 = new MapPin(part + "fe", 30, 45)',
               ("p2.toString()", '"Cafe at (30, 45)"'),
               ("p1.equals(p2)", "true"),
               ("p2.equals(p1)", "true"),
               'MapPin p3 = new MapPin("Park", 30, 45)',
               ("p1.equals(p3)", "false"),
               'MapPin p4 = new MapPin("Cafe", 31, 45)',
               ("p1.equals(p4)", "false"),
               'MapPin p5 = new MapPin("Cafe", 30, 46)',
               ("p1.equals(p5)", "false"),
               ("p1.equals(p1)", "true"),
               ("p1.toString()", '"Cafe at (30, 45)"')],
        examples=list(range(8)),
    ),
    # ── level 2 ──
    dict(
        cls="Firmware", level=2, focused=True, **given("Version"),
        title_he="קושחה של מכשיר", title_en="Firmware",
        represents_he="קושחה (התוכנה הפנימית) של מכשיר", represents_en="the firmware (the inner software) of a device",
        desc_he=f"לקושחה יש שם מכשיר וגרסה (אובייקט מהמחלקה {c('Version')}). המחלקה {c('Firmware')} כתובה, כולל "
                "השיטה " + c("equals") + ". חסרות בה שתי שיטות יחס, שמשוות רק את הגרסאות, גם כשהמכשירים שונים.",
        desc_en="A firmware has the name of a device and a version (an object of the class Version). The class "
                "Firmware is written, including the method equals. Two relation methods are missing. They compare "
                "only the versions, also when the devices are different.",
        reqs_he=[f"הוסיפו את השיטה {c('newerThan')}, שמחזירה {c('true')} אם הגרסה של הקושחה הנוכחית חדשה יותר "
                 f"מהגרסה של הקושחה {c('other')}. היעזרו בשיטה {c('isNewerThan')} של {c('Version')}.",
                 f"הוסיפו את השיטה {c('olderThan')}, שמחזירה {c('true')} אם הגרסה של הקושחה הנוכחית ישנה יותר. "
                 f"היעזרו בשיטה {c('newerThan')} שכתבתם."],
        reqs_en=["Add the method newerThan, which returns true if the version of this firmware is newer than the "
                 "version of the firmware other. Use the method isNewerThan of Version.",
                 "Add the method olderThan, which returns true if the version of this firmware is older. Use the "
                 "method newerThan that you wrote."],
        steps=['Firmware f1 = new Firmware("Router", 2, 4, 1)',
               'Firmware f2 = new Firmware("Router", 2, 10, 0)',
               ("f2.newerThan(f1)", "true"),
               ("f1.newerThan(f2)", "false"),
               ("f1.olderThan(f2)", "true"),
               ("f2.olderThan(f1)", "false"),
               'Firmware f3 = new Firmware("Camera", 2, 4, 1)',
               ("f1.newerThan(f3)", "false"),
               ("f1.olderThan(f3)", "false"),
               'Firmware f4 = new Firmware("Camera", 3, 0, 0)',
               ("f4.newerThan(f2)", "true"),
               ("f2.olderThan(f4)", "true"),
               ("f4.olderThan(f2)", "false"),
               'Firmware f5 = new Firmware("Router", 2, 4, 2)',
               ("f5.newerThan(f1)", "true"),
               ("f1.olderThan(f5)", "true"),
               ("f1.toString()", '"Router 2.4.1"')],
        examples=list(range(9)),
    ),
    # ── level 3 ──
    dict(
        cls="CardPair", level=3, focused=True, **given("Card"),
        title_he="זוג קלפים", title_en="CardPair",
        represents_he="שני קלפים שבידי שחקן", represents_en="two cards in the hand of a player",
        desc_he=f"לזוג יש שם שחקן, קלף ראשון וקלף שני (שניהם אובייקטים מהמחלקה {c('Card')}). המחלקה {c('CardPair')} "
                "כתובה, וחסרות בה שתי שיטות יחס.",
        desc_en="A pair has the name of a player, a first card and a second card (both objects of the class Card). "
                "The class CardPair is written, and two relation methods are missing.",
        reqs_he=[f"השיטה {c('equals')} מחזירה {c('true')} אם לשני הזוגות אותו שחקן, אותו קלף ראשון ואותו קלף שני.",
                 f"השיטה {c('sameCards')} מחזירה {c('true')} אם בשני הזוגות אותם שני קלפים, באותו סדר או בסדר "
                 "הפוך. השחקן לא משנה."],
        reqs_en=["The method equals returns true if the two pairs have the same player, the same first card and "
                 "the same second card.",
                 "The method sameCards returns true if the two pairs have the same two cards, in the same order or "
                 "in the opposite order. The player does not matter."],
        steps=["CardPair c1 = new CardPair(\"Dana\", 12, 'H', 7, 'S')",
               'String part = "Da"',
               "CardPair c2 = new CardPair(part + \"na\", 12, 'H', 7, 'S')",
               ("c1.equals(c2)", "true"),
               "CardPair c3 = new CardPair(\"Dana\", 7, 'S', 12, 'H')",
               ("c3.toString()", '"Dana: 7 of S, Q of H"'),
               ("c1.equals(c3)", "false"),
               ("c1.sameCards(c3)", "true"),
               "CardPair c4 = new CardPair(\"Omer\", 12, 'H', 7, 'S')",
               ("c1.equals(c4)", "false"),
               ("c4.sameCards(c1)", "true"),
               "CardPair c5 = new CardPair(\"Dana\", 11, 'H', 7, 'S')",
               ("c1.equals(c5)", "false"),
               ("c1.sameCards(c5)", "false"),
               "CardPair c6 = new CardPair(\"Dana\", 12, 'D', 7, 'S')",
               ("c1.equals(c6)", "false"),
               ("c1.sameCards(c6)", "false"),
               "CardPair c7 = new CardPair(\"Dana\", 12, 'H', 6, 'S')",
               ("c1.equals(c7)", "false"),
               ("c3.sameCards(c7)", "false"),
               "CardPair c8 = new CardPair(\"Dana\", 12, 'H', 7, 'C')",
               ("c1.equals(c8)", "false"),
               ("c8.sameCards(c3)", "false"),
               "CardPair c9 = new CardPair(\"Noa\", 7, 'H', 7, 'H')",
               "CardPair c10 = new CardPair(\"Noa\", 7, 'H', 2, 'S')",
               ("c9.sameCards(c10)", "false"),
               ("c10.sameCards(c9)", "false"),
               ("c9.sameCards(c9)", "true"),
               ("c2.equals(c1)", "true")],
        examples=list(range(11)),
    ),
]
