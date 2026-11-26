"""Sorting Visualizer page."""

from __future__ import annotations

import streamlit as st

from algorithms.sorting import SORTING_ALGORITHMS
from ui.components import (
    MAX_ANIMATION_ITEMS,
    animation_player,
    array_input,
    ensure_playback,
    format_numbers,
)
from utils.complexity import SORTING_COMPLEXITY
from visualization.sorting_visualizer import (
    build_sort_frames,
    describe_sort_step,
    draw_sorting_frame,
)

EXPLANATIONS = {
    "Bubble Sort": "Walk through the list comparing neighbours and swap them if they are in the "
                   "wrong order. After each pass the largest remaining value has 'bubbled' to the "
                   "end.",
    "Selection Sort": "Repeatedly find the smallest value in the unsorted part and swap it into "
                      "the next position of the sorted part.",
    "Insertion Sort": "Build the sorted list one item at a time: take the next value and slide it "
                      "left until it sits in the right place, like sorting playing cards in your "
                      "hand.",
    "Merge Sort": "Split the list in half again and again until single items remain, then merge "
                  "pairs of sorted halves back together, always picking the smaller front item.",
    "Quick Sort": "Pick a pivot (here: the last item), move smaller values to its left and larger "
                  "to its right, then repeat on both sides.",
    "Heap Sort": "Arrange the values into a max-heap (every parent is at least as big as its "
                 "children), then repeatedly swap the biggest value to the end and repair the "
                 "heap.",
}


def render() -> None:
    """Draw this page."""
    st.header("📊 Sorting Algorithm Visualizer")
    st.caption("Watch each comparison and swap as the algorithm runs. "
               f"Animations support up to {MAX_ANIMATION_ITEMS} numbers.")

    algorithm = st.selectbox("Algorithm", list(SORTING_ALGORITHMS), key="sort_algorithm")
    data = array_input("sort")
    if data is None:
        return
    playback = ensure_playback("sort", (algorithm, tuple(data)),
                               lambda: build_sort_frames(algorithm, data))
    if playback is None:
        return
    frames = playback.frames
    info = SORTING_COMPLEXITY[algorithm]

    animation_column, info_column = st.columns([3, 2])
    # The info column is filled first because the player must run last.
    with info_column:
        st.subheader(algorithm)
        st.write(EXPLANATIONS[algorithm])
        first, second = st.columns(2)
        first.metric("Best case", info.best)
        second.metric("Average case", info.average)
        first.metric("Worst case", info.worst)
        second.metric("Extra space", info.space)
        st.caption(f"{'Stable' if info.stable else 'Not stable'}. {info.note}")
        st.markdown("**Original array**")
        st.code(format_numbers(data), language=None)
        st.markdown("**Sorted array**")
        st.code(format_numbers(frames[-1].array), language=None)
        st.caption(f"A full run takes {frames[-1].comparisons} comparisons "
                   f"and {frames[-1].swaps} swaps for this input.")

    with animation_column:
        animation_player(
            "sort", playback,
            draw=lambda i: draw_sorting_frame(frames[i], algorithm),
            describe=lambda i: describe_sort_step(frames[i]),
        )
