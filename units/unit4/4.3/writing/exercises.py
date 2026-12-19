# Chapter 4.3 — Comparing Objects: the writing exercises (tools/writing4/build.py).
# Stage A: the independent exercises. The story continuations come in stage B.
# equals in the style of the slides: public boolean equals(<Class> other), if/else with
# return true / return false (no shortened boolean return, no this — chapter 4.4).
CHAPTER = dict(
    keyword="objectEquality",
    chapter="4.3",
    topic_he="השוואה בין אובייקטים",
    topic_en="Comparing Objects",
    forbidden=["this"],
    # a shortened boolean return (return a == b;) belongs to 4.4
    forbidden_re=[r"\breturn\s+[^;\n]*(==|!=|&&|\|\||<|>)"],
)

EQ_HE = """<p>שני אובייקטים שווים כשהתוכן שלהם שווה. מחרוזת משווים בשיטה <code dir="ltr">equals</code>
של <code dir="ltr">String</code>, ולא ב-<code dir="ltr">==</code>.</p>"""

EX = [
    # ── level 1: fields and declarations given ──
    dict(
        cls="Stamp", level=1, helpers=True,
        title_he="בול", title_en="Stamp",
        text_he="""<p>לבול יש ארץ וערך. הערך הוא מספר שלם בין 1 ל-100, ובבקשה לא חוקית הוא מקבל את ברירת
המחדל 1.</p>
<p>השלימו את הבנאי, את שתי שיטות האחזור ואת השיטה <code dir="ltr">equals</code>. שני בולים שווים
כשהארץ והערך שלהם שווים.</p>""" + EQ_HE,
        jd="""A stamp has a country and a value. The value is a whole number from 1 to 100;
a value out of range becomes the default 1.

Complete the constructor, the two getters and equals.
Two stamps are equal when their country and their value are equal.""",
        steps=['Stamp s1 = new Stamp("Israel", 5)',
               ("s1.getCountry()", '"Israel"'),
               ("s1.getValue()", "5"),
               'Stamp s2 = new Stamp("Israel", 5)',
               ("s1.equals(s2)", "true"),
               ("(s1 == s2)", "false"),
               'Stamp s3 = new Stamp("France", 5)',
               ("s1.equals(s3)", "false"),
               'Stamp s4 = new Stamp("Israel", 8)',
               ("s1.equals(s4)", "false"),
               'Stamp s5 = new Stamp("Israel", 150)',
               ("s5.getValue()", "1"),
               'Stamp s6 = new Stamp("Israel", 100)',
               ("s6.getValue()", "100")],
        examples=[0, 3, 4, 5, 6, 7],
    ),
    dict(
        cls="Dice", level=1, helpers=True,
        title_he="קובייה", title_en="Dice",
        text_he="""<p>לקובייה במשחק יש מספר פאות וצבע. מספר הפאות בין 4 ל-20, ובבקשה לא חוקית הקובייה
מקבלת 6 פאות.</p>
<p>השלימו את הבנאי, את שיטות האחזור ואת <code dir="ltr">equals</code>. שתי קוביות שוות כשמספר
הפאות והצבע שלהן שווים.</p>""" + EQ_HE,
        jd="""A game dice has a number of faces and a color. The number of faces is from 4 to 20;
a value out of range gives a dice with 6 faces.

Complete the constructor, the getters and equals.
Two dice are equal when their number of faces and their color are equal.""",
        steps=['Dice d1 = new Dice(6, "red")',
               ("d1.getFaces()", "6"),
               ("d1.getColor()", '"red"'),
               'Dice d2 = new Dice(30, "red")',
               ("d2.getFaces()", "6"),
               ("d1.equals(d2)", "true"),
               'Dice d3 = new Dice(6, "blue")',
               ("d1.equals(d3)", "false"),
               'Dice d4 = new Dice(12, "red")',
               ("d1.equals(d4)", "false"),
               'Dice d5 = new Dice(4, "white")',
               ("d5.getFaces()", "4"),
               'Dice d6 = new Dice(20, "white")',
               ("d6.getFaces()", "20"),
               'Dice d7 = new Dice(3, "white")',
               ("d7.getFaces()", "6")],
        examples=[0, 3, 4, 5, 6, 7],
    ),

    # ── level 2: declarations given, the student chooses the fields ──
    dict(
        cls="Bouquet", level=2,
        title_he="זר פרחים", title_en="Bouquet",
        text_he="""<p>לזר פרחים יש סוג פרח, מספר גבעולים, והאם הוא עטוף (<code dir="ltr">boolean</code>).
מספר הגבעולים בין 1 ל-50. בבנאי, בקשה לא חוקית נותנת 12 גבעולים. השיטה
<code dir="ltr">setStems</code> מתעלמת מבקשה לא חוקית.</p>
<p>הגדירו את התכונות, והשלימו את הבנאי, את השיטות ואת <code dir="ltr">equals</code>. שני זרים שווים
כששלוש התכונות שלהם שוות.</p>""" + EQ_HE + """
<p>בדוגמה, <code dir="ltr">b6</code> ו-<code dir="ltr">b1</code> מצביעים על אותו זר, ולכן שינוי דרך
<code dir="ltr">b6</code> נראה גם דרך <code dir="ltr">b1</code>.</p>""",
        jd="""A bouquet has a flower type, a number of stems and whether it is wrapped (boolean).
The number of stems is from 1 to 50. In the constructor a value out of range gives 12
stems; setStems ignores a value out of range.

Define the fields, and complete the constructor, the methods and equals.
Two bouquets are equal when all three fields are equal.""",
        steps=['Bouquet b1 = new Bouquet("rose", 12, true)',
               'Bouquet b2 = new Bouquet("rose", 12, true)',
               ("b1.equals(b2)", "true"),
               'Bouquet b3 = new Bouquet("tulip", 12, true)',
               ("b1.equals(b3)", "false"),
               'Bouquet b4 = new Bouquet("rose", 24, true)',
               ("b1.equals(b4)", "false"),
               'Bouquet b5 = new Bouquet("rose", 12, false)',
               ("b1.equals(b5)", "false"),
               ("b5.getWrapped()", "false"),
               "Bouquet b6 = b1",
               "b6.setStems(20)",
               ("b1.getStems()", "20"),
               ("b1.equals(b2)", "false"),
               "b1.setStems(60)",
               ("b1.getStems()", "20"),
               'Bouquet b7 = new Bouquet("lily", 0, false)',
               ("b7.getStems()", "12"),
               ("b7.getFlower()", '"lily"')],
        examples=[0, 1, 2, 10, 11, 12, 13],
    ),
    dict(
        cls="Rug", level=2,
        title_he="שטיח", title_en="Rug",
        text_he="""<p>לשטיח יש רוחב ואורך בסנטימטרים, וצבע. הרוחב והאורך בין 50 ל-400, ובבקשה לא חוקית
הם מקבלים 100.</p>
<p>הגדירו את התכונות, והשלימו את הבנאי, את שיטות האחזור ושתי שיטות השוואה:</p>
<ul>
<li><code dir="ltr">equals</code> — שני שטיחים שווים כשהרוחב, האורך והצבע שלהם שווים.</li>
<li><code dir="ltr">sameSize</code> — שני שטיחים באותו גודל כשהרוחב והאורך שלהם שווים, בלי קשר לצבע.</li>
</ul>""" + EQ_HE,
        jd="""A rug has a width and a length in cm, and a color. The width and the length are
from 50 to 400; a value out of range becomes 100.

Define the fields, and complete the constructor, the getters and two comparisons:
equals - two rugs are equal when their width, length and color are equal.
sameSize - two rugs have the same size when their width and length are equal,
whatever the color.""",
        steps=['Rug r1 = new Rug(200, 300, "gray")',
               'Rug r2 = new Rug(200, 300, "gray")',
               ("r1.equals(r2)", "true"),
               ("r1.sameSize(r2)", "true"),
               'Rug r3 = new Rug(200, 300, "blue")',
               ("r1.equals(r3)", "false"),
               ("r1.sameSize(r3)", "true"),
               'Rug r4 = new Rug(300, 200, "gray")',
               ("r1.equals(r4)", "false"),
               ("r1.sameSize(r4)", "false"),
               'Rug r5 = new Rug(150, 300, "gray")',
               ("r1.sameSize(r5)", "false"),
               'Rug r6 = new Rug(200, 250, "gray")',
               ("r1.sameSize(r6)", "false"),
               'Rug r7 = new Rug(500, 30, "red")',
               ("r7.getWidth()", "100"),
               ("r7.getLength()", "100"),
               ("r7.getColor()", '"red"')],
        examples=[0, 1, 2, 4, 5, 6, 7, 8, 9],
    ),
    dict(
        cls="Coupon", level=2,
        title_he="קופון הנחה", title_en="Coupon",
        text_he="""<p>לקופון הנחה יש קוד ואחוז הנחה. אחוז ההנחה בין 5 ל-50. בבנאי, בקשה לא חוקית נותנת
10, והשיטה <code dir="ltr">setPercent</code> מתעלמת מבקשה לא חוקית.</p>
<p>הגדירו את התכונות, והשלימו את הבנאי, את השיטות ואת <code dir="ltr">equals</code>.
<strong>שני קופונים שווים כשהקוד שלהם שווה</strong>, גם אם אחוז ההנחה שונה.</p>""" + EQ_HE,
        jd="""A coupon has a code and a discount percent. The percent is from 5 to 50.
In the constructor a value out of range gives 10; setPercent ignores a value out of range.

Define the fields, and complete the constructor, the methods and equals.
Two coupons are equal when their code is equal, even if the percent is different.""",
        steps=['Coupon c1 = new Coupon("SUMMER", 20)',
               'Coupon c2 = new Coupon("SUMMER", 35)',
               ("c1.equals(c2)", "true"),
               ("(c1 == c2)", "false"),
               'Coupon c3 = new Coupon("WINTER", 20)',
               ("c1.equals(c3)", "false"),
               "c1.setPercent(50)",
               ("c1.getPercent()", "50"),
               "c1.setPercent(60)",
               ("c1.getPercent()", "50"),
               "c1.setPercent(5)",
               ("c1.getPercent()", "5"),
               'Coupon c4 = new Coupon("SPRING", 3)',
               ("c4.getPercent()", "10"),
               ("c4.getCode()", '"SPRING"')],
        examples=[0, 1, 2, 3, 4, 5],
    ),

    # ── level 3: only the class name is given ──
    dict(
        cls="RgbColor", level=3,
        title_he="צבע במסך", title_en="RGB Color",
        text_he="""<p>צבע במסך מורכב משלושה רכיבים: אדום, ירוק וכחול. כל רכיב הוא מספר שלם בין 0 ל-255.
בבנאי, רכיב לא חוקי מקבל 0. שיטות השינוי מתעלמות מבקשה לא חוקית.</p>
<p>כתבו את המחלקה <code dir="ltr">RgbColor</code> לפי הממשק: הקבועים, התכונות, הבנאי, שיטות
האחזור, שיטות השינוי, <code dir="ltr">toString</code> שמחזירה מחרוזת כמו
<code dir="ltr">rgb(255, 128, 0)</code>, ו-<code dir="ltr">equals</code>. שני צבעים שווים כששלושת
הרכיבים שלהם שווים.</p>""",
        jd="""A screen color has three parts: red, green and blue. Each part is a whole number
from 0 to 255. In the constructor a part out of range becomes 0; the setters ignore a
value out of range.

Write the class RgbColor by the interface: the constants, the fields, the constructor,
the getters, the setters, toString, which returns a string such as rgb(255, 128, 0),
and equals. Two colors are equal when all three parts are equal.""",
        steps=["RgbColor c1 = new RgbColor(255, 128, 0)",
               ("c1.toString()", '"rgb(255, 128, 0)"'),
               "RgbColor c2 = new RgbColor(255, 128, 0)",
               ("c1.equals(c2)", "true"),
               "RgbColor c3 = new RgbColor(0, 128, 0)",
               ("c1.equals(c3)", "false"),
               "RgbColor c4 = new RgbColor(255, 0, 0)",
               ("c1.equals(c4)", "false"),
               "RgbColor c5 = new RgbColor(255, 128, 255)",
               ("c1.equals(c5)", "false"),
               "RgbColor c6 = new RgbColor(300, 128, -5)",
               ("c6.toString()", '"rgb(0, 128, 0)"'),
               ("c6.equals(c3)", "true"),
               "RgbColor c7 = c1",
               "c7.setBlue(255)",
               ("c1.getBlue()", "255"),
               ("c1.equals(c2)", "false"),
               "c1.setGreen(256)",
               ("c1.getGreen()", "128"),
               "c1.setRed(0)",
               ("c1.getRed()", "0")],
        examples=[0, 1, 2, 3, 10, 11, 12, 13, 14, 15],
    ),
    dict(
        cls="Trophy", level=3,
        title_he="גביע", title_en="Trophy",
        text_he="""<p>לגביע יש ענף ספורט, שנה ומקום. השנה בין 1900 ל-2100, וברירת המחדל שלה 2000. המקום
בין 1 ל-3, וברירת המחדל שלו 3.</p>
<p>כתבו את המחלקה <code dir="ltr">Trophy</code> לפי הממשק: הקבועים, התכונות, הבנאי, שיטות האחזור,
<code dir="ltr">toString</code> שמחזירה מחרוזת כמו <code dir="ltr">judo 2024, place 1</code>, ושתי
שיטות השוואה:</p>
<ul>
<li><code dir="ltr">equals</code> — שני גביעים שווים כשהענף, השנה והמקום שלהם שווים.</li>
<li><code dir="ltr">samePlace</code> — שני גביעים באותו מקום, גם בענפים או בשנים שונים.</li>
</ul>""",
        jd="""A trophy has a sport, a year and a place. The year is from 1900 to 2100, default
2000. The place is from 1 to 3, default 3.

Write the class Trophy by the interface: the constants, the fields, the constructor,
the getters, toString, which returns a string such as judo 2024, place 1, and two
comparisons:
equals - two trophies are equal when their sport, year and place are equal.
samePlace - two trophies have the same place, even in different sports or years.""",
        steps=['Trophy t1 = new Trophy("judo", 2024, 1)',
               ("t1.toString()", '"judo 2024, place 1"'),
               'Trophy t2 = new Trophy("judo", 2024, 1)',
               ("t1.equals(t2)", "true"),
               'Trophy t3 = new Trophy("swimming", 2024, 1)',
               ("t1.equals(t3)", "false"),
               ("t1.samePlace(t3)", "true"),
               'Trophy t4 = new Trophy("judo", 2020, 1)',
               ("t1.equals(t4)", "false"),
               'Trophy t5 = new Trophy("judo", 2024, 2)',
               ("t1.equals(t5)", "false"),
               ("t1.samePlace(t5)", "false"),
               'Trophy t6 = new Trophy("judo", 2024, 7)',
               ("t6.getPlace()", "3"),
               'Trophy t7 = new Trophy("judo", 2024, 3)',
               ("t6.equals(t7)", "true"),
               'Trophy t8 = new Trophy("judo", 1850, 1)',
               ("t8.getYear()", "2000"),
               ("t8.getSport()", '"judo"')],
        examples=[0, 1, 2, 3, 4, 5, 6, 11, 12],
    ),
]
