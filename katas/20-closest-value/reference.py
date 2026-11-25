from __future__ import annotations


class Node:
    def __init__(self, value: int, left: Node | None = None, right: Node | None = None):
        self.value = value
        self.left = left
        self.right = right


def closest_value(root: Node | None, target: int) -> int | None:
    best: int | None = None
    node = root
    while node is not None:
        if best is None or abs(node.value - target) < abs(best - target) or (
            abs(node.value - target) == abs(best - target) and node.value < best
        ):
            best = node.value
        if target < node.value:
            node = node.left
        elif target > node.value:
            node = node.right
        else:
            return node.value
    return best
