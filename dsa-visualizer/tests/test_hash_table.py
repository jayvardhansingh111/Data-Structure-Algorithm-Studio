"""Tests for data_structures/hash_table.py."""

import pytest

from data_structures.hash_table import HashTable


def test_empty_table():
    table = HashTable()
    assert len(table) == 0 and table.items() == []
    assert "x" not in table


def test_put_and_get():
    table = HashTable()
    table.put("apple", 1)
    table.put(42, "answer")
    assert table.get("apple") == 1
    assert table.get(42) == "answer"
    assert len(table) == 2


def test_put_existing_key_updates_value():
    table = HashTable()
    table.put("k", 1)
    table.put("k", 2)
    assert table.get("k") == 2 and len(table) == 1


def test_get_missing_key_raises():
    with pytest.raises(KeyError, match="not found"):
        HashTable().get("nope")


def test_delete_missing_key_raises():
    table = HashTable()
    table.put("a", 1)
    with pytest.raises(KeyError):
        table.delete("b")
    assert len(table) == 1


def test_delete_removes_key():
    table = HashTable()
    table.put("a", 1)
    table.delete("a")
    assert "a" not in table and len(table) == 0


def test_hash_is_deterministic_and_non_negative():
    assert HashTable.hash_code("abc") == HashTable.hash_code("abc")
    assert HashTable.hash_code(-7) == 7


@pytest.mark.parametrize("bad_key", [1.5, None, (1, 2), True, ["a"]])
def test_invalid_keys_raise_type_error(bad_key):
    table = HashTable()
    with pytest.raises(TypeError):
        table.put(bad_key, 1)
    with pytest.raises(TypeError):
        table.get(bad_key)


@pytest.mark.parametrize("capacity", [0, -3, 2.5, "8", True])
def test_invalid_capacity_raises(capacity):
    with pytest.raises(ValueError):
        HashTable(capacity=capacity)


def test_collisions_use_separate_chaining():
    table = HashTable(capacity=4, auto_resize=False)
    for key in (1, 5, 9, 13):  # all land in bucket 1
        table.put(key, f"v{key}")
    assert len(table.buckets()[1]) == 4
    assert table.collision_count() == 3
    assert [table.get(key) for key in (1, 5, 9, 13)] == ["v1", "v5", "v9", "v13"]


def test_delete_one_of_colliding_keys_keeps_others():
    table = HashTable(capacity=1, auto_resize=False)
    for key in ("a", "b", "c"):
        table.put(key, key.upper())
    table.delete("b")
    assert table.get("a") == "A" and table.get("c") == "C"
    assert "b" not in table
    assert table.collision_count() == 1


def test_update_inside_a_collision_chain():
    table = HashTable(capacity=1, auto_resize=False)
    table.put(1, "x")
    table.put(2, "y")
    table.put(2, "z")
    assert table.get(2) == "z" and len(table) == 2


def test_fixed_size_table_never_resizes():
    table = HashTable(capacity=2, auto_resize=False)
    for key in range(20):
        table.put(key, key)
    assert table.capacity == 2 and len(table) == 20


def test_auto_resize_keeps_all_data():
    table = HashTable(capacity=2)
    for key in range(50):
        table.put(key, key * 10)
    assert table.capacity > 2
    assert table.load_factor <= HashTable.MAX_LOAD_FACTOR
    assert all(table.get(key) == key * 10 for key in range(50))
    assert len(table) == 50


def test_buckets_returns_a_copy():
    table = HashTable(capacity=2, auto_resize=False)
    table.put(1, "a")
    table.buckets()[1].clear()
    assert table.get(1) == "a"
