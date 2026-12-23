#!/bin/bash
# Bring in the latest version of this skill from GitHub.
#   ./update.sh --check    say whether a newer version is out; changes nothing
#   ./update.sh            update, then rebuild the dashboard page
# Your ideas, drafts, renders, footage and logos are not part of the repository and are left alone.
set -euo pipefail
cd "$(dirname "$0")"
top="$(git rev-parse --show-toplevel 2>/dev/null || true)"
[ -n "$top" ] && [ "$top" = "$(pwd -P)" ] || { echo "This copy was not made with git clone, so it cannot update itself. Install it again as the README says, then copy your ideas/, items/, out/ and assets/ folders across." >&2; exit 1; }
git fetch -q origin main || { echo "Could not reach GitHub, so I could not check for a newer version." >&2; exit 1; }
n="$(git rev-list --count HEAD..origin/main)"
[ "$n" = 0 ] && { echo "Up to date."; exit 0; }
echo "A newer version is out ($n change(s)):"; git log --format='  - %s' HEAD..origin/main
[ "${1:-}" = "--check" ] && exit 0
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "Not updated. These files came with the skill and were edited on this machine:" >&2; git status --short --untracked-files=no >&2; exit 1
fi
old="$(git rev-parse HEAD)"; git merge -q --ff-only origin/main
if [ -x .venv/bin/python ]; then
  git diff --quiet "$old" HEAD -- requirements.txt || .venv/bin/python -m pip install -q -r requirements.txt
  .venv/bin/python tracker/build.py
else echo "Run ./setup.sh base to finish."; fi
echo "Updated. Ask Claude to update the dashboard so the page shows it too."
