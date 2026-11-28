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
