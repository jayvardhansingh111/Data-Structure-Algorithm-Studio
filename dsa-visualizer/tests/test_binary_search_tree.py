"""Tests for data_structures/binary_search_tree.py."""

import random

import pytest

from data_structures.binary_search_tree import BinarySearchTree

#            8
#          /   \
#         3     10
#        / \      \
#       1   6      14
#          / \    /
#         4   7  13
KEYS = [8, 3, 10, 1, 6, 14, 4, 7, 13]


def build(keys=KEYS):
    tree = BinarySearchTree()
    for key in keys:
        tree.insert(key)
    return tree


def test_empty_tree():
    tree = BinarySearchTree()
    assert len(tree) == 0 and tree.height() == 0
    assert tree.inorder() == tree.preorder() == tree.postorder() == []
    assert tree.search(1) is False


def test_insert_and_search():
    tree = build()
    assert len(tree) == 9
    assert all(key in tree for key in KEYS)
    assert 99 not in tree


def test_duplicate_insert_raises_and_keeps_size():
    tree = build()
    with pytest.raises(ValueError, match="already exists"):
        tree.insert(6)
    assert len(tree) == 9


def test_invalid_key_raises():
    with pytest.raises(TypeError):
        BinarySearchTree().insert("5")


def test_traversals():
    tree = build()
    assert tree.inorder() == [1, 3, 4, 6, 7, 8, 10, 13, 14]
    assert tree.preorder() == [8, 3, 1, 6, 4, 7, 10, 14, 13]
    assert tree.postorder() == [1, 4, 7, 6, 3, 13, 14, 10, 8]


def test_height():
    assert build().height() == 4
    assert build([1]).height() == 1


def test_search_path():
    tree = build()
    assert tree.search_path(4) == [8, 3, 6, 4]
    assert tree.search_path(5) == [8, 3, 6, 4]  # ends without a match
    assert tree.search_path(5)[-1] != 5


def test_delete_leaf():
    tree = build()
    tree.delete(4)
    assert tree.inorder() == [1, 3, 6, 7, 8, 10, 13, 14]
    assert len(tree) == 8


def test_delete_node_with_one_child():
    tree = build()
    tree.delete(14)  # only child is 13
    assert tree.inorder() == [1, 3, 4, 6, 7, 8, 10, 13]
    assert tree.preorder() == [8, 3, 1, 6, 4, 7, 10, 13]


def test_delete_node_with_two_children():
    tree = build()
    tree.delete(3)  # successor is 4
    assert tree.inorder() == [1, 4, 6, 7, 8, 10, 13, 14]
    assert tree.preorder() == [8, 4, 1, 6, 7, 10, 14, 13]


def test_delete_root_with_two_children():
    tree = build()
    tree.delete(8)  # successor is 10, which has a right child
    assert tree.inorder() == [1, 3, 4, 6, 7, 10, 13, 14]
    assert tree.root.key == 10


def test_delete_when_successor_is_direct_right_child():
    tree = build([5, 2, 8, 9])
    tree.delete(5)  # successor 8 is the right child and has a right child
    assert tree.inorder() == [2, 8, 9]
    assert tree.root.key == 8


def test_delete_root_with_single_child_and_last_node():
    tree = build([5, 3])
    tree.delete(5)
    assert tree.root.key == 3
    tree.delete(3)
    assert tree.root is None and len(tree) == 0


def test_delete_missing_key_raises():
    tree = build()
    with pytest.raises(KeyError, match="not found"):
        tree.delete(99)
    with pytest.raises(KeyError):
        BinarySearchTree().delete(1)


def test_random_inserts_and_deletes_keep_bst_valid():
    rng = random.Random(7)
    keys = rng.sample(range(-200, 200), 120)
    tree = build(keys)
    assert tree.inorder() == sorted(keys)
    to_delete = rng.sample(keys, 60)
    for key in to_delete:
        tree.delete(key)
    remaining = sorted(set(keys) - set(to_delete))
    assert tree.inorder() == remaining
    assert len(tree) == len(remaining)


def test_skewed_tree_does_not_hit_recursion_limit():
    tree = build(range(3000))  # sorted inserts make a linked-list-shaped tree
    assert tree.height() == 3000
    assert tree.inorder() == list(range(3000))
    assert len(tree.postorder()) == 3000
    assert tree.search(2999) is True
