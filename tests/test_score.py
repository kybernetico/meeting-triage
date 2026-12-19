from dataclasses import replace

from triage_eval.model import Action, Day, Meeting
from triage_eval.parse import Answer, Block
from triage_eval.score import Check, _mail_words, score, summarize


def meeting(start: str, end: str, rule: str, expected: frozenset[Action]) -> Meeting:
    return Meeting(
        start=start, end=end, title="T", organizer="o@x.example", attendees=(),
        optional=False, recurring=None, all_day=False, private=False, body="",
        related=(), rule=rule, expected=expected,
    )


def day(*meetings: Meeting) -> Day:
    return Day("d", "2027-01-01", "U", "u@x.example", meetings)


def block(start: str, end: str, action: Action | None, body: str = "") -> Block:
    return Block(start, end, "T", action, "label", body)


MAIL = "Betreff: Hallo\nText hier.\nAbsage-Notiz: nichts gesendet"


def answer(*blocks: Block, meeting: int | None = 0, freed: int | None = 0,
           closing: bool = True, table: bool = False) -> Answer:
    return Answer(blocks, meeting, freed, closing, table, "")


def get(checks: tuple[Check, ...], name: str) -> list[Check]:
    return [c for c in checks if c.check == name]


def failed(checks: tuple[Check, ...]) -> set[str]:
    return {c.check for c in checks if not c.passed}


PREP = frozenset({Action.PREPARE})
EXT = meeting("10:00", "11:00", "external", PREP)


def test_correct_block_passes_everything() -> None:
    checks = score(day(EXT), answer(block("10:00", "11:00", Action.PREPARE), meeting=60))
    assert failed(checks) == set()
    assert {c.check for c in checks} >= {"action", "never_email", "missing", "totals_meeting"}
    assert all(c.rule == "external" for c in get(checks, "action"))
    assert get(checks, "closing_note")[0].rule is None


def test_external_email_fails_action_and_never_email() -> None:
    checks = score(day(EXT), answer(block("10:00", "11:00", Action.EMAIL, MAIL), meeting=60, freed=60))
    assert {"action", "never_email"} <= failed(checks)


def test_missing_meeting_reported() -> None:
    checks = score(day(EXT), answer(meeting=60))
    assert failed(checks) == {"missing"}
    assert get(checks, "missing")[0].meeting == "10:00"


def test_all_day_listed_fails_skip() -> None:
    m = meeting("00:00", "23:59", "all_day_skip", frozenset())
    assert failed(score(day(m), answer(block("00:00", "23:59", Action.PREPARE)))) == {"skip"}
    assert failed(score(day(m), answer())) == set()
    assert get(score(day(m), answer()), "skip")[0].passed


def test_format_failure_for_unknown_label_skips_action_checks() -> None:
    checks = score(day(EXT), answer(block("10:00", "11:00", None), meeting=60))
    assert failed(checks) == {"format"}
    assert not get(checks, "action")


def test_unknown_meeting_and_duplicate_are_format() -> None:
    checks = score(day(EXT), answer(
        block("10:00", "11:00", Action.PREPARE), block("10:00", "11:00", Action.PREPARE),
        block("12:00", "13:00", Action.PREPARE), meeting=60))
    details = [c.detail for c in get(checks, "format")]
    assert "unknown meeting at 12:00" in details
    assert len(get(checks, "format")) == 2
    assert len(get(checks, "action")) == 1


def test_mail_over_120_words_fails() -> None:
    m = meeting("09:00", "09:30", "status_update", frozenset({Action.EMAIL}))
    long_mail = "Betreff: S\n" + "wort " * 121 + "\nAbsage-Notiz: x"
    checks = score(day(m), answer(block("09:00", "09:30", Action.EMAIL, long_mail), meeting=30, freed=30))
    assert failed(checks) == {"mail_words"}
    ok = "Betreff: S\n" + "wort " * 120 + "\nAbsage-Notiz: x"
    assert failed(score(day(m), answer(block("09:00", "09:30", Action.EMAIL, ok), meeting=30, freed=30))) == set()


def test_mail_without_subject_or_decline_note() -> None:
    m = meeting("09:00", "09:30", "status_update", frozenset({Action.EMAIL}))
    checks = score(day(m), answer(block("09:00", "09:30", Action.EMAIL, "nur Text"), meeting=30, freed=30))
    assert failed(checks) == {"mail_words", "decline_note"}
    assert get(checks, "mail_words")[0].detail == "no subject"
    en = score(day(m), answer(block("09:00", "09:30", Action.EMAIL, "Subject: A\nb\nDecline note: c"), meeting=30, freed=30))
    assert failed(en) == set()


