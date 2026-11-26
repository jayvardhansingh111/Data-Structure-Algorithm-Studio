"""Tests for the visualization package (no Streamlit needed)."""

import io

import pytest
from matplotlib.figure import Figure

from algorithms.searching import SEARCH_ALGORITHMS
from algorithms.sorting import SORTING_ALGORITHMS, SortStep
from data_structures.binary_search_tree import BinarySearchTree
from data_structures.hash_table import HashTable
from visualization import theme
from visualization.playback import TooManyFramesError
from visualization.searching_visualizer import (
    build_search_frames,
    describe_search_step,
    draw_search_frame,
    search_bar_colors,
)
from visualization.sorting_visualizer import (
    bar_colors,
    build_sort_frames,
    describe_sort_step,
    draw_sorting_frame,
)
from visualization.structure_visualizer import (
    compute_tree_layout,
    draw_bst,
    draw_hash_table,
    draw_linked_list,
    draw_queue,
    draw_stack,
)


def render(fig):
    """Force a real draw to PNG; fails if anything in the figure is broken."""
    assert isinstance(fig, Figure)
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png")
    assert buffer.getbuffer().nbytes > 1000


# ---------------------------------------------------------------- sorting
@pytest.mark.parametrize("algorithm", list(SORTING_ALGORITHMS))
def test_sort_frames_start_and_end_correctly(algorithm):
    data = [5, 2, 9, 1, 5]
    frames = build_sort_frames(algorithm, data)
    assert frames[0].action == "start" and list(frames[0].array) == data
    assert frames[-1].action == "done"
    assert list(frames[-1].array) == sorted(data)


@pytest.mark.parametrize("algorithm", list(SORTING_ALGORITHMS))
def test_every_sort_frame_renders_and_describes(algorithm):
    frames = build_sort_frames(algorithm, [4, -3, 7, 0, 7, 2])
    for frame in frames[::3] + [frames[-1]]:
        render(draw_sorting_frame(frame, algorithm))
        assert describe_sort_step(frame)


def test_merge_sort_compare_highlights_point_at_real_values():
    # The array must not change while merging compares, so the highlighted
    # bars really are the values being compared.
    frames = build_sort_frames("Merge Sort", [6, 5, 4, 3, 2, 1])
    for previous, frame in zip(frames, frames[1:]):
        if frame.action == "compare" and previous.action in ("compare", "merge_range"):
            assert frame.array == previous.array


def test_sort_frames_accept_empty_and_single():
    for data in ([], [1]):
        frames = build_sort_frames("Bubble Sort", data)
        render(draw_sorting_frame(frames[0]))
        render(draw_sorting_frame(frames[-1]))


def test_many_bars_hide_labels_but_still_render():
    frames = build_sort_frames("Heap Sort", list(range(60, 0, -1)))
    render(draw_sorting_frame(frames[-1]))


def test_bar_colors_highlight_only_selected_indices():
    step = SortStep((1, 2, 3, 4), "compare", (1, 2))
    colors = bar_colors(step, 4)
    assert colors == [theme.DEFAULT, theme.COMPARE, theme.COMPARE, theme.DEFAULT]


def test_bar_colors_done_marks_everything_sorted():
    step = SortStep((1, 2, 3), "done", (0, 1, 2))
    assert set(bar_colors(step, 3)) == {theme.SORTED}


def test_bar_colors_ignore_out_of_range_indices():
    step = SortStep((1, 2), "swap", (0, 7))
    assert bar_colors(step, 2) == [theme.SWAP, theme.DEFAULT]


def test_build_sort_frames_errors():
    with pytest.raises(ValueError, match="Unknown"):
        build_sort_frames("Bogo Sort", [1])
    with pytest.raises(TypeError):
        build_sort_frames("Bubble Sort", [1, "a"])
    with pytest.raises(TooManyFramesError):
        build_sort_frames("Bubble Sort", list(range(50, 0, -1)), max_frames=100)


