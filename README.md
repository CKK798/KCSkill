# KCSkill

KCSkill 用一句自然语言帮助用户发现本地和在线 Agent Skill。首版包含 Agent Skill、Windows x64 绿色版和源码版，三种交付形式共用同一套 Python 匹配核心。

## 源码版

需要 Python 3.10 或更高版本。Windows 用户双击 `start.bat`；macOS/Linux 用户运行 `sh start.sh`。也可以运行：

```powershell
py -3 -m kcsskill.cli match "我想检查 ArkUI 页面布局"
py -3 -m kcsskill.cli match "我想检查 ArkUI 页面布局" --online --json
py -3 -m kcsskill.webapp
```

macOS/Linux 可将 `py -3` 换成 `python3`。

本地界面只监听回环地址，并自动打开浏览器。搜索时可选择 Agent、填写项目目录，或添加任意 Agent 的 Skills 根目录。CLI 支持重复使用 `--skills-dir` 参数。只有用户点击在线搜索时，查询才会发送到腾讯 SkillHub。KCSkill 不会自动安装或执行第三方 Skill。

## Agent Skill 版

运行 `py -3 scripts/build_skill.py`，生成自包含的 `dist/kcsskill` 安装目录，其中包含标准 `SKILL.md` 与同一套匹配核心。可安装到采用 Agent Skills 标准且允许执行本地 Python 脚本的 Agent。匹配脚本需要 Python 3.10 或更高版本。

## Windows x64 绿色版

在 Windows x64 且安装 Python 3.10+ 的构建机上运行 `build-windows.bat`。脚本会把 PyInstaller 安装到仓库内 `.venv`，生成 `dist/KCSkill.exe`、便携版 `dist/KCSkill-win-x64.zip` 和自包含 Skill 包 `dist/KCSkill-Agent-Skill.zip`。用户解压对应 ZIP 使用；便携版解压后双击 EXE 即可。发布前应在未安装 Python 的干净 Windows 环境验证。PyInstaller 需要在目标操作系统上构建对应产物。

构建脚本还会生成 `dist/SHA256SUMS.txt`。CI 会启动最终 EXE，检查本地页面和搜索接口。推送格式为 `v主版本.次版本.修订号` 的 Git 标签（例如 `v1.0.0`）会先运行完整 CI；测试和 Windows 构建通过后，Actions 自动发布 GitHub Release，附带绿色版、Agent Skill ZIP、SHA-256 校验文件和 GitHub 自动生成的源码包。

## 当前范围与限制

- 默认扫描共享的 `.agents/skills`，并兼容 Codex、Claude Code、Gemini CLI、VS Code/Copilot 常见的个人和项目目录；网页和 CLI 可选择 Agent。
- 已发现只表示找到 `SKILL.md` 元数据，不代表对应 Agent 已实际加载或脚本权限可用。其他 Agent 可把 Skill 安装到其兼容的 Agent Skills 目录。
- 在线搜索使用腾讯 SkillHub 公共 API，查询可用性受网络和服务状态影响。
- 匹配使用可解释的关键词与同义词规则，不是语义模型；分数仅用于排序。
- CI 覆盖 Windows 与 Ubuntu 上的 Python 测试；绿色版当前仅构建 Windows x64。不同 Agent 的真实加载行为尚未逐一验证。
- 在线候选提供官方链接；首版不自动安装或更新 Skill。

项目许可证尚未选择，因此当前没有附加 `LICENSE` 文件。
