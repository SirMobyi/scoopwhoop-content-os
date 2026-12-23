#!/bin/bash
# Set up this skill and the tools it works with. Each tool comes from its own maker's repository, at the version this
# skill was tested with. Nothing is installed unless you name it.
#   ./setup.sh                 show what is here, what is missing and how big it is
#   ./setup.sh base            the skill's own Python packages
#   ./setup.sh sound           earshot + real-sound: listen to, check and build soundtracks
#   ./setup.sh copy            slopmonster: the copy review step
#   ./setup.sh motion          HyperFrames: captions, motion graphics, explainers
#   ./setup.sh films           lemo-opuscar: animated film styles (optional)
# Name several at once: ./setup.sh base sound copy motion
# Anything already installed is left as it is.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; SKILLS="$HOME/.claude/skills"; LIB="$HOME/.local/share"
EARSHOT=591fa3e028032e6dce56620a20e932e35667e8d8
SLOP=3fc9787d9337b57c599a80afbefbbb3be5a8eb0b
have() { command -v "$1" >/dev/null 2>&1; }
need() { have "$1" || { echo "$1 is needed first${2:+: $2}" >&2; exit 1; }; }
plugin() { [ -d "$HOME/.claude/plugins/cache/$1" ]; }
row() { if eval "$2" >/dev/null 2>&1; then printf '  %-8s ready     %s\n' "$1" "$3"; else printf '  %-8s missing   %s\n' "$1" "$3"; fi; }

status() {
  echo "On this machine:"
  for t in python3 node ffmpeg git claude; do row "$t" "have $t" ""; done
  row brave "[ -d '/Applications/Brave Browser.app' ]" "renders the slides"
  row whisper "have whisper-cli" "optional, faster speech: brew install whisper-cpp, plus a multilingual ggml model"
  echo "This skill's parts (./setup.sh <name> ...):"
  row base "'$HERE/.venv/bin/python' -c 'import yaml, PIL, numpy, scipy, faster_whisper'" "Python packages, about 400 MB"
  row sound "[ -e '$SKILLS/earshot/SKILL.md' ]" "earshot + real-sound, about 1.1 GB, then 1.1 GB of models"
  row copy "[ -e '$SKILLS/slopmonster/SKILL.md' ]" "slopmonster, small; its second pass needs the Codex CLI signed in"
  row motion "plugin hyperframes" "HyperFrames plugin"
  row films "plugin lemolab" "lemo-opuscar plugin, optional"
}
fetch() {  # url commit folder
  [ -e "$3" ] && { echo "$3 already exists; leaving it alone"; return; }
  need git; git clone -q "$1" "$3"; git -C "$3" checkout -q "$2"
}
base() {
  need python3; need ffmpeg "brew install ffmpeg"
  [ -x "$HERE/.venv/bin/python" ] || python3 -m venv "$HERE/.venv"
  "$HERE/.venv/bin/python" -m pip install -q -r "$HERE/requirements.txt"
}
sound() {
  [ -e "$SKILLS/earshot/SKILL.md" ] && { echo "earshot is already installed"; return; }
  need python3; need ffmpeg "brew install ffmpeg"; mkdir -p "$SKILLS" "$LIB"
  fetch https://github.com/Leonxlnx/earshot "$EARSHOT" "$LIB/earshot"
  ( cd "$LIB/earshot"; [ -x .venv/bin/python ] || python3 -m venv .venv
    .venv/bin/python -m pip install -q torch --index-url https://download.pytorch.org/whl/cpu
    .venv/bin/python -m pip install -q -e ".[mcp,llm,dev]"
    .venv/bin/python -m earshot doctor --fetch )
  for s in earshot real-sound; do [ -e "$SKILLS/$s" ] || ln -s "$LIB/earshot/skills/$s" "$SKILLS/$s"; done
  if have claude; then claude mcp get earshot >/dev/null 2>&1 || claude mcp add -s user earshot -- "$LIB/earshot/.venv/bin/python" -m earshot mcp; fi
}
copy() { mkdir -p "$SKILLS"; fetch https://github.com/ItsssssJack/SlopMonster "$SLOP" "$SKILLS/slopmonster"; }
add() {  # marketplace repository, plugin, cache folder
  plugin "$3" && { echo "$2 is already installed"; return; }
  need claude; claude plugin marketplace add "$1"; claude plugin install "$2"
}
motion() { need node; add heygen-com/hyperframes hyperframes@hyperframes hyperframes; }
films() { add lemomo-ai/lemo-opuscar lemo-opuscar@lemolab lemolab; }

[ $# -eq 0 ] && { status; exit; }
for x in "$@"; do case "$x" in base|sound|copy|motion|films) ;; *) echo "unknown part: $x (base, sound, copy, motion or films)" >&2; exit 2;; esac; done
for x in "$@"; do echo "== $x"; "$x"; done
status; echo "Restart Claude Code so it sees anything new."
