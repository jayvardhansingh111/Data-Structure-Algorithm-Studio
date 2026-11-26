"""Algorithm Complexity Analyzer page."""

from __future__ import annotations

import streamlit as st

from algorithms.sorting import SORTING_ALGORITHMS
from utils.benchmarks import (
    DATASET_KINDS,
    MAX_REPEATS,
    MAX_SIZE,
    TIMING_CAVEATS,
    run_search_benchmark,
    run_sort_benchmark,
)
from utils.complexity import (
    GROWTH_FUNCTIONS,
    SEARCHING_COMPLEXITY,
    SORTING_COMPLEXITY,
    algorithm_rows,
    growth_curve,
)
from utils.inputs import InputError, parse_size_list
from visualization.complexity_charts import (
    growth_chart,
    operations_chart,
    runtime_chart,
    search_comparisons_chart,
)

QUADRATIC = {"Bubble Sort", "Selection Sort", "Insertion Sort"}
SIZE_CHOICES = [50, 100, 200, 400, 800, 1000, 1500, MAX_SIZE]


def _theory_tab() -> None:
    st.subheader("Time and space complexity")
    st.write("Big-O describes how the cost *grows* as the input gets larger. "
             "It does not say how many milliseconds something takes.")
    st.markdown("**Sorting algorithms**")
    st.dataframe(algorithm_rows(SORTING_COMPLEXITY), hide_index=True)
    st.markdown("**Searching algorithms**")
    st.dataframe(algorithm_rows(SEARCHING_COMPLEXITY), hide_index=True)
    with st.expander("Notes on each algorithm"):
        for info in [*SORTING_COMPLEXITY.values(), *SEARCHING_COMPLEXITY.values()]:
            st.markdown(f"**{info.name}:** {info.note}")
    _growth_explorer()


def _growth_explorer() -> None:
    """Theoretical growth: choose the classes, the largest n and your own sizes."""
    st.subheader("Compare growth rates (theory)")
    classes = st.multiselect("Complexity classes", list(GROWTH_FUNCTIONS),
                             default=list(GROWTH_FUNCTIONS), key="growth_classes")
    first, second = st.columns(2)
    max_n = int(first.number_input("Largest input size n for the chart", min_value=3,
                                   max_value=1000, value=64, step=1, key="growth_max_n"))
    log_y = second.checkbox("Log scale", key="growth_log")
    if classes:
        st.plotly_chart(growth_chart(classes, max_n=max_n, log_y=log_y))
    else:
        st.info("Choose at least one complexity class to draw.")
    text = st.text_input("Your own input sizes (optional, comma separated)", key="growth_sizes",
                         placeholder="10, 100, 1000",
                         help="Shows the theoretical operation count for each size.")
    try:
        sizes = [n for n in parse_size_list(text, 1_000_000) if n >= 2]
    except InputError as exc:
        st.error(str(exc))
        return
    if sizes and classes:
        rows = [{"n": n, **{name: f"{growth_curve(name, [n])[0]:,.0f}" for name in classes}}
                for n in sorted(sizes)]
        st.dataframe(rows, hide_index=True)
        st.caption("Theoretical operation counts from the formulas. They are not measured "
                   "running times.")


def _run_benchmark(algorithms: list[str], sizes: list[int], dataset: str,
                   repeats: int, seed: int) -> None:
    bar = st.progress(0.0, text="Starting...")

    def update(done: int, total: int, label: str) -> None:
        """Progress callback for the benchmark runner."""
        bar.progress(done / total, text=f"Measured {label}")

    try:
        st.session_state["bench_results"] = run_sort_benchmark(
            algorithms, sizes, dataset, repeats, seed, progress=update)
    except (ValueError, RuntimeError) as exc:
        st.error(str(exc))
    finally:
        bar.empty()


def _sorting_benchmark_tab() -> None:
    st.subheader("Measure real running time")
    algorithms = st.multiselect("Algorithms", list(SORTING_ALGORITHMS),
                                default=["Insertion Sort", "Merge Sort", "Quick Sort"],
                                key="bench_algorithms")
    sizes = st.multiselect("Input sizes (n)", SIZE_CHOICES, default=[50, 100, 200, 400],
                           key="bench_sizes")
    custom_text = st.text_input(
        f"Your own sizes (optional, whole numbers from 1 to {MAX_SIZE}, comma separated)",
        key="bench_custom_sizes", placeholder="250, 600")
    try:
        sizes = sorted({*sizes, *parse_size_list(custom_text, MAX_SIZE)})
    except InputError as exc:
        st.error(str(exc))
        return
    first, second, third = st.columns(3)
    dataset = first.selectbox("Input type", list(DATASET_KINDS), key="bench_dataset",
                              format_func=lambda kind: kind.replace("_", " "))
    repeats = second.slider("Repeats per measurement", 1, MAX_REPEATS, 3, key="bench_repeats")
    seed = third.number_input("Random seed", min_value=0, value=0, step=1, key="bench_seed")

    if set(algorithms) & QUADRATIC and sizes and max(sizes) >= 1000:
        st.warning("Quadratic algorithms (Bubble, Selection, Insertion) can take several "
                   "seconds per measurement at n = 1000 or more.")
    if not algorithms or not sizes:
        st.info("Choose at least one algorithm and one input size.")
    elif st.button("Run benchmark", key="bench_run", type="primary"):
        _run_benchmark(algorithms, sizes, dataset, repeats, int(seed))

    results = st.session_state.get("bench_results")
    if not results:
        return
    st.info("**Read these results carefully:**\n\n"
            + "\n".join(f"- {caveat}" for caveat in TIMING_CAVEATS))
    log_scale = st.checkbox("Log scale (both axes)", key="bench_log")
    st.plotly_chart(runtime_chart(results, log_scale))
    first, second = st.columns(2)
    first.plotly_chart(operations_chart(results, "comparisons", log_scale))
    second.plotly_chart(operations_chart(results, "swaps", log_scale))
    with st.expander("Raw numbers"):
        st.dataframe([result.to_dict() for result in results], hide_index=True)


def _search_tab() -> None:
    st.subheader("Linear vs binary search")
    st.write("Counts how many comparisons each search needs on a sorted array. "
             "Only comparisons are shown, because both searches validate their input first, "
             "which would distort a timing chart.")
    sizes = st.multiselect("Array sizes (n)", [10, 50, 100, 500, 1000, 2000],
                           default=[10, 100, 1000], key="search_bench_sizes")
    case = st.radio("Case", ["worst", "average"], horizontal=True, key="search_bench_case",
                    format_func=lambda c: {"worst": "Worst (target missing)",
                                           "average": "Average (random present target)"}[c])
    if not sizes:
        st.info("Choose at least one array size.")
        return
    results = run_search_benchmark(sorted(sizes))
    st.plotly_chart(search_comparisons_chart(results, case))
    with st.expander("Raw numbers"):
        st.dataframe([result.to_dict() for result in results], hide_index=True)


def render() -> None:
    """Draw this page."""
    st.header("⏱️ Algorithm Complexity Analyzer")
    theory, sorting, searching = st.tabs(
        ["Theory", "Sorting benchmark", "Search comparisons"])
    with theory:
        _theory_tab()
    with sorting:
        _sorting_benchmark_tab()
    with searching:
        _search_tab()
