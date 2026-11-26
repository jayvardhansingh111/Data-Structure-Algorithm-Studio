"""Tests for utils/complexity.py."""

import pytest

from algorithms.searching import SEARCH_ALGORITHMS
from algorithms.sorting import SORTING_ALGORITHMS
from utils.complexity import (
    GROWTH_FUNCTIONS,
    SEARCHING_COMPLEXITY,
    SORTING_COMPLEXITY,
    STRUCTURE_COMPLEXITY,
    algorithm_rows,
    growth_curve,
    structure_rows,
)


def test_tables_cover_every_implemented_algorithm():
    assert set(SORTING_COMPLEXITY) == set(SORTING_ALGORITHMS)
    assert set(SEARCHING_COMPLEXITY) == set(SEARCH_ALGORITHMS)


def test_every_notation_is_known_to_the_growth_chart():
    for table in (SORTING_COMPLEXITY, SEARCHING_COMPLEXITY):
        for info in table.values():
            for notation in (info.best, info.average, info.worst, info.space):
                assert notation in GROWTH_FUNCTIONS, (info.name, notation)


def test_best_case_is_never_worse_than_worst_case():
    order = list(GROWTH_FUNCTIONS)  # O(1) ... O(n²), cheapest first
    for table in (SORTING_COMPLEXITY, SEARCHING_COMPLEXITY):
        for info in table.values():
            assert order.index(info.best) <= order.index(info.average) <= order.index(info.worst)


@pytest.mark.parametrize("name, best, average, worst, space", [
    ("Bubble Sort", "O(n)", "O(n²)", "O(n²)", "O(1)"),
    ("Insertion Sort", "O(n)", "O(n²)", "O(n²)", "O(1)"),
    ("Merge Sort", "O(n log n)", "O(n log n)", "O(n log n)", "O(n)"),
    ("Quick Sort", "O(n log n)", "O(n log n)", "O(n²)", "O(log n)"),
    ("Heap Sort", "O(n log n)", "O(n log n)", "O(n log n)", "O(1)"),
])
def test_well_known_sorting_entries(name, best, average, worst, space):
    info = SORTING_COMPLEXITY[name]
    assert (info.best, info.average, info.worst, info.space) == (best, average, worst, space)


def test_stability_flags():
    stable = {n for n, i in SORTING_COMPLEXITY.items() if i.stable}
    assert stable == {"Bubble Sort", "Insertion Sort", "Merge Sort"}


def test_growth_curves_order_at_large_n():
    sizes = [64]
    values = {name: growth_curve(name, sizes)[0] for name in GROWTH_FUNCTIONS}
    assert (values["O(1)"] < values["O(log n)"] < values["O(n)"]
            < values["O(n log n)"] < values["O(n²)"])


def test_growth_curve_values():
    assert growth_curve("O(n)", [2, 10]) == [2.0, 10.0]
    assert growth_curve("O(n²)", [3]) == [9.0]
    assert growth_curve("O(log n)", [8]) == [3.0]


def test_growth_curve_errors():
    with pytest.raises(ValueError, match="Unknown notation"):
        growth_curve("O(2^n)", [4])
    with pytest.raises(ValueError, match="at least 2"):
        growth_curve("O(n)", [1])


def test_algorithm_rows_shape():
    rows = algorithm_rows(SORTING_COMPLEXITY)
    assert len(rows) == 6
    assert set(rows[0]) == {"Algorithm", "Best", "Average", "Worst",
                            "Auxiliary space", "Stable"}
    assert "Stable" not in algorithm_rows(SEARCHING_COMPLEXITY)[0]


def test_structure_rows():
    rows = structure_rows("Hash Table")
    assert {"Operation", "Average", "Worst"} == set(rows[0])
    assert structure_rows("Binary Search Tree")[0]["Worst"] == "O(n)"
    with pytest.raises(ValueError, match="Unknown structure"):
        structure_rows("Trie")


def test_every_structure_has_operations():
    assert set(STRUCTURE_COMPLEXITY) == {
        "Stack", "Queue", "Singly Linked List", "Binary Search Tree", "Hash Table"}
    assert all(STRUCTURE_COMPLEXITY.values())
