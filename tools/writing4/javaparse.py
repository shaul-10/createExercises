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


def empty_body(member, cls):
    """The member with an empty body: // TODO and a default return."""
    ind = _indent(member.code)
    head = member.code.split("{", 1)[0].rstrip()
    rt = member.return_type(cls)
    lines = [f"{head} {{", f"{ind}    // TODO: write your code here"]
    if rt and rt != "void":
        if rt not in PRIMITIVE_DEFAULT:
            raise JavaError(f"{member.signature()}: no default value for return type {rt} (not supported yet)")
        lines.append(f"{ind}    return {PRIMITIVE_DEFAULT[rt]};")
    lines.append(f"{ind}}}")
    return "\n".join(lines)


def _join(parts):
    """Members in order; a blank line before a member that had one in the source."""
    out = ""
    for k, (comment, code, blank) in enumerate(parts):
        text = ((comment + "\n") if comment.strip() else "") + code
        out += ("\n" if k and blank else "") + text.strip("\n") + "\n"
    return out.rstrip("\n")


def skeleton(src, level, constants=True, helpers=False):
    """
    level 1: constants, fields and declarations given, bodies empty.
    level 2: declarations given, no fields (constants as chosen).
    level 3: only 'public class X {}'.
    constants / helpers: are the constants / private helper methods given (with their code).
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
            parts.append((m.comment, empty_body(m, cls), m.blank_before))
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
            parts.append(("", empty_body(m, cls), True))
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
