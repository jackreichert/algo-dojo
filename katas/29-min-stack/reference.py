class MinStack:
    def __init__(self) -> None:
        self._items: list[tuple[int, int]] = []

    def push(self, value: int) -> None:
        current = value if not self._items else min(value, self._items[-1][1])
        self._items.append((value, current))

    def pop(self) -> int:
        if not self._items:
            raise ValueError("empty")
        return self._items.pop()[0]

    def top(self) -> int:
        if not self._items:
            raise ValueError("empty")
        return self._items[-1][0]

    def minimum(self) -> int:
        if not self._items:
            raise ValueError("empty")
        return self._items[-1][1]
