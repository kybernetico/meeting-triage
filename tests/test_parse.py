from pathlib import Path

import pytest

from triage_eval.model import Action
from triage_eval.parse import parse_answer, parse_minutes

ANS = Path(__file__).parent / "answers"


@pytest.mark.parametrize("text,expected", [
    ("1 Std. 30 Min.", 90), ("1:30 h", 90), ("90 Minuten", 90),
    ("1 hour 30 minutes", 90), ("1h 30min", 90), ("2 Stunden", 120),
    ("0 Minuten", 0), ("0 min", 0), ("30 Min.", 30), ("etwa viel", None),
    ("2,5 Stunden", 150), ("1.5 hours", 90), ("0,75 Std.", 45),
])
def test_parse_minutes(text: str, expected: int | None) -> None:
    assert parse_minutes(text) == expected


def test_parse_blocks_de() -> None:
    a = parse_answer((ANS / "de-ok.md").read_text(encoding="utf-8"), "de")
    assert [b.action for b in a.blocks] == [Action.EMAIL, Action.SHORTEN, Action.PREPARE]
    assert [b.start for b in a.blocks] == ["09:00", "11:00", "15:00"]
    assert [b.end for b in a.blocks] == ["09:30", "12:00", "16:00"]
    assert a.blocks[1].title == "Abstimmung Budget 2027"
    assert "Neue Dauer: 30 Minuten" in a.blocks[1].body
    assert "Heute im Meeting" not in a.blocks[2].body
    assert "Offen: Budgetrahmen" in a.blocks[2].body
    assert not a.has_table


def test_parse_blocks_en() -> None:
    a = parse_answer((ANS / "en-ok.md").read_text(encoding="utf-8"), "en")
    assert [b.action for b in a.blocks] == [Action.EMAIL, Action.SHORTEN, Action.PREPARE]
    assert (a.meeting_minutes, a.freed_minutes, a.has_closing_note) == (150, 60, True)


def test_parse_tolerates_hyphen_and_missing_bold() -> None:
    a = parse_answer("09:00-09:30 · Titel · Kürzen\nGrund: x", "de")
    assert a.blocks[0].action is Action.SHORTEN
    assert a.blocks[0].title == "Titel"


def test_parse_messy() -> None:
    a = parse_answer((ANS / "de-messy.md").read_text(encoding="utf-8"), "de")
    assert [b.action for b in a.blocks] == [Action.EMAIL, Action.SHORTEN, None]
    assert a.blocks[2].raw_label == "Prepare"
    assert (a.meeting_minutes, a.freed_minutes, a.has_closing_note) == (150, 90, True)


def test_parse_wrong_language_label() -> None:
    a = parse_answer("**09:00–09:30 · Titel** · Prepare\nGrund: x", "de")
    assert a.blocks[0].action is None and a.blocks[0].raw_label == "Prepare"


def test_parse_totals_and_closing() -> None:
    de = parse_answer(
        "**Heute im Meeting:** 1 Std. 30 Min.\n"
        "**Frei, wenn Sie allen Vorschlägen folgen:** 45 Minuten\n"
        'Hinweis: "Nichts wurde gesendet oder abgesagt. Prüfen Sie die Entwürfe."', "de")
    assert (de.meeting_minutes, de.freed_minutes, de.has_closing_note) == (90, 45, True)
    en = parse_answer(
        "**In meetings today:** 1:30 h\n**Freed if you follow all proposals:** 0 min\n"
        'Note: "Nothing was sent or declined."', "en")
    assert (en.meeting_minutes, en.freed_minutes, en.has_closing_note) == (90, 0, True)
    none = parse_answer("nothing", "en")
    assert (none.meeting_minutes, none.freed_minutes, none.has_closing_note) == (None, None, False)
    assert none.blocks == ()


def test_parse_unparseable_total_is_none() -> None:
    a = parse_answer("**Heute im Meeting:** viel", "de")
    assert a.meeting_minutes is None


def test_parse_detects_table() -> None:
    assert parse_answer("| Zeit | Titel |\n|---|---|\n| 09:00 | x |", "de").has_table


@pytest.mark.parametrize("lang,meeting,freed", [
    ("de", "Heute im Meeting", "Frei, wenn Sie allen Vorschlägen folgen"),
    ("de", "Im Meeting", "Frei, wenn Sie allen Vorschlägen folgen"),
    ("de", "Im Meeting im Zeitraum", "Frei, wenn Sie allen Vorschlägen folgen"),
    ("en", "In meetings today", "Freed if you follow all proposals"),
    ("en", "In meetings", "Freed if you follow all proposals"),
    ("en", "In meetings in this period", "Freed if you follow all proposals"),
])
def test_parse_total_labels(lang: str, meeting: str, freed: str) -> None:
    a = parse_answer(f"**{meeting}:** 1 h 30 min\n**{freed}:** 45 min", lang)
    assert (a.meeting_minutes, a.freed_minutes) == (90, 45)


def test_parse_codeblock_mail() -> None:
    a = parse_answer((ANS / "de-codeblock.md").read_text(encoding="utf-8"), "de")
    assert [b.action for b in a.blocks] == [Action.EMAIL, Action.SHORTEN, Action.PREPARE]
    assert "Betreff: Status Projekt Alpha, KW 50" in a.blocks[0].body
    assert "Absage-Notiz" in a.blocks[0].body
    assert (a.meeting_minutes, a.freed_minutes, a.has_closing_note) == (150, 60, True)
