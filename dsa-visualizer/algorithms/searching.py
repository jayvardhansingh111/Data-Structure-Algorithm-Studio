"""Linear and binary search, written as step generators for visualization."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterator, Sequence

from algorithms.validation import (
    Number,
    is_sorted,
    validate_array,
    validate_number,
)

# SearchStep.action is one of: "check", "found", "not_found".


@dataclass(frozen=True)
class SearchStep:
    """One animation frame of a search.

    ``low`` and ``high`` describe the active range for binary search and are
    None for linear search.
    """

    action: str
    index: int | None
    comparisons: int
    low: int | None = None
    high: int | None = None


@dataclass(frozen=True)
class SearchResult:
    """Final outcome of a search."""

    found: bool
    index: int | None
    comparisons: int


def linear_search_steps(
    data: Sequence[Number], target: Number
) -> Iterator[SearchStep]:
    """Check every element from left to right until the target is found."""
    items = validate_array(data)
    validate_number(target, "target")
    comparisons = 0
    for index, value in enumerate(items):
        comparisons += 1
        yield SearchStep("check", index, comparisons)
        if value == target:
            yield SearchStep("found", index, comparisons)
            return
    yield SearchStep("not_found", None, comparisons)


def binary_search_steps(
    data: Sequence[Number], target: Number
) -> Iterator[SearchStep]:
    """Halve the search range each step. Input MUST already be sorted.

    Each midpoint check counts as one comparison (a three-way comparison:
    equal, smaller or larger). With duplicates, any matching index may be
    returned.

    Raises:
        ValueError: if ``data`` is not sorted in non-decreasing order.
    """
    items = validate_array(data)
    validate_number(target, "target")
    if not is_sorted(items):
        raise ValueError(
            "Binary search requires a sorted array. Sort the data first."
        )
    low, high = 0, len(items) - 1
    comparisons = 0
    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        yield SearchStep("check", mid, comparisons, low, high)
        if items[mid] == target:
            yield SearchStep("found", mid, comparisons, low, high)
            return
        if items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    yield SearchStep("not_found", None, comparisons, low, high)


def _finish(steps: Iterator[SearchStep]) -> SearchResult:
    """Run a search generator to the end and summarise it."""
    last: SearchStep | None = None
    for last in steps:
        pass
    assert last is not None  # every search yields a final step
    return SearchResult(last.action == "found", last.index, last.comparisons)


def linear_search(data: Sequence[Number], target: Number) -> SearchResult:
    """Return where ``target`` first appears (index None if missing)."""
    return _finish(linear_search_steps(data, target))


def binary_search(data: Sequence[Number], target: Number) -> SearchResult:
    """Return the index of ``target`` in a sorted array (None if missing)."""
    return _finish(binary_search_steps(data, target))


SEARCH_ALGORITHMS: dict[str, Callable[..., Iterator[SearchStep]]] = {
    "Linear Search": linear_search_steps,
    "Binary Search": binary_search_steps,
}
