"""Tests for visualization/playback.py."""

import pytest

from visualization.playback import (
    MAX_SPEED,
    Playback,
    TooManyFramesError,
    collect_frames,
)


def make(total=5, speed=5):
    return Playback(list(range(total)), speed=speed)


def test_starts_paused_on_first_frame():
    playback = make()
    assert playback.index == 0 and playback.current == 0
    assert playback.playing is False and playback.total == 5


def test_empty_frames_rejected():
    with pytest.raises(ValueError):
        Playback([])


def test_tick_does_nothing_when_paused():
    playback = make()
    assert playback.tick() is False and playback.index == 0


def test_play_and_tick_advance_then_stop_at_end():
    playback = make(total=3, speed=1)
    playback.play()
    assert playback.tick() is True and playback.index == 1
    assert playback.tick() is True and playback.index == 2
    assert playback.is_finished and playback.playing is False
    assert playback.tick() is False


def test_play_after_finish_restarts():
    playback = make(total=3)
    playback.seek(2)
    playback.play()
    assert playback.index == 0 and playback.playing is True


def test_pause_keeps_position():
    playback = make(speed=1)
    playback.play()
    playback.tick()
    playback.pause()
    assert playback.index == 1 and playback.playing is False


def test_reset_returns_to_start_and_stops():
    playback = make(speed=1)
    playback.play()
    playback.tick()
    playback.reset()
    assert playback.index == 0 and playback.playing is False


def test_step_forward_and_back_clamp_at_edges():
    playback = make(total=3)
    playback.step_back()
    assert playback.index == 0
    for _ in range(5):
        playback.step_forward()
    assert playback.index == 2
    playback.step_back()
    assert playback.index == 1


def test_stepping_pauses_playback():
    playback = make()
    playback.play()
    playback.step_forward()
    assert playback.playing is False


def test_seek_validates_range():
    playback = make(total=4)
    playback.seek(3)
    assert playback.index == 3
    for bad in (-1, 4):
        with pytest.raises(IndexError):
            playback.seek(bad)


def test_single_frame_animation():
    playback = Playback(["only"])
    assert playback.progress == 1.0 and playback.is_finished
    playback.play()
    assert playback.playing is False


def test_progress_fraction():
    playback = make(total=5)
    playback.seek(2)
    assert playback.progress == 0.5


@pytest.mark.parametrize("bad", [0, 11, -1, 2.5, "5", True])
def test_invalid_speed_rejected(bad):
    with pytest.raises(ValueError):
        make(speed=bad)


def test_faster_speed_means_shorter_delay_and_bigger_jumps():
    slow, fast = make(speed=1), make(speed=MAX_SPEED)
    assert fast.delay_seconds < slow.delay_seconds
    assert slow.steps_per_tick == 1
    assert fast.steps_per_tick > 1


def test_big_jump_never_overshoots():
    playback = make(total=4, speed=MAX_SPEED)
    playback.play()
    playback.tick()
    assert playback.index == 3 and playback.playing is False


def test_collect_frames_with_prefix():
    assert collect_frames(iter([2, 3]), prefix=[1]) == [1, 2, 3]


def test_collect_frames_limit():
    with pytest.raises(TooManyFramesError, match="smaller"):
        collect_frames(iter(range(100)), max_frames=10)
