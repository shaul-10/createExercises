"""Load a chapter's exercise file for the writing-exercise tools.

Every tool takes one argument: the chapter folder, which holds exercises.py.
All outputs are written into that folder:
    work/                    compiled classes, inputs, screenshots (temporary)
    outputs.json             real run outputs        (run_all.py)
    <name>_heb.xml           the Moodle XML          (build.py)
    skeletons/, solutions/   the Java files          (build.py)
    htmls.json               question HTML           (build.py, used by render.py)
    <name>_solutions.md      reference solutions     (solutions_md.py)

exercises.py defines:
    EX         list of exercise dicts (format: see tools/README.md)
    CHAPTER    dict with the chapter's settings:
        name           file name base, e.g. "useObject_3.3_codeQ"
        title_he       for the solutions file heading, e.g. "פרק 3.3 (useObject)"
        topic_he       in the question heading:  "שאלה n – <topic_he> – <he>"
        topic_en       in the question name:     "Qn – <topic_en> – <en>"
        javadoc_title  in the JavaDoc:           "Exercise: <javadoc_title> – <words>"
        class_prefix   class names must be <class_prefix><nn>_<Name>
        allowed_methods  methods the solution may call without a documentation snippet
        forbid_loops   True: a loop in a reference solution is an error
        forbidden      strings that must not appear in the XML or in a solution
    MAIN_CHECK (optional)  {class: check(trace, output) -> bool} for exercises with
               random_main: checks the program output for every nextInt sequence.
"""
import importlib.util
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
REQUIRED = ("name", "title_he", "topic_he", "topic_en", "javadoc_title", "class_prefix",
            "allowed_methods", "forbid_loops", "forbidden")


def load():
    """Return (chapter_dir, module) for the folder given on the command line."""
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(f"usage: python3 {os.path.basename(sys.argv[0])} <chapter folder with exercises.py>")
    d = os.path.abspath(sys.argv[1])
    path = os.path.join(d, "exercises.py")
    if not os.path.isfile(path):
        sys.exit(f"not found: {path}")
    spec = importlib.util.spec_from_file_location("exercises", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    missing = [k for k in REQUIRED if k not in getattr(mod, "CHAPTER", {})]
    if missing:
        sys.exit(f"{path}: CHAPTER is missing {', '.join(missing)}")
    if not hasattr(mod, "MAIN_CHECK"):
        mod.MAIN_CHECK = {}
    return d, mod
