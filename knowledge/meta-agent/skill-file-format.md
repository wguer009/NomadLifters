# Skill file format (`.claude/skills/<name>/SKILL.md`)

```yaml
---
name: polite-web-scraping
description: Fetch a gym website politely — check robots.txt with urllib.robotparser, send an identifying User-Agent, wait between requests, cache results. Use when downloading any gym web page for the Nomad Lifters snapshot.
---

## Steps
1. ...
```
Frontmatter must begin on line 1. Directory name = default command name (`/polite-web-scraping`).

## Fields
`name`, `description`, `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context` (`fork`), `agent`, `background`, `hooks`, `paths`, `shell`. All optional; unrecognized names ignored silently. Booleans accept yes/no/on/off/1/0.

| Frontmatter | User can invoke | Claude can invoke | Description in context |
|---|---|---|---|
| default | yes | yes | yes |
| `disable-model-invocation: true` | yes | no | no |
| `user-invocable: false` | no | yes | yes |

## Substitutions
`$ARGUMENTS`, `$0`/`$ARGUMENTS[0]`, named `$name` via `arguments: [a, b]`, `${CLAUDE_SKILL_DIR}` (bundled scripts), `${CLAUDE_PROJECT_DIR}`. `!`cmd`` runs a shell command before Claude reads the skill and inlines its output (a failure aborts invocation).

## Structure
Keep `SKILL.md` under 500 lines; move detail to sibling files (`reference.md`, `examples.md`, `scripts/helper.py`) and reference them so Claude knows when to read them. Body stays in context once invoked, so be terse: say what to do.

## Interaction with agents
- Agent frontmatter `skills: [...]` preloads full skill text at startup (not possible for `disable-model-invocation: true` skills).
- `context: fork` + `agent: Explore` runs the skill as a subagent without conversation history — needs an explicit task.

## Sources
- https://code.claude.com/docs/en/skills
