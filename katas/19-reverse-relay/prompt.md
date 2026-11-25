# Reverse relay

A relay is a singly linked list. Reverse it in place. The old tail becomes the head. Every hop points the other way.

## Contract

The node class is given. Write the function.

```python
class Relay:
    def __init__(self, value: int, nxt: Relay | None = None):
        self.value = value
        self.next = nxt

def reverse_relay(head: Relay | None) -> Relay | None:
```

Return the new head. An empty list stays empty. A single hop stays that hop.

Do not allocate a new node. Rewire `next`.

## Examples

```text
1 -> 2 -> 3 -> None     becomes     3 -> 2 -> 1 -> None
None                    stays       None
1 -> None               stays       1 -> None
```

## Constraints

- The list can be long. Do not use a stack of nodes if you can reverse with a handful of pointers.
- Aim for O(n) time and O(1) extra memory.
- The list has no cycle.

## In the interview

You need the next hop before you overwrite `next`. Three names are enough: previous, current, and next.

```bash
uv run dojo test 19
```

`walkthrough.md` is the lesson. Open it when you have a solution, or when you want to be taught the pattern.
