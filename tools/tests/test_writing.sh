#!/usr/bin/env bash
# Regression test of the writing-exercise tools (tools/writing/).
# Rebuilds unit 3.3 from tools/tests/writing_3_3/exercises.py in a temporary folder and
# checks that the XML is byte-identical to units/unit3/3.3/examples/useObject_3.3_codeQ_heb.xml.
# Run from anywhere:  bash tools/tests/test_writing.sh
set -euo pipefail
unset JAVA_TOOL_OPTIONS
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/test_writing.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT
cp "$ROOT/tools/tests/writing_3_3/exercises.py" "$TMP/"
W="$ROOT/tools/writing"
python3 "$W/run_all.py" "$TMP" | tail -1 | grep -qx "ALL OK" || { echo "FAIL: run_all"; exit 1; }
python3 "$W/build.py" "$TMP" > /dev/null
python3 "$W/verify.py" "$TMP" | tail -1 | grep -qx "ALL CHECKS PASSED" || { echo "FAIL: verify"; exit 1; }
python3 "$W/solutions_md.py" "$TMP" > /dev/null
cmp "$TMP/useObject_3.3_codeQ_heb.xml" "$ROOT/units/unit3/3.3/examples/useObject_3.3_codeQ_heb.xml" \
    || { echo "FAIL: XML differs from units/unit3/3.3/examples"; exit 1; }
echo "PASS: writing tools rebuild 3.3 identically"
