# 三个平台的导入包

正文只在上一层的 `skills/*.md` 维护。这里的文件都由 `scripts/build_platforms.py` 生成，不要直接改；改了正文后运行：

```bash
python3 scripts/build_platforms.py --zip outputs/skill-zips
```

| 平台 | 用哪个文件夹 | 导入步骤 |
| :--- | :--- | :--- |
| Claude（网页版、桌面版、Claude Code） | `claude/skills/` 四个文件夹，或打好的四个 zip | [claude/导入步骤.md](claude/导入步骤.md) |
| ChatGPT 自定义 GPT | `chatgpt/gpt/`：一份主指令加四份知识文件 | [chatgpt/导入步骤.md](chatgpt/导入步骤.md) |
| Gemini（个人账号用技能；Workspace 账号过渡期可用 Gem） | `gemini/skills/` 或 `gemini/gem-workspace/` | [gemini/导入步骤.md](gemini/导入步骤.md) |

导入前先按 `indirect-procurement-core` 的 §1 在本地写好公司画像（放 `private_config/company-profile.md`，已被 `.gitignore` 拦截），再在对话里提供给助理。公司画像、真实名单和报价不要提交到本仓库。
