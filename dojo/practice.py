"""Hint ladder, drills, and a clean sheet for a second solve."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from dojo.catalog import ROOT, Kata, is_passed, load_progress, mark_progress

HINTS = ROOT / ".dojo" / "hints.json"
SESSION = ROOT / ".dojo" / "session.json"
ROUNDS = ROOT / ".dojo" / "rounds.jsonl"
ATTEMPTS = ROOT / ".dojo" / "attempts"

TALK = """Before you type:
1. Restate the contract in one sentence.
2. Name a slow solution and its cost.
3. Name a better solution and its cost.
4. Then code, and say what each block does.
"""


def split_hints(text: str) -> list[str]:
    parts = re.split(r"(?m)^##\s+(\d+)\s*$", text)
    numbered: dict[int, str] = {}
    if len(parts) % 2 != 1:
        raise ValueError("hints are malformed")
    for index in range(1, len(parts), 2):
        numbered[int(parts[index])] = parts[index + 1].strip()
    if sorted(numbered) != [1, 2, 3]:
        raise ValueError("hints need sections 1, 2, and 3")
    return [numbered[1], numbered[2], numbered[3]]


def extract_followups(text: str) -> str:
    match = re.search(r"(?m)^## Follow-ups\s*$", text)
    if match is None:
        return ""
    rest = text[match.end() :]
    next_heading = re.search(r"(?m)^## ", rest)
    body = rest[: next_heading.start()] if next_heading else rest
    return body.strip()


def _load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def _save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def revealed_count(kata_id: str) -> int:
    raw = _load_json(HINTS).get(kata_id, 0)
    return raw if isinstance(raw, int) else 0


def show_hint(kata: Kata, *, reset: bool = False, show_all: bool = False) -> int:
    hints = split_hints((kata.path / "hints.md").read_text(encoding="utf-8"))
    state = _load_json(HINTS)
    if reset:
        state[kata.id] = 0
        _save_json(HINTS, state)
        print(f"Hints for {kata.key} are closed again.")
        return 0
    count = 3 if show_all else min(3, revealed_count(kata.id) + 1)
    state[kata.id] = count
    _save_json(HINTS, state)
    shown = hints if show_all else [hints[count - 1]]
    label = f"All 3 hints for {kata.key}" if show_all else f"Hint {count} of 3 for {kata.key}"
    print(label)
    print()
    for index, hint in enumerate(shown, start=1 if show_all else count):
        if show_all:
            print(f"Hint {index}")
        print(hint)
        print()
    if count < 3:
        print(f"Next nudge: uv run dojo hint {kata.id}")
    else:
        print("That is the last nudge.")
        print(f"The lesson is {kata.path / 'walkthrough.md'}.")
        print(f"After you read it, blank the sheet with: uv run dojo redo {kata.id}")
    return 0


def sheet_names(lang: str) -> tuple[str, str]:
    if lang == "js":
        return "stub.js", "solution.js"
    if lang == "py":
        return "stub.py", "solution.py"
    raise ValueError(f"Unknown language {lang!r}")


def redo(kata: Kata, *, now: datetime | None = None, lang: str = "py") -> int:
    stub_name, solution_name = sheet_names(lang)
    stub = kata.path / stub_name
    solution = kata.path / solution_name
    current = solution.read_text(encoding="utf-8")
    blank = stub.read_text(encoding="utf-8")
    if current != blank:
        moment = now or datetime.now(timezone.utc)
        stamp = moment.strftime("%Y%m%dT%H%M%SZ")
        ATTEMPTS.mkdir(parents=True, exist_ok=True)
        archive = ATTEMPTS / f"{kata.id}-{stamp}{stub.suffix}"
        archive.write_text(current, encoding="utf-8")
        print(f"Archived the current sheet to {archive}")
    else:
        print("The sheet is already blank.")
    solution.write_text(blank, encoding="utf-8")
    mark_progress(kata.id, False, lang=lang)
    state = _load_json(HINTS)
    state[kata.id] = 0
    _save_json(HINTS, state)
    print(f"Restored {solution}")
    print("Hints are closed again.")
    print(f"uv run dojo show {kata.id}")
    return 0


def choose_drill(
    katas: list[Kata],
    *,
    pattern: str | None,
    pair: bool,
    kata: Kata | None,
    lang: str = "py",
) -> list[Kata]:
    if kata is not None:
        return [kata]
    progress = load_progress()
    pool = katas
    if pattern:
        needle = pattern.lower()
        pool = [item for item in katas if needle in item.pattern.lower()]
    open_katas = [item for item in pool if not is_passed(progress, item.id, lang)]
    if not open_katas:
        return []
    count = 2 if pair else 1
    return open_katas[:count]


def drill_budget(chosen: list[Kata], *, timed: bool) -> int | None:
    if not timed:
        return None
    if len(chosen) == 2:
        return min(45, sum(item.minutes for item in chosen))
    return chosen[0].minutes


def clock_line(elapsed: float, *, timed: bool, budget: object) -> str | None:
    if not timed or not isinstance(budget, int):
        return None
    relation = "inside" if elapsed <= budget else "over"
    return f"Time: {elapsed:.1f} min. Budget: {budget} min. You are {relation} the budget."


def start_drill(chosen: list[Kata], *, timed: bool = True, lang: str = "py") -> int:
    if not chosen:
        print("No open kata matches that drill.")
        return 1
    budget = drill_budget(chosen, timed=timed)
    session = {
        "kata_ids": [item.id for item in chosen],
        "started_at": datetime.now(timezone.utc).isoformat(),
        "budget_minutes": budget,
        "timed": timed,
        "lang": lang,
    }
    _save_json(SESSION, session)
    if timed:
        print(f"Drill started. Budget: {budget} min.")
    else:
        print("Drill started. No clock.")
    print(TALK)
    for item in chosen:
        if timed:
            print(f"{item.key}  {item.title}  ({item.pattern}, {item.minutes} min)")
        else:
            print(f"{item.key}  {item.title}  ({item.pattern})")
        print(f"uv run dojo show {item.id}")
    print()
    grade = "uv run dojo grade" if lang == "py" else "uv run dojo grade --lang js"
    print(grade)
    return 0


def _elapsed_minutes(started_at: str, now: datetime) -> float:
    started = datetime.fromisoformat(started_at)
    if started.tzinfo is None:
        started = started.replace(tzinfo=timezone.utc)
    return (now - started).total_seconds() / 60


def load_session() -> dict:
    return _load_json(SESSION)


def record_round(payload: dict) -> None:
    ROUNDS.parent.mkdir(parents=True, exist_ok=True)
    with ROUNDS.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload) + "\n")


def pattern_rows(katas: list[Kata], *, lang: str = "py") -> list[tuple[str, int, int]]:
    progress = load_progress()
    buckets: dict[str, list[Kata]] = {}
    for kata in katas:
        buckets.setdefault(kata.pattern, []).append(kata)
    rows = []
    for pattern in sorted(buckets):
        group = buckets[pattern]
        solved = sum(1 for kata in group if is_passed(progress, kata.id, lang))
        rows.append((pattern, len(group) - solved, solved))
    return rows
