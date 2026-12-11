# 发版手册（照着点就行）

不用记命令。每一节都写清楚：**在哪、点什么、成功长什么样**。

## 现在的状态

| 事情 | 状态 |
|---|---|
| 代码放到 GitHub | ✅ 已完成 |
| 自动测试（CI） | ✅ 已跑过，通过 |
| 第一个版本 `v0.1.0` | ✅ 已发布，安装包已挂在 Release 页面 |
| 上传到 PyPI（`pip install bili-audio`） | ⬜ 还没做，卡在邮箱验证 |

**所以现在什么都不做，项目也已经是公开可用的。** 下面两件事按需做：

- 想发新版本 → 看**第 1 部分**（每次 3 步）
- 想上 PyPI → 看**第 2 部分**（只做一次）

---

# 第 1 部分：发一个新版本（每次 3 步）

## 第 1 步：改版本号

打开 `bili_audio/__init__.py`，第 14 行：

```python
__version__ = "0.1.0"      # ← 把 "0.1.0" 改成 "0.2.0"
```

## 第 2 步：写一句这次改了什么

打开 `CHANGELOG.md`，在最上面加一段：

```markdown
## [0.2.0] - 2026-12-20
### Added
- 这次加了什么，写一句话就行
```

## 第 3 步：复制这四行到 PowerShell 里执行

```powershell
cd D:\DSH\bili-audio
git commit -am "chore: release 0.2.0"
git tag -a v0.2.0 -m "bili-audio 0.2.0"
git push; git push origin v0.2.0
```

**做完就不用管了。** 等 1～2 分钟：

- 打开 <https://github.com/LaniusYu447/bili-audio/releases> → 会多出一个 `v0.2.0`
- 它下面自动挂着 `.whl` 和 `.tar.gz` 两个安装包
- 想看过程：<https://github.com/LaniusYu447/bili-audio/actions> → 有绿勾就是成功

> 为什么不用打开网页点「Draft a new release」？因为 `.github/workflows/release.yml` 会在你推 tag 的时候自动建 Release 并挂安装包。你只要推 tag。

---

# 第 2 部分：第一次上传 PyPI（只做一次）

目标：让别人能直接 `pip install bili-audio`。

## 第 1 步：先让验证邮件能进你的 QQ 邮箱

1. 浏览器打开 <https://mail.qq.com> 登录
2. 右上角「设置」→「反垃圾」→「白名单」
3. 添加两个条目并保存：`pypi.org`、`python.org`
4. 回到 <https://pypi.org/manage/account/>
5. 页面若显示 **Email not verified**，点旁边的 **Resend verification email**
6. 去 QQ 邮箱找，**重点翻「垃圾邮件」和「广告邮件」两个文件夹**，不要只在收件箱等
7. 找到后点信里的验证按钮

30 分钟还没有？直接在 PyPI 账户页把邮箱改成 Gmail / Outlook 再验证（换邮箱比跟 QQ 邮箱较劲快）。

## 第 2 步：开二次验证（2FA）

1. 打开 <https://pypi.org/manage/account/#two-factor>
2. 手机装个验证器 App（Microsoft Authenticator、Google Authenticator 都行）
3. 扫页面上的二维码，把 6 位数字填进去
4. **把恢复码复制到记事本存好**（丢了以后找不回账号）

> 没有 2FA，PyPI 不允许上传任何包，这步绕不过去。

## 第 3 步：告诉 PyPI「这个 GitHub 仓库可以发布」

1. 打开 <https://pypi.org/manage/account/publishing/>
2. 找到 **Add a new pending publisher**，类型选 **GitHub**
3. 五个框照下面填，**一个字母都不能错**：

| 框 | 填什么 |
|---|---|
| PyPI Project Name | `bili-audio` |
| Owner | `LaniusYu447` |
| Repository name | `bili-audio` |
| Workflow name | `publish.yml` |
| Environment name | `pypi` |

4. 点 **Add**

## 第 4 步：让 GitHub 跑一次上传

1. 打开 <https://github.com/LaniusYu447/bili-audio/actions>
2. 左边列表点 **publish**
3. 右边有个灰色按钮 **Run workflow** → 在新出现的小面板里点绿色 **Run workflow**
4. 等 1～2 分钟，出现绿勾 = 上传成功

## 第 5 步：验证

PowerShell 里执行：

```powershell
pip install bili-audio
bili-audio --version
```

输出 `bili-audio 0.1.0` 就成功了——从此任何人 `pip install bili-audio` 都能装。

## 第 6 步（可选）：以后自动上传

打开 `.github/workflows/publish.yml`，把最上面这段：

```yaml
on:
  workflow_dispatch:
```

改成：

```yaml
on:
  release:
    types: [published]
  workflow_dispatch:
```

以后每次发版本（第 1 部分）就会自动传给 PyPI，不用再手动点。

---

# 第 3 部分：出问题看这里

| 现象 | 怎么办 |
|---|---|
| PyPI 验证邮件一直不来 | 回第 1 步；实在不行换 Gmail 邮箱 |
| Actions 里 `publish` 是红叉 | 点进去看第一行红字，九成是第 3 步五个框填错，回去逐字核对 |
| `pip install bili-audio` 说找不到 | 说明还没上传成功，先确认第 4 步有绿勾 |
| PyPI 提示名字被占用 | 名字先到先得，只能换名（改 `pyproject.toml` 里的 `name`） |
| 网页打不开 github.com | 你这边网络时通时断，换手机热点或过几分钟再试 |
| `git push` 报 `Connection reset` | 同上，网络问题，重试即可（本项目已配好走 443 端口） |

---

# 附录：命令速查

```powershell
# 看仓库有没有改动
git -C D:\DSH\bili-audio status --short

# 本地构建并检查安装包
cd D:\DSH\bili-audio
python -m build
twine check dist/*

# 不用 Actions、手动传 PyPI（需要先在 PyPI 建好 API token）
twine upload dist/*
```

## 从零新建一个仓库（本项目已经做过了）

```powershell
git init -b main
git add .
git commit -m "feat: initial commit"
git remote add origin git@github.com:LaniusYu447/bili-audio.git
git push -u origin main
```

（本机已配置 SSH 走 `ssh.github.com:443`，所以命令里用 `git@github.com:...` 这种地址。）
