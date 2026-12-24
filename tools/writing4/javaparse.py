"""
Split a Java class (a full solution, formatted as in the course) into its members, and
derive from it the student skeleton and the interface.

A member is: its leading comments (JavaDoc or //), then a field / constant (ends with ';')
or a constructor / method (header + body in braces). Only one top-level class per file.
"""
import re

PRIMITIVE_DEFAULT = {
    "String": '""', "int": "0", "long": "0", "short": "0", "byte": "0",
    "double": "0.0", "float": "0.0", "boolean": "false", "char": "' '",
}
DEFAULT_LITERALS = set(PRIMITIVE_DEFAULT.values())


class JavaError(Exception):
    pass


def _scan(src):
    """Yield (index, char, in_code) skipping strings, chars and comments for brace counting."""
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            i = j
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            if j < 0:
                raise JavaError("unclosed comment")
            i = j + 2
            continue
        if c in "\"'":
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            i = j + 1
            continue
        yield i, c
        i += 1


def class_body(src):
    """Returns (header, body, footer): header up to and including the class '{'."""
    m = re.search(r"^public\s+class\s+(\w+)[^{]*\{", src, re.M)
    if not m:
        raise JavaError("no 'public class X {' at the start of a line")
    depth, start = 0, m.end() - 1
    for i, c in _scan(src):
        if i < start:
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return m.group(1), src[:m.end()], src[m.end():i], src[i:]
    raise JavaError("class braces do not balance")


class Member:
    def __init__(self, comment, code, blank_before=True):
        self.blank_before = blank_before    # a blank line before it in the source
        self.comment = comment          # leading comment lines (may be "")
        self.code = code                # declaration (and body)
        head = code.split("{", 1)[0] if "{" in code.split(";", 1)[0] or code.rstrip().endswith("}") else code
        self.head = " ".join(head.split())
        words = self.head.split("(")[0].split()
        self.mods = [w for w in words if w in ("public", "private", "protected", "static", "final")]
        self.is_block = code.rstrip().endswith("}")
        self.name = words[-1] if words else ""
        if not self.is_block:   # a field or constant: the name before '=' or ';'
            self.name = self.head.split("=")[0].rstrip(" ;").split()[-1]

    @property
    def kind(self):
        if not self.is_block:
            return "constant" if "static" in self.mods and "final" in self.mods else "field"
        return "method"

    def is_constructor(self, cls):
        return self.is_block and self.name == cls

    def return_type(self, cls):
        if self.is_constructor(cls):
            return None
        words = [w for w in self.head.split("(")[0].split() if w not in self.mods]
        return words[-2] if len(words) >= 2 else None

    @property
    def public(self):
        return "public" in self.mods

    def signature(self):
        """The declaration line, without body: 'public String toString()'."""
        return self.head.strip()

    def short_sig(self):
        """Name and parameter types: 'Seat(int, int)', 'toString()'. A field: its name."""
        if not self.is_block:
            return self.name
        params = self.head.split("(", 1)[1].rsplit(")", 1)[0].strip()
        types = [" ".join(p.split()[:-1]) for p in params.split(",")] if params else []
        return f"{self.name}({', '.join(types)})"


def members(src):
    """Split the class body into Member objects (in order)."""
    cls, header, body, footer = class_body(src)
    out, i, n = [], 0, len(body)
    spans = []
    depth = 0
    start = 0
    # find member ends at depth 0 of the body: ';' or the closing '}' of a block
    def end_of_line(j):
        """A member ends at the end of its line: a trailing // comment belongs to it."""
        e = body.find("\n", j)
        e = len(body) if e < 0 else e
        rest = body[j + 1:e].strip()
        return e if (not rest or rest.startswith("//")) else j + 1

    for j, c in _scan(body):
        if j < start:
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                e = end_of_line(j)
                spans.append((start, e))
                start = e
        elif c == ";" and depth == 0:
            e = end_of_line(j)
            spans.append((start, e))
            start = e
    tail = body[start:]
    for a, b in spans:
        chunk = body[a:b]
        lines = chunk.lstrip("\n").split("\n") if chunk.startswith("\n") else chunk.split("\n")
        blank = chunk.startswith("\n\n") or (chunk.startswith("\n") and chunk[1:].lstrip(" \t").startswith("\n"))
        # leading blank lines and comments belong to the member
        k = 0
        while k < len(lines) and not lines[k].strip():
            k += 1
        comment_lines = []
        code_start = k
        in_block = False
        for idx in range(k, len(lines)):
            s = lines[idx].strip()
            if in_block:
                comment_lines.append(lines[idx])
                if "*/" in s:
                    in_block = False
                continue
            if s.startswith("/*"):
                comment_lines.append(lines[idx])
                in_block = "*/" not in s
                continue
            if s.startswith("//") or (not s and comment_lines):
                comment_lines.append(lines[idx])
                continue
            code_start = idx
            break
        code = "\n".join(lines[code_start:])
        out.append(Member("\n".join(comment_lines), code, blank))
    return cls, header, out, tail, footer


