"""Load a kata worksheet or its reference solution."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from types import ModuleType


def use_reference() -> bool:
    return os.environ.get("DOJO_REFERENCE") == "1"


def load_kata(kata_dir: Path) -> ModuleType:
    filename = "reference.py" if use_reference() else "solution.py"
    path = kata_dir / filename
    module_name = f"dojo_kata_{kata_dir.name}_{path.stem}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
