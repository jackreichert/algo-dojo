# Walkthrough: Search tree

Open this when you have a solution, or when you want the lesson.

## 1. The problem and the gotchas

What they asked, and the mistakes that lose the interview.

### What they are asking

A binary search tree you can insert into, search, and delete from. Inorder lists the values in sorted order, which is how you show the tree is still a search tree.

### Gotchas

- Decrementing the size in the two-child case and again when the successor is removed. One delete removes one value.
- Taking the successor from the left subtree. The next larger value is on the right.
- Deleting the successor before copying its value. The value you needed is gone.
- Treating a second insert of the same value as a new node. The size stays the same.
- Forgetting the missing-value case. Delete of a value that is not there returns the same tree.

## 2. The solutions

The slow version, the better idea, one example, and the cost.

### Slow version

Keep a sorted list and scan for the insert slot. This kata wants a node with a left child and a right child. The tests reject the library sort.

### Insight

Every node in the left subtree is smaller than the node. Every node in the right subtree is larger. Insert and contains follow that rule until they hit the value or an empty child.

Delete has three shapes.

- A leaf unlinks. The parent pointer that led here becomes empty.
- One child unlinks the node and puts that child in its place.
- Two children cannot be unlinked in one pointer write without losing a side. Copy the successor's value onto this node, then delete the successor. The successor is the leftmost node of the right subtree, so it has no left child. The second delete is a leaf or a one-child node.

Drop the size by one only in the leaf and one-child shapes. The two-child shape counts the removal when the successor is deleted. A missing value walks off the tree and changes nothing.

### Walk insert 5, 3, 7, 2, 4, then delete 3

5 is the root. 3 goes left. 7 goes right. 2 goes left of 3. 4 goes right of 3.

```text
      5
     / \
    3   7
   / \
  2   4
```

Inorder reads left, node, right: 2, 3, 4, 5, 7.

Delete 3. It has two children. The successor is 4, the leftmost node under 3's right child. Copy 4 onto the node that held 3, then delete the old 4, which is a leaf.

```text
      5
     / \
    4   7
   /
  2
```

Inorder is 2, 4, 5, 7. The size is 4. `contains(3)` is false.

### Cost

- Time: O(h) for `insert`, `contains`, and `delete`, where `h` is the height. A skinny tree is O(n). `inorder` is O(n). `size` is O(1) if you store the count.
- Memory: O(n) for the nodes.

## 3. The code

Write this version on the sheet.

### Best solution

```python
from __future__ import annotations


class _Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.left: _Node | None = None
        self.right: _Node | None = None


class SearchTree:
    def __init__(self) -> None:
        self._root: _Node | None = None
        self._size = 0

    def insert(self, value: int) -> None:
        if self._root is None:
            self._root = _Node(value)
            self._size = 1
            return
        node = self._root
        while True:
            if value == node.value:
                return
            if value < node.value:
                if node.left is None:
                    node.left = _Node(value)
                    self._size += 1
                    return
                node = node.left
            else:
                if node.right is None:
                    node.right = _Node(value)
                    self._size += 1
                    return
                node = node.right

    def contains(self, value: int) -> bool:
        node = self._root
        while node is not None:
            if value == node.value:
                return True
            node = node.left if value < node.value else node.right
        return False

    def delete(self, value: int) -> None:
        self._root = self._remove(self._root, value)

    def size(self) -> int:
        return self._size

    def inorder(self) -> list[int]:
        values: list[int] = []

        def walk(node: _Node | None) -> None:
            if node is None:
                return
            walk(node.left)
            values.append(node.value)
            walk(node.right)

        walk(self._root)
        return values

    def _remove(self, node: _Node | None, value: int) -> _Node | None:
        if node is None:
            return None
        if value < node.value:
            node.left = self._remove(node.left, value)
            return node
        if value > node.value:
            node.right = self._remove(node.right, value)
            return node
        if node.left is not None and node.right is not None:
            successor = node.right
            while successor.left is not None:
                successor = successor.left
            node.value = successor.value
            node.right = self._remove(node.right, successor.value)
            return node
        self._size -= 1
        if node.left is None:
            return node.right
        return node.left
```

This is the same code as `reference.py`.

## Follow-ups

- Delete the root when it has two children. Which node becomes the root value?
- The tree can become a line. What extra rule keeps the height logarithmic?
- Kata 20 searches a tree it did not build. Where does that walk match `contains`?

## Close the interview

"Smaller goes left, larger goes right. Delete of a leaf unlinks it. One child promotes that child. Two children copy the next larger value up, then delete that successor, which has no left child."

## Write the sheet

The tests already say what the function must do. The sheet should read as the sentence you say. The craft lesson is [Write the sheet](../../lessons/write-the-sheet.md). It follows [Mithril's tutor](https://github.com/jackreichert/mithril/blob/main/skills/tutor.md) and the [readable-code theme](https://github.com/jackreichert/mithril/blob/main/Resources/Themes/03-Readable-Code.md).
