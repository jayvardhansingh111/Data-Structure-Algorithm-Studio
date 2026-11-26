"""DSA Learning page: study notes for every algorithm and data structure."""

from __future__ import annotations

import streamlit as st

from algorithms.searching import binary_search, linear_search
from algorithms.sorting import sort_with_stats
from ui.components import format_numbers
from ui.learning_content import CATEGORIES, SEARCHING, SORTING, TOPICS, Topic
from utils.complexity import (
    SEARCHING_COMPLEXITY,
    SORTING_COMPLEXITY,
    algorithm_rows,
    structure_rows,
)

VISUALIZER_PAGE = {
    SORTING: "Sorting Visualizer",
    SEARCHING: "Searching Visualizer",
}


def _live_example(topic: Topic) -> None:
    """Run this project's real implementation on the topic's example input."""
    if topic.example_input is None:
        return
    data = list(topic.example_input)
    if topic.category == SORTING:
        result = sort_with_stats(topic.name, data)
        st.success(f"Live run of this project's code: [{format_numbers(data)}] → "
                   f"[{format_numbers(result.array)}] "
                   f"({result.comparisons} comparisons, {result.swaps} swaps)")
    elif topic.category == SEARCHING:
        search = linear_search if topic.name == "Linear Search" else binary_search
        result = search(data, topic.example_target)
        st.success(f"Live run of this project's code: searching for "
                   f"{topic.example_target:g} in [{format_numbers(data)}] → index "
                   f"{result.index} ({result.comparisons} comparisons)")


def _complexity(topic: Topic) -> None:
    if topic.category == SORTING:
        table, info = SORTING_COMPLEXITY, SORTING_COMPLEXITY[topic.name]
    elif topic.category == SEARCHING:
        table, info = SEARCHING_COMPLEXITY, SEARCHING_COMPLEXITY[topic.name]
    else:
        st.markdown("**Time complexity of each operation**")
        st.dataframe(structure_rows(topic.name), hide_index=True)
        st.markdown("**Space:** O(n) to store n items.")
        return
    st.dataframe(algorithm_rows({topic.name: info}), hide_index=True)
    st.caption(info.note)
    if topic.category == SORTING:
        st.caption("'Auxiliary space' means extra memory beyond the input array.")


def render() -> None:
    """Draw this page."""
    st.header("📚 DSA Learning")
    st.caption("Study notes for every algorithm and data structure in this project: "
               "definition, step by step, example, pseudocode, complexity, uses and "
               "interview questions.")

    category = st.radio("Category", list(CATEGORIES), horizontal=True, key="learn_category")
    slug = category.lower().replace(" ", "_")
    name = st.selectbox("Topic", CATEGORIES[category], key=f"learn_topic_{slug}")
    topic = TOPICS[name]

    st.subheader(topic.name)
    st.write(topic.definition)

    steps, example, pseudocode, complexity, uses, interview = st.tabs([
        "How it works", "Example", "Pseudocode", "Complexity",
        "Real-world uses", "Interview questions",
    ])
    with steps:
        for number, step in enumerate(topic.steps, start=1):
            st.markdown(f"{number}. {step}")
        if topic.category in VISUALIZER_PAGE:
            st.info(f"See it animated on the **{VISUALIZER_PAGE[topic.category]}** page.")
        elif topic.category != SORTING:
            st.info("Try it on the **Data Structures Playground** page.")
    with example:
        st.code(topic.example, language=None)
        _live_example(topic)
    with pseudocode:
        st.code(topic.pseudocode, language=None)
        st.caption(f"Working Python implementation: `{topic.source}`")
    with complexity:
        _complexity(topic)
    with uses:
        for application in topic.applications:
            st.markdown(f"- {application}")
    with interview:
        for question, answer in topic.interview:
            with st.expander(question):
                st.write(answer)
