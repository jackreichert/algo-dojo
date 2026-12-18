"""Time a worksheet against the reference at a few input sizes.

Each call gets a fresh copy of the input. An in-place sort must not see
sorted data on the next lap and then look linear. A constant gap is the
same growth. A gap that widens as the input grows is a higher cost.
"""

from __future__ import annotations

import ast
import inspect
import json
import random
import re
import signal
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from dojo.catalog import ROOT, Kata
from dojo.compare import _brief, _same
from dojo.loader import _load_module

DEFAULT_SIZES = (160, 320, 640)
SKIP = {"power_set", "orderings", "nest_pairs"}
_JS_NAMES = re.compile(
    r"const\s*\{\s*([^}]+)\}\s*=\s*(?:await\s+)?(?:loadKata\s*\([^)]*\)|kata)"
)


@dataclass(frozen=True)
class Sample:
    n: int
    sheet: float | None
    reference: float | None


def race(
    kata: Kata,
    *,
    lang: str = "py",
    sizes: tuple[int, ...] = DEFAULT_SIZES,
    min_seconds: float = 0.02,
    max_seconds: float = 1.5,
) -> int:
    target = _target(kata, sizes)
    if target is None:
        print(
            "This kata has no scale yet. "
            "Race times a list, a string, or a list plus a number. "
            "A class, a tree, or a graph has no clock yet."
        )
        return 2
    name, cases = target
    print(f"{kata.id} {kata.slug}  {lang}  {name}")
    if lang == "js":
        return _race_js(kata, name, cases, min_seconds=min_seconds, max_seconds=max_seconds)
    return _race_py(kata, name, cases, min_seconds=min_seconds, max_seconds=max_seconds)


def judge(samples: list[Sample], *, cap_seconds: float) -> tuple[str, int]:
    capped = next((item for item in samples if item.sheet is None or item.reference is None), None)
    finished = [
        item
        for item in samples
        if item.sheet is not None and item.reference is not None and item.reference > 0
    ]
    if capped is not None and (capped.sheet is None or capped.reference is None):
        if capped.sheet is None and capped.reference is not None:
            took = _format_ms(capped.reference)
            return (
                f"Your sheet did not finish within {cap_seconds:.1f}s at n={capped.n}. "
                f"The reference took {took}.",
                1,
            )
        if capped.reference is None and capped.sheet is not None:
            return (f"The reference did not finish within {cap_seconds:.1f}s at n={capped.n}.", 2)
        return (f"Both runs hit the {cap_seconds:.1f}s cap at n={capped.n}.", 2)
    if len(finished) < 2:
        if not finished:
            return ("The race produced no times.", 2)
        ratio = finished[-1].sheet / finished[-1].reference
        return (
            f"Only one size finished. At n={finished[-1].n} your sheet takes {_times(ratio)} the reference.",
            0,
        )
    small = finished[0]
    large = finished[-1]
    small_ratio = small.sheet / small.reference
    large_ratio = large.sheet / large.reference
    if large.sheet < 0.003:
        return (
            f"Same growth. The runs are short. At n={large.n} your sheet takes {_times(large_ratio)} the reference.",
            0,
        )
    if large_ratio >= 3 and large_ratio >= small_ratio * 2:
        return ("Your sheet grows faster than the reference.", 1)
    if small_ratio >= large_ratio * 2 and small_ratio >= 1:
        return (
            f"Your sheet grows more slowly than the reference. "
            f"At n={large.n} it takes {_times(large_ratio)} the reference.",
            0,
        )
    if large_ratio <= 0.5:
        return (
            f"Your sheet is faster. At n={large.n} it takes {_times(large_ratio)} the reference.",
            0,
        )
    return (
        f"Same growth. At n={large.n} your sheet takes {_times(large_ratio)} the reference.",
        0,
    )


def loaded_names(source: str) -> list[str]:
    tree = ast.parse(source)
    kata_vars: set[str] = set()
    names: list[str] = []
    for node in tree.body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        if isinstance(node.value, ast.Call) and _is_load(node.value):
            target = node.targets[0]
            if isinstance(target, ast.Name):
                kata_vars.add(target.id)
            continue
        if not isinstance(node.value, ast.Attribute):
            continue
        owner = node.value.value
        if isinstance(owner, ast.Call) and _is_load(owner):
            names.append(node.value.attr)
        elif isinstance(owner, ast.Name) and owner.id in kata_vars:
            names.append(node.value.attr)
    return names


def js_names(source: str) -> list[str]:
    found: list[str] = []
    for match in _JS_NAMES.finditer(source):
        for part in match.group(1).split(","):
            name = part.strip()
            if name:
                found.append(name)
    return found


