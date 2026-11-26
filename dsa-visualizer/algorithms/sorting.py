"""Sorting algorithms implemented from scratch.

Every algorithm is a *generator*: it yields a ``SortStep`` each time it
compares, swaps or overwrites something. The visualizer replays these steps
as an animation, while the plain functions (``bubble_sort`` etc.) simply run
the generator to the end and return the sorted list.

No built-in sorting (``sorted()``, ``list.sort()``) is used here.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterator, Sequence

from algorithms.validation import Number, validate_array

# Possible values of SortStep.action:
#   "compare"     - the two indices are being compared
#   "swap"        - the two indices were just swapped
#   "overwrite"   - the single index was just written (merge sort)
#   "pivot"       - the index is the chosen pivot (quick sort)
#   "merge_range" - indices low..high are about to be merged (merge sort)
#   "done"        - sorting finished; array is fully sorted


@dataclass(frozen=True)
class SortStep:
    """One animation frame of a sorting algorithm."""

    array: tuple[Number, ...]
    action: str
    indices: tuple[int, ...] = ()
    comparisons: int = 0
    swaps: int = 0


@dataclass(frozen=True)
class SortResult:
    """Final outcome of a sort, plus operation counts."""

    array: list[Number]
    comparisons: int
    swaps: int


class _Tracker:
    """Holds the working array and counts operations."""

    def __init__(self, data: Sequence[Number], record: bool) -> None:
        self.arr: list[Number] = validate_array(data)
        self.record = record
        self.comparisons = 0
        self.swaps = 0

    def swap(self, i: int, j: int) -> None:
        """Swap two positions and count it."""
        self.arr[i], self.arr[j] = self.arr[j], self.arr[i]
        self.swaps += 1

    def emit(
        self,
        action: str,
        indices: Sequence[int] = (),
        force: bool = False,
    ) -> SortStep:
        """Create a step. Array snapshots are skipped when not recording
        (e.g. during benchmarks) to avoid O(n) copies per step."""
        snapshot = tuple(self.arr) if (self.record or force) else ()
        return SortStep(
            snapshot, action, tuple(indices), self.comparisons, self.swaps
        )


StepFunction = Callable[..., Iterator[SortStep]]


def bubble_sort_steps(
    data: Sequence[Number], record: bool = True
) -> Iterator[SortStep]:
    """Repeatedly swap adjacent out-of-order pairs; stop early if no swaps."""
    t = _Tracker(data, record)
    for end in range(len(t.arr) - 1, 0, -1):
        swapped = False
        for j in range(end):
            t.comparisons += 1
            yield t.emit("compare", (j, j + 1))
            if t.arr[j] > t.arr[j + 1]:
                t.swap(j, j + 1)
                swapped = True
                yield t.emit("swap", (j, j + 1))
        if not swapped:
            break
    yield t.emit("done", range(len(t.arr)), force=True)


def selection_sort_steps(
    data: Sequence[Number], record: bool = True
) -> Iterator[SortStep]:
    """Find the minimum of the unsorted part and move it to the front."""
    t = _Tracker(data, record)
    n = len(t.arr)
    for i in range(n - 1):
        min_index = i
        for j in range(i + 1, n):
            t.comparisons += 1
            yield t.emit("compare", (min_index, j))
            if t.arr[j] < t.arr[min_index]:
                min_index = j
        if min_index != i:
            t.swap(i, min_index)
            yield t.emit("swap", (i, min_index))
    yield t.emit("done", range(n), force=True)


def insertion_sort_steps(
    data: Sequence[Number], record: bool = True
) -> Iterator[SortStep]:
    """Grow a sorted prefix by sliding each new element left into place."""
    t = _Tracker(data, record)
    for i in range(1, len(t.arr)):
        j = i
        while j > 0:
            t.comparisons += 1
            yield t.emit("compare", (j - 1, j))
            if t.arr[j - 1] > t.arr[j]:
                t.swap(j - 1, j)
                yield t.emit("swap", (j - 1, j))
                j -= 1
            else:
                break
    yield t.emit("done", range(len(t.arr)), force=True)


def _merge_sort_range(t: _Tracker, low: int, high: int) -> Iterator[SortStep]:
    """Recursively sort t.arr[low..high] (inclusive).

    The two halves are compared while the main array is left untouched, so
    the highlighted indices always point at the real values being compared.
    The merged result is written back afterwards, one "overwrite" per slot.
    """
    if low >= high:
        return
    mid = (low + high) // 2
    yield from _merge_sort_range(t, low, mid)
    yield from _merge_sort_range(t, mid + 1, high)

    yield t.emit("merge_range", range(low, high + 1))
    left = t.arr[low : mid + 1]
    right = t.arr[mid + 1 : high + 1]
    merged: list[Number] = []
    i = j = 0
    while i < len(left) and j < len(right):
        t.comparisons += 1
        yield t.emit("compare", (low + i, mid + 1 + j))
        if left[i] <= right[j]:  # <= keeps the sort stable
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    for offset, value in enumerate(merged):
        t.arr[low + offset] = value
        yield t.emit("overwrite", (low + offset,))


def merge_sort_steps(
    data: Sequence[Number], record: bool = True
) -> Iterator[SortStep]:
    """Split in half, sort each half, then merge the two sorted halves."""
    t = _Tracker(data, record)
    yield from _merge_sort_range(t, 0, len(t.arr) - 1)
    yield t.emit("done", range(len(t.arr)), force=True)


def quick_sort_steps(
    data: Sequence[Number], record: bool = True
) -> Iterator[SortStep]:
    """Partition around a pivot (last element), then sort both sides.

    Uses an explicit stack instead of recursion so that already-sorted
    input (the worst case) cannot hit Python's recursion limit. The larger
    partition is pushed first, keeping the stack at O(log n) entries.
    """
    t = _Tracker(data, record)
    stack = [(0, len(t.arr) - 1)]
    while stack:
        low, high = stack.pop()
        if low >= high:
            continue
        yield t.emit("pivot", (high,))
        pivot = t.arr[high]
        boundary = low  # everything left of this is < pivot
        for j in range(low, high):
            t.comparisons += 1
            yield t.emit("compare", (j, high))
            if t.arr[j] < pivot:
                if j != boundary:
                    t.swap(j, boundary)
                    yield t.emit("swap", (j, boundary))
                boundary += 1
        if boundary != high:
            t.swap(boundary, high)
            yield t.emit("swap", (boundary, high))
        # Push the larger part first so the smaller part is sorted next.
        # The stack then never holds more than about log2(n) ranges.
        left, right = (low, boundary - 1), (boundary + 1, high)
        if boundary - low > high - boundary:
            pending = [left, right]
        else:
            pending = [right, left]
        for part_low, part_high in pending:
            if part_low < part_high:  # ranges of 0 or 1 items are sorted
                stack.append((part_low, part_high))
    yield t.emit("done", range(len(t.arr)), force=True)


def _sift_down(t: _Tracker, root: int, size: int) -> Iterator[SortStep]:
    """Push t.arr[root] down until the max-heap property holds."""
    while True:
        largest = root
        left = 2 * root + 1
        right = left + 1
        if left < size:
            t.comparisons += 1
            yield t.emit("compare", (left, largest))
            if t.arr[left] > t.arr[largest]:
                largest = left
        if right < size:
            t.comparisons += 1
            yield t.emit("compare", (right, largest))
            if t.arr[right] > t.arr[largest]:
                largest = right
        if largest == root:
            return
        t.swap(root, largest)
        yield t.emit("swap", (root, largest))
        root = largest


def heap_sort_steps(
    data: Sequence[Number], record: bool = True
) -> Iterator[SortStep]:
    """Build a max-heap, then repeatedly move the maximum to the end."""
    t = _Tracker(data, record)
    n = len(t.arr)
    for start in range(n // 2 - 1, -1, -1):
        yield from _sift_down(t, start, n)
    for end in range(n - 1, 0, -1):
        t.swap(0, end)
        yield t.emit("swap", (0, end))
        yield from _sift_down(t, 0, end)
    yield t.emit("done", range(n), force=True)


SORTING_ALGORITHMS: dict[str, StepFunction] = {
    "Bubble Sort": bubble_sort_steps,
    "Selection Sort": selection_sort_steps,
    "Insertion Sort": insertion_sort_steps,
    "Merge Sort": merge_sort_steps,
    "Quick Sort": quick_sort_steps,
    "Heap Sort": heap_sort_steps,
}


def sort_with_stats(algorithm: str, data: Sequence[Number]) -> SortResult:
    """Run ``algorithm`` to completion and return the result and counts."""
    if algorithm not in SORTING_ALGORITHMS:
        known = ", ".join(SORTING_ALGORITHMS)
        raise ValueError(f"Unknown algorithm {algorithm!r}. Choose from: {known}")
    final: SortStep | None = None
    for final in SORTING_ALGORITHMS[algorithm](data, record=False):
        pass
    assert final is not None  # every algorithm yields a final "done" step
    return SortResult(list(final.array), final.comparisons, final.swaps)


def bubble_sort(data: Sequence[Number]) -> list[Number]:
    """Return a new sorted list using Bubble Sort."""
    return sort_with_stats("Bubble Sort", data).array


def selection_sort(data: Sequence[Number]) -> list[Number]:
    """Return a new sorted list using Selection Sort."""
    return sort_with_stats("Selection Sort", data).array


def insertion_sort(data: Sequence[Number]) -> list[Number]:
    """Return a new sorted list using Insertion Sort."""
    return sort_with_stats("Insertion Sort", data).array


def merge_sort(data: Sequence[Number]) -> list[Number]:
    """Return a new sorted list using Merge Sort."""
    return sort_with_stats("Merge Sort", data).array


def quick_sort(data: Sequence[Number]) -> list[Number]:
    """Return a new sorted list using Quick Sort."""
    return sort_with_stats("Quick Sort", data).array


def heap_sort(data: Sequence[Number]) -> list[Number]:
    """Return a new sorted list using Heap Sort."""
    return sort_with_stats("Heap Sort", data).array
