from pathlib import Path

from dojo.loader import load_kata

longest_unique_span = load_kata(Path(__file__).parent).longest_unique_span


def test_examples():
    assert longest_unique_span("abcabcbb") == 3
    assert longest_unique_span("bbbb") == 1
    assert longest_unique_span("pwwkew") == 3
    assert longest_unique_span("") == 0
    assert longest_unique_span("abba") == 2


def test_edges():
    assert longest_unique_span("a") == 1
    assert longest_unique_span("abcdef") == 6
    assert longest_unique_span("dvdf") == 3
    assert longest_unique_span("a b a") == 3
    assert longest_unique_span("Aa") == 2


def test_repeat_behind_the_window_does_not_shrink_it():
    # The first "a" is already outside the window when the third "a" arrives.
    assert longest_unique_span("abca") == 3
    assert longest_unique_span("tmmzuxt") == 5
