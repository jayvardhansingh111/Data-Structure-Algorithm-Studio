"""Tests for data_structures/queue.py."""

import pytest

from data_structures.queue import EmptyQueueError, Queue


def test_new_queue_is_empty():
    queue = Queue()
    assert queue.is_empty() and len(queue) == 0


def test_dequeue_on_empty_raises():
    with pytest.raises(EmptyQueueError, match="empty"):
        Queue().dequeue()


def test_peek_on_empty_raises():
    with pytest.raises(EmptyQueueError):
        Queue().peek()


def test_fifo_order():
    queue = Queue()
    for value in (1, 2, 3):
        queue.enqueue(value)
    assert [queue.dequeue(), queue.dequeue(), queue.dequeue()] == [1, 2, 3]


def test_peek_returns_front_without_removing():
    queue = Queue()
    queue.enqueue("a")
    queue.enqueue("b")
    assert queue.peek() == "a"
    assert len(queue) == 2


def test_queue_is_reusable_after_becoming_empty():
    queue = Queue()
    queue.enqueue(1)
    queue.dequeue()
    assert queue.is_empty()
    queue.enqueue(2)  # tail pointer must have been reset correctly
    assert queue.to_list() == [2]
    assert queue.dequeue() == 2


def test_interleaved_operations():
    queue = Queue()
    queue.enqueue(1)
    queue.enqueue(2)
    assert queue.dequeue() == 1
    queue.enqueue(3)
    assert queue.to_list() == [2, 3]


def test_to_list_is_front_to_back():
    queue = Queue()
    for value in "abc":
        queue.enqueue(value)
    assert queue.to_list() == ["a", "b", "c"]
