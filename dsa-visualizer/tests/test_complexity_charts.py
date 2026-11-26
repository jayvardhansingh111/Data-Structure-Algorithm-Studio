"""Tests for visualization/complexity_charts.py."""

import plotly.graph_objects as go
import pytest

from utils.benchmarks import run_search_benchmark, run_sort_benchmark
from visualization.complexity_charts import (
    growth_chart,
    operations_chart,
    runtime_chart,
    search_comparisons_chart,
)

ALGORITHMS = ["Merge Sort", "Bubble Sort"]


@pytest.fixture(scope="module")
def sort_results():
    return run_sort_benchmark(ALGORITHMS, [10, 30, 20], "random", repeats=2)


def check_serializable(fig):
    assert isinstance(fig, go.Figure)
    assert fig.to_json()  # fails if the figure holds unserializable data


def test_runtime_chart_has_one_trace_per_algorithm(sort_results):
    fig = runtime_chart(sort_results)
    check_serializable(fig)
    assert [trace.name for trace in fig.data] == ALGORITHMS
    assert "random" in fig.layout.title.text


def test_runtime_chart_points_are_sorted_by_size(sort_results):
    for trace in runtime_chart(sort_results).data:
        assert list(trace.x) == [10, 20, 30]


def test_runtime_chart_error_bars_are_non_negative(sort_results):
    for trace in runtime_chart(sort_results).data:
        assert all(v >= 0 for v in trace.error_y.array)
        assert all(v >= 0 for v in trace.error_y.arrayminus)


def test_log_scale_option(sort_results):
    fig = runtime_chart(sort_results, log_scale=True)
    assert fig.layout.yaxis.type == "log" and fig.layout.xaxis.type == "log"
    assert runtime_chart(sort_results).layout.yaxis.type == "linear"


@pytest.mark.parametrize("metric", ["comparisons", "swaps"])
def test_operations_chart(sort_results, metric):
    fig = operations_chart(sort_results, metric)
    check_serializable(fig)
    assert len(fig.data) == 2
    assert metric in fig.layout.title.text


def test_operations_chart_rejects_unknown_metric(sort_results):
    with pytest.raises(ValueError, match="metric"):
        operations_chart(sort_results, "cache misses")


def test_empty_results_give_a_placeholder_figure():
    for fig in (runtime_chart([]), operations_chart([]), search_comparisons_chart([])):
        check_serializable(fig)
        assert len(fig.data) == 0
        assert "No data" in fig.layout.annotations[0].text


@pytest.mark.parametrize("case", ["worst", "average"])
def test_search_chart(case):
    fig = search_comparisons_chart(run_search_benchmark([10, 100, 1000]), case)
    check_serializable(fig)
    linear, binary = fig.data
    assert linear.name == "Linear Search" and binary.name == "Binary Search"
    assert binary.y[-1] < linear.y[-1]


def test_search_chart_rejects_unknown_case():
    with pytest.raises(ValueError, match="case"):
        search_comparisons_chart([], "best")


def test_growth_chart_defaults_to_all_classes_and_orders_them():
    fig = growth_chart(max_n=50)
    check_serializable(fig)
    assert len(fig.data) == 5
    last_values = [trace.y[-1] for trace in fig.data]
    assert last_values == sorted(last_values)  # O(1) lowest ... O(n²) highest


def test_growth_chart_subset_and_log_axis():
    fig = growth_chart(["O(n)", "O(n²)"], max_n=20, log_y=True)
    assert [t.name for t in fig.data] == ["O(n)", "O(n²)"]
    assert fig.layout.yaxis.type == "log"


def test_growth_chart_errors():
    with pytest.raises(ValueError):
        growth_chart(max_n=2)
    with pytest.raises(ValueError, match="Unknown notation"):
        growth_chart(["O(2^n)"])
