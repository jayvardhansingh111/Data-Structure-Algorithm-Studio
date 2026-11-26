"""Tests for utils/benchmarks.py (kept small so the suite stays fast)."""

import pytest

from algorithms.sorting import SORTING_ALGORITHMS
from algorithms.validation import is_sorted
from utils.benchmarks import (
    DATASET_KINDS,
    MAX_REPEATS,
    MAX_SIZE,
    TIMING_CAVEATS,
    benchmark_search,
    benchmark_sort,
    generate_dataset,
    run_search_benchmark,
    run_sort_benchmark,
)


# --------------------------------------------------------------- datasets
@pytest.mark.parametrize("kind", DATASET_KINDS)
@pytest.mark.parametrize("size", [1, 2, 50])
def test_dataset_has_requested_size(kind, size):
    assert len(generate_dataset(kind, size)) == size


def test_datasets_are_reproducible_by_seed():
    assert generate_dataset("random", 30, seed=5) == generate_dataset("random", 30, seed=5)
    assert generate_dataset("random", 30, seed=5) != generate_dataset("random", 30, seed=6)


def test_dataset_shapes():
    assert is_sorted(generate_dataset("sorted", 20))
    assert generate_dataset("reversed", 5) == [5, 4, 3, 2, 1]
    assert len(set(generate_dataset("few_unique", 200))) <= 10
    nearly = generate_dataset("nearly_sorted", 100)
    assert sorted(nearly) == list(range(100))      # still a permutation
    assert nearly != list(range(100))              # but not fully sorted


@pytest.mark.parametrize("bad_size", [0, -1, MAX_SIZE + 1, 2.5, "10", True])
def test_invalid_size_rejected(bad_size):
    with pytest.raises(ValueError):
        generate_dataset("random", bad_size)


def test_unknown_dataset_rejected():
    with pytest.raises(ValueError, match="Unknown dataset"):
        generate_dataset("shuffled", 10)


# ---------------------------------------------------------------- sorting
def test_benchmark_result_is_consistent():
    result = benchmark_sort("Merge Sort", 100, "random", repeats=3)
    assert result.size == 100 and result.repeats == 3
    assert 0 < result.min_ms <= result.median_ms <= result.max_ms
    assert result.comparisons > 0
    assert result.to_dict()["algorithm"] == "Merge Sort"


def test_operation_counts_are_deterministic():
    first = benchmark_sort("Quick Sort", 80, "random", repeats=1, seed=3)
    second = benchmark_sort("Quick Sort", 80, "random", repeats=2, seed=3)
    assert (first.comparisons, first.swaps) == (second.comparisons, second.swaps)


def test_known_counts_on_sorted_input():
    n = 50
    bubble = benchmark_sort("Bubble Sort", n, "sorted", repeats=1)
    assert (bubble.comparisons, bubble.swaps) == (n - 1, 0)
    quick = benchmark_sort("Quick Sort", n, "sorted", repeats=1)
    assert quick.comparisons == n * (n - 1) // 2   # quadratic worst case


def test_n_log_n_algorithms_beat_quadratic_on_comparisons():
    n = 200
    merge = benchmark_sort("Merge Sort", n, "random", repeats=1).comparisons
    bubble = benchmark_sort("Bubble Sort", n, "random", repeats=1).comparisons
    assert merge < bubble / 4


def test_benchmark_sort_validates_arguments():
    with pytest.raises(ValueError, match="Unknown algorithm"):
        benchmark_sort("Bogo Sort", 10)
    for bad in (0, MAX_REPEATS + 1, 2.5, True):
        with pytest.raises(ValueError, match="Repeats"):
            benchmark_sort("Merge Sort", 10, repeats=bad)
    with pytest.raises(ValueError):
        benchmark_sort("Merge Sort", 0)


def test_benchmark_detects_a_broken_algorithm(monkeypatch):
    from algorithms.sorting import SortResult
    import utils.benchmarks as benchmarks

    monkeypatch.setattr(benchmarks, "sort_with_stats",
                        lambda name, data: SortResult(list(reversed(sorted(data))), 0, 0))
    with pytest.raises(RuntimeError, match="incorrectly sorted"):
        benchmark_sort("Merge Sort", 10, "random", repeats=1)


def test_run_sort_benchmark_covers_every_combination_and_reports_progress():
    calls = []
    results = run_sort_benchmark(
        ["Merge Sort", "Heap Sort"], [10, 20], "random", repeats=1,
        progress=lambda done, total, label: calls.append((done, total, label)),
    )
    assert [(r.algorithm, r.size) for r in results] == [
        ("Merge Sort", 10), ("Heap Sort", 10), ("Merge Sort", 20), ("Heap Sort", 20)]
    assert [c[0] for c in calls] == [1, 2, 3, 4] and calls[-1][1] == 4


def test_run_sort_benchmark_rejects_empty_choices():
    with pytest.raises(ValueError, match="algorithm"):
        run_sort_benchmark([], [10])
    with pytest.raises(ValueError, match="size"):
        run_sort_benchmark(list(SORTING_ALGORITHMS), [])


# -------------------------------------------------------------- searching
def test_linear_search_worst_case_scans_everything():
    result = benchmark_search("Linear Search", 100)
    assert result.worst_comparisons == 100
    assert 1 <= result.average_comparisons <= 100


def test_binary_search_is_logarithmic():
    result = benchmark_search("Binary Search", 1000)
    assert result.worst_comparisons <= 10          # floor(log2(1000)) + 1
    assert result.average_comparisons <= result.worst_comparisons


def test_binary_beats_linear_on_large_arrays():
    linear, binary = run_search_benchmark([500])
    assert binary.algorithm == "Binary Search"
    assert binary.average_comparisons < linear.average_comparisons / 10


def test_search_benchmark_validation():
    with pytest.raises(ValueError, match="Unknown algorithm"):
        benchmark_search("Jump Search", 10)
    with pytest.raises(ValueError):
        benchmark_search("Linear Search", MAX_SIZE + 1)
    with pytest.raises(ValueError, match="size"):
        run_search_benchmark([])


def test_single_element_search_benchmark():
    assert benchmark_search("Binary Search", 1).worst_comparisons == 1


def test_caveats_are_present():
    text = " ".join(TIMING_CAVEATS).lower()
    assert "machine" in text and "does not prove" in text
