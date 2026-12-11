# bili-audio

Save the **audio** of a Bilibili video as a local file (mp3 / m4a). No login, no
separate ffmpeg install.

## How to use (three steps)

1. Open the video on Bilibili, press `Ctrl + L` then `Ctrl + C` to copy the URL;
2. Double-click **下载B站音频** on the desktop;
3. Wait 10–30 seconds — a **B站音频** folder opens with the mp3 inside.

If the clipboard is empty it tells you to copy a link first; a failure shows
`[失败] 退出码 N` and the table below explains it.

## Command line (optional)

```bash
pip install "git+https://github.com/LaniusYu447/bili-audio.git"

bili-audio BV1saCezhEDj            # m4a by default, no re-encode
bili-audio BV1saCezhEDj -f mp3     # transcode to mp3
bili-audio BV1saCezhEDj -o ./music # output directory
```

A BV id, an av number, or a full URL all work. Higher bitrate needs your own
cookies: `--cookies cookies.txt`.

## Troubleshooting

| Message | Meaning |
|---|---|
| clipboard is empty | copy a Bilibili link first |
| `[失败] 退出码 2` | bad arguments (unsupported format) |
| `[失败] 退出码 3` | video deleted, geo-restricted or invisible |
| `[失败] 退出码 4` | login required (members-only or private) |
| `[失败] 退出码 5` | rate limited, wait a few minutes |
| `[失败] 退出码 6` | network problem, retry |

## Study and compliance

> For **personal study, offline listening and backup** only.
>
> - No bypass of paid content, members-only videos, geo-restriction or any DRM;
> - No hosting or redistribution of media, no bundled accounts or cookies;
> - Respect Bilibili's terms of service and copyright law; the downloaded
>   material belongs to its original author, get permission before reuse;
> - You are responsible for any rate limiting or account action caused by
>   excessive requests.

## License

[MIT](LICENSE)
