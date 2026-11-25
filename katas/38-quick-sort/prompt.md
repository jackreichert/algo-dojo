# Quick sort

Pick a pivot, partition the other values into those smaller than the pivot and those larger, then sort the two sides.

## Contract

```python
def quick_sort(values: list[int]) -> list[int]:
```

```javascript
export function quickSort(values) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

The JavaScript tests read `solution.js` and reject a call to `.sort` or `.toSorted`.

Return a new list in ascending order. Do not change `values`.

Write the algorithm in this file. The tests read `solution.py` and reject a call to `sorted`, `list.sort`, or `heapq`.

## Examples

```python
quick_sort([5, 1, 4, 2, 3]) == [1, 2, 3, 4, 5]
quick_sort([3, 3, 1]) == [1, 3, 3]
```

## Constraints

- `0 <= len(values) <= 100_000` on typical inputs.
- This version pivots on the last value. A sorted input is the worst case.

## In the interview

Name the worst case. Last-value pivot on a sorted list is O(n^2) and the recursion is O(n) deep. A random pivot or a median of three is the usual repair. This sort is not stable.

```bash
uv run dojo test 38
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
