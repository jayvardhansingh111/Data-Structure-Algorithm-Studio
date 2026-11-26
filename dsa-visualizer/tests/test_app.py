"""End-to-end tests of the Streamlit app using Streamlit's AppTest harness."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from algorithms.sorting import SORTING_ALGORITHMS
from ui.learning_content import CATEGORIES, TOPICS

APP = str(Path(__file__).resolve().parents[1] / "app.py")


USER = {"user_id": "test-id", "full_name": "Test User", "email": "t@example.com",
        "username": "tester"}


@pytest.fixture(autouse=True)
def isolated_user_file(tmp_path, monkeypatch):
    """Never touch the real data/users.json from tests."""
    monkeypatch.setenv("DSA_STUDIO_USERS_FILE", str(tmp_path / "users.json"))


def open_page(name: str | None = None) -> AppTest:
    """Open the app as a signed-in user (the guard is tested in test_auth_app.py)."""
    at = AppTest.from_file(APP, default_timeout=60)
    at.session_state["authenticated"] = True
    at.session_state["current_user"] = dict(USER)
    at.run()
    if name:
        at.sidebar.radio(key="navigation").set_value(name).run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def use_custom(at: AppTest, prefix: str, text: str) -> AppTest:
    at.radio(key=f"{prefix}_source").set_value("Custom").run()
    at.text_input(key=f"{prefix}_custom").set_value(text).run()
    return at


def texts(elements) -> str:
    return " ".join(element.value for element in elements)


# ------------------------------------------------------------- navigation
def test_dashboard_lists_every_page():
    at = open_page()
    body = texts(at.markdown)
    for name in ("Sorting Visualizer", "Searching Visualizer",
                 "Data Structures Playground", "Complexity Analyzer", "DSA Learning"):
        assert name in body
    assert len(at.metric) == 4


@pytest.mark.parametrize("page", ["Sorting Visualizer", "Searching Visualizer",
                                  "Data Structures Playground", "Complexity Analyzer",
                                  "DSA Learning"])
def test_every_page_loads_without_errors(page):
    at = open_page(page)
    assert not at.error


# ---------------------------------------------------------------- sorting
def test_sorting_page_starts_on_the_first_frame():
    playback = open_page("Sorting Visualizer").session_state["sort_playback"]
    assert playback.index == 0 and playback.total > 2 and not playback.playing


@pytest.mark.parametrize("algorithm", list(SORTING_ALGORITHMS))
def test_every_algorithm_ends_sorted_in_the_ui(algorithm):
    at = open_page("Sorting Visualizer")
    use_custom(at, "sort", "5, 2, 9, 1, 7, 3")
    at.selectbox(key="sort_algorithm").set_value(algorithm).run()
    assert not at.exception
    final = at.session_state["sort_playback"].frames[-1]
    assert list(final.array) == [1, 2, 3, 5, 7, 9]


def test_step_buttons_and_slider_move_the_animation():
    at = open_page("Sorting Visualizer")
    at.button(key="sort_next").click().run()
    assert at.session_state["sort_playback"].index == 1
    at.button(key="sort_next").click().run()
    at.button(key="sort_prev").click().run()
    assert at.session_state["sort_playback"].index == 1
    at.slider(key="sort_frame").set_value(3).run()
    assert at.session_state["sort_playback"].index == 3
    at.button(key="sort_reset").click().run()
    assert at.session_state["sort_playback"].index == 0
    assert at.slider(key="sort_frame").value == 0


def test_start_plays_to_the_end_and_stops():
    at = open_page("Sorting Visualizer")
    use_custom(at, "sort", "2, 1")
    at.slider(key="sort_speed").set_value(10).run()
    at.button(key="sort_toggle").click().run()
    playback = at.session_state["sort_playback"]
    assert not at.exception
    assert playback.index == playback.total - 1 and not playback.playing


def test_changing_the_array_rebuilds_the_animation():
    at = open_page("Sorting Visualizer")
    at.button(key="sort_next").click().run()
    use_custom(at, "sort", "3, 1, 2")
    playback = at.session_state["sort_playback"]
    assert playback.index == 0 and list(playback.frames[0].array) == [3, 1, 2]


def test_random_array_size_and_regenerate():
    at = open_page("Sorting Visualizer")
    at.slider(key="sort_size").set_value(7).run()
    assert len(at.session_state["sort_data"]) == 7
    before = list(at.session_state["sort_data"])
    for _ in range(5):  # a random array could repeat by chance; try a few times
        at.button(key="sort_regenerate").click().run()
        if at.session_state["sort_data"] != before:
            break
    assert at.session_state["sort_data"] != before


def test_invalid_custom_array_shows_a_friendly_error():
    at = use_custom(open_page("Sorting Visualizer"), "sort", "1, two, 3")
    assert "not a number" in texts(at.error)
    assert not at.exception


def test_too_many_numbers_is_rejected():
    at = use_custom(open_page("Sorting Visualizer"), "sort", " ".join(["1"] * 51))
    assert "at most 50" in texts(at.error)


def test_empty_custom_array_is_rejected():
    at = use_custom(open_page("Sorting Visualizer"), "sort", "  ")
    assert "at least one" in texts(at.error)


# -------------------------------------------------------------- searching
def search_page(algorithm: str, data: str, target: str) -> AppTest:
    at = open_page("Searching Visualizer")
    at.radio(key="search_algorithm").set_value(algorithm).run()
    use_custom(at, "search", data)
    at.text_input(key="search_target").set_value(target).run()
    assert not at.exception
    return at


def test_linear_search_finds_target():
    at = search_page("Linear Search", "4, 8, 15, 16, 23, 42", "15")
    assert "Found 15 at index 2" in texts(at.success)
    assert at.session_state["search_playback"].frames[-1].comparisons == 3


def test_missing_target_shows_warning():
    at = search_page("Linear Search", "1, 2, 3", "99")
    assert "not in the array" in texts(at.warning)


def test_binary_search_sorts_unsorted_data_automatically():
    at = search_page("Binary Search", "9, 1, 5, 3, 7", "7")
    assert "Found 7 at index 3" in texts(at.success)  # sorted: 1 3 5 7 9


def test_binary_search_rejects_unsorted_data_when_autosort_is_off():
    at = search_page("Binary Search", "9, 1, 5", "5")
    at.checkbox(key="search_autosort").set_value(False).run()
    assert "needs a sorted array" in texts(at.error)
    assert not at.exception


def test_binary_search_accepts_sorted_data_without_autosort():
    at = search_page("Binary Search", "1, 3, 5, 7", "3")
    at.checkbox(key="search_autosort").set_value(False).run()
    assert not at.error and "Found 3" in texts(at.success)


def test_invalid_target_shows_error():
    at = search_page("Linear Search", "1, 2, 3", "abc")
    assert "not a valid number" in texts(at.error)


def test_pick_value_from_array_fills_the_target():
    at = search_page("Linear Search", "11, 22, 33", "0")
    at.button(key="search_pick").click().run()
    assert at.text_input(key="search_target").value in {"11", "22", "33"}


def test_search_stepping():
    at = search_page("Linear Search", "4, 8, 15", "15")
    at.button(key="search_next").click().run()
    assert at.session_state["search_playback"].index == 1
    assert not at.exception


# ------------------------------------------------------- data structures
def press(at: AppTest, key: str) -> AppTest:
    at.button(key=key).click().run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def set_text(at: AppTest, key: str, value: str) -> AppTest:
    at.text_input(key=key).set_value(value).run()
    return at


def structures() -> AppTest:
    return open_page("Data Structures Playground")


def test_stack_lifo_and_empty_errors():
    at = structures()
    press(at, "stack_pop")
    assert "empty stack" in texts(at.error)
    for value in ("1", "2"):
        set_text(at, "stack_value", value)
        press(at, "stack_push")
    assert at.session_state["ds_stack"].to_list() == [1, 2]
    press(at, "stack_peek")
    assert "top value is 2" in texts(at.success)
    press(at, "stack_pop")
    assert at.session_state["ds_stack"].to_list() == [1]
    press(at, "stack_clear")
    assert at.session_state["ds_stack"].is_empty()


def test_stack_rejects_empty_input():
    at = structures()
    set_text(at, "stack_value", "  ")
    press(at, "stack_push")
    assert "Please enter a value" in texts(at.error)


def test_queue_fifo_and_empty_errors():
    at = structures()
    press(at, "queue_dequeue")
    assert "empty queue" in texts(at.error)
    for value in ("A", "B"):
        set_text(at, "queue_value", value)
        press(at, "queue_enqueue")
    press(at, "queue_peek")
    assert "front value is 'A'" in texts(at.success)
    press(at, "queue_dequeue")
    assert at.session_state["ds_queue"].to_list() == ["B"]


def test_linked_list_operations_and_errors():
    at = structures()
    for value, key in (("2", "ll_end"), ("3", "ll_end"), ("1", "ll_begin")):
        set_text(at, "ll_value", value)
        press(at, key)
    assert at.session_state["ds_linked_list"].to_list() == [1, 2, 3]

    set_text(at, "ll_value", "9")
    at.number_input(key="ll_position").set_value(2).run()
    press(at, "ll_at")
    assert at.session_state["ds_linked_list"].to_list() == [1, 2, 9, 3]

    at.number_input(key="ll_position").set_value(50).run()
    press(at, "ll_at")
    assert "out of range" in texts(at.error)

    set_text(at, "ll_value", "9")
    press(at, "ll_search")
    assert at.session_state["ll_highlight"] == 2
    press(at, "ll_delete")
    assert at.session_state["ds_linked_list"].to_list() == [1, 2, 3]
    press(at, "ll_delete")
    assert "not found" in texts(at.error)
    press(at, "ll_traverse")
    assert "HEAD" in texts(at.success)


def test_bst_operations_and_errors():
    at = structures()
    press(at, "bst_example")
    assert len(at.session_state["ds_bst"]) == 9

    set_text(at, "bst_value", "7")
    press(at, "bst_search")
    assert at.session_state["bst_path"] == [8, 3, 6, 7]
    assert "Found 7" in texts(at.success)

    set_text(at, "bst_value", "5")
    press(at, "bst_search")
    assert "not in the tree" in texts(at.success)

    press(at, "bst_insert")
    assert 5 in at.session_state["ds_bst"].inorder()
    press(at, "bst_insert")
    assert "already exists" in texts(at.error)

    set_text(at, "bst_value", "99")
    press(at, "bst_delete")
    assert "not found" in texts(at.error)
    set_text(at, "bst_value", "abc")
    press(at, "bst_insert")
    assert "not a valid number" in texts(at.error)

    press(at, "bst_traverse")
    assert at.session_state["bst_path"] == at.session_state["ds_bst"].inorder()
    press(at, "bst_clear")
    assert len(at.session_state["ds_bst"]) == 0


@pytest.mark.parametrize("order, method", [
    ("Preorder (node, left, right)", "preorder"),
    ("Postorder (left, right, node)", "postorder"),
])
def test_bst_traversal_choices(order, method):
    at = structures()
    press(at, "bst_example")
    at.selectbox(key="bst_order").set_value(order).run()
    press(at, "bst_traverse")
    assert at.session_state["bst_path"] == getattr(at.session_state["ds_bst"], method)()


def test_hash_table_operations_and_errors():
    at = structures()
    press(at, "hash_get")
    assert "not found" in texts(at.error)

    set_text(at, "hash_key", "apple")
    press(at, "hash_put")
    assert at.session_state["ds_hash"].get("apple") == 1
    press(at, "hash_get")
    assert "maps to 1" in texts(at.success)

    set_text(at, "hash_key", "1.5")
    press(at, "hash_put")
    assert "Keys must be int or str" in texts(at.error)

    set_text(at, "hash_key", "apple")
    press(at, "hash_delete")
    assert "apple" not in at.session_state["ds_hash"]


def test_hash_table_example_shows_collisions_and_settings_reset_it():
    at = structures()
    press(at, "hash_example")
    table = at.session_state["ds_hash"]
    assert len(table) == 5 and table.collision_count() > 0
    at.selectbox(key="hash_capacity").set_value(16).run()
    assert len(at.session_state["ds_hash"]) == 0
    assert at.session_state["ds_hash"].capacity == 16
    press(at, "hash_example")
    press(at, "hash_clear")
    assert len(at.session_state["ds_hash"]) == 0


# -------------------------------------------------------------- complexity
def test_complexity_theory_tab_renders_tables():
    at = open_page("Complexity Analyzer")
    assert len(at.dataframe) >= 2


def test_running_a_benchmark_stores_results_and_shows_caveats():
    at = open_page("Complexity Analyzer")
    at.multiselect(key="bench_algorithms").set_value(["Merge Sort", "Quick Sort"])
    at.multiselect(key="bench_sizes").set_value([50, 100])
    at.slider(key="bench_repeats").set_value(1).run()
    press(at, "bench_run")
    results = at.session_state["bench_results"]
    assert len(results) == 4 and not at.error
    assert "prove" in texts(at.info)


def test_benchmark_needs_a_selection():
    at = open_page("Complexity Analyzer")
    at.multiselect(key="bench_algorithms").set_value([]).run()
    assert "at least one algorithm" in texts(at.info)
    assert not at.exception


def test_quadratic_warning_for_large_sizes():
    at = open_page("Complexity Analyzer")
    at.multiselect(key="bench_algorithms").set_value(["Bubble Sort"])
    at.multiselect(key="bench_sizes").set_value([1000]).run()
    assert "several seconds" in texts(at.warning)


def test_search_comparison_tab_has_no_exceptions():
    at = open_page("Complexity Analyzer")
    at.radio(key="search_bench_case").set_value("average").run()
    assert not at.exception


# ---------------------------------------------------------------- learning
def learning_page(category: str, topic: str) -> AppTest:
    at = open_page("DSA Learning")
    at.radio(key="learn_category").set_value(category).run()
    slug = category.lower().replace(" ", "_")
    at.selectbox(key=f"learn_topic_{slug}").set_value(topic).run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def test_learning_page_defaults_to_the_first_topic():
    at = open_page("DSA Learning")
    assert at.subheader[0].value == "Bubble Sort"
    assert len(at.tabs) == 6


@pytest.mark.parametrize("category, topic", [
    (category, topic) for category, names in CATEGORIES.items() for topic in names
])
def test_every_learning_topic_renders_all_sections(category, topic):
    at = learning_page(category, topic)
    assert at.subheader[0].value == topic
    assert len(at.expander) == len(TOPICS[topic].interview)
    assert TOPICS[topic].pseudocode in texts(at.code)
    assert not at.error


def test_learning_page_runs_the_real_code_for_the_example():
    at = learning_page("Sorting", "Merge Sort")
    assert "[3, 27, 38, 43]" in texts(at.success)
    at = learning_page("Searching", "Binary Search")
    assert "index 6" in texts(at.success)


def test_changing_category_keeps_the_page_working():
    at = open_page("DSA Learning")
    for category in ("Data Structures", "Searching", "Sorting"):
        at.radio(key="learn_category").set_value(category).run()
        assert not at.exception
        assert at.subheader[0].value == CATEGORIES[category][0]
