"""Generate the Java skeleton (given to the student) and the reference solution from one
definition, so that both files have exactly the same JavaDoc and tester.

JAVADOC_TITLE is set by the calling tool from CHAPTER["javadoc_title"].

Features (added in 3.3):
- imports: list of classes to import ("Random", "Scanner").
- a test may be a dict (kind "check"): the value is stored in a variable first, because a
  method that draws a random value returns a different value in every call. The tester
  prints the stored value and checks a condition on it (range or property).
- tester_helpers: helper methods of the tester (after main, inside "Tests - do not change").
- api: snippets from the documentation, shown under "Documentation:".
- jd markers: @DOC (documentation), @EXAMPLES (examples of the method in a form B question),
  @DEMOS (demo transcripts of a method that reads input).
"""

BAR = "    // " + "=" * 60
IND = "    "
JAVADOC_TITLE = None


def title_words(cls):
    words = cls.split("_", 1)[1]
    return "".join((" " + ch if ch.isupper() and k else ch) for k, ch in enumerate(words))


def java_str(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


def test_label(t):
    if isinstance(t, dict):
        return t["label"]
    return f"{t[0]} ==> {t[1]}"


def test_lines(t, void=False):
    if isinstance(t, dict):
        return [f"{t['type']} {t['var']} = {t['call']};",
                f'System.out.println("{java_str(t["label"])}    Actual: " + {t["var"]}',
                f'    + "    " + ({t["cond"]} ? "V PASS" : "X FAIL"));']
    call, expected = t
    if void:
        return [f'System.out.println("{java_str(call)}");',
                f'System.out.println("Expected: {java_str(expected)}");',
                'System.out.print("Actual:   ");',
                f"{call};",
                "System.out.println();"]
    label = java_str(f"{call} ==> {expected}")
    cond = f"{call}.equals({expected})" if expected.startswith('"') else f"{call} == {expected}"
    return [f'System.out.println("{label}    Actual: " + {call}',
            f'    + "    " + ({cond} ? "V PASS" : "X FAIL"));']


def example_lines(ex):
    if ex.get("examples"):
        return list(ex["examples"])
    return [test_label(t) for t in ex["tests"][:ex["n_ex"]]]


def api_lines(ex):
    out = []
    for k, a in enumerate(ex.get("api", [])):
        if k:
            out.append("")
        out += a.split("\n")
    return out


def method_block(m, solution):
    lines = [IND + m["decl"] + " {"]
    if solution:
        lines += [(IND * 2 + l).rstrip() for l in m["sol"]]
    else:
        lines.append(IND * 2 + "// TODO: write your method here")
        if m["default"] is not None:
            lines.append(IND * 2 + f"return {m['default']};")
    lines.append(IND + "}")
    return lines


def javadoc(ex, runs=None, demos=None):
    ms = ex["methods"]
    assert JAVADOC_TITLE, "javagen.JAVADOC_TITLE is not set"
    lines = ["/**", f" * Exercise: {JAVADOC_TITLE} – {title_words(ex['cls'])}", " *",
             " * Write a static method:" if len(ms) == 1 else " * Write two static methods:"]
    lines += [" *   " + m["decl"] for m in ms]
    lines.append(" *")
    jd = list(ex["jd"])
    if ex.get("api") and "@DOC" not in jd:
        jd += ["", "@DOC"]
    for l in jd:
        if l == "@DEMOS":
            for d, out in zip(ex.get("demos", []), demos or []):
                lines += [" *", " * " + d["en"]] + [" *   " + o for o in out.split("\n")]
        elif l == "@DOC":
            lines.append(" * Documentation:")
            lines += [(" *   " + a).rstrip() for a in api_lines(ex)]
        elif l == "@EXAMPLES":
            lines.append(" * Examples:")
            lines += [" *   " + e for e in example_lines(ex)]
        else:
            lines.append((" * " + l).rstrip())
    if ex["form"] == "A":
        lines += [" *", " * Examples:"] + [" *   " + l for l in example_lines(ex)]
    elif ex.get("random_runs"):
        for i, r in enumerate(runs or []):
            lines.append(" *")
            lines.append(" * Example run (the random values change from run to run):" if i == 0
                         else " * Another example run:")
            lines += [" *   " + l for l in r["output"].split("\n")]
    else:
        for i, r in enumerate(runs or []):
            lines.append(" *")
            lines.append(" * Input:" if i == 0 else " * Run the program again with the input:")
            lines += [" *   " + v for v in r["input"]]
            lines += [" *", " * Expected output:"]
            lines += [" *   " + l for l in r["output"].split("\n")]
    lines.append(" */")
    return lines


def source(ex, solution=False, runs=None, demos=None):
    out = []
    for imp in ex.get("imports", []):
        out.append(f"import java.util.{imp};")
    if ex.get("imports"):
        out.append("")
    out += javadoc(ex, runs, demos)
    out += [f"public class {ex['cls']} {{", ""]
    many = len(ex["methods"]) > 1
    out += [BAR, IND + ("// Complete the methods below" if many else "// Complete the method below"), BAR]
    for k, m in enumerate(ex["methods"]):
        if k:
            out.append("")
        out += method_block(m, solution)
    out.append("")
    if ex["form"] == "A":
        void = ex["methods"][0]["default"] is None
        out += [BAR, IND + "// Tests - do not change", BAR,
                IND + "public static void main(String [] args) {"]
        for t in ex["tests"]:
            out += [IND * 2 + l for l in test_lines(t, void)]
        out.append(IND + "}")
        for h in ex.get("tester_helpers", []):
            out.append("")
            out += [(IND + l).rstrip() for l in h]
    else:
        out += [BAR, IND + "// Write the main program below", BAR,
                IND + "public static void main(String [] args) {"]
        if solution:
            out += [(IND * 2 + l).rstrip() for l in ex["main_sol"]]
        else:
            out += [IND * 2 + "// TODO: write your program here", ""]
        out.append(IND + "}")
    out.append("}")
    return "\n".join(out) + "\n"


def check_class(ex, name):
    """A class that runs the examples of a form B question against the solution class."""
    cls = ex["cls"]
    lines = [f"public class {name} {{", "    public static void main(String [] args) {"]
    for t in ex["tests"]:
        if isinstance(t, dict):
            t = dict(t, call=f"{cls}.{t['call']}")
            lines += ["        " + l for l in test_lines(t)]
        else:
            call, exp = t
            q = f"{cls}.{call}"
            cond = f"{q}.equals({exp})" if exp.startswith('"') else f"{q} == {exp}"
            lines += [f'        System.out.println("{java_str(call + " ==> " + exp)}    Actual: " + {q}',
                      f'            + "    " + ({cond} ? "V PASS" : "X FAIL"));']
    lines += ["    }"]
    for h in ex.get("tester_helpers", []):
        lines += [""] + ["    " + l for l in h]
    lines += ["}"]
    return "\n".join(lines) + "\n"