def _race_py(kata: Kata, name: str, cases: list[dict], *, min_seconds: float, max_seconds: float) -> int:
    solution = _load_module(kata.path / "solution.py")
    reference = _load_module(kata.path / "reference.py")
    sheet = getattr(solution, name, None)
    original = getattr(reference, name, None)
    if not callable(sheet):
        print(f"Your sheet has no {name}.")
        return 1
    probed = _probe(sheet, original, cases[0], max_seconds=max_seconds)
    if probed != 0:
        return probed
    try:
        samples = [
            _sample(sheet, original, case, min_seconds=min_seconds, max_seconds=max_seconds) for case in cases
        ]
    except _CallFailed as fail:
        print(f"The race stopped: {fail}")
        return 1
    return _report(samples, cap_seconds=max_seconds)


def _race_js(kata: Kata, name: str, cases: list[dict], *, min_seconds: float, max_seconds: float) -> int:
    export = _camel(name)
    source = (kata.path / "test_kata.js").read_text(encoding="utf-8")
    if export not in js_names(source):
        print(f"The JavaScript tests do not load {export}.")
        return 2
    spec = {
        "kataDir": str(kata.path),
        "exportName": export,
        "cases": cases,
        "minMs": min_seconds * 1000,
        "maxMs": max_seconds * 1000,
    }
    try:
        completed = subprocess.run(
            ["node", str(ROOT / "dojo" / "race.js")],
            input=json.dumps(spec),
            text=True,
            capture_output=True,
            timeout=max(20, max_seconds * (len(cases) + 2)),
            cwd=ROOT,
            check=False,
        )
    except subprocess.TimeoutExpired:
        print("The race did not finish. One run stayed past the cap.")
        return 1
    except FileNotFoundError:
        print("Node 20 or newer is required for --lang js.")
        return 1
    if completed.returncode != 0:
        print(completed.stderr.strip() or "The JavaScript race failed.")
        return 1
    payload = json.loads(completed.stdout)
    if payload.get("error"):
        print(payload["error"])
        return int(payload.get("code", 1))
    samples = [
        Sample(int(row["n"]), _seconds(row.get("sheetMs")), _seconds(row.get("referenceMs")))
        for row in payload["rows"]
    ]
    return _report(samples, cap_seconds=max_seconds)


def _probe(sheet, reference, case: dict, *, max_seconds: float) -> int:
    args = case["args"]
    n = case["n"]
    try:
        sheet_error, sheet_result = _invoke(sheet, args, max_seconds)
        ref_error, ref_result = _invoke(reference, args, max_seconds)
    except _TimedOut:
        print(f"A run did not finish within {max_seconds:.1f}s at n={n}.")
        return 1
    if sheet_error is not None and ref_error is not None:
        print("This input is not valid for a race, so this kata has no scale yet.")
        return 2
    if sheet_error is not None:
        print(f"Your sheet raised {type(sheet_error).__name__}: {sheet_error} at n={n}.")
        return 1
    if ref_error is not None:
        print(f"The reference raised {type(ref_error).__name__}: {ref_error}. This kata has no scale yet.")
        return 2
    if not _same(sheet_result, ref_result):
        print(f"The results differ at n={n}, so the times would not be fair.")
        print(f"Your sheet: {_brief(sheet_result)}")
        print(f"Reference: {_brief(ref_result)}")
        return 1
    return 0


def _sample(sheet, reference, case: dict, *, min_seconds: float, max_seconds: float) -> Sample:
    args = case["args"]
    return Sample(
        int(case["n"]),
        _time_call(sheet, args, min_seconds=min_seconds, max_seconds=max_seconds),
        _time_call(reference, args, min_seconds=min_seconds, max_seconds=max_seconds),
    )


def _report(samples: list[Sample], *, cap_seconds: float) -> int:
    for sample in samples:
        ratio = "—"
        if sample.sheet is not None and sample.reference not in (None, 0):
            ratio = _times(sample.sheet / sample.reference)
        print(
            f"n={sample.n:<6} you {_cell(sample.sheet):>10}   "
            f"reference {_cell(sample.reference):>10}   {ratio}"
        )
    sentence, code = judge(samples, cap_seconds=cap_seconds)
    print(sentence)
    return code


def _time_call(fn, args, *, min_seconds: float, max_seconds: float) -> float | None:
    started = time.perf_counter()
    laps = 0
    try:
        while True:
            error, _result = _invoke(fn, args, max_seconds)
            if error is not None:
                raise _CallFailed(error)
            laps += 1
            elapsed = time.perf_counter() - started
            if elapsed >= min_seconds or elapsed >= max_seconds:
                return elapsed / laps
    except _TimedOut:
        return None


def _invoke(fn, args, max_seconds: float):
    previous = signal.signal(signal.SIGALRM, _alarm)
    signal.setitimer(signal.ITIMER_REAL, max_seconds)
    try:
        return None, fn(*_copy(args))
    except _TimedOut:
        raise
    except Exception as exc:
        return exc, None
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def _alarm(_signum, _frame):
    raise _TimedOut


class _TimedOut(Exception):
    pass


class _CallFailed(Exception):
    def __init__(self, exc: Exception):
        super().__init__(f"{type(exc).__name__}: {exc}")


