"""Reusable Streamlit building blocks shared by the pages."""

from __future__ import annotations

import time
from typing import Callable, Sequence

import streamlit as st
from matplotlib.figure import Figure

from utils.inputs import EXAMPLE_ARRAY, InputError, parse_number_list, random_array
from visualization.playback import Playback, TooManyFramesError

MAX_ANIMATION_ITEMS = 50


def format_numbers(values: Sequence[float]) -> str:
    """Compact text for an array, e.g. ``3, 1.5, 9``."""
    return ", ".join(f"{value:g}" for value in values)


def _new_random_array(prefix: str, size: int) -> None:
    st.session_state[f"{prefix}_data"] = random_array(size, 1, 99)


def _set_custom_text(prefix: str, text: str) -> None:
    """Callback: replace the custom text box content (only when the user clicked)."""
    st.session_state[f"{prefix}_custom"] = text


def _fill_custom_with_random(prefix: str) -> None:
    """Callback: put a fresh random array into the custom box so it can be edited."""
    st.session_state[f"{prefix}_custom"] = format_numbers(random_array(10, 1, 99))


def array_input(prefix: str, default_size: int = 12) -> list[int | float] | None:
    """Let the user pick a random or custom array.

    Returns the array, or None (after showing an error) if the text is invalid.
    Widget keys are ``{prefix}_source``, ``{prefix}_size``, ``{prefix}_custom``.
    """
    source = st.radio("Array source", ["Random", "Custom"], horizontal=True,
                      key=f"{prefix}_source")
    if source == "Random":
        size = st.slider("Number of elements", 3, MAX_ANIMATION_ITEMS,
                         default_size, key=f"{prefix}_size")
        data_key = f"{prefix}_data"
        if data_key not in st.session_state or len(st.session_state[data_key]) != size:
            _new_random_array(prefix, size)
        st.button("🎲 Generate new random array", key=f"{prefix}_regenerate",
                  on_click=_new_random_array, args=(prefix, size))
        return list(st.session_state[data_key])

    st.session_state.setdefault(f"{prefix}_custom", format_numbers(EXAMPLE_ARRAY))
    text = st.text_input(
        f"Numbers (up to {MAX_ANIMATION_ITEMS}, separated by commas or spaces)",
        key=f"{prefix}_custom", placeholder="45, 12, 89, 23, 7, 56",
        help="Integers or decimals; negatives, zero and duplicates are fine. "
             "Your numbers are used exactly as typed.",
    )
    load, example, random_fill, clear = st.columns(4)
    load.button("Load custom array", key=f"{prefix}_load", use_container_width=True,
                help="Apply the numbers typed above.")
    example.button("Load example", key=f"{prefix}_example", use_container_width=True,
                   on_click=_set_custom_text, args=(prefix, format_numbers(EXAMPLE_ARRAY)))
    random_fill.button("Generate random", key=f"{prefix}_fill_random", use_container_width=True,
                       on_click=_fill_custom_with_random, args=(prefix,))
    clear.button("Clear input", key=f"{prefix}_clear", use_container_width=True,
                 on_click=_set_custom_text, args=(prefix, ""))
    try:
        return parse_number_list(text, MAX_ANIMATION_ITEMS)
    except InputError as exc:
        st.error(str(exc))
        return None


def ensure_playback(prefix: str, signature: tuple,
                    build_frames: Callable[[], list]) -> Playback | None:
    """Return the animation for ``signature``, rebuilding it when inputs change.

    Shows an error and returns None if the frames cannot be built.
    """
    playback_key, signature_key = f"{prefix}_playback", f"{prefix}_signature"
    if (st.session_state.get(signature_key) != signature
            or playback_key not in st.session_state):
        try:
            frames = build_frames()
        except (TooManyFramesError, ValueError, TypeError) as exc:
            st.session_state.pop(playback_key, None)
            st.session_state.pop(signature_key, None)
            st.error(str(exc))
            return None
        st.session_state[playback_key] = Playback(
            frames, speed=st.session_state.get(f"{prefix}_speed", 5))
        st.session_state[signature_key] = signature
    return st.session_state[playback_key]


def animation_player(prefix: str, playback: Playback,
                     draw: Callable[[int], Figure],
                     describe: Callable[[int], str]) -> None:
    """Controls (Start/Pause, Prev, Next, Reset, Speed, Step) plus the animation.

    Call this LAST on a page: while playing it loops inside the script, and
    anything rendered after it would not appear until playback ends.
    """
    frame_key, speed_key = f"{prefix}_frame", f"{prefix}_speed"
    start, back, forward, reset = st.columns(4)
    if playback.playing:
        start.button("⏸ Pause", key=f"{prefix}_toggle", on_click=playback.pause)
    else:
        start.button("▶ Start", key=f"{prefix}_toggle", on_click=playback.play)
    back.button("◀ Prev", key=f"{prefix}_prev", on_click=playback.step_back)
    forward.button("Next ▶", key=f"{prefix}_next", on_click=playback.step_forward)
    reset.button("↺ Reset", key=f"{prefix}_reset", on_click=playback.reset)

    st.slider("Speed", 1, 10, 5, key=speed_key,
              help="Higher speeds are faster and skip some frames.")
    playback.speed = st.session_state[speed_key]

    if playback.total > 1:
        st.session_state[frame_key] = playback.index  # keep slider in sync
        st.slider("Step", 0, playback.total - 1, key=frame_key,
                  on_change=lambda: playback.seek(st.session_state[frame_key]))

    figure_slot, note_slot = st.empty(), st.empty()

    def show() -> None:
        """Draw the current frame into the placeholders."""
        figure_slot.pyplot(draw(playback.index))
        note_slot.info(describe(playback.index))

    was_playing = playback.playing
    show()
    while playback.playing:
        time.sleep(playback.delay_seconds)
        playback.tick()
        show()
    if was_playing:
        st.rerun()  # refresh the buttons and slider after playback stops
