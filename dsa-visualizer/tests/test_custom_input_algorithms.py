"""Custom input must reach the algorithms unchanged (no Streamlit needed)."""

import pytest

from algorithms.searching import binary_search, linear_search
from algorithms.sorting import SORTING_ALGORITHMS, sort_with_stats
from algorithms.validation import is_sorted
from data_structures.binary_search_tree import BinarySearchTree
from data_structures.hash_table import HashTable
from data_structures.linked_list import LinkedList
from data_structures.queue import EmptyQueueError, Queue
from data_structures.stack import EmptyStackError, Stack
from utils.inputs import parse_number_list, parse_value

CUSTOM = "45, 12, 89, 23, 7, 56, -4, 0, 12"


@pytest.mark.parametrize("algorithm", list(SORTING_ALGORITHMS))
def test_every_sort_runs_on_the_exact_custom_input(algorithm):
    data = parse_number_list(CUSTOM)
    original = list(data)
    result = sort_with_stats(algorithm, data)
    assert data == original  # input untouched
    assert result.array == [-4, 0, 7, 12, 12, 23, 45, 56, 89]


def test_linear_search_uses_the_unsorted_input_as_is():
    data = parse_number_list(CUSTOM)
    assert linear_search(data, 23).index == 3
    assert linear_search(data, 1000).index in (None, -1)


def test_binary_search_needs_sorted_input_and_a_sorted_copy_leaves_the_original():
    data = parse_number_list(CUSTOM)
    assert not is_sorted(data)
    copy = sort_with_stats("Merge Sort", data).array
    assert is_sorted(copy) and data == parse_number_list(CUSTOM)
    assert binary_search(copy, 56).index == copy.index(56)


def test_custom_stack_and_queue_values():
    stack, queue = Stack(), Queue()
    for text in ("7", "-2", "hello"):
        stack.push(parse_value(text))
        queue.enqueue(parse_value(text))
    assert stack.peek() == "hello" and stack.pop() == "hello" and stack.to_list() == [7, -2]
    assert queue.peek() == 7 and queue.dequeue() == 7 and queue.to_list() == [-2, "hello"]
    with pytest.raises(EmptyStackError):
        Stack().pop()
    with pytest.raises(EmptyQueueError):
        Queue().dequeue()


def test_custom_linked_list_tree_and_hash_table():
    linked_list = LinkedList()
    for value in (3, 1, 2):
        linked_list.insert_at_end(value)
    assert linked_list.search(2) == 2
    linked_list.delete_by_value(1)
    assert linked_list.to_list() == [3, 2]

    tree = BinarySearchTree()
    for key in parse_number_list("8, 3, 10, 1, 6"):
        tree.insert(key)
    assert tree.search_path(6) == [8, 3, 6]
    tree.delete(3)
    assert tree.inorder() == [1, 6, 8, 10]

    table = HashTable(8, False)
    table.put("apple", 1)
    table.put(9, "nine")
    assert table.get("apple") == 1
    table.delete("apple")
    assert "apple" not in table
