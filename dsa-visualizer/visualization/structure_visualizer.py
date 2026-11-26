"""Matplotlib drawings for the stack, queue, linked list, BST and hash table.

Every ``draw_*`` function takes plain data (or the structure itself),
returns a Matplotlib ``Figure`` and never touches Streamlit.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

from matplotlib.figure import Figure
from matplotlib.patches import Circle, Rectangle

from algorithms.validation import Number
from data_structures.binary_search_tree import BinarySearchTree
from data_structures.hash_table import HashTable
from visualization import theme


def _fmt(value: Any, limit: int = 12) -> str:
    """Short display text for any value."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        text = f"{value:g}"
    else:
        text = str(value)
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _base_figure(width: float, height: float, title: str) -> tuple[Figure, Any]:
    fig = Figure(figsize=(width, height), dpi=100, facecolor=theme.BACKGROUND,
                 layout="constrained")
    ax = fig.subplots()
    ax.set_axis_off()
    ax.set_title(title, fontsize=12, color=theme.TEXT)
    return fig, ax


def _box(ax: Any, x: float, y: float, w: float, h: float, label: str,
         face: str = theme.BOX_FILL, dashed: bool = False,
         fontsize: int = 11, color: str = theme.TEXT) -> None:
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=theme.BOX_EDGE,
                           linewidth=1.5, linestyle="--" if dashed else "-"))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            fontsize=fontsize, color=color)


def _arrow(ax: Any, start: tuple[float, float], end: tuple[float, float]) -> None:
    ax.annotate("", xy=end, xytext=start,
                arrowprops={"arrowstyle": "-|>", "color": theme.BOX_EDGE, "lw": 1.5})


def draw_stack(values: Sequence[Any], title: str = "Stack (LIFO)") -> Figure:
    """Boxes stacked bottom to top; ``values[-1]`` is the top."""
    count = len(values)
    fig, ax = _base_figure(4.2, max(3.0, 0.65 * count + 1.8), title)
    ax.set_xlim(-2.4, 3.2)
    ax.set_ylim(-0.4, max(count, 1) + 0.6)
    if count == 0:
        _box(ax, 0, 0, 2, 1, "(empty)", face="white", dashed=True, color=theme.MUTED)
        return fig
    for position, value in enumerate(values):
        is_top = position == count - 1
        _box(ax, 0, position, 2, 1, _fmt(value),
             face=theme.HIGHLIGHT if is_top else theme.BOX_FILL)
    ax.annotate("TOP", xy=(-0.05, count - 0.5), xytext=(-2.2, count - 0.5),
                va="center", fontsize=11, fontweight="bold", color=theme.TEXT,
                arrowprops={"arrowstyle": "-|>", "color": theme.BOX_EDGE, "lw": 1.5})
    ax.text(1, -0.3, "bottom", ha="center", fontsize=9, color=theme.MUTED)
    return fig


def draw_queue(values: Sequence[Any], title: str = "Queue (FIFO)") -> Figure:
    """Boxes left to right; ``values[0]`` is the front."""
    count = len(values)
    fig, ax = _base_figure(min(max(6.0, 1.3 * count + 1.5), 22), 2.6, title)
    ax.set_xlim(-0.6, max(count, 1) * 1.3 + 0.2)
    ax.set_ylim(-0.9, 2.1)
    if count == 0:
        _box(ax, 0, 0, 1.6, 1, "(empty)", face="white", dashed=True, color=theme.MUTED)
        return fig
    for position, value in enumerate(values):
        _box(ax, position * 1.3, 0, 1.1, 1, _fmt(value, 8),
             face=theme.HIGHLIGHT if position == 0 else theme.BOX_FILL)
    ax.text(0.55, 1.25, "FRONT\n(dequeue)", ha="center", va="bottom",
            fontsize=9, fontweight="bold", color=theme.TEXT)
    ax.text((count - 1) * 1.3 + 0.55, -0.15, "BACK\n(enqueue)", ha="center",
            va="top", fontsize=9, fontweight="bold", color=theme.TEXT)
    return fig


def draw_linked_list(values: Sequence[Any],
                     highlight_index: int | None = None,
                     title: str = "Singly Linked List") -> Figure:
    """Nodes drawn as [value | pointer] with arrows to the next node."""
    count = len(values)
    fig, ax = _base_figure(min(max(6.0, 1.8 * count + 2.0), 24), 2.8, title)
    node_width, pitch = 1.6, 2.5
    ax.set_xlim(-1.0, max(count, 1) * pitch + 0.8)
    ax.set_ylim(-0.7, 2.0)
    if count == 0:
        ax.text(0, 0.5, "HEAD → None  (empty list)", fontsize=12, color=theme.MUTED)
        return fig
    for position, value in enumerate(values):
        x = position * pitch
        face = theme.HIGHLIGHT if position == highlight_index else theme.BOX_FILL
        _box(ax, x, 0, 1.1, 1, _fmt(value, 8), face=face)
        _box(ax, x + 1.1, 0, 0.5, 1, "•", face="white")
        if position < count - 1:
            _arrow(ax, (x + 1.35, 0.5), (x + pitch - 0.02, 0.5))
        ax.text(x + 0.55, -0.15, str(position), ha="center", va="top",
                fontsize=8, color=theme.MUTED)
    last_x = (count - 1) * pitch
    _arrow(ax, (last_x + 1.35, 0.5), (last_x + node_width + 0.6, 0.5))
    ax.text(last_x + node_width + 0.7, 0.5, "None", va="center", fontsize=10,
            color=theme.MUTED, style="italic")
    ax.annotate("HEAD", xy=(0.55, 1.02), xytext=(0.55, 1.55), ha="center",
                fontsize=10, fontweight="bold", color=theme.TEXT,
                arrowprops={"arrowstyle": "-|>", "color": theme.BOX_EDGE, "lw": 1.5})
    return fig


