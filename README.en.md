# bili-audio

Save the audio track of a Bilibili video as a local file (m4a / mp3 / opus / wav).
**ffmpeg is bundled — nothing else to install.**

```bash
bili-audio BV1nrCizAE1Z
# -> ./some title [BV1nrCizAE1Z].m4a
```

Accepts a BV id, an av number, or a full URL.

[中文文档](README.md) · [Issues](https://github.com/LaniusYu447/bili-audio/issues)

## Install

```bash
pip install "git+https://github.com/LaniusYu447/bili-audio.git"
```

Requires Python 3.10+. Prebuilt wheels are attached to
[Releases](https://github.com/LaniusYu447/bili-audio/releases); once the PyPI
release is live, `pip install bili-audio` works too.

## Usage

```bash
bili-audio BV1nrCizAE1Z             # m4a, no re-encode
bili-audio BV1nrCizAE1Z -f mp3      # transcode to mp3 (320k)
bili-audio BV1nrCizAE1Z -o ./music  # output directory
bili-audio BV1nrCizAE1Z --dry-run   # metadata only
bili-audio BV1nrCizAE1Z --json      # for scripts
```

Higher bitrate needs your own cookies: `--cookies cookies.txt`.

## Why not just `yt-dlp -x`

Same job. This project only adds: bundled ffmpeg, stable error codes instead of
raw tracebacks, and polite rate limiting by default. **Bilibili is the supported
target**; other sites usually work but are not promised.

## Limitations

- Audio only; multi-part videos download only the first part.
- No bypass of paid / members-only / geo-restricted content.
- Verified on Windows + Python 3.15; CI covers Linux.

## Docs

[Usage](docs/USAGE.md) · [Code tour](docs/CODE-TOUR.md) · [Publishing](PUBLISH.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## Legal

For personal study and offline listening only. No DRM bypass, no redistribution
of media. Respect Bilibili's terms of service and copyright law.

## License

[MIT](LICENSE)
