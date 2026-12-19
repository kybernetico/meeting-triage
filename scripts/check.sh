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

# prompt_matches FILE INSTRUCTIONS: the four-backtick block in FILE, minus its
# first line and the blank line after it, equals INSTRUCTIONS.
prompt_matches() {
  [[ -f "$1" ]] || { err "$1 missing"; return 0; }
  diff <(awk '/^````/{n++; next} n==1' "$1" | tail -n +3) "$2" >/dev/null || err "$1 drifted from $2"
}

has LICENSE "Attribution-ShareAlike 4.0"

# Agent: one agent for all languages
max_chars agent/instructions.md 6000
has agent/description.md "Dalibor Mitrović · https://kyberneti.co"
for t in "Prepare" "Shorten" "Replace with email" "Never send" "External participants" "No meetings" \
         "email domain" "not the organizer" "1:1" "[placeholder]" "Never create a draft in Outlook" \
         "My week" "next 3 working days" "Answer in the language the user writes in" \
         "Vorbereiten" "Per Mail erledigen" "[Platzhalter]" "Meine Woche"; do
  has agent/instructions.md "$t"
done
first_prompt agent/starter-prompts.md "Meeting Triage"

# line3_is FILE TEXT: line 3 (after title and blank line) is the license sentence.
line3_is() {
  [[ -f "$1" ]] || { err "$1 missing"; return 0; }
  [[ "$(sed -n 3p "$1")" == "$2" ]] || err "$1 line 3 is not the license sentence"
}

# READMEs
line3_is README.de.md "Frei nutzbar, auch in Firmen. Wer es weitergibt oder darauf aufbaut, nennt Name und Link."
line3_is README.md "Free to use, also in companies. If you share it or build on it, name the author and link."
for t in "Meeting Triage" "veröffentlichen" "LICENSE" "einzeln"; do has README.de.md "$t"; done
for t in "Meeting Triage" "publish" "LICENSE" "separately"; do has README.md "$t"; done

# Prompts
for f in prompts/de/taeglich.md prompts/de/outlook-entwurf.md prompts/en/daily.md prompts/en/outlook-draft.md; do
  [[ -s "$f" ]] || err "$f missing or empty"
done

prompt_matches prompts/meeting-triage.md agent/instructions.md
has README.de.md "## Ohne Agent: als Prompt"
has README.md "## Without an agent: as a prompt"

# The old start phrase collides with a Microsoft feature name and must be gone.
if grep -rniE 'mein tag|my day' agent prompts README.md README.de.md; then
  err "old start phrase 'Mein Tag' / 'My day' still present"
fi

exit "$fail"