def _indent(member_code):
    first = member_code.split("\n")[0]
    return first[:len(first) - len(first.lstrip())]


def default_object(name, src):
    """new Seat(0, 0): the first public constructor of a given class, with a default value for
    each parameter by its type."""
    first = next((m for m in members(src)[2] if m.public and m.is_constructor(name)), None)
    if first is None:
        raise JavaError(f"no default object of {name} for the skeleton: given/{name}.java has no public constructor")
    params = first.short_sig().split("(", 1)[1][:-1]
    values = []
    for t in (params.split(", ") if params else []):
        t = t.removeprefix("final ")
        if t not in PRIMITIVE_DEFAULT:
            raise JavaError(f"no default object of {name} for the skeleton: its first constructor "
                            f"{first.short_sig()} has a parameter of type {t} (only primitives and String)")
        values.append(f"({t}) 0" if t in ("byte", "short") else PRIMITIVE_DEFAULT[t])
    return f"new {name}({', '.join(values)})"


def empty_body(member, cls, given=None, stub=False):
    """The member with an empty body: // TODO and a default return (a primitive or String: its
    default value; the class itself: this; a given class: default_object, so that the run of the
    skeleton goes on to all the checks, and no null, which is not in the unit).
    given: {class name: source}. stub: for the compiler only, any other class returns null."""
    ind = _indent(member.code)
    head = member.code.split("{", 1)[0].rstrip()
    rt = member.return_type(cls)
    lines = [f"{head} {{", f"{ind}    // TODO: write your code here"]
    if rt and rt != "void":
        if rt in PRIMITIVE_DEFAULT:
            lines.append(f"{ind}    return {PRIMITIVE_DEFAULT[rt]};")
        elif rt == cls and "static" not in member.mods:
            lines.append(f"{ind}    return this;")      # an object of the class itself: compiles,
                                                        # no null (not in the unit, NPE in the run file)
        elif rt == cls:
            raise JavaError(f"{member.signature()}: a static method that returns {cls}: "
                            "no default value for the skeleton (not supported yet)")
        elif stub:
            lines.append(f"{ind}    return null;")
        elif rt in (given or {}):
            try:
                lines.append(f"{ind}    return {default_object(rt, given[rt])};")
            except JavaError as x:
                raise JavaError(f"{member.signature()}: {x}") from None
        else:
            raise JavaError(f"{member.signature()}: returns {rt}, which is not a given class (given=[...]): "
                            "no default value for the skeleton")
    lines.append(f"{ind}}}")
    return "\n".join(lines)


def _join(parts):
    """Members in order; a blank line before a member that had one in the source."""
    out = ""
    for k, (comment, code, blank) in enumerate(parts):
        text = ((comment + "\n") if comment.strip() else "") + code
        out += ("\n" if k and blank else "") + text.strip("\n") + "\n"
    return out.rstrip("\n")


