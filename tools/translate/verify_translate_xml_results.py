"""
verify_translate_xml_results.py
-------------------------------
Structural verification of a Moodle XML question file translated by
translate_xml.py (tools/translate), against its Hebrew source.

WHAT IT DOES
    Compares the translated file to the Hebrew original and confirms that the
    translation changed the text and NOTHING else: same questions, same markup,
    same attached Java files, same run-example blocks.

    It checks structure, not language. It cannot tell you whether the Arabic is
    good — only that nothing was lost, duplicated, corrupted or glued together.
    Read a couple of questions yourself as well.

    Needs no API key, no internet, and costs nothing. It never modifies either file.

WHY IT EXISTS
    A translation can fail silently. The worst case seen in this project: a text
    segment came back empty from the model and was written over the question body,
    so two questions lost their entire text with no error message anywhere. The
    file was still valid XML and still imported into Moodle. The "tag sequence"
    and "text nodes lost" checks below exist specifically to catch that.

USAGE
    python3 verify_translate_xml_results.py <hebrew_file> <translated_file>

    python3 verify_translate_xml_results.py \\
        Vars_2.1_codeQuestions_heb.xml Vars_2.1_codeQuestions_ar.xml

    Check a whole folder at once:
        for f in *_heb.xml; do
            echo "=== $f"
            python3 verify_translate_xml_results.py "$f" "${f/_heb/_ar}"
        done

OPTIONS
    -q, --quiet     print only failures and the final verdict
    -h, --help      this text

OUTPUT
    One line per check, PASS or FAIL, then a verdict line.

        PASS  tag sequence identical in every question
        FAIL  no text nodes lost  — suspect Q7, Q10

    Exit code 0 = everything passed, 1 = at least one check failed, so the script
    can be used in a loop or a makefile.

WHAT EACH CHECK MEANS
    XML well-formed              Moodle will reject the file otherwise. If this
                                 fails nothing else runs.
    question count               A question vanished or was duplicated.
    java base64 byte-identical   The attached .java files must be untouched. They
                                 are English and must never be translated.
    java filenames identical     The download links must still resolve.
    CDATA block count            One block = one question body.
    tag sequence identical       Every HTML tag, in order, must match the source.
                                 Catches dropped, added or reordered markup. Note
                                 it does NOT catch missing text on its own — when
                                 two questions lost their bodies, the tags were
                                 still intact and this check passed.
    no text nodes lost           A text node that had Hebrew is now empty. This is
                                 the silent-deletion failure described above, and
                                 the check that actually caught it.
    <pre> blocks unchanged       Run examples and expected output stay in English,
                                 left-to-right, byte for byte.
    no empty paragraphs          A <p> left containing only a <br> is the visible
                                 symptom of a deleted sentence.
    @@PLUGINFILE@@ links         Each question must keep its download link.
    dir=rtl preserved            Arabic is right-to-left like Hebrew; the count
                                 must not change.
    no Hebrew left               Any Hebrew remaining means a segment was skipped
                                 or a retry failed. Check the run log for WARNING.
    Arabic present               Sanity check that translation happened at all.
    no text glued to inline tags Catches "الفئةVars08_TripFuelCost.java" — a lost
                                 space between text and an inline tag.
    entity kept                  &times; &radic; &sup2; &ndash; &amp; carry
                                 formulas and units and must survive.

IF SOMETHING FAILS
    tag sequence / text nodes lost / empty paragraphs
        Text was lost. Re-run the translation for that file; there is nothing to
        repair, the words never arrived. Check the run log for WARNING lines.
    no text glued to inline tags
        Cosmetic and repairable in place with fix_spacing.py.
    no Hebrew left
        Some segments were never translated. The run log will name them.
    java base64 / <pre> blocks
        Serious — the translator touched something it must not. Do not import.
"""

import argparse
import re
import sys
import xml.etree.ElementTree as ET

CDATA = re.compile(r'<!\[CDATA\[(.*?)\]\]>', re.DOTALL)
PRE = re.compile(r'<pre[^>]*>.*?</pre>', re.DOTALL | re.IGNORECASE)
TAGS = re.compile(r'<[^>]+>')
HEB = re.compile(r'[\u0590-\u05FF]')
ARB = re.compile(r'[\u0600-\u06FF]')
GLUED = re.compile(r'[\u0600-\u06FF]<(?:strong|a|code|em|b)\b'
                   r'|</(?:strong|a|code|em|b)>[\u0600-\u06FF]')


