"""Searching Visualizer page."""

from __future__ import annotations

import random

import streamlit as st

from algorithms.searching import SEARCH_ALGORITHMS
from algorithms.sorting import merge_sort
from algorithms.validation import is_sorted
from ui.components import (
    MAX_ANIMATION_ITEMS,
    animation_player,
    array_input,
    ensure_playback,
    format_numbers,
)
from utils.complexity import SEARCHING_COMPLEXITY
from utils.inputs import InputError, parse_number
from visualization.searching_visualizer import (
    build_search_frames,
    describe_search_step,
    draw_search_frame,
)

EXPLANATIONS = {
    "Linear Search": "Check the elements one by one from the left until the target is found or "
                     "the end is reached. It works on any array, sorted or not.",
    "Binary Search": "Look at the middle element. If it is the target, stop. If the target is "
                     "larger, discard the left half; if smaller, discard the right half. Repeat "
                     "on what is left. It only works on sorted data.",
}


def _pick_target_from(prefix: str) -> None:
    """Callback: copy a random array element into the target box."""
    data = st.session_state.get(f"{prefix}_searched") or [0]
    st.session_state["search_target"] = f"{random.choice(data):g}"


def render() -> None:
    """Draw this page."""
    st.header("🔍 Searching Algorithm Visualizer")
    st.caption("See which elements are checked, how many comparisons are needed, "
               f"and where the target is found. Up to {MAX_ANIMATION_ITEMS} numbers.")

    algorithm = st.radio("Algorithm", list(SEARCH_ALGORITHMS), horizontal=True,
                         key="search_algorithm")
    data = array_input("search")
    if data is None:
        return

    searched = data
    if algorithm == "Binary Search":
        st.info("Binary Search needs a **sorted** array. You can sort a copy below; "
                "the numbers you entered are never changed.")
        auto_sort = st.checkbox("Sort a copy of the array first (using this project's Merge Sort)",
                                value=True, key="search_autosort")
        if auto_sort:
            searched = merge_sort(data)
        elif not is_sorted(data):
            st.error("Binary Search needs a sorted array. Tick the box above to sort it "
                     "automatically, or enter numbers in ascending order.")
            return
    st.session_state["search_searched"] = searched

    target_text = st.text_input("Target value", value="7", key="search_target")
    st.button("Pick a value from the array", key="search_pick",
              on_click=_pick_target_from, args=("search",))
    try:
        target = parse_number(target_text)
    except InputError as exc:
        st.error(str(exc))
        return

    playback = ensure_playback("search", (algorithm, tuple(searched), target),
                               lambda: build_search_frames(algorithm, searched, target))
    if playback is None:
        return
    frames = playback.frames
    info = SEARCHING_COMPLEXITY[algorithm]
    final = frames[-1]

    animation_column, info_column = st.columns([3, 2])
    with info_column:
        st.subheader(algorithm)
        st.write(EXPLANATIONS[algorithm])
        first, second = st.columns(2)
        first.metric("Best case", info.best)
        second.metric("Average case", info.average)
        first.metric("Worst case", info.worst)
        second.metric("Extra space", info.space)
        st.markdown("**Your original input**")
        st.code(format_numbers(data), language=None)
        st.markdown("**Array searched**" + (" (sorted copy)" if searched is not data else ""))
        st.code(format_numbers(searched), language=None)
        st.markdown("**Result of a full run**")
        if final.action == "found":
            st.success(f"Found {target:g} at index {final.index}.")
        else:
            st.warning(f"{target:g} is not in the array.")
        st.metric("Comparisons", final.comparisons)

    with animation_column:
        animation_player(
            "search", playback,
            draw=lambda i: draw_search_frame(searched, frames, i, target, algorithm),
            describe=lambda i: describe_search_step(searched, frames[i], target),
        )
