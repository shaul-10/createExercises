"""
Test of the direction-mark rule of tools/closed/validate.py (RLM/LRM in Hebrew text).
No browser, no API.   python3 tools/tests/test_validate.py

Every case: a Hebrew text and the number of errors validate.py must report for it.
The display facts behind the rule were measured in Chromium (RTL page): "@" and "_"
after RLM alone are shown on the wrong side (param@, start_); RLM+LRM shows them right.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "closed"))
import validate  # noqa: E402

R, L = "‏", "‎"
CASES = [
    # plain runs
    (f"השורה {R}line A מסומנת", 0),
    (f"המחלקה {R}Song.", 0),
    ("המחלקה Song.", 1),
    (f"הערך {R}\"abc\" נשמר", 0),
    # brackets and calls
    (f"הביטוי {R}(end.before(start)){L} מחזיר", 0),
    (f"הביטוי {R}(end.before(start)) מחזיר", 1),          # LRM after the call
    ("הביטוי (end.before(start)) מחזיר", 2),
    (f"הקריאה {R}Math.abs(x){L} מחזירה", 0),
    (f"הקריאה {R}Math.abs(x) מחזירה", 1),
    # @ (JavaDoc tags)
    (f"התג {R}{L}@param מתאר", 0),
    (f"{R}{L}@return בתחילה", 0),
    (f"התגים {R}{L}@param ו-{R}{L}@return", 0),
    (f"התג {R}@param מתאר", 1),
    ("התג @param מתאר", 1),
    (f"התג {R}\"@param\" מתאר", 1),
    # _ (fields)
    (f"התכונה {R}{L}_start מסמנת", 0),
    (f"מה הערך של {R}{L}_start?", 0),
    (f"הקריאה {R}{L}_start.getHour(){L} מחזירה", 0),
    (f"התכונה {R}_start מסמנת", 1),
    ("התכונה _start מסמנת", 1),
    (f"הקבוע {R}MAX_VALUE גדול", 0),                          # _ inside a word
    (f"הקריאה {R}obj._x.get(){L} מחזירה", 0),
]


def arabic_cases():
    """Arabic files: the pair check against X.json, leftover Hebrew, the exemptions."""
    import copy, json, tempfile
    src = Path(__file__).resolve().parents[2] / "units/unit3/3.3/examples/useObject_3.3_02.json"
    he = json.loads(src.read_text("utf-8"))["questionsHe"]
    out = []

    def run(change, want, name):
        d = Path(tempfile.mkdtemp())
        ar = copy.deepcopy(he)
        counter = iter(range(10 ** 6))

        def fake(x):                           # a fake translation that keeps the marks
            if isinstance(x, str):
                return f"نص {R}x{next(counter)}." if validate.HEB.search(x) else x
            if isinstance(x, list):
                return [fake(y) for y in x]
            if isinstance(x, dict):
                return {k: fake(v) for k, v in x.items()}
            return x
        ar = fake(ar)
        change(ar)
        (d / "x_01.json").write_text(json.dumps({"questionsHe": he}, ensure_ascii=False), "utf-8")
        (d / "x_01_ar.json").write_text(json.dumps({"questionsAr": ar}, ensure_ascii=False), "utf-8")
        errors, _ = validate.validate(str(d / "x_01_ar.json"))
        out.append((name, len(errors) == want if want == 0 else len(errors) >= want, errors))

    run(lambda ar: None, 0, "arabic: a clean translation passes (short explanation, text option)")
    run(lambda ar: ar[0].__setitem__("text", "نص שלום"), 1, "arabic: Hebrew left in the text")
    run(lambda ar: ar[1].__setitem__("answer", 2), 1, "arabic: answer differs from the Hebrew file")
    run(lambda ar: ar[2].__setitem__("code", "int x = 1;"), 1, "arabic: code differs from the Hebrew file")
    run(lambda ar: ar[3].__setitem__("text", "نص x"), 1, "arabic: Latin word without RLM")
    return out


def main():
    bad = 0
    for name, ok, errors in arabic_cases():
        if not ok:
            bad += 1
            print(f"FAIL  {name}: {errors}")
    for text, want in CASES:
        errors = []
        validate.hebrew_field_checks(text, "text", errors.append, "q")
        if len(errors) != want:
            bad += 1
            print(f"FAIL  {want} expected, {len(errors)} found: {text!r}")
            for e in errors:
                print("      ", e)
    print(f"FAIL: {bad} cases" if bad else f"PASS: all {len(CASES)} direction-mark cases and 5 Arabic-file cases")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
