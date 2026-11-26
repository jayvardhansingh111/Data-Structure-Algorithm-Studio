"""Binary Search Tree (BST) with iterative operations.

Left subtree keys are smaller than a node's key; right subtree keys are
larger. Duplicate keys are rejected. Every operation is iterative, so a
badly unbalanced tree (e.g. keys inserted in sorted order) cannot hit
Python's recursion limit.
"""

from __future__ import annotations

from algorithms.validation import Number, validate_number


class TreeNode:
    """A BST node holding a key and links to two children."""

    def __init__(self, key: Number) -> None:
        self.key = key
        self.left: TreeNode | None = None
        self.right: TreeNode | None = None


class BinarySearchTree:
    """A binary search tree of numeric keys."""

    def __init__(self) -> None:
        self.root: TreeNode | None = None
        self._size = 0

    def insert(self, key: Number) -> None:
        """Insert ``key``.

        Raises:
            ValueError: if the key is already in the tree.
            TypeError: if the key is not a number.
        """
        validate_number(key, "key")
        new_node = TreeNode(key)
        if self.root is None:
            self.root = new_node
        else:
            current = self.root
            while True:
                if key == current.key:
                    raise ValueError(f"Key {key!r} already exists in the tree.")
                if key < current.key:
                    if current.left is None:
                        current.left = new_node
                        break
                    current = current.left
                else:
                    if current.right is None:
                        current.right = new_node
                        break
                    current = current.right
        self._size += 1

    def search(self, key: Number) -> bool:
        """Return True if ``key`` is in the tree."""
        return self.search_path(key)[-1:] == [key]

    def search_path(self, key: Number) -> list[Number]:
        """Return the keys visited while looking for ``key``.

        The last element equals ``key`` only if the search succeeded.
        Useful for visualizing a search.
        """
        validate_number(key, "key")
        path: list[Number] = []
        current = self.root
        while current is not None:
            path.append(current.key)
            if key == current.key:
                break
            current = current.left if key < current.key else current.right
        return path

    def delete(self, key: Number) -> None:
        """Remove ``key``.

        Three cases: a leaf is simply removed; a node with one child is
        replaced by that child; a node with two children takes the key of
        its inorder successor (smallest key in the right subtree), and the
        successor node is removed instead.

        Raises:
            KeyError: if the key is not in the tree.
        """
        validate_number(key, "key")
        parent: TreeNode | None = None
        node = self.root
        while node is not None and node.key != key:
            parent = node
            node = node.left if key < node.key else node.right
        if node is None:
            raise KeyError(f"Key {key!r} not found in the tree.")

        if node.left is not None and node.right is not None:
            successor_parent = node
            successor = node.right
            while successor.left is not None:
                successor_parent = successor
                successor = successor.left
            node.key = successor.key
            parent, node = successor_parent, successor  # remove successor

        child = node.left if node.left is not None else node.right
        if parent is None:
            self.root = child
        elif parent.left is node:
            parent.left = child
        else:
            parent.right = child
        self._size -= 1

    def inorder(self) -> list[Number]:
        """Left, node, right. Gives keys in ascending order for a BST."""
        result: list[Number] = []
        stack: list[TreeNode] = []
        current = self.root
        while stack or current is not None:
            while current is not None:
                stack.append(current)
                current = current.left
            current = stack.pop()
            result.append(current.key)
            current = current.right
        return result

    def preorder(self) -> list[Number]:
        """Node, left, right."""
        result: list[Number] = []
        stack = [self.root] if self.root else []
        while stack:
            node = stack.pop()
            result.append(node.key)
            if node.right:  # pushed first so left is processed first
                stack.append(node.right)
            if node.left:
                stack.append(node.left)
        return result

    def postorder(self) -> list[Number]:
        """Left, right, node. Built as reversed (node, right, left)."""
        result: list[Number] = []
        stack = [self.root] if self.root else []
        while stack:
            node = stack.pop()
            result.append(node.key)
            if node.left:
                stack.append(node.left)
            if node.right:
                stack.append(node.right)
        result.reverse()
        return result

    def height(self) -> int:
        """Number of levels (0 for an empty tree, 1 for a lone root)."""
        height = 0
        level = [self.root] if self.root else []
        while level:
            height += 1
            level = [
                child
                for node in level
                for child in (node.left, node.right)
                if child is not None
            ]
        return height

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: Number) -> bool:
        return self.search(key)
