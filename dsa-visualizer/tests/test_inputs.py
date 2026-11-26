"""Tests for utils/inputs.py."""

import pytest

from utils.inputs import (
    InputError,
    parse_number,
    parse_number_list,
    parse_value,
    random_array,
)


@pytest.mark.parametrize("text, expected", [
    ("5", 5), ("-3", -3), ("+7", 7), ("  42  ", 42),
    ("2.5", 2.5), ("-0.5", -0.5), ("1e3", 1000.0),
])
def test_parse_number_valid(text, expected):
    result = parse_number(text)
    assert result == expected and type(result) is type(expected)


@pytest.mark.parametrize("text", ["", "   ", "abc", "1,5", "nan", "inf", "-inf", "1_000", "--3"])
def test_parse_number_invalid(text):
    with pytest.raises(InputError):
        parse_number(text)


def test_parse_number_rejects_non_strings():
    with pytest.raises(InputError):
        parse_number(None)


def test_parse_number_list_separators():
    assert parse_number_list("5, 3  8;1,\n9") == [5, 3, 8, 1, 9]
    assert parse_number_list("1.5 -2 3") == [1.5, -2, 3]
    assert parse_number_list("7") == [7]


def test_parse_number_list_errors_name_the_bad_item():
    with pytest.raises(InputError, match=r"Item 2 \('abc'\)"):
        parse_number_list("1, abc, 3")
    with pytest.raises(InputError, match="at least one"):
        parse_number_list("  , ; ")
    with pytest.raises(InputError, match="at most 3"):
        parse_number_list("1 2 3 4", max_items=3)


def test_parse_value_prefers_numbers_then_text():
    assert parse_value("12") == 12
    assert parse_value("1.5") == 1.5
    assert parse_value(" apple ") == "apple"
    assert parse_value("nan") == "nan"
    assert parse_value("12abc") == "12abc"


def test_parse_value_rejects_empty():
    with pytest.raises(InputError):
        parse_value("   ")


def test_random_array():
    values = random_array(20, 5, 9, seed=1)
    assert len(values) == 20 and all(5 <= v <= 9 for v in values)
    assert random_array(10, seed=3) == random_array(10, seed=3)
    assert all(isinstance(v, int) for v in values)


@pytest.mark.parametrize("size", [0, -1, 2.5, True])
def test_random_array_bad_size(size):
    with pytest.raises(ValueError):
        random_array(size)


def test_random_array_bad_range():
    with pytest.raises(ValueError):
        random_array(3, low=9, high=1)


# ------------------------------------------------- custom input (brief section 11.1)
from utils.inputs import EXAMPLE_ARRAY, parse_size_list  # noqa: E402


def test_example_array_parses_back_unchanged():
    text = ", ".join(str(n) for n in EXAMPLE_ARRAY)
    assert parse_number_list(text) == list(EXAMPLE_ARRAY)


def test_negative_zero_and_duplicates_are_kept_exactly():
    assert parse_number_list("-3, 0, 5, 5, -3") == [-3, 0, 5, 5, -3]


@pytest.mark.parametrize("text", ["1,,3", ",1,2", "1, ,2", "1;;2"])
def test_missing_value_between_separators(text):
    with pytest.raises(InputError, match="missing"):
        parse_number_list(text)


def test_single_trailing_comma_is_allowed():
    assert parse_number_list("1, 2, 3,") == [1, 2, 3]


@pytest.mark.parametrize("text", ["", "   ", ",", " ; "])
def test_empty_input_is_rejected(text):
    with pytest.raises(InputError, match="at least one"):
        parse_number_list(text)


@pytest.mark.parametrize("text", ["1, two, 3", "1, 2x", "#", "1, $5", "1.2.3"])
def test_invalid_characters_are_rejected(text):
    with pytest.raises(InputError):
        parse_number_list(text)


def test_extremely_large_input_is_rejected_quickly():
    with pytest.raises(InputError, match="at most 50"):
        parse_number_list(",".join(["1"] * 100_000))


def test_parsing_returns_a_new_list_each_time():
    first = parse_number_list("3, 1, 2")
    first.sort()
    assert parse_number_list("3, 1, 2") == [3, 1, 2]


def test_parse_size_list():
    assert parse_size_list("", 2000) == [] and parse_size_list("  ", 2000) == []
    assert parse_size_list("100, 10, 100", 2000) == [100, 10]


@pytest.mark.parametrize("text", ["0", "-5", "2001", "1.5", "abc"])
def test_parse_size_list_rejects_bad_sizes(text):
    with pytest.raises(InputError):
        parse_size_list(text, max_size=2000)
