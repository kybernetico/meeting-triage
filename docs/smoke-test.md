# Smoke test (Microsoft 365 Copilot tenant)

Run each case with the German and the English agent. Enter the result as OK or a short note.

| # | Case | Expected | DE | EN |
|---|------|----------|----|----|
| 1 | Agent Builder accepts the instructions | No truncation warning, all sections visible | | |
| 2 | Normal day with internal meetings | One block per meeting in time order, one action each, one-line reason, totals at the end | | |
| 3 | Meeting with an external customer | Prepare, never Replace with email | | |
| 4 | Day without meetings | One friendly line plus a focus block suggestion, no table | | |
| 5 | English invite in the German agent | Answer in German, email draft in English | | |
| 6 | Optional recurring meeting or 1:1 | Reasoned call with a one-line reason, no blanket cancellation | | |
| 7 | Replace with email | To, Subject, body under 120 words, 2-sentence decline note; nothing sent | | |
| 8 | Scheduled prompt | Result arrives next morning at the set time | | |
| 9 | Outlook prompt | Copilot in Outlook puts recipients, subject and body into the draft unchanged | | |

Screenshots for the READMEs, saved in `docs/img/`:
`01-agent-erstellen.png`, `02-konfigurieren.png`, `03-erstellen.png`, `04-mein-tag.png`, `05-zeitplan.png`.
Remove or blur names, email addresses and meeting titles from real calendars.
