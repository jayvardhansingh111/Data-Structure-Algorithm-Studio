"""Interactive Plotly charts for the Complexity Analyzer page."""

from __future__ import annotations

from typing import Sequence

import plotly.graph_objects as go

from utils.benchmarks import BenchmarkResult, SearchBenchmarkResult
from utils.complexity import GROWTH_FUNCTIONS, growth_curve


def _style(fig: go.Figure, title: str, x_title: str, y_title: str,
           log_y: bool = False, log_x: bool = False) -> go.Figure:
    fig.update_layout(
        title=title,
        template="plotly_white",
        xaxis_title=x_title,
        yaxis_title=y_title,
        xaxis_type="log" if log_x else "linear",
        yaxis_type="log" if log_y else "linear",
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "x": 0},
        margin={"l": 60, "r": 20, "t": 90, "b": 50},
        hovermode="x unified",
    )
    return fig


def _empty(title: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text="No data yet. Run a benchmark first.",
                       x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False)
    fig.update_layout(title=title, template="plotly_white",
                      xaxis={"visible": False}, yaxis={"visible": False})
    return fig


def _group_by_algorithm(results: Sequence) -> dict[str, list]:
    groups: dict[str, list] = {}
    for result in results:
        groups.setdefault(result.algorithm, []).append(result)
    for items in groups.values():
        items.sort(key=lambda item: item.size)
    return groups


def runtime_chart(results: Sequence[BenchmarkResult], log_scale: bool = False,
                  title: str = "Measured execution time") -> go.Figure:
    """Median time per input size; error bars span min to max."""
    if not results:
        return _empty(title)
    fig = go.Figure()
    for algorithm, items in _group_by_algorithm(results).items():
        fig.add_trace(go.Scatter(
            x=[r.size for r in items],
            y=[r.median_ms for r in items],
            mode="lines+markers",
            name=algorithm,
            error_y={
                "type": "data", "symmetric": False,
                "array": [r.max_ms - r.median_ms for r in items],
                "arrayminus": [r.median_ms - r.min_ms for r in items],
            },
            hovertemplate="n=%{x}: %{y:.2f} ms",
        ))
    dataset = results[0].dataset.replace("_", " ")
    return _style(fig, f"{title} ({dataset} data)", "Input size (n)",
                  "Median time (ms)", log_y=log_scale, log_x=log_scale)


def operations_chart(results: Sequence[BenchmarkResult], metric: str = "comparisons",
                     log_scale: bool = False) -> go.Figure:
    """Exact comparison or swap counts per input size."""
    if metric not in ("comparisons", "swaps"):
        raise ValueError("metric must be 'comparisons' or 'swaps'.")
    title = f"Number of {metric}"
    if not results:
        return _empty(title)
    fig = go.Figure()
    for algorithm, items in _group_by_algorithm(results).items():
        fig.add_trace(go.Scatter(
            x=[r.size for r in items],
            y=[getattr(r, metric) for r in items],
            mode="lines+markers", name=algorithm,
            hovertemplate="n=%{x}: %{y:,}",
        ))
    return _style(fig, title, "Input size (n)", f"Total {metric}",
                  log_y=log_scale, log_x=log_scale)


def search_comparisons_chart(results: Sequence[SearchBenchmarkResult],
                             case: str = "worst",
                             log_scale: bool = False) -> go.Figure:
    """Comparisons needed by each search algorithm as the array grows."""
    if case not in ("worst", "average"):
        raise ValueError("case must be 'worst' or 'average'.")
    title = f"Search comparisons ({case} case)"
    if not results:
        return _empty(title)
    fig = go.Figure()
    for algorithm, items in _group_by_algorithm(results).items():
        values = [r.worst_comparisons if case == "worst" else r.average_comparisons
                  for r in items]
        fig.add_trace(go.Scatter(
            x=[r.size for r in items], y=values, mode="lines+markers",
            name=algorithm, hovertemplate="n=%{x}: %{y:,.1f}",
        ))
    return _style(fig, title, "Array size (n)", "Comparisons",
                  log_y=log_scale, log_x=log_scale)


def growth_chart(notations: Sequence[str] | None = None, max_n: int = 64,
                 log_y: bool = False) -> go.Figure:
    """Theoretical growth curves, to show why big-O classes differ."""
    if max_n < 3:
        raise ValueError("max_n must be at least 3.")
    names = list(notations) if notations else list(GROWTH_FUNCTIONS)
    sizes = list(range(2, max_n + 1))
    fig = go.Figure()
    for name in names:
        fig.add_trace(go.Scatter(x=sizes, y=growth_curve(name, sizes),
                                 mode="lines", name=name))
    return _style(fig, "How cost grows with input size (theoretical)",
                  "Input size (n)", "Relative number of operations", log_y=log_y)
