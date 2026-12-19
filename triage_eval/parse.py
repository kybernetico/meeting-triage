"""Parse a model answer in the instructions' output format. Pure, never raises."""

import re
from dataclasses import dataclass

from triage_eval.model import LABELS, Action


@dataclass(frozen=True)
class Block:
    start: str
    end: str
    title: str
    action: Action | None  # None: label not valid for the language
    raw_label: str
    body: str


@dataclass(frozen=True)
class Answer:
    blocks: tuple[Block, ...]
    meeting_minutes: int | None
    freed_minutes: int | None
    has_closing_note: bool
    has_table: bool
    raw: str


_HEADER = re.compile(
    r"^\s*\**\s*(?P<s>\d\d:\d\d)\s*[–—-]\s*(?P<e>\d\d:\d\d)\s*·\s*(?P<title>.+?)\s*\**\s*·\s*\**"
    r"\s*(?P<label>[^·*]+?)\s*\**\s*$"
)
_TOTAL_MEETING = re.compile(r"^(?:heute im meeting|im meeting im zeitraum|im meeting|in meetings today"
    r"|in meetings in this period|in meetings)\s*:\s*(.*)$", re.I)
_TOTAL_FREED = re.compile(
    r"^(?:frei, wenn (?:sie|du) allen vorschl\S+ folg\S+|freed if you follow all proposals)"
    r"\s*:\s*(.*)$", re.I)
_CLOSING = re.compile(r"nichts wurde gesendet oder abgesagt|nothing was sent or declined", re.I)
_TABLE = re.compile(r"^\s*\|.*\|\s*$", re.M)
_HOURS = re.compile(r"(?<![\d.,])(\d+(?:[.,]\d+)?)\s*(?:stunden|stunde|std|hours|hour|hrs|hr|h)(?![a-zäöü])", re.I)
_MINS = re.compile(r"(?<![\d.,])(\d+(?:[.,]\d+)?)\s*(?:minuten|minutes|minute|min|m)(?![a-zäöü])", re.I)
_CLOCK = re.compile(r"^\s*(\d+):([0-5]\d)\s*h?\s*$", re.I)


def _num(s: str) -> float:
    return float(s.replace(",", "."))


def parse_minutes(text: str) -> int | None:
    """'1 Std. 30 Min.', '1:30 h', '90 Minuten', '1h 30min' -> minutes; else None."""
    clock = _CLOCK.match(text)
    if clock:
        return int(clock[1]) * 60 + int(clock[2])
    h, m = _HOURS.search(text), _MINS.search(text)
    if not h and not m:
        return None
    return round((_num(h[1]) * 60 if h else 0) + (_num(m[1]) if m else 0))


def _norm(label: str) -> str:
    return label.strip().rstrip(".:").casefold()


def _action(label: str, lang: str) -> Action | None:
    return next((a for a, name in LABELS[lang].items() if _norm(name) == _norm(label)), None)


def _total(pattern: re.Pattern[str], lines: list[str]) -> int | None:
    for line in lines:
        hit = pattern.match(line.replace("*", "").strip())
        if hit:
            return parse_minutes(hit[1])
    return None


def parse_answer(text: str, lang: str) -> Answer:
    lines = text.splitlines()
    blocks: list[Block] = []
    cur: tuple[re.Match[str], list[str]] | None = None
    in_totals = False

    def close() -> None:
        if cur:
            h, body = cur
            label = h["label"].strip()
            blocks.append(Block(
                start=h["s"], end=h["e"], title=h["title"].replace("**", "").strip(),
                action=_action(label, lang), raw_label=label,
                body="\n".join(body).strip(),
            ))

    for line in lines:
        bare = line.replace("*", "").strip()
        header = _HEADER.match(line)
        if header:
            close()
            cur, in_totals = (header, []), False
        elif _TOTAL_MEETING.match(bare) or _TOTAL_FREED.match(bare):
            close()
            cur, in_totals = None, True
        elif cur and not in_totals:
            cur[1].append(line)
    close()
    return Answer(
        blocks=tuple(blocks),
        meeting_minutes=_total(_TOTAL_MEETING, lines),
        freed_minutes=_total(_TOTAL_FREED, lines),
        has_closing_note=bool(_CLOSING.search(text)),
        has_table=bool(_TABLE.search(text)),
        raw=text,
    )
