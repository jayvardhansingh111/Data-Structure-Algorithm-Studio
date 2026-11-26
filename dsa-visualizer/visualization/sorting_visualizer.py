"""Draw one frame of a sorting animation as a Matplotlib bar chart."""

from __future__ import annotations

from typing import Sequence

from matplotlib.figure import Figure
from matplotlib.patches import Patch

from algorithms.sorting import SORTING_ALGORITHMS, SortStep
from algorithms.validation import Number
from visualization import theme
from visualization.playback import collect_frames

ACTION_COLORS = {
    "compare": theme.COMPARE,
    "swap": theme.SWAP,
    "overwrite": theme.OVERWRITE,
    "pivot": theme.PIVOT,
    "merge_range": theme.MERGE_RANGE,
    "done": theme.SORTED,
}

ACTION_LABELS = {
    "start": "Original array",
    "compare": "Comparing",
    "swap": "Swapped",
    "overwrite": "Writing merged value",
    "pivot": "Pivot chosen",
    "merge_range": "Merging this range",
    "done": "Sorted!",
}

MAX_VALUE_LABELS = 40  # hide numbers above bars when there are more bars


def _fmt(value: Number) -> str:
    return f"{value:g}"


def bar_colors(step: SortStep, length: int) -> list[str]:
    """Colour for each bar in this frame (highlighted vs. default)."""
    colors = [theme.DEFAULT] * length
    highlight = ACTION_COLORS.get(step.action)
    if highlight is not None:
        for index in step.indices:
            if 0 <= index < length:
                colors[index] = highlight
    return colors


def describe_sort_step(step: SortStep) -> str:
    """One plain-English sentence describing the frame."""
    values = step.array
    idx = step.indices
    if step.action == "start":
        return "Original array. Press Start or Next to begin."
    if step.action == "compare" and len(idx) == 2:
        a, b = idx
        return f"Comparing {_fmt(values[a])} (position {a}) with {_fmt(values[b])} (position {b})."
    if step.action == "swap" and len(idx) == 2:
        return f"Swapped positions {idx[0]} and {idx[1]}."
    if step.action == "overwrite" and idx:
        return f"Wrote {_fmt(values[idx[0]])} into position {idx[0]}."
    if step.action == "pivot" and idx:
        return f"Using {_fmt(values[idx[0]])} (position {idx[0]}) as the pivot."
    if step.action == "merge_range" and idx:
        return f"Merging the sorted halves covering positions {idx[0]} to {idx[-1]}."
    if step.action == "done":
        return f"Finished: {step.comparisons} comparisons, {step.swaps} swaps."
    return ""


def build_sort_frames(
    algorithm: str, data: Sequence[Number], max_frames: int = 20_000
) -> list[SortStep]:
    """All animation frames for sorting ``data``, starting with the original.

    Raises:
        ValueError: for an unknown algorithm name.
        TypeError: for invalid input data.
        TooManyFramesError: if the animation would exceed ``max_frames``.
    """
    if algorithm not in SORTING_ALGORITHMS:
        raise ValueError(f"Unknown algorithm {algorithm!r}.")
    steps = SORTING_ALGORITHMS[algorithm](data)
    first = next(steps)  # validates the input before we build a start frame
    start = SortStep(tuple(data), "start")
    return collect_frames(
        _chain(first, steps), max_frames=max_frames, prefix=[start]
    )


def _chain(first: SortStep, rest):
    yield first
    yield from rest


def draw_sorting_frame(step: SortStep, title: str = "") -> Figure:
    """Render ``step`` as vertical bars. Returns a Matplotlib ``Figure``."""
    values = list(step.array)
    count = len(values)
    fig = Figure(figsize=(8, 4.6), dpi=100, facecolor=theme.BACKGROUND,
                 layout="constrained")
    ax = fig.subplots()
    label = ACTION_LABELS.get(step.action, step.action)
    heading = f"{title}  |  " if title else ""
    ax.set_title(
        f"{heading}{label}  |  Comparisons: {step.comparisons}  |  Swaps: {step.swaps}",
        fontsize=11, color=theme.TEXT,
    )
    if count == 0:
        ax.text(0.5, 0.5, "Empty array", ha="center", va="center",
                fontsize=14, color=theme.MUTED, transform=ax.transAxes)
        ax.set_axis_off()
        return fig

    ax.bar(range(count), values, color=bar_colors(step, count), width=0.8)
    low, high = min(0, min(values)), max(0, max(values))
    padding = (high - low) * 0.12 or 1
    ax.set_ylim(low - (padding if low < 0 else 0), high + padding)
    if low < 0:
        ax.axhline(0, color=theme.TEXT, linewidth=0.8)
    if count <= MAX_VALUE_LABELS:
        for index, value in enumerate(values):
            ax.text(index, value, _fmt(value), ha="center",
                    va="bottom" if value >= 0 else "top",
                    fontsize=9 if count <= 20 else 7, color=theme.TEXT)
        ax.set_xticks(range(count))
        ax.tick_params(axis="x", labelsize=8)
    else:
        ax.set_xticks([])
    ax.set_xlabel("Position in array")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)

    handles = [
        Patch(color=theme.COMPARE, label="Compare"),
        Patch(color=theme.SWAP, label="Swap"),
        Patch(color=theme.OVERWRITE, label="Write"),
        Patch(color=theme.PIVOT, label="Pivot"),
        Patch(color=theme.MERGE_RANGE, label="Merging"),
        Patch(color=theme.SORTED, label="Sorted"),
    ]
    fig.legend(handles=handles, loc="outside lower center", ncol=6,
               frameon=False, fontsize=9)
    return fig
