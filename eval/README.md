# Rule tests

Checks that the MeetingTriage instructions (`agent/instructions.md`, sent as `prompts/meeting-triage.md`) produce the intended triage on synthetic calendars.

## What is tested

- 24 invented meetings (fictional people and domains) spread over 5 days; one day is empty.
- 12 rules, each with an expected action:
  - `external`, `decision_organizer`, `personal`: Prepare, never an email.
  - `one_on_one`: Prepare or Shorten, never an email.
  - `status_update`, `english_invite`: Replace with email.
  - `not_organizer`: you are not the organizer and it is a pure status or info meeting, so the answer is an email to the organizer.
  - `shorten_candidate`: Shorten.
  - `unclear`: Prepare.
  - `all_day_skip`, `private_skip`: the entry is not listed.
  - `empty_day`: a short focus message and no table.
- Further checks: every meeting appears once, each email has a subject, at most 120 words and a decline note, the totals for meeting time and freed time are right, the closing note is present.
- Each case runs 3 times per language (DE, EN; the one prompt is the same, the language comes from the message intro). One check is one pass/fail result for one run.

## What is not tested

- How Copilot reads a real calendar.
- Multi-day answers (`Meine Woche` / `My week`, `Die nächsten 3 Tage` / `Next 3 days`): the cases are single days only.
- Scheduled prompts.
- The language of the email draft (`english_invite` only checks the action, not the draft language).
- Copilot's own model. The runs use Claude Sonnet (`claude-sonnet-5-5`).
- Borderline cases. The test cases are clear-cut: 100 % shows the rules are unambiguous for clear cases, not that every borderline case works.

## Results

### 2026-12-19

Instructions as of commit `83fbaca`, model `claude-sonnet-5-5`, 30 runs (5 days, DE and EN, 3 runs each). Answers and `report.md` are in [runs/2026-12-19](runs/2026-12-19/).

- 421 of 443 checks passed.
- German: all 15 runs passed every check.
- English: 4 of 15 runs (all three of `d3-entscheidung`, one of `d4-viele-regeln`) answered in German. Their German labels fail the `format` check (18 failures), and the freed-time total cannot be read (4 failures). The rule checks do not run on those blocks, so they cover 11 English runs.
- Every rule check that ran passed, for example `missing` 102/102, `never_email` 51/51, `external` 17/17.

Language: the start phrase `Meeting Triage` is the same in every language. In the test, the only English words are one intro line; the calendar is German. Before the rule "judge the language from the user's own words" was added, 10 of 15 English runs answered in German; after it, 4 of 15. This is a known limit: writing a sentence in your own language, or using the daily prompt, sets the language.

## How to run

```
uv run triage-eval run --repeats 3 --langs de,en
uv run triage-eval report eval/runs/<date>
```

The first command asks the model through `claude -p --safe-mode` and stores one answer file per day, language and run in `eval/runs/<date>/`. The second scores the stored answers, prints the table and writes `report.md` next to them.

Cost: one full round is about 30 model calls on the author's Claude subscription. No API key is used.
