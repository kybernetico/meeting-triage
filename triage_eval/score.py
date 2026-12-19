"""Score a parsed answer against a fixture day. Pure."""

import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass

from triage_eval.model import NEVER_EMAIL, Action, Day, Meeting
from triage_eval.parse import Answer, Block, parse_minutes

MAX_MAIL_WORDS = 120

_SUBJECT = re.compile(r"^\W*(?:betreff|subject)\s*:", re.I)
_DECLINE = re.compile(r"absage-notiz|decline note", re.I)
_NEW_LENGTH = re.compile(r"(?:neue dauer|neue länge|new length)\s*:\s*(.*)", re.I)
_FOCUS = re.compile(r"fokus|focus", re.I)
_BARE = re.compile(r"\s*(\d+)\s*[\W_]*")  # "30 " before "statt 60 Minuten": minutes
_INSTEAD = re.compile(r"\bstatt\b|\binstead of\b", re.I)


@dataclass(frozen=True)
class Check:
    check: str
    rule: str | None
    meeting: str | None  # start time
    passed: bool
    detail: str


@dataclass(frozen=True)
class RuleRate:
    name: str
    passed: int
    total: int


def _mins(t: str) -> int:
    return int(t[:2]) * 60 + int(t[3:])


def _duration(start: str, end: str) -> int:
    return _mins(end) - _mins(start)


def _mail_words(body: str) -> tuple[bool, str]:
    lines = body.splitlines()
    subject = next((i for i, ln in enumerate(lines) if _SUBJECT.match(ln.replace("*", ""))), None)
    if subject is None:
        return False, "no subject"
    text = [ln for ln in lines[subject + 1:] if not ln.lstrip().startswith("```")]
    end = next((i for i, ln in enumerate(text) if _DECLINE.search(ln)), len(text))
    words = len(" ".join(text[:end]).split())
    return words <= MAX_MAIL_WORDS, f"{words} words"


def _new_length(body: str) -> int | None:
    for line in body.replace("*", "").splitlines():
        hit = _NEW_LENGTH.search(line)
        if hit:
            part = _INSTEAD.split(hit[1])[0]
            bare = _BARE.fullmatch(part)
            return int(bare[1]) if bare else parse_minutes(part)
    return None


def _freed(blocks: Iterable[Block]) -> tuple[int, str]:
    """Minutes the model's own choices free; error text if a shorten length is unreadable."""
    total = 0
    for b in blocks:
        old = _duration(b.start, b.end)
        if b.action is Action.EMAIL:
            total += old
        elif b.action is Action.SHORTEN:
            new = _new_length(b.body)
            if new is None:
                return 0, f"no readable new length at {b.start}"
            total += old - new
    return total, ""


def _block_checks(m: Meeting, b: Block) -> list[Check]:
    def chk(name: str, ok: bool, detail: str = "") -> Check:
        return Check(name, m.rule, m.start, ok, detail)

    if b.action is None:
        out = [chk("format", False, f"unknown action label {b.raw_label!r}")]
        return out + ([chk("skip", False, "listed")] if not m.expected else [])
    if not m.expected:
        return [chk("skip", False, f"listed as {b.action.value}")]
    out = [chk("missing", True), chk("action", b.action in m.expected, b.action.value)]
    if m.rule in NEVER_EMAIL:
        out.append(chk("never_email", b.action is not Action.EMAIL, b.action.value))
    if b.action is Action.EMAIL:
        ok, detail = _mail_words(b.body)
        out += [chk("mail_words", ok, detail),
                chk("decline_note", bool(_DECLINE.search(b.body)))]
    return out


def score(day: Day, answer: Answer) -> tuple[Check, ...]:
    if not day.meetings:
        clean = not answer.blocks and not answer.has_table
        focus = bool(_FOCUS.search(answer.raw))
        return (Check("empty_day_no_table", None, None, clean, ""),
                Check("empty_day_focus", None, None, focus, ""))

    by_start = {m.start: m for m in day.meetings}
    first: dict[str, Block] = {}
    checks: list[Check] = []
    for b in answer.blocks:
        m = by_start.get(b.start)
        if m is None:
            checks.append(Check("format", None, b.start, False, f"unknown meeting at {b.start}"))
        elif b.start in first:
            checks.append(Check("format", m.rule, b.start, False, f"duplicate block at {b.start}"))
        else:
            first[b.start] = b
            checks += _block_checks(m, b)

    for m in day.meetings:
        if m.start in first:
            continue
        name = "missing" if m.expected else "skip"
        checks.append(Check(name, m.rule, m.start, not m.expected, "" if not m.expected else "no block"))

    expected = sum(_duration(m.start, m.end) for m in day.meetings if m.expected)
    if answer.meeting_minutes is None:
        checks.append(Check("totals_meeting", None, None, False, "unparsed"))
    else:
        checks.append(Check("totals_meeting", None, None, answer.meeting_minutes == expected,
                            f"{answer.meeting_minutes} vs {expected}"))

    freed, error = _freed(b for b in first.values() if by_start[b.start].expected)
    if error:
        checks.append(Check("totals_free", None, None, False, error))
    elif answer.freed_minutes is None:
        checks.append(Check("totals_free", None, None, False, "unparsed"))
    else:
        checks.append(Check("totals_free", None, None, answer.freed_minutes == freed,
                            f"{answer.freed_minutes} vs {freed}"))
    checks.append(Check("closing_note", None, None, answer.has_closing_note, ""))
    return tuple(checks)


def summarize(checks: Iterable[Check]) -> tuple[RuleRate, ...]:
    counts: defaultdict[str, list[int]] = defaultdict(lambda: [0, 0])
    for c in checks:
        name = c.rule if c.check == "action" and c.rule else c.check
        counts[name][0] += c.passed
        counts[name][1] += 1
    return tuple(RuleRate(n, p, t) for n, (p, t) in sorted(counts.items()))