def _target(kata: Kata, sizes: tuple[int, ...]) -> tuple[str, list[dict]] | None:
    source = (kata.path / "test_kata.py").read_text(encoding="utf-8")
    names = [name for name in loaded_names(source) if not name.startswith("_")]
    if not names:
        return None
    reference = _load_module(kata.path / "reference.py")
    for name in names:
        fn = getattr(reference, name, None)
        if not inspect.isfunction(fn) or fn.__name__ in SKIP:
            continue
        cases = _cases(fn.__name__, _positional(fn), sizes)
        if cases is not None:
            return fn.__name__, cases
    return None


def _cases(name: str, params: list[inspect.Parameter], sizes: tuple[int, ...]) -> list[dict] | None:
    kinds = tuple(_kind(_annotation(param)) for param in params)
    if not kinds or "other" in kinds:
        return None
    cases = []
    for size in sizes:
        args = _args(name, kinds, size, random.Random(size + 17))
        if args is None:
            return None
        cases.append({"n": size, "args": args})
    return cases


def _args(name: str, kinds: tuple[str, ...], n: int, rng: random.Random):
    if kinds == ("ints",):
        return [_ints(n, rng)]
    if kinds == ("str",):
        return [_text(n, rng)]
    if kinds == ("strs",):
        return [_words(n, rng)]
    if kinds == ("pairs",):
        return [_intervals(n, rng)]
    if kinds == ("ints", "int"):
        return _ints_and_int(name, n, rng)
    if kinds == ("ints", "ints"):
        values = _ints(n, rng)
        sample = values[:: max(1, n // 8)] or values[:1]
        return [values, sample]
    if kinds == ("str", "str"):
        return [_text(n, rng), _text(max(4, n // 8), rng)]
    if kinds == ("strs", "int"):
        return [_words(n, rng), 2]
    if kinds == ("int", "ints"):
        return [n, [1, 3, 4]]
    return None


def _ints_and_int(name: str, n: int, rng: random.Random):
    if name == "pair_sum":
        return [list(range(n)), n - 1 if n > 1 else 0]
    if name == "plain_search":
        return [list(range(n)), n // 2]
    if name == "rotated_search":
        shift = max(1, n // 3)
        values = list(range(shift, n)) + list(range(shift))
        return [values, values[n // 2]]
    if name == "ferry_load":
        return [[rng.randint(1, 20) for _ in range(n)], 3 if n >= 3 else 1]
    return [_ints(n, rng), max(1, n // 5)]


def _ints(n: int, rng: random.Random) -> list[int]:
    return [rng.randint(0, 40) for _ in range(max(1, n))]


def _text(n: int, rng: random.Random) -> str:
    alphabet = "abc[]()"
    return "".join(rng.choice(alphabet) for _ in range(n))


def _words(n: int, rng: random.Random) -> list[str]:
    return ["".join(rng.choice("ab") for _ in range(3)) for _ in range(max(1, n))]


def _intervals(n: int, rng: random.Random) -> list[list[int]]:
    blocks = []
    for _ in range(max(1, n)):
        start = rng.randint(0, max(1, n))
        blocks.append([start, start + rng.randint(0, 5)])
    return blocks


def _positional(fn) -> list[inspect.Parameter]:
    chosen = []
    for param in inspect.signature(fn).parameters.values():
        if param.kind in (param.POSITIONAL_ONLY, param.POSITIONAL_OR_KEYWORD):
            chosen.append(param)
    return chosen


def _annotation(param: inspect.Parameter) -> str:
    value = param.annotation
    if value is inspect.Parameter.empty:
        return ""
    if isinstance(value, str):
        return value.replace(" ", "")
    if value is str:
        return "str"
    if value is int:
        return "int"
    return str(value).replace(" ", "")


def _kind(text: str) -> str:
    if text in {"str", "builtins.str"}:
        return "str"
    if text in {"int", "builtins.int"}:
        return "int"
    if text.startswith("list[int]"):
        return "ints"
    if text.startswith("list[str]"):
        return "strs"
    if text.startswith("list[tuple[int,int]]"):
        return "pairs"
    return "other"


def _copy(value):
    if isinstance(value, list):
        return [_copy(item) for item in value]
    return value


def _camel(name: str) -> str:
    parts = name.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


def _seconds(value) -> float | None:
    if value is None:
        return None
    return float(value) / 1000


def _cell(seconds: float | None) -> str:
    if seconds is None:
        return "cap"
    return _format_ms(seconds)


def _format_ms(seconds: float) -> str:
    ms = seconds * 1000
    if ms >= 100:
        return f"{ms:.0f} ms"
    if ms >= 10:
        return f"{ms:.1f} ms"
    return f"{ms:.2f} ms"


def _times(ratio: float) -> str:
    return f"{ratio:.1f}×"


def _is_load(node: ast.Call) -> bool:
    return isinstance(node.func, ast.Name) and node.func.id == "load_kata"
