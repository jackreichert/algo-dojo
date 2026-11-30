"""Find katas from the folder layout."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KATAS = ROOT / "katas"
PROGRESS = ROOT / ".dojo" / "progress.json"

REQUIRED = (
    "meta.json",
    "prompt.md",
    "solution.py",
    "stub.py",
    "reference.py",
    "test_kata.py",
    "walkthrough.md",
    "hints.md",
)


@dataclass(frozen=True)
class Kata:
    id: str
    slug: str
    title: str
    pattern: str
    difficulty: str
    minutes: int
    path: Path

    @property
    def key(self) -> str:
        return f"{self.id}-{self.slug}"


def discover() -> list[Kata]:
    found: list[Kata] = []
    for meta_path in sorted(KATAS.glob("*/meta.json")):
        data = json.loads(meta_path.read_text(encoding="utf-8"))
        found.append(
            Kata(
                id=str(data["id"]),
                slug=str(data["slug"]),
                title=str(data["title"]),
                pattern=str(data["pattern"]),
                difficulty=str(data["difficulty"]),
                minutes=int(data["minutes"]),
                path=meta_path.parent,
            )
        )
    return found


def resolve(token: str, katas: list[Kata] | None = None) -> Kata:
    katas = discover() if katas is None else katas
    needle = token.strip().lower()
    exact = [
        kata
        for kata in katas
        if needle in {kata.id, kata.slug, kata.key, kata.title.lower()}
    ]
    if len(exact) == 1:
        return exact[0]
    prefix = [
        kata
        for kata in katas
        if kata.slug.startswith(needle) or kata.key.startswith(needle) or kata.id == needle
    ]
    if len(prefix) == 1:
        return prefix[0]
    names = ", ".join(kata.key for kata in katas)
    raise SystemExit(f"No single kata matches {token!r}. Known: {names}")


def load_progress() -> dict[str, dict[str, object]]:
    if not PROGRESS.exists():
        return {}
    data = json.loads(PROGRESS.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return {}
    return data


def progress_field(lang: str) -> str:
    if lang == "py":
        return "passed"
    if lang == "js":
        return "passed_js"
    raise ValueError(f"Unknown language {lang!r}")


def solves_field(lang: str) -> str:
    if lang == "py":
        return "solves"
    if lang == "js":
        return "solves_js"
    raise ValueError(f"Unknown language {lang!r}")


def solved_at_field(lang: str) -> str:
    if lang == "py":
        return "solved_at"
    if lang == "js":
        return "solved_at_js"
    raise ValueError(f"Unknown language {lang!r}")


def _entry(progress: dict[str, dict[str, object]], kata_id: str) -> dict[str, object]:
    entry = progress.get(kata_id, {})
    return entry if isinstance(entry, dict) else {}


def is_passed(progress: dict[str, dict[str, object]], kata_id: str, lang: str) -> bool:
    return bool(_entry(progress, kata_id).get(progress_field(lang)))


def solve_count(progress: dict[str, dict[str, object]], kata_id: str, lang: str) -> int:
    raw = _entry(progress, kata_id).get(solves_field(lang), 0)
    if isinstance(raw, bool) or not isinstance(raw, int) or raw < 0:
        return 0
    return raw


def solved_at_value(progress: dict[str, dict[str, object]], kata_id: str, lang: str) -> str | None:
    raw = _entry(progress, kata_id).get(solved_at_field(lang))
    return raw if isinstance(raw, str) and raw else None


def mark_progress(kata_id: str, passed: bool, *, lang: str = "py", **fields: object) -> None:
    PROGRESS.parent.mkdir(parents=True, exist_ok=True)
    data = load_progress()
    entry = data.get(kata_id, {})
    if not isinstance(entry, dict):
        entry = {}
    entry[progress_field(lang)] = passed
    entry.update(fields)
    data[kata_id] = entry
    PROGRESS.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
