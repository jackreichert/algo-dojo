def quick_sort(values: list[int]) -> list[int]:
    ordered = list(values)
    _quick(ordered, 0, len(ordered) - 1)
    return ordered


def _quick(ordered: list[int], lo: int, hi: int) -> None:
    if lo >= hi:
        return
    pivot = _partition(ordered, lo, hi)
    _quick(ordered, lo, pivot - 1)
    _quick(ordered, pivot + 1, hi)


def _partition(ordered: list[int], lo: int, hi: int) -> int:
    pivot = ordered[hi]
    store = lo
    for index in range(lo, hi):
        if ordered[index] < pivot:
            ordered[store], ordered[index] = ordered[index], ordered[store]
            store += 1
    ordered[store], ordered[hi] = ordered[hi], ordered[store]
    return store
