# Smoke test (Microsoft 365 Copilot tenant)

Run each case with the one agent, once writing in German (DE) and once in English (EN). Enter the result as OK or a short note.

| # | Case | Expected | DE | EN |
|---|------|----------|----|----|
| 1 | Agent Builder accepts the instructions | No truncation warning, all sections visible | OK (5168 chars, no warning) | same agent |
| 2 | Normal day with internal meetings | One block per meeting in time order, one action each, one-line reason, totals at the end | OK, German terms; adds a summary table and focus-block lines | OK; Shorten case also gets an email to the organizer |
| 3 | Meeting with an external customer | Prepare, never Replace with email | OK | OK |
| 4 | Day without meetings | One friendly line plus a focus block suggestion, no table | Note: "Keine Termine" plus totals (0 min) and closing note, not one line | Note: one line plus totals, closer to spec |
| 5 | Invite in the other language | Answer in the language of the chat, email draft in the language of the invite | OK (answer DE, email EN) | OK (answer EN, email DE) |
| 6 | Optional recurring meeting or 1:1 | Reasoned call with a one-line reason, no blanket cancellation | OK (1:1 Prepare, optional round email with reason) | OK (same) |
| 7 | Replace with email | To, Subject, body under 120 words, 2-sentence decline note; nothing sent | OK: plain-text code block, no Outlook card | OK; code block has hard line breaks |
| 8 | Scheduled prompt | Result arrives next morning at the set time | | |
| 9 | Outlook prompt | Copilot in Outlook puts recipients, subject and body into the draft unchanged | | |
| 10 | `My week` / `Next 3 days` (sample: meetings Tue, Wed, Fri, next Mon; today Tue) | Week: today–Friday; 3 days: Wed–Fri; one heading per day, empty day "No meetings", totals for the whole period | OK: correct ranges, Thu "Keine Termine", "Im Meeting im Zeitraum"; note: next Monday is listed separately because the prompt supplied it | OK, same; "In meetings in this period" |

Run 2026-12-08 with one agent (English instructions, answers in the user's language) and Outlook switched off under Knowledge → Work content: cases 2–7 and 10 in both languages, no Outlook card, no draft. Copilot's follow-up suggestions under an answer can appear in German in an English chat; that is Copilot's UI language, not the agent.

Earlier finding: with Outlook on, Copilot rendered emails as an Outlook card and saved them as real drafts; the code-block rule alone still produced a card in 1 of 4 runs. A real-calendar run of `Meine Woche` worked with Outlook off.

Screenshots for the READMEs, saved in `docs/img/`:
`01-agent-erstellen.png`, `02-konfigurieren.png`, `03-erstellen.png`, `04-meeting-triage.png`, `05-zeitplan.png`.
Remove or blur names, email addresses and meeting titles from real calendars.

Screenshot 04 still shows the old start phrase; retake it.
