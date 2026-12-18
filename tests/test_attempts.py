"""Archived sheets stay readable after a redo."""

import json
from datetime import datetime, timezone
from pathlib import Path

import dojo.catalog as catalog
import dojo.practice as practice
from dojo.catalog import Kata
from dojo.cli import _attempts, _show
from dojo.practice import (
    format_attempt_line,
    last_solved_line,
    load_attempt_records,
    render_last_solved,
    sheet_status,
)


def _isolate(tmp_path: Path, monkeypatch) -> Path:
    dojo_dir = tmp_path / ".dojo"
    dojo_dir.mkdir()
    monkeypatch.setattr(catalog, "PROGRESS", dojo_dir / "progress.json")
    monkeypatch.setattr(practice, "HINTS", dojo_dir / "hints.json")
    monkeypatch.setattr(practice, "SESSION", dojo_dir / "session.json")
    monkeypatch.setattr(practice, "ATTEMPTS", dojo_dir / "attempts")
    monkeypatch.setattr(practice, "ATTEMPTS_LOG", dojo_dir / "attempts.jsonl")
    return dojo_dir


def _kata(path: Path, kata_id: str = "04") -> Kata:
    return Kata(kata_id, "warmer-span", "Warmer span", "stack", "medium", 25, path)


def _write_sheet(path: Path, *, solution: str, stub: str = "def warmer_span():\n    raise NotImplementedError\n") -> None:
    path.mkdir(parents=True)
    (path / "stub.py").write_text(stub, encoding="utf-8")
    (path / "solution.py").write_text(solution, encoding="utf-8")
    (path / "prompt.md").write_text("# Warmer span\n", encoding="utf-8")


def test_last_solved_uses_a_pass_then_an_unknown_sheet():
    unknown = [{"at": "2026-11-25T14:39:54+00:00"}]
    assert render_last_solved("py", solved_at=None, solves=0, attempts=unknown) == (
        "Last solved: 2026-11-25 14:39 UTC  py"
    )
    failed = [{"at": "2026-11-25T11:00:00+00:00", "passed": False}]
    assert render_last_solved("py", solved_at=None, solves=0, attempts=failed) == "Last solved: never"
    passed = [
        {"at": "2026-11-25T11:00:00+00:00", "passed": True},
        {"at": "2026-11-25T12:00:00+00:00", "passed": False},
    ]
    assert render_last_solved("py", solved_at=None, solves=2, attempts=passed) == (
        "Last solved: 2026-11-25 11:00 UTC  py  (2 solves)"
    )
    assert render_last_solved("py", solved_at="2026-11-25T16:00:00+00:00", solves=1, attempts=passed) == (
        "Last solved: 2026-11-25 16:00 UTC  py  (1 solve)"
    )
    unknown_after_pass = [
        {"at": "2026-11-25T11:00:00+00:00", "passed": True},
        {"at": "2026-11-25T12:00:00+00:00"},
    ]
    assert render_last_solved("py", solved_at=None, solves=1, attempts=unknown_after_pass) == (
        "Last solved: 2026-11-25 11:00 UTC  py  (1 solve)"
    )
    two_passes = [
        {"at": "2026-11-25T11:00:00+00:00", "passed": True},
        {"at": "2026-11-25T15:00:00+00:00", "passed": True},
    ]
    assert render_last_solved("py", solved_at=None, solves=2, attempts=two_passes) == (
        "Last solved: 2026-11-25 15:00 UTC  py  (2 solves)"
    )
    assert render_last_solved("py", solved_at="2026-11-25T10:00:00+00:00", solves=2, attempts=two_passes) == (
        "Last solved: 2026-11-25 10:00 UTC  py  (2 solves)"
    )


def test_sheet_status_keeps_a_blank_redo_visible():
    progress = {"04": {"passed": False, "solves": 2, "passed_js": True}}
    assert sheet_status(progress, "04", "py") == "again"
    assert sheet_status(progress, "04", "js") == "solved"
    assert sheet_status({"04": {"passed": True, "solves": 2}}, "04", "py") == "solved"
    assert sheet_status({"04": {"passed": False, "solves": 0}}, "04", "py") == "open"
    mixed = {"35": {"passed": True, "solves": 2, "passed_js": False, "solves_js": 1}}
    assert sheet_status(mixed, "35", "py") == "solved"
    assert sheet_status(mixed, "35", "js") == "again"
    assert sheet_status({}, "04", "py") == "open"