def skeleton(src, level, constants=True, helpers=False, given=None):
    """
    level 1: constants, fields and declarations given, bodies empty.
    level 2: declarations given, no fields (constants as chosen).
    level 3: only 'public class X {}'.
    constants: are the constants given.
    helpers: the private helper methods - False: not given; True: given with their code;
    "declare": declared with an empty body (TODO), like a public method.
    given: the given classes, {name: source} (empty_body).
    """
    cls, header, ms, tail, footer = members(src)
    if level == 3:
        return f"{header.rstrip()}\n\n}}\n"
    parts = []
    for m in ms:
        if m.kind == "constant":
            if constants:
                parts.append((m.comment, m.code, m.blank_before))
        elif m.kind == "field":
            if level == 1:
                parts.append((m.comment, m.code, m.blank_before))
        elif m.public or m.is_constructor(cls):
            parts.append((m.comment, empty_body(m, cls, given), m.blank_before))
        elif helpers == "declare":
            parts.append((m.comment, empty_body(m, cls, given), m.blank_before))
        elif helpers:
            parts.append((m.comment, m.code, m.blank_before))
    return f"{header.rstrip()}\n{_join(parts)}\n}}\n".replace("{\n", "{\n", 1)


def interface_stub(src):
    """A compilable version with only the public interface (constructors and public methods,
    empty bodies, constants, no fields): used to check that the run file compiles against
    the interface (level 3)."""
    cls, header, ms, tail, footer = members(src)
    parts = []
    for m in ms:
        if m.kind == "constant":
            parts.append(("", m.code, m.blank_before))
        elif m.kind == "method" and (m.public or m.is_constructor(cls)):
            parts.append(("", empty_body(m, cls, stub=True), True))
    return f"{header.rstrip()}\n{_join(parts)}\n}}\n"


def interface(src):
    """Signatures of the public constructors and methods (and public constants)."""
    cls, header, ms, tail, footer = members(src)
    out = []
    for m in ms:
        if m.kind == "constant" and m.public:
            out.append(m.code.strip().rstrip(";"))
        elif m.kind == "method" and m.public:
            out.append(m.signature())
    return out


# ── continuation: the class handed over by the previous chapter, plus new members ──

def _key(m):
    """Identity of a member across chapters: a method by its declaration, a field by name."""
    return ("m", m.signature()) if m.is_block else ("f", m.name)


def _norm(text):
    return "\n".join(line.rstrip() for line in text.strip("\n").split("\n"))


def find_member(src, sig):
    """The member of a class by short_sig ('Seat(int, int)'), or None."""
    return next((m for m in members(src)[2] if m.short_sig() == " ".join(sig.split())), None)


def _with_todo(code, note):
    """A method or constructor with its body as it is and a TODO line at the top of the body."""
    first, rest = code.split("\n", 1)
    body_line = next((l for l in rest.split("\n") if l.strip()), "")
    indent = body_line[:len(body_line) - len(body_line.lstrip())] or "        "
    return f"{first}\n{indent}// TODO: {note}\n{rest}"


