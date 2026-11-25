# Counting sort

Count how many times each integer appears, then write the values back from the smallest integer to the largest.

## Contract

```python
def counting_sort(values: list[int]) -> list[int]:
```

```javascript
export function countingSort(values) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

The JavaScript tests read `solution.js` and reject a call to `.sort` or `.toSorted`.

Return a new list in ascending order. Do not change `values`.

Write the algorithm in this file. The tests read `solution.py` and reject a call to `sorted`, `list.sort`, or `heapq`.

## Examples

```python
counting_sort([4, 1, 3, 1, 2]) == [1, 1, 2, 3, 4]
counting_sort([-1, 2, -1]) == [-1, -1, 2]
```

## Constraints

- `0 <= len(values) <= 100_000`
- Let `span` be `max(values) - min(values) + 1`. Aim for O(n + span). This is the right sort when the span is small.

## In the interview

Shift every value by the minimum so the counts start at index 0. Negatives are allowed. If the span is millions and n is small, say that a comparison sort is the better choice.

```bash
uv run dojo test 40
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
