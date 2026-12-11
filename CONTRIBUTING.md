# 贡献指南

## 环境

```bash
git clone https://github.com/LaniusYu447/bili-audio.git
cd bili-audio
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
```

## 提交前

```bash
ruff check .        # 必须干净
pytest -q           # 必须全绿，且不联网
```

真实网络测试是可选的：

```bash
BILI_AUDIO_LIVE=1 pytest -m live -q
```

它是一个公开的 B 站视频；如果你所在网络访问不了 B 站，跳过即可，CI 也不会跑。

## 代码约定

- **所有逻辑进 `bili_audio/core.py`**，`cli.py` 只做参数解析和输出。这样 DSH 插件等未来的调用方不用碰命令行。
- 新增失败情形时，**先加一条分类规则**（`errors.py`），再加测试。不要抛裸 `Exception`。
- 测试里禁止真实网络：用 `tests/conftest.py` 的 `FakeYoutubeDL`。
- 输出要**有界**：不要 `print` 整个 yt-dlp 日志。

## 加一种新格式

1. `core.FORMATS` 加名字；
2. `_download_options` 里确认 `preferredcodec` 被 yt-dlp 支持（不支持就报 `bad-format`）；
3. `tests/test_core.py` 加一条参数化用例；
4. README 的格式列表同步。

## 发版（维护者）

1. 改 `bili_audio/__init__.py` 里的 `__version__`，并在 `CHANGELOG.md` 顶部记一段；
2. 提交并推 tag：

```bash
git commit -am "chore: release 0.2.0"
git tag -a v0.2.0 -m "bili-audio 0.2.0"
git push && git push origin v0.2.0
```

推 tag 后 `.github/workflows/release.yml` 会自动创建 Release，构建 sdist + wheel、`twine check`、在干净环境装一遍 wheel 验证，再把两个文件挂到 Release 页面。

PyPI 上传由 `publish.yml` **手动触发**（Actions → publish → Run workflow），需要先在 PyPI 配好 Trusted Publishing（owner、仓库名、workflow 名 `publish.yml`、environment `pypi`）。不打算发 PyPI 就删掉这个文件，`release.yml` 照样工作。

## PR 检查清单

- [ ] `ruff check .` 干净
- [ ] `pytest -q` 全绿
- [ ] 新行为有测试
- [ ] CHANGELOG 有对应条目
- [ ] 没有提交任何 cookie / 音频文件 / 个人信息
