"""Data Structures Playground page: stack, queue, linked list, BST, hash table."""

from __future__ import annotations

from functools import partial
from typing import Any, Callable

import streamlit as st

from data_structures.binary_search_tree import BinarySearchTree
from data_structures.hash_table import HashTable
from data_structures.linked_list import LinkedList
from data_structures.queue import EmptyQueueError, Queue
from data_structures.stack import EmptyStackError, Stack
from ui.components import format_numbers
from utils.complexity import structure_rows
from utils.inputs import InputError, parse_number, parse_value
from visualization.structure_visualizer import (
    draw_bst,
    draw_hash_table,
    draw_linked_list,
    draw_queue,
    draw_stack,
)

HANDLED_ERRORS = (ValueError, IndexError, KeyError, TypeError,
                  EmptyStackError, EmptyQueueError, InputError)
Action = Callable[[Any], str]


def _error_text(exc: Exception) -> str:
    """KeyError wraps its message in quotes; unwrap it."""
    return str(exc.args[0]) if isinstance(exc, KeyError) and exc.args else str(exc)


def _run(message_key: str, action: Callable[[], str]) -> None:
    """Button callback: run ``action`` and remember its message or error."""
    try:
        st.session_state[message_key] = ("success", action())
    except HANDLED_ERRORS as exc:
        st.session_state[message_key] = ("error", _error_text(exc))


def _show_message(message_key: str) -> None:
    kind, text = st.session_state.get(message_key, (None, ""))
    if kind == "success":
        st.success(text)
    elif kind == "error":
        st.error(text)


def _action_row(message_key: str, structure: Any,
                actions: list[tuple[str, str, Action]]) -> None:
    """One button per action; each runs ``action(structure)`` on click."""
    for column, (label, key, action) in zip(st.columns(len(actions)), actions):
        column.button(label, key=key, on_click=_run,
                      args=(message_key, partial(action, structure)))


def _value(key: str) -> int | float | str:
    return parse_value(st.session_state[key])


def _number(key: str) -> int | float:
    return parse_number(st.session_state[key])


def _complexity_expander(structure: str) -> None:
    with st.expander("Time complexity of each operation"):
        st.dataframe(structure_rows(structure), hide_index=True)


# ------------------------------------------------------------------ stack
def _stack_push(stack: Stack) -> str:
    value = _value("stack_value")
    stack.push(value)
    return f"Pushed {value!r} onto the stack."


def _stack_pop(stack: Stack) -> str:
    return f"Popped {stack.pop()!r} from the top."


def _stack_peek(stack: Stack) -> str:
    return f"The top value is {stack.peek()!r} (not removed)."


def _stack_is_empty(stack: Stack) -> str:
    return "The stack is empty." if stack.is_empty() else f"Not empty: {len(stack)} item(s)."


def _stack_clear(stack: Stack) -> str:
    st.session_state["ds_stack"] = Stack()
    return "Stack cleared."


def _stack_tab() -> None:
    stack: Stack = st.session_state.setdefault("ds_stack", Stack())
    st.markdown("A **stack** is **LIFO** (Last In, First Out): the last item pushed is the first "
                "one popped, like a pile of plates.")
    st.text_input("Value", value="10", key="stack_value")
    _action_row("stack_msg", stack, [
        ("Push", "stack_push", _stack_push), ("Pop", "stack_pop", _stack_pop),
        ("Peek", "stack_peek", _stack_peek), ("Is empty?", "stack_empty", _stack_is_empty),
        ("Clear", "stack_clear", _stack_clear),
    ])
    _show_message("stack_msg")
    st.pyplot(draw_stack(stack.to_list()))
    _complexity_expander("Stack")


# ------------------------------------------------------------------ queue
def _queue_enqueue(queue: Queue) -> str:
    value = _value("queue_value")
    queue.enqueue(value)
    return f"Enqueued {value!r} at the back."


def _queue_dequeue(queue: Queue) -> str:
    return f"Dequeued {queue.dequeue()!r} from the front."


def _queue_peek(queue: Queue) -> str:
    return f"The front value is {queue.peek()!r} (not removed)."


def _queue_is_empty(queue: Queue) -> str:
    return "The queue is empty." if queue.is_empty() else f"Not empty: {len(queue)} item(s)."


def _queue_clear(queue: Queue) -> str:
    st.session_state["ds_queue"] = Queue()
    return "Queue cleared."


def _queue_tab() -> None:
    queue: Queue = st.session_state.setdefault("ds_queue", Queue())
    st.markdown("A **queue** is **FIFO** (First In, First Out): items leave in the order they "
                "arrived, like people waiting in line.")
    st.text_input("Value", value="A", key="queue_value")
    _action_row("queue_msg", queue, [
        ("Enqueue", "queue_enqueue", _queue_enqueue), ("Dequeue", "queue_dequeue", _queue_dequeue),
        ("Front / Peek", "queue_peek", _queue_peek), ("Is empty?", "queue_empty", _queue_is_empty),
        ("Clear", "queue_clear", _queue_clear),
    ])
    _show_message("queue_msg")
    st.pyplot(draw_queue(queue.to_list()))
    _complexity_expander("Queue")


