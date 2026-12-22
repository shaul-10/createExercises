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

FIELDS_HE = "הגדירו את התכונות."
FIELDS_EN = "Define the fields."


def c(x):
    return f'<code dir="ltr">{x}</code>'


T, F = c("true"), c("false")

EX = [
    # ── level 1: fields and declarations given ──
    dict(
        cls="Pumpkin", level=1,
        title_he="דלעת בתחרות", title_en="Pumpkin",
        represents_he="דלעת בתחרות דלעות", represents_en="a pumpkin in a pumpkin contest",
        desc_he="בתחרות משווים את הדלעות לפי המשקל שלהן בקילוגרמים.",
        desc_en="In the contest the pumpkins are compared by their weight in kg.",
        reqs_he=["בנאי שמקבל את משקל הדלעת.",
                 f"השיטה {c('heavier')}, שמחזירה {T} אם הדלעת הנוכחית כבדה יותר מהדלעת {c('other')}. "
                 f"כתבו אותה בשורת {c('return')} אחת, בלי {c('if')}.",
                 f"השיטה {c('atLeastAsHeavy')}, שמחזירה {T} אם הדלעת הנוכחית כבדה לפחות כמו {c('other')}. "
                 f"כתבו אותה בעזרת {c('heavier')}, בלי להשוות את התכונות שוב."],
        reqs_en=["A constructor that gets the weight of the pumpkin.",
                 "The method heavier, which returns true if the current pumpkin is heavier than other. "
                 "Write it as one return statement, without if.",
                 "The method atLeastAsHeavy, which returns true if the current pumpkin is at least as "
                 "heavy as other. Write it with heavier, without comparing the fields again."],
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
               ("p3.atLeastAsHeavy(p1)", "true"),
               "Pumpkin p4 = new Pumpkin(13)",
               ("p4.heavier(p1)", "true"),
               ("p1.atLeastAsHeavy(p4)", "false"),
               # the first object again: fails when the fields are static
               ("p1.heavier(p2)", "true")],
        examples=[0, 1, 2, 3, 5, 9],
    ),
    dict(
        cls="Puppy", level=1,
        title_he="גור כלבים", title_en="Puppy",
        represents_he="גור כלבים", represents_en="a puppy",
        desc_he="לגור יש שם וגיל בחודשים.",
        desc_en="A puppy has a name and an age in months.",
        reqs_he=["בנאי שמקבל את שם הגור ואת גילו בחודשים.",
                 f"השיטה {c('older')}, שמחזירה {T} אם הגור הנוכחי מבוגר מהגור {c('other')}.",
                 f"השיטה {c('younger')}, שמחזירה {T} אם הגור הנוכחי צעיר מ-{c('other')}. "
                 f"כתבו אותה בעזרת {c('older')}: הגור הנוכחי צעיר כש-{c('other')} מבוגר ממנו.",
                 f"השיטה {c('sameAge')}, שמחזירה {T} אם לשני הגורים אותו גיל. "
                 f"כתבו אותה בעזרת {c('older')} ו-{c('younger')}."],
        reqs_en=["A constructor that gets the name of the puppy and its age in months.",
                 "The method older, which returns true if the current puppy is older than other.",
                 "The method younger, which returns true if the current puppy is younger than other. "
                 "Write it with older: the current puppy is younger when other is older than it.",
                 "The method sameAge, which returns true if the two puppies have the same age. "
                 "Write it with older and younger."],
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
               ("luna.sameAge(rex)", "false"),
               'Puppy bella = new Puppy("Bella", 9)',
               ("bella.older(rex)", "true"),
               ("rex.younger(bella)", "true"),
               ("bella.sameAge(rex)", "false"),
               # the first object again: fails when the fields are static
               ("luna.older(rex)", "true")],
        examples=[0, 1, 2, 3, 7, 10],
    ),
    dict(
        cls="QuizResult", level=1,
        title_he="תוצאה בבוחן", title_en="Quiz Result",
        represents_he="תוצאה בבוחן", represents_en="a quiz result",
        desc_he=f"לתוצאה יש שם התלמיד ומספר נקודות. מספר נקודות חוקי הוא בין {c('MIN_POINTS')} "
                f"ל-{c('MAX_POINTS')}, כולל.",
        desc_en="A result has the student's name and a number of points. A valid number of points "
                "is from MIN_POINTS to MAX_POINTS.",
        reqs_he=[f"בנאי שמקבל את שם התלמיד ואת מספר הנקודות. למספר לא חוקי הבנאי נותן את {c('DEF_POINTS')}.",
                 f"השיטה {c('getPoints')}, שמחזירה את מספר הנקודות.",
                 f"השיטה {c('beats')}, שמחזירה {T} אם בתוצאה הנוכחית יש יותר נקודות מאשר ב-{c('other')}. "
                 f"כתבו אותה בשורת {c('return')} אחת, בלי {c('if')}.",
                 f"השיטה {c('tied')}, שמחזירה {T} אם בשתי התוצאות אותו מספר נקודות. "
                 f"כתבו אותה בשורת {c('return')} אחת, בלי {c('if')}."],
        reqs_en=["A constructor that gets the student's name and the number of points. For an invalid "
                 "number the constructor sets DEF_POINTS.",
                 "The method getPoints, which returns the number of points.",
                 "The method beats, which returns true if the current result has more points than other. "
                 "Write it as one return statement, without if.",
                 "The method tied, which returns true if the two results have the same number of points. "
                 "Write it as one return statement, without if."],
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
               ("r5.beats(r1)", "true"),
               'QuizResult r6 = new QuizResult("Tal", 101)',
               'QuizResult r7 = new QuizResult("Ben", -1)',
               'QuizResult r8 = new QuizResult("Rina", 0)',
               ("r6.getPoints()", "0"),
               ("r7.getPoints()", "0"),
               ("r8.getPoints()", "0"),
               ("r8.tied(r7)", "true"),
               # the first object again: fails when the fields are static
               ("r1.getPoints()", "85")],
        examples=[0, 1, 2, 3, 6, 8, 12],
    ),

    # ── level 2: declarations given, the student defines the fields ──
    dict(
        cls="SeriesEpisode", level=2,
        title_he="פרק בסדרה", title_en="Series Episode",
        represents_he="פרק בסדרת טלוויזיה", represents_en="an episode of a TV series",
        desc_he=f"פרק מזוהה לפי מספר העונה ומספר הפרק בעונה. עונה חוקית היא בין {c('MIN_NUMBER')} "
                f"ל-{c('MAX_SEASON')}, ופרק חוקי הוא בין {c('MIN_NUMBER')} ל-{c('MAX_EPISODE')}.",
        desc_en="An episode is identified by its season and its episode number in the season. A valid "
                "season is from MIN_NUMBER to MAX_SEASON, and a valid episode is from MIN_NUMBER to MAX_EPISODE.",
        reqs_he=[FIELDS_HE,
                 f"בנאי שמקבל מספר עונה ומספר פרק. לערך לא חוקי הבנאי נותן את {c('DEF_NUMBER')}.",
                 f"השיטות {c('getSeason')} ו-{c('getEpisode')}.",
                 f"השיטה {c('airsBefore')}, שמחזירה {T} אם הפרק הנוכחי משודר לפני {c('other')}: "
                 "העונה שלו מוקדמת יותר, או שזו אותה עונה ומספר הפרק קטן יותר.",
                 f"השיטה {c('airsAfter')}, שמחזירה {T} אם הפרק הנוכחי משודר אחרי {c('other')}. "
                 f"כתבו אותה בעזרת {c('airsBefore')}.",
                 f"השיטה {c('sameSeason')}, שמחזירה {T} אם שני הפרקים באותה עונה."],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a season and an episode number. For an invalid value the "
                 "constructor sets DEF_NUMBER.",
                 "The methods getSeason and getEpisode.",
                 "The method airsBefore, which returns true if the current episode airs before other: "
                 "its season is earlier, or it is the same season and the episode number is smaller.",
                 "The method airsAfter, which returns true if the current episode airs after other. "
                 "Write it with airsBefore.",
                 "The method sameSeason, which returns true if the two episodes are in the same season."],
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
               ("e1.sameSeason(e3)", "false"),
               "SeriesEpisode e7 = new SeriesEpisode(21, 31)",
               "SeriesEpisode e8 = new SeriesEpisode(0, 0)",
               "SeriesEpisode e9 = new SeriesEpisode(4, 31)",
               "SeriesEpisode e10 = new SeriesEpisode(21, 6)",
               ("e7.getSeason()", "1"),
               ("e7.getEpisode()", "1"),
               ("e8.getSeason()", "1"),
               ("e8.getEpisode()", "1"),
               ("e9.getSeason()", "4"),
               ("e9.getEpisode()", "1"),
               ("e10.getSeason()", "1"),
               ("e10.getEpisode()", "6"),
               # the first object again: fails when the fields are static
               ("e1.airsBefore(e2)", "true")],
        examples=[0, 1, 2, 4, 6, 10, 12, 17],
    ),
    dict(
        cls="JumpResult", level=2,
        title_he="קפיצה לגובה", title_en="High Jump Result",
        represents_he="תוצאה בקפיצה לגובה", represents_en="a high jump result",
        desc_he=f"לתוצאה יש שם הקופץ, הגובה שעבר בסנטימטרים, ומספר הניסיונות שבהם עבר אותו. גובה חוקי "
                f"הוא בין {c('MIN_HEIGHT')} ל-{c('MAX_HEIGHT')}, ומספר ניסיונות חוקי הוא בין "
                f"{c('MIN_ATTEMPTS')} ל-{c('MAX_ATTEMPTS')}.",
        desc_en="A result has the jumper's name, the height cleared in cm, and the number of attempts it "
                "took. A valid height is from MIN_HEIGHT to MAX_HEIGHT, and a valid number of attempts is "
                "from MIN_ATTEMPTS to MAX_ATTEMPTS.",
        reqs_he=[FIELDS_HE,
                 f"בנאי שמקבל שם, גובה ומספר ניסיונות. לגובה לא חוקי הבנאי נותן את {c('DEF_HEIGHT')}, "
                 f"ולמספר ניסיונות לא חוקי את {c('DEF_ATTEMPTS')}.",
                 f"השיטות {c('getHeight')} ו-{c('getAttempts')}.",
                 f"השיטה {c('equals')}, שמחזירה {T} אם לשתי התוצאות אותו גובה ואותו מספר ניסיונות. "
                 "השם לא משנה.",
                 f"השיטה {c('better')}, שמחזירה {T} אם התוצאה הנוכחית טובה יותר מ-{c('other')}: "
                 "הגובה גבוה יותר, או שהגובה שווה ומספר הניסיונות קטן יותר.",
                 f"השיטה {c('worse')}, שמחזירה {T} אם התוצאה הנוכחית גרועה יותר. כתבו אותה בעזרת "
                 f"{c('better')} ו-{c('equals')} של התוצאה הנוכחית בלבד."],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a name, a height and a number of attempts. For an invalid "
                 "height the constructor sets DEF_HEIGHT, and for an invalid number of attempts DEF_ATTEMPTS.",
                 "The methods getHeight and getAttempts.",
                 "The method equals, which returns true if the two results have the same height and the "
                 "same number of attempts. The name does not matter.",
                 "The method better, which returns true if the current result is better than other: the "
                 "height is greater, or the height is equal and the number of attempts is smaller.",
                 "The method worse, which returns true if the current result is worse. Write it with "
                 "better and equals of the current result only."],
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
               ("j1.worse(j4)", "false"),
               'JumpResult j8 = new JumpResult("Sam", 100, 1)',
               'JumpResult j9 = new JumpResult("Gal", 99, 4)',
               'JumpResult j10 = new JumpResult("Omri", 251, 2)',
               ("j8.getHeight()", "100"),
               ("j8.getAttempts()", "1"),
               ("j9.getHeight()", "150"),
               ("j9.getAttempts()", "3"),
               ("j10.getHeight()", "150"),
               ("j10.getAttempts()", "2"),
               ("j7.getAttempts()", "3"),
               # the first object again: fails when the fields are static
               ("j1.better(j2)", "true")],
        examples=[0, 1, 2, 3, 11, 14, 16, 22],
    ),

    # ── level 3: only the class name is given ──
    dict(
        cls="Mattress", level=3,
        title_he="מזרן", title_en="Mattress",
        represents_he="מזרן", represents_en="a mattress",
        desc_he=f"למזרן יש רוחב ואורך בסנטימטרים. מידה חוקית היא בין {c('MIN_SIZE')} ל-{c('MAX_SIZE')}, "
                "כולל (60 ו-220).",
        desc_en="A mattress has a width and a length in cm. A valid size is from MIN_SIZE to MAX_SIZE "
                "(60 and 220).",
        reqs_he=[FIELDS_HE,
                 f"בנאי שמקבל רוחב ואורך. לרוחב לא חוקי הבנאי נותן את {c('DEF_WIDTH')} (90), ולאורך לא "
                 f"חוקי את {c('DEF_LENGTH')} (190).",
                 f"השיטות {c('getWidth')} ו-{c('getLength')}.",
                 f"השיטה {c('largerArea')}, שמחזירה {T} אם השטח של המזרן הנוכחי גדול יותר מהשטח של "
                 f"{c('other')}.",
                 f"השיטה {c('fitsOn')}, שמחזירה {T} אם אפשר להניח את המזרן הנוכחי על {c('other')} כך "
                 "שלא יבלוט ממנו, למשל מזרן דק על מזרן רגיל. מותר לסובב את המזרן הנוכחי, כך שהרוחב שלו "
                 f"יונח לאורכו של {c('other')}. מידות שוות מתאימות."],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a width and a length. For an invalid width the constructor sets "
                 "DEF_WIDTH (90), and for an invalid length DEF_LENGTH (190).",
                 "The methods getWidth and getLength.",
                 "The method largerArea, which returns true if the area of the current mattress is larger "
                 "than the area of other.",
                 "The method fitsOn, which returns true if the current mattress can be laid on other "
                 "without sticking out, for example a topper on a mattress. The current mattress may be "
                 "turned, so that its width lies along the length of other. Equal sizes fit."],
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
               ("m2.largerArea(m3)", "false"),
               "Mattress m8 = new Mattress(59, 221)",
               "Mattress m9 = new Mattress(221, 59)",
               "Mattress m10 = new Mattress(190, 80)",
               "Mattress m11 = new Mattress(190, 81)",
               "Mattress m12 = new Mattress(220, 60)",
               ("m12.getWidth()", "220"),
               ("m12.getLength()", "60"),
               ("m8.getWidth()", "90"),
               ("m8.getLength()", "190"),
               ("m9.getWidth()", "90"),
               ("m9.getLength()", "190"),
               ("m1.fitsOn(m10)", "true"),
               ("m10.fitsOn(m1)", "true"),
               ("m11.fitsOn(m1)", "false"),
               ("m1.fitsOn(m11)", "true"),
               # the first object again: fails when the fields are static
               ("m1.fitsOn(m2)", "true")],
        examples=[0, 1, 2, 5, 7, 11, 13, 18],
    ),
    dict(
        cls="LeagueTeam", level=3,
        title_he="קבוצה בליגה", title_en="League Team",
        represents_he="קבוצה בליגה", represents_en="a team in a league",
        desc_he="לקבוצה יש שם, מספר נקודות ומספר שערי זכות. מספר הנקודות ומספר השערים אינם יכולים להיות שליליים.",
        desc_en="A team has a name, a number of points and a number of goals scored. The points and the "
                "goals cannot be negative.",
        reqs_he=[FIELDS_HE,
                 f"בנאי שמקבל שם, מספר נקודות ומספר שערים. לערך שלילי הבנאי נותן את {c('DEF_SCORE')} (0).",
                 f"השיטות {c('getPoints')} ו-{c('getGoals')}.",
                 f"השיטה {c('equals')}, שמחזירה {T} אם לשתי הקבוצות אותו שם, אותו מספר נקודות ואותו מספר שערים.",
                 f"השיטה {c('ahead')}, שמחזירה {T} אם הקבוצה הנוכחית מדורגת מעל {c('other')}: יש לה יותר "
                 "נקודות, או אותו מספר נקודות ויותר שערים.",
                 f"השיטה {c('behind')}, שמחזירה {T} אם הקבוצה הנוכחית מדורגת מתחת ל-{c('other')}. "
                 f"כתבו אותה בעזרת {c('ahead')}."],
        reqs_en=[FIELDS_EN,
                 "A constructor that gets a name, a number of points and a number of goals. For a negative "
                 "value the constructor sets DEF_SCORE (0).",
                 "The methods getPoints and getGoals.",
                 "The method equals, which returns true if the two teams have the same name, points and goals.",
                 "The method ahead, which returns true if the current team is ranked above other: it has "
                 "more points, or the same points and more goals.",
                 "The method behind, which returns true if the current team is ranked below other. Write "
                 "it with ahead."],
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
               ("t1.behind(t6)", "false"),
               'LeagueTeam t8 = new LeagueTeam("Owls", 0, 0)',
               'LeagueTeam t9 = new LeagueTeam("Foxes", 12, -1)',
               'LeagueTeam t10 = new LeagueTeam("Hawks", -1, 9)',
               ("t8.getPoints()", "0"),
               ("t8.getGoals()", "0"),
               ("t9.getPoints()", "12"),
               ("t9.getGoals()", "0"),
               ("t10.getPoints()", "0"),
               ("t10.getGoals()", "9"),
               ("t10.ahead(t8)", "true"),
               # the first object again: fails when the fields are static
               ("t1.ahead(t2)", "true")],
        examples=[0, 1, 2, 3, 10, 14, 15, 16, 21],
    ),
]