def continuation(prev_src, sol_src, level, constants=True, helpers=False, fill=False, changed=(),
                 javadoc=False, given=None):
    """
    The skeleton of a continuation question: the previous chapter's file exactly as it is,
    with the solution's new members added (methods with an empty body; at level 3 the new
    methods are not declared). New constructors come after the last constructor, new methods at
    the end. Returns (skeleton, new_names, errors):
    fill=True: every new member with its code (the full solution in the layout of the
    skeleton: this is the file handed over to the next chapter).
    new_names = names of the new public methods / constructors (to check that the tests
    exercise them); errors = members of prev that the solution changed or dropped.
    changed: members of prev that this chapter changes, by short_sig ('Seat(int, int)'),
    as a list or as a dict {sig: TODO note}. In the skeleton such a member keeps its old
    code from prev with a TODO line at the top of the body; with fill=True it gets the
    solution's code. Every other member of prev must stay exactly as it is.
    javadoc=True (4.6): the class and members of prev without a JavaDoc comment may get one
    in the solution (their code stays as it is); with fill=True they get it.
    """
    notes = dict(changed) if isinstance(changed, dict) else {c: None for c in changed}
    notes = {" ".join(k.split()): v or "update this for the new requirements" for k, v in notes.items()}
    cls, p_header, p_ms, p_tail, p_footer = members(prev_src)
    cls2, s_header, s_ms, s_tail, s_footer = members(sol_src)
    errors = []
    if cls != cls2:
        return None, set(), [f"prev is class {cls}, the solution is class {cls2}"]
    new_class_doc = javadoc and not class_doc(p_header)
    if _norm(p_header) != _norm(JAVADOC.sub("", s_header) if new_class_doc else s_header):
        errors.append("the class header differs from prev")
    s_by_key = {_key(m): m for m in s_ms}
    p_sigs = {m.short_sig() for m in p_ms}
    for sig in notes:
        if sig not in p_sigs:
            errors.append(f"changed '{sig}' is not a member of prev (members: {', '.join(sorted(p_sigs))})")
    replace = []                        # (old text in prev, new text)
    for m in p_ms:
        s = s_by_key.get(_key(m))
        if m.short_sig() in notes:
            if s is None:
                errors.append(f"changed '{m.short_sig()}' is missing in the solution")
            elif not m.is_block:
                errors.append(f"changed '{m.short_sig()}': only a method or a constructor can be changed")
            elif _norm(s.code) == _norm(m.code):
                errors.append(f"changed '{m.short_sig()}' is the same in the solution as in prev")
            elif fill:
                replace.append((m, s.comment if s.comment.strip() else m.comment, s.code))
            else:
                replace.append((m, m.comment, _with_todo(m.code, notes[m.short_sig()])))
        elif s is None:
            errors.append(f"'{m.signature()}' of prev is missing in the solution")
        elif javadoc and not has_javadoc(m.comment) and _norm(s.code) == _norm(m.code):
            if fill and _norm(s.comment) != _norm(m.comment):
                replace.append((m, s.comment, m.code))      # the JavaDoc added in this chapter
        elif _norm(s.comment) != _norm(m.comment) or _norm(s.code) != _norm(m.code):
            errors.append(f"'{m.signature()}' differs from prev (the given part must stay as it is)")
    p_keys = {_key(m) for m in p_ms}
    new = [m for m in s_ms if _key(m) not in p_keys]
    new_fields, new_methods, names = [], [], set()
    new_ctors = []
    for m in new:
        if fill:
            if not m.is_block:
                new_fields.append(m)
            elif m.is_constructor(cls):
                new_ctors.append((m.code, m.comment))
            else:
                new_methods.append(("", m.code, m.comment))
            if m.is_block and (m.public or m.is_constructor(cls)):
                names.add(m.name)
        elif m.kind == "constant":
            if constants:
                new_fields.append(m)
        elif m.kind == "field":
            if level == 1:
                new_fields.append(m)
        elif m.public or m.is_constructor(cls):
            names.add(m.name)
            if level < 3 and m.is_constructor(cls):
                new_ctors.append((empty_body(m, cls, given), m.comment))
            elif level < 3:
                new_methods.append(("", empty_body(m, cls, given), m.comment))
        elif helpers == "declare" and level < 3:
            new_methods.append(("", empty_body(m, cls, given), m.comment))        # a private helper, declared
        elif helpers and level < 3:
            new_methods.append(("", m.code, m.comment))                    # a private helper, given

    def text(comment, code):
        return "\n" + ((comment.strip("\n") + "\n") if comment.strip() else "") + code.strip("\n") + "\n"

    out = prev_src
    for m, comment, code in replace:
        old = (m.comment.rstrip("\n") + "\n" if m.comment.strip() else "") + m.code
        new = (comment.rstrip("\n") + "\n" if comment.strip() else "") + code
        if out.count(old) != 1:
            old, new = m.code, code
        out = out.replace(old, new, 1)
    # new constants and fields: constants first, as in the independent exercises
    new_consts = [m for m in new_fields if m.kind == "constant"]
    new_vars = [m for m in new_fields if m.kind != "constant"]
    p_consts = [m for m in p_ms if m.kind == "constant"]
    p_vars = [m for m in p_ms if m.kind == "field"]

    def after(m):
        """The index just after the line of a member of prev in out."""
        at = out.index(m.code) + len(m.code)
        return out.index("\n", at) + 1 if "\n" in out[at:] else len(out)

    def top():
        """The index of the first line of the class body."""
        at = len(p_header)
        return at + 1 if out[at:at + 1] == "\n" else at

    def lines(ms, first_blank):
        return "".join(("\n" if (k or first_blank) and m.blank_before else "")
                       + text(m.comment, m.code)[1:] for k, m in enumerate(ms))

    if new_vars:
        if p_vars:
            at, block = after(p_vars[-1]), lines(new_vars, True)
        elif p_consts:
            at, block = after(p_consts[-1]), "\n" + lines(new_vars, False)
        else:
            at = top()
            block = lines(new_vars, False) + ("\n" if out[at:at + 1] not in ("\n", "}") else "")
        out = out[:at] + block + out[at:]
    if new_consts:
        if p_consts:
            at, block = after(p_consts[-1]), lines(new_consts, True)
        else:
            at = top()
            block = lines(new_consts, False) + ("\n" if out[at:at + 1] not in ("\n", "}") else "")
        out = out[:at] + block + out[at:]
    if new_ctors:                       # after the last constructor (constants, fields, constructors, methods)
        block = "".join(text(comment, code) for code, comment in new_ctors)
        now = members(out)[2]
        before = [m for m in now if m.is_block and m.is_constructor(cls)] or [m for m in now if not m.is_block]
        if before:
            at = after(before[-1])
            out = out[:at] + block + out[at:]
        else:
            at = top()
            out = out[:at] + block[1:] + ("\n" if out[at:at + 1] not in ("\n", "}") else "") + out[at:]
    if new_methods:
        end = out.rstrip().rfind("}")
        body = out[:end].rstrip("\n") + "\n"
        for _, code, comment in new_methods:
            body += text(comment, code)
        out = body + out[end:]
    if fill and new_class_doc:
        out = s_header + out[len(p_header):]
    return out, names, errors