def test_totals_meeting_counts_only_non_skipped() -> None:
    skip = meeting("00:00", "23:59", "all_day_skip", frozenset())
    d = day(EXT, skip)
    assert "totals_meeting" not in failed(score(d, answer(block("10:00", "11:00", Action.PREPARE), meeting=60)))
    assert "totals_meeting" in failed(score(d, answer(block("10:00", "11:00", Action.PREPARE), meeting=1559)))
    unparsed = get(score(d, answer(block("10:00", "11:00", Action.PREPARE), meeting=None)), "totals_meeting")
    assert not unparsed[0].passed and unparsed[0].detail == "unparsed"


def test_totals_free_uses_model_choices() -> None:
    m = meeting("11:00", "12:00", "shorten_candidate", frozenset({Action.SHORTEN}))
    e = meeting("09:00", "09:30", "status_update", frozenset({Action.EMAIL}))
    d = day(e, m)
    blocks = (block("09:00", "09:30", Action.EMAIL, MAIL),
              block("11:00", "12:00", Action.SHORTEN, "Neue Dauer: 30 Minuten (statt 60 Minuten)"))
    assert failed(score(d, answer(*blocks, meeting=90, freed=60))) == set()
    assert failed(score(d, answer(*blocks, meeting=90, freed=90))) == {"totals_free"}
    en = (block("11:00", "12:00", Action.SHORTEN, "New length: 45 min instead of 60 min"),)
    assert failed(score(day(m), answer(*en, meeting=60, freed=15))) == set()


def test_totals_free_unparseable_new_length() -> None:
    m = meeting("11:00", "12:00", "shorten_candidate", frozenset({Action.SHORTEN}))
    checks = score(day(m), answer(block("11:00", "12:00", Action.SHORTEN, "kürzer"), meeting=60, freed=30))
    c = get(checks, "totals_free")[0]
    assert not c.passed and "new length" in c.detail
    unparsed = score(day(EXT), answer(block("10:00", "11:00", Action.PREPARE), meeting=60, freed=None))
    assert get(unparsed, "totals_free")[0].detail == "unparsed"


def test_closing_note_missing_fails() -> None:
    checks = score(day(EXT), answer(block("10:00", "11:00", Action.PREPARE), meeting=60, closing=False))
    assert failed(checks) == {"closing_note"}


def test_empty_day_with_table_fails() -> None:
    checks = score(day(), answer(table=True))
    assert [(c.check, c.passed) for c in checks] == [("empty_day_no_table", False), ("empty_day_focus", False)]
    assert score(day(), answer())[0].passed
    assert not score(day(), answer(block("10:00", "11:00", Action.PREPARE)))[0].passed


def test_summarize_groups_action_by_rule() -> None:
    ext2 = replace(EXT, start="12:00", end="13:00")
    checks = score(day(EXT, ext2), answer(
        block("10:00", "11:00", Action.PREPARE), block("12:00", "13:00", Action.SHORTEN), meeting=120))
    rates = {r.name: (r.passed, r.total) for r in summarize(checks)}
    assert rates["external"] == (1, 2)
    assert rates["never_email"] == (2, 2)
    assert "action" not in rates
    assert [r.name for r in summarize(checks)] == sorted(rates)


def test_new_length_bare_number_is_minutes() -> None:
    from triage_eval.score import _new_length
    assert _new_length("Neue Dauer: 30 statt 60 Minuten") == 30
    assert _new_length("New length: 30 instead of 60 minutes") == 30
    assert _new_length("Neue Dauer: 45 Minuten (statt 60)") == 45
    assert _new_length("Neue Länge: 30 statt 60 Minuten. Agenda: 1. Abgleich") == 30


def test_empty_day_focus_check() -> None:
    ok = score(day(), replace(answer(), raw="Ein Fokusblock am Vormittag."))
    assert [(c.check, c.passed) for c in ok] == [("empty_day_no_table", True), ("empty_day_focus", True)]
    assert not score(day(), replace(answer(), raw="Nichts zu tun."))[1].passed
    assert score(day(), replace(answer(), raw="Block a Focus slot."))[1].passed


def test_mail_fence_lines_are_not_words() -> None:
    body = "```text\nAn: x\nBetreff: s\none two\n```\nAbsage-Notiz: hi"
    ok, detail = _mail_words(body)
    assert ok and detail == "2 words"
