"""Tiny, dependency-free terminal styling helpers.

The CLI must stay readable in scripts and pipes, so every helper here is a
no-op when colour is disabled.
"""

from __future__ import annotations

import os
import sys
from typing import IO

_CODES = {
    "reset": "0",
    "bold": "1",
    "dim": "2",
    "red": "31",
    "green": "32",
    "yellow": "33",
    "cyan": "36",
    "gray": "90",
}


def _enable_windows_vt() -> bool:
    """Turn on ANSI escape processing for the Windows console."""
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            return False
        return bool(kernel32.SetConsoleMode(handle, mode.value | 0x0004))
    except Exception:
        return False


def color_enabled(stream: IO[str] | None = None) -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("TERM") == "dumb":
        return False
    target = stream if stream is not None else sys.stdout
    try:
        if not target.isatty():
            return False
    except Exception:
        return False
    if os.name == "nt":
        return _enable_windows_vt()
    return True


class Style:
    """Callable painter: ``style("text", "bold", "cyan")``."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def __call__(self, text: str, *styles: str) -> str:
        if not self.enabled or not styles:
            return text
        prefix = "".join(f"\x1b[{_CODES[name]}m" for name in styles if name in _CODES)
        return f"{prefix}{text}\x1b[0m" if prefix else text


def human_bytes(size: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def human_speed(bytes_per_second: float | None) -> str:
    if not bytes_per_second:
        return "--"
    return f"{human_bytes(bytes_per_second)}/s"


def human_eta(seconds: float | None) -> str:
    if seconds is None or seconds < 0:
        return "--"
    total = int(seconds)
    if total < 60:
        return f"{total}s"
    minutes, sec = divmod(total, 60)
    if minutes < 60:
        return f"{minutes}m{sec:02d}s"
    hours, minutes = divmod(minutes, 60)
    return f"{hours}h{minutes:02d}m"


def human_duration(seconds: float | None) -> str:
    if not seconds:
        return "--"
    total = int(seconds)
    minutes, sec = divmod(total, 60)
    if minutes < 60:
        return f"{minutes}:{sec:02d}"
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{sec:02d}"


def progress_bar(fraction: float, width: int = 16) -> str:
    ratio = 0.0 if fraction < 0 else 1.0 if fraction > 1 else fraction
    filled = int(ratio * width)
    return "[" + "█" * filled + "░" * (width - filled) + "]"