# ── JavaDoc (4.6): TODO lines in the skeleton, completeness of the solution ──

JAVADOC = re.compile(r"[ \t]*/\*\*.*?\*/[ \t]*\n?", re.S)
JAVADOC_TODO = "// TODO: write a JavaDoc comment"


def has_javadoc(comment):
    return "/**" in comment


def documented(m, cls):
    """The members that need JavaDoc: constructors, public methods, public constants."""
    return (m.is_block and (m.public or m.is_constructor(cls))) or (not m.is_block and m.public)


def class_doc(header):
    """The JavaDoc of the class in the header, or ''."""
    decl = re.search(r"^public\s+class\b", header, re.M)
    m = list(JAVADOC.finditer(header[:decl.start()]))
    return m[-1].group() if m and not header[m[-1].end():decl.start()].strip() else ""


def javadoc_todo(src, keep=()):
    """
    The skeleton of a JavaDoc exercise: the class and every documented member get a TODO
    line in place of their JavaDoc (or above them, when they have none). keep: members
    (by short_sig, and "class") whose JavaDoc is given (it came with prev) - left as they are.
    """
    cls, header, ms, tail, footer = members(src)
    out = src
    doc = class_doc(header)
    if "class" not in keep:
        decl = re.search(r"^public\s+class\b", header, re.M).start()
        new_header = (header[:decl - len(doc)] if doc else header[:decl]) + JAVADOC_TODO + "\n" + header[decl:]
        out = new_header + out[len(header):]
    for m in ms:
        if not documented(m, cls) or m.short_sig() in keep:
            continue
        ind = m.code[:len(m.code) - len(m.code.lstrip())] or _indent(m.code)
        rest = JAVADOC.sub("", m.comment).strip("\n") if m.comment.strip() else ""
        new = ind + JAVADOC_TODO + "\n" + (rest + "\n" if rest.strip() else "") + m.code
        old = (m.comment.rstrip("\n") + "\n" if m.comment.strip() else "") + m.code
        if out.count(old) != 1:
            raise JavaError(f"{m.signature()}: cannot place the JavaDoc TODO line")
        out = out.replace(old, new, 1)
    return out


