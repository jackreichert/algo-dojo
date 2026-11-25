"""The catalog is complete, stubs stay blank, and references import."""

from __future__ import annotations

import os

from dojo.catalog import REQUIRED, discover
from dojo.loader import load_kata
from dojo.practice import split_hints


def test_catalog_has_the_starter_set():
    katas = discover()
    assert [kata.id for kata in katas] == [f"{i:02d}" for i in range(1, 34)]
    folders = [kata.path.name for kata in katas]
    assert folders == [kata.key for kata in katas]


def test_each_kata_has_its_files_and_a_blank_stub():
    for kata in discover():
        for name in REQUIRED:
            assert (kata.path / name).is_file(), f"{kata.key} missing {name}"
        stub = (kata.path / "stub.py").read_text(encoding="utf-8")
        reference = (kata.path / "reference.py").read_text(encoding="utf-8")
        hints = (kata.path / "hints.md").read_text(encoding="utf-8")
        walk = (kata.path / "walkthrough.md").read_text(encoding="utf-8")
        assert "raise NotImplementedError" in stub
        assert "raise NotImplementedError" not in reference
        assert "```" not in hints
        assert len(split_hints(hints)) == 3
        assert kata.title in (kata.path / "prompt.md").read_text(encoding="utf-8")
        assert "Walkthrough" in walk[:40]
        assert "## Follow-ups" in walk


def test_reference_modules_import():
    previous = os.environ.get("DOJO_REFERENCE")
    os.environ["DOJO_REFERENCE"] = "1"
    try:
        for kata in discover():
            load_kata(kata.path)
    finally:
        if previous is None:
            os.environ.pop("DOJO_REFERENCE", None)
        else:
            os.environ["DOJO_REFERENCE"] = previous
