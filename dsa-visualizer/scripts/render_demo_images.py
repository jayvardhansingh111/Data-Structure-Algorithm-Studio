"""Render sample images into docs/images/ (useful for the README).

Run from the project root:  python -m scripts.render_demo_images
"""

from pathlib import Path

from algorithms.searching import SEARCH_ALGORITHMS  # noqa: F401  (import check)
from data_structures.binary_search_tree import BinarySearchTree
from data_structures.hash_table import HashTable
from visualization.searching_visualizer import build_search_frames, draw_search_frame
from visualization.sorting_visualizer import build_sort_frames, draw_sorting_frame
from visualization.structure_visualizer import (
    draw_bst,
    draw_hash_table,
    draw_linked_list,
    draw_queue,
    draw_stack,
)

OUTPUT = Path("docs/images")


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    data = [38, 27, 43, 3, 9, 82, 10]

    frames = build_sort_frames("Merge Sort", data)
    draw_sorting_frame(frames[len(frames) // 2], "Merge Sort").savefig(
        OUTPUT / "sorting_merge.png")
    frames = build_sort_frames("Quick Sort", data)
    draw_sorting_frame(frames[len(frames) // 3], "Quick Sort").savefig(
        OUTPUT / "sorting_quick.png")

    sorted_data = [3, 9, 10, 27, 38, 43, 82]
    frames = build_search_frames("Binary Search", sorted_data, 82)
    draw_search_frame(sorted_data, frames, 2, 82, "Binary Search").savefig(
        OUTPUT / "search_binary.png")

    draw_stack([4, 8, 15, 16]).savefig(OUTPUT / "stack.png")
    draw_queue(["A", "B", "C", "D"]).savefig(OUTPUT / "queue.png")
    draw_linked_list([10, 20, 30, 40], highlight_index=2).savefig(
        OUTPUT / "linked_list.png")

    tree = BinarySearchTree()
    for key in (8, 3, 10, 1, 6, 14, 4, 7, 13):
        tree.insert(key)
    draw_bst(tree, tree.search_path(7)).savefig(OUTPUT / "bst.png")

    table = HashTable(capacity=5, auto_resize=False)
    for key, value in (("apple", 1), ("pear", 2), ("fig", 3), (7, "seven"), (12, "twelve")):
        table.put(key, value)
    draw_hash_table(table, highlight_key=12).savefig(OUTPUT / "hash_table.png")
    print(f"Wrote images to {OUTPUT.resolve()}")


if __name__ == "__main__":
    main()
