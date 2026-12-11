# 安全说明

## cookie 的处理

`--cookies` 读取的是**你自己**从浏览器导出的 Netscape 格式 cookies.txt。

- 文件只在本机被 yt-dlp 读取，**不会被本项目上传或转发**。
- 项目没有任何遥测、统计、自动更新回调。
- 请不要把 cookies.txt 提交进仓库：`.gitignore` 已经排除 `cookies.txt` 和 `*.cookies`。
- 用完后可以删除；如果怀疑泄露，请立刻在 B 站重新登录（会让旧 cookie 失效）。

## 依赖

- `yt-dlp`：负责解析站点与下载；
- `imageio-ffmpeg`：提供 ffmpeg 二进制。

两者都随包升级。`pip install -U bili-audio` 会同时更新它们。

## 报告问题

发现安全问题请不要开公开 issue，直接发邮件给维护者（在 README 里补充你的联系方式），或者用 GitHub 的私有漏洞报告功能。
