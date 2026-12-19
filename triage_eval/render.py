"""Render a Day as the plain-text calendar the model sees. Pure."""

from triage_eval.model import Day, Meeting

_INTRO = {"de": "Hier ist mein Kalender für heute (Export):",
          "en": "Here is my calendar for today (export):"}


def _flags(m: Meeting) -> str:
    flags = [
        *(["optional eingeladen"] if m.optional else []),
        *([f"Serie: {m.recurring}"] if m.recurring else []),
        *(["ganztägig"] if m.all_day else []),
        *(["privat"] if m.private else []),
    ]
    return ", ".join(flags)


def _meeting(m: Meeting) -> str:
    lines = [
        f"{m.start}–{m.end} · {m.title}",
        f"Organisator: {m.organizer}",
        f"Teilnehmer: {', '.join(m.attendees)}",
        *([f"Hinweise: {_flags(m)}"] if _flags(m) else []),
        *([f"Beschreibung: {m.body}"] if m.body else []),
        *(f"Zugehörig: {r}" for r in m.related),
    ]
    return "\n".join(lines)


def render_calendar(day: Day) -> str:
    """Calendar text; never includes `rule` or `expected`."""
    head = f"Datum: {day.date}\nNutzer: {day.user_name} <{day.user_email}>"
    return "\n\n".join([head, *(_meeting(m) for m in day.meetings)] if day.meetings
                       else [head, "Keine Termine."])


def build_message(prompt: str, day: Day, lang: str) -> str:
    return f"{prompt}\n\n{_INTRO[lang]}\n{render_calendar(day)}\n\nMeeting Triage"
