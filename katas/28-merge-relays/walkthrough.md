# Walkthrough: Merge relays

Open this when you have a solution, or when you want the lesson.

## What they are asking

Rewire two sorted chains into one sorted chain, using the same nodes.

## Slow version

Copy every value into a list, sort it, and build a new chain. That ignores the sort you were given, and it allocates a node per value.

## Insight

Walk both heads. Link the smaller one, or the left one when the values are equal, and advance that chain. A dummy head gives the tail a node to hang from before the real head exists. Attach whichever chain remains.

## Walk 1, 3, 5 and 2, 2, 4

Compare 1 with 2 and take 1. Compare 3 with 2 and take 2. Compare 3 with the next 2 and take that 2. Compare 3 with 4 and take 3. Compare 5 with 4 and take 4. The right chain is empty, so attach 5.

The result is 1, 2, 2, 3, 4, 5.

On a tie, the left value is less than or equal to the right value, so the left node is linked first.

## Solution

```python
from __future__ import annotations


class Relay:
    def __init__(self, value: int, nxt: Relay | None = None):
        self.value = value
        self.next = nxt


def merge_relays(left: Relay | None, right: Relay | None) -> Relay | None:
    dummy = Relay(0)
    tail = dummy
    while left is not None and right is not None:
        if left.value <= right.value:
            tail.next = left
            left = left.next
        else:
            tail.next = right
            right = right.next
        tail = tail.next
    tail.next = left if left is not None else right
    return dummy.next
```

This is the same code as `reference.py`.

## Cost

- Time: O(n + m), one pass over both chains.
- Memory: O(1). The dummy head is one extra node and it is not returned.

## Pitfalls

- Allocating a new node for each value. The prompt wants the input nodes rewired.
- Forgetting the remainder. One chain usually ends first. Attach the other head.
- Taking the right node when the values are equal. This prompt takes the left node.
- Returning the dummy. Return `dummy.next`.

## Follow-ups

- Merge k sorted chains. Keep a heap of the current heads.
- The nodes are doubly linked. You also rewire `prev`.
- The chains may be empty. Both `None` returns `None`, and one `None` returns the other head.

## Close the interview

"I keep a tail. Each step I link the smaller head, and on a tie I take the left node. Then I attach the chain that still has nodes. The dummy head never leaves the function."
