# Atelier

**给视觉创作助手的个人艺术指导工具。** 先按今天的简报创作，需要时再借鉴过去的选择。  
A visual direction skill with optional taste discovery, blind comparisons and offline checks.

**4.1.0-rc.1** · 首个公开候选版 · [MIT](LICENSE) · 中文指令与离线界面

## 用一分钟试试

下载本仓库后，直接在本地浏览器打开 `atelier/assets/studio.html`，选择 4、8 或 12 组对照。可以跳过、都喜欢、都不喜欢，也可以写下理由。试试把「喜欢左边」改成「留白让舞台显得更远」，再看看「我的档案」保留了什么。

要拿它做设计，把完整的 [atelier](atelier/) 文件夹安装到支持 `SKILL.md` 的助手中，保留子目录。支持显式调用的宿主可输入以下简报。

> 用 $atelier 给一场午夜爵士乐演出做手机海报。先让人看到演出时间。自由创作，完成后检查手机上的实际画面。

想个性化选稿时，再指定参考资料。

> 从这两版中选出我可能更喜欢的一版。只用我随附的反馈，分别解释个人偏好和可读性。证据不足就直说。

助手负责创作，实际生成、浏览和运行代码的能力取决于宿主。离线手册本身即可运行，无需模型或账号。

## 可选工具

以下示例在 `atelier/` 内执行，需要 Python 3.10+。将个人资料放在仓库外的私人目录，命令中的路径按需替换。

| 目标 | 入口 |
| --- | --- |
| 查询档案中的原话和出处 | `python3 scripts/taste.py find ../../profile.json 海报 --evidence` |
| 从档案生成独立手册 | `python3 scripts/taste.py build ../../profile.json ../../studio-personal.html` |
| 制作静态双图盲评卷 | 安装 Pillow，按[清单示例](atelier/references/selection.md)准备同尺寸图片，再运行 `python3 scripts/ballot.py prepare ../../manifest.json ../../ballot` |
| 检查页面字体、遮挡与图表 | 阅读[成品验收说明](atelier/references/quality.md)。网页检查需 Playwright，字体与部分遮挡检查需 Chromium |

## 个人档案与局限

- 离线页面不会自动将记录传回对话。浏览器存储可能因路径或隐私设置而失效，迁移、更新或卸载前请主动导出备份。卸载可从宿主移除技能文件夹。
- 请勿公开档案 JSON、预填手册、原始图片、盲评答案或锁文件。预填页面包含明文数据。只把愿意分享的资料交给助手。
- 摸底题用于探索，不代表长期偏好。共用同一来源标识可能连带排除记录。布局检查会抽样，仍需查看实际成品。
- [入口](atelier/SKILL.md)和四份参考说明均可单独阅读。欢迎用可复现的合成样本反馈问题。

## 如何复测

在仓库根目录新建虚拟环境后运行以下命令。输出目录必须尚不存在。测试使用虚构档案和生成的几何图片。

```sh
python3 -m pip install Pillow PyYAML playwright
python3 -m playwright install chromium
python3 -B atelier_accept.py atelier results
```

可选环境变量 `BROWSER=firefox` 或 `BROWSER=webkit`，须先安装对应引擎并更换结果目录。验收覆盖软件行为，不衡量作品的审美提升。

## License

Copyright (c) 2026 Hanbowang23. Released under the [MIT License](LICENSE).
The license covers the files distributed here. Your own references, personal archives and third-party assets are separate.
