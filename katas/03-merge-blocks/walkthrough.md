# Walkthrough: Merge blocks

Open this when you have a solution, or when you want the lesson.

## What they are asking

Collapse inclusive ranges that overlap or touch. Return the collapsed ranges in start order.

## Slow version

Compare every block with every other block and union the overlaps. Overlap checks are easy to get wrong once a union creates a new overlap you have not visited. Sort first. The problem becomes one sweep.

## Insight

After you sort by start time, a block can only extend the previous merged block, or start a new one.

It extends the previous block when `start <= previous_end`. Touching counts, because the ranges are inclusive: `(1, 4)` and `(4, 5)` become `(1, 5)`.

It starts a new block when `start > previous_end`.

A nested block does not move the start. It only grows the end when its end is later: `end = max(previous_end, end)`.

## Walk `[(1, 3), (2, 6), (8, 10), (15, 18)]`

The list is already sorted.

- Take `(1, 3)`.
- `(2, 6)` overlaps it. The merged end becomes 6.
- `(8, 10)` starts after 6. Keep it as a new block.
- `(15, 18)` starts after 10. Keep it.

Result: `[(1, 6), (8, 10), (15, 18)]`.

## Solution

```python
def merge_blocks(blocks: list[tuple[int, int]]) -> list[tuple[int, int]]:
    for start, end in blocks:
        if end < start:
            raise ValueError("end before start")
    ordered = sorted(blocks)
    merged: list[tuple[int, int]] = []
    for start, end in ordered:
        if not merged or start > merged[-1][1]:
            merged.append((start, end))
        else:
            prev_start, prev_end = merged[-1]
            merged[-1] = (prev_start, max(prev_end, end))
    return merged
```

This is the same code as `reference.py`.

## Cost

- Time: O(n log n) for the sort, then O(n) for the sweep.
- Memory: O(n) for the output. The sort may also use O(n).

## Pitfalls

- Forgetting to sort.
- Using `start >= previous_end` as the "new block" test. That splits ranges that only touch.
- Replacing the previous end instead of taking the max. A short block inside a long one would shrink coverage.
- Half-open ranges. Some interviewers define `[start, end)`. Touching then does **not** merge. Ask before you code. This kata uses inclusive ends.

## Follow-ups

- How many blocks overlap a query time? Sort, merge, then binary-search the merged list. Or sweep with a counter if you need a different question.
- Insert a new block into an already merged list. Binary-search the neighbors and merge only that local run.
- Minimum rooms for meetings. That is kata 12. Do not merge. Count the maximum number of blocks open at once.

## Close the interview

"I sort by start. I then sweep once. A block that starts at or before the current end extends that end. Anything later starts a new block. Touching ends merge because these ranges are inclusive."
