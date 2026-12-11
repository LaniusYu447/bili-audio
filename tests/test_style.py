from __future__ import annotations

import io

from bili_audio import style


def test_human_bytes() -> None:
    assert style.human_bytes(512) == "512 B"
    assert style.human_bytes(2048) == "2.0 KB"
    assert style.human_bytes(5 * 1024 * 1024) == "5.0 MB"


def test_human_speed_and_eta() -> None:
    assert style.human_speed(None) == "--"
    assert style.human_speed(1024) == "1.0 KB/s"
    assert style.human_eta(None) == "--"
    assert style.human_eta(9) == "9s"
    assert style.human_eta(75) == "1m15s"
    assert style.human_eta(3700) == "1h01m"


def test_human_duration() -> None:
    assert style.human_duration(None) == "--"
    assert style.human_duration(70) == "1:10"
    assert style.human_duration(3725) == "1:02:05"


def test_progress_bar_bounds() -> None:
    assert style.progress_bar(0, width=4) == "[░░░░]"
    assert style.progress_bar(1, width=4) == "[████]"
    assert style.progress_bar(0.5, width=4) == "[██░░]"
    assert style.progress_bar(2, width=4) == "[████]"


def test_style_disabled_is_plain() -> None:
    painter = style.Style(False)
    assert painter("hi", "bold", "cyan") == "hi"


def test_style_enabled_wraps_with_ansi() -> None:
    painter = style.Style(True)
    painted = painter("hi", "bold", "green")
    assert painted.startswith("\x1b[")
    assert painted.endswith("\x1b[0m")
    assert "hi" in painted


def test_color_disabled_for_non_tty(monkeypatch) -> None:
    monkeypatch.delenv("NO_COLOR", raising=False)
    assert style.color_enabled(io.StringIO()) is False


def test_no_color_env_wins(monkeypatch) -> None:
    monkeypatch.setenv("NO_COLOR", "1")
    assert style.color_enabled(io.StringIO()) is False
