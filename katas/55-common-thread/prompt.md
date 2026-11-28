# Common thread

Two labels share a thread when the letters of one appear inside the other in the same order. The letters may have other letters between them. Return the length of the longest shared thread.

## Contract

```python
def common_thread(left: str, right: str) -> int:
```

```javascript
export function commonThread(left, right) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

An empty label shares nothing. Matching is case sensitive.

## Examples

`common_thread("ace", "abcde")` is `3`. The thread is `a`, `c`, `e`.

`common_thread("axbycz", "abc")` is `3`.

`common_thread("abc", "def")` is `0`.

`common_thread("abc", "abc")` is `3`.

`common_thread("", "abc")` is `0`.

`common_thread("A", "a")` is `0`.

## Constraints

- Each label is at most a few hundred characters.
- Fill a table. A recursive walk without memory will not finish on the long cases.

## In the interview

Ask whether the shared letters have to sit together. This prompt allows letters between them. Sitting together would be a different table.

```bash
uv run dojo test 55
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
