"""
The run file <Class>User.java, generated from the exercise's steps, so that what is
printed is always the same as the code (unit4_shared.md 4.2):

    steps = [
        "Seat s1 = new Seat(5, 12)",                 # a statement: printed as written, then run
        ("s1.toString()", '"row 5 seat 12"'),        # a check: expression ==> expected
        ("s1.getPrice()", "12.5", "approx"),         # a double within 0.001
    ]

Printed:
    Seat s1 = new Seat(5, 12)
    s1.toString() ==> "row 5 seat 12"    Actual: row 5 seat 12    V PASS

A string expected value ("...") is compared with equals, anything else with ==, and
"approx" with Math.abs(... - ...) < 0.001.
"""


def java_str(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


def is_check(step):
    return isinstance(step, (tuple, list))


def label(step):
    """The line as it is printed and shown in the examples."""
    if is_check(step):
        return f"{step[0]} ==> {step[1]}"
    return step.rstrip().rstrip(";")


def step_code(step, ind="        "):
    if not is_check(step):
        stmt = label(step)
        return [f'{ind}System.out.println("{java_str(stmt)}");', f"{ind}{stmt};"]
    expr, expected = step[0], step[1]
    mode = step[2] if len(step) > 2 else ""
    if mode == "approx":
        cond = f"Math.abs({expr} - {expected}) < 0.001"
    elif expected.startswith('"'):
        cond = f"{expr}.equals({expected})"
    else:
        cond = f"{expr} == {expected}"
    return [f'{ind}System.out.println("{java_str(label(step))}    Actual: " + {expr}',
            f'{ind}    + "    " + ({cond} ? "V PASS" : "X FAIL"));']


def n_checks(steps):
    return sum(is_check(s) for s in steps)


def wrap(text, width=88, prefix=" * "):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split():
            if line and len(line) + 1 + len(w) > width - len(prefix):
                out.append(prefix + line)
                line = w
            else:
                line = f"{line} {w}" if line else w
        out.append((prefix + line).rstrip())
    return out


def user_file(user_cls, title, jd, iface, steps, examples):
    """
    user_cls: "SeatUser"; title: "Classes and Objects – Seat"; jd: English task text
    (paragraphs separated by blank lines); iface: signature lines; examples: step indexes.
    """
    doc = ["/**", f" * Exercise: {title}", " *"]
    for k, para in enumerate(jd.strip().split("\n\n")):
        if k:
            doc.append(" *")
        doc += wrap(" ".join(para.split()))
    if iface:
        doc += [" *", " * Interface:"] + [f" *   {s}" for s in iface]
    ex = [label(steps[i]) for i in examples]
    if ex:
        doc += [" *", " * Examples:"] + [f" *   {s}" for s in ex]
    doc.append(" */")
    body = []
    for s in steps:
        body += step_code(s)
    return "\n".join(doc + [f"public class {user_cls} {{",
                            "    public static void main(String [] args) {"] + body + ["    }", "}", ""])