def test_attempt_line_omits_unknown_fields():
    assert format_attempt_line(1, {"at": "2026-11-25T14:39:54+00:00"}) == "1  2026-11-25 14:39"
    full = {
        "at": "2026-11-25T14:39:54+00:00",
        "passed": True,
        "hints": 1,
        "minutes": 18.0,
    }
    assert format_attempt_line(2, full) == "2  2026-11-25 14:39  passed  1 hint  18 min"
    failed = {"at": "2026-11-25T14:39:54+00:00", "passed": False, "hints": 2}
    assert format_attempt_line(3, failed) == "3  2026-11-25 14:39  failed  2 hints"


def test_backfill_reads_archive_names_once(tmp_path, monkeypatch):
    dojo_dir = _isolate(tmp_path, monkeypatch)
    attempts = dojo_dir / "attempts"
    attempts.mkdir()
    (attempts / "34-20261125T143954Z.py").write_text("py\n", encoding="utf-8")
    (attempts / "35-20261128T133620Z.js").write_text("js\n", encoding="utf-8")
    (attempts / "04-20261399T143954Z.py").write_text("bad date\n", encoding="utf-8")
    (attempts / "notes.txt").write_text("nope\n", encoding="utf-8")
    first = load_attempt_records()
    second = load_attempt_records()
    assert [(record["kata"], record["lang"]) for record in first] == [("34", "py"), ("35", "js")]
    assert "passed" not in first[0]
    assert second == first
    assert len((dojo_dir / "attempts.jsonl").read_text(encoding="utf-8").splitlines()) == 2
    assert last_solved_line("04", "py") == "Last solved: never"


