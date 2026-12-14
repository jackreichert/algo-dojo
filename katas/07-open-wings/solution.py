"""Worksheet for open-wings. Read prompt.md. Leave walkthrough.md closed until you want the lesson."""


def count_open_wings(plan: list[str]) -> int:
    # empty plan
    if not plan:
        return 0

    rows = len(plan)
    cols = len(plan[0])
    for row in plan:
        if len(row) != cols:
            raise ValueError("Every row must have the same length")
    wings = 0
    return 0
