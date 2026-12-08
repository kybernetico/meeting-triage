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
# Review fixes: external = other domain; non-organizer; 1:1; placeholders
for t in "anderen Mail-Domain" "nicht der Organisator" "1:1" "[Platzhalter]" "niemals einen Entwurf in Outlook" "Meine Woche" "nächsten 3 Arbeitstage"; do
  has agent/de/instructions.md "$t"
done

# English agent
max_chars agent/en/instructions.md 6000
has agent/en/description.md "by Dalibor Mitrović · https://kyberneti.co"
for t in "Prepare" "Shorten" "Replace with email" "Never send" "External participants" "No meetings"; do
  has agent/en/instructions.md "$t"
done
first_prompt agent/en/starter-prompts.md "My day"
for t in "email domain" "not the organizer" "1:1" "[placeholder]" "Never create a draft in Outlook" "My week" "next 3 working days"; do
  has agent/en/instructions.md "$t"
done

# DE and EN instructions have the same sections
if [[ -f agent/de/instructions.md && -f agent/en/instructions.md ]]; then
  de=$(grep -c '^## ' agent/de/instructions.md || true); en=$(grep -c '^## ' agent/en/instructions.md || true)
  (( de == en )) || err "section count differs: de=$de en=$en"
fi

# line3_is FILE TEXT: line 3 (after title and blank line) is the license sentence.
line3_is() {
  [[ -f "$1" ]] || { err "$1 missing"; return 0; }
  [[ "$(sed -n 3p "$1")" == "$2" ]] || err "$1 line 3 is not the license sentence"
}

# READMEs
line3_is README.de.md "Frei nutzbar, auch in Firmen. Wer es weitergibt oder darauf aufbaut, nennt Name und Link."
line3_is README.md "Free to use, also in companies. If you share it or build on it, name the author and link."
for t in "Mein Tag" "veröffentlichen" "LICENSE" "einzeln"; do has README.de.md "$t"; done
for t in "My day" "publish" "LICENSE" "separately"; do has README.md "$t"; done

# Prompts
for f in prompts/de/taeglich.md prompts/de/outlook-entwurf.md prompts/en/daily.md prompts/en/outlook-draft.md; do
  [[ -s "$f" ]] || err "$f missing or empty"
done

exit "$fail"
