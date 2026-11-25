"""Hint parsing and the follow-up slice stay stable."""

from pathlib import Path

from dojo.catalog import Kata, is_passed, progress_field
from dojo.practice import clock_line, drill_budget, extract_followups, sheet_names, split_hints


def test_split_hints_requires_three_sections():
    text = "# Hints\n\n## 1\nFirst.\n\n## 2\nSecond.\n\n## 3\nThird.\n"
    assert split_hints(text) == ["First.", "Second.", "Third."]


def _kata(minutes: int) -> Kata:
    return Kata("01", "pair-sum", "Pair sum", "hash map", "easy", minutes, Path("."))


def test_untimed_drill_has_no_budget():
    one = [_kata(15)]
    pair = [_kata(30), _kata(30)]
    assert drill_budget(one, timed=True) == 15
    assert drill_budget(pair, timed=True) == 45
    assert drill_budget([_kata(15), _kata(15)], timed=True) == 30
    assert drill_budget(one, timed=False) is None
    assert drill_budget(pair, timed=False) is None


def test_clock_line_stays_quiet_when_untimed():
    assert clock_line(50, timed=False, budget=15) is None
    assert clock_line(10, timed=True, budget=15) == "Time: 10.0 min. Budget: 15 min. You are inside the budget."
    assert clock_line(20, timed=True, budget=15) == "Time: 20.0 min. Budget: 15 min. You are over the budget."


def test_progress_is_tracked_per_language():
    assert progress_field("py") == "passed"
    assert progress_field("js") == "passed_js"
    progress = {"01": {"passed": True}}
    assert is_passed(progress, "01", "py")
    assert not is_passed(progress, "01", "js")
    assert is_passed({"01": {"passed_js": True}}, "01", "js")
    assert not is_passed({}, "01", "py")


def test_each_language_has_its_own_sheet():
    assert sheet_names("py") == ("stub.py", "solution.py")
    assert sheet_names("js") == ("stub.js", "solution.js")


def test_extract_followups_stops_at_the_next_heading():
    text = "# Walkthrough: X\n\n## Follow-ups\n\n- One.\n\n## Close the interview\n\nDone.\n"
    assert extract_followups(text) == "- One."
    assert extract_followups("no heading") == ""
