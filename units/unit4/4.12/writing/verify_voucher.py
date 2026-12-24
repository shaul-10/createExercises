"""Verify the Voucher exercise in Java (until the writing tool supports a student's test program).
Run: python3 verify_voucher.py   (unset JAVA_TOOL_OPTIONS first)

Checks:
1. The reference VoucherTester, on the correct Voucher: every line ends with " - pass".
2. The skeleton (start/VoucherTester.java) compiles and prints nothing.
3. Every buggy variant of Voucher: the reference tester prints at least one " - Error" line.
4. bug/Voucher.java (the file the student downloads) is written from the variant BUG_FOR_STUDENT.
5. Wrong assertEquals: comparing String with == gives Error on the correct class.
"""
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src", "Voucher")
GIVEN = os.path.join(HERE, "given")
LINE = re.compile(r"^.+ : exp=.*, act=.* - (pass|Error)$")


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return f.read()


VOUCHER = read(SRC, "Voucher.java")
TESTER = read(SRC, "VoucherTester.java")
SKELETON = read(SRC, "start", "VoucherTester.java")
BASE = [read(GIVEN, "Money.java"), read(GIVEN, "CalDate.java")]

# name: (old text, new text) in Voucher.java
BUGS = {
    "boundary > instead of >=": ("amount.getShekels() >= MIN_SHEKELS", "amount.getShekels() > MIN_SHEKELS"),
    "constructor keeps amount": ("_amount = new Money(amount);", "_amount = amount;"),
    "constructor keeps expiry": ("        _expiry = new CalDate(expiry);\n    }\n\n    /**\n     * Returns the name",
                                 "        _expiry = expiry;\n    }\n\n    /**\n     * Returns the name"),
    "getAmount returns the field": ("return new Money(_amount);", "return _amount;"),
    "getExpiry returns the field": ("return new CalDate(_expiry);", "return _expiry;"),
    "setExpiry keeps the object": ("    public void setExpiry(CalDate expiry) {\n        _expiry = new CalDate(expiry);",
                                   "    public void setExpiry(CalDate expiry) {\n        _expiry = expiry;"),
    "isValidOn without the expiry day": ("return !day.after(_expiry);", "return day.before(_expiry);"),
    "isValidOn reversed": ("return !day.after(_expiry);", "return !day.before(_expiry);"),
    "use pays without enough money": ("        if (price.moreExpensive(_amount)) {\n            return false;\n        }\n", ""),
    "use refuses an equal price": ("if (price.moreExpensive(_amount)) {", "if (!price.cheaper(_amount)) {"),
    "use does not change the amount": ("        _amount = new Money(left / Money.AGOROT_PER_SHEKEL, left % Money.AGOROT_PER_SHEKEL);\n", ""),
    "default 0 instead of DEF_SHEKELS": ("_amount = new Money(DEF_SHEKELS, 0);", "_amount = new Money(0, 0);"),
}
BUG_FOR_STUDENT = "isValidOn without the expiry day"


def variant(name):
    old, new = BUGS[name]
    assert VOUCHER.count(old) == 1, name
    return VOUCHER.replace(old, new)


def run(voucher, tester):
    files = BASE + [voucher, tester]
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
        names = []
        for src in files:
            name = re.search(r"public class (\w+)", src).group(1)
            names.append(name + ".java")
            with open(os.path.join(d, name + ".java"), "w", encoding="utf-8") as f:
                f.write(src)
        env = {k: v for k, v in os.environ.items() if k != "JAVA_TOOL_OPTIONS"}
        c = subprocess.run(["javac"] + names, cwd=d, capture_output=True, text=True, env=env)
        if c.returncode:
            return None, c.stderr
        r = subprocess.run(["java", "VoucherTester"], cwd=d, capture_output=True, text=True, env=env)
        return r.stdout.rstrip("\n"), r.stderr


def main():
    bad = 0
    out, err = run(VOUCHER, TESTER)
    lines = out.split("\n") if out else []
    ok = bool(lines) and all(LINE.match(x) and x.endswith(" - pass") for x in lines)
    print("1. reference on correct class: %s (%d lines)" % ("OK" if ok else "FAIL", len(lines)))
    print("\n".join("   " + x for x in lines))
    bad += not ok

    out, err = run(VOUCHER, SKELETON)
    ok = out == ""
    print("2. skeleton compiles and prints nothing: %s %s" % ("OK" if ok else "FAIL", err[:200] if not ok else ""))
    bad += not ok

    print("3. buggy variants:")
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda n: (n, run(variant(n), TESTER)), BUGS))
    for name, (out, err) in results:
        errs = [x for x in (out or "").split("\n") if x.endswith(" - Error")]
        ok = out is not None and len(errs) > 0
        bad += not ok
        print("   %-36s %s  %s" % (name, "CAUGHT" if ok else "SURVIVED", errs[0] if errs else (err[:120] if out is None else "")))

    with open(os.path.join(SRC, "bug", "Voucher.java"), "w", encoding="utf-8") as f:
        f.write(variant(BUG_FOR_STUDENT))
    out, _ = run(variant(BUG_FOR_STUDENT), TESTER)
    print("4. bug/Voucher.java written (%s); reference output on it:" % BUG_FOR_STUDENT)
    print("\n".join("   " + x for x in out.split("\n") if x.endswith(" - Error")))

    wrong = TESTER.replace("exp.equals(act) ? ", "exp == act ? ")
    out, _ = run(VOUCHER, wrong)
    errs = [x for x in out.split("\n") if x.endswith(" - Error")]
    ok = len(errs) > 0
    bad += not ok
    print("5. String compared with == : %s (%d Error lines on the correct class)" % ("OK" if ok else "FAIL", len(errs)))

    print("ALL OK" if not bad else "FAILURES: %d" % bad)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
