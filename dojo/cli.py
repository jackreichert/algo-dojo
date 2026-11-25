"""Command line for listing katas and running their tests."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from datetime import datetime, timezone

from dojo.catalog import ROOT, Kata, discover, load_progress, mark_progress, resolve
from dojo.practice import (
    choose_drill,
    extract_followups,
    load_session,
    clock_line,
    pattern_rows,
    record_round,
    redo,
    show_hint,
    start_drill,
    _elapsed_minutes,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="dojo",
        description="Practice interview katas. Tests hit solution.py. Walkthroughs stay closed until you want them.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="Show the kata catalog")
    sub.add_parser("patterns", help="Show open and solved counts by pattern")

    nxt = sub.add_parser("next", help="Show the next kata that is not marked solved")
    nxt.add_argument("--pattern", help="Only katas whose pattern contains this text")

    show = sub.add_parser("show", help="Print a prompt")
    show.add_argument("kata", help="Id, slug, or folder name")

    hint = sub.add_parser("hint", help="Reveal the next nudge. The walkthrough stays closed.")
    hint.add_argument("kata", nargs="?", help="Id, slug, or folder name. Defaults to the open drill.")
    hint.add_argument("--reset", action="store_true", help="Close the hints again")
    hint.add_argument("--all", action="store_true", help="Reveal all three hints")

    redo_cmd = sub.add_parser("redo", aliases=["reset"], help="Archive your sheet and restore the blank stub")
    redo_cmd.add_argument("kata", help="Id, slug, or folder name")
    redo_cmd.set_defaults(command="redo")

    drill = sub.add_parser("drill", help="Start a round")
    drill.add_argument("kata", nargs="?", help="Id, slug, or folder name")
    drill.add_argument("--pair", action="store_true", help="Two open katas. A timed pair is capped at 45 minutes")
    drill.add_argument("--pattern", help="Only katas whose pattern contains this text")
    drill.add_argument("--untimed", action="store_true", help="Same round, with no clock and no budget")

    sub.add_parser("grade", help="Test the open drill. A timed drill also reports the clock")

    test = sub.add_parser("test", help="Run tests against your solution.py")
    test.add_argument("kata", nargs="?", help="Id, slug, or folder name. Omit to run every kata.")

    check = sub.add_parser("check", help="Run tests against the reference solutions")
    check.add_argument("kata", nargs="?", help="Id, slug, or folder name. Omit to check every kata.")

    args = parser.parse_args(argv)
    katas = discover()
    if not katas:
        print("No katas found.", file=sys.stderr)
        return 1

    if args.command == "list":
        return _list(katas)
    if args.command == "patterns":
        return _patterns(katas)
    if args.command == "next":
        return _next(katas, pattern=args.pattern)
    if args.command == "show":
        return _show(resolve(args.kata, katas))
    if args.command == "hint":
        return show_hint(_hint_target(args.kata, katas), reset=args.reset, show_all=args.all)
    if args.command == "redo":
        return redo(resolve(args.kata, katas))
    if args.command == "drill":
        chosen = choose_drill(
            katas,
            pattern=args.pattern,
            pair=args.pair,
            kata=resolve(args.kata, katas) if args.kata else None,
        )
        return start_drill(chosen, timed=not args.untimed)
    if args.command == "grade":
        return _grade(katas)
    if args.command == "test":
        chosen = [resolve(args.kata, katas)] if args.kata else katas
        return _pytest(chosen, reference=False, record=True)
    if args.command == "check":
        chosen = [resolve(args.kata, katas)] if args.kata else katas
        return _pytest(chosen, reference=True, record=False)
    parser.error(f"Unknown command {args.command}")
    return 2


def _list(katas: list[Kata]) -> int:
    progress = load_progress()
    print(f"{'id':<4} {'slug':<20} {'level':<8} {'min':>4}  {'pattern':<22} status")
    for kata in katas:
        solved = bool(progress.get(kata.id, {}).get("passed"))
        status = "solved" if solved else "open"
        print(
            f"{kata.id:<4} {kata.slug:<20} {kata.difficulty:<8} {kata.minutes:>4}  {kata.pattern:<22} {status}"
        )
    print()
    print("Start a clock:  uv run dojo drill")
    print("No clock:       uv run dojo drill --untimed")
    print("Two in 45 min:  uv run dojo drill --pair")
    return 0


def _patterns(katas: list[Kata]) -> int:
    print(f"{'pattern':<22} {'open':>5} {'solved':>7}")
    for pattern, open_count, solved in pattern_rows(katas):
        print(f"{pattern:<22} {open_count:>5} {solved:>7}")
    return 0


def _next(katas: list[Kata], *, pattern: str | None = None) -> int:
    progress = load_progress()
    pool = katas
    if pattern:
        needle = pattern.lower()
        pool = [kata for kata in katas if needle in kata.pattern.lower()]
        if not pool:
            print(f"No kata has a pattern matching {pattern!r}.")
            return 1
    for kata in pool:
        if not progress.get(kata.id, {}).get("passed"):
            print(f"Next: {kata.key}  {kata.title}")
            print(f"Pattern: {kata.pattern}  ({kata.difficulty}, {kata.minutes} min)")
            print(kata.path / "prompt.md")
            print()
            print(f"uv run dojo drill {kata.id}")
            return 0
    print("Every kata in that set is marked solved.")
    return 0


def _hint_target(token: str | None, katas: list[Kata]) -> Kata:
    if token:
        return resolve(token, katas)
    session = load_session()
    ids = session.get("kata_ids")
    if isinstance(ids, list) and ids:
        return resolve(str(ids[0]), katas)
    for kata in katas:
        if not load_progress().get(kata.id, {}).get("passed"):
            return kata
    return katas[0]


def _show(kata: Kata) -> int:
    text = (kata.path / "prompt.md").read_text(encoding="utf-8")
    print(text, end="" if text.endswith("\n") else "\n")
    return 0


def _pytest(katas: list[Kata], *, reference: bool, record: bool) -> int:
    env = os.environ.copy()
    if reference:
        env["DOJO_REFERENCE"] = "1"
    else:
        env.pop("DOJO_REFERENCE", None)
    paths = [str(kata.path) for kata in katas]
    completed = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", *paths],
        cwd=ROOT,
        env=env,
    )
    passed = completed.returncode == 0
    if record and len(katas) == 1:
        mark_progress(katas[0].id, passed)
        if passed:
            _celebrate(katas[0])
        else:
            print()
            print(f"Edit {katas[0].path / 'solution.py'}")
            print(f"One nudge, the lesson stays closed: uv run dojo hint {katas[0].id}")
    return completed.returncode


def _celebrate(kata: Kata) -> None:
    print()
    print(f"Solved {kata.key}.")
    followups = extract_followups((kata.path / "walkthrough.md").read_text(encoding="utf-8"))
    if followups:
        print("Answer these out loud before you open the lesson:")
        print()
        print(followups)
        print()
    print(f"Lesson: {kata.path / 'walkthrough.md'}")
    print(f"Blank sheet, when you want the pattern again: uv run dojo redo {kata.id}")


def _grade(katas: list[Kata]) -> int:
    session = load_session()
    ids = session.get("kata_ids")
    started_at = session.get("started_at")
    budget = session.get("budget_minutes")
    timed = session.get("timed", True)
    if not isinstance(timed, bool):
        timed = True
    if not isinstance(ids, list) or not ids or not isinstance(started_at, str):
        print("No drill is open. Start one with: uv run dojo drill")
        return 1
    chosen = [resolve(str(kata_id), katas) for kata_id in ids]
    now = datetime.now(timezone.utc)
    elapsed = _elapsed_minutes(started_at, now)
    exit_code = _pytest(chosen, reference=False, record=False)
    passed = exit_code == 0
    if len(chosen) == 1:
        mark_progress(chosen[0].id, passed)
        if passed:
            _celebrate(chosen[0])
        else:
            print()
            print(f"Edit {chosen[0].path / 'solution.py'}")
            print(f"One nudge, the lesson stays closed: uv run dojo hint {chosen[0].id}")
    line = clock_line(elapsed, timed=timed, budget=budget)
    if line:
        print(line)
    elif not timed:
        print("Untimed round. Tests are the grade.")
    record_round(
        {
            "kata_ids": [kata.id for kata in chosen],
            "started_at": started_at,
            "elapsed_minutes": round(elapsed, 2),
            "budget_minutes": budget,
            "timed": timed,
            "passed": passed,
        }
    )
    if not passed and len(chosen) != 1:
        print(f"Stuck: uv run dojo hint {chosen[0].id}")
    return exit_code
