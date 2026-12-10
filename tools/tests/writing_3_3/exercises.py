"""Exercise definitions for useObject_3.3_codeQ_heb.xml.

Form A ("tester"): the student completes the method(s); main is a given tester.
  methods: list of dict(decl, sol, default) - sol is the reference body (list of lines,
           without indentation), default is the return value in the skeleton.
  tests:   (call, expected) - expected is a Java literal (13, true, "Winter", 'R'),
           or dict(type, var, call, label, cond) - a check of a stored value (Random).
  n_ex / examples: which lines are shown as examples in the question and JavaDoc.
  tester_helpers: helper methods of the tester (list of line lists).

Form B ("program"): the student writes the method(s) and main.
  main_sol, runs (input lists), pipe (plain `java Class < input` also possible),
  random_runs: lists of nextInt results that produce the sample runs shown in the question
  (the program draws random values, so the run is produced with a stand-in Random).
  parts=True: "Part 1 - the method" with examples (tests), "Part 2 - the main program".

random: dict(call, expect) - the call is run with every possible sequence of nextInt values;
        the set of results must equal expect (a set of strings).
api: documentation snippets (shown under "מתוך התיעוד:" and "Documentation:").
Hebrew text: body, rules, body2. JavaDoc text: jd (English lines).

This file is also the regression test of the writing tools: tools/tests/test_writing.sh
rebuilds the XML from it and compares it with units/unit3/3.3/examples/.
"""
from itertools import product

CHAPTER = dict(
    name="useObject_3.3_codeQ",
    title_he="פרק 3.3 (useObject)",
    topic_he="שיטות של אובייקט",
    topic_en="object methods",
    javadoc_title="Object Methods",
    class_prefix="UseObject",
    allowed_methods={"length", "charAt", "substring", "replace", "equals", "nextInt", "next",
                     "nextLine", "nextDouble", "println", "print", "sqrt", "abs", "pow", "min",
                     "max", "floor"},
    forbid_loops=True,
    forbidden=["Math.round"],
)


def c(code):
    return f'<code dir="ltr">{code}</code>'


def checks(call, typ, var, n, label, cond):
    return [dict(type=typ, var=f"{var}{k}", call=call, label=label,
                 cond=cond.replace("@", f"{var}{k}")) for k in range(1, n + 1)]


IS_DIGIT = ["private static boolean isDigit(char ch) {",
            "    return ch >= '0' && ch <= '9';",
            "}"]

API_UPPER = ("public String toUpperCase()\n"
             "Converts all of the characters in this String to upper case.\n"
             "Returns:\n"
             "the String, converted to uppercase")
API_LOWER = ("public String toLowerCase()\n"
             "Converts all of the characters in this String to lower case.\n"
             "Returns:\n"
             "the String, converted to lowercase")
API_LAST = ("public int lastIndexOf(int ch)\n"
            "Returns the index within this string of the last occurrence of\n"
            "the specified character, or -1 if the character does not occur.\n"
            "Parameters:\n"
            "ch - a character")
API_PARSE = ("public static int parseInt(String s)\n"
             "Parses the string argument as a signed decimal integer.\n"
             "Parameters:\n"
             "s - a String containing the int representation to be parsed")

RANDOM_NOTE = "ההגרלה נעשית בתוך השיטה."

