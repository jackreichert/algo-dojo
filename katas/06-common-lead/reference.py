from __future__ import annotations


class Node:
    def __init__(self, value: str, left: Node | None = None, right: Node | None = None):
        self.value = value
        self.left = left
        self.right = right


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
