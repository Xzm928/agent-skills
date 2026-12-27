# agent-skills

个人自制 AI Agent Skills 集合，遵循通用 Agent Skills 目录规范（`skills/<skill-name>/SKILL.md`），兼容 Antigravity、Codex、Claude Code、Gemini CLI、OpenCode 等智能体。

## Skills 目录总览

| Skill | 路径 | 详细说明 | 简介 |
| :--- | :--- | :--- | :--- |
| **exam-solution-maker** | [`skills/exam-solution-maker`](./skills/exam-solution-maker/) | [查看子目录 README](./skills/exam-solution-maker/README.md) | 通用试题与习题解析制作 Skill：将任意学科试卷、真题、题库、练习册或课后习题整理、验算并排版为出版级双面 PDF 解析手册。 |
| **exam-workbook-maker** | [`skills/exam-workbook-maker`](./skills/exam-workbook-maker/) | [查看子目录 README](./skills/exam-workbook-maker/README.md) | 通用刷题本 / 做题本制作 Skill：将任意学科教材课后习题、真题、题库或练习册排版为极简双面空白做题本 PDF（高教社风格目录、正文起算页码、右手奇数页起章、无分割线充裕留白）。 |

---

# `exam-solution-maker` — 通用试题与习题解析制作 Skill 使用与安装说明

## 一、用途简介

`exam-solution-maker` 是一个面向 AI 智能体（Agent）的通用技能包，用于把**任意学科的试卷、历年真题、模拟卷、题库、练习册或课本课后习题**自动整理、验算并排版成出版级、可直接双面打印装订的 **PDF 解析手册**。

### 核心能力与默认规范
- **全题型与多格式输入**：支持 PDF（文字版或扫描版）、Word（`.docx`）、图片/照片（`.png`/`.jpg`）以及纯文本/Markdown。
- **参考教材完全可选**：可附带主参考教材（及补充教材）严格按教材术语与框架作答；**不提供参考教材时**，智能体依据学科通用权威体系自行严谨作答。
- **自动验算与勘误**：理工、经管、统计等计算与推导题自动用 Python（`numpy`/`scipy` 等）逐题核验；发现原卷缺图、缺题或明显印刷笔误时提前告知并加注说明。
- **固定极简学术排版（支持临时覆盖）**：
  - 黑白灰极简风格（思源宋体正文、思源黑体标题、标准三线表、矢量数学公式与统计图，无多余彩框装饰）；
  - 含封面、编排说明、自动目录（带精确页码与 PDF 书签）；
  - 双面印刷规范：每套试卷/年份/章节均自动从**右手页（物理奇数页）**另起一页（必要时自动插入无页眉页脚的空白左手页）；
  - 每套卷篇首先用紧凑表格**汇总全部选择题/客观题答案**，再按原卷题号逐题详写解析；
  - 交付前自动检查奇偶页起页与抽检样页渲染效果。
- **生成前主动确认 + 交付后自动清理**：
  - 每次开始前先告知默认排版规范、拟存放位置（引用文件同目录或桌面）、文件保留方式及发现的扫描页/缺题等问题，允许临时覆盖；
  - 交付后**自动删除所有中间临时文件**，默认随 PDF 一并保留极轻量的可编辑 Typst 排版源码（`*_source/`），方便后续微调重编（也可临时选 `pdf-only` 只留 PDF）。

---

## 二、在其他设备上的 Agent 安装方法

### 方法 A：让对方的 Agent 自动安装（推荐，最省事）

直接打开你的智能体（Antigravity、Codex、Claude Code、Gemini CLI、OpenCode 等），把下面的提示词复制发给它即可（支持直接从本 GitHub 仓库拉取，也支持本地解压的压缩包）：

> **一键安装提示词（直接复制使用）**：
>
> 请帮我从 GitHub 仓库 `https://github.com/Xzm928/agent-skills` 中的 `skills/exam-solution-maker`（或位于 `<这里填本地路径/压缩包路径>`）安装 `exam-solution-maker` skill 到你当前支持的全局 skills 目录中：
> 1. 克隆仓库（或解压本地 `.zip`）并确认 `exam-solution-maker` 内部包含 `SKILL.md`、`scripts/exam_tools.py`、`resources/template.typ`、`references/typst_math_guide.md`。
> 2. 将整个 `exam-solution-maker` 文件夹复制到你的全局 skills 目录（例如 Antigravity 为 `~/.gemini/config/skills/`，Codex 为 `~/.agents/skills/`，Claude Code 为 `~/.claude/skills/`，Gemini CLI 为 `~/.gemini/skills/`，OpenCode 为 `~/.config/opencode/skills/`）。
> 3. 运行 `python "<安装路径>/scripts/exam_tools.py" check-env --output env_check.json` 检查本地 Python 依赖；若缺少 `typst`、`pymupdf`、`python-docx`、`numpy`、`scipy`，请提示我安装或帮我执行 `pip install typst pymupdf python-docx numpy scipy`（装完删除 `env_check.json`）。
> 4. 安装完成后告诉我安装路径和依赖检查结果。

### 方法 B：手动安装（1 分钟）

1. **克隆本仓库**（或直接下载仓库 ZIP 解压）：
   ```bash
   git clone https://github.com/Xzm928/agent-skills.git
   ```
2. **将 `skills/exam-solution-maker` 文件夹复制到对应智能体的 `skills` 目录**：

