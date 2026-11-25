# Products aside

Build a new list where each position holds the product of every input value except the value at that position.

## Contract

```python
def products_aside(values: list[int]) -> list[int]:
```

```javascript
export function productsAside(values) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

Do not use division. Do not change `values`.

An empty list returns an empty list. A single value returns `[1]`, the product of no numbers.

Zeros are ordinary values. Two zeros make every output zero. One zero makes every other output zero, and the zero's own output is the product of the rest.

## Examples

```python
products_aside([1, 2, 3, 4]) == [24, 12, 8, 6]
products_aside([0, 1, 2]) == [2, 0, 0]
products_aside([0, 0, 2]) == [0, 0, 0]
products_aside([]) == []
products_aside([7]) == [1]
```

## Constraints

- `0 <= len(values) <= 100_000`
- Aim for O(n) time. The output may use O(n) memory. Extra working memory should be O(1) besides that output.

## In the interview

The forbidden move is "product of everything, then divide by this value." It breaks on zero, and the prompt bans it anyway. Each output is the product of everything to the left times the product of everything to the right.

```bash
uv run dojo test 23
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