# ------------------------------------------------------------ linked list
def _ll_insert_beginning(linked_list: LinkedList) -> str:
    st.session_state["ll_highlight"] = None
    value = _value("ll_value")
    linked_list.insert_at_beginning(value)
    return f"Inserted {value!r} at the beginning (the new head)."


def _ll_insert_end(linked_list: LinkedList) -> str:
    st.session_state["ll_highlight"] = None
    value = _value("ll_value")
    linked_list.insert_at_end(value)
    return f"Inserted {value!r} at the end."


def _ll_insert_position(linked_list: LinkedList) -> str:
    st.session_state["ll_highlight"] = None
    value, position = _value("ll_value"), st.session_state["ll_position"]
    linked_list.insert_at_position(position, value)
    return f"Inserted {value!r} at position {position}."


def _ll_delete(linked_list: LinkedList) -> str:
    st.session_state["ll_highlight"] = None
    value = _value("ll_value")
    linked_list.delete_by_value(value)
    return f"Deleted the first node holding {value!r}."


def _ll_search(linked_list: LinkedList) -> str:
    value = _value("ll_value")
    index = linked_list.search(value)
    st.session_state["ll_highlight"] = index
    if index is None:
        return f"{value!r} is not in the list."
    return f"Found {value!r} at index {index} after checking {index + 1} node(s)."


def _ll_traverse(linked_list: LinkedList) -> str:
    st.session_state["ll_highlight"] = None
    if len(linked_list) == 0:
        return "The list is empty: HEAD → None"
    return "HEAD → " + " → ".join(repr(v) for v in linked_list) + " → None"


def _linked_list_tab() -> None:
    linked_list: LinkedList = st.session_state.setdefault("ds_linked_list", LinkedList())
    st.markdown("A **singly linked list** is a chain of nodes. Each node stores a value and a "
                "pointer to the next node; the last pointer is `None`.")
    first, second = st.columns([3, 1])
    first.text_input("Value", value="10", key="ll_value")
    second.number_input("Position", min_value=0, step=1, value=0, key="ll_position")
    _action_row("ll_msg", linked_list, [
        ("Insert at beginning", "ll_begin", _ll_insert_beginning),
        ("Insert at end", "ll_end", _ll_insert_end),
        ("Insert at position", "ll_at", _ll_insert_position),
    ])
    _action_row("ll_msg", linked_list, [
        ("Delete by value", "ll_delete", _ll_delete),
        ("Search", "ll_search", _ll_search),
        ("Traverse", "ll_traverse", _ll_traverse),
    ])
    _show_message("ll_msg")
    st.pyplot(draw_linked_list(linked_list.to_list(),
                               highlight_index=st.session_state.get("ll_highlight")))
    _complexity_expander("Singly Linked List")


# -------------------------------------------------------------------- BST
EXAMPLE_TREE = (8, 3, 10, 1, 6, 14, 4, 7, 13)


def _bst_insert(tree: BinarySearchTree) -> str:
    key = _number("bst_value")
    tree.insert(key)
    st.session_state["bst_path"] = []
    return f"Inserted {key:g}."


def _bst_search(tree: BinarySearchTree) -> str:
    key = _number("bst_value")
    path = tree.search_path(key)
    st.session_state["bst_path"] = path
    route = " → ".join(f"{k:g}" for k in path) or "(empty tree)"
    if path and path[-1] == key:
        return f"Found {key:g}. Path: {route}"
    return f"{key:g} is not in the tree. Visited: {route}"


def _bst_delete(tree: BinarySearchTree) -> str:
    key = _number("bst_value")
    tree.delete(key)
    st.session_state["bst_path"] = []
    return f"Deleted {key:g}."


def _bst_example(tree: BinarySearchTree) -> str:
    example = BinarySearchTree()
    for key in EXAMPLE_TREE:
        example.insert(key)
    st.session_state["ds_bst"] = example
    st.session_state["bst_path"] = []
    return f"Loaded an example tree with keys {format_numbers(EXAMPLE_TREE)}."


def _bst_clear(tree: BinarySearchTree) -> str:
    st.session_state["ds_bst"] = BinarySearchTree()
    st.session_state["bst_path"] = []
    return "Tree cleared."


def _bst_traverse(tree: BinarySearchTree) -> str:
    order = st.session_state["bst_order"]
    methods = {"Inorder (left, node, right)": tree.inorder,
               "Preorder (node, left, right)": tree.preorder,
               "Postorder (left, right, node)": tree.postorder}
    keys = methods[order]()
    st.session_state["bst_path"] = list(keys)
    return f"{order.split(' ')[0]}: " + (format_numbers(keys) if keys else "(empty tree)")


