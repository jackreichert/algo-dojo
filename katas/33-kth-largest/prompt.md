# Kth largest

Rank a list and return the value in kth place, counting from the largest.

## Contract

```python
def kth_largest(values: list[int], k: int) -> int:
```

```javascript
export function kthLargest(values, k) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

`k` is 1-indexed. `k == 1` is the largest value. Duplicates count as separate ranks. `[3, 3]` with `k == 2` is `3`.

Raise `ValueError` when `k` is below 1 or above `len(values)`.

Do not change `values`.

## Examples

```python
kth_largest([3, 2, 1, 5, 6, 4], 2) == 5
kth_largest([3, 2, 1, 5, 6, 4], 1) == 6
kth_largest([3, 2, 1, 5, 6, 4], 6) == 1
kth_largest([3, 3], 2) == 3
```

## Constraints

- `1 <= len(values) <= 100_000` when `k` is valid.
- Aim for O(n log k) time and O(k) extra memory.

## In the interview

Sorting is correct and costs O(n log n). A heap of size k is enough when you only need one rank. Say which value the heap throws away.

```bash
uv run dojo test 33
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