| 智能体 | 全局目录（所有项目通用，推荐） | 项目目录（仅当前文件夹生效） |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/skills/exam-solution-maker/` | `.agents/skills/exam-solution-maker/` |
| **Codex (OpenAI)** | `~/.agents/skills/exam-solution-maker/` | `.agents/skills/exam-solution-maker/` |
| **Claude Code** | `~/.claude/skills/exam-solution-maker/` | `.claude/skills/exam-solution-maker/` |
| **Gemini CLI** | `~/.gemini/skills/exam-solution-maker/` | `.gemini/skills/exam-solution-maker/` |
| **OpenCode** | `~/.config/opencode/skills/exam-solution-maker/` | `.opencode/skills/exam-solution-maker/` |

3. **安装 Python 依赖**（需 Python 3.9+，在终端执行一次即可）：
   ```bash
   pip install typst pymupdf python-docx numpy scipy
   ```
   *(可选：若需符号微积分/线性代数推导验算，可额外安装 `sympy`。)*

4. **验证安装是否生效**：新开一个对话，直接问 Agent：
   `你能看到 exam-solution-maker 这个 skill 吗？`
   能看到即安装成功。

---

## 三、日常使用提示词示例

安装完成后，在任意新对话中把试卷/习题文件拖进输入框（或用 `@` 引用本地路径），参考以下模板直接提问即可：

### 1. 历年真题 + 主/辅参考教材
> 调用 `exam-solution-maker`，帮我把这份《XXX 历年真题.pdf》做成完整解析。解析依据以《教材A.pdf》为主，以《教材B.pdf》为补充。

### 2. 课本课后习题 / 练习册 / 题库（无参考教材）
> 调用 `exam-solution-maker`，帮我做这份《高等数学第1-3章课后习题.docx》的详细解析，没有参考教材，按标准教材体系作答即可。

### 3. 拍照图片 / 截图试卷
> 调用 `exam-solution-maker`，把桌面 `期中试卷照片` 文件夹里的图片识别并做成一份完整解析。

### 4. 临时覆盖默认格式（按需微调）
> 调用 `exam-solution-maker` 给这套模拟卷做解析。本次临时要求：不需要目录、单面连续排版即可，完成后只保留 PDF 不保留源码，直接放到桌面。

---

## 四、在纯网页端模型（如 DeepSeek 官网 / ChatGPT 网页版）中的替代用法

纯网页聊天界面无法安装本地 skill 目录，也无法直接运行 Python 与 Typst 编译 PDF。如果对方使用的是纯网页端，可按如下方式复用本规范：

1. 将本仓库 `skills/exam-solution-maker/` 内的 `SKILL.md` 与 `resources/template.typ` 上传给网页端模型；
2. 发送提示词：
   > 请严格按照上传的 `SKILL.md` 中的解题与排版规范（先汇总选择题/客观题答案，再按原卷顺序逐题详解，标注原卷勘误），结合 `template.typ` 的辅助函数，为我接下来发给你的试卷输出完整的 Typst 源码（`.typ`），注意 Typst 中样本均值必须用 `overline(x)` 而不是 `bar(x)`。
3. 将模型生成的 `.typ` 代码保存到本地，用 `typst compile main.typ` 编译即可得到同款 PDF。

*(若是通过本地 Agent 框架如 OpenCode、Claude Code 兼容模式、DeepSeek Harness 等接入 DeepSeek API，则直接按**第二节**安装即可全自动运行；若含纯图片扫描试卷，请确保所配模型支持视觉识图。)*

---

## 五、仓库与包内文件结构

```text
agent-skills/
├── README.md                           # 仓库总览与详细使用说明
└── skills/
    ├── exam-solution-maker/
    └── exam-workbook-maker/        # 通用刷题本 / 做题本制作 Skill（结构详见子目录 README）

    exam-solution-maker/
        ├── SKILL.md                    # Skill 核心工作流与默认规范
        ├── README.md                   # 独立使用与安装说明
        ├── resources/
        │   └── template.typ            # 通用极简黑白双面学术 Typst 模板
        ├── scripts/
        │   └── exam_tools.py           # CLI 辅助脚本（环境检测、抽取、教材索引/检索、建项、编译审计、交付清理）
        └── references/
            └── typst_math_guide.md     # Typst 数学公式、三线表与中文排版易错点速查
```

## 六、常见问题（FAQ）

- **Q：后续想修改某道题的答案或调整字号/页边距怎么办？**
  A：保留下来的 `*_source/` 目录里包含 `main.typ`、`template.typ` 和 `chapters/*.typ`。用任意文本编辑器修改后，运行 `python -c "import typst; typst.compile('main.typ', output='新解析.pdf')"` 即可秒级重新生成 PDF。
- **Q：参考教材是纯图片扫描版 PDF（搜不到文字）还能用吗？**
  A：可以。`exam_tools.py` 会自动识别并在开始前提示你；日常按该教材权威体系作答，遇到具体公式或概念争议时按页码渲染图片查阅即可。
- **Q：Windows 下默认用什么中文字体？**
  A：模板优先调用 `Noto Serif SC`（思源宋体）与 `Noto Sans SC`（思源黑体），如电脑未安装会自动回退至系统自带的 `SimSun`（宋体）与 `SimHei`（黑体），开箱即可正常显示中文。