@dataclass(frozen=True)
class TreeLayoutNode:
    """Where a BST node sits: x = inorder rank, depth = level (root is 0)."""

    key: Number
    x: int
    depth: int
    parent_key: Number | None


def compute_tree_layout(tree: BinarySearchTree) -> list[TreeLayoutNode]:
    """Positions for every node, in inorder (iterative, no recursion)."""
    layout: list[TreeLayoutNode] = []
    stack: list[tuple[Any, int, Number | None]] = []
    current: tuple[Any, int, Number | None] | None = (
        (tree.root, 0, None) if tree.root is not None else None
    )
    while stack or current is not None:
        while current is not None:
            node, depth, parent = current
            stack.append(current)
            current = (node.left, depth + 1, node.key) if node.left else None
        node, depth, parent = stack.pop()
        layout.append(TreeLayoutNode(node.key, len(layout), depth, parent))
        current = (node.right, depth + 1, node.key) if node.right else None
    return layout


def draw_bst(tree: BinarySearchTree, highlight_path: Sequence[Number] = (),
             title: str = "Binary Search Tree") -> Figure:
    """Draw the tree. Keys in ``highlight_path`` are coloured (e.g. a search)."""
    layout = compute_tree_layout(tree)
    if not layout:
        fig, ax = _base_figure(5, 2.2, title)
        ax.text(0.5, 0.5, "(empty tree)", ha="center", va="center",
                fontsize=13, color=theme.MUTED, transform=ax.transAxes)
        return fig
    levels = max(node.depth for node in layout) + 1
    fig, ax = _base_figure(min(max(5.0, 0.7 * len(layout) + 1.5), 24),
                           min(max(3.0, 1.1 * levels + 0.8), 14), title)
    ax.set_aspect("equal")
    position = {node.key: (node.x, -node.depth * 1.6) for node in layout}
    for node in layout:
        if node.parent_key is not None:
            (x1, y1), (x2, y2) = position[node.parent_key], position[node.key]
            ax.plot([x1, x2], [y1, y2], color=theme.BOX_EDGE, linewidth=1.3, zorder=1)
    path = set(highlight_path)
    for node in layout:
        x, y = position[node.key]
        face = theme.HIGHLIGHT if node.key in path else theme.BOX_FILL
        ax.add_patch(Circle((x, y), 0.42, facecolor=face, edgecolor=theme.BOX_EDGE,
                            linewidth=1.5, zorder=2))
        ax.text(x, y, _fmt(node.key, 5), ha="center", va="center", fontsize=10,
                color=theme.TEXT, zorder=3)
    ax.set_xlim(-0.8, len(layout) - 0.2)
    ax.set_ylim(-(levels - 1) * 1.6 - 0.8, 0.8)
    return fig


def draw_hash_table(table: HashTable, highlight_key: Any = None,
                    title: str | None = None) -> Figure:
    """One row per bucket; colliding pairs are chained to the right."""
    buckets = table.buckets()
    capacity = len(buckets)
    longest = max((len(bucket) for bucket in buckets), default=0)
    heading = title or (
        f"Hash Table  |  capacity {capacity}  |  size {len(table)}  |  "
        f"load {table.load_factor:.2f}  |  collisions {table.collision_count()}"
    )
    fig, ax = _base_figure(min(max(7.0, 1.7 * longest + 3.0), 20),
                           max(3.0, 0.5 * capacity + 1.2), heading)
    ax.title.set_fontsize(10)
    ax.set_xlim(-0.3, 1.8 + 2.6 * max(longest, 1))
    ax.set_ylim(-0.4, capacity + 0.1)
    target = table.bucket_index(highlight_key) if highlight_key is not None else None
    for index, bucket in enumerate(buckets):
        y = capacity - 1 - index
        row_face = theme.HIGHLIGHT if index == target else theme.BOX_FILL
        _box(ax, 0, y, 1, 0.8, str(index), face=row_face, fontsize=10)
        if not bucket:
            ax.text(1.3, y + 0.4, "empty", va="center", fontsize=9,
                    color=theme.MUTED, style="italic")
            continue
        _arrow(ax, (1.0, y + 0.4), (1.5, y + 0.4))
        for chain_position, (key, value) in enumerate(bucket):
            x = 1.6 + 2.6 * chain_position
            matched = highlight_key is not None and key == highlight_key
            _box(ax, x, y, 2.0, 0.8, f"{_fmt(key, 7)}: {_fmt(value, 7)}",
                 face=theme.HIGHLIGHT if matched else theme.BOX_FILL, fontsize=9)
            if chain_position < len(bucket) - 1:
                _arrow(ax, (x + 2.0, y + 0.4), (x + 2.6, y + 0.4))
    return fig
