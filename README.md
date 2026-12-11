# bili-audio

把 B 站视频的音轨存成本地音频（m4a / mp3 / opus / wav）。**ffmpeg 已内置，装完就能用。**

```bash
bili-audio BV1nrCizAE1Z
# → ./标题 [BV1nrCizAE1Z].m4a
```

粘贴 BV 号、av 号或完整链接都行。

## 安装

```bash
pip install "git+https://github.com/LaniusYu447/bili-audio.git"
```

需要 Python 3.10+。也可以从 [Releases](https://github.com/LaniusYu447/bili-audio/releases) 下载 wheel 直接安装；PyPI 版本发布后，`pip install bili-audio` 同样可用。

开发用：`pip install -e ".[dev]"`。

## 用法

```bash
bili-audio BV1nrCizAE1Z             # 默认 m4a，不重新编码
bili-audio BV1nrCizAE1Z -f mp3      # 转 mp3（320k）
bili-audio BV1nrCizAE1Z -o ./music  # 指定输出目录
bili-audio BV1nrCizAE1Z --dry-run   # 只看信息，不下载
bili-audio BV1nrCizAE1Z --json      # 给脚本用
```

高音质需要你自己的 cookie：`--cookies cookies.txt`（不登录只有 64k/132k）。

## 和直接敲 yt-dlp 的区别

`yt-dlp -x` 能做同样的事。这个项目只补三件事：内置 ffmpeg（不用自己装）、稳定错误码（不是英文堆栈）、默认礼貌限速。

**只保证 B 站可用**；其他站点技术上通常也行，但不在承诺范围内。

## 限制

- 只下音频，不下视频；多 P 视频默认只取第一 P。
- 不提供绕过付费 / 大会员 / 地区限制的能力。
- 只在 Windows + Python 3.15 实测过，macOS / Linux 由 CI 覆盖。
- B 站改接口后升级即可：`pip install -U bili-audio`。

## 文档

| 想看 | 去哪 |
|---|---|
| 全部参数、退出码、cookie、命名模板 | [docs/USAGE.md](docs/USAGE.md) |
| 代码怎么读、怎么改 | [docs/CODE-TOUR.md](docs/CODE-TOUR.md) |
| 怎么发布 / 改发版流程 | [PUBLISH.md](PUBLISH.md) |
| 参与贡献 | [CONTRIBUTING.md](CONTRIBUTING.md) |
| 版本变化 | [CHANGELOG.md](CHANGELOG.md) |

## 合规

仅用于个人学习与离线备份。请遵守哔哩哔哩服务条款与著作权法；不托管、不分发任何音视频内容；下载内容的使用权归原作者，二次创作请先授权。

## 许可证

[MIT](LICENSE)
