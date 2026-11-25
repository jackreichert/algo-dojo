# Pair sum

A handoff window is a target number of minutes. You have a list of shift lengths. Find two different shifts that add up to that window.

## Contract

```python
def pair_sum(values: list[int], target: int) -> list[int] | None:
```

```javascript
export function pairSum(values, target) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

Return the indexes of two different items that add up to `target`.

If several pairs work, return the pair you can confirm first while scanning from left to right. That pair has the smaller right index. Keep the earlier left index when you still have a choice.

Return `None` when no pair exists.

## Examples

```python
pair_sum([2, 7, 11, 15], 9) == [0, 1]
pair_sum([3, 2, 4], 6) == [1, 2]
pair_sum([3, 3], 6) == [0, 1]
pair_sum([1, 2, 3], 7) is None
```

## Constraints

- `0 <= len(values) <= 100_000`
- Values may be negative or zero.
- Use each index at most once.
- Aim for one pass and O(n) extra memory.

## In the interview

Ask whether values are unique, whether more than one pair can work, and what to return when none does. This prompt already answers those. Say the cost of your approach before you code.

```bash
uv run dojo test 01
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
