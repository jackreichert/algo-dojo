"""Race times a sheet against the reference and reads the growth."""

from __future__ import annotations

from pathlib import Path

import pytest

from dojo.catalog import ROOT, Kata
from dojo.cli import main
from dojo.race import Sample, js_names, judge, loaded_names, race

SIZES = (80, 160, 320)
LINEAR = """
def total(values: list[int]) -> int:
    return sum(values)
"""
QUADRATIC = """
def total(values: list[int]) -> int:
    acc = 0
    for value in values:
        acc += value
    waste = 0
    for _left in values:
        for value in values:
            waste += value
    if waste < 0:
        return waste
    return acc
"""
TEST_PY = "total = load_kata(Path(__file__).parent).total\n"
JS_LINEAR = """
export function total(values) {
  return values.reduce((sum, value) => sum + value, 0);
}
"""
JS_QUADRATIC = """
export function total(values) {
  let acc = 0;
  for (const value of values) acc += value;
  let waste = 0;
  for (const _left of values) {
    for (const value of values) waste += value;
  }
  if (waste < 0) return waste;
  return acc;
}
"""
TEST_JS = "const { total } = await loadKata(kataDir);\n"


def _kata(directory: Path, solution: str, reference: str, *, javascript: bool = False) -> Kata:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "solution.py").write_text(solution, encoding="utf-8")
    (directory / "reference.py").write_text(reference, encoding="utf-8")
    (directory / "test_kata.py").write_text(TEST_PY, encoding="utf-8")
    if javascript:
        (directory / "package.json").write_text('{"type":"module"}\n', encoding="utf-8")
        (directory / "solution.js").write_text(solution if solution.endswith("}\n") else JS_QUADRATIC, encoding="utf-8")
        (directory / "reference.js").write_text(reference if reference.strip().startswith("export") else JS_LINEAR, encoding="utf-8")
        (directory / "test_kata.js").write_text(TEST_JS, encoding="utf-8")
    return Kata(
        id="90",
        slug="sample",
        title="Sample",
        pattern="arrays",
        difficulty="easy",
        minutes=15,
        path=directory,
    )


def test_judge_names_growth_and_a_constant_gap():
    same = judge([Sample(10, 1.0, 1.0), Sample(40, 4.0, 4.0)], cap_seconds=1.5)
    assert same == (
        "Same growth. At n=40 your sheet takes 1.0× the reference.",
        0,
    )
    constant = judge([Sample(10, 4.0, 1.0), Sample(40, 16.0, 4.0)], cap_seconds=1.5)
    assert constant[1] == 0
    assert "4.0×" in constant[0]
    assert "Same growth" in constant[0]
    grows = judge([Sample(10, 2.0, 1.0), Sample(40, 16.0, 1.0)], cap_seconds=1.5)
    assert grows == ("Your sheet grows faster than the reference.", 1)
    slower_growth = judge([Sample(10, 8.0, 1.0), Sample(40, 2.0, 1.0)], cap_seconds=1.5)
    assert slower_growth[1] == 0
    assert "grows more slowly" in slower_growth[0]
    short = judge([Sample(200, 0.00026, 0.000004), Sample(800, 0.00017, 0.000011)], cap_seconds=1.5)
    assert short[1] == 0
    assert "short" in short[0]
    cap = judge([Sample(10, None, 0.2)], cap_seconds=1.5)
    assert cap[1] == 1
    assert "did not finish" in cap[0]


def test_loaded_names_match_the_real_bubble_and_stack_tests():
    bubble = ROOT / "katas" / "10-bubble-sort"
    stack = ROOT / "katas" / "28-min-stack"
    assert loaded_names((bubble / "test_kata.py").read_text(encoding="utf-8")) == ["bubble_sort"]
    assert js_names((bubble / "test_kata.js").read_text(encoding="utf-8")) == ["bubbleSort"]
    assert loaded_names((stack / "test_kata.py").read_text(encoding="utf-8")) == ["MinStack"]


def test_same_growth_stays_quiet(tmp_path, capsys):
    kata = _kata(tmp_path / "same", LINEAR, LINEAR)
    code = race(kata, sizes=SIZES, min_seconds=0.01, max_seconds=1.5)
    captured = capsys.readouterr().out
    assert code == 0
    assert "Same growth" in captured
    assert "grows faster" not in captured


def test_a_quadratic_sheet_grows_faster(tmp_path, capsys):
    kata = _kata(tmp_path / "quad", QUADRATIC, LINEAR)
    # n=320 of this loop is about 1 ms, under the short-run floor.
    code = race(kata, sizes=(400, 800, 1600), min_seconds=0.01, max_seconds=2.0)
    captured = capsys.readouterr().out
    assert code == 1, captured
    assert "grows faster" in captured


def test_different_results_skip_the_clock(tmp_path, capsys):
    kata = _kata(
        tmp_path / "differ",
        "def total(values: list[int]) -> int:\n    return 1\n",
        "def total(values: list[int]) -> int:\n    return 2\n",
    )
    code = race(kata, sizes=(20, 40), min_seconds=0.01, max_seconds=1.0)
    captured = capsys.readouterr().out
    assert code == 1
    assert "results differ" in captured
    assert "you" not in captured


def test_a_class_has_no_clock(tmp_path, capsys):
    source = "class Box:\n    def push(self, value: int) -> None:\n        return None\n"
    kata = _kata(tmp_path / "box", source, source)
    (kata.path / "test_kata.py").write_text(
        "Box = load_kata(Path(__file__).parent).Box\n",
        encoding="utf-8",
    )
    code = race(kata, sizes=(20,))
    captured = capsys.readouterr().out
    assert code == 2
    assert "no clock yet" in captured


def test_javascript_quadratic_grows_faster(tmp_path, capsys):
    directory = tmp_path / "js"
    kata = _kata(directory, LINEAR, LINEAR, javascript=True)
    (directory / "solution.js").write_text(JS_QUADRATIC, encoding="utf-8")
    (directory / "reference.js").write_text(JS_LINEAR, encoding="utf-8")
    code = race(kata, lang="js", sizes=(2500, 5000, 10000), min_seconds=0.02, max_seconds=3.0)
    captured = capsys.readouterr().out
    assert code == 1, captured
    assert "grows faster" in captured


def test_race_help_names_the_clock(capsys):
    with pytest.raises(SystemExit) as caught:
        main(["race", "--help"])
    assert caught.value.code == 0
    captured = capsys.readouterr().out
    assert "Time your sheet and the reference" in captured
    assert "--lang" in captured
