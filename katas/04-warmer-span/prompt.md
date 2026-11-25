# Warmer span

A room log gives one temperature per day. For each day, find how many days you wait until a strictly warmer temperature. If no later day is warmer, the wait is 0.

## Contract

```python
def warmer_span(temps: list[int]) -> list[int]:
```

```javascript
export function warmerSpan(temps) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

Return a list of the same length. An equal temperature does not count as warmer.

## Examples

```python
warmer_span([73, 74, 75, 71, 69, 72, 76, 73]) == [1, 1, 4, 2, 1, 1, 0, 0]
warmer_span([30, 40, 50, 60]) == [1, 1, 1, 0]
warmer_span([30, 60, 90]) == [1, 1, 0]
warmer_span([]) == []
```

## Constraints

- `0 <= len(temps) <= 100_000`
- Temperatures are integers and may be negative.
- Aim for O(n) time. Each day is pushed and popped at most once.

## In the interview

Ask whether "warmer" means strictly greater. This prompt says yes. A nested scan is a fair first answer. Then replace it with a stack of indexes whose temperatures are still waiting.

```bash
uv run dojo test 04
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