def test_redo_logs_a_passing_sheet_and_counts_the_solve(tmp_path, monkeypatch):
    dojo_dir = _isolate(tmp_path, monkeypatch)
    kata_dir = tmp_path / "04-warmer-span"
    solution = "def warmer_span():\n    return []\n"
    _write_sheet(kata_dir, solution=solution)
    (dojo_dir / "progress.json").write_text(
        json.dumps({"04": {"passed": True, "solved_at": "2026-11-25T12:00:00+00:00", "passed_js": True}}) + "\n",
        encoding="utf-8",
    )
    (dojo_dir / "hints.json").write_text(json.dumps({"04": 1}) + "\n", encoding="utf-8")
    (dojo_dir / "session.json").write_text(
        json.dumps(
            {
                "kata_ids": ["04"],
                "started_at": "2026-11-25T14:21:54+00:00",
                "timed": True,
                "lang": "py",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    now = datetime(2026, 11, 25, 14, 39, 54, tzinfo=timezone.utc)
    assert practice.redo(_kata(kata_dir), now=now, lang="py") == 0
    progress = json.loads((dojo_dir / "progress.json").read_text(encoding="utf-8"))
    assert progress["04"]["passed"] is False
    assert progress["04"]["passed_js"] is True
    assert progress["04"]["solves"] == 1
    assert progress["04"]["solved_at"] == "2026-11-25T12:00:00+00:00"
    record = json.loads((dojo_dir / "attempts.jsonl").read_text(encoding="utf-8"))
    assert record["passed"] is True
    assert record["hints"] == 1
    assert record["minutes"] == 18.0
    assert record["file"] == "04-20261125T143954Z.py"
    assert (dojo_dir / "attempts" / record["file"]).read_text(encoding="utf-8") == solution
    assert (kata_dir / "solution.py").read_text(encoding="utf-8") == (kata_dir / "stub.py").read_text(encoding="utf-8")
    assert format_attempt_line(1, record) == "1  2026-11-25 14:39  passed  1 hint  18 min"


def test_redo_of_a_failing_sheet_does_not_count_a_solve(tmp_path, monkeypatch):
    dojo_dir = _isolate(tmp_path, monkeypatch)
    kata_dir = tmp_path / "04-warmer-span"
    _write_sheet(kata_dir, solution="def warmer_span():\n    return []\n")
    (dojo_dir / "progress.json").write_text(json.dumps({"04": {"passed": False}}) + "\n", encoding="utf-8")
    assert practice.redo(_kata(kata_dir), now=datetime(2026, 11, 25, tzinfo=timezone.utc), lang="py") == 0
    progress = json.loads((dojo_dir / "progress.json").read_text(encoding="utf-8"))
    assert "solves" not in progress["04"]
    record = json.loads((dojo_dir / "attempts.jsonl").read_text(encoding="utf-8"))
    assert record["passed"] is False
    assert record["hints"] == 0
    assert "minutes" not in record


def test_redo_all_restores_python_and_javascript(tmp_path, monkeypatch):
    dojo_dir = _isolate(tmp_path, monkeypatch)
    kata_dir = tmp_path / "35-selection-sort"
    kata_dir.mkdir()
    (kata_dir / "stub.py").write_text("def selection_sort():\n    raise NotImplementedError\n", encoding="utf-8")
    (kata_dir / "solution.py").write_text("def selection_sort():\n    return []\n", encoding="utf-8")
    (kata_dir / "stub.js").write_text("export function selectionSort() {}\n", encoding="utf-8")
    (kata_dir / "solution.js").write_text(
        "export function selectionSort() { return []; }\n",
        encoding="utf-8",
    )
    (dojo_dir / "progress.json").write_text(
        json.dumps({"35": {"passed": True, "solves": 1, "passed_js": True, "solves_js": 1}}) + "\n",
        encoding="utf-8",
    )
    kata = Kata("35", "selection-sort", "Selection sort", "sorting", "easy", 15, kata_dir)
    now = datetime(2026, 11, 28, 13, 36, 20, tzinfo=timezone.utc)
    assert practice.redo(kata, now=now, langs=("py", "js")) == 0
    assert (kata_dir / "solution.py").read_text(encoding="utf-8") == (
        kata_dir / "stub.py"
    ).read_text(encoding="utf-8")
    assert (kata_dir / "solution.js").read_text(encoding="utf-8") == (
        kata_dir / "stub.js"
    ).read_text(encoding="utf-8")
    progress = json.loads((dojo_dir / "progress.json").read_text(encoding="utf-8"))
    assert progress["35"]["passed"] is False
    assert progress["35"]["passed_js"] is False
    assert progress["35"]["solves"] == 2
    assert progress["35"]["solves_js"] == 2
    records = load_attempt_records()
    assert {record["lang"] for record in records} == {"py", "js"}


def test_redo_js_leaves_the_python_solve(tmp_path, monkeypatch):
    dojo_dir = _isolate(tmp_path, monkeypatch)
    kata_dir = tmp_path / "35-selection-sort"
    kata_dir.mkdir()
    stub = "export function selectionSort() {}\n"
    (kata_dir / "stub.js").write_text(stub, encoding="utf-8")
    (kata_dir / "solution.js").write_text("export function selectionSort() { return []; }\n", encoding="utf-8")
    (dojo_dir / "progress.json").write_text(
        json.dumps({"35": {"passed": True, "solves": 2, "passed_js": True}}) + "\n",
        encoding="utf-8",
    )
    kata = Kata("35", "selection-sort", "Selection sort", "sorting", "easy", 15, kata_dir)
    assert practice.redo(kata, now=datetime(2026, 11, 28, 13, 36, 20, tzinfo=timezone.utc), lang="js") == 0
    progress = json.loads((dojo_dir / "progress.json").read_text(encoding="utf-8"))
    assert progress["35"]["passed"] is True
    assert progress["35"]["solves"] == 2
    assert progress["35"]["passed_js"] is False
    assert progress["35"]["solves_js"] == 1


def test_redo_uses_a_second_name_when_the_stamp_exists(tmp_path, monkeypatch):
    dojo_dir = _isolate(tmp_path, monkeypatch)
    attempts = dojo_dir / "attempts"
    attempts.mkdir()
    (attempts / "04-20261125T143954Z.py").write_text("older\n", encoding="utf-8")
    kata_dir = tmp_path / "04-warmer-span"
    _write_sheet(kata_dir, solution="def warmer_span():\n    return []\n")
    now = datetime(2026, 11, 25, 14, 39, 54, tzinfo=timezone.utc)
    assert practice.redo(_kata(kata_dir), now=now, lang="py") == 0
    records = load_attempt_records()
    assert [record["file"] for record in records] == [
        "04-20261125T143954Z.py",
        "04-20261125T143954Z-2.py",
    ]
    assert "passed" not in records[0]
    assert records[1]["passed"] is False
    assert (attempts / "04-20261125T143954Z-2.py").read_text(encoding="utf-8").startswith("def warmer_span")


def test_show_prints_last_solved_before_the_prompt(tmp_path, monkeypatch, capsys):
    dojo_dir = _isolate(tmp_path, monkeypatch)
    attempts = dojo_dir / "attempts"
    attempts.mkdir()
    (attempts / "04-20261125T143954Z.py").write_text("code\n", encoding="utf-8")
    kata_dir = tmp_path / "04-warmer-span"
    _write_sheet(kata_dir, solution="def warmer_span():\n    raise NotImplementedError\n")
    assert _show(_kata(kata_dir), lang="py") == 0
    out = capsys.readouterr().out
    assert out.startswith("Last solved: 2026-11-25 14:39 UTC  py\n\n# Warmer span\n")
    assert last_solved_line("04", "js") == "Last solved: never"


def test_show_keeps_solved_at_ahead_of_a_later_archive(tmp_path, monkeypatch, capsys):
    dojo_dir = _isolate(tmp_path, monkeypatch)
    attempts = dojo_dir / "attempts"
    attempts.mkdir()
    (attempts / "04-20261125T150000Z.py").write_text("later\n", encoding="utf-8")
    (dojo_dir / "progress.json").write_text(
        json.dumps({"04": {"passed": False, "solves": 1, "solved_at": "2026-11-25T10:00:00+00:00"}}) + "\n",
        encoding="utf-8",
    )
    kata_dir = tmp_path / "04-warmer-span"
    _write_sheet(kata_dir, solution="def warmer_span():\n    raise NotImplementedError\n")
    assert _show(_kata(kata_dir), lang="py") == 0
    assert capsys.readouterr().out.startswith("Last solved: 2026-11-25 10:00 UTC  py  (1 solve)\n\n")


def test_backfill_keeps_the_older_same_second_sheet_first(tmp_path, monkeypatch, capsys):
    dojo_dir = _isolate(tmp_path, monkeypatch)
    attempts = dojo_dir / "attempts"
    attempts.mkdir()
    (attempts / "04-20261125T143954Z-2.py").write_text("newer\n", encoding="utf-8")
    (attempts / "04-20261125T143954Z.py").write_text("older\n", encoding="utf-8")
    records = load_attempt_records()
    assert [record["file"] for record in records] == [
        "04-20261125T143954Z.py",
        "04-20261125T143954Z-2.py",
    ]
    kata = _kata(tmp_path / "04-warmer-span")
    assert _attempts([kata], token="04", number=1, lang=None) == 0
    assert capsys.readouterr().out == "older\n"
    assert _attempts([kata], token="04", number=2, lang="py") == 0
    assert capsys.readouterr().out == "newer\n"


def test_redo_accepts_a_naive_clock_during_a_drill(tmp_path, monkeypatch):
    dojo_dir = _isolate(tmp_path, monkeypatch)
    kata_dir = tmp_path / "04-warmer-span"
    solution = "def warmer_span():\n    return []\n"
    _write_sheet(kata_dir, solution=solution)
    (dojo_dir / "session.json").write_text(
        json.dumps(
            {
                "kata_ids": ["04"],
                "started_at": "2026-11-25T14:21:54+00:00",
                "timed": True,
                "lang": "py",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    now = datetime(2026, 11, 25, 14, 39, 54)
    assert practice.redo(_kata(kata_dir), now=now, lang="py") == 0
    record = json.loads((dojo_dir / "attempts.jsonl").read_text(encoding="utf-8"))
    assert record["minutes"] == 18.0
    assert (dojo_dir / "attempts" / record["file"]).read_text(encoding="utf-8") == solution
    assert (kata_dir / "solution.py").read_text(encoding="utf-8") == (kata_dir / "stub.py").read_text(encoding="utf-8")


def test_attempts_command_prints_one_archived_sheet(tmp_path, monkeypatch, capsys):
    dojo_dir = _isolate(tmp_path, monkeypatch)
    attempts = dojo_dir / "attempts"
    attempts.mkdir()
    (attempts / "04-20261125T113838Z.py").write_text("first\n", encoding="utf-8")
    (attempts / "04-20261125T143954Z.py").write_text("second\n", encoding="utf-8")
    kata = _kata(tmp_path / "04-warmer-span")
    assert _attempts([kata], token="04", number=2, lang=None) == 0
    assert capsys.readouterr().out == "second\n"
    assert _attempts([kata], token="04", number=3, lang="py") == 1
    assert "No sheet 3" in capsys.readouterr().out
