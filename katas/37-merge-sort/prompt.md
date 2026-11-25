# Merge sort

Split the list in half until each piece has one value. Merge those pieces back together in order.

## Contract

```python
def merge_sort(values: list[int]) -> list[int]:
```

Return a new list in ascending order. Do not change `values`.

Write the algorithm in this file. The tests read `solution.py` and reject a call to `sorted`, `list.sort`, or `heapq`.

## Examples

```python
merge_sort([5, 1, 4, 2, 3]) == [1, 2, 3, 4, 5]
merge_sort([2, 2, 1]) == [1, 2, 2]
```

## Constraints

- `0 <= len(values) <= 100_000`
- Aim for O(n log n) time on every input.

## In the interview

The merge step decides stability. Take the left value when the two heads are equal. Say the extra memory out loud. This version spends linear extra memory.

```bash
uv run dojo test 37
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
