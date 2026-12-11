"""Shared fake for yt-dlp so the test suite never touches the network."""

from __future__ import annotations

import pathlib

import pytest

import bili_audio.core as core


class FakeYoutubeDL:
    """Stands in for ``yt_dlp.YoutubeDL``; writes a tiny fake audio file."""

    root: pathlib.Path
    plan: dict = {}
    write_file = True
    requested = True
    written_name: str | None = None
    error: Exception | None = None
    last_options: dict = {}

    def __init__(self, options: dict) -> None:
        self.options = options
        FakeYoutubeDL.last_options = options

    def __enter__(self) -> FakeYoutubeDL:
        return self

    def __exit__(self, *exc: object) -> bool:
        return False

    def _home(self) -> pathlib.Path:
        """Honour ``paths.home`` exactly like yt-dlp does."""
        home = (self.options.get("paths") or {}).get("home")
        return pathlib.Path(home) if home else pathlib.Path(FakeYoutubeDL.root)

    def prepare_filename(self, info: dict) -> str:
        return str(self._home() / info["filename"])

    def extract_info(self, url: str, download: bool = False) -> dict:
        if FakeYoutubeDL.error is not None:
            raise FakeYoutubeDL.error
        info = dict(FakeYoutubeDL.plan)
        if download:
            if FakeYoutubeDL.write_file:
                name = FakeYoutubeDL.written_name or info["filename"]
                target = self._home() / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"fake-audio-bytes")
            if FakeYoutubeDL.requested:
                info["requested_downloads"] = [
                    {"filepath": str(self._home() / info["filename"])}
                ]
        return info


@pytest.fixture
def fake(monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path) -> type[FakeYoutubeDL]:
    FakeYoutubeDL.root = tmp_path
    FakeYoutubeDL.plan = {
        "id": "BV1xx411c7mD",
        "title": "测试视频",
        "uploader": "UP主",
        "duration": 61.5,
        "ext": "m4a",
        "filename": "测试视频 [BV1xx411c7mD].m4a",
        "webpage_url": "https://www.bilibili.com/video/BV1xx411c7mD",
    }
    FakeYoutubeDL.write_file = True
    FakeYoutubeDL.requested = True
    FakeYoutubeDL.written_name = None
    FakeYoutubeDL.error = None
    monkeypatch.setattr(core.yt_dlp, "YoutubeDL", FakeYoutubeDL)
    monkeypatch.setattr(core, "get_ffmpeg_exe", lambda: "C:/fake/ffmpeg/ffmpeg.exe")
    return FakeYoutubeDL