def _bst_tab() -> None:
    tree: BinarySearchTree = st.session_state.setdefault("ds_bst", BinarySearchTree())
    st.markdown("In a **binary search tree** every key in a node's left subtree is smaller and "
                "every key in its right subtree is larger, so searching can skip half the tree "
                "at each step (when the tree is balanced).")
    st.text_input("Key (number)", value="5", key="bst_value")
    _action_row("bst_msg", tree, [
        ("Insert", "bst_insert", _bst_insert), ("Search", "bst_search", _bst_search),
        ("Delete", "bst_delete", _bst_delete), ("Load example", "bst_example", _bst_example),
        ("Clear", "bst_clear", _bst_clear),
    ])
    first, second = st.columns([3, 1])
    first.selectbox("Traversal", ["Inorder (left, node, right)",
                                  "Preorder (node, left, right)",
                                  "Postorder (left, right, node)"], key="bst_order")
    second.button("Show traversal", key="bst_traverse", on_click=_run,
                  args=("bst_msg", partial(_bst_traverse, tree)))
    _show_message("bst_msg")
    left, right = st.columns(2)
    left.metric("Nodes", len(tree))
    right.metric("Height", tree.height())
    st.pyplot(draw_bst(tree, st.session_state.get("bst_path", [])))
    st.caption("Highlighted nodes show the last search path or traversal order.")
    _complexity_expander("Binary Search Tree")


# -------------------------------------------------------------- hash table
EXAMPLE_PAIRS = (("apple", 1), ("banana", 2), (1, "one"), (5, "five"), (9, "nine"))


def _hash_put(table: HashTable) -> str:
    key, value = _value("hash_key"), _value("hash_value")
    table.put(key, value)
    st.session_state["hash_highlight"] = key
    return f"Stored {key!r}: {value!r} in bucket {table.bucket_index(key)}."


def _hash_get(table: HashTable) -> str:
    key = _value("hash_key")
    st.session_state["hash_highlight"] = key
    value = table.get(key)
    return f"{key!r} is in bucket {table.bucket_index(key)} and maps to {value!r}."


def _hash_delete(table: HashTable) -> str:
    key = _value("hash_key")
    table.delete(key)
    st.session_state["hash_highlight"] = None
    return f"Deleted {key!r}."


def _hash_example(table: HashTable) -> str:
    for key, value in EXAMPLE_PAIRS:
        table.put(key, value)
    st.session_state["hash_highlight"] = None
    return "Loaded example pairs (several share a bucket, which shows chaining)."


def _hash_clear(table: HashTable) -> str:
    st.session_state["hash_signature"] = None  # forces a fresh, empty table
    st.session_state["hash_highlight"] = None
    return "Hash table cleared."


def _hash_tab() -> None:
    st.markdown("A **hash table** turns each key into a bucket number with a hash function. "
                "When two keys land in the same bucket (a **collision**) they are stored together "
                "in a chain; this is called *separate chaining*.")
    first, second = st.columns(2)
    capacity = first.selectbox("Number of buckets", [4, 8, 16], key="hash_capacity")
    auto_resize = second.checkbox("Grow automatically when more than 75% full",
                                  value=False, key="hash_resize",
                                  help="Leave off to keep the table small and see collisions.")
    signature = (capacity, auto_resize)
    if st.session_state.get("hash_signature") != signature or "ds_hash" not in st.session_state:
        st.session_state["ds_hash"] = HashTable(capacity, auto_resize)
        st.session_state["hash_signature"] = signature
        st.session_state["hash_highlight"] = None
        st.session_state.pop("hash_msg", None)
    table: HashTable = st.session_state["ds_hash"]

    first, second = st.columns(2)
    first.text_input("Key (text or whole number)", value="apple", key="hash_key")
    second.text_input("Value", value="1", key="hash_value")
    _action_row("hash_msg", table, [
        ("Insert / update", "hash_put", _hash_put), ("Search", "hash_get", _hash_get),
        ("Delete", "hash_delete", _hash_delete), ("Load example", "hash_example", _hash_example),
        ("Clear", "hash_clear", _hash_clear),
    ])
    _show_message("hash_msg")
    st.pyplot(draw_hash_table(table, highlight_key=st.session_state.get("hash_highlight")))
    st.caption("Bucket number = hash code mod number of buckets. Whole-number keys use their "
               "absolute value as the hash code; text keys use a polynomial hash.")
    _complexity_expander("Hash Table")


def render() -> None:
    """Draw this page."""
    st.header("🧱 Data Structures Playground")
    st.caption("Use the buttons to operate on each structure and watch the drawing update. "
               "Invalid operations show a clear message instead of failing silently.")
    tabs = st.tabs(["Stack", "Queue", "Linked List", "Binary Search Tree", "Hash Table"])
    for tab, draw_tab in zip(tabs, (_stack_tab, _queue_tab, _linked_list_tab,
                                    _bst_tab, _hash_tab)):
        with tab:
            draw_tab()
