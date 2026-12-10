"""
fix_spacing.py
--------------
Repairs whitespace lost around inline HTML tags in a file already translated by
translate_xml_03.py before the restore_edges fix (or by translate_xml.py).

Two symptoms it fixes:

  1. Whitespace stripped from the edge of a translated segment, taken back from
     the Hebrew source.
  2. A translated letter touching an inline tag directly, where the Hebrew had
     punctuation rather than a space at that boundary and so has no space to
     give back. A space is inserted.

Symptom it fixes:
    قم بتنزيل الفئةVars08_TripFuelCost.javaإلى بيئة العمل
instead of:
    قم بتنزيل الفئة Vars08_TripFuelCost.java إلى بيئة العمل

How: the translated file has exactly the same tag structure as the Hebrew source
(only the text between tags was replaced), so the two files can be split into the
same sequence of segments and each translated segment can take back the leading
and trailing whitespace of its Hebrew counterpart. Nothing else is touched.

Run this ONCE per file. It is idempotent — running it again changes nothing.
No API key needed, costs nothing.

Usage:
    python3 fix_spacing.py --heb Vars_2.1_codeQuestions_heb.xml \
                           --ar  Vars_2.1_codeQuestions_ar.xml

Writes the repaired file in place and keeps a backup as <name>.bak
"""

import argparse
import os
import re
import shutil
import sys

CDATA = re.compile(r'<!\[CDATA\[(.*?)\]\]>', re.DOTALL)
PRE = re.compile(r'<pre[^>]*>.*?</pre>', re.DOTALL | re.IGNORECASE)
TAG = re.compile(r'(<[^>]+>)')


def split_segments(html):
    """Split into the same (is_text, chunk) sequence translate_xml_03.py uses."""
    segments = []

    def non_pre(text):
        for part in TAG.split(text):
            if not part:
                continue
            segments.append((not TAG.match(part), part))

    last = 0
    for m in PRE.finditer(html):
        non_pre(html[last:m.start()])
        segments.append((False, m.group(0)))
        last = m.end()
    non_pre(html[last:])
    return segments


INLINE_GLUE = [
    (re.compile(r'([\u0600-\u06FF])(<(?:strong|a|code|em|b)\b)'), r'\1 \2'),
    (re.compile(r'(</(?:strong|a|code|em|b)>)([\u0600-\u06FF])'), r'\1 \2'),
]


def unglue(html, counters):
    """
    Insert a space wherever a translated letter touches an inline tag directly.

    Needed because restore_edges() can only give back what the Hebrew had, and the
    Hebrew often has no space there: "פקודת <strong>switch</strong>. ניתן להניח"
    starts the next segment with a period, not a space. Arabic moves that period
    to the end of the sentence and begins with a letter, so the text ends up glued
    to the tag. Only fires when a letter directly abuts the tag, so it never
    separates a tag from following punctuation.
    """
    for pattern, repl in INLINE_GLUE:
        html, n = pattern.subn(repl, html)
        counters["unglued"] += n
    return html


def repair_block(heb_block, ar_block, counters):
    heb_segs = split_segments(heb_block)
    ar_segs = split_segments(ar_block)

    if len(heb_segs) != len(ar_segs):
        # Structures diverged — text was probably lost, which this script cannot
        # repair. Still ungluing is safe, so do that much and flag the block.
        counters["skipped_blocks"] += 1
        return unglue(ar_block, counters)

    out = []
    for (is_text_he, he), (is_text_ar, ar) in zip(heb_segs, ar_segs):
        if not (is_text_he and is_text_ar) or not ar.strip():
            out.append(ar)
            continue
        lead = re.match(r'\s*', he).group(0)
        trail = re.search(r'\s*$', he).group(0)
        fixed = lead + ar.strip() + trail
        if fixed != ar:
            counters["fixed_segments"] += 1
        out.append(fixed)
    return unglue("".join(out), counters)


def main():
    p = argparse.ArgumentParser(description="Restore whitespace lost around inline tags.")
    p.add_argument("--heb", required=True, help="Original Hebrew XML")
    p.add_argument("--ar", required=True, help="Translated XML to repair in place")
    p.add_argument("--no-backup", action="store_true", help="Do not write a .bak file")
    args = p.parse_args()

    for path in (args.heb, args.ar):
        if not os.path.exists(path):
            print(f"Error: file not found: {path}")
            sys.exit(1)

    heb = open(args.heb, encoding="utf-8").read()
    ar = open(args.ar, encoding="utf-8").read()

    heb_blocks = CDATA.findall(heb)
    ar_matches = list(CDATA.finditer(ar))

    if len(heb_blocks) != len(ar_matches):
        print(f"Error: block count differs — {len(heb_blocks)} Hebrew vs "
              f"{len(ar_matches)} translated. Wrong file pair?")
        sys.exit(1)

    counters = {"fixed_segments": 0, "skipped_blocks": 0, "unglued": 0}
    result, offset = ar, 0
    for heb_block, m in zip(heb_blocks, ar_matches):
        repaired = repair_block(heb_block, m.group(1), counters)
        new_cdata = f"<![CDATA[{repaired}]]>"
        result = result[:m.start() + offset] + new_cdata + result[m.end() + offset:]
        offset += len(new_cdata) - (m.end() - m.start())

    glued_before = len(re.findall(r'[\u0600-\u06FF](<(?:strong|a|code|em|b)\b)|'
                                  r'(</(?:strong|a|code|em|b)>)[\u0600-\u06FF]', ar))
    glued_after = len(re.findall(r'[\u0600-\u06FF](<(?:strong|a|code|em|b)\b)|'
                                 r'(</(?:strong|a|code|em|b)>)[\u0600-\u06FF]', result))

    if not args.no_backup:
        shutil.copy2(args.ar, args.ar + ".bak")
        print(f"Backup: {args.ar}.bak")

    with open(args.ar, "w", encoding="utf-8") as f:
        f.write(result)

    print(f"Blocks: {len(heb_blocks)}   edge whitespace restored: {counters['fixed_segments']}"
          f"   spaces inserted at tags: {counters['unglued']}")
    if counters["skipped_blocks"]:
        print(f"  Warning: {counters['skipped_blocks']} block(s) skipped — "
              f"tag structure did not match the Hebrew source")
    print(f"Glued text/tag boundaries: {glued_before} -> {glued_after}")
    print(f"Repaired: {args.ar}")


if __name__ == "__main__":
    main()
