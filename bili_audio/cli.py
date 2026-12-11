"""Command line shell around :mod:`bili_audio.core`.

Three output modes:

* ``--json``  machine readable, one JSON object on stdout;
* ``-q``      only the saved path on stdout (also the default when piped);
* default     human friendly: header, live progress, result card on stderr.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Sequence

from . import __version__
from .core import DEFAULT_NAMING, FORMATS, Extraction, extract, probe
from .errors import ExtractError
from .style import (
    Style,
    color_enabled,
    human_bytes,
    human_duration,
    human_eta,
    human_speed,
    progress_bar,
)

EXIT_CODES = {
    "bad-format": 2,
    "bad-input": 2,
    "unavailable": 3,
    "auth-required": 4,
    "rate-limited": 5,
    "network": 6,
    "missing-output": 7,
    "unknown": 1,
}

HINTS = {
    "bad-format": "格式不支持",
    "bad-input": "链接或参数不对",
    "unavailable": "视频不可用（已删除、地区限制或稿件不可见）",
    "auth-required": "需要登录（大会员或私密视频），可用 --cookies cookies.txt",
    "rate-limited": "请求太快被限流，等几分钟再试",
    "network": "网络问题，重试即可",
    "missing-output": "下载完成但找不到文件，检查目录权限",
    "unknown": "未知错误",
}


class Pretty:
    """Human output. Progress goes to stderr so stdout stays clean."""

    def __init__(self, stream=None) -> None:
        self.stream = stream or sys.stderr
        self.style = Style(color_enabled(self.stream))
        self.line_open = False
        self.title_shown = False
        self.download_done = False
        self.post_started = False

    def header(self) -> None:
        name = self.style("bili-audio", "bold", "cyan")
        version = self.style(__version__, "gray")
        self.stream.write(f"\n  {name} {version}\n\n")

    def hook(self, info: dict) -> None:
        """Receives yt-dlp progress / post-processor dictionaries."""
        if not self.title_shown:
            title = (info.get("info_dict") or {}).get("title") or info.get("title")
            if title:
                self.stream.write(f"  {self.style('·', 'gray')} {self.style(title, 'bold')}\n")
                self.title_shown = True

        status = info.get("status")

        # Post-processor events carry the processor name; keep them separate so
        # a slow transcode still shows something.
        if info.get("postprocessor"):
            if status == "started" and not self.post_started:
                self.post_started = True
                self._end_line()
                self.stream.write(f"  {self.style('·', 'gray')} 正在转码…\n")
            return

        if status == "downloading":
            self._progress(info)
            return

        # yt-dlp reports "finished" more than once (per file and per fragment);
        # print the line only for the first one.
        if status == "finished" and not self.download_done:
            self.download_done = True
            self._end_line()
            self.stream.write(f"  {self.style('·', 'gray')} 下载完成，正在处理音频…\n")

    def _progress(self, info: dict) -> None:
        total = info.get("total_bytes") or info.get("total_bytes_estimate") or 0
        done = info.get("downloaded_bytes") or 0
        fraction = (done / total) if total else 0.0
        bar = self.style(progress_bar(fraction), "cyan")
        speed = human_speed(info.get("speed"))
        eta = human_eta(info.get("eta"))
        line = f"  {bar} {fraction * 100:3.0f}%  {speed}  ETA {eta}"
        self.stream.write("\r" + line + "   ")
        self.stream.flush()
        self.line_open = True

    def _end_line(self) -> None:
        if self.line_open:
            self.stream.write("\r" + " " * 72 + "\r")
            self.stream.flush()
            self.line_open = False

    def saved(self, result: Extraction) -> None:
        self._end_line()
        size = human_bytes(result.size)
        length = human_duration(result.duration)
        marked = self.style("✔", "green")
        path = self.style(str(result.file), "bold")
        self.stream.write(f"  {marked} 已保存 {path}\n")
        self.stream.write(f"    {self.style(size, 'gray')} · {self.style(length, 'gray')}\n\n")
        self.stream.flush()

    def skipped(self, result: Extraction) -> None:
        self._end_line()
        self.stream.write(f"  {self.style('·', 'gray')} 已存在，跳过：{result.file}\n\n")

    def failure(self, exc: ExtractError) -> None:
        self._end_line()
        hint = HINTS.get(exc.code, "未知错误")
        code = self.style(f"({exc.code})", "gray")
        self.stream.write(f"\n  {self.style('✖', 'red')} {hint} {code}\n")
        if exc.code == "unknown" and exc.args:
            self.stream.write(f"    {self.style(str(exc.args[0]), 'gray')}\n")
        self.stream.write("\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bili-audio",
        description="把 B 站视频的音轨保存成本地音频文件（ffmpeg 已内置）。",
        epilog="示例：bili-audio BV1nrCizAE1Z -f mp3 -o D:\\音乐",
    )
    parser.add_argument("url", help="视频链接、BV 号或 av 号。")
    parser.add_argument("-o", "--out", default=".", help="输出目录，默认当前目录。")
    parser.add_argument(
        "-f",
        "--format",
        default="m4a",
        choices=FORMATS,
        help="m4a 保持原始音频不重编码（默认），其他格式由 ffmpeg 转码。",
    )
    parser.add_argument("--cookies", help="浏览器导出的 cookies.txt，用于高码率。")
    parser.add_argument(
        "--naming",
        default=DEFAULT_NAMING,
        help="yt-dlp 命名模板，例如 %%(uploader)s/%%(title)s。",
    )
    parser.add_argument("--limit-rate", help="限速，如 2M / 500k。")
    parser.add_argument(
        "--no-rate-limit", action="store_true", help="关闭默认的礼貌限速。"
    )
    parser.add_argument("--skip-existing", action="store_true", help="已下载过就跳过。")
    parser.add_argument(
        "--safe-names", action="store_true", help="按 Windows 规则清理文件名（保留中文）。"
    )
    parser.add_argument("--dry-run", action="store_true", help="只读取信息，不下载。")
    parser.add_argument("--json", action="store_true", help="输出 JSON，方便脚本调用。")
    parser.add_argument("-q", "--quiet", action="store_true", help="只输出保存的文件路径。")
    parser.add_argument("--no-color", action="store_true", help="不使用颜色。")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.no_color:
        os.environ["NO_COLOR"] = "1"

    if args.dry_run:
        return _dry_run(args)

    if args.json or args.quiet:
        return _plain(args)

    # Pretty output only makes sense on a terminal; keep pipes scriptable.
    if not sys.stdout.isatty():
        return _plain(args)

    ui = Pretty()
    ui.header()
    try:
        result = _run(args, ui.hook)
    except ExtractError as exc:
        ui.failure(exc)
        return EXIT_CODES.get(exc.code, 1)

    if result.skipped:
        ui.skipped(result)
    else:
        ui.saved(result)
    return 0


def _run(args: argparse.Namespace, hook=None) -> Extraction:
    return extract(
        args.url,
        args.out,
        args.format,
        cookies=args.cookies,
        naming=args.naming,
        limit_rate=args.limit_rate,
        rate_limit=not args.no_rate_limit,
        skip_existing=args.skip_existing,
        safe_names=args.safe_names,
        hook=hook,
    )


def _dry_run(args: argparse.Namespace) -> int:
    try:
        info = probe(args.url, cookies=args.cookies)
    except ExtractError as exc:
        return _fail(args, exc)
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0
    title = info.get("title") or "(无标题)"
    bits = [human_duration(info.get("duration"))]
    if info.get("uploader"):
        bits.append(str(info["uploader"]))
    print(f"{title}  ({' · '.join(bits)})")
    return 0


def _plain(args: argparse.Namespace) -> int:
    try:
        result = _run(args)
    except ExtractError as exc:
        return _fail(args, exc)
    if args.json:
        payload = {
            "ok": True,
            "file": str(result.file),
            "bytes": result.size,
            "skipped": result.skipped,
            "title": result.title,
            "duration": result.duration,
        }
        print(json.dumps(payload, ensure_ascii=False))
    else:
        print(result.file)
    return 0


def _fail(args: argparse.Namespace, exc: ExtractError) -> int:
    if args.json:
        payload = {
            "ok": False,
            "code": exc.code,
            "message": str(exc.args[0]) if exc.args else "",
        }
        print(json.dumps(payload, ensure_ascii=False), file=sys.stderr)
    else:
        Pretty().failure(exc)
    return EXIT_CODES.get(exc.code, 1)


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
