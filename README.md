# agent-skills

个人自制 AI Agent Skills 集合，遵循通用 Agent Skills 目录规范（`skills/<skill-name>/SKILL.md`），兼容 Antigravity、Codex、Claude Code 等支持 `SKILL.md` 的智能体。

## Skills 目录

| Skill | 路径 | 简介 |
| :--- | :--- | :--- |
| **exam-solution-maker** | [`skills/exam-solution-maker`](./skills/exam-solution-maker/) | 为各学科试卷、历年真题、模拟卷、题库、练习册及教材课后习题生成出版级双面排版 PDF 解答手册（支持可选主/辅教材依据、客观题答案速查、Python 数值校验、极简黑白 Typst 排版与单数页起章审计）。 |

## 仓库结构

```text
agent-skills/
├── README.md
└── skills/
    └── exam-solution-maker/
        ├── SKILL.md
        ├── README.md
        ├── references/
        ├── resources/
        └── scripts/
```

## 使用方式

克隆本仓库后，将 `skills/` 下需要的子目录复制（或软链接）到对应智能体的技能目录即可：

- **Antigravity**：`~/.gemini/config/skills/<skill-name>/`
- **Codex**：`~/.codex/skills/<skill-name>/`
- **Claude Code**：`~/.claude/skills/<skill-name>/`

```bash
git clone https://github.com/Xzm928/agent-skills.git
```

各 skill 的详细依赖与用法请查看对应目录下的 `SKILL.md` 和 `README.md`。
