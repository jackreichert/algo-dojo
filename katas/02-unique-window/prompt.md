# Unique window

A deploy log is one string. Find the length of the longest contiguous stretch in which every character appears once.

## Contract

```python
def longest_unique_span(log: str) -> int:
```

```javascript
export function longestUniqueSpan(log) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

Return that length. An empty log has length 0.

Characters are case-sensitive. A space is a character.

## Examples

```python
longest_unique_span("abcabcbb") == 3
longest_unique_span("bbbb") == 1
longest_unique_span("pwwkew") == 3
longest_unique_span("") == 0
longest_unique_span("abba") == 2
```

## Constraints

- `0 <= len(log) <= 100_000`
- Aim for one pass and O(1) extra memory relative to the alphabet, or O(k) where k is the number of distinct characters in the current window.

## In the interview

Ask whether you need the substring or only the length. This prompt wants the length. Ask whether the match is case-sensitive. Say how the window moves before you code.

```bash
uv run dojo test 02
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
