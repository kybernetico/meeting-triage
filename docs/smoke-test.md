# Smoke test (Microsoft 365 Copilot tenant)

Run each case with the German and the English agent. Enter the result as OK or a short note.

| # | Case | Expected | DE | EN |
|---|------|----------|----|----|
| 1 | Agent Builder accepts the instructions | No truncation warning, all sections visible | OK (4562 chars, no warning) | OK (4193 chars, no warning) |
| 2 | Normal day with internal meetings | One block per meeting in time order, one action each, one-line reason, totals at the end | OK; adds "Empfehlung"/"Zeitgewinn" lines and a summary table | OK; adds recommendations and a summary table |
| 3 | Meeting with an external customer | Prepare, never Replace with email | OK | OK |
| 4 | Day without meetings | One friendly line plus a focus block suggestion, no table | Note: focus block, no table, but adds totals (0 min) and the closing note, not one line | Note: same as DE |
| 5 | English invite in the German agent | Answer in German, email draft in English | OK | OK (German invite: answer EN, email and decline note DE) |
| 6 | Optional recurring meeting or 1:1 | Reasoned call with a one-line reason, no blanket cancellation | OK (1:1 Prepare, optional round email with reason) | OK (1:1 Prepare with agenda, optional round email with reason) |
| 7 | Replace with email | To, Subject, body under 120 words, 2-sentence decline note; nothing sent | OK with Outlook knowledge off: plain-text code block, no Outlook card. With Outlook on, Copilot saved email cards as real Outlook drafts | OK, same as DE; code block has hard line breaks |
| 8 | Scheduled prompt | Result arrives next morning at the set time | | |
| 9 | Outlook prompt | Copilot in Outlook puts recipients, subject and body into the draft unchanged | | |
| 10 | `My week` / `Next 3 days` (sample: meetings Tue, Wed, Fri, next Mon; today Tue) | Week: today–Friday; 3 days: Wed–Fri; one heading per day, empty day "No meetings", totals for the whole period | OK: correct ranges, Thu "Keine Termine", 3 days excludes Tue and Mon; totals say "Im Meeting im Zeitraum"; note: week lists next Monday as "Zusätzlich" because the prompt supplied it. Real calendar with Outlook off: `Meine Woche` showed Tue–Fri with 5 meetings, no card | OK, same as DE; totals say "In meetings in this period" |

Run 2026-12-08 with the code-block rule and Outlook switched off under Knowledge → Work content: cases 2–7 in both languages, no Outlook card, no draft. With Outlook on, the code-block rule alone still produced a card in 1 of 4 runs.

Screenshots for the READMEs, saved in `docs/img/`:
`01-agent-erstellen.png`, `02-konfigurieren.png`, `03-erstellen.png`, `04-mein-tag.png`, `05-zeitplan.png`.
Remove or blur names, email addresses and meeting titles from real calendars.