def javadoc_missing(src):
    """Missing JavaDoc in a solution: the class (@author, @version) and every documented
    member (@param for every parameter, @return for a non-void method)."""
    cls, header, ms, tail, footer = members(src)
    errs = []
    doc = class_doc(header)
    if not doc:
        errs.append(f"class {cls}: no JavaDoc comment")
    else:
        errs += [f"class {cls}: no {t} in its JavaDoc" for t in ("@author", "@version") if t not in doc]
    for m in ms:
        if not documented(m, cls):
            continue
        if not has_javadoc(m.comment):
            errs.append(f"'{m.signature()}': no JavaDoc comment")
            continue
        if m.is_block:
            params = m.head.split("(", 1)[1].rsplit(")", 1)[0].strip()
            for p in (params.split(",") if params else []):
                name = p.split()[-1]
                if not re.search(rf"@param\s+{re.escape(name)}\b", m.comment):
                    errs.append(f"'{m.signature()}': no @param {name}")
            rt = m.return_type(cls)
            if rt and rt != "void" and "@return" not in m.comment:
                errs.append(f"'{m.signature()}': no @return")
    return errs


def norm_sig(sig):
    """'Seat( int,int )' -> 'Seat(int, int)'; a constant name or "class" as it is."""
    sig = " ".join(sig.split())
    sig = re.sub(r"\s*\(\s*", "(", sig)
    sig = re.sub(r"\s*\)", ")", sig)
    return re.sub(r"\s*,\s*", ", ", sig)


def doc_keys(src, cls):
    """The members that can have JavaDoc: "class" and every documented member (short_sig)."""
    return ["class"] + [m.short_sig() for m in members(src)[2] if documented(m, cls)]


def copy_docs(dst, sol, keys):
    """dst with the JavaDoc of the solution for these keys ("class", short_sig)."""
    cls, d_header, d_ms, _, _ = members(dst)
    _, s_header, s_ms, _, _ = members(sol)
    out = dst
    if "class" in keys:
        doc = class_doc(s_header)
        old = class_doc(d_header)
        if doc and old != doc:
            decl = re.search(r"^public\s+class\b", d_header, re.M).start()
            new_header = d_header[:decl - len(old)] + doc + d_header[decl:]
            out = new_header + out[len(d_header):]
    s_by = {m.short_sig(): m for m in s_ms}
    for m in d_ms:
        s = s_by.get(m.short_sig())
        if m.short_sig() not in keys or s is None or not has_javadoc(s.comment) or has_javadoc(m.comment):
            continue
        old = (m.comment.rstrip("\n") + "\n" if m.comment.strip() else "") + m.code
        rest = m.comment.strip("\n")
        new = s.comment.rstrip("\n") + "\n" + (rest + "\n" if rest.strip() else "") + m.code
        if out.count(old) == 1:
            out = out.replace(old, new, 1)
    return out


# ── the documentation page (docpage=True): what javadoc shows, from the solution ──

def parse_javadoc(comment):
    """A /** */ comment -> (description, [(tag, text)]). Leading '*' and spaces removed."""
    m = re.search(r"/\*\*(.*?)\*/", comment or "", re.S)
    if not m:
        return "", []
    lines = [re.sub(r"^\s*\*?\s?", "", line) for line in m.group(1).split("\n")]
    desc, tags = [], []
    for line in lines:
        t = line.strip()
        if t.startswith("@"):
            name, _, text = t.partition(" ")
            tags.append([name, text.strip()])
        elif tags:
            tags[-1][1] = (tags[-1][1] + " " + t).strip()
        else:
            desc.append(t)
    return " ".join(x for x in desc if x).strip(), [tuple(t) for t in tags]


def doc_model(src):
    """The content of the documentation page of a class: its description, author, version,
    and the public constants, constructors and methods with their description, parameters
    and return value - in the order of the source."""
    cls, header, ms, _, _ = members(src)
    desc, tags = parse_javadoc(class_doc(header))
    model = dict(cls=cls, desc=desc, author=[t for n, t in tags if n == "@author"],
                 version=[t for n, t in tags if n == "@version"], fields=[], ctors=[], methods=[])
    for m in ms:
        if not documented(m, cls):
            continue
        d, t = parse_javadoc(m.comment)
        item = dict(sig=m.signature() if m.is_block else m.head.split("=")[0].strip().rstrip(";").strip(),
                    desc=d, params=[tuple(x.split(" ", 1)) if " " in x else (x, "") for n, x in t if n == "@param"],
                    ret=next((x for n, x in t if n == "@return"), None))
        model["fields" if not m.is_block else "ctors" if m.is_constructor(cls) else "methods"].append(item)
    return model
