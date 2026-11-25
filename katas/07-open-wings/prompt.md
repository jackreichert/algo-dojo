# Open wings

A floor plan is a grid. `.` is open floor. `#` is a wall. Two open cells are in the same wing when you can walk between them by steps up, down, left, and right. Diagonal steps do not connect a wing.

Count the wings.

## Contract

```python
def count_open_wings(plan: list[str]) -> int:
```

```javascript
export function countOpenWings(plan) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

Each string is one row. Every row has the same length.

Raise `ValueError` when the rows differ in length, or when a cell is neither `.` nor `#`.

An empty plan has 0 wings. A plan of walls has 0 wings.

Do not require the caller to keep using the same list after the call. You may read it without modifying it.

## Examples

```python
count_open_wings([".##", ".#.", "##."]) == 2
count_open_wings([".#", "#."]) == 2
count_open_wings(["..."]) == 1
count_open_wings(["###"]) == 0
count_open_wings([]) == 0
```

## Constraints

- `0 <= rows, cols <= 500`
- Aim for O(rows * cols) time. Visit each cell once.

## In the interview

Ask whether diagonal cells connect. This prompt says no. This is a graph. Each open cell is a node, and each step is an edge. Count the connected components.

```bash
uv run dojo test 07
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
