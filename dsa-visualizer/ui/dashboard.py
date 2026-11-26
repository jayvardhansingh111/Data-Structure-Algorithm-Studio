"""Dashboard (home) page: welcome hero, statistics and clickable workspace cards."""

from __future__ import annotations

from dataclasses import dataclass
from html import escape

import streamlit as st

from algorithms.searching import SEARCH_ALGORITHMS
from algorithms.sorting import SORTING_ALGORITHMS
from ui.learning_content import TOPICS
from ui.navigation import COMPLEXITY, LEARNING, SEARCHING, SORTING, STRUCTURES, go_to

DATA_STRUCTURE_COUNT = 5


@dataclass(frozen=True)
class WorkspaceCard:
    """What one dashboard card shows and which page it opens."""

    page: str
    icon: str
    description: str
    detail: str


CARDS = [
    WorkspaceCard(SORTING, "📊", "Watch values move as sorting algorithms run.",
                  "Bubble, Selection, Insertion, Merge, Quick, Heap"),
    WorkspaceCard(SEARCHING, "🔎", "Follow search steps and count comparisons.",
                  "Linear Search and Binary Search"),
    WorkspaceCard(STRUCTURES, "🧩",
                  "Experiment with stacks, queues, linked lists, trees, and hash tables.",
                  "Your own values, live drawings"),
    WorkspaceCard(COMPLEXITY, "📈", "Understand Big-O and compare algorithm performance.",
                  "Growth curves and real benchmarks"),
    WorkspaceCard(LEARNING, "📚",
                  "Review concepts, examples, pseudocode, and interview questions.",
                  f"{len(TOPICS)} topics"),
]


def card_html(card: WorkspaceCard) -> str:
    """Markup for the visible part of a card (the click target is a button over it)."""
    return (
        '<div class="dsa-card-top">'
        f'<div class="dsa-icon">{card.icon}</div><div class="dsa-arrow">↗</div></div>'
        f'<div class="dsa-card-title">{escape(card.page)}</div>'
        f'<p class="dsa-card-text">{escape(card.description)}</p>'
        f'<span class="dsa-badge">{escape(card.detail)}</span>')


def _card(card: WorkspaceCard) -> None:
    """One card. The whole card is a transparent button stretched over the markup."""
    key = card.page.lower().replace(" ", "_")
    with st.container(key=f"navcard_{key}"):
        st.markdown(card_html(card), unsafe_allow_html=True)
        st.button(f"Open {card.page}", key=f"open_{key}", on_click=go_to, args=(card.page,))


def render(user: dict | None = None) -> None:
    """Show the overview. ``user`` is the signed-in user's safe record (may be None)."""
    first_name = (user or {}).get("full_name", "").split(" ")[0] or "there"
    st.markdown(
        f'<div class="dsa-welcome"><h1 class="dsa-heading">Welcome back, '
        f'{escape(first_name)}!</h1><p>Your learning workspace for data structures and '
        'algorithms: run them step by step, use your own data and see the cost grow.</p></div>',
        unsafe_allow_html=True)
    st.button("Explore the visualizers →", key="hero_cta", type="primary",
              on_click=go_to, args=(SORTING,))

    columns = st.columns(4)
    columns[0].metric("Sorting algorithms", len(SORTING_ALGORITHMS))
    columns[1].metric("Searching algorithms", len(SEARCH_ALGORITHMS))
    columns[2].metric("Data structures", DATA_STRUCTURE_COUNT)
    columns[3].metric("Learning topics", len(TOPICS))

    st.subheader("Your workspaces")
    for row in (CARDS[:3], CARDS[3:]):
        for column, card in zip(st.columns(3, gap="medium"), row):
            with column:
                _card(card)

    st.info("Timings depend on your computer and the input data. Treat them as a demonstration, "
            "not as proof that one algorithm is always faster.")
