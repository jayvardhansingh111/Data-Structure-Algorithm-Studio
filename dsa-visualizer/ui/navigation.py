"""Page names, URL slugs and the navigation callback shared by the sidebar and dashboard."""

from __future__ import annotations

import streamlit as st

HOME = "Dashboard"
SORTING = "Sorting Visualizer"
SEARCHING = "Searching Visualizer"
STRUCTURES = "Data Structures Playground"
COMPLEXITY = "Complexity Analyzer"
LEARNING = "DSA Learning"

PAGE_NAMES = [HOME, SORTING, SEARCHING, STRUCTURES, COMPLEXITY, LEARNING]
SLUGS = {name: name.lower().replace(" ", "-") for name in PAGE_NAMES}
_BY_SLUG = {slug: name for name, slug in SLUGS.items()}


def page_for_slug(slug: object) -> str | None:
    """Page name for a URL slug such as ``sorting-visualizer`` (None if unknown)."""
    return _BY_SLUG.get(slug) if isinstance(slug, str) else None


def go_to(page: str) -> None:
    """Callback: open ``page``. Runs before the next rerun, so the sidebar radio follows."""
    if page in SLUGS:
        st.session_state["navigation"] = page
