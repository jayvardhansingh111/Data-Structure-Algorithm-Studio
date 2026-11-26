"""Queue: a First-In, First-Out (FIFO) collection.

Built on a singly linked list with head and tail pointers so that both
enqueue and dequeue are O(1). (``list.pop(0)`` would be O(n).)
"""

from __future__ import annotations

from typing import Any, Iterator


class EmptyQueueError(Exception):
    """Raised when dequeue() or peek() is called on an empty queue."""


class _Node:
    """A single link in the queue's chain."""

    def __init__(self, value: Any) -> None:
        self.value = value
        self.next: _Node | None = None


class Queue:
    """A FIFO queue. Values leave in the order they arrived."""

    def __init__(self) -> None:
        self._head: _Node | None = None  # front: next to leave
        self._tail: _Node | None = None  # back: most recent arrival
        self._size = 0

    def enqueue(self, value: Any) -> None:
        """Add ``value`` to the back of the queue."""
        node = _Node(value)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def dequeue(self) -> Any:
        """Remove and return the front value.

        Raises:
            EmptyQueueError: if the queue is empty.
        """
        if self._head is None:
            raise EmptyQueueError("Cannot dequeue from an empty queue.")
        node = self._head
        self._head = node.next
        if self._head is None:  # queue became empty
            self._tail = None
        self._size -= 1
        return node.value

    def peek(self) -> Any:
        """Return the front value without removing it.

        Raises:
            EmptyQueueError: if the queue is empty.
        """
        if self._head is None:
            raise EmptyQueueError("Cannot peek into an empty queue.")
        return self._head.value

    def is_empty(self) -> bool:
        """Return True if the queue holds no values."""
        return self._size == 0

    def to_list(self) -> list[Any]:
        """Return contents from front to back (a copy)."""
        return list(self)

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        node = self._head
        while node is not None:
            yield node.value
            node = node.next

    def __repr__(self) -> str:
        return f"Queue(front->back={self.to_list()})"
