from pathlib import Path

import pytest

from triage_eval.cli import RunError, read_prompt, report, run_round
from triage_eval.model import Action, Day, Meeting

PROMPT_MD = "Intro.\n\n````\nFirst line.\n\n## Rolle\n```text\nCode.\n```\nBody.\n````\n\nOutro.\n"


def day(id: str = "d1") -> Day:
    m = Meeting(
        start="09:00", end="10:00", title="T", organizer="o@x.example", attendees=(),
        optional=False, recurring=None, all_day=False, private=False, body="",
        related=(), rule="external", expected=frozenset({Action.PREPARE}),
    )
    return Day(id, "2027-01-01", "U", "u@x.example", (m,))


def test_read_prompt_returns_whole_block(tmp_path: Path) -> None:
    p = tmp_path / "p.md"
    p.write_text(PROMPT_MD, encoding="utf-8")
    assert read_prompt(p) == "First line.\n\n## Rolle\n```text\nCode.\n```\nBody."


def test_run_round_writes_files_with_fake_ask(tmp_path: Path) -> None:
    seen: list[str] = []

    def ask(message: str) -> str:
        seen.append(message)
        return "answer"

    errors = run_round((day("d1"), day("d2")), ("de", "en"), 2, {"de": "P", "en": "P"}, ask, tmp_path)
    assert errors == []
    assert sorted(f.name for f in tmp_path.iterdir()) == sorted(
        f"{d}-{lang}-{n}.md" for d in ("d1", "d2") for lang in ("de", "en") for n in (1, 2))
    assert (tmp_path / "d1-de-1.md").read_text(encoding="utf-8") == "answer"
    assert len(seen) == 8


def test_run_round_ask_error_writes_nothing_and_reports(tmp_path: Path) -> None:
    def ask(message: str) -> str:
        raise RunError("rate limit")

    errors = run_round((day(),), ("de",), 1, {"de": "P", "en": "P"}, ask, tmp_path)
    assert list(tmp_path.iterdir()) == []
    assert len(errors) == 1 and "d1-de-1" in errors[0] and "rate limit" in errors[0]


def test_report_lists_failing_checks(tmp_path: Path) -> None:
    (tmp_path / "d1-de-1.md").write_text("nothing useful", encoding="utf-8")
    text = report(tmp_path, (day(),))
    assert "| name | passed | total | rate % |" in text
    assert "Failing checks" in text
    assert "d1-de-1 · missing · external · 09:00 · no block" in text


def test_report_rejects_unknown_day(tmp_path: Path) -> None:
    (tmp_path / "zzz-de-1.md").write_text("x", encoding="utf-8")
    with pytest.raises(ValueError, match="zzz"):
        report(tmp_path, (day(),))


def test_read_prompt_real_file_matches_instructions() -> None:
    root = Path(__file__).parent.parent
    expected = "When I write `Meeting Triage`, follow these instructions.\n\n" + (
        root / "agent/instructions.md").read_text(encoding="utf-8").rstrip("\n")
    assert read_prompt(root / "prompts/meeting-triage.md") == expected
