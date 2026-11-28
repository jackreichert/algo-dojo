# Orderings

List every ordering of a sequence of distinct integers.

## Contract

```python
def orderings(values: list[int]) -> list[list[int]]:
```

```javascript
export function orderings(values) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

Inside one ordering, the values are a rearrangement of `values`.

Build them in this order. At each step, try the unused values from left to right, in the order they appear in `values`. The first ordering is `values` itself. The empty sequence has one ordering, the empty list.

Raise `ValueError` when a value repeats.

Do not change `values`.

## Examples

```python
orderings([1, 2]) == [[1, 2], [2, 1]]
orderings([1]) == [[1]]
orderings([]) == [[]]
```

`[1, 2, 3]` begins `[[1, 2, 3], [1, 3, 2], [2, 1, 3]]` and ends `[[3, 1, 2], [3, 2, 1]]`.

## Constraints

- `0 <= len(values) <= 7`.
- Values are integers.
- There are n! orderings. Writing them down is the bound.

## In the interview

There are n! orderings. You write each one once. The order above is the contract, so say which unused value you try first.

```bash
uv run dojo test 52
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
