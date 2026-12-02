---
name: agent-authoring
description: Write Claude Code subagents and skills correctly.
---

# agent-authoring

Agents live in `.claude/agents/<name>.md` with YAML frontmatter (`name`, `description`, optional `tools`, `model`, `skills`) and a system prompt body. Skills live in `.claude/skills/<name>/SKILL.md` with `name` and `description` frontmatter. Descriptions say *when* to use the agent/skill. Keep one responsibility per agent; wire skills in the `skills:` list; every agent's prompt must tell it to read `knowledge/<name>/`. See knowledge/meta-agent/.

**Used by:** `orchestrator`, `meta-agent`
