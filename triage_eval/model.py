"""Fixture model: synthetic calendar days with the action the rules demand."""

import json
import re
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any


class Action(StrEnum):
    PREPARE = "prepare"
    SHORTEN = "shorten"
    EMAIL = "email"


LABELS: Mapping[str, Mapping[Action, str]] = {
    "de": {
        Action.PREPARE: "Vorbereiten",
        Action.SHORTEN: "Kürzen",
        Action.EMAIL: "Per Mail erledigen",
    },
    "en": {
        Action.PREPARE: "Prepare",
        Action.SHORTEN: "Shorten",
        Action.EMAIL: "Replace with email",
    },
}

RULES: frozenset[str] = frozenset({
    "external", "decision_organizer", "not_organizer", "one_on_one", "personal",
    "status_update", "shorten_candidate", "english_invite", "unclear",
    "all_day_skip", "private_skip", "empty_day",
})

NEVER_EMAIL: frozenset[str] = frozenset(
    {"external", "one_on_one", "personal", "decision_organizer"}
)

_TIME = re.compile(r"([01]\d|2[0-3]):[0-5]\d")


@dataclass(frozen=True)
class Meeting:
    start: str
    end: str
    title: str
    organizer: str
    attendees: tuple[str, ...]
    optional: bool
    recurring: str | None
    all_day: bool
    private: bool
    body: str
    related: tuple[str, ...]
    rule: str
    expected: frozenset[Action]  # empty = must be skipped


@dataclass(frozen=True)
class Day:
    id: str
    date: str
    user_name: str
    user_email: str
    meetings: tuple[Meeting, ...]


def _get(raw: Mapping[str, object], key: str, kind: type, where: str) -> Any:
    value = raw.get(key)
    if not isinstance(value, kind):
        raise ValueError(f"{where}{key}: expected {kind.__name__}, got {value!r}")
    return value


def _str(raw: Mapping[str, object], key: str, where: str) -> str:
    value: str = _get(raw, key, str, where)
    return value


def _bool(raw: Mapping[str, object], key: str, where: str) -> bool:
    value: bool = _get(raw, key, bool, where)
    return value


def _strs(raw: Mapping[str, object], key: str, where: str) -> tuple[str, ...]:
    items: list[object] = _get(raw, key, list, where)
    if not all(isinstance(i, str) for i in items):
        raise ValueError(f"{where}{key}: expected list of str, got {items!r}")
    return tuple(str(i) for i in items)


def _time(raw: Mapping[str, object], key: str, where: str) -> str:
    value = _str(raw, key, where)
    if not _TIME.fullmatch(value):
        raise ValueError(f"{where}{key}: expected HH:MM, got {value!r}")
    return value


def _meeting(raw: Mapping[str, object], where: str) -> Meeting:
    rule = _str(raw, "rule", where)
    if rule not in RULES:
        raise ValueError(f"{where}rule: unknown rule {rule!r}")
    try:
        expected = frozenset(Action(a) for a in _strs(raw, "expected", where))
    except ValueError as e:
        raise ValueError(f"{where}expected: {e}") from e
    recurring = raw.get("recurring")
    if recurring is not None and not isinstance(recurring, str):
        raise ValueError(f"{where}recurring: expected str or null, got {recurring!r}")
    start, end = _time(raw, "start", where), _time(raw, "end", where)
    if end <= start:  # HH:MM compares lexically
        raise ValueError(f"{where}end: {end} is not after start {start}")
    return Meeting(
        start=start,
        end=end,
        title=_str(raw, "title", where),
        organizer=_str(raw, "organizer", where),
        attendees=_strs(raw, "attendees", where),
        optional=_bool(raw, "optional", where),
        recurring=recurring,
        all_day=_bool(raw, "all_day", where),
        private=_bool(raw, "private", where),
        body=_str(raw, "body", where),
        related=_strs(raw, "related", where),
        rule=rule,
        expected=expected,
    )


def load_day(raw: Mapping[str, Any]) -> Day:
    """Validate one raw JSON day; raise ValueError naming the bad field."""
    meetings: list[object] = _get(raw, "meetings", list, "")
    parsed: list[Meeting] = []
    for i, m in enumerate(meetings):
        if not isinstance(m, dict):
            raise ValueError(f"meetings[{i}]: expected object, got {m!r}")
        parsed.append(_meeting(m, f"meetings[{i}]."))
    return Day(
        id=_str(raw, "id", ""),
        date=_str(raw, "date", ""),
        user_name=_str(raw, "user_name", ""),
        user_email=_str(raw, "user_email", ""),
        meetings=tuple(parsed),
    )


def load_days(dir: Path) -> tuple[Day, ...]:
    """Load every *.json in dir (sorted); the file stem becomes the day id."""
    return tuple(
        load_day({**json.loads(p.read_text(encoding="utf-8")), "id": p.stem})
        for p in sorted(dir.glob("*.json"))
    )
