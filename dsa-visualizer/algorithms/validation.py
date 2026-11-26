"""Input validation helpers shared by the algorithm modules."""

from __future__ import annotations

from numbers import Real
from typing import Sequence

Number = int | float


def validate_array(data: object) -> list[Number]:
    """Return a copy of ``data`` as a list after checking it holds only numbers.

    Raises:
        TypeError: if ``data`` is not a list/tuple or contains a non-number.
    """
    if isinstance(data, (str, bytes)) or not isinstance(data, Sequence):
        raise TypeError("Input must be a list or tuple of numbers.")
    for position, value in enumerate(data):
        if isinstance(value, bool) or not isinstance(value, Real):
            raise TypeError(
                f"Element at index {position} is not a number: {value!r}"
            )
    return list(data)


def validate_number(value: object, name: str = "value") -> Number:
    """Check that ``value`` is a real number (bool is rejected)."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{name} must be a number, got {value!r}")
    return value  # type: ignore[return-value]


def is_sorted(data: Sequence[Number]) -> bool:
    """Return True if ``data`` is in non-decreasing order."""
    return all(data[i] <= data[i + 1] for i in range(len(data) - 1))
