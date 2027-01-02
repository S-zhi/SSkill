# SSkill

SSkill 是一组可直接安装到 Claude Code、Cursor 等 AI 编程助手中的 Agent Skill。每个 Skill 是仓库根目录下的一个独立文件夹，入口文件为 `SKILL.md`。

本仓库覆盖 GitHub Issue 处理、仓库扫描与产品分析、README 生成、口播视频认知报告，以及 Skill 流程改造与改进记录。

- 仓库地址：[https://github.com/S-zhi/SSkill](https://github.com/S-zhi/SSkill)
- 安装方式：使用 [`npx skills`](https://github.com/vercel-labs/skills) 按 Skill 名称安装

## Skill 目录

| Skill | 说明 | 文档 |
| --- | --- | --- |
| [github-issue-solver](https://github.com/S-zhi/SSkill/tree/main/github-issue-solver) | 自动分诊并批量修复 GitHub 仓库的 Open Issue：理解 issue、定位代码、创建绑定分支、修改并写测试，完成后打标并评论，交由人工 review。 | [SKILL.md](github-issue-solver/SKILL.md) · [INSTALL.md](github-issue-solver/INSTALL.md) |
| [repo-issue-hunter](https://github.com/S-zhi/SSkill/tree/main/repo-issue-hunter) | 对代码仓库做白盒扫描，从 Bug Fix 和 Feature 两个方向找出最值得做的事，规范成标准 Issue，经确认后用官方 API 建单，并用 `.ci` 文件夹去重。 | [SKILL.md](repo-issue-hunter/SKILL.md) |
| [repo-product-analyst](https://github.com/S-zhi/SSkill/tree/main/repo-product-analyst) | 把已有代码仓库翻译成产品分析报告：解决了什么问题、做到了什么程度、接下来值得做什么。 | [SKILL.md](repo-product-analyst/SKILL.md) · [README.md](repo-product-analyst/README.md) |
| [readme-generator](https://github.com/S-zhi/SSkill/tree/main/readme-generator) | 根据项目源码、配置、已有文档和用户补充信息，生成或更新双语 README。 | [SKILL.md](readme-generator/SKILL.md) |
| [insight-report](https://github.com/S-zhi/SSkill/tree/main/insight-report) | 从口播视频（当前主要是抖音）抓取 ASR，提炼成 1~2 页可每日阅读的认知提升报告，输出 Markdown 与 PDF。 | [SKILL.md](insight-report/SKILL.md) |
| [skill-create-sop](https://github.com/S-zhi/SSkill/tree/main/skill-create-sop) | 改造已有 Skill 的流程结构：补上可选命令行参数，以及 `[第几步/共N步]` 进度提示。 | [SKILL.md](skill-create-sop/SKILL.md) |
| [skill-todo](https://github.com/S-zhi/SSkill/tree/main/skill-todo) | 收集 Skill 的改进意见，追加记录到 `~/.skill-todo/<Skill名称>.md`，不直接修改 Skill。 | [SKILL.md](skill-todo/SKILL.md) |

## 安装与使用

在终端中安装指定 Skill：

```bash
npx skills add https://github.com/S-zhi/SSkill --skill <skill-name>
```

常用选项：

- `-g`：安装到用户目录，在所有项目中生效。默认是项目级安装。
- `-a <agent>`：指定目标助手，例如 `-a claude-code` 或 `-a cursor`，可同时指定多个。
- `-y`：跳过确认提示，适合脚本和 CI。

示例：把 `insight-report` 全局安装到 Claude Code，并跳过确认：

```bash
npx skills add https://github.com/S-zhi/SSkill --skill insight-report -g -a claude-code -y
```

安装完成后，在对应助手中直接用自然语言调用即可。例如：“用 insight-report 分析这个抖音视频并生成认知报告”。

首次运行 `npx skills` 时，系统会提示是否下载该工具包，输入 `y` 确认即可，后续会自动缓存。

也可以把本仓库克隆到本地，再按各 Skill 的 `SKILL.md` 手动执行：

```bash
git clone https://github.com/S-zhi/SSkill.git
cd SSkill
```

## insight-report 一键环境准备

`insight-report` 依赖 Python 虚拟环境、PDF 渲染库、`poppler-utils`（`pdftoppm`）、中文字体，以及 skill 根目录下的 `.env`。在仓库根目录执行下面这一段即可完成准备（Debian / Ubuntu）：

```bash
# 系统依赖：PDF 转图片核查 + 中文字体 + WeasyPrint 运行库
sudo apt-get update
sudo apt-get install -y poppler-utils fonts-noto-cjk \
  libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf-2.0-0 libffi-dev shared-mime-info

# Python 虚拟环境与渲染 / 质检依赖
cd insight-report
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Coze 令牌：复制模板后编辑 .env，填入 COZE_Personal_Access_Token
# 脚本会优先读取 skill 根目录的 .env，找不到时再回退到当前工作目录
cp assets/.env.example .env
```

其他系统可按同样步骤安装对应包：

- macOS：`brew install poppler`，中文字体可用系统自带的 PingFang SC，或安装 Noto Sans CJK。
- Fedora / RHEL：`sudo dnf install -y poppler-utils google-noto-sans-cjk-fonts pango gdk-pixbuf2 libffi-devel`
- Arch：`sudo pacman -S poppler noto-fonts-cjk pango gdk-pixbuf2 libffi`

`.env` 需要填写：

```bash
COZE_Personal_Access_Token=你的令牌
COZE_WORKFLOW_ID=可选的默认工作流 ID
```

令牌获取路径：Coze 平台 → 个人设置 → API 授权 → 个人访问令牌。不要把 `.env` 提交到 git。

准备完成后，可在 `insight-report` 目录运行排版回归，确认 PDF 链路可用：

```bash
python3 scripts/run_regression.py
```

生成真实报告时，按 [insight-report/SKILL.md](insight-report/SKILL.md) 的 6 步流程执行；交付前必须通过 `verify_pdf.py`、`render_pages.py` 与 `env_report.py` 检查。

## 本地校验

仓库 CI 会检查每个 Skill 目录都有合法的 `SKILL.md`、目录名不含首尾空白，并运行 `insight-report` 回归。本地可执行：

```bash
python3 .github/scripts/validate_skills.py
python3 insight-report/scripts/run_regression.py
```
