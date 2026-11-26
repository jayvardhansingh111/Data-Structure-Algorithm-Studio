"""Hash table using separate chaining to handle collisions.

Each bucket holds a list of (key, value) pairs. Keys that hash to the same
bucket are simply stored together in that bucket's list.

A deterministic hash is used (instead of Python's built-in ``hash``, which
is randomized per run for strings) so that demos are reproducible.
"""

from __future__ import annotations

from typing import Any

Key = int | str


class HashTable:
    """A hash table for int and str keys.

    Args:
        capacity: initial number of buckets (at least 1).
        auto_resize: if True, double the capacity when the load factor
            exceeds 0.75. Set False to keep a fixed size, which makes
            collisions easy to demonstrate.
    """

    MAX_LOAD_FACTOR = 0.75

    def __init__(self, capacity: int = 8, auto_resize: bool = True) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
            raise ValueError("capacity must be an integer of at least 1.")
        self._buckets: list[list[tuple[Key, Any]]] = [[] for _ in range(capacity)]
        self._size = 0
        self.auto_resize = auto_resize

    @staticmethod
    def _validate_key(key: object) -> None:
        if isinstance(key, bool) or not isinstance(key, (int, str)):
            raise TypeError(f"Keys must be int or str, got {key!r}")

    @staticmethod
    def hash_code(key: Key) -> int:
        """Deterministic non-negative hash code for an int or str key."""
        HashTable._validate_key(key)
        if isinstance(key, int):
            return abs(key)
        code = 0
        for char in key:
            code = (code * 31 + ord(char)) % (2**32)
        return code

    @property
    def capacity(self) -> int:
        """Current number of buckets."""
        return len(self._buckets)

    def bucket_index(self, key: Key) -> int:
        """Return the bucket this key belongs in."""
        return self.hash_code(key) % self.capacity

    def put(self, key: Key, value: Any) -> None:
        """Insert a pair, or update the value if the key already exists."""
        bucket = self._buckets[self.bucket_index(key)]
        for position, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket[position] = (key, value)
                return
        bucket.append((key, value))
        self._size += 1
        if self.auto_resize and self.load_factor > self.MAX_LOAD_FACTOR:
            self._resize(self.capacity * 2)

    def get(self, key: Key) -> Any:
        """Return the value stored for ``key``.

        Raises:
            KeyError: if the key is missing.
        """
        for existing_key, value in self._buckets[self.bucket_index(key)]:
            if existing_key == key:
                return value
        raise KeyError(f"Key {key!r} not found in the hash table.")

    def delete(self, key: Key) -> None:
        """Remove ``key``.

        Raises:
            KeyError: if the key is missing.
        """
        bucket = self._buckets[self.bucket_index(key)]
        for position, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                del bucket[position]
                self._size -= 1
                return
        raise KeyError(f"Key {key!r} not found in the hash table.")

    def _resize(self, new_capacity: int) -> None:
        """Rebuild with more buckets, re-hashing every pair."""
        old_pairs = self.items()
        self._buckets = [[] for _ in range(new_capacity)]
        for key, value in old_pairs:
            self._buckets[self.bucket_index(key)].append((key, value))

    @property
    def load_factor(self) -> float:
        """Stored pairs divided by bucket count."""
        return self._size / self.capacity

    def collision_count(self) -> int:
        """Pairs sharing a bucket with an earlier pair."""
        return sum(max(0, len(bucket) - 1) for bucket in self._buckets)

    def buckets(self) -> list[list[tuple[Key, Any]]]:
        """Copy of all buckets, for visualization."""
        return [list(bucket) for bucket in self._buckets]

    def items(self) -> list[tuple[Key, Any]]:
        """All (key, value) pairs, bucket by bucket."""
        return [pair for bucket in self._buckets for pair in bucket]

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: Key) -> bool:
        try:
            self.get(key)
        except KeyError:
            return False
        return True
