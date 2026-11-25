# Plain search

A list of distinct integers is sorted ascending. Find the index of a target.

## Contract

```python
def plain_search(values: list[int], target: int) -> int:
```

```javascript
export function plainSearch(values, target) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

Return the index, or `-1` when the target is absent.

An empty list returns `-1`.

## Examples

```python
plain_search([1, 3, 5, 7, 9], 7) == 3
plain_search([1, 3, 5, 7, 9], 2) == -1
plain_search([], 1) == -1
plain_search([4], 4) == 0
```

## Constraints

- `0 <= len(values) <= 100_000`
- Aim for O(log n) time and O(1) extra memory.
- A linear scan is the baseline. Name it, then halve the window.

## In the interview

This is the search kata 05 starts from, before the rotation. Keep the window inclusive, and stop when it is empty. Check the midpoint before you discard a half.

```bash
uv run dojo test 22
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
