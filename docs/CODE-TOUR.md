# 代码导读（写给第一次读这个项目的人）

这份文档的目标：让你能**读懂它、改得动它**，而不是被它吓住。

## 一句话结构

```
cli.py    ← 翻译官：把命令行参数翻译成函数调用（115 行，几乎没有逻辑）
core.py   ← 大脑：真正干活的地方（250 行，14 个函数）
errors.py ← 词典：把 yt-dlp 的英文报错翻译成稳定错误码（91 行）
tests/    ← 保险：改完跑一遍，就知道有没有弄坏
```

**建议阅读顺序：`errors.py` → `core.py` 的 `extract()` → `cli.py` → 测试。**

## 难度诚实评估

| 部分 | 难度 | 说明 |
|---|---|---|
| `cli.py` | ★☆☆ | 就是 `argparse` 的标准写法，查文档即可 |
| `errors.py` | ★☆☆ | 一张「关键词 → 错误码」的对照表 |
| `core.py` 的 `extract()` | ★★☆ | 主流程只有 40 行，但有几个 yt-dlp 的坑 |
| `core.py` 的辅助函数 | ★★☆ | 每个都在 10 行以内，负责一件小事 |
| 测试 | ★★☆ | 需要一个「假的 yt-dlp」概念，但写法很固定 |

如果你**完全没写过 Python**，这个项目不是最好的第一课（建议先掌握函数、字典、异常、`with` 语句）。但如果你能看懂「函数调用 + 字典」，那它完全可读——它没有继承、没有元类、没有异步、没有魔法装饰器。

## 只要理解三个概念

**1. 用字典传配置**

```python
options = {"format": "bestaudio/best", "quiet": True}
with yt_dlp.YoutubeDL(options) as ydl:
    ...
```

这和你在命令行里写 `--format bestaudio` 是一回事，只是换成了 Python 字典。yt-dlp 的选项名和它的命令行参数一一对应。

**2. `with ... as ...`（上下文管理器）**

`with yt_dlp.YoutubeDL(options) as ydl:` 意思是「打开一个下载器，用完自动收拾干净」。相当于「开文件用完要关」，只是它自动帮你关。不用深究原理。

**3. `@dataclasses.dataclass`（数据盒子）**

```python
@dataclasses.dataclass(frozen=True)
class Extraction:
    file: pathlib.Path
    skipped: bool = False
```

就是「带名字的字典」：`result.file`、`result.skipped` 比 `result["file"]` 不容易写错。`frozen=True` 表示创建后不能改。

## core.py 逐函数地图

| 函数 | 行数 | 干什么 |
|---|---|---|
| `normalize_url()` | ~15 | 把 `BV1xx…` / `av123` / 缺 `https://` 的域名补成合法链接 |
| `parse_rate()` | ~12 | 把 `"2M"` 变成 `2000000`（字节/秒） |
| `_common_options()` | ~20 | 拼出「每次都要给」的选项（超时、重试、命名模板、cookie） |
| `_download_options()` | ~30 | 在公共选项上再加「这次下载特有」的（音频格式、ffmpeg 位置、限速） |
| `probe()` | ~30 | 只读元信息（标题、时长），不下载 |
| `extract()` | ~40 | **主流程**：检查格式 → 建目录 → 拼选项 → （可选）跳过已存在 → 下载 → 找最终文件 |
| `_planned()` | ~15 | 不下载，只算出「文件会被写到哪里」（给 `--skip-existing` 用） |
| `_existing_file()` | ~8 | 在目标目录里找有没有已经下过的同名文件 |
| `_final_path()` | ~15 | 下载后确定最终路径（后处理会改后缀，见下） |

其余是 `_open()`、`_info_of()` 这种三行的包装，用来把「可能出错的地方」收在一处。

## 三处「看起来怪，但有原因」的代码

**① 为什么 `ffmpeg_location` 传的是文件路径，不是目录？**

```python
"ffmpeg_location": _ffmpeg_location(),   # 指向 ffmpeg.exe 本身
```

`imageio-ffmpeg` 装出来的文件名带版本号（`ffmpeg-win-x86_64-v9.0.2.exe`）。yt-dlp 如果拿到**目录**，会去找里面叫 `ffmpeg.exe` 的文件，找不到就报 `ffmpeg not found`。传**文件路径**它才按文件名前缀匹配。这个坑是实测踩出来的。

**② 为什么下载完要 glob 一次？**

```python
downloads = info.get("requested_downloads") or []
...
for candidate in sorted(fallback.parent.glob(fallback.stem + ".*")):
```

`prepare_filename()` 返回的是**转换格式之前**的名字（比如 `.m4a`），而后处理器会把文件改成 `.mp3`。所以先信 yt-dlp 给的 `requested_downloads[0].filepath`，再退回按「主干名 + 任意后缀」去找。没有这一步，转 mp3 就会报「找不到文件」。

**③ 为什么两个 `noplaylist`？**

B 站的多 P 视频在 yt-dlp 眼里是「播放列表」。`noplaylist: True` 让它只取当前这一 P，行为才可预测。合集批量下载（`playlist_items`）是 v0.2 的事。

## 想改点什么，从哪下手

| 想做的事 | 改哪里 |
|---|---|
| 换默认命名（比如加 UP 主目录） | `core.DEFAULT_NAMING` |
| 加一种输出格式 | `core.FORMATS` + 确认 yt-dlp 支持该 `preferredcodec` |
| 改默认限速间隔 | `_download_options()` 里的 `sleep_interval` |
| 改 mp3 码率 | `_download_options()` 里的 `preferredquality` |
| 加一条报错翻译 | `errors._RULES` 里加关键词 |
| 改输出文案 / 加参数 | `cli.py` |
| 让 `--help` 更好懂 | `cli.build_parser()` 里的 `help=` |

改完一定跑：

```bash
pytest -q        # 28 个用例应全绿
ruff check .     # 风格检查
```

新增功能时，先在 `tests/` 里写一个会失败的用例（用 `conftest.py` 里的 `FakeYoutubeDL`，不联网），再改代码让它通过——这是最省时间的顺序。

## 学习路径建议

1. 先跑通：`pip install -e ".[dev]"` → `bili-audio BV号` → 看到文件生成；
2. 打开 `cli.py`，找到 `--skip-existing` 这个参数，顺着它读到 `core.extract()`；
3. 挑一件小事改（比如把默认格式改成 mp3），跑一遍测试，感受「改代码 → 测试保护」的循环；
4. 再去读 `errors.py` 和测试，最后才碰 `_final_path()` 这种边界逻辑。

不需要一次读懂全部。这个项目里**真正有难度的地方只有 3 处**，上面已经点名了。
