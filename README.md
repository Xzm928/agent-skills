# agent-skills

个人制作与维护的 AI Agent Skills 集合，遵循通用的 `SKILL.md` 技能目录规范，适用于 **Antigravity**、**Codex**、**Claude Code**、**Gemini CLI**、**OpenCode** 等主流智能体。

> 每个 Skill 的完整使用说明、依赖环境、示例提示词与常见问题均位于其各自子目录下的 `README.md`。

---

## Skills 目录

| Skill | 核心功能 | 文档入口 |
| :--- | :--- | :--- |
| **`exam-solution-maker`** | 通用试题与习题解析制作：支持 PDF（含扫描版）/ Word / 图片输入，支持可选主/辅参考教材依据、Python 自动验算与勘误、极简黑白双面 Typst 排版（封面、自动目录、客观题速查表、奇数页起章审计）。 | [详细文档](./skills/exam-solution-maker/README.md) · [SKILL.md](./skills/exam-solution-maker/SKILL.md) |

---

## 快速安装

### 方式一：让你的智能体自动安装（推荐）

直接把下面这段提示词发给你的智能体（将 `<skill-name>` 替换为上面目录中的名称，例如 `exam-solution-maker`）：

> 请帮我从 GitHub 仓库 `https://github.com/Xzm928/agent-skills` 安装 `skills/<skill-name>` 到你的全局 skills 目录中：
> 1. 克隆或拉取仓库，将 `skills/<skill-name>` 整个目录复制到你对应的全局 skills 目录；
> 2. 阅读该目录下的 `README.md` 与 `SKILL.md`，检查并协助配置所需的本地依赖；
> 3. 安装完成后告诉我安装路径与检查结果。

### 方式二：手动安装

1. 克隆本仓库到本地：
   ```bash
   git clone https://github.com/Xzm928/agent-skills.git
   ```
2. 将 `skills/` 下需要的子目录复制到对应智能体的技能目录中：

| 智能体 | 全局目录（所有项目生效，推荐） | 项目目录（仅当前工作区生效） |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/skills/<skill-name>/` | `.agents/skills/<skill-name>/` |
| **Codex (OpenAI)** | `~/.agents/skills/<skill-name>/` | `.agents/skills/<skill-name>/` |
| **Claude Code** | `~/.claude/skills/<skill-name>/` | `.claude/skills/<skill-name>/` |
| **Gemini CLI** | `~/.gemini/skills/<skill-name>/` | `.gemini/skills/<skill-name>/` |
| **OpenCode** | `~/.config/opencode/skills/<skill-name>/` | `.opencode/skills/<skill-name>/` |

3. 按对应 skill 的 `README.md` 安装所需依赖（如有），新开会话即可生效。

---

## 仓库结构

```text
agent-skills/
├── README.md                     # 仓库总览与通用安装指南
└── skills/
    └── <skill-name>/
        ├── SKILL.md              # 智能体读取的核心技能规范
        ├── README.md             # 面向用户的详细使用说明与 FAQ
        ├── scripts/              # 辅助脚本（可选）
        ├── resources/            # 模板与静态资源（可选）
        └── references/           # 参考文档与速查指南（可选）
```

## 维护约定

- 每个独立技能均作为独立子目录存放在 `skills/<skill-name>/` 下，做到拷贝单个子目录即可独立使用；
- 根目录 `README.md` 仅维护技能总表与通用安装方法，具体用法、依赖说明和示例留在各自子目录的 `README.md` 中。
