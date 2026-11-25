# Rollout order

A release has named features and dependency pairs. A pair `(before, after)` means `before` must ship before `after`.

Return one valid shipping order of every feature.

## Contract

```python
def rollout_order(features: list[str], deps: list[tuple[str, str]]) -> list[str] | None:
```

```javascript
export function rolloutOrder(features, deps) {}
```

The JavaScript sheet is `solution.js`. It uses `null` where this prompt says `None`, and it throws `Error` where this prompt says `ValueError`.

If several orders are valid, return the lexicographically smallest one. Compare names as strings.

Return `None` when:

- a dependency names a feature that is not in `features`
- a feature depends on itself
- the dependencies contain a cycle
- `features` contains a duplicate name

A repeated dependency pair is the same rule once. It is not a cycle.

Features with no dependencies still appear in the order.

An empty feature list returns an empty list.

## Examples

```python
rollout_order(["web", "api", "db"], [("db", "api"), ("db", "web")]) == ["db", "api", "web"]
rollout_order(["b", "a"], []) == ["a", "b"]
rollout_order(["a", "b"], [("a", "b"), ("b", "a")]) is None
rollout_order(["a"], [("a", "a")]) is None
rollout_order([], []) == []
```

## Constraints

- `0 <= len(features) <= 10_000`
- `0 <= len(deps) <= 50_000`
- Aim for O((n + e) log n) time. The log factor comes from always releasing the smallest ready name.

## In the interview

Ask what to do on a cycle, and what to do when several features are ready. This prompt says return `None` on a cycle, and break ties by name. A queue of ready nodes is Kahn's algorithm. A heap makes the tie-break stable.

```bash
uv run dojo test 08
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
