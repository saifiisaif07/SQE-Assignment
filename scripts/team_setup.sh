#!/usr/bin/env bash
# Interactive team setup: asks for names, IDs and GitHub usernames, updates TEAM_ROLES.md,
# and writes team.env so scripts/generate_report.py can use the real names.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -f TEAM_ROLES.md ]]; then
  echo "TEAM_ROLES.md not found in $ROOT" >&2
  exit 1
fi

echo "TaskFlow SQE Assignment 3 — team setup"
echo "Press Ctrl+C at any time to abort. Nothing is written until all answers are collected."
echo

names=()
ids=()
handles=()
for i in 1 2 3; do
  echo "--- Member $i ---"
  read -r -p "Full name: " name
  read -r -p "Student ID: " sid
  read -r -p "GitHub username: " gh
  if [[ -z "${name// }" || -z "${sid// }" || -z "${gh// }" ]]; then
    echo "All three fields are required for Member $i." >&2
    exit 1
  fi
  names+=("$name")
  ids+=("$sid")
  handles+=("$gh")
done

echo
echo "You entered:"
for i in 0 1 2; do
  echo "  Member $((i + 1)): ${names[$i]} (${ids[$i]}, @${handles[$i]})"
done
read -r -p "Write these details? [y/N] " confirm
if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
  echo "Aborted; no files changed."
  exit 0
fi

M1_NAME="${names[0]}" M1_ID="${ids[0]}" M1_GH="${handles[0]}" \
M2_NAME="${names[1]}" M2_ID="${ids[1]}" M2_GH="${handles[1]}" \
M3_NAME="${names[2]}" M3_ID="${ids[2]}" M3_GH="${handles[2]}" \
python3 - <<'PY'
import os
from pathlib import Path

path = Path("TEAM_ROLES.md")
text = path.read_text()
for i in (1, 2, 3):
    text = text.replace("{{MEMBER%d_NAME}}" % i, os.environ["M%d_NAME" % i])
    text = text.replace("{{MEMBER%d_ID}}" % i, os.environ["M%d_ID" % i])
    text = text.replace("{{MEMBER%d_GITHUB}}" % i, os.environ["M%d_GH" % i])
path.write_text(text)

with open("team.env", "w") as fh:
    for i in (1, 2, 3):
        fh.write("MEMBER%d_NAME=%s\n" % (i, os.environ["M%d_NAME" % i]))
        fh.write("MEMBER%d_ID=%s\n" % (i, os.environ["M%d_ID" % i]))
        fh.write("MEMBER%d_GITHUB=%s\n" % (i, os.environ["M%d_GH" % i]))
print("Updated TEAM_ROLES.md and wrote team.env")
PY

echo
echo "Next steps:"
echo "  1. Regenerate the report with the real names:"
echo "       .venv/bin/python scripts/generate_report.py"
echo "       libreoffice --headless --convert-to pdf --outdir report report/SQE_Assignment_3_Completed_Report.docx"
echo "  2. Review TEAM_ROLES.md and fill in the PR URLs after pushing to GitHub."
echo "  3. Commit the updated docs:"
echo "       git add TEAM_ROLES.md team.env && git commit -m 'docs(team): record member names and roles'"
