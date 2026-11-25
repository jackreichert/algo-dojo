# Merge blocks

On-call coverage is a list of inclusive time blocks. Overlapping blocks are the same stretch of coverage. Touching blocks are too: a block that ends at time `t` and a block that starts at `t` are one block.

Merge them.

## Contract

```python
def merge_blocks(blocks: list[tuple[int, int]]) -> list[tuple[int, int]]:
```

```javascript
export function mergeBlocks(blocks) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

Each block is `(start, end)` with `end >= start`. The input may be unsorted.

Return the merged blocks sorted by start time.

Raise `ValueError` when any block has `end < start`.

An empty list returns an empty list.

## Examples

```python
merge_blocks([(1, 3), (2, 6), (8, 10), (15, 18)]) == [(1, 6), (8, 10), (15, 18)]
merge_blocks([(1, 4), (4, 5)]) == [(1, 5)]
merge_blocks([(1, 4), (0, 4)]) == [(0, 4)]
merge_blocks([]) == []
```

## Constraints

- `0 <= len(blocks) <= 10_000`
- Starts and ends are integers. They may be negative.
- Aim for O(n log n) time, dominated by the sort.

## In the interview

Ask whether the ranges are inclusive, whether touching endpoints merge, and whether the input is sorted. This prompt answers those. Sort first, then make one sweep.

```bash
uv run dojo test 03
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
