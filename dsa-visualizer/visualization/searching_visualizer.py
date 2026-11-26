"""Draw one frame of a search animation as a Matplotlib bar chart."""

from __future__ import annotations

from typing import Sequence

from matplotlib.figure import Figure
from matplotlib.patches import Patch

from algorithms.searching import SEARCH_ALGORITHMS, SearchStep
from algorithms.validation import Number, validate_array, validate_number
from visualization import theme
from visualization.playback import collect_frames

MAX_VALUE_LABELS = 40


def _fmt(value: Number) -> str:
    return f"{value:g}"


def build_search_frames(
    algorithm: str,
    data: Sequence[Number],
    target: Number,
    max_frames: int = 20_000,
) -> list[SearchStep]:
    """All frames for a search, starting with an untouched "start" frame.

    Raises:
        ValueError: unknown algorithm, or binary search on unsorted data.
        TypeError: invalid data or target.
    """
    if algorithm not in SEARCH_ALGORITHMS:
        raise ValueError(f"Unknown algorithm {algorithm!r}.")
    items = validate_array(data)
    validate_number(target, "target")
    frames = collect_frames(SEARCH_ALGORITHMS[algorithm](items, target),
                            max_frames=max_frames)
    is_binary = algorithm == "Binary Search"
    start = SearchStep("start", None, 0,
                       0 if is_binary else None,
                       len(items) - 1 if is_binary else None)
    return [start] + frames


def search_bar_colors(
    length: int, frames: Sequence[SearchStep], frame_index: int
) -> list[str]:
    """Colour for each bar at ``frames[frame_index]``.

    Grey = already checked, pale grey = ruled out (binary search),
    amber = being checked now, green = found.
    """
    step = frames[frame_index]
    colors = [theme.DEFAULT] * length
    if step.low is not None and step.high is not None:
        for index in range(length):
            if index < step.low or index > step.high:
                colors[index] = theme.DISCARDED
    for earlier in frames[:frame_index]:
        if earlier.action == "check" and earlier.index is not None:
            colors[earlier.index] = theme.CHECKED
    if step.index is not None:
        if step.action == "check":
            colors[step.index] = theme.COMPARE
        elif step.action == "found":
            colors[step.index] = theme.SORTED
    return colors


def describe_search_step(
    data: Sequence[Number], step: SearchStep, target: Number
) -> str:
    """One plain-English sentence describing the frame."""
    if step.action == "start":
        return f"Looking for {_fmt(target)}. Press Start or Next to begin."
    if step.action == "check" and step.index is not None:
        value = data[step.index]
        text = f"Checking position {step.index}: value {_fmt(value)}."
        if value == target:
            return text + " It matches the target!"
        if step.low is None:
            return text + " Not a match, move on to the next element."
        side = "right" if value < target else "left"
        size = "larger" if side == "right" else "smaller"
        return text + f" The target is {size}, so keep the {side} half."
    if step.action == "found":
        return (f"Found {_fmt(target)} at index {step.index} "
                f"after {step.comparisons} comparison(s).")
    if step.action == "not_found":
        return (f"{_fmt(target)} is not in the array "
                f"({step.comparisons} comparison(s)).")
    return ""


def draw_search_frame(
    data: Sequence[Number],
    frames: Sequence[SearchStep],
    frame_index: int,
    target: Number,
    title: str = "",
) -> Figure:
    """Render one search frame. Returns a Matplotlib ``Figure``."""
    values = list(data)
    count = len(values)
    step = frames[frame_index]
    fig = Figure(figsize=(8, 4.6), dpi=100, facecolor=theme.BACKGROUND,
                 layout="constrained")
    ax = fig.subplots()
    heading = f"{title}  |  " if title else ""
    ax.set_title(
        f"{heading}Target: {_fmt(target)}  |  Comparisons: {step.comparisons}",
        fontsize=11, color=theme.TEXT,
    )
    if count == 0:
        ax.text(0.5, 0.5, "Empty array", ha="center", va="center",
                fontsize=14, color=theme.MUTED, transform=ax.transAxes)
        ax.set_axis_off()
        return fig

    ax.bar(range(count), values, color=search_bar_colors(count, frames, frame_index),
           width=0.8)
    low, high = min(0, min(values)), max(0, max(values))
    padding = (high - low) * 0.12 or 1
    ax.set_ylim(low - (padding if low < 0 else 0), high + padding)
    if low < 0:
        ax.axhline(0, color=theme.TEXT, linewidth=0.8)
    if count <= MAX_VALUE_LABELS:
        for index, value in enumerate(values):
            ax.text(index, value, _fmt(value), ha="center",
                    va="bottom" if value >= 0 else "top", fontsize=9,
                    color=theme.TEXT)
        ax.set_xticks(range(count))
        ax.tick_params(axis="x", labelsize=8)
    else:
        ax.set_xticks([])

    # Binary search: mark low / mid / high under the axis.
    if step.low is not None and step.high is not None and step.action != "start":
        markers: dict[int, list[str]] = {}
        if step.low <= step.high:
            markers.setdefault(step.low, []).append("L")
            markers.setdefault(step.high, []).append("H")
        if step.action in ("check", "found") and step.index is not None:
            markers.setdefault(step.index, []).append("M")
        for index, labels in markers.items():
            ax.text(index, -0.17, "/".join(labels), ha="center", va="top",
                    fontsize=9, fontweight="bold", color=theme.TEXT,
                    transform=ax.get_xaxis_transform())
    ax.set_xlabel("Position in array")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)

    handles = [
        Patch(color=theme.COMPARE, label="Checking"),
        Patch(color=theme.CHECKED, label="Checked"),
        Patch(color=theme.DISCARDED, label="Ruled out"),
        Patch(color=theme.SORTED, label="Found"),
    ]
    fig.legend(handles=handles, loc="outside lower center", ncol=4,
               frameon=False, fontsize=9)
    return fig
