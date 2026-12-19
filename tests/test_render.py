from dataclasses import replace
from pathlib import Path

from triage_eval.model import Action, Day, Meeting, load_days
from triage_eval.render import build_message, render_calendar

DAYS = load_days(Path(__file__).parent.parent / "eval" / "days")


def day() -> Day:
    m = Meeting(
        start="09:00", end="09:30", title="Sync", organizer="o@firma.example",
        attendees=("a@firma.example", "x@kunde-ag.example"), optional=True,
        recurring="weekly", all_day=False, private=False, body="Body text",
        related=("Related note",), rule="external_secret_rule",
        expected=frozenset({Action.PREPARE}),
    )
    return Day("d", "2027-01-12", "Anna Keller", "a@firma.example", (m,))


def test_render_hides_expected_and_rule() -> None:
    out = render_calendar(day())
    assert "external_secret_rule" not in out
    assert "prepare" not in out.lower()
    assert "09:00–09:30" in out and "Body text" in out and "Related note" in out
    assert "optional" in out and "weekly" in out


def test_render_all_fixtures_hide_rules() -> None:
    for d in DAYS:
        out = render_calendar(d)
        assert d.user_email in out
        for m in d.meetings:
            assert f"{m.start}–{m.end}" in out
            assert m.rule not in out.split()


def test_build_message_ends_with_start_phrase() -> None:
    de = build_message("PROMPT", day(), "de")
    assert de.splitlines()[-1] == "Meeting Triage"
    assert "Hier ist mein Kalender für heute (Export):" in de and de.startswith("PROMPT\n\n")
    en = build_message("PROMPT", day(), "en")
    assert en.splitlines()[-1] == "Meeting Triage"
    assert "Here is my calendar for today (export):" in en


def test_render_marks_external_domain_attendees_verbatim() -> None:
    out = render_calendar(day())
    assert "x@kunde-ag.example" in out and "a@firma.example" in out


def test_render_empty_day_says_no_meetings() -> None:
    d = replace(day(), meetings=())
    assert render_calendar(d).endswith("\n\nKeine Termine.")
