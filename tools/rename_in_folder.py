#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
rename_in_folder.py — replace a string in file NAMES and in file CONTENT,
across one folder.

Typical use: shorten a naming convention.

    # see what would happen (nothing is touched)
    python3 rename_in_folder.py --old codeQuestions --new codeQ

    # actually do it
    python3 rename_in_folder.py --old codeQuestions --new codeQ --apply

The script works on the folder it is pointed at (default: the current folder).
For every file in that folder it does two independent things:

  1. NAME    — if OLD appears in the file name, the file is renamed.
  2. CONTENT — if OLD appears inside the file, every occurrence is replaced.

That is how the .md instruction files get updated: they are simply files in
the same folder, so rule 2 catches them. No path is hard-coded anywhere.

Binary files (.pdf, .docx, .xlsx, images...) are never opened for content
replacement, only renamed if their name matches.

Options:
    --dir PATH        folder to work on            (default: .)
    --old TEXT        string to look for           (required)
    --new TEXT        string to replace it with    (required)
    --apply           perform the changes; without it, dry-run only
    --recursive       also descend into subfolders (default: off)
    --backup          keep a .bak copy of every file whose content changed
    --names-only      rename files, do not touch content
    --content-only    replace content, do not rename files
"""

import argparse
import os
import shutil
import sys

# Extensions we will read as text. Anything else is renamed but never opened.
TEXT_EXT = {
    ".md", ".txt", ".py", ".html", ".htm", ".xml", ".css", ".js",
    ".json", ".csv", ".java", ".sh", ".bat", ".yml", ".yaml", ".ini",
}

SKIP_DIRS = {".git", ".svn", "__pycache__", "node_modules", ".idea", ".vscode"}


def is_text_file(path):
    return os.path.splitext(path)[1].lower() in TEXT_EXT


def collect_files(root, recursive):
    """Return a list of file paths, deepest first (so renaming is safe)."""
    found = []
    if recursive:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for name in filenames:
                found.append(os.path.join(dirpath, name))
        found.sort(key=lambda p: p.count(os.sep), reverse=True)
    else:
        for name in sorted(os.listdir(root)):
            full = os.path.join(root, name)
            if os.path.isfile(full):
                found.append(full)
    return found


def replace_content(path, old, new, apply_changes, backup):
    """Replace OLD with NEW inside a text file. Returns number of hits."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    except (UnicodeDecodeError, OSError):
        return 0  # not really text, or unreadable — leave it alone

    hits = text.count(old)
    if hits == 0:
        return 0

    if apply_changes:
        if backup:
            shutil.copy2(path, path + ".bak")
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text.replace(old, new))
    return hits


def main():
    p = argparse.ArgumentParser(
        description="Replace a string in file names and file content, in one folder.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Example:\n"
               "  python3 rename_in_folder.py --old codeQuestions --new codeQ\n"
               "  python3 rename_in_folder.py --old codeQuestions --new codeQ --apply\n",
    )
    p.add_argument("--dir", default=".", help="folder to work on (default: current folder)")
    p.add_argument("--old", required=True, help="string to look for")
    p.add_argument("--new", required=True, help="string to replace it with")
    p.add_argument("--apply", action="store_true", help="perform changes (default is dry-run)")
    p.add_argument("--recursive", action="store_true", help="also descend into subfolders")
    p.add_argument("--backup", action="store_true", help="keep a .bak copy of edited files")
    p.add_argument("--names-only", action="store_true", help="rename only, do not edit content")
    p.add_argument("--content-only", action="store_true", help="edit content only, do not rename")
    args = p.parse_args()

    if args.names_only and args.content_only:
        print("Error: --names-only and --content-only cannot be used together.")
        sys.exit(1)
    if not args.old:
        print("Error: --old must not be empty.")
        sys.exit(1)
    if not os.path.isdir(args.dir):
        print(f"Error: folder not found: {args.dir}")
        sys.exit(1)

    root = os.path.abspath(args.dir)
    old, new = args.old, args.new

    print(f"Folder : {root}")
    print(f"Replace: {old!r}  ->  {new!r}")
    print("Mode   : " + ("APPLY — files will be changed" if args.apply
                         else "DRY RUN — nothing will be changed"))
    print("-" * 66)

    files = collect_files(root, args.recursive)
    renamed = edited = total_hits = 0
    collisions = []

    for path in files:
        folder, name = os.path.split(path)

        # --- content ---
        if not args.names_only and is_text_file(path):
            hits = replace_content(path, old, new, args.apply, args.backup)
            if hits:
                edited += 1
                total_hits += hits
                print(f"  edit   {name}  ({hits} occurrence{'s' if hits > 1 else ''})")

        # --- name ---
        if not args.content_only and old in name:
            new_name = name.replace(old, new)
            new_path = os.path.join(folder, new_name)
            if os.path.exists(new_path):
                collisions.append((name, new_name))
                print(f"  SKIP   {name}  ->  {new_name}  (target already exists)")
                continue
            print(f"  rename {name}  ->  {new_name}")
            if args.apply:
                os.rename(path, new_path)
            renamed += 1

    print("-" * 66)
    print(f"Files renamed        : {renamed}")
    print(f"Files edited         : {edited}  ({total_hits} occurrences)")
    if collisions:
        print(f"Skipped (collision)  : {len(collisions)}")
    if not args.apply and (renamed or edited):
        print("\nThis was a dry run. Re-run with --apply to make the changes.")
    elif not args.apply:
        print("\nNothing matched.")


if __name__ == "__main__":
    main()
