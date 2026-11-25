# Three sum

A log of signed offsets should cancel in groups of three. Find every unique group of three values that sums to zero.

## Contract

```python
def three_sum(values: list[int]) -> list[list[int]]:
```

```javascript
export function threeSum(values) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

Return the unique triplets. Sort each triplet from small to large. Order the triplets the way a sorted scan finds them: sort a copy of `values`, then for each new first value scan the rest from both ends.

Do not change `values`. The same three numbers count once, even when the input repeats them.

## Examples

```python
three_sum([-1, 0, 1, 2, -1, -4]) == [[-1, -1, 2], [-1, 0, 1]]
three_sum([]) == []
three_sum([0, 0, 0]) == [[0, 0, 0]]
three_sum([0, 0, 0, 0]) == [[0, 0, 0]]
three_sum([1, 2, 3]) == []
three_sum([-2, 0, 0, 2, 2]) == [[-2, 0, 2]]
```

## Constraints

- `0 <= len(values) <= 3_000`
- Aim for O(n^2) time after the sort.

## In the interview

Say why a triple loop is the baseline, and what sorting buys you. Duplicates must collapse to one triplet.

```bash
uv run dojo test 26
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
