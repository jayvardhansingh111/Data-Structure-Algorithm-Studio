"""Tests for data_structures/stack.py."""

import pytest

from data_structures.stack import EmptyStackError, Stack


def test_new_stack_is_empty():
    stack = Stack()
    assert stack.is_empty() and len(stack) == 0


def test_pop_on_empty_raises():
    with pytest.raises(EmptyStackError, match="empty"):
        Stack().pop()


def test_peek_on_empty_raises():
    with pytest.raises(EmptyStackError):
        Stack().peek()


def test_lifo_order():
    stack = Stack()
    for value in (1, 2, 3):
        stack.push(value)
    assert [stack.pop(), stack.pop(), stack.pop()] == [3, 2, 1]
    assert stack.is_empty()


def test_peek_does_not_remove():
    stack = Stack()
    stack.push("a")
    assert stack.peek() == "a"
    assert len(stack) == 1


def test_to_list_is_bottom_to_top_copy():
    stack = Stack()
    stack.push(1)
    stack.push(2)
    snapshot = stack.to_list()
    snapshot.append(99)
    assert stack.to_list() == [1, 2]


def test_iteration_is_top_to_bottom():
    stack = Stack()
    for value in (1, 2, 3):
        stack.push(value)
    assert list(stack) == [3, 2, 1]


def test_can_store_none_and_mixed_types():
    stack = Stack()
    stack.push(None)
    stack.push("x")
    assert stack.pop() == "x"
    assert stack.pop() is None
    assert stack.is_empty()
