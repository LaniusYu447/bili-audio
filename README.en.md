# bili-audio

Save the audio track of a Bilibili video as a local file (m4a / mp3 / opus / wav).
**ffmpeg is bundled — nothing else to install.**

```bash
bili-audio BV1xx411c7mD
# -> ./some title [BV1xx411c7mD].m4a
```

[中文文档](README.md) · [Issues](https://github.com/LaniusYu447/bili-audio/issues)

## Why not just `yt-dlp -x`?

`yt-dlp -x` does the same job. This project only removes the recurring setup friction:

- ffmpeg ships with the package and is located automatically;
- failures become stable codes instead of raw English tracebacks;
- polite rate limiting is on by default;
- `--json` output for scripts, `--skip-existing` for repeat runs.

It is **not** a "downloads every site" tool. Bilibili is the supported target;
other sites usually work but are not covered by any promise.

## Install

Requires Python 3.10+. **Not on PyPI yet — install from GitHub.**

```bash
# straight from the release wheel (no git needed)
pip install https://github.com/LaniusYu447/bili-audio/releases/download/v0.1.0/bili_audio-0.1.0-py3-none-any.whl

# or from the repository
pip install "git+https://github.com/LaniusYu447/bili-audio.git"
pipx install "git+https://github.com/LaniusYu447/bili-audio.git"
```

## Usage

```bash
bili-audio BV1xx411c7mD                  # m4a, no re-encode
bili-audio BV1xx411c7mD -f mp3           # transcode to mp3 (320k)
bili-audio BV1xx411c7mD -o ./music       # output directory
bili-audio BV1xx411c7mD --dry-run        # metadata only
bili-audio BV1xx411c7mD --skip-existing
bili-audio BV1xx411c7mD --json
bili-audio BV1xx411c7mD --cookies cookies.txt   # higher bitrate
```

`m4a` keeps the original AAC stream; every other format is transcoded by ffmpeg.

## Exit codes

`0` ok · `2` bad arguments · `3` unavailable · `4` login required · `5` rate limited · `6` network · `7` output missing · `1` other.

## Limitations

- Audio only, no video.
- Multi-part videos: only the first part by default; batch download is planned.
- No bypass of paid or members-only content.
- Verified on Windows / Python 3.15 only.
- Bilibili changes its API; upgrade yt-dlp via `pip install -U bili-audio` when it does.

## Development

```bash
pip install -e ".[dev]"
pytest -q          # offline, no network
ruff check .
BILI_AUDIO_LIVE=1 pytest -m live -q   # opt-in network tests
```

## Legal

For personal study and offline listening only. No DRM bypass, no paid-content
bypass, no redistribution of media. You are responsible for respecting
Bilibili's terms of service and copyright law.

## License

[MIT](LICENSE)