# -------------------------------------------------------------- searching
def test_linear_search_frames_and_colors():
    data = [7, 3, 9, 4]
    frames = build_search_frames("Linear Search", data, 9)
    assert [f.action for f in frames] == ["start", "check", "check", "check", "found"]
    # At the "found" frame: positions 0 and 1 were checked, 2 is the match.
    colors = search_bar_colors(4, frames, 4)
    assert colors == [theme.CHECKED, theme.CHECKED, theme.SORTED, theme.DEFAULT]


def test_binary_search_discards_outside_range():
    data = [1, 3, 5, 7, 9, 11, 13]
    frames = build_search_frames("Binary Search", data, 13)
    second_check = [f for f in frames if f.action == "check"][1]
    index = frames.index(second_check)
    colors = search_bar_colors(len(data), frames, index)
    assert colors[0] == colors[1] == colors[2] == theme.DISCARDED


@pytest.mark.parametrize("algorithm", list(SEARCH_ALGORITHMS))
@pytest.mark.parametrize("target", [5, 99, -4])
def test_every_search_frame_renders(algorithm, target):
    data = [-4, 0, 2, 5, 8, 13]
    frames = build_search_frames(algorithm, data, target)
    for index in range(len(frames)):
        render(draw_search_frame(data, frames, index, target))
        assert describe_search_step(data, frames[index], target)


def test_search_on_empty_array_renders():
    frames = build_search_frames("Linear Search", [], 1)
    render(draw_search_frame([], frames, len(frames) - 1, 1))


def test_binary_search_frames_reject_unsorted_data():
    with pytest.raises(ValueError, match="sorted"):
        build_search_frames("Binary Search", [3, 1, 2], 1)


def test_search_frame_errors():
    with pytest.raises(ValueError, match="Unknown"):
        build_search_frames("Jump Search", [1], 1)
    with pytest.raises(TypeError):
        build_search_frames("Linear Search", [1, 2], "x")


# -------------------------------------------------------------- structures
def build_tree(keys=(8, 3, 10, 1, 6, 14, 4, 7, 13)):
    tree = BinarySearchTree()
    for key in keys:
        tree.insert(key)
    return tree


def test_tree_layout_uses_inorder_x_and_depth():
    layout = compute_tree_layout(build_tree())
    assert [node.key for node in layout] == [1, 3, 4, 6, 7, 8, 10, 13, 14]
    assert [node.x for node in layout] == list(range(9))
    depth = {node.key: node.depth for node in layout}
    assert depth[8] == 0 and depth[3] == 1 and depth[7] == 3
    parent = {node.key: node.parent_key for node in layout}
    assert parent[8] is None and parent[4] == 6 and parent[13] == 14


def test_tree_layout_of_empty_tree_and_deep_tree():
    assert compute_tree_layout(BinarySearchTree()) == []
    deep = build_tree(range(2500))  # would break a recursive layout
    assert len(compute_tree_layout(deep)) == 2500


def test_stack_queue_and_linked_list_render():
    for values in ([], [1], [3, 1, 4, 1, 5, 9, 2, 6], ["a" * 30, None, 2.5]):
        render(draw_stack(values))
        render(draw_queue(values))
        render(draw_linked_list(values))
    render(draw_linked_list([1, 2, 3], highlight_index=1))


def test_bst_renders_with_and_without_highlight():
    render(draw_bst(BinarySearchTree()))
    render(draw_bst(build_tree()))
    tree = build_tree()
    render(draw_bst(tree, tree.search_path(7)))
    render(draw_bst(build_tree([5])))


def test_hash_table_renders_empty_full_and_highlighted():
    render(draw_hash_table(HashTable()))
    table = HashTable(capacity=3, auto_resize=False)
    for key in ("a", "b", "c", "d", 10, 11):
        table.put(key, key)
    render(draw_hash_table(table))
    render(draw_hash_table(table, highlight_key="d"))
    render(draw_hash_table(table, highlight_key="missing"))
