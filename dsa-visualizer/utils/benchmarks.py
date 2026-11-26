"""Empirical measurements: execution time and operation counts.

Timing uses ``time.perf_counter()``. IMPORTANT: timings depend on the machine,
the Python version, background load, the input data and this project's
implementation (which runs each algorithm as a step generator, adding
overhead that a plain loop would not have). A measurement shows how *this*
code behaved on *this* run; it does not prove one algorithm is always
faster. Operation counts (comparisons, swaps) are deterministic and are the
more reliable way to compare algorithms.
"""

from __future__ import annotations

import statistics
import time
from dataclasses import asdict, dataclass
from typing import Callable, Sequence

import numpy as np

from algorithms.searching import SEARCH_ALGORITHMS, binary_search, linear_search
from algorithms.sorting import SORTING_ALGORITHMS, sort_with_stats
from algorithms.validation import is_sorted

DATASET_KINDS = ("random", "sorted", "reversed", "nearly_sorted", "few_unique")
MAX_SIZE = 2000      # quadratic sorts take several seconds beyond this
MAX_REPEATS = 10

TIMING_CAVEATS = [
    "Timings depend on your machine, Python version and what else is running.",
    "Each algorithm runs as a step generator here, which adds overhead to "
    "every comparison, so absolute times are larger than plain loops.",
    "Results change with the input type (random, sorted, reversed ...). "
    "One measurement does not prove an algorithm is always faster.",
    "The median of several runs is reported; the error bars show min to max.",
    "Comparison and swap counts are exact and repeatable. Treat them as the "
    "more reliable comparison.",
]

ProgressCallback = Callable[[int, int, str], None]


@dataclass(frozen=True)
class BenchmarkResult:
    """Timing and operation counts for one algorithm on one input."""

    algorithm: str
    size: int
    dataset: str
    repeats: int
    median_ms: float
    min_ms: float
    max_ms: float
    comparisons: int
    swaps: int

    def to_dict(self) -> dict:
        """Plain-dict form, handy for tables."""
        return asdict(self)


@dataclass(frozen=True)
class SearchBenchmarkResult:
    """Comparison counts for a search algorithm at one input size."""

    algorithm: str
    size: int
    worst_comparisons: int      # target not present
    average_comparisons: float  # mean over random present targets

    def to_dict(self) -> dict:
        """Plain-dict form, handy for tables."""
        return asdict(self)


def _validate_size(size: object) -> int:
    if isinstance(size, bool) or not isinstance(size, int):
        raise ValueError("Size must be an integer.")
    if not 1 <= size <= MAX_SIZE:
        raise ValueError(f"Size must be between 1 and {MAX_SIZE}.")
    return size


def generate_dataset(kind: str, size: int, seed: int = 0) -> list[int]:
    """Create a reproducible list of ``size`` integers.

    Kinds: random, sorted, reversed, nearly_sorted (about 5% of positions
    swapped), few_unique (only 10 distinct values).
    """
    if kind not in DATASET_KINDS:
        raise ValueError(f"Unknown dataset {kind!r}. Choose from: {', '.join(DATASET_KINDS)}")
    size = _validate_size(size)
    rng = np.random.default_rng(seed)
    if kind == "random":
        return rng.integers(0, max(10, size * 10), size).tolist()
    if kind == "sorted":
        return list(range(size))
    if kind == "reversed":
        return list(range(size, 0, -1))
    if kind == "few_unique":
        return rng.integers(0, 10, size).tolist()
    values = list(range(size))  # nearly_sorted
    for _ in range(max(1, size // 20) if size >= 2 else 0):
        i, j = rng.integers(0, size, 2).tolist()
        values[i], values[j] = values[j], values[i]
    return values


def benchmark_sort(
    algorithm: str,
    size: int,
    dataset: str = "random",
    repeats: int = 5,
    seed: int = 0,
) -> BenchmarkResult:
    """Time one sorting algorithm on one generated dataset.

    The same input is sorted ``repeats`` times; the median is reported.

    Raises:
        ValueError: for an unknown algorithm/dataset or invalid size/repeats.
        RuntimeError: if an algorithm ever returns an incorrectly sorted list.
    """
    if algorithm not in SORTING_ALGORITHMS:
        raise ValueError(f"Unknown algorithm {algorithm!r}.")
    if isinstance(repeats, bool) or not isinstance(repeats, int) or not 1 <= repeats <= MAX_REPEATS:
        raise ValueError(f"Repeats must be an integer between 1 and {MAX_REPEATS}.")
    data = generate_dataset(dataset, size, seed)

    durations_ms: list[float] = []
    result = None
    for _ in range(repeats):
        start = time.perf_counter()
        result = sort_with_stats(algorithm, data)
        durations_ms.append((time.perf_counter() - start) * 1000)

    assert result is not None
    if len(result.array) != len(data) or not is_sorted(result.array):
        raise RuntimeError(f"{algorithm} produced an incorrectly sorted result.")
    return BenchmarkResult(
        algorithm=algorithm,
        size=len(data),
        dataset=dataset,
        repeats=repeats,
        median_ms=statistics.median(durations_ms),
        min_ms=min(durations_ms),
        max_ms=max(durations_ms),
        comparisons=result.comparisons,
        swaps=result.swaps,
    )


def run_sort_benchmark(
    algorithms: Sequence[str],
    sizes: Sequence[int],
    dataset: str = "random",
    repeats: int = 5,
    seed: int = 0,
    progress: ProgressCallback | None = None,
) -> list[BenchmarkResult]:
    """Benchmark every algorithm at every size.

    ``progress(done, total, label)`` is called after each measurement so a
    UI can show a progress bar.
    """
    if not algorithms:
        raise ValueError("Choose at least one algorithm.")
    if not sizes:
        raise ValueError("Choose at least one input size.")
    results: list[BenchmarkResult] = []
    total = len(algorithms) * len(sizes)
    for size in sizes:
        for algorithm in algorithms:
            results.append(benchmark_sort(algorithm, size, dataset, repeats, seed))
            if progress is not None:
                progress(len(results), total, f"{algorithm} (n={size})")
    return results


def benchmark_search(
    algorithm: str, size: int, seed: int = 0, samples: int = 100
) -> SearchBenchmarkResult:
    """Count comparisons for a search on sorted data of ``size`` items.

    Only comparisons are reported, not time: both searches validate their
    input (an O(n) scan), which would swamp binary search's O(log n) work
    and make a timing chart misleading.
    """
    if algorithm not in SEARCH_ALGORITHMS:
        raise ValueError(f"Unknown algorithm {algorithm!r}.")
    size = _validate_size(size)
    search = linear_search if algorithm == "Linear Search" else binary_search
    data = [2 * i for i in range(size)]  # even numbers, sorted
    worst = search(data, 1).comparisons  # odd number: never present
    rng = np.random.default_rng(seed)
    targets = [data[i] for i in rng.integers(0, size, samples).tolist()]
    average = statistics.fmean(search(data, t).comparisons for t in targets)
    return SearchBenchmarkResult(algorithm, size, worst, average)


def run_search_benchmark(
    sizes: Sequence[int], seed: int = 0
) -> list[SearchBenchmarkResult]:
    """Benchmark both search algorithms at every size."""
    if not sizes:
        raise ValueError("Choose at least one input size.")
    return [
        benchmark_search(algorithm, size, seed)
        for size in sizes
        for algorithm in SEARCH_ALGORITHMS
    ]
