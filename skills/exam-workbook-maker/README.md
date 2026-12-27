# `exam-workbook-maker`（v1.0）— 通用刷题本 / 做题本制作 Skill 使用与安装说明

## 一、用途简介

`exam-workbook-maker` 是一个面向 AI 智能体（Agent）的通用技能包，用于把**任意学科的教材课后习题、历年真题、模拟卷、题库或练习册**整理排版成极简、可直接双面打印或导入 iPad（GoodNotes / Notability）手写刷题的 **PDF 做题本（纯题目 + 留白，默认不含答案）**。

### 核心特性与默认规范（均支持生成前临时覆盖）
- **极简封面**：仅保留题签、主副标题与可选版本信息（如“华师第五版”），无多余说明段落。
- **高教社风格目录**：右对齐「目录」配竖线装饰与通栏细线、粗宋体章标题 + 常规宋体节标题、统一细密浅灰引导点线、防章标题孤行。
- **双面印刷与正文起算页码**：每章/每单元均自**右手奇数页**起页（必要时自动补纯空白左手页）；封面与目录不显阿拉伯页码，**页码从正文第 1 页开始**。
- **清爽纯白答题留白**：题间**无横线/虚线分隔**、去掉章首题量统计；按难度与小题数量自适应留白（长串计算题自动用 `#prob-list` 分页分组留白），右上角附精简双复选框 `☐ ☐` 便于多轮刷题复盘。
- **逐页看图校对与矢量重绘**：针对数学/理工教材中 OCR 易漏的黑底反白“习题 X.Y”标题及公式错码，自动按 PDF 书签渲染全部节末与章末高清原图供逐页核对，并将原书必备插图重绘为清晰单色矢量 SVG；对引用正文公式/定理编号的题目内联补注原式（`#ref-note`）。
- **先预览再全量 + 自动清理**：3 章及以上的多章教材默认先生成「封面 + 目录 + 第一章预览版」供确认后再并行完成全书；交付到确认目录（引用文件同目录或桌面）后**默认保留极轻量 Typst 排版源码、自动彻底删除所有中间临时文件**。

---

## 二、在其他设备上的 Agent 安装方法

### 方法 A：让对方的 Agent 一键自动安装（推荐）

把 `exam-workbook-maker` 文件夹（或压缩包）放到对方电脑后，直接发给对方的智能体（Antigravity / Codex / Claude Code / Gemini CLI / OpenCode）：

> **一键安装提示词（直接复制）**：
>
> 请帮我把 `<这里填文件夹或压缩包路径>` 中的 `exam-workbook-maker` skill 安装到你的全局 skills 目录（Antigravity 为 `~/.gemini/config/skills/`，Codex 为 `~/.agents/skills/`，Claude Code 为 `~/.claude/skills/`，Gemini CLI 为 `~/.gemini/skills/`，OpenCode 为 `~/.config/opencode/skills/`），然后运行 `python "<安装路径>/scripts/workbook_tools.py" check-env --output env_check.json` 检查依赖（如缺少 `typst`、`pymupdf`、`python-docx` 请提示或帮我安装，检查后删除 `env_check.json`），完成后告诉我安装路径和检查结果。

### 方法 B：手动安装
1. 将整个 `exam-workbook-maker` 文件夹放入对应智能体的全局 `skills/` 目录；
2. 终端安装一次 Python 依赖：
   ```bash
   pip install typst pymupdf python-docx
   ```
3. 新开对话问 Agent：`你能看到 exam-workbook-maker 这个 skill 吗？` 即可确认生效。

---

## 三、日常使用提示词示例

- **整本教材上下册（先预览第一章）**：
  > 调用 `exam-workbook-maker`，帮我把这两本《数学分析（第5版）》上下册的课后习题和总练习题做成两册做题本，封面版本写“华师第五版”，先做封面、目录和第一章给我预览确认后再完成全书。
- **单套试卷 / 专项题库（直接成稿）**：
  > 调用 `exam-workbook-maker`，把这份《高等代数期末真题汇编.pdf》做成空白刷题本，放到桌面。
- **临时覆盖默认排版**：
  > 调用 `exam-workbook-maker`，把这几张习题照片做成单面连续排版的刷题本，不需要封面和目录，只留 PDF 不留源码。

---

## 四、目录结构

```text
exam-workbook-maker/
├── SKILL.md                      # 核心工作流与默认规范
├── README.md                     # 本使用与安装说明
├── resources/
│   └── workbook_template.typ     # 极简双面刷题本 Typst 模板
├── scripts/
│   └── workbook_tools.py         # CLI 辅助工具（check-env / scan-extract / init-project / build-audit / deliver）
└── references/
    └── typst_workbook_guide.md   # Typst 0.15 公式、长题组留白与矢量插图速查
```
