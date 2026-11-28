# Walkthrough: Common lead

Open this when you have a solution, or when you want the lesson.

## 1. The problem and the gotchas

What they asked, and the mistakes that lose the interview.

### What they are asking

The deepest node that has both names in its subtree. A node counts as being in its own subtree. If either name is absent, there is no answer.

### Gotchas

- Returning as soon as one name is found, without letting the other subtree answer. The early `return node` is correct only because the other name, if it is below this node, was already found in `left` or `right`. Check the children first.
- Forgetting the missing-name case. The classic walk assumes both nodes exist.
- Comparing names that are not unique. This prompt guarantees unique names.
- Treating the root as a special case. The same rule covers it.

## 2. The solutions

The slow version, the better idea, one example, and the cost.

### Slow version

Find the path from the root to `a` and the path to `b`. Walk those paths while they share a prefix. The last shared node is the answer. That is clear, and it needs parent links or two stored paths. One post-order walk does the same job.

### Insight

From a node, look at the left subtree and the right subtree.

- Both sides report a find: this node is the split, so it is the lowest common lead.
- This node is `a` or `b`: return it upward. An ancestor will either be the split, or this node already covers the other name in its subtree.
- Only one side reports a find: pass that find upward.
- Neither side reports a find: pass nothing.

That rule returns a node even when the other name does not exist. The walk found `d` and never found `z`, but it still returns `d`. Record whether each name was seen. If either flag is false, discard the node and return `None`.

When `a` and `b` are the same name, set both flags on that one visit.

### Walk `d` and `e` on the sample tree

- `d` returns itself.
- `e` returns itself.
- `b` sees a find on both sides, so `b` is the answer.
- Higher nodes see a find on only one side and pass `b` up.

### Cost

- Time: O(n). Every node is visited once.
- Memory: O(h) for the call stack. A skewed tree makes that O(n).

## 3. The code

Write this version on the sheet.

### Best solution

```python
def common_lead(root: Node | None, a: str, b: str) -> str | None:
    found_a = False
    found_b = False

    def walk(node: Node | None) -> Node | None:
        nonlocal found_a, found_b
        if node is None:
            return None
        left = walk(node.left)
        right = walk(node.right)
        if node.value == a:
            found_a = True
        if node.value == b:
            found_b = True
        if node.value == a or node.value == b:
            return node
        if left is not None and right is not None:
            return node
        return left if left is not None else right

    answer = walk(root)
    if answer is None or not found_a or not found_b:
        return None
    return answer.value
```

This is the same code as `reference.py`.

## Follow-ups

- Both nodes are guaranteed to exist. You can drop the flags.
- Parent pointers exist. Walk one node to the root, store the ancestors, then walk the other node until you hit that set.
- The tree is a binary search tree. You can descend once: if both names are smaller, go left; if both are larger, go right; otherwise this node is the split. That costs O(h).

## Close the interview

"One post-order walk. A node is the answer when the two names fall in different child subtrees, or when this node is one name and the other name is in its subtree. I also record that both names exist, because a missing name must return nothing."

## Write the sheet

The tests already say what the function must do. The sheet should read as the sentence you say. The craft lesson is [Write the sheet](../../lessons/write-the-sheet.md). It follows [Mithril's tutor](https://github.com/jackreichert/mithril/blob/main/skills/tutor.md) and the [readable-code theme](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/03-Readable-Code.md).
