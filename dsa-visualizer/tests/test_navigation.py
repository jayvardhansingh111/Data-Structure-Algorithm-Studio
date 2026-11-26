"""Pure navigation helpers."""

import pytest

pytest.importorskip("streamlit")
from ui.navigation import PAGE_NAMES, SLUGS, page_for_slug  # noqa: E402


def test_every_page_round_trips_through_its_slug():
    assert len(set(SLUGS.values())) == len(PAGE_NAMES) == 6
    for name in PAGE_NAMES:
        assert page_for_slug(SLUGS[name]) == name


@pytest.mark.parametrize("bad", [None, "", "admin", 5, "../etc"])
def test_unknown_slugs_are_ignored(bad):
    assert page_for_slug(bad) is None
