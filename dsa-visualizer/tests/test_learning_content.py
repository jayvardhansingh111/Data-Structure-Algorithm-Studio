"""Tests for ui/learning_content.py: completeness and correctness of examples."""

from pathlib import Path

import pytest

from algorithms.searching import SEARCH_ALGORITHMS, binary_search, linear_search
from algorithms.sorting import SORTING_ALGORITHMS, sort_with_stats
from data_structures.binary_search_tree import BinarySearchTree
from data_structures.hash_table import HashTable
from data_structures.linked_list import LinkedList
from data_structures.queue import Queue
from data_structures.stack import Stack
from ui.learning_content import CATEGORIES, SEARCHING, SORTING, STRUCTURES, TOPICS
from utils.complexity import (
    SEARCHING_COMPLEXITY,
    SORTING_COMPLEXITY,
    STRUCTURE_COMPLEXITY,
)

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = ("todo", "tbd", "fixme", "lorem", "placeholder")


def test_topics_cover_every_implemented_algorithm_and_structure():
    assert set(CATEGORIES[SORTING]) == set(SORTING_ALGORITHMS)
    assert set(CATEGORIES[SEARCHING]) == set(SEARCH_ALGORITHMS)
    assert set(CATEGORIES[STRUCTURES]) == set(STRUCTURE_COMPLEXITY)


def test_every_topic_belongs_to_exactly_one_category():
    listed = [name for names in CATEGORIES.values() for name in names]
    assert sorted(listed) == sorted(TOPICS) and len(listed) == len(set(listed))


@pytest.mark.parametrize("name", list(TOPICS))
def test_topic_has_every_required_section(name):
    topic = TOPICS[name]
    assert len(topic.definition) >= 40
    assert len(topic.steps) >= 3 and all(step.strip() for step in topic.steps)
    assert topic.example.strip()
    assert len(topic.pseudocode.splitlines()) >= 3
    assert len(topic.applications) >= 3 and all(a.strip() for a in topic.applications)
    assert len(topic.interview) >= 3
    for question, answer in topic.interview:
        assert question.endswith("?") and len(answer) >= 20


@pytest.mark.parametrize("name", list(TOPICS))
def test_topic_has_no_placeholder_text(name):
    topic = TOPICS[name]
    text = " ".join([topic.definition, topic.example, topic.pseudocode, *topic.steps,
                     *topic.applications, *(q + a for q, a in topic.interview)]).lower()
    assert not any(word in text for word in FORBIDDEN)


@pytest.mark.parametrize("name", list(TOPICS))
def test_source_file_exists(name):
    path = TOPICS[name].source.split(":")[0].strip()
    assert (ROOT / path).is_file(), path


@pytest.mark.parametrize("name", list(TOPICS))
def test_topic_has_complexity_data(name):
    topic = TOPICS[name]
    table = {SORTING: SORTING_COMPLEXITY, SEARCHING: SEARCHING_COMPLEXITY,
             STRUCTURES: STRUCTURE_COMPLEXITY}[topic.category]
    assert name in table


# ----------------------------------------------- examples match the real code
@pytest.mark.parametrize("name", CATEGORIES[SORTING])
def test_sorting_examples_match_the_implementation(name):
    topic = TOPICS[name]
    result = sort_with_stats(name, list(topic.example_input))
    assert result.array == list(topic.example_output)
    assert str(list(topic.example_output)) in topic.example


def test_bubble_sort_example_quotes_the_real_operation_counts():
    result = sort_with_stats("Bubble Sort", [5, 2, 4, 1])
    expected = f"{result.comparisons} comparisons, {result.swaps} swaps"
    assert expected in TOPICS["Bubble Sort"].example


@pytest.mark.parametrize("name, search", [("Linear Search", linear_search),
                                          ("Binary Search", binary_search)])
def test_search_examples_match_the_implementation(name, search):
    topic = TOPICS[name]
    result = search(list(topic.example_input), topic.example_target)
    assert result.index == topic.example_output
    assert f"index {result.index} after {result.comparisons} comparisons" in topic.example


def test_stack_example():
    stack = Stack()
    for value in (1, 2, 3):
        stack.push(value)
    assert stack.to_list() == [1, 2, 3]
    assert stack.pop() == 3 and stack.peek() == 2 and stack.to_list() == [1, 2]
    example = TOPICS["Stack"].example
    assert "pop() returns 3" in example and "peek() returns 2" in example


def test_queue_example():
    queue = Queue()
    for value in "ABC":
        queue.enqueue(value)
    assert queue.dequeue() == "A" and queue.peek() == "B"
    assert queue.to_list() == ["B", "C"]
    example = TOPICS["Queue"].example
    assert "dequeue() returns A" in example and "peek() returns B" in example


def test_linked_list_example():
    linked_list = LinkedList()
    for value in (1, 2, 3):
        linked_list.insert_at_end(value)
    linked_list.insert_at_beginning(0)
    assert linked_list.to_list() == [0, 1, 2, 3]
    linked_list.insert_at_position(2, 9)
    assert linked_list.to_list() == [0, 1, 9, 2, 3]
    linked_list.delete_by_value(1)
    assert linked_list.to_list() == [0, 9, 2, 3]
    example = TOPICS["Singly Linked List"].example
    for line in ("0 → 1 → 2 → 3", "0 → 1 → 9 → 2 → 3", "0 → 9 → 2 → 3"):
        assert line in example


def test_binary_search_tree_example():
    tree = BinarySearchTree()
    for key in (5, 3, 8, 1, 4):
        tree.insert(key)
    assert (tree.root.key, tree.root.left.key, tree.root.right.key) == (5, 3, 8)
    assert (tree.root.left.left.key, tree.root.left.right.key) == (1, 4)
    example = TOPICS["Binary Search Tree"].example
    for traversal in (tree.inorder(), tree.preorder(), tree.postorder()):
        assert ", ".join(str(key) for key in traversal) in example


def test_hash_table_example():
    table = HashTable(capacity=4, auto_resize=False)
    for key in (1, 5, 2):
        table.put(key, key)
    assert table.bucket_index(1) == table.bucket_index(5) == 1
    assert table.bucket_index(2) == 2
    assert table.collision_count() == 1
    example = TOPICS["Hash Table"].example
    assert "(1 mod 4)" in example and "(5 mod 4)" in example
