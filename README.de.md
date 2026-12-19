# MeetingTriage

Frei nutzbar, auch in Firmen. Wer es weitergibt oder darauf aufbaut, nennt Name und Link.

[English](README.md)

## Was es macht

MeetingTriage ist ein Agent für Microsoft 365 Copilot. Er sortiert jeden Morgen Ihre Termine: **vorbereiten**, **kürzen** oder **per Mail erledigen**.
Für Mail-Kandidaten liefert er einen fertigen Text. Sie lesen, prüfen und senden selbst. Nichts geht automatisch raus, nichts wird abgesagt.
Die Idee stammt aus einem LinkedIn-Post über Mark Cubans Regel gegen unnötige Meetings und dem Microstep "ein Meeting pro Tag streichen, kürzen oder zur Mail machen". Mehr dazu im [Tutorial](https://kyberneti.co/tutorials/meeting-triage/de/01-meeting-triage/).

Externe Termine, Kunden, Investoren und persönliche Gespräche stuft der Agent immer als "vorbereiten" ein. Nicht jedes Meeting ist verzichtbar.

Ein Agent für alle Sprachen: Er antwortet in der Sprache, in der Sie schreiben, und verfasst jeden Mail-Entwurf in der Sprache der Einladung. Die Anweisungen sind auf Englisch.

## Voraussetzungen

- Eine Lizenz für Microsoft 365 Copilot (nicht Copilot Pro für Privatkunden)
- Ein Geschäfts- oder Schulkonto

## Einrichten in 2 Minuten

1. Microsoft 365 Copilot öffnen (Web, Teams oder App) und **Agent erstellen** wählen.
   ![Agent erstellen](docs/img/01-agent-erstellen.png)
2. Zum Reiter **Konfigurieren** wechseln.
3. Einfügen:
   - **Name**: [agent/name.txt](agent/name.txt)
   - **Beschreibung**: [agent/description.md](agent/description.md)
   - **Anweisungen**: [agent/instructions.md](agent/instructions.md)
   - **Starter-Prompts**: [agent/starter-prompts.md](agent/starter-prompts.md). Jede Zeile einzeln als eigenen Starter-Prompt eintragen, ohne Spiegelstrich.
   - **Wissen → Arbeitsinhalt**: Schalter **Outlook** ausschalten. Sonst zeigt Copilot Mail-Entwürfe teils als Outlook-Karte an und speichert sie als echte Entwürfe in Ihrem Postfach.
   ![Konfigurieren](docs/img/02-konfigurieren.png)
4. Mit **Erstellen** speichern und den Agenten damit veröffentlichen. Für sich selbst reicht das, Teilen ist nicht nötig.
   ![Erstellen](docs/img/03-erstellen.png)
5. Testen: im Agenten `Meeting Triage` senden.
   ![Meeting Triage](docs/img/04-meeting-triage.png)

## Jeden Morgen automatisch

1. Im Agenten den [täglichen Prompt](prompts/de/taeglich.md) senden.
2. Mit der Maus über den gesendeten Prompt fahren und die Option zum Planen wählen.
3. Täglich, 07:00 Uhr, speichern.
   ![Zeitplan](docs/img/05-zeitplan.png)

**Lieber vorausplanen:** `Meine Woche` (heute bis Freitag) oder `Die nächsten 3 Tage` (die nächsten 3 Arbeitstage ab morgen) senden. `Meine Woche` geht auch als wöchentlicher Zeitplan, zum Beispiel Montag, 07:00 Uhr.

Eine geplante Aufgabe läuft höchstens 15-mal: Ein täglicher Zeitplan endet also nach etwa drei Wochen und muss neu angelegt werden, ein wöchentliches `Meine Woche` hält 15 Wochen. Der Zeitplan läuft nur für veröffentlichte Agenten, nicht für Entwürfe. Beim Teilen des Agenten wird der Zeitplan nicht mitkopiert: Jede Person richtet ihn selbst ein.

**Keine Option zum Planen?** Ihr Admin hat geplante Prompts abgeschaltet. Dann öffnen Sie den Agenten morgens und tippen `Meeting Triage`.

## Mail in Outlook übernehmen

Der Agent kann keinen Outlook-Entwurf anlegen. Kopieren Sie den Text, oder nutzen Sie den [Outlook-Prompt](prompts/de/outlook-entwurf.md).

## Ohne Agent: als Prompt

Ohne Agent Builder kopieren Sie den [Prompt](prompts/meeting-triage.md) in Copilot Chat oder einen anderen Assistenten mit Kalenderzugriff und schreiben `Meeting Triage`. Er enthält dieselben Anweisungen wie der Agent.
Den täglichen Zeitplan gibt es nur mit dem Agenten.

## Grenzen

- Nichts wird gesendet, abgesagt oder im Kalender geändert.
- Kein Entwurf direkt in Outlook.
- Zeitpläne werden beim Teilen nicht mitkopiert.
- Der Agent sieht nur, worauf Copilot Zugriff hat.

## Geplant

Eine Version B mit Copilot Studio: Karte in Teams mit Buttons pro Termin und echten Entwürfen in Outlook.

## Lizenz

Texte unter CC BY-SA 4.0, siehe [LICENSE](LICENSE). © 2026 Dalibor Mitrović · https://kyberneti.co