def main():
    p = argparse.ArgumentParser(
        prog="verify_translate_xml_results.py",
        description="Verify a translated Moodle XML against its Hebrew source. "
                    "Checks structure only, never content quality. "
                    "Reads both files, modifies neither.",
        epilog="Exit code 0 = all checks passed, 1 = at least one failed.\n"
               "Full documentation is in the docstring at the top of this file.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("hebrew", help="Original Hebrew XML file")
    p.add_argument("translated", help="Translated XML file to verify")
    p.add_argument("-q", "--quiet", action="store_true",
                   help="Print only failures and the final verdict")
    args = p.parse_args()

    try:
        S = open(args.hebrew, encoding="utf-8").read()
        D = open(args.translated, encoding="utf-8").read()
    except FileNotFoundError as e:
        print(f"Error: {e.filename} not found")
        sys.exit(1)

    fails = []

    def check(label, ok, detail=""):
        if not ok:
            fails.append(label)
        if ok and args.quiet:
            return
        print(f"{'PASS' if ok else 'FAIL'}  {label}{('  — ' + detail) if detail else ''}")

    print(f"Source:     {args.hebrew}")
    print(f"Translated: {args.translated}\n")

    try:
        a, b = ET.parse(args.hebrew).getroot(), ET.parse(args.translated).getroot()
        check("XML well-formed", True)
    except ET.ParseError as e:
        check("XML well-formed", False, str(e))
        print("\nFAILED — file is not valid XML, remaining checks skipped.")
        sys.exit(1)

    qa, qb = a.findall("question"), b.findall("question")
    check("question count", len(qa) == len(qb), f"{len(qa)} -> {len(qb)}")

    fa, fb = a.findall(".//file"), b.findall(".//file")
    check("java base64 byte-identical",
          [x.text for x in fa] == [y.text for y in fb], f"{len(fa)} files")
    check("java filenames identical",
          [x.get("name") for x in fa] == [y.get("name") for y in fb])

    sc, dc = CDATA.findall(S), CDATA.findall(D)
    check("CDATA block count", len(sc) == len(dc), f"{len(sc)} -> {len(dc)}")

    bad = [i + 1 for i, (h, r) in enumerate(zip(sc, dc))
           if TAGS.findall(h) != TAGS.findall(r)]
    check("tag sequence identical in every question", not bad,
          "differs in Q" + ", Q".join(map(str, bad)) if bad else "")

    missing = []
    for i, (h, r) in enumerate(zip(sc, dc), 1):
        hn = [t for t in TAGS.split(PRE.sub("", h)) if HEB.search(t)]
        rn = [t for t in TAGS.split(PRE.sub("", r)) if t.strip()]
        if len(rn) < len(hn):
            missing.append(i)
    check("no text nodes lost", not missing,
          "suspect Q" + ", Q".join(map(str, missing)) if missing else "")

    check("<pre> blocks unchanged", PRE.findall(S) == PRE.findall(D),
          f"{len(PRE.findall(S))} blocks")

    empty_re = re.compile(r'<p[^>]*>\s*(?:<br>\s*)?</p>|<p[^>]*>\s*<br>')
    check("no empty paragraphs introduced",
          len(empty_re.findall(D)) <= len(empty_re.findall(S)),
          f"{len(empty_re.findall(S))} -> {len(empty_re.findall(D))}")

    check("@@PLUGINFILE@@ links", S.count("@@PLUGINFILE@@") == D.count("@@PLUGINFILE@@"),
          f"{S.count('@@PLUGINFILE@@')} -> {D.count('@@PLUGINFILE@@')}")
    check('dir="rtl" preserved', S.count('dir="rtl"') == D.count('dir="rtl"'),
          f"{S.count('dir=\"rtl\"')} -> {D.count('dir=\"rtl\"')}")

    heb_left = HEB.findall(D)
    check("no Hebrew left", not heb_left, f"{len(heb_left)} chars remain" if heb_left else "")
    check("translation present", bool(ARB.search(D)), f"{len(ARB.findall(D))} Arabic chars")

    glued = len(GLUED.findall(D))
    check("no text glued to inline tags", glued == 0,
          f"{glued} spots — fix_spacing.py can repair this" if glued else "")

    for ent in ("&times;", "&radic;", "&sup2;", "&ndash;", "&amp;"):
        if S.count(ent):
            check(f"entity {ent} kept", D.count(ent) >= S.count(ent),
                  f"{S.count(ent)} -> {D.count(ent)}")

    print()
    if fails:
        print(f"{len(fails)} CHECK(S) FAILED: " + ", ".join(fails))
        print("See 'IF SOMETHING FAILS' at the top of this file.")
        sys.exit(1)
    print("ALL CHECKS PASSED — structure is intact.")
    print("Structure only. Read a few questions to judge the Arabic itself.")
    sys.exit(0)


if __name__ == "__main__":
    main()
