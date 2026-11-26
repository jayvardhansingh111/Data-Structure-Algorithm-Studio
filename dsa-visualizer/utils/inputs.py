"""Parsing and validation of text typed into the UI (no Streamlit needed)."""

from __future__ import annotations

import math
import re

import numpy as np

_INTEGER = re.compile(r"[+-]?\d+")
_SEPARATORS = re.compile(r"[,;\s]+")
_EMPTY_SLOT = re.compile(r"(^\s*[,;])|([,;]\s*[,;])")

EXAMPLE_ARRAY = (45, 12, 89, 23, 7, 56)


class InputError(ValueError):
    """Raised when text typed by the user cannot be understood."""


def parse_number(text: str) -> int | float:
    """Convert text to an int (preferred) or a finite float.

    Raises:
        InputError: for empty text, non-numbers, NaN or infinity.
    """
    if not isinstance(text, str) or not text.strip():
        raise InputError("Please enter a number.")
    cleaned = text.strip()
    if _INTEGER.fullmatch(cleaned):
        return int(cleaned)
    try:
        if "_" in cleaned:
            raise ValueError
        value = float(cleaned)
    except ValueError:
        raise InputError(f"{cleaned!r} is not a valid number.") from None
    if not math.isfinite(value):
        raise InputError(f"{cleaned!r} is not a finite number.")
    return value


def parse_number_list(text: str, max_items: int = 50) -> list[int | float]:
    """Parse numbers separated by commas, semicolons or spaces.

    Raises:
        InputError: for no numbers, too many numbers, or any invalid item.
    """
    cleaned = str(text).strip()
    tokens = [token for token in _SEPARATORS.split(cleaned) if token]
    if not tokens:
        raise InputError("Enter at least one number, separated by commas.")
    if _EMPTY_SLOT.search(cleaned):
        raise InputError("A value is missing between two commas. "
                         "Remove the extra comma or type a number there.")
    if len(tokens) > max_items:
        raise InputError(
            f"Please enter at most {max_items} numbers (you entered {len(tokens)})."
        )
    numbers: list[int | float] = []
    for position, token in enumerate(tokens, start=1):
        try:
            numbers.append(parse_number(token))
        except InputError:
            raise InputError(f"Item {position} ({token!r}) is not a number.") from None
    return numbers


def parse_value(text: str) -> int | float | str:
    """Parse a stored value: a number if it looks like one, else plain text.

    Raises:
        InputError: for empty text.
    """
    if not isinstance(text, str) or not text.strip():
        raise InputError("Please enter a value.")
    cleaned = text.strip()
    try:
        return parse_number(cleaned)
    except InputError:
        return cleaned


def random_array(size: int, low: int = 1, high: int = 99,
                 seed: int | None = None) -> list[int]:
    """A list of ``size`` random integers between ``low`` and ``high`` inclusive."""
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        raise ValueError("size must be a positive integer.")
    if low > high:
        raise ValueError("low must not be greater than high.")
    return np.random.default_rng(seed).integers(low, high + 1, size).tolist()


def parse_size_list(text: str, max_size: int, max_items: int = 12) -> list[int]:
    """Parse benchmark input sizes: whole numbers from 1 to ``max_size``, any order.

    Blank text means "no custom sizes" and returns an empty list. Duplicates are removed.

    Raises:
        InputError: for non-integers, sizes outside 1..``max_size`` or too many sizes.
    """
    if not str(text).strip():
        return []
    values = parse_number_list(text, max_items)
    sizes: list[int] = []
    for value in values:
        if isinstance(value, float) or not 1 <= value <= max_size:
            raise InputError(f"Sizes must be whole numbers from 1 to {max_size}; "
                             f"{value:g} is not allowed.")
        if value not in sizes:
            sizes.append(value)
    return sizes
