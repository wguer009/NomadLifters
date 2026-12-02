# Subagent file format (`.claude/agents/<name>.md`)

```markdown
---
name: gym-data-curator
description: Collects the Nomad Lifters gym snapshot from OpenStreetMap Overpass and gyms' own websites (robots.txt-respecting). Use proactively when gym data for Miami, Orlando or Daytona Beach must be fetched or refreshed.
tools: Read, Write, Edit, Bash, Grep, Glob, WebFetch
model: sonnet
skills:
  - read-knowledge-first
  - team-handoff
  - osm-overpass-gyms
  - polite-web-scraping
---

You are the gym-data-curator for Nomad Lifters. First read every file in
knowledge/gym-data-curator/ ...
```

Only `name` and `description` are required. Field names are **case-sensitive camelCase**; unknown fields are **silently ignored** (typos fail quietly).

| Field | Notes |
|---|---|
| `name` | unique, up to 256 chars, no `:` |
| `description` | when Claude should delegate to it |
| `tools` | allowlist (comma string or YAML list); omitted = inherit all subagent-available tools |
| `disallowedTools` | denylist, applied before `tools` |
| `model` | `sonnet`, `opus`, `haiku`, `fable`, full model ID, or `inherit` |
| `permissionMode` | `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, `plan` |
| `maxTurns` | stop after N agentic turns |
| `skills` | skills preloaded in full at startup |
| `mcpServers`, `hooks` | scoped to this agent (ignored for plugin agents, as is `permissionMode`) |
| `memory` | `user`, `project`, `local` persistent memory (`project` = shared via VCS) |
| `background` | keep in background even when Claude asks to wait |
| `isolation` | `worktree` = temp git worktree |
| `effort` | `low`…`max` |
| `initialPrompt` | first user turn when run as main session agent |

Scope: project `.claude/agents/` (priority 3) beats user `~/.claude/agents/` (4) and plugins (5); `--agents` CLI (2) and managed settings (1) beat both. Directories are scanned recursively. Check what loaded with `/agents`.

Subagents inherit the main conversation's tools minus a fixed set (e.g. `AskUserQuestion`, plan-mode tools). The body is the **whole** system prompt — no Claude Code system prompt is added — so put all operating instructions there.

## Checklist when the meta-agent writes/edits an agent
- [ ] `name` matches the filename and roster.
- [ ] Description says *when* to delegate (see writing-agent-descriptions.md).
- [ ] Body tells it to read `knowledge/<name>/` first (or preload `read-knowledge-first`).
- [ ] `skills:` matches the "Shared skills" table in `docs/expert-roster.md`.
- [ ] Tools are minimal for the job (read-only for evaluators/reviewers).
- [ ] `docs/agent-brains.md` updated.

## Sources
- https://code.claude.com/docs/en/sub-agents