EX = [
    # ------------------------------------------------------------------ basic
    dict(cls="UseObject01_Longer", form="A", level="basic",
         en="longer word", he="המילה הארוכה",
         methods=[dict(decl="public static String longer(String a, String b)", default='""',
                       sol=["if (b.length() > a.length()) {",
                            "    return b;",
                            "}",
                            "return a;"])],
         body=["השיטה מקבלת שתי מילים ומחזירה את הארוכה מביניהן. אם אורכן שווה, השיטה מחזירה את המילה הראשונה."],
         jd=["The method receives two words and returns the longer one. If they have the",
             "same length, the method returns the first word."],
         tests=[('longer("pen", "pencil")', '"pencil"'), ('longer("bicycle", "car")', '"bicycle"'),
                ('longer("table", "chair")', '"table"'), ('longer("sun", "moon")', '"moon"'),
                ('longer("cat", "dog")', '"cat"'), ('longer("x", "xy")', '"xy"')],
         n_ex=3),

    dict(cls="UseObject02_SameEnds", form="A", level="basic",
         en="same ends", he="התו הראשון והתו האחרון",
         methods=[dict(decl="public static boolean sameEnds(String word)", default="false",
                       sol=["return word.charAt(0) == word.charAt(word.length() - 1);"])],
         body=[f"השיטה מקבלת מילה ומחזירה {c('true')} אם התו הראשון שלה שווה לתו האחרון, ו-{c('false')} אחרת. "
               "אות גדולה ואות קטנה הן תווים שונים."],
         jd=["The method receives a word and returns true if its first char is equal to",
             "its last char, and false otherwise. An upper case letter and a lower case",
             "letter are different chars."],
         tests=[('sameEnds("window")', "true"), ('sameEnds("pencil")', "false"),
                ('sameEnds("Anna")', "false"), ('sameEnds("a")', "true"),
                ('sameEnds("level")', "true"), ('sameEnds("noon")', "true"),
                ('sameEnds("abc")', "false")],
         n_ex=4),

    dict(cls="UseObject03_Lotto", form="A", level="basic",
         en="lotto number", he="מספר בלוטו",
         imports=["Random"],
         methods=[dict(decl="public static int lottoNumber()", default="0",
                       sol=["Random rnd = new Random();",
                            "return 1 + rnd.nextInt(37);"])],
         body=["השיטה מגרילה מספר שלם מ-1 עד 37, כולל שניהם, ומחזירה אותו. " + RANDOM_NOTE,
               "המספר המוגרל משתנה מזימון לזימון, ולכן הטסטר מזמן את השיטה כמה פעמים ובודק שכל מספר נמצא בטווח."],
         jd=["The method draws a whole number from 1 to 37, both included, and returns it.",
             "The drawing is done inside the method.",
             "The number changes from call to call, so the tester calls the method a few",
             "times and checks that every number is in the range."],
         tests=checks("lottoNumber()", "int", "num", 5, "lottoNumber() ==> between 1 and 37",
                      "@ >= 1 && @ <= 37"),
         examples=["lottoNumber() ==> between 1 and 37"],
         random=dict(call="lottoNumber()", expect={str(i) for i in range(1, 38)})),

    dict(cls="UseObject04_FormatDate", form="A", level="basic",
         en="date format", he="תבנית של תאריך",
         methods=[dict(decl="public static String formatDate(String date)", default='""',
                       sol=['return date.substring(8) + "/" + date.substring(5, 7) + "/" + date.substring(0, 4);'])],
         body=[f"השיטה מקבלת תאריך במחרוזת בתבנית {c('YYYY-MM-DD')} ומחזירה אותו בתבנית {c('DD/MM/YYYY')}. "
               "אפשר להניח שהמחרוזת בנויה תמיד בדיוק בתבנית הזו."],
         jd=["The method receives a date in a string in the format YYYY-MM-DD and returns",
             "it in the format DD/MM/YYYY. You may assume that the string is always built",
             "exactly in this format."],
         tests=[('formatDate("2026-11-03")', '"03/11/2026"'), ('formatDate("1999-07-25")', '"25/07/1999"'),
                ('formatDate("2000-01-01")', '"01/01/2000"'), ('formatDate("2024-12-31")', '"31/12/2024"')],
         n_ex=2),

    # ----------------------------------------------------------- intermediate
    dict(cls="UseObject05_Capitalize", form="A", level="intermediate",
         en="capital letter", he="אות גדולה בתחילת מילה",
         methods=[dict(decl="public static String capitalize(String word)", default='""',
                       sol=["return word.substring(0, 1).toUpperCase() + word.substring(1).toLowerCase();"])],
         body=["השיטה מקבלת מילה באותיות לטיניות ומחזירה אותה כשהאות הראשונה גדולה וכל שאר האותיות קטנות. "
               "אפשר להניח שהמילה אינה ריקה.",
               f"השתמשו בשיטות {c('toUpperCase')} ו-{c('toLowerCase')} של המחלקה {c('String')}."],
         api=[API_UPPER, API_LOWER],
         jd=["The method receives a word in Latin letters and returns it with the first",
             "letter in upper case and all the other letters in lower case.",
             "You may assume that the word is not empty.",
             "Use the methods toUpperCase and toLowerCase of the class String."],
         tests=[('capitalize("dana")', '"Dana"'), ('capitalize("mOSHE")', '"Moshe"'),
                ('capitalize("x")', '"X"'), ('capitalize("ISRAEL")', '"Israel"'),
                ('capitalize("eLi")', '"Eli"'), ('capitalize("Ab")', '"Ab"')],
         n_ex=3),

    dict(cls="UseObject06_SplitWord", form="A", level="intermediate",
         en="dash in the middle", he="מקף באמצע המילה",
         methods=[dict(decl="public static String splitWord(String word)", default='""',
                       sol=["int half = word.length() / 2;",
                            'return word.substring(0, half) + "-" + word.substring(half);'])],
         body=["השיטה מקבלת מילה ומחזירה אותה עם מקף באמצע, בין החצי הראשון לחצי השני. "
               "אם אורך המילה אי-זוגי, החצי הראשון קצר בתו אחד מהחצי השני."],
         jd=["The method receives a word and returns it with a dash in the middle, between",
             "the first half and the second half. If the length of the word is odd, the",
             "first half is one char shorter than the second half."],
         tests=[('splitWord("football")', '"foot-ball"'), ('splitWord("apple")', '"ap-ple"'),
                ('splitWord("a")', '"-a"'), ('splitWord("ok")', '"o-k"'),
                ('splitWord("sunset")', '"sun-set"'), ('splitWord("pizza")', '"pi-zza"')],
         n_ex=3),

    dict(cls="UseObject07_Extension", form="A", level="intermediate",
         en="file extension", he="סיומת של קובץ",
         methods=[dict(decl="public static String extension(String fileName)", default='""',
                       sol=["int dot = fileName.lastIndexOf('.');",
                            "return fileName.substring(dot + 1);"])],
         body=["השיטה מקבלת שם של קובץ ומחזירה את הסיומת שלו – החלק שאחרי הנקודה האחרונה בשם. "
               "אפשר להניח שיש בשם לפחות נקודה אחת.",
               f"השתמשו בשיטה {c('lastIndexOf')} של המחלקה {c('String')}. אפשר לשלוח לה תו, למשל {c(chr(39) + '.' + chr(39))}."],
         api=[API_LAST],
         jd=["The method receives a file name and returns its extension - the part after",
             "the last dot in the name. You may assume that the name has at least one dot.",
             "Use the method lastIndexOf of the class String. You may send it a char,",
             "for example '.'."],
         tests=[('extension("photo.jpg")', '"jpg"'), ('extension("report.final.pdf")', '"pdf"'),
                ('extension("song.mp3")', '"mp3"'), ('extension("a.b")', '"b"'),
                ('extension("my.notes.v2.txt")', '"txt"')],
         n_ex=3),

    dict(cls="UseObject08_MaskPhone", form="A", level="intermediate",
         en="hidden phone number", he="מספר טלפון מוסתר",
         methods=[dict(decl="public static String maskPhone(String phone)", default='""',
                       sol=['return phone.substring(0, 3) + "-***-" + phone.substring(6);'])],
         body=["השיטה מקבלת מספר טלפון בן 10 ספרות, ומחזירה אותו כשהספרות הרביעית, החמישית והשישית "
               "מוחלפות בשלוש כוכביות, עם מקף לפני הכוכביות ואחריהן."],
         jd=["The method receives a phone number of 10 digits, and returns it with the",
             "fourth, fifth and sixth digits replaced by three stars, with a dash before",
             "and after the stars."],
         tests=[('maskPhone("0521234567")', '"052-***-4567"'), ('maskPhone("0549876543")', '"054-***-6543"'),
                ('maskPhone("0500000000")', '"050-***-0000"'), ('maskPhone("0771112222")', '"077-***-2222"')],
         n_ex=2),

    dict(cls="UseObject09_RandomPin", form="A", level="intermediate",
         en="random code", he="קוד סודי אקראי",
         imports=["Random"],
         methods=[dict(decl="public static String randomPin()", default='""',
                       sol=["Random rnd = new Random();",
                            'return "" + rnd.nextInt(10) + rnd.nextInt(10) + rnd.nextInt(10) + rnd.nextInt(10);'])],
         body=["השיטה מגרילה קוד סודי בן 4 ספרות ומחזירה אותו כמחרוזת. כל אחת מ-4 הספרות יכולה להיות "
               "כל ספרה מ-0 עד 9, גם הספרה הראשונה. " + RANDOM_NOTE,
               "הקוד משתנה מזימון לזימון, ולכן הטסטר בודק רק שהמחרוזת בנויה מ-4 ספרות."],
         jd=["The method draws a secret code of 4 digits and returns it as a string.",
             "Each of the 4 digits can be any digit from 0 to 9, the first digit too.",
             "The drawing is done inside the method.",
             "The code changes from call to call, so the tester only checks that the",
             "string is made of 4 digits."],
         tests=checks("randomPin()", "String", "pin", 5, "randomPin() ==> 4 digits", "isPin(@)"),
         examples=["randomPin() ==> 4 digits"],
         tester_helpers=[["private static boolean isPin(String pin) {",
                          "    return pin.length() == 4 && isDigit(pin.charAt(0)) && isDigit(pin.charAt(1))",
                          "        && isDigit(pin.charAt(2)) && isDigit(pin.charAt(3));",
                          "}"],
                         IS_DIGIT],
         random=dict(call="randomPin()", expect={f"{i:04d}" for i in range(10000)})),

    dict(cls="UseObject10_Username", form="B", level="intermediate",
         en="username", he="שם משתמש",
         imports=["Scanner"],
         parts=True,
         methods=[dict(decl="public static String username(String first, String last, int year)", default='""',
                       sol=["int twoDigits = year % 100;",
                            'String end = "" + twoDigits;',
                            "if (twoDigits < 10) {",
                            '    end = "0" + end;',
                            "}",
                            "return first.substring(0, 1).toLowerCase() + last.toLowerCase() + end;"])],
         body=["השיטה מקבלת שם פרטי, שם משפחה ושנת לידה, ומחזירה שם משתמש: האות הראשונה של השם הפרטי, "
               "שם המשפחה כולו ושתי הספרות האחרונות של השנה. כל האותיות בשם המשתמש קטנות.",
               f"השתמשו בשיטה {c('toLowerCase')} של המחלקה {c('String')}."],
         api=[API_LOWER],
         tests=[('username("Yossi", "Mizrahi", 2009)', '"ymizrahi09"'),
                ('username("Rina", "Katz", 1998)', '"rkatz98"'),
                ('username("Omer", "Biton", 2005)', '"obiton05"'),
                ('username("TAL", "Peretz", 2000)', '"tperetz00"')],
         n_ex=3,
         body2=["כתבו תוכנית ראשית הקולטת שם פרטי, שם משפחה ושנת לידה, ומדפיסה את שם המשתמש. "
                "השתמשו בשיטה שכתבתם."],
         jd=["Part 1 - the method",
             "The method receives a first name, a last name and a year of birth, and",
             "returns a username: the first letter of the first name, the whole last name",
             "and the last two digits of the year. All the letters in the username are",
             "lower case.",
             "Use the method toLowerCase of the class String.",
             "",
             "@DOC",
             "",
             "@EXAMPLES",
             "",
             "Part 2 - the main program",
             "Write a main program that reads a first name, a last name and a year of",
             "birth, and prints the username. Use the method you wrote."],
         main_sol=["Scanner scan = new Scanner(System.in);",
                   'System.out.print("First name: ");',
                   "String first = scan.next();",
                   'System.out.print("Last name: ");',
                   "String last = scan.next();",
                   'System.out.print("Year of birth: ");',
                   "int year = scan.nextInt();",
                   'System.out.println("Username: " + username(first, last, year));'],
         runs=[["Shira", "Azulay", "2010"], ["Avi", "Golan", "2004"]],
         pipe=True),

    # --------------------------------------------------------------- advanced
    dict(cls="UseObject11_TimeDiff", form="A", level="advanced",
         en="minutes between times", he="דקות בין שתי שעות",
         methods=[dict(decl="private static int toMinutes(String time)", default="0",
                       sol=["int hours = Integer.parseInt(time.substring(0, 2));",
                            "int minutes = Integer.parseInt(time.substring(3));",
                            "return hours * 60 + minutes;"]),
                  dict(decl="public static int minutesBetween(String start, String end)", default="0",
                       sol=["return toMinutes(end) - toMinutes(start);"])],
         body=[f"שעה נכתבת במחרוזת בתבנית {c('HH:MM')}, תמיד עם שתי ספרות לשעות ושתי ספרות לדקות.",
               f"השיטה {c('toMinutes')} מקבלת שעה ומחזירה כמה דקות עברו מחצות עד השעה הזו. "
               f"זו שיטת עזר, ולכן היא פרטית – {c('private')}: אפשר לזמן אותה רק מתוך המחלקה שבה היא כתובה.",
               f"השיטה {c('minutesBetween')} מקבלת שעת התחלה ושעת סיום באותו יום, ומחזירה את מספר הדקות ביניהן. "
               f"השתמשו בשיטה {c('toMinutes')} כדי לכתוב את השיטה {c('minutesBetween')}.",
               f"כדי להמיר מחרוזת של ספרות למספר, השתמשו בשיטה הסטטית {c('parseInt')} של המחלקה {c('Integer')}."],
         api=[API_PARSE],
         jd=["A time is written in a string in the format HH:MM, always with two digits",
             "for the hours and two digits for the minutes.",
             "The method toMinutes receives a time and returns how many minutes passed",
             "from midnight until that time. It is a helper method, so it is private:",
             "it can be called only from inside the class where it is written.",
             "The method minutesBetween receives a start time and an end time on the same",
             "day, and returns the number of minutes between them.",
             "Use the method toMinutes to write the method minutesBetween.",
             "To convert a string of digits to a number, use the static method parseInt",
             "of the class Integer."],
         tests=[('toMinutes("08:45")', "525"), ('toMinutes("23:59")', "1439"),
                ('minutesBetween("08:45", "10:15")', "90"), ('minutesBetween("09:00", "09:05")', "5"),
                ('toMinutes("10:05")', "605"), ('toMinutes("00:30")', "30"),
                ('minutesBetween("07:50", "16:10")', "500"), ('minutesBetween("00:00", "23:59")', "1439")],
         n_ex=4),

    dict(cls="UseObject12_RandomPassword", form="A", level="advanced",
         en="random password", he="סיסמה אקראית",
         imports=["Random"],
         methods=[dict(decl="public static String randomPassword()", default='""',
                       sol=["Random rnd = new Random();",
                            "char upper = (char) ('A' + rnd.nextInt('Z' - 'A' + 1));",
                            "char lower = (char) ('a' + rnd.nextInt('z' - 'a' + 1));",
                            'return "" + upper + lower + rnd.nextInt(10) + rnd.nextInt(10);'])],
         body=["השיטה מגרילה סיסמה בת 4 תווים ומחזירה אותה. כל תו מוגרל בנפרד, וכל ערך שמותר במקומו יכול להתקבל. "
               + RANDOM_NOTE],
         rules=[f"התו הראשון – אות גדולה, מ-{c(chr(39) + 'A' + chr(39))} עד {c(chr(39) + 'Z' + chr(39))}",
                f"התו השני – אות קטנה, מ-{c(chr(39) + 'a' + chr(39))} עד {c(chr(39) + 'z' + chr(39))}",
                f"התו השלישי והתו הרביעי – ספרות, מ-{c(chr(39) + '0' + chr(39))} עד {c(chr(39) + '9' + chr(39))}"],
         body_after_rules=["הסיסמה משתנה מזימון לזימון, ולכן הטסטר בודק רק את סוג התו בכל מקום."],
         jd=["The method draws a password of 4 chars and returns it. Each char is drawn",
             "separately, and every value allowed in its place can be drawn.",
             "The drawing is done inside the method.",
             "  first char           - an upper case letter, from 'A' to 'Z'",
             "  second char          - a lower case letter, from 'a' to 'z'",
             "  third and fourth     - digits, from '0' to '9'",
             "The password changes from call to call, so the tester only checks the kind",
             "of char in each place."],
         tests=checks("randomPassword()", "String", "pswd", 5,
                      "randomPassword() ==> upper, lower, digit, digit", "isPassword(@)"),
         examples=["randomPassword() ==> upper, lower, digit, digit"],
         tester_helpers=[["private static boolean isPassword(String pswd) {",
                          "    return pswd.length() == 4",
                          "        && pswd.charAt(0) >= 'A' && pswd.charAt(0) <= 'Z'",
                          "        && pswd.charAt(1) >= 'a' && pswd.charAt(1) <= 'z'",
                          "        && isDigit(pswd.charAt(2)) && isDigit(pswd.charAt(3));",
                          "}"],
                         IS_DIGIT],
         random=dict(call="randomPassword()",
                     expect={u + l + d1 + d2 for u, l, d1, d2 in product(
                         "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "0123456789", "0123456789")})),

    dict(cls="UseObject13_HighCard", form="B", level="advanced",
         en="high card", he="הקלף הגבוה",
         imports=["Random"],
         parts=True,
         methods=[dict(decl="public static int drawCard()", default="0",
                       sol=["Random rnd = new Random();",
                            "return 1 + rnd.nextInt(13);"]),
                  dict(decl="public static String cardName(int value)", default='""',
                       sol=["if (value == 1) {",
                            '    return "A";',
                            "}",
                            "if (value == 11) {",
                            '    return "J";',
                            "}",
                            "if (value == 12) {",
                            '    return "Q";',
                            "}",
                            "if (value == 13) {",
                            '    return "K";',
                            "}",
                            'return "" + value;'])],
         body=[f"השיטה {c('drawCard')} מגרילה ערך של קלף, מ-1 עד 13, ומחזירה אותו. " + RANDOM_NOTE,
               f"השיטה {c('cardName')} מקבלת ערך של קלף ומחזירה את השם שלו:"],
         rules=[f"הערך 1 – {c(chr(34) + 'A' + chr(34))}",
                f"הערך 11 – {c(chr(34) + 'J' + chr(34))}",
                f"הערך 12 – {c(chr(34) + 'Q' + chr(34))}",
                f"הערך 13 – {c(chr(34) + 'K' + chr(34))}",
                "כל ערך אחר – המספר עצמו, כמחרוזת"],
         tests=[("cardName(1)", '"A"'), ("cardName(7)", '"7"'), ("cardName(12)", '"Q"'),
                ("cardName(13)", '"K"'), ("cardName(11)", '"J"'), ("cardName(10)", '"10"')]
               + checks("drawCard()", "int", "card", 3, "drawCard() ==> between 1 and 13", "@ >= 1 && @ <= 13"),
         examples=['cardName(1) ==> "A"', 'cardName(7) ==> "7"', 'cardName(12) ==> "Q"',
                   "drawCard() ==> between 1 and 13"],
         body2=["כתבו תוכנית ראשית שמגרילה קלף לשחקן וקלף למחשב, ומדפיסה את שמות שני הקלפים ואת התוצאה. "
                "הקלף שהערך שלו גדול יותר מנצח. השתמשו בשתי השיטות."],
         jd=["Part 1 - the methods",
             "The method drawCard draws the value of a card, from 1 to 13, and returns it.",
             "The drawing is done inside the method.",
             "The method cardName receives the value of a card and returns its name:",
             '  1            - "A"',
             '  11, 12, 13   - "J", "Q", "K"',
             "  other value  - the number itself, as a string",
             "",
             "@EXAMPLES",
             "",
             "Part 2 - the main program",
             "Write a main program that draws a card for the player and a card for the",
             "computer, and prints the names of the two cards and the result. The card",
             "with the greater value wins. Use both methods."],
         main_sol=["int player = drawCard();",
                   "int computer = drawCard();",
                   'System.out.println("Your card: " + cardName(player));',
                   'System.out.println("Computer card: " + cardName(computer));',
                   "if (player > computer) {",
                   '    System.out.println("You win");',
                   "} else if (player < computer) {",
                   '    System.out.println("Computer wins");',
                   "} else {",
                   '    System.out.println("Tie");',
                   "}"],
         random=dict(call="drawCard()", expect={str(i) for i in range(1, 14)}),
         random_main=True,
         random_runs=[[11, 6], [2, 12], [9, 9]]),
]

# ---------------------------------------------------------------- program checks
CARD = {1: "A", 11: "J", 12: "Q", 13: "K"}


def check_highcard(trace, text):
    p, c = trace[0] + 1, trace[1] + 1
    res = "You win" if p > c else ("Computer wins" if p < c else "Tie")
    want = f"Your card: {CARD.get(p, str(p))}\nComputer card: {CARD.get(c, str(c))}\n{res}"
    return text == want


MAIN_CHECK = {"UseObject13_HighCard": check_highcard}
