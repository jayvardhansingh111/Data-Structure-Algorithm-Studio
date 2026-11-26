"""Tests for algorithms/searching.py."""

import pytest

from algorithms.searching import (
    binary_search,
    binary_search_steps,
    linear_search,
    linear_search_steps,
)


@pytest.mark.parametrize("search", [linear_search, binary_search])
class TestBothSearches:
    def test_empty_array(self, search):
        result = search([], 5)
        assert (result.found, result.index, result.comparisons) == (False, None, 0)

    def test_single_element_found(self, search):
        assert search([5], 5).index == 0

    def test_single_element_missing(self, search):
        assert search([5], 4).found is False

    def test_finds_every_element(self, search):
        data = [-4, -1, 0, 3, 8, 12, 20]
        for expected_index, value in enumerate(data):
            assert search(data, value).index == expected_index

    def test_missing_target(self, search):
        result = search([1, 3, 5, 7], 4)
        assert result.found is False and result.index is None

    def test_target_below_and_above_range(self, search):
        assert search([1, 2, 3], 0).found is False
        assert search([1, 2, 3], 99).found is False

    def test_invalid_target_raises(self, search):
        with pytest.raises(TypeError):
            search([1, 2, 3], "2")

    def test_invalid_array_raises(self, search):
        with pytest.raises(TypeError):
            search([1, "x"], 1)


def test_linear_search_returns_first_duplicate():
    assert linear_search([4, 2, 4, 4], 4).index == 0


def test_linear_search_counts_comparisons():
    assert linear_search([9, 8, 7, 6], 7).comparisons == 3
    assert linear_search([9, 8, 7, 6], 1).comparisons == 4


def test_linear_search_works_on_unsorted_data():
    assert linear_search([5, 1, 4], 4).index == 2


def test_binary_search_with_duplicates_returns_a_valid_index():
    data = [1, 2, 2, 2, 3]
    assert data[binary_search(data, 2).index] == 2


def test_binary_search_is_logarithmic():
    data = list(range(1024))
    assert binary_search(data, 1023).comparisons <= 11  # log2(1024) + 1


def test_binary_search_rejects_unsorted_input():
    with pytest.raises(ValueError, match="sorted"):
        binary_search([3, 1, 2], 1)


def test_binary_steps_track_range():
    steps = list(binary_search_steps([1, 3, 5, 7, 9], 9))
    assert steps[0].low == 0 and steps[0].high == 4
    assert steps[-1].action == "found"


def test_linear_steps_end_with_not_found():
    steps = list(linear_search_steps([1, 2], 3))
    assert [s.action for s in steps] == ["check", "check", "not_found"]
