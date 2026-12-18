"""Load a kata worksheet, its reference, or both for a submit check."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from types import ModuleType

from dojo.compare import pair_modules


def use_reference() -> bool:
    return os.environ.get("DOJO_REFERENCE") == "1"


def use_submit() -> bool:
    return os.environ.get("DOJO_SUBMIT") == "1"


def load_kata(kata_dir: Path) -> ModuleType:
    if use_reference():
        return _load_module(kata_dir / "reference.py")
    solution = _load_module(kata_dir / "solution.py")
    if not use_submit():
        return solution
    reference = _load_module(kata_dir / "reference.py")
    return pair_modules(solution, reference)


def _load_module(path: Path) -> ModuleType:
    module_name = f"dojo_kata_{path.parent.name}_{path.stem}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
