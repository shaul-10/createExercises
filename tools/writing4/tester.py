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
import re


def java_str(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


def is_check(step):
    return isinstance(step, (tuple, list))


def label(step):
    """The line as it is printed and shown in the examples."""
    if is_check(step):
        return f"{step[0]} ==> {step[1]}"
    return step.rstrip().rstrip(";")


def operand(expr):
    """expr in parentheses when it has an operator outside parentheses and strings
    ('s1 == s2', 'a + b', '!x.equals(y)'), so that it stays one value inside
    "Actual: " + ... and the comparison. A plain call chain stays as it is."""
    depth, quote, i = 0, None, 0
    while i < len(expr):
        c = expr[i]
        if quote:
            if c == "\\":
                i += 1
            elif c == quote:
                quote = None
        elif c in "\"'":
            quote = c
        elif c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        elif depth == 0 and c in " +-*/%<>=!&|?:^~":
            return f"({expr})"
        i += 1
    return expr


def step_code(step, ind="        "):
    if not is_check(step):
        stmt = label(step)
        return [f'{ind}System.out.println("{java_str(stmt)}");', f"{ind}{stmt};"]
    expr, expected = operand(step[0]), step[1]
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


def doc_comment(title, jd):
    """The lines of the comment above the class, not closed: the title and the task text
    (paragraphs separated by blank lines)."""
    doc = ["/**", f" * Exercise: {title}", " *"]
    paras = jd.strip().split("\n\n")
    for k, para in enumerate(paras):
        lines = para.strip().split("\n")
        is_list = all(re.match(r"\d+\. ", line) for line in lines)
        if k and not (is_list and paras[k - 1].rstrip().endswith(":")):   # a list right under its heading
            doc.append(" *")
        if is_list:                                                    # a numbered list: an item per line
            for line in lines:
                num, text = line.split(" ", 1)
                item = wrap(" ".join(text.split()), prefix=" * " + " " * (len(num) + 1))
                doc += [" * " + num + " " + item[0][len(num) + 4:]] + item[1:]
        else:
            doc += wrap(" ".join(para.split()))
    return doc


def user_file(user_cls, title, jd, iface, steps, examples, doc_check=None):
    """
    user_cls: "SeatUser"; title: "Classes and Objects – Seat"; jd: English task text
    (paragraphs separated by blank lines); iface: signature lines; examples: step indexes.
    doc_check: (class, members) - after the checks, DocCheck checks the documentation of these
    members ("class", "Seat(int, int)", "MAX_ROW").
    """
    doc = doc_comment(title, jd)
    if iface:
        doc += [" *", " * Interface:"] + [f" *   {s}" for s in iface]
    ex = [label(steps[i]) for i in examples]
    if ex:
        doc += [" *", " * Examples:"] + [f" *   {s}" for s in ex]
    doc.append(" */")
    body = []
    for s in steps:
        body += step_code(s)
    if doc_check:
        args = ", ".join(f'"{java_str(x)}"' for x in (doc_check[0],) + tuple(doc_check[1]))
        body.append(f"        DocCheck.check({args});")
    return "\n".join(doc + [f"public class {user_cls} {{",
                            "    public static void main(String [] args) {"] + body + ["    }", "}", ""])
