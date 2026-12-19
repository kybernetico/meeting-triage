"""Runner and report CLI: the I/O edge of triage_eval.

The model call is `claude -p` on the author's subscription (no API key):

    claude -p --model <MODEL> --safe-mode --tools "" --strict-mcp-config
           --no-session-persistence --system-prompt "You are a helpful assistant."

The message goes on stdin; cwd is a fresh temporary directory. `--safe-mode`
disables user hooks, plugins, CLAUDE.md, skills and MCP servers, so no local
setup (e.g. a terse-style SessionStart hook) can influence the answers.
(`--bare` would also do, but it refuses OAuth/subscription auth.)
"""

import argparse
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Mapping, Sequence
from datetime import date
from pathlib import Path

from triage_eval.model import Day, load_days
from triage_eval.parse import parse_answer
from triage_eval.render import build_message
from triage_eval.score import Check, score, summarize

MODEL = "claude-sonnet-5-5"
TIMEOUT_S = 300
SYSTEM_PROMPT = "You are a helpful assistant."

type Ask = Callable[[str], str]

_FENCE = re.compile(r"^````[^\n]*\n(.*?)^````[ \t]*$", re.M | re.S)
_RUN_FILE = re.compile(r"(?P<day>.+)-(?P<lang>de|en)-(?P<n>\d+)\.md")


class RunError(Exception):
    """The model call failed; the run is an error, not a rule failure."""


def read_prompt(path: Path) -> str:
    """The single four-backtick block of a prompt file, without the fences."""
    blocks = _FENCE.findall(path.read_text(encoding="utf-8"))
    if len(blocks) != 1:
        raise ValueError(f"{path}: expected exactly one fenced block, found {len(blocks)}")
    return str(blocks[0]).strip("\n")


def claude_ask(model: str) -> Ask:
    command = [
        "claude", "-p", "--model", model, "--safe-mode", "--tools", "",
        "--strict-mcp-config", "--no-session-persistence",
        "--system-prompt", SYSTEM_PROMPT,
    ]

    def ask(message: str) -> str:
        with tempfile.TemporaryDirectory() as cwd:
            try:
                done = subprocess.run(
                    command, input=message, capture_output=True, text=True,
                    timeout=TIMEOUT_S, cwd=cwd, check=False,
                )
            except subprocess.TimeoutExpired as e:
                raise RunError(f"timeout after {TIMEOUT_S}s") from e
        if done.returncode != 0:
            raise RunError(f"exit {done.returncode}: {(done.stderr or done.stdout).strip()[:300]}")
        if not done.stdout.strip():
            raise RunError("empty answer")
        return done.stdout

    return ask


def run_round(days: Sequence[Day], langs: Sequence[str], repeats: int,
              prompts: Mapping[str, str], ask: Ask, out: Path) -> list[str]:
    """Ask once per (day, lang, repeat); write `<day>-<lang>-<n>.md` on success only."""
    errors: list[str] = []
    out.mkdir(parents=True, exist_ok=True)
    for day in days:
        for lang in langs:
            for n in range(1, repeats + 1):
                name = f"{day.id}-{lang}-{n}"
                try:
                    answer = ask(build_message(prompts[lang], day, lang))
                except RunError as e:
                    errors.append(f"{name}: {e}")
                    continue
                (out / f"{name}.md").write_text(answer, encoding="utf-8")
    return errors


def _failing(name: str, c: Check) -> str:
    return f"{name} · {c.check} · {c.rule or '-'} · {c.meeting or '-'} · {c.detail}"


def report(out: Path, days: Sequence[Day]) -> str:
    by_id = {d.id: d for d in days}
    checks: list[Check] = []
    failing: list[str] = []
    for path in sorted(out.glob("*.md")):
        hit = _RUN_FILE.fullmatch(path.name)
        if not hit:
            continue  # report.md and other files
        if hit["day"] not in by_id:
            raise ValueError(f"{path.name}: unknown day {hit['day']!r}")
        run = score(by_id[hit["day"]], parse_answer(path.read_text(encoding="utf-8"), hit["lang"]))
        checks += run
        failing += [_failing(path.stem, c) for c in run if not c.passed]
    rows = [
        f"| {r.name} | {r.passed} | {r.total} | {100 * r.passed / r.total:.0f} |"
        for r in summarize(checks)
    ]
    lines = ["| name | passed | total | rate % |", "|---|---|---|---|", *rows,
             "", "Failing checks", "", *(failing or ["none"])]
    return "\n".join(lines) + "\n"


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="triage-eval")
    sub = p.add_subparsers(dest="cmd", required=True)
    run = sub.add_parser("run", help="ask the model and store answers")
    run.add_argument("--repeats", type=int, default=3)
    run.add_argument("--langs", default="de,en")
    run.add_argument("--days", default="", help="comma-separated day ids; default all")
    run.add_argument("--model", default=MODEL)
    run.add_argument("--days-dir", type=Path, default=Path("eval/days"))
    run.add_argument("--prompt", type=Path, default=Path("prompts/meeting-triage.md"))
    run.add_argument("--out", type=Path, default=None)
    rep = sub.add_parser("report", help="score stored answers")
    rep.add_argument("out", type=Path)
    rep.add_argument("--days-dir", type=Path, default=Path("eval/days"))
    return p


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    days = load_days(args.days_dir)
    if args.cmd == "report":
        text = report(args.out, days)
        (args.out / "report.md").write_text(text, encoding="utf-8")
        print(text, end="")
        return 0
    wanted = [d for d in args.days.split(",") if d]
    unknown = set(wanted) - {d.id for d in days}
    if unknown:
        print(f"unknown days: {sorted(unknown)}", file=sys.stderr)
        return 2
    chosen = [d for d in days if not wanted or d.id in wanted]
    langs = [x for x in args.langs.split(",") if x]
    prompt = read_prompt(args.prompt)  # one prompt for all languages
    prompts = {lang: prompt for lang in langs}
    out: Path = args.out or Path("eval/runs") / date.today().isoformat()
    errors = run_round(chosen, langs, args.repeats, prompts, claude_ask(args.model), out)
    for e in errors:
        print(f"ERROR {e}", file=sys.stderr)
    print(f"wrote answers to {out}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
