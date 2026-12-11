# 发布到 GitHub 的具体步骤

假设你已经在 <https://github.com> 注册并登录，本地已经装好 Git（`git --version` 能看到版本号）。

下面所有命令都在项目根目录（有 `pyproject.toml` 的那层）执行。

## 1. 先在网页上建一个空仓库

1. 打开 <https://github.com/new>
2. **Repository name** 填 `bili-audio`
3. 可见性选 **Public**（开源才需要 public）
4. **不要**勾选 “Add a README file”“Add .gitignore”“Choose a license”——本地已经有了，勾了会冲突
5. 点 **Create repository**

创建后页面会显示仓库地址，形如 `https://github.com/你的用户名/bili-audio.git`。

## 2. 第一次提交

```bash
git init -b main
git add .
git status              # 确认没有 .venv/、cookies.txt、out_test/ 被加进来
git commit -m "feat: initial bili-audio 0.1.0"
```

如果 Git 提示不认识你是谁（第一次用需要配置一次，全局只需一次）：

```bash
git config --global user.name "你的名字"
git config --global user.email "你的邮箱"
```

## 3. 关联远程仓库并推送

```bash
git remote add origin https://github.com/你的用户名/bili-audio.git
git push -u origin main
```

如果弹出登录窗口，用浏览器授权即可（推荐装 GitHub Desktop 或配置 SSH，免去每次输密码）。

## 4. 检查链接里的用户名

本项目已经把 `LaniusYu447` 填进了 `pyproject.toml`、README、CONTRIBUTING，正常情况下不用改。

只有在你**改过仓库 Owner 或把仓库改名**时才需要整体替换（把上面的新名字换进去）：

```powershell
# 全局替换（Windows PowerShell）
(Get-ChildItem -Recurse -File -Include *.md,*.toml | ForEach-Object {
    (Get-Content $_ -Raw) -replace 'LaniusYu447', '新的用户名' | Set-Content $_
})
git commit -am "docs: point links at the real repository"
git push
```

## 5. 打第一个版本标签

```bash
git tag -a v0.1.0 -m "bili-audio 0.1.0"
git push origin v0.1.0
```

然后到仓库的 **Releases → Draft a new release**，选择 `v0.1.0`，标题写 `0.1.0`，把 `CHANGELOG.md` 里 0.1.0 那一段粘进说明，点 **Publish release**。

## 6. 确认 CI 通过

推送后打开仓库的 **Actions** 标签页，`ci` 工作流会自动跑：

- Ubuntu / Windows × Python 3.10 / 3.12 / 3.13
- `ruff check .` 和 `pytest -q -m "not live"`（不联网）
- 构建 sdist + wheel 并 `twine check`

看到绿色对勾就说明别人 clone 下来也能跑通。

## 6.5 只发 GitHub、不上 PyPI？完全可以

**本项目的默认方案就是只发 GitHub。** `.github/workflows/release.yml` 会在你发布 Release 时自动构建 sdist + wheel，并把它们挂到 Release 页面。不需要注册 PyPI，不需要任何 token。

别人怎么装（把这三种方式写进 README）：

```bash
# 1) 直接装 Release 里的 wheel —— 最简单，不需要 git
pip install https://github.com/LaniusYu447/bili-audio/releases/download/v0.1.0/bili_audio-0.1.0-py3-none-any.whl

# 2) 直接从仓库装 —— 需要本机有 git
pip install "git+https://github.com/LaniusYu447/bili-audio.git"

# 3) pipx —— 隔离环境，推荐用来装命令行工具
pipx install "git+https://github.com/LaniusYu447/bili-audio.git"
```

代价（想清楚就够了，不是必须解决的问题）：

| 没有 PyPI 的代价 | 影响 |
|---|---|
| 不能用 `pip install bili-audio` | 用户得贴长 URL，或者装 git |
| 不会被 PyPI 搜索到 | 少了一部分自然流量 |
| `git+https` 方式要拉整个仓库 | 比装 wheel 慢 |
| 部分公司网络禁用 `git+https` | 只能下载 wheel 手动装 |

**建议**：v0.1.0 先只发 GitHub，等真有人问「能不能 pip install」再花 20 分钟补 PyPI。唯一要留意的是名字先到先得——见下一节。

## 7.（可选）发布到 PyPI

前置：注册 <https://pypi.org>。**顺手把名字占了**：`bili-audio` 在 2026-12-11 还是空的，先到先得。

**推荐用 Trusted Publishing（不用存 token）：**

1. PyPI → **Your projects → Publishing** → 添加 GitHub 发布者，填 owner `LaniusYu447`、repository `bili-audio`、workflow 名 `publish.yml`、environment `pypi`
2. 新建 `.github/workflows/publish.yml`（本仓库默认**没有**这个文件，需要上 PyPI 时再加）：

```yaml
name: publish
on:
  release:
    types: [published]
jobs:
  pypi:
    runs-on: ubuntu-latest
    environment: pypi
    permissions:
      id-token: write
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install build
      - run: python -m build
      - uses: pypa/gh-action-pypi-publish@release/v1
```

3. 之后每次发布 Release，包会自动上传。

**或者手动上传（简单但每次要输 token）：**

```bash
pip install build twine
python -m build
twine check dist/*
twine upload dist/*
```

上传成功后，任何人执行 `pip install bili-audio` 就能装到你的版本。

## 8. 后面每次发版的固定动作

```bash
# 1) 改版本号：bili_audio/__init__.py 的 __version__
# 2) 更新 CHANGELOG.md
git commit -am "chore: release 0.2.0"
git tag -a v0.2.0 -m "bili-audio 0.2.0"
git push && git push origin v0.2.0
# 3) 网页上发布 Release
```

## 常见问题

| 现象 | 原因 / 处理 |
|---|---|
| `push` 被拒绝，提示 `fetch first` | 你在网页上勾选了 README，远程已有提交：`git pull --rebase origin main` 再推 |
| `git add .` 把 `.venv` 加进去了 | 检查 `.gitignore` 是否在根目录；`.venv` 已在里面，重新 `git rm -r --cached .venv` 即可 |
| CI 在 Windows 上失败、本地却通过 | 通常是路径分隔符或文件编码问题，看 Actions 日志里具体哪个测试 |
| PyPI 提示名字已被占用 | 名字先到先得，只能换名；换名前先查 <https://pypi.org/project/名字/> |
| 不想公开 | 第 1 步选 Private；私有仓库的 Actions 有分钟数限制 |
