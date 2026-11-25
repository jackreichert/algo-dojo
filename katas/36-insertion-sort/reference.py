def insertion_sort(values: list[int]) -> list[int]:
    ordered = list(values)
    for index in range(1, len(ordered)):
        current = ordered[index]
        hole = index - 1
        while hole >= 0 and ordered[hole] > current:
            ordered[hole + 1] = ordered[hole]
            hole -= 1
        ordered[hole + 1] = current
    return ordered
