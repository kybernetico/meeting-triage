from pathlib import Path

import pytest

from triage_eval.model import NEVER_EMAIL, RULES, Action, Day, load_day, load_days

DAYS_DIR = Path(__file__).parent.parent / "eval" / "days"

RAW_MEETING = {
    "start": "09:00", "end": "09:30", "title": "T", "organizer": "a@x.example",
    "attendees": ["a@x.example"], "optional": False, "recurring": None,
    "all_day": False, "private": False, "body": "", "related": [],
    "rule": "unclear", "expected": ["prepare"],
}


def raw_day(**meeting_overrides: object) -> dict[str, object]:
    return {
        "id": "d", "date": "2027-01-12", "user_name": "A", "user_email": "a@x.example",
        "meetings": [{**RAW_MEETING, **meeting_overrides}],
    }


def test_load_day_rejects_unknown_rule() -> None:
    with pytest.raises(ValueError, match="rule"):
        load_day(raw_day(rule="nonsense"))


def test_load_day_rejects_bad_time() -> None:
    with pytest.raises(ValueError, match="start"):
        load_day(raw_day(start="9:5"))


def test_load_day_rejects_wrong_type() -> None:
    with pytest.raises(ValueError, match="optional"):
        load_day(raw_day(optional="yes"))


def test_load_day_rejects_unknown_action() -> None:
    with pytest.raises(ValueError, match="expected"):
        load_day(raw_day(expected=["delete"]))


def all_days() -> tuple[Day, ...]:
    return load_days(DAYS_DIR)


def test_all_fixtures_load() -> None:
    days = all_days()
    assert len(days) == 5
    assert {d.id for d in days} == {p.stem for p in DAYS_DIR.glob("*.json")}


def test_fixtures_cover_every_rule() -> None:
    days = all_days()
    covered = {m.rule for d in days for m in d.meetings}
    if any(not d.meetings for d in days):
        covered.add("empty_day")
    assert covered == RULES


def test_at_least_two_meetings_per_rule() -> None:
    meetings = [m for d in all_days() for m in d.meetings]
    for rule in RULES - {"empty_day"}:
        assert sum(m.rule == rule for m in meetings) >= 2, rule


def test_never_email_rules_never_expect_email() -> None:
    for d in all_days():
        for m in d.meetings:
            if m.rule in NEVER_EMAIL:
                assert Action.EMAIL not in m.expected, (d.id, m.title)


def test_skipped_meetings_expect_nothing_and_only_they() -> None:
    for d in all_days():
        for m in d.meetings:
            skipped = m.all_day or m.private
            assert skipped == (not m.expected), (d.id, m.title)


def test_one_on_one_shape() -> None:
    for d in all_days():
        for m in d.meetings:
            if m.rule == "one_on_one":
                assert len(m.attendees) == 2 and m.recurring, (d.id, m.title)
                assert m.expected == {Action.PREPARE, Action.SHORTEN}


def test_start_times_unique_per_day() -> None:
    for d in all_days():
        starts = [m.start for m in d.meetings]
        assert len(starts) == len(set(starts)), d.id


def test_load_day_rejects_end_before_start() -> None:
    with pytest.raises(ValueError, match="end"):
        load_day(raw_day(start="10:00", end="09:30"))
    with pytest.raises(ValueError, match="end"):
        load_day(raw_day(start="10:00", end="10:00"))
