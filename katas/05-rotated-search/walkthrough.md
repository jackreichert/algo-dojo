# Walkthrough: Rotated search

Open this when you have a solution, or when you want the lesson.

## What they are asking

Binary search on a sorted list of distinct numbers that may have been rotated. Return the index, or `-1`.

## Slow version

A linear scan is correct and costs O(n). Say that, then use the sorted structure.

## Insight

Take the midpoint. One of the two halves is still sorted.

- If `versions[lo] <= versions[mid]`, the left half is sorted.
- Otherwise the right half is sorted.

Ask whether the target lies inside the sorted half.

- Left half sorted, and `versions[lo] <= target < versions[mid]`: search left.
- Left half sorted, and the target is outside that range: search right.
- Right half sorted, and `versions[mid] < target <= versions[hi]`: search right.
- Right half sorted, and the target is outside that range: search left.

The comparison is strict on the mid side because you already returned when `versions[mid] == target`.

A rotation of zero places is the ordinary case. The left half stays sorted the whole time, and the same code is ordinary binary search.

## Walk `[4, 5, 6, 7, 0, 1, 2]`, target `0`

- Mid is `7`. The left half `[4, 5, 6, 7]` is sorted. `0` is not in it. Search right: `[0, 1, 2]`.
- Mid of that slice is `1`. The left side `[0, 1]` is sorted. `0` is in it. Search left.
- Mid is `0`. Return that index.

## Solution

```python
def rotated_search(versions: list[int], target: int) -> int:
    lo = 0
    hi = len(versions) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if versions[mid] == target:
            return mid
        if versions[lo] <= versions[mid]:
            if versions[lo] <= target < versions[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        elif versions[mid] < target <= versions[hi]:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
```

This is the same code as `reference.py`.

## Cost

- Time: O(log n). The window halves each step.
- Memory: O(1).

## Pitfalls

- Assuming the pivot is known. You do not need to find it first. Finding it first is also fine, and it is a second binary search.
- Using `versions[lo] < versions[mid]` and dropping the equal case. With distinct values, `lo == mid` happens on a two-element window. `<=` treats that single-element left side as sorted.
- Forgetting a list that was not rotated.
- Allowing duplicates without changing the search. If both ends equal the mid, you cannot tell which half is sorted. You skip one duplicate and the search becomes O(n) in the worst case.

## Follow-ups

- Find the minimum, which is the rotation pivot. Same shape: if the mid is greater than the right end, the pivot is to the right. Otherwise it is at mid or to the left.
- Duplicates allowed. Fall back toward a linear step when `versions[lo] == versions[mid] == versions[hi]`.
- Search a sorted 2-D matrix. Decide the row, then binary-search the row. Or treat the matrix as one virtual sorted array.

## Close the interview

"Each step, one half is still sorted. I test which half, then I test whether the target sits inside that sorted range. If it does, I discard the other half. Distinct values keep the choice unambiguous, so this stays logarithmic."
