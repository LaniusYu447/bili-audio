"""Command line shell around :mod:`bili_audio.core`.

The CLI only parses arguments, calls one function, prints one line, and maps
error codes onto exit codes. All real work lives in ``core``.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from . import __version__
from .core import DEFAULT_NAMING, FORMATS, extract, probe
from .errors import ExtractError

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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bili-audio",
        description="将 B 站视频的音轨保存为本地音频文件（ffmpeg 已内置）。",
        epilog="示例：bili-audio BV1xx411c7mD -f mp3 -o ./music",
    )
    parser.add_argument("url", help="视频链接或 BV 号。")
    parser.add_argument("-o", "--out", default=".", help="输出目录，默认当前目录。")
    parser.add_argument(
        "-f",
        "--format",
        default="m4a",
        choices=FORMATS,
        help="m4a 保持原始 AAC 不重编码（默认），其他格式由 ffmpeg 转码。",
    )
    parser.add_argument("--cookies", help="浏览器导出的 cookies.txt，用于高音质。")
    # argparse treats "%(" in help text as formatting, so yt-dlp templates
    # must double every percent sign.
    parser.add_argument(
        "--naming",
        default=DEFAULT_NAMING,
        help="yt-dlp 命名模板，例如 %%(uploader)s/%%(title)s [%%(id)s]。",
    )
    parser.add_argument("--limit-rate", help="限速，如 2M / 500k。")
    parser.add_argument(
        "--no-rate-limit",
        action="store_true",
        help="关闭默认的礼貌限速（每次请求间隔 1 秒）。",
    )
    parser.add_argument(
        "--skip-existing", action="store_true", help="已下载过就跳过。"
    )
    parser.add_argument(
        "--safe-names",
        action="store_true",
        help="按 Windows 规则清理文件名（去掉非法字符、保留中文）。",
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="只读取并打印元信息，不下载。"
    )
    parser.add_argument("--json", action="store_true", help="以 JSON 输出结果。")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        if args.dry_run:
            info = probe(args.url, cookies=args.cookies)
            if args.json:
                print(json.dumps(info, ensure_ascii=False, indent=2))
            else:
                title = info.get("title") or "(no title)"
                duration = info.get("duration")
                suffix = f"  [{duration:.0f}s]" if isinstance(duration, (int, float)) else ""
                print(f"{title}{suffix}")
            return 0

        result = extract(
            args.url,
            args.out,
            args.format,
            cookies=args.cookies,
            naming=args.naming,
            limit_rate=args.limit_rate,
            rate_limit=not args.no_rate_limit,
            skip_existing=args.skip_existing,
            safe_names=args.safe_names,
        )
    except ExtractError as exc:
        if args.json:
            payload = {
                "ok": False,
                "code": exc.code,
                "message": str(exc.args[0]) if exc.args else "",
            }
            print(json.dumps(payload, ensure_ascii=False), file=sys.stderr)
        else:
            print(f"错误{exc}", file=sys.stderr)
        return EXIT_CODES.get(exc.code, 1)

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


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
