# First unique

Find the first character that appears once in a string. "First" means the earliest index.

## Contract

```python
def first_unique(text: str) -> str | None:
```

```javascript
export function firstUnique(text) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

Return that character. Return `None` when every character repeats, and when the string is empty.

Characters are case-sensitive. A space is a character.

## Examples

```python
first_unique("abacab") == "c"
first_unique("aabb") is None
first_unique("") is None
first_unique("Aa") == "A"
```

In `"abacab"`, `a` and `b` repeat. `c` appears once, and it is the first such character.

## Constraints

- `0 <= len(text) <= 100_000`
- Aim for one or two passes and O(k) memory, where k is the number of distinct characters.

## In the interview

A count map is the whole model. The second pass has to walk the original string, not the map. Map order is not the same question as earliest index unless you built the map in a way that preserves first-seen uniques. Walking the string again is the clear version.

```bash
uv run dojo test 25
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
