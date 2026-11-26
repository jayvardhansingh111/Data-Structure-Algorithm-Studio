"""Stack: a Last-In, First-Out (LIFO) collection."""

from __future__ import annotations

from typing import Any, Iterator


class EmptyStackError(Exception):
    """Raised when pop() or peek() is called on an empty stack."""


class Stack:
    """A LIFO stack. The top of the stack is the end of the internal list."""

    def __init__(self) -> None:
        self._items: list[Any] = []

    def push(self, value: Any) -> None:
        """Place ``value`` on top of the stack."""
        self._items.append(value)

    def pop(self) -> Any:
        """Remove and return the top value.

        Raises:
            EmptyStackError: if the stack is empty.
        """
        if self.is_empty():
            raise EmptyStackError("Cannot pop from an empty stack.")
        return self._items.pop()

    def peek(self) -> Any:
        """Return the top value without removing it.

        Raises:
            EmptyStackError: if the stack is empty.
        """
        if self.is_empty():
            raise EmptyStackError("Cannot peek into an empty stack.")
        return self._items[-1]

    def is_empty(self) -> bool:
        """Return True if the stack holds no values."""
        return not self._items

    def to_list(self) -> list[Any]:
        """Return contents from bottom to top (a copy)."""
        return list(self._items)

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[Any]:
        """Iterate from top to bottom, the order values would be popped."""
        return iter(reversed(self._items))

    def __repr__(self) -> str:
        return f"Stack(bottom->top={self._items})"
