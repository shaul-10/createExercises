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


def main():
    bad = 0
    for text, want in CASES:
        errors = []
        validate.hebrew_field_checks(text, "text", errors.append, "q")
        if len(errors) != want:
            bad += 1
            print(f"FAIL  {want} expected, {len(errors)} found: {text!r}")
            for e in errors:
                print("      ", e)
    print(f"FAIL: {bad} of {len(CASES)} cases" if bad else f"PASS: all {len(CASES)} direction-mark cases")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
