# MeetingTriage

Free to use, also in companies. If you share it or build on it, name the author and link.

[Deutsch](README.de.md)

## What it does

MeetingTriage is an agent for Microsoft 365 Copilot. Every morning it sorts your meetings: **prepare**, **shorten** or **replace with email**.
For email candidates it writes a ready-to-send text. You read, review and send it yourself. Nothing goes out automatically, nothing gets declined.
The idea comes from a LinkedIn post about Mark Cuban's rule against needless meetings and the Microstep "cancel, shorten or turn one meeting into an email". More in the [tutorial](https://kyberneti.co/tutorials/meeting-triage/en/01-meeting-triage/).

External meetings, customers, investors and personal conversations are always rated "prepare". Not every meeting can go.

One agent for every language: it answers in the language you write in and drafts each email in the language of the invite.

## Requirements

- A Microsoft 365 Copilot license (not the consumer Copilot Pro)
- A work or school account

## Set up in 2 minutes

1. Open Microsoft 365 Copilot (web, Teams or app) and choose **Create agent**.
   ![Create agent](docs/img/01-agent-erstellen.png)
2. Switch to the **Configure** tab.
3. Paste:
   - **Name**: [agent/name.txt](agent/name.txt)
   - **Description**: [agent/description.md](agent/description.md)
   - **Instructions**: [agent/instructions.md](agent/instructions.md)
   - **Starter prompts**: [agent/starter-prompts.md](agent/starter-prompts.md). Enter each line separately as its own starter prompt, without the dash.
   - **Knowledge → Work content**: switch **Outlook** off. Otherwise Copilot may show email drafts as an Outlook card and save them as real drafts in your mailbox.
   ![Configure](docs/img/02-konfigurieren.png)
4. Click **Create** to save and publish the agent. For yourself that is enough; no sharing needed.
   ![Create](docs/img/03-erstellen.png)
5. Test it: send `Meeting Triage` in the agent.
   ![Meeting Triage](docs/img/04-meeting-triage.png)

## Every morning, automatically

1. Send the [daily prompt](prompts/en/daily.md) in the agent.
2. Hover over the sent prompt and choose the schedule option.
3. Save as daily, 07:00.
   ![Schedule](docs/img/05-zeitplan.png)

**Plan ahead instead:** send `My week` (today through Friday) or `Next 3 days` (the next 3 working days from tomorrow). `My week` also works as a weekly schedule, for example Monday 07:00.

A scheduled task runs at most 15 times, so a daily schedule ends after about three weeks and needs to be set up again; a weekly `My week` lasts 15 weeks. Schedules only run for published agents, not drafts. Sharing the agent does not copy the schedule: everyone sets up their own.

**No schedule option?** Your admin has turned off scheduled prompts. Open the agent each morning and type `Meeting Triage`.

## Move the email into Outlook

The agent cannot create an Outlook draft. Copy the text, or use the [Outlook prompt](prompts/en/outlook-draft.md).

## Without an agent: as a prompt

Without Agent Builder, copy the [prompt](prompts/meeting-triage.md) into Copilot Chat or another assistant with calendar access and type `Meeting Triage`. It holds the same instructions as the agent.
The daily schedule is only available with the agent.

## Tested

The rules are checked with synthetic calendars, 30 runs per round. Last round: 2026-12-19, all rules held in every answer that could be scored; 4 of 15 English runs answered in German. Details and gaps: [eval/README.md](eval/README.md).

## Limits

- Nothing is sent, declined or changed in the calendar.
- No draft directly in Outlook.
- Schedules are not copied when sharing.
- The agent only sees what Copilot can access.
- If you write only `Meeting Triage`, the answer can come in the language of your meetings instead of yours. Add a sentence in your language, or use the daily prompt, to fix the language.

## Planned

A version B with Copilot Studio: a Teams card with buttons per meeting and real Outlook drafts.

## License

Texts under CC BY-SA 4.0, see [LICENSE](LICENSE). © 2026 Dalibor Mitrović · https://kyberneti.co
