"""
names.py — the class names of the writing exercises must be unique in the whole unit
(unit4_shared.md 4.1), except the story classes and their run files, which keep their
name in every chapter. A given class (given/, 4.7) may be used in many questions and chapters,
but not with the name of an exercise class that is not a story. Run after merging chapters
(each chapter works on its own branch).

    python3 tools/writing4/names.py units/unit4

Reads every <chapter>/writing/exercises.py and src/<Class>/*.java below the folder.
Exit code 0 when there is no clash.
"""
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if len(sys.argv) == 2 else 2)
    root = sys.argv[1]
    where = defaultdict(list)          # name -> [chapter, ...] (not stories)
    stories, bad, n = set(), [], 0
    given = defaultdict(set)           # given class -> chapters
    for d, dirs, files in sorted(os.walk(root)):
        dirs.sort()
        if os.path.basename(d) != "writing" or "exercises.py" not in files:
            continue
        chapter = os.path.relpath(os.path.dirname(d), root)
        try:
            ch, exs = build.load(d)
        except build.BuildError as e:
            bad.append(f"{chapter}: {e}")
            continue
        for e in exs:
            n += 1
            for g in e.get("given", []):
                given[g].add(chapter)
            if e.get("base"):
                stories.add(e["base"])          # the base class of a story, with new members (4.8)
            names = {e["cls"]}
            src = os.path.join(d, "src", e["cls"])
            if os.path.isdir(src):
                names |= {f[:-5] for f in os.listdir(src) if f.endswith(".java")}
            if e.get("story"):
                stories.add(e["story"])
                names.discard(e["story"])
                if e.get("tester"):
                    names.add(e["cls"] + "Tester")
            else:
                names.add(e["cls"] + ("Tester" if e.get("tester") else "User"))
            for name in names:
                if name in build.FORBIDDEN_NAMES:
                    bad.append(f"{chapter}: {name} is a forbidden name (unit4_shared.md 4.1)")
                where[name].append(chapter)
    for name, chapters in sorted(where.items()):
        if name in stories:
            bad.append(f"{name}: a story name used outside its story ({', '.join(chapters)})")
        elif len(chapters) > 1:
            bad.append(f"{name}: in {len(chapters)} exercises ({', '.join(chapters)})")
    for g, chapters in sorted(given.items()):
        if g in where and g not in stories:
            bad.append(f"{g}: a given class ({', '.join(sorted(chapters))}) and an exercise class "
                       f"({', '.join(where[g])})")
    print(f"{n} exercises, {len(where)} class names, {len(stories)} stories, {len(given)} given classes")
    print("\n".join("  CLASH  " + b for b in bad) if bad else "ALL NAMES UNIQUE")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
