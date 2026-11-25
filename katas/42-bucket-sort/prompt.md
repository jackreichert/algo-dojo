# Bucket sort

Scatter non-negative integers into buckets by size, sort each bucket, and concatenate the buckets.

## Contract

```python
def bucket_sort(values: list[int]) -> list[int]:
```

```javascript
export function bucketSort(values) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

The JavaScript tests read `solution.js` and reject a call to `.sort` or `.toSorted`.

Return a new list in ascending order. Do not change `values`.

Write the algorithm in this file. The tests read `solution.py` and reject a call to `sorted`, `list.sort`, or `heapq`.

## Examples

```python
bucket_sort([8, 1, 4, 9, 2]) == [1, 2, 4, 8, 9]
bucket_sort([0, 0, 3]) == [0, 0, 3]
```

## Constraints

- `0 <= len(values) <= 100_000`
- Every value is `>= 0`. A negative raises `ValueError`.
- Use `len(values)` buckets. Sort a bucket with insertion sort.

## In the interview

The bucket index has to rise with the value, and it has to stay inside the bucket list. Insertion sort keeps equals in the order they entered the bucket.

```bash
uv run dojo test 42
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
