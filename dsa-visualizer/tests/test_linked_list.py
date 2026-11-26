"""Tests for data_structures/linked_list.py."""

import pytest

from data_structures.linked_list import LinkedList


def build(*values):
    linked_list = LinkedList()
    for value in values:
        linked_list.insert_at_end(value)
    return linked_list


def test_empty_list():
    linked_list = LinkedList()
    assert len(linked_list) == 0
    assert linked_list.to_list() == []
    assert linked_list.search(1) is None


def test_insert_at_beginning():
    linked_list = build(2, 3)
    linked_list.insert_at_beginning(1)
    assert linked_list.to_list() == [1, 2, 3]


def test_insert_at_end_on_empty_list():
    linked_list = LinkedList()
    linked_list.insert_at_end(5)
    assert linked_list.to_list() == [5]


def test_insert_at_position_front_middle_end():
    linked_list = build(1, 3)
    linked_list.insert_at_position(1, 2)   # middle
    linked_list.insert_at_position(0, 0)   # front
    linked_list.insert_at_position(4, 4)   # end (== len)
    assert linked_list.to_list() == [0, 1, 2, 3, 4]
    assert len(linked_list) == 5


def test_insert_at_position_on_empty_list():
    linked_list = LinkedList()
    linked_list.insert_at_position(0, "x")
    assert linked_list.to_list() == ["x"]


@pytest.mark.parametrize("position", [-1, 3, 100])
def test_insert_at_invalid_position_raises(position):
    linked_list = build(1, 2)
    with pytest.raises(IndexError):
        linked_list.insert_at_position(position, 9)
    assert linked_list.to_list() == [1, 2]  # unchanged


def test_insert_at_non_integer_position_raises():
    with pytest.raises(TypeError):
        build(1).insert_at_position("1", 9)


def test_delete_head_middle_tail():
    linked_list = build(1, 2, 3, 4)
    linked_list.delete_by_value(1)
    linked_list.delete_by_value(3)
    linked_list.delete_by_value(4)
    assert linked_list.to_list() == [2]
    assert len(linked_list) == 1


def test_delete_only_element():
    linked_list = build(1)
    linked_list.delete_by_value(1)
    assert linked_list.head is None and len(linked_list) == 0


def test_delete_removes_only_first_duplicate():
    linked_list = build(1, 2, 1)
    linked_list.delete_by_value(1)
    assert linked_list.to_list() == [2, 1]


def test_delete_missing_value_raises():
    with pytest.raises(ValueError, match="not found"):
        build(1, 2).delete_by_value(9)


def test_delete_from_empty_list_raises():
    with pytest.raises(ValueError, match="empty"):
        LinkedList().delete_by_value(1)


def test_search_returns_first_index():
    linked_list = build("a", "b", "a")
    assert linked_list.search("a") == 0
    assert linked_list.search("b") == 1
    assert linked_list.search("z") is None


def test_tail_still_reachable_after_operations():
    linked_list = build(1, 2, 3)
    linked_list.delete_by_value(3)
    linked_list.insert_at_end(4)
    assert linked_list.to_list() == [1, 2, 4]
