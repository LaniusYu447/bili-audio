# bili-audio

把 B 站视频的音轨保存成本地音频文件（m4a / mp3 / opus / wav），**ffmpeg 已内置，不需要单独安装**。

```bash
bili-audio BV1xx411c7mD
# → ./标题 [BV1xx411c7mD].m4a
```

## 它和直接敲 yt-dlp 有什么区别

`yt-dlp -x` 当然能做同样的事。这个项目只是把几个「每次都要重新踩」的坑处理掉：

| | 直接 `yt-dlp -x` | `bili-audio` |
|---|---|---|
| ffmpeg | 要自己装、自己配路径 | 随包安装，自动定位 |
| 报错 | 英文原始信息 | 稳定错误码 + 中文提示 |
| 命名 | 记一堆 `%(...)s` 模板 | 有默认值，需要时仍可自定义 |
| 频率 | 不设限，容易触发风控 | 默认每次请求间隔 1 秒，可关 |
| 返回 | 人看的日志 | `--json` 结构化输出，方便脚本调用 |
| 已下载 | 自己判断 | `--skip-existing` |

它**不是**「支持所有网站」的下载器，只保证 B 站可用；其他站点在技术上一般也能用，但不在承诺范围内。

## 安装

需要 Python 3.10+。三种方式任选，**都不需要 PyPI**。

**A. 从 GitHub Release 装**（最简单，不用 git）：

```bash
pip install https://github.com/LaniusYu447/bili-audio/releases/download/v0.1.0/bili_audio-0.1.0-py3-none-any.whl
```

**B. 直接从仓库装**（需要本机有 git）：

```bash
pip install "git+https://github.com/LaniusYu447/bili-audio.git"

# 或者用 pipx（隔离环境，推荐给命令行工具）：
pipx install "git+https://github.com/LaniusYu447/bili-audio.git"
```

**C. 克隆下来改代码 / 开发**：

```bash
git clone https://github.com/LaniusYu447/bili-audio.git
cd bili-audio
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -e ".[dev]"
```

> 本项目目前**只发布在 GitHub**，还没有上 PyPI，所以 `pip install bili-audio` 暂时不可用。将来发布到 PyPI 后这一行就生效（见 [PUBLISH.md](PUBLISH.md)）。

## 用法

```bash
# 最常用：默认存成 m4a（保持原始 AAC，不重新编码，最快）
bili-audio BV1xx411c7mD

# 转成 mp3（320k）
bili-audio BV1xx411c7mD -f mp3

# 指定输出目录
bili-audio "https://www.bilibili.com/video/BV1xx411c7mD" -o ./music

# 按 UP 主分文件夹
bili-audio BV1xx411c7mD --naming "%(uploader)s/%(title)s [%(id)s]"

# 只看信息，不下载
bili-audio BV1xx411c7mD --dry-run
bili-audio BV1xx411c7mD --dry-run --json

# 已经下过就跳过
bili-audio BV1xx411c7mD --skip-existing

# 限速 2 MB/s（默认已经比 yt-dlp 温柔）
bili-audio BV1xx411c7mD --limit-rate 2M

# 给脚本用
bili-audio BV1xx411c7mD --json
```

`--json` 成功时输出：

```json
{"ok": true, "file": "D:\\music\\标题 [BV1xx411c7mD].m4a", "bytes": 4982731, "skipped": false, "title": "标题", "duration": 183.4}
```

也可以当作模块运行：`python -m bili_audio BV1xx411c7mD`。

## 实测结果

2026-12-11，Windows 11 / Python 3.15.2 / yt-dlp 2026.12.06，**未使用 cookies**：

| 输入 | 命令 | 产出 |
|---|---|---|
| `BV16PCiztEJM`（110 秒） | `-f mp3` | 4.4 MB，320 kbps / 44.1 kHz 立体声，已写入 title、artist 标签 |
| `BV1nrCizAE1Z`（120 秒） | 默认 `m4a` | 2.8 MB，原始 AAC 流，未重新编码 |

同一文件再跑一次加 `--skip-existing`，返回 `"skipped": true` 且不重新下载。

## 高音质（需要登录）

不登录时，B 站只给 64k / 132k 的音频流。想拿更高码率，需要提供一个**你自己账号**的 cookie 文件：

1. 用浏览器插件（例如 “Get cookies.txt LOCALLY”）导出 Netscape 格式的 `cookies.txt`；
2. `bili-audio BV1xx411c7mD --cookies ./cookies.txt`

**安全提醒**：cookie 等价于你的登录凭证。不要提交到 Git，不要发给别人，用完可以删掉。本项目不收集、不上传任何数据。

## 退出码

| 码 | 含义 | 常见原因 |
|---|---|---|
| 0 | 成功 | |
| 2 | 参数错误 | 格式不支持、限速值写错 |
| 3 | 内容不可用 | 视频已删除、地区限制、稿件不可见 |
| 4 | 需要登录 | 大会员、私密视频、需要 cookie |
| 5 | 被限流 | 请求太快触发风控（HTTP 412/429） |
| 6 | 网络问题 | 超时、连接中断 |
| 7 | 下载了但没找到文件 | 极少见，通常与磁盘权限有关 |
| 1 | 其他 | 保留给未分类错误 |

## 已知限制

- **不下载视频**，只取音轨。
- **多 P / 合集**：默认只取第一 P，保证行为可预测；批量下载还没做（v0.2 计划）。
- **大会员 / 付费内容**：不提供任何绕过能力，没有权限就是拿不到。
- **地区限制**：和网页端一样受限制，本工具不处理代理。
- **其他站点**：能用是副作用，不保证；出问题只修 B 站相关。
- **平台验证**：作者只在 Windows 上实测过（Python 3.15）。macOS / Linux 按标准库行为设计，但未实测。
- **接口会变**：B 站随时可能改接口，届时需要升级 yt-dlp（`pip install -U bili-audio` 即可带上新版本）。

## 开发

```bash
pip install -e ".[dev]"
pytest -q                 # 离线测试，不联网
ruff check .
```

需要真实网络的测试是可选开关：

```bash
# PowerShell
$env:BILI_AUDIO_LIVE = "1"; pytest -m live -q
# bash
BILI_AUDIO_LIVE=1 pytest -m live -q
```

结构：

```
bili_audio/
  core.py     # 真正的逻辑：probe() 读元信息、extract() 下载
  cli.py      # argparse 薄壳：参数 → core → 退出码
  errors.py   # 错误码与分类规则（CLI 和插件共用）
tests/
  conftest.py # 假的 yt-dlp，测试永远不联网
```

第一次读代码，建议先看 [docs/CODE-TOUR.md](docs/CODE-TOUR.md)：里面讲了每个函数干什么、三处看起来怪但必须那样的写法，以及「想改点什么从哪下手」。

设计原则：`core.py` 不打印、不 `sys.exit`、不读命令行。CLI 只是调用者之一。

## 合规与免责

> - 仅用于个人学习、离线收听与备份。请遵守哔哩哔哩服务条款与著作权法。
> - 不提供绕过付费、大会员、地区限制或任何 DRM 的功能。
> - 本项目不托管、不分发任何音视频内容，不内置任何账号或 cookie。
> - 请自行控制请求频率；因高频请求导致的风控、封号由使用者自行承担。
> - 下载内容的使用权归原作者所有，二次创作请先取得授权。

## 许可证

[MIT](LICENSE)
