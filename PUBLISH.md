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

> 也可以完全不开网页：`release.yml` 也会在**推送 tag 时**自动创建 Release（标题 = tag 名，说明自动生成）并把 wheel/sdist 挂上去。只是自动生成的说明比较模板化，想要你手写的 CHANGELOG 就还是走上面的网页流程，或者事后编辑 Release 说明。

## 6. 确认 CI 通过

推送后打开仓库的 **Actions** 标签页，`ci` 工作流会自动跑：

- Ubuntu / Windows × Python 3.10 / 3.12 / 3.13
- `ruff check .` 和 `pytest -q -m "not live"`（不联网）
- 构建 sdist + wheel 并 `twine check`

看到绿色对勾就说明别人 clone 下来也能跑通。

## 6.5 不发 PyPI 也能用（只发 GitHub）

`.github/workflows/release.yml` 会在发布 Release 时构建 sdist + wheel 并挂到 Release 页面；`.github/workflows/publish.yml` 负责上传 PyPI。**两个工作流互相独立**——不配 PyPI 也能只发 GitHub，Release 资产照样生成。

别人怎么装：

```bash
# 直接装 Release 里的 wheel —— 不需要 git
pip install https://github.com/LaniusYu447/bili-audio/releases/download/v0.1.0/bili_audio-0.1.0-py3-none-any.whl

# 直接从仓库装 —— 需要本机有 git
pip install "git+https://github.com/LaniusYu447/bili-audio.git"
pipx install "git+https://github.com/LaniusYu447/bili-audio.git"
```

没有 PyPI 的代价：用户不能用 `pip install bili-audio`、搜不到、`git+https` 要拉整个仓库、部分公司网络会禁用。所以本项目**两边都发**。

## 7. 发布到 PyPI

前置：注册 <https://pypi.org>，顺手把名字占了（`bili-audio` 在 2026-12-11 还是空的，先到先得）。

**用 Trusted Publishing（不用存 token）：**

1. PyPI → **Your projects → Publishing** → 添加 GitHub 发布者：owner `LaniusYu447`、repository `bili-audio`、workflow `publish.yml`、environment `pypi`
2. 仓库里已经放好 `.github/workflows/publish.yml`，但它现在是**手动触发**：Actions 页面选 `publish` → Run workflow。
   等 PyPI 配好并第一次上传成功后，把该文件 `on:` 下面的 `workflow_dispatch:` 改成同时包含 `release: types: [published]`，即可每次发版自动上传。
3. 之后每次发布 Release，`release` 和 `publish` 会各跑一遍

⚠️ **在 PyPI 配好之前先别发布 Release**，否则 `publish` 会红（`release` 那个不受影响）。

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
