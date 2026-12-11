"""Opt-in tests that hit the real network.

Run with ``BILI_AUDIO_LIVE=1 pytest -m live``; CI never enables them.
"""

from __future__ import annotations

import os
import pathlib

import pytest

from bili_audio import core

pytestmark = pytest.mark.live

# A short public video (~70s) so the live test stays fast. Override with
# BILI_AUDIO_BV when it disappears.
BV = os.environ.get("BILI_AUDIO_BV", "BV1saCezhEDj")


@pytest.mark.skipif(
    os.environ.get("BILI_AUDIO_LIVE") != "1", reason="set BILI_AUDIO_LIVE=1 to run"
)
def test_live_probe() -> None:
    info = core.probe(BV)
    assert info["title"]
    assert info["id"]


@pytest.mark.skipif(
    os.environ.get("BILI_AUDIO_LIVE") != "1", reason="set BILI_AUDIO_LIVE=1 to run"
)
def test_live_extract(tmp_path: pathlib.Path) -> None:
    result = core.extract(BV, tmp_path, "mp3")
    assert result.file.exists()
    assert result.size > 1024
