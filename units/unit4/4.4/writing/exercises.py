# Chapter 4.4 — Object Relations: the writing exercises (tools/writing4/build.py).
# Phase (a): the standalone exercises only. The seven story continuations come in phase (b).
# Allowed: a relation defined in the class, the current object against a parameter, this,
# return of a boolean expression without if, after through before (other.before(this)),
# !a.before(b) && !a.equals(b); and everything from 4.2-4.3 (validity, constants, getters,
# equals). Not yet (4.5): calculation methods, a void method that changes the object, a method
# that returns an object, overloading.
CHAPTER = dict(
    keyword="objectRelations",
    chapter="4.4",
    topic_he="יחסים בין אובייקטים",
    topic_en="Object Relations",
    forbidden=["static void"],
    forbidden_re=[r"public\s+(Pumpkin|Puppy|QuizResult|SeriesEpisode|JumpResult|Mattress|LeagueTeam)\s+\w+\s*\(",
                  r"\bvoid\b"],
)

EX = [
    # ── level 1: fields and declarations given ──
    dict(
        cls="Pumpkin", level=1,
        title_he="דלעת בתחרות", title_en="Pumpkin",
        text_he="""<p>בתחרות דלעות משווים את הדלעות לפי המשקל שלהן בקילוגרמים.</p>
<p>השלימו את הבנאי ואת שתי השיטות במחלקה <code dir="ltr">Pumpkin</code>:</p>
<ul>
<li><code dir="ltr">heavier</code> מחזירה <code dir="ltr">true</code> אם הדלעת הנוכחית כבדה יותר מהדלעת
<code dir="ltr">other</code>.</li>
<li><code dir="ltr">atLeastAsHeavy</code> מחזירה <code dir="ltr">true</code> אם הדלעת הנוכחית כבדה לפחות כמו
<code dir="ltr">other</code>. כתבו אותה בעזרת <code dir="ltr">heavier</code>, בלי להשוות את התכונות שוב.</li>
</ul>
<p>כתבו כל שיטה בשורת <code dir="ltr">return</code> אחת, בלי <code dir="ltr">if</code>.</p>""",
        jd="""In a pumpkin contest the pumpkins are compared by their weight in kg.

Complete the constructor and the two methods:
- heavier returns true if the current pumpkin is heavier than other.
- atLeastAsHeavy returns true if the current pumpkin is at least as heavy as other.
  Write it with heavier, without comparing the fields again.
Write each method as one return statement, without if.""",
        steps=["Pumpkin p1 = new Pumpkin(12)",
               "Pumpkin p2 = new Pumpkin(9)",
               "Pumpkin p3 = new Pumpkin(12)",
               ("p1.heavier(p2)", "true"),
               ("p2.heavier(p1)", "false"),
               ("p1.heavier(p3)", "false"),
               ("p3.heavier(p1)", "false"),
               ("p1.atLeastAsHeavy(p2)", "true"),
               ("p2.atLeastAsHeavy(p1)", "false"),
               ("p1.atLeastAsHeavy(p3)", "true"),
               ("p3.atLeastAsHeavy(p1)", "true")],
        examples=[0, 1, 2, 3, 5, 9],
    ),
    dict(
        cls="Puppy", level=1,
        title_he="גור כלבים", title_en="Puppy",
        text_he="""<p>לגור כלבים יש שם וגיל בחודשים.</p>
<p>השלימו את הבנאי ואת שלוש השיטות במחלקה <code dir="ltr">Puppy</code>:</p>
<ul>
<li><code dir="ltr">older</code> מחזירה <code dir="ltr">true</code> אם הגור הנוכחי מבוגר מהגור
<code dir="ltr">other</code>.</li>
<li><code dir="ltr">younger</code> מחזירה <code dir="ltr">true</code> אם הגור הנוכחי צעיר מ-<code dir="ltr">other</code>.
כתבו אותה בעזרת <code dir="ltr">older</code>: הגור הנוכחי צעיר כש-<code dir="ltr">other</code> מבוגר ממנו.</li>
<li><code dir="ltr">sameAge</code> מחזירה <code dir="ltr">true</code> אם לשני הגורים אותו גיל. כתבו אותה בעזרת
<code dir="ltr">older</code> ו-<code dir="ltr">younger</code>.</li>
</ul>""",
        jd="""A puppy has a name and an age in months.

Complete the constructor and the three methods:
- older returns true if the current puppy is older than other.
- younger returns true if the current puppy is younger than other. Write it with older:
  the current puppy is younger when other is older than it.
- sameAge returns true if the two puppies have the same age. Write it with older and younger.""",
        steps=['Puppy rex = new Puppy("Rex", 8)',
               'Puppy luna = new Puppy("Luna", 14)',
               'Puppy max = new Puppy("Max", 8)',
               ("luna.older(rex)", "true"),
               ("rex.older(luna)", "false"),
               ("rex.older(max)", "false"),
               ("max.older(rex)", "false"),
               ("rex.younger(luna)", "true"),
               ("luna.younger(rex)", "false"),
               ("rex.younger(max)", "false"),
               ("rex.sameAge(max)", "true"),
               ("rex.sameAge(luna)", "false"),
               ("luna.sameAge(rex)", "false")],
        examples=[0, 1, 2, 3, 7, 10],
    ),
    dict(
        cls="QuizResult", level=1,
        title_he="תוצאה בבוחן", title_en="Quiz Result",
        text_he="""<p>לתוצאה בבוחן יש שם התלמיד ומספר נקודות. מספר נקודות חוקי הוא בין
<code dir="ltr">MIN_POINTS</code> ל-<code dir="ltr">MAX_POINTS</code>, כולל. למספר לא חוקי הבנאי נותן את
<code dir="ltr">DEF_POINTS</code>.</p>
<p>השלימו את הבנאי ואת השיטות במחלקה <code dir="ltr">QuizResult</code>:</p>
<ul>
<li><code dir="ltr">getPoints</code> מחזירה את מספר הנקודות.</li>
<li><code dir="ltr">beats</code> מחזירה <code dir="ltr">true</code> אם בתוצאה הנוכחית יש יותר נקודות מאשר
ב-<code dir="ltr">other</code>.</li>
<li><code dir="ltr">tied</code> מחזירה <code dir="ltr">true</code> אם בשתי התוצאות אותו מספר נקודות.</li>
</ul>
<p>כתבו את שיטות היחס בשורת <code dir="ltr">return</code> אחת, בלי <code dir="ltr">if</code>.</p>""",
        jd="""A quiz result has the student's name and a number of points. A valid number of points
is from MIN_POINTS to MAX_POINTS. For an invalid number the constructor sets DEF_POINTS.

Complete the constructor and the methods:
- getPoints returns the number of points.
- beats returns true if the current result has more points than other.
- tied returns true if the two results have the same number of points.
Write the relation methods as one return statement, without if.""",
        steps=['QuizResult r1 = new QuizResult("Dana", 85)',
               'QuizResult r2 = new QuizResult("Omer", 70)',
               'QuizResult r3 = new QuizResult("Noa", 70)',
               'QuizResult r4 = new QuizResult("Gil", 120)',
               'QuizResult r5 = new QuizResult("Lior", 100)',
               ("r1.getPoints()", "85"),
               ("r4.getPoints()", "0"),
               ("r5.getPoints()", "100"),
               ("r1.beats(r2)", "true"),
               ("r2.beats(r1)", "false"),
               ("r2.beats(r3)", "false"),
               ("r3.beats(r2)", "false"),
               ("r2.tied(r3)", "true"),
               ("r1.tied(r2)", "false"),
               ("r2.beats(r4)", "true"),
               ("r5.beats(r1)", "true")],
        examples=[0, 1, 2, 3, 6, 8, 12],
    ),

    # ── level 2: declarations given, the student defines the fields ──
    dict(
        cls="SeriesEpisode", level=2,
        title_he="פרק בסדרה", title_en="Series Episode",
        text_he="""<p>פרק בסדרת טלוויזיה מזוהה לפי מספר העונה ומספר הפרק בעונה. עונה חוקית היא בין
<code dir="ltr">MIN_NUMBER</code> ל-<code dir="ltr">MAX_SEASON</code>, ופרק חוקי הוא בין
<code dir="ltr">MIN_NUMBER</code> ל-<code dir="ltr">MAX_EPISODE</code>. לערך לא חוקי הבנאי נותן
<code dir="ltr">DEF_NUMBER</code>.</p>
<p>הגדירו את התכונות, והשלימו את הבנאי, את שתי שיטות האחזור ואת שיטות היחס:</p>
<ul>
<li><code dir="ltr">airsBefore</code> מחזירה <code dir="ltr">true</code> אם הפרק הנוכחי משודר לפני
<code dir="ltr">other</code>: העונה שלו מוקדמת יותר, או שזו אותה עונה ומספר הפרק קטן יותר.</li>
<li><code dir="ltr">airsAfter</code> מחזירה <code dir="ltr">true</code> אם הפרק הנוכחי משודר אחרי
<code dir="ltr">other</code>. כתבו אותה בעזרת <code dir="ltr">airsBefore</code>.</li>
<li><code dir="ltr">sameSeason</code> מחזירה <code dir="ltr">true</code> אם שני הפרקים באותה עונה.</li>
</ul>""",
        jd="""An episode of a TV series is identified by its season and its episode number in the season.
A valid season is from MIN_NUMBER to MAX_SEASON, and a valid episode is from MIN_NUMBER to
MAX_EPISODE. For an invalid value the constructor sets DEF_NUMBER.

Define the fields and complete the constructor, the two getters and the relation methods:
- airsBefore returns true if the current episode airs before other: its season is earlier,
  or it is the same season and the episode number is smaller.
- airsAfter returns true if the current episode airs after other. Write it with airsBefore.
- sameSeason returns true if the two episodes are in the same season.""",
        steps=["SeriesEpisode e1 = new SeriesEpisode(2, 3)",
               "SeriesEpisode e2 = new SeriesEpisode(2, 7)",
               "SeriesEpisode e3 = new SeriesEpisode(1, 9)",
               "SeriesEpisode e4 = new SeriesEpisode(2, 3)",
               "SeriesEpisode e5 = new SeriesEpisode(25, 40)",
               "SeriesEpisode e6 = new SeriesEpisode(20, 30)",
               ("e5.getSeason()", "1"),
               ("e5.getEpisode()", "1"),
               ("e6.getSeason()", "20"),
               ("e6.getEpisode()", "30"),
               ("e1.airsBefore(e2)", "true"),
               ("e2.airsBefore(e1)", "false"),
               ("e3.airsBefore(e1)", "true"),
               ("e1.airsBefore(e3)", "false"),
               ("e1.airsBefore(e4)", "false"),
               ("e4.airsBefore(e1)", "false"),
               ("e5.airsBefore(e3)", "true"),
               ("e2.airsAfter(e1)", "true"),
               ("e1.airsAfter(e3)", "true"),
               ("e3.airsAfter(e1)", "false"),
               ("e1.airsAfter(e4)", "false"),
               ("e1.sameSeason(e2)", "true"),
               ("e1.sameSeason(e3)", "false")],
        examples=[0, 1, 2, 4, 6, 10, 12, 17],
    ),
    dict(
        cls="JumpResult", level=2,
        title_he="קפיצה לגובה", title_en="High Jump Result",
        text_he="""<p>לתוצאה בקפיצה לגובה יש שם הקופץ, הגובה שעבר בסנטימטרים, ומספר הניסיונות שבהם
עבר אותו. גובה חוקי הוא בין <code dir="ltr">MIN_HEIGHT</code> ל-<code dir="ltr">MAX_HEIGHT</code>, ולגובה
לא חוקי הבנאי נותן <code dir="ltr">DEF_HEIGHT</code>. מספר ניסיונות חוקי הוא בין
<code dir="ltr">MIN_ATTEMPTS</code> ל-<code dir="ltr">MAX_ATTEMPTS</code>, ולמספר לא חוקי הבנאי נותן
<code dir="ltr">DEF_ATTEMPTS</code>.</p>
<p>הגדירו את התכונות, והשלימו את הבנאי, את שתי שיטות האחזור ואת השיטות האלה:</p>
<ul>
<li><code dir="ltr">equals</code> מחזירה <code dir="ltr">true</code> אם לשתי התוצאות אותו גובה ואותו מספר
ניסיונות. השם לא משנה.</li>
<li><code dir="ltr">better</code> מחזירה <code dir="ltr">true</code> אם התוצאה הנוכחית טובה יותר מ-<code dir="ltr">other</code>:
הגובה גבוה יותר, או שהגובה שווה ומספר הניסיונות קטן יותר.</li>
<li><code dir="ltr">worse</code> מחזירה <code dir="ltr">true</code> אם התוצאה הנוכחית גרועה יותר. כתבו אותה
בעזרת <code dir="ltr">better</code> ו-<code dir="ltr">equals</code> של התוצאה הנוכחית בלבד.</li>
</ul>""",
        jd="""A high jump result has the jumper's name, the height cleared in cm, and the number of
attempts it took. A valid height is from MIN_HEIGHT to MAX_HEIGHT; for an invalid height the
constructor sets DEF_HEIGHT. A valid number of attempts is from MIN_ATTEMPTS to MAX_ATTEMPTS;
for an invalid number the constructor sets DEF_ATTEMPTS.

Define the fields and complete the constructor, the two getters and these methods:
- equals returns true if the two results have the same height and the same number of
  attempts. The name does not matter.
- better returns true if the current result is better than other: the height is greater,
  or the height is equal and the number of attempts is smaller.
- worse returns true if the current result is worse. Write it with better and equals
  of the current result only.""",
        steps=['JumpResult j1 = new JumpResult("Maya", 210, 2)',
               'JumpResult j2 = new JumpResult("Yoav", 205, 1)',
               'JumpResult j3 = new JumpResult("Ella", 210, 1)',
               'JumpResult j4 = new JumpResult("Dor", 210, 2)',
               'JumpResult j5 = new JumpResult("Ari", 205, 2)',
               'JumpResult j6 = new JumpResult("Ron", 260, 0)',
               'JumpResult j7 = new JumpResult("Lea", 250, 3)',
               ("j6.getHeight()", "150"),
               ("j6.getAttempts()", "3"),
               ("j7.getHeight()", "250"),
               ("j3.getAttempts()", "1"),
               ("j1.equals(j4)", "true"),
               ("j1.equals(j3)", "false"),
               ("j1.equals(j5)", "false"),
               ("j1.better(j2)", "true"),
               ("j2.better(j1)", "false"),
               ("j3.better(j1)", "true"),
               ("j1.better(j3)", "false"),
               ("j1.better(j4)", "false"),
               ("j2.worse(j1)", "true"),
               ("j1.worse(j3)", "true"),
               ("j3.worse(j1)", "false"),
               ("j1.worse(j4)", "false")],
        examples=[0, 1, 2, 3, 11, 14, 16, 22],
    ),

    # ── level 3: only the class name is given ──
    dict(
        cls="Mattress", level=3,
        title_he="מזרן", title_en="Mattress",
        text_he="""<p>למזרן יש רוחב ואורך בסנטימטרים. מידה חוקית היא בין <code dir="ltr">MIN_SIZE</code>
ל-<code dir="ltr">MAX_SIZE</code>, כולל (60 ו-220). לרוחב לא חוקי הבנאי נותן <code dir="ltr">DEF_WIDTH</code>
(90), ולאורך לא חוקי <code dir="ltr">DEF_LENGTH</code> (190).</p>
<p>כתבו את המחלקה <code dir="ltr">Mattress</code> לפי הממשק:</p>
<ul>
<li><code dir="ltr">largerArea</code> מחזירה <code dir="ltr">true</code> אם השטח של המזרן הנוכחי גדול יותר
מהשטח של <code dir="ltr">other</code>.</li>
<li><code dir="ltr">fitsOn</code> מחזירה <code dir="ltr">true</code> אם אפשר להניח את המזרן הנוכחי על
<code dir="ltr">other</code> כך שלא יבלוט ממנו, למשל מזרן דק על מזרן רגיל. מותר לסובב את המזרן הנוכחי, כך
שהרוחב שלו יונח לאורכו של <code dir="ltr">other</code>. מידות שוות מתאימות.</li>
</ul>""",
        jd="""A mattress has a width and a length in cm. A valid size is from MIN_SIZE to MAX_SIZE
(60 and 220). For an invalid width the constructor sets DEF_WIDTH (90), and for an invalid
length DEF_LENGTH (190).

Write the class Mattress according to the interface:
- largerArea returns true if the area of the current mattress is larger than the area of other.
- fitsOn returns true if the current mattress can be laid on other without sticking out,
  for example a topper on a mattress. The current mattress may be turned, so that its width
  lies along the length of other. Equal sizes fit.""",
        steps=["Mattress m1 = new Mattress(80, 190)",
               "Mattress m2 = new Mattress(90, 200)",
               "Mattress m3 = new Mattress(200, 90)",
               "Mattress m4 = new Mattress(100, 160)",
               "Mattress m5 = new Mattress(95, 160)",
               "Mattress m6 = new Mattress(30, 250)",
               "Mattress m7 = new Mattress(60, 220)",
               ("m6.getWidth()", "90"),
               ("m6.getLength()", "190"),
               ("m7.getWidth()", "60"),
               ("m7.getLength()", "220"),
               ("m1.fitsOn(m2)", "true"),
               ("m2.fitsOn(m1)", "false"),
               ("m1.fitsOn(m3)", "true"),
               ("m4.fitsOn(m2)", "false"),
               ("m6.fitsOn(m2)", "true"),
               ("m6.fitsOn(m1)", "false"),
               ("m1.fitsOn(m1)", "true"),
               ("m4.largerArea(m1)", "true"),
               ("m1.largerArea(m4)", "false"),
               ("m1.largerArea(m5)", "false"),
               ("m5.largerArea(m1)", "false"),
               ("m2.largerArea(m3)", "false")],
        examples=[0, 1, 2, 5, 7, 11, 13, 18],
    ),
    dict(
        cls="LeagueTeam", level=3,
        title_he="קבוצה בליגה", title_en="League Team",
        text_he="""<p>לקבוצה בליגה יש שם, מספר נקודות ומספר שערי זכות. מספר הנקודות ומספר השערים אינם
יכולים להיות שליליים: לערך שלילי הבנאי נותן <code dir="ltr">DEF_SCORE</code> (0).</p>
<p>כתבו את המחלקה <code dir="ltr">LeagueTeam</code> לפי הממשק:</p>
<ul>
<li><code dir="ltr">equals</code> מחזירה <code dir="ltr">true</code> אם לשתי הקבוצות אותו שם, אותו מספר נקודות
ואותו מספר שערים.</li>
<li><code dir="ltr">ahead</code> מחזירה <code dir="ltr">true</code> אם הקבוצה הנוכחית מדורגת מעל
<code dir="ltr">other</code>: יש לה יותר נקודות, או אותו מספר נקודות ויותר שערים.</li>
<li><code dir="ltr">behind</code> מחזירה <code dir="ltr">true</code> אם הקבוצה הנוכחית מדורגת מתחת
ל-<code dir="ltr">other</code>. כתבו אותה בעזרת <code dir="ltr">ahead</code>.</li>
</ul>""",
        jd="""A league team has a name, a number of points and a number of goals scored. The points and
the goals cannot be negative: for a negative value the constructor sets DEF_SCORE (0).

Write the class LeagueTeam according to the interface:
- equals returns true if the two teams have the same name, points and goals.
- ahead returns true if the current team is ranked above other: it has more points, or the
  same points and more goals.
- behind returns true if the current team is ranked below other. Write it with ahead.""",
        steps=['LeagueTeam t1 = new LeagueTeam("Lions", 40, 55)',
               'LeagueTeam t2 = new LeagueTeam("Eagles", 38, 70)',
               'LeagueTeam t3 = new LeagueTeam("Bears", 40, 61)',
               'LeagueTeam t4 = new LeagueTeam("Lions", 40, 55)',
               'LeagueTeam t5 = new LeagueTeam("Wolves", -3, -1)',
               'LeagueTeam t6 = new LeagueTeam("Sharks", 40, 55)',
               'LeagueTeam t7 = new LeagueTeam("Lions", 41, 55)',
               ("t5.getPoints()", "0"),
               ("t5.getGoals()", "0"),
               ("t2.getGoals()", "70"),
               ("t1.equals(t4)", "true"),
               ("t1.equals(t6)", "false"),
               ("t1.equals(t7)", "false"),
               ("t1.equals(t3)", "false"),
               ("t1.ahead(t2)", "true"),
               ("t2.ahead(t1)", "false"),
               ("t3.ahead(t1)", "true"),
               ("t1.ahead(t3)", "false"),
               ("t1.ahead(t6)", "false"),
               ("t6.ahead(t1)", "false"),
               ("t2.ahead(t5)", "true"),
               ("t2.behind(t1)", "true"),
               ("t1.behind(t3)", "true"),
               ("t3.behind(t1)", "false"),
               ("t1.behind(t6)", "false")],
        examples=[0, 1, 2, 3, 10, 14, 15, 16, 21],
    ),
]
