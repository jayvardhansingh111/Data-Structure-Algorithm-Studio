"""Singly linked list: nodes chained together by ``next`` pointers."""

from __future__ import annotations

from typing import Any, Iterator


class Node:
    """One node: a value plus a pointer to the next node (or None)."""

    def __init__(self, value: Any, next_node: Node | None = None) -> None:
        self.value = value
        self.next = next_node


class LinkedList:
    """A singly linked list that tracks its head and size."""

    def __init__(self) -> None:
        self.head: Node | None = None
        self._size = 0

    def insert_at_beginning(self, value: Any) -> None:
        """Insert ``value`` as the new head. O(1)."""
        self.head = Node(value, self.head)
        self._size += 1

    def insert_at_end(self, value: Any) -> None:
        """Insert ``value`` after the last node. O(n): must walk to the end."""
        new_node = Node(value)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next is not None:
                current = current.next
            current.next = new_node
        self._size += 1

    def insert_at_position(self, position: int, value: Any) -> None:
        """Insert ``value`` so that it ends up at index ``position``.

        Valid positions are 0 (front) through ``len(self)`` (end).

        Raises:
            IndexError: if ``position`` is outside that range.
        """
        if isinstance(position, bool) or not isinstance(position, int):
            raise TypeError("position must be an integer.")
        if position < 0 or position > self._size:
            raise IndexError(
                f"Position {position} is out of range for a list of "
                f"size {self._size} (valid: 0 to {self._size})."
            )
        if position == 0:
            self.insert_at_beginning(value)
            return
        previous = self.head
        for _ in range(position - 1):
            previous = previous.next  # type: ignore[union-attr]
        previous.next = Node(value, previous.next)  # type: ignore[union-attr]
        self._size += 1

    def delete_by_value(self, value: Any) -> None:
        """Remove the first node holding ``value``.

        Raises:
            ValueError: if the value is not in the list.
        """
        if self.head is None:
            raise ValueError(f"Cannot delete {value!r}: the list is empty.")
        if self.head.value == value:
            self.head = self.head.next
            self._size -= 1
            return
        previous = self.head
        while previous.next is not None:
            if previous.next.value == value:
                previous.next = previous.next.next  # skip over the node
                self._size -= 1
                return
            previous = previous.next
        raise ValueError(f"Value {value!r} not found in the list.")

    def search(self, value: Any) -> int | None:
        """Return the index of the first node holding ``value``, else None."""
        for index, current_value in enumerate(self):
            if current_value == value:
                return index
        return None

    def to_list(self) -> list[Any]:
        """Traverse head to tail and return the values (a copy)."""
        return list(self)

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        current = self.head
        while current is not None:
            yield current.value
            current = current.next

    def __repr__(self) -> str:
        return " -> ".join(repr(v) for v in self) + " -> None" if self.head else "None"
