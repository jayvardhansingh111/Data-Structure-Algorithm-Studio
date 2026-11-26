"""Reference tables for time and space complexity.

These are the *theoretical* (asymptotic) results for the implementations in
this project. They describe how cost grows with input size, not how many
milliseconds anything takes.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Sequence


@dataclass(frozen=True)
class ComplexityInfo:
    """Complexity facts for one algorithm."""

    name: str
    best: str
    average: str
    worst: str
    space: str          # auxiliary (extra) space, not counting the input
    stable: bool | None  # None when the idea does not apply (searching)
    note: str


@dataclass(frozen=True)
class OperationCost:
    """Cost of one data-structure operation."""

    operation: str
    average: str
    worst: str


SORTING_COMPLEXITY: dict[str, ComplexityInfo] = {
    "Bubble Sort": ComplexityInfo(
        "Bubble Sort", "O(n)", "O(n²)", "O(n²)", "O(1)", True,
        "Best case needs the early-exit check (used here): one pass with no swaps.",
    ),
    "Selection Sort": ComplexityInfo(
        "Selection Sort", "O(n²)", "O(n²)", "O(n²)", "O(1)", False,
        "Always scans the whole unsorted part, but does at most n - 1 swaps.",
    ),
    "Insertion Sort": ComplexityInfo(
        "Insertion Sort", "O(n)", "O(n²)", "O(n²)", "O(1)", True,
        "Very fast on nearly sorted data; good for small arrays.",
    ),
    "Merge Sort": ComplexityInfo(
        "Merge Sort", "O(n log n)", "O(n log n)", "O(n log n)", "O(n)", True,
        "Predictable speed, but needs extra memory for merging.",
    ),
    "Quick Sort": ComplexityInfo(
        "Quick Sort", "O(n log n)", "O(n log n)", "O(n²)", "O(log n)", False,
        "This version picks the last element as pivot, so sorted or reversed "
        "input triggers the O(n²) worst case. Space is for the pending-range stack.",
    ),
    "Heap Sort": ComplexityInfo(
        "Heap Sort", "O(n log n)", "O(n log n)", "O(n log n)", "O(1)", False,
        "In place with guaranteed O(n log n), but usually slower in practice "
        "than Quick Sort because of poor cache behaviour.",
    ),
}

SEARCHING_COMPLEXITY: dict[str, ComplexityInfo] = {
    "Linear Search": ComplexityInfo(
        "Linear Search", "O(1)", "O(n)", "O(n)", "O(1)", None,
        "Works on unsorted data. Best case: target is the first element.",
    ),
    "Binary Search": ComplexityInfo(
        "Binary Search", "O(1)", "O(log n)", "O(log n)", "O(1)", None,
        "Requires sorted data. Best case: target is the middle element. "
        "Iterative version, so no recursion stack.",
    ),
}

STRUCTURE_COMPLEXITY: dict[str, list[OperationCost]] = {
    "Stack": [
        OperationCost("push", "O(1)", "O(1)"),
        OperationCost("pop", "O(1)", "O(1)"),
        OperationCost("peek", "O(1)", "O(1)"),
    ],
    "Queue": [
        OperationCost("enqueue", "O(1)", "O(1)"),
        OperationCost("dequeue", "O(1)", "O(1)"),
        OperationCost("peek", "O(1)", "O(1)"),
    ],
    "Singly Linked List": [
        OperationCost("insert at beginning", "O(1)", "O(1)"),
        OperationCost("insert at end", "O(n)", "O(n)"),
        OperationCost("insert at position", "O(n)", "O(n)"),
        OperationCost("delete by value", "O(n)", "O(n)"),
        OperationCost("search", "O(n)", "O(n)"),
    ],
    "Binary Search Tree": [
        OperationCost("insert", "O(log n)", "O(n)"),
        OperationCost("search", "O(log n)", "O(n)"),
        OperationCost("delete", "O(log n)", "O(n)"),
        OperationCost("traversal", "O(n)", "O(n)"),
    ],
    "Hash Table": [
        OperationCost("insert", "O(1)", "O(n)"),
        OperationCost("search", "O(1)", "O(n)"),
        OperationCost("delete", "O(1)", "O(n)"),
    ],
}

# Used to draw theoretical growth curves.
GROWTH_FUNCTIONS: dict[str, Callable[[float], float]] = {
    "O(1)": lambda n: 1.0,
    "O(log n)": lambda n: math.log2(n),
    "O(n)": lambda n: float(n),
    "O(n log n)": lambda n: n * math.log2(n),
    "O(n²)": lambda n: float(n * n),
}


def growth_curve(notation: str, sizes: Sequence[int]) -> list[float]:
    """Theoretical cost of ``notation`` for each size in ``sizes`` (n >= 2).

    Raises:
        ValueError: for an unknown notation or a size below 2.
    """
    if notation not in GROWTH_FUNCTIONS:
        known = ", ".join(GROWTH_FUNCTIONS)
        raise ValueError(f"Unknown notation {notation!r}. Choose from: {known}")
    if any(size < 2 for size in sizes):
        raise ValueError("Sizes must be at least 2.")
    function = GROWTH_FUNCTIONS[notation]
    return [function(size) for size in sizes]


def algorithm_rows(table: dict[str, ComplexityInfo]) -> list[dict[str, str]]:
    """Table rows ready for ``st.table`` / ``st.dataframe``."""
    rows = []
    for info in table.values():
        row = {
            "Algorithm": info.name,
            "Best": info.best,
            "Average": info.average,
            "Worst": info.worst,
            "Auxiliary space": info.space,
        }
        if info.stable is not None:
            row["Stable"] = "Yes" if info.stable else "No"
        rows.append(row)
    return rows


def structure_rows(structure: str) -> list[dict[str, str]]:
    """Operation-cost rows for one data structure."""
    if structure not in STRUCTURE_COMPLEXITY:
        known = ", ".join(STRUCTURE_COMPLEXITY)
        raise ValueError(f"Unknown structure {structure!r}. Choose from: {known}")
    return [
        {"Operation": cost.operation, "Average": cost.average, "Worst": cost.worst}
        for cost in STRUCTURE_COMPLEXITY[structure]
    ]
