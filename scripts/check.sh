#!/usr/bin/env bash
# Text checks for MeetingTriage. Run from repo root: bash scripts/check.sh
set -euo pipefail

fail=0
err() { echo "FAIL: $*" >&2; fail=1; }

# has FILE TEXT: FILE exists and contains TEXT literally.
has() {
  [[ -f "$1" ]] || { err "$1 missing"; return 0; }
  grep -qF -- "$2" "$1" || err "$1 lacks: $2"
}

# max_chars FILE N: FILE has at most N characters (Agent Builder limit is 8000).
max_chars() {
  [[ -f "$1" ]] || { err "$1 missing"; return 0; }
  local n; n=$(wc -m < "$1")
  (( n <= $2 )) || err "$1 has $n characters, max $2"
}

# first_prompt FILE TEXT: the first list item in FILE is TEXT.
first_prompt() {
  [[ -f "$1" ]] || { err "$1 missing"; return 0; }
  local first; first=$(grep -m1 '^- ' "$1" || true)
  [[ "$first" == "- $2" ]] || err "$1 first prompt is '$first', expected '- $2'"
}

has LICENSE "Attribution-ShareAlike 4.0"

# German agent
max_chars agent/de/instructions.md 6000
has agent/de/description.md "von Dalibor Mitrović · https://kyberneti.co"
for t in "Vorbereiten" "Kürzen" "Per Mail erledigen" "Sende niemals" "Externe Teilnehmer" "Keine Termine"; do
  has agent/de/instructions.md "$t"
done
first_prompt agent/de/starter-prompts.md "Mein Tag"

# English agent
max_chars agent/en/instructions.md 6000
has agent/en/description.md "by Dalibor Mitrović · https://kyberneti.co"
for t in "Prepare" "Shorten" "Replace with email" "Never send" "External participants" "No meetings"; do
  has agent/en/instructions.md "$t"
done
first_prompt agent/en/starter-prompts.md "My day"

# DE and EN instructions have the same sections
if [[ -f agent/de/instructions.md && -f agent/en/instructions.md ]]; then
  de=$(grep -c '^## ' agent/de/instructions.md); en=$(grep -c '^## ' agent/en/instructions.md)
  (( de == en )) || err "section count differs: de=$de en=$en"
fi

exit "$fail"
