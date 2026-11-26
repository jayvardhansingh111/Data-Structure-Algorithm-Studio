"""Animation controller: Start / Pause / Reset / Step / Speed, no UI code.

``Playback`` only tracks *which frame* should be shown. The Streamlit page
(Phase 6) calls ``tick()`` on a timer and draws ``current``. Keeping this
logic UI-free makes it easy to unit test.
"""

from __future__ import annotations

from typing import Generic, Iterable, Sequence, TypeVar

T = TypeVar("T")

MIN_SPEED = 1
MAX_SPEED = 10


class TooManyFramesError(ValueError):
    """Raised when an animation would need more frames than allowed."""


def collect_frames(
    steps: Iterable[T],
    max_frames: int = 20_000,
    prefix: Sequence[T] = (),
) -> list[T]:
    """Consume ``steps`` into a list, optionally starting with ``prefix``.

    Raises:
        TooManyFramesError: if more than ``max_frames`` frames are produced,
            which protects the app from huge animations.
    """
    frames: list[T] = list(prefix)
    for step in steps:
        frames.append(step)
        if len(frames) > max_frames:
            raise TooManyFramesError(
                f"This input needs more than {max_frames} animation frames. "
                "Try a smaller array."
            )
    return frames


class Playback(Generic[T]):
    """Tracks the current frame of an animation."""

    def __init__(self, frames: Sequence[T], speed: int = 5) -> None:
        if len(frames) == 0:
            raise ValueError("An animation needs at least one frame.")
        self._frames = list(frames)
        self._index = 0
        self.playing = False
        self._speed = MIN_SPEED
        self.speed = speed

    @property
    def speed(self) -> int:
        """Playback speed from 1 (slowest) to 10 (fastest)."""
        return self._speed

    @speed.setter
    def speed(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Speed must be an integer.")
        if not MIN_SPEED <= value <= MAX_SPEED:
            raise ValueError(f"Speed must be between {MIN_SPEED} and {MAX_SPEED}.")
        self._speed = value

    @property
    def delay_seconds(self) -> float:
        """Pause between ticks: 0.6 s at speed 1 down to 0.06 s at speed 10."""
        return 0.6 / self._speed

    @property
    def steps_per_tick(self) -> int:
        """Frames skipped per tick. Speeds above 5 advance several frames."""
        return 1 if self._speed <= 5 else self._speed - 4

    @property
    def index(self) -> int:
        """Position of the current frame."""
        return self._index

    @property
    def total(self) -> int:
        """Number of frames."""
        return len(self._frames)

    @property
    def current(self) -> T:
        """The frame to show now."""
        return self._frames[self._index]

    @property
    def frames(self) -> list[T]:
        """All frames (a copy)."""
        return list(self._frames)

    @property
    def is_finished(self) -> bool:
        """True on the last frame."""
        return self._index == len(self._frames) - 1

    @property
    def progress(self) -> float:
        """Fraction complete, from 0.0 to 1.0."""
        if len(self._frames) == 1:
            return 1.0
        return self._index / (len(self._frames) - 1)

    def play(self) -> None:
        """Start (or resume). Restarts from the beginning if finished."""
        if self.is_finished:
            self._index = 0
        self.playing = not self.is_finished

    def pause(self) -> None:
        """Stop playing but stay on the current frame."""
        self.playing = False

    def reset(self) -> None:
        """Go back to the first frame and stop."""
        self._index = 0
        self.playing = False

    def step_forward(self) -> None:
        """Pause and move one frame ahead (stays at the last frame)."""
        self.playing = False
        self._index = min(self._index + 1, len(self._frames) - 1)

    def step_back(self) -> None:
        """Pause and move one frame back (stays at the first frame)."""
        self.playing = False
        self._index = max(self._index - 1, 0)

    def seek(self, index: int) -> None:
        """Pause and jump to ``index``.

        Raises:
            IndexError: if ``index`` is outside the animation.
        """
        if not 0 <= index < len(self._frames):
            raise IndexError(
                f"Frame {index} is out of range (0 to {len(self._frames) - 1})."
            )
        self.playing = False
        self._index = index

    def tick(self) -> bool:
        """Advance if playing. Returns True if the frame changed.

        Playback stops automatically on the last frame.
        """
        if not self.playing:
            return False
        self._index = min(self._index + self.steps_per_tick, len(self._frames) - 1)
        if self.is_finished:
            self.playing = False
        return True
