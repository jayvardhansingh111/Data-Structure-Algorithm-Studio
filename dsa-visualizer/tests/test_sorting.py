"""Tests for algorithms/sorting.py."""

import random

import pytest

from algorithms.sorting import SORTING_ALGORITHMS, sort_with_stats

ALGORITHMS = list(SORTING_ALGORITHMS)

CASES = {
    "empty": [],
    "single": [7],
    "two_sorted": [1, 2],
    "two_reversed": [2, 1],
    "already_sorted": [1, 2, 3, 4, 5, 6],
    "reverse_sorted": [9, 7, 5, 3, 1],
    "duplicates": [4, 2, 4, 1, 2, 4, 1],
    "all_equal": [3, 3, 3, 3],
    "negatives": [-5, 3, -1, 0, -10, 8],
    "floats": [2.5, -1.5, 2.25, 0.0],
}


@pytest.mark.parametrize("algorithm", ALGORITHMS)
@pytest.mark.parametrize("name", CASES)
def test_sorts_correctly(algorithm, name):
    data = CASES[name]
    assert sort_with_stats(algorithm, data).array == sorted(data)


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_random_arrays_match_builtin(algorithm):
    rng = random.Random(42)
    for _ in range(50):
        data = [rng.randint(-50, 50) for _ in range(rng.randint(0, 40))]
        assert sort_with_stats(algorithm, data).array == sorted(data)


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_input_is_not_mutated(algorithm):
    data = [3, 1, 2]
    sort_with_stats(algorithm, data)
    assert data == [3, 1, 2]


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_large_sorted_input_does_not_hit_recursion_limit(algorithm):
    data = list(range(1500))
    assert sort_with_stats(algorithm, data).array == data


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_steps_are_valid_frames(algorithm):
    data = [5, 2, 9, 1, 5, 6]
    steps = list(SORTING_ALGORITHMS[algorithm](data))
    assert steps[-1].action == "done"
    assert list(steps[-1].array) == sorted(data)
    for step in steps:
        assert len(step.array) == len(data)
        assert all(0 <= i < len(data) for i in step.indices)
    # Counters never decrease.
    comparisons = [s.comparisons for s in steps]
    assert comparisons == sorted(comparisons)


@pytest.mark.parametrize("algorithm", ["Bubble Sort", "Insertion Sort"])
def test_sorted_input_needs_no_swaps(algorithm):
    result = sort_with_stats(algorithm, [1, 2, 3, 4, 5])
    assert result.swaps == 0
    assert result.comparisons == 4  # n - 1: the best case is linear


def test_bubble_sort_reverse_input_is_worst_case():
    result = sort_with_stats("Bubble Sort", [5, 4, 3, 2, 1])
    assert result.comparisons == 10  # n(n-1)/2
    assert result.swaps == 10


def test_merge_sort_handles_interleaved_duplicates():
    data = [2, 1, 2, 1, 2, 1]
    assert sort_with_stats("Merge Sort", data).array == [1, 1, 1, 2, 2, 2]


def test_unknown_algorithm_raises():
    with pytest.raises(ValueError, match="Unknown algorithm"):
        sort_with_stats("Bogo Sort", [1])


@pytest.mark.parametrize("bad", ["abc", 5, None, [1, "2"], [1, None], [True]])
def test_invalid_input_raises_type_error(bad):
    with pytest.raises(TypeError):
        sort_with_stats("Bubble Sort", bad)


@pytest.mark.parametrize(
    "data",
    [list(range(2000)), list(range(2000, 0, -1)), [7] * 500],
    ids=["sorted", "reversed", "all_equal"],
)
def test_quick_sort_pending_stack_stays_logarithmic(data):
    """White-box check: peek at the generator's local ``stack`` variable."""
    steps = SORTING_ALGORITHMS["Quick Sort"](data, record=False)
    peak = 0
    for _ in steps:
        peak = max(peak, len(steps.gi_frame.f_locals["stack"]))
    assert peak <= 2 * len(data).bit_length()
