---
name: kcsskill
description: Find and compare locally installed Agent Skills for a task, then optionally search Tencent SkillHub after the user agrees. Use when a user asks which Skill can help with their work or wants to discover a suitable Skill.
---

# KCSkill

When the user asks to find a Skill, run the bundled matcher with their task description. It scans common Agent Skills locations for Codex, Claude Code, Gemini CLI, VS Code/Copilot, and the open-standard `~/.agents/skills` / project `.agents/skills` directories. It reads metadata only and does not execute Skills. The host Agent must support the Agent Skills format and permit local Python execution for this bundled matcher to run.

Run a local search first:

```powershell
python "<installed kcsskill skill directory>/scripts/kcsskill.py" match "<user task>"
```

If local results are empty or clearly insufficient, explain that an online search will send a concise task query to Tencent SkillHub and ask before searching. Only after the user agrees, run:

```powershell
python "<installed kcsskill skill directory>/scripts/kcsskill.py" match "<user task>" --online
```

Summarize the best one to three results with their match reasons, local path or official URL, and limitations. Do not claim a Skill is installed, compatible, safe, or verified unless the returned data establishes that. For an online result, provide its official link and installation command; do not install it automatically. If Python 3 is unavailable, state that the matcher could not run.
