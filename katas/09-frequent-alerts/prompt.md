# Frequent alerts

An alert log is a list of names. Return the `k` names that appear most often.

## Contract

```python
def frequent_alerts(alerts: list[str], k: int) -> list[str]:
```

```javascript
export function frequentAlerts(alerts, k) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

Order the result by count descending. When two names have the same count, the lexicographically smaller name comes first.

If `k` is larger than the number of distinct names, return every name in that order.

`k == 0` returns an empty list, including when the log is empty.

Raise `ValueError` when `k < 0`.

Names are case-sensitive.

## Examples

```python
frequent_alerts(["a", "b", "a", "c", "b", "a"], 2) == ["a", "b"]
frequent_alerts(["b", "a"], 2) == ["a", "b"]
frequent_alerts(["a", "a", "b", "b", "c"], 1) == ["a"]
frequent_alerts(["a"], 0) == []
frequent_alerts([], 3) == []
```

## Constraints

- `0 <= len(alerts) <= 100_000`
- `k` fits in a normal integer.
- A full sort of the distinct names is acceptable. Also know the heap version: count first, then keep a heap of size `k`.

## In the interview

Ask how ties break, and what `k == 0` means. This prompt answers both. Count with a map before you rank. Ranking the raw log without counting will treat every row as a separate item.

```bash
uv run dojo test 09
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
