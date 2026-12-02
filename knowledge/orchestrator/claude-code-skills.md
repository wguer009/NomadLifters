# Claude Code skills — how the shared team skills work

A skill is a **directory containing `SKILL.md`**: YAML frontmatter (must start on line 1, between `---` markers) + Markdown instructions. Our shared skills live at **`.claude/skills/<name>/SKILL.md`** (project scope, committed). Personal: `~/.claude/skills/<name>/SKILL.md`. Name clash precedence: enterprise > personal > project. Plugin skills are namespaced `/plugin:skill`.

## Discovery and loading (progressive disclosure)
- Every skill's **description is always in context**, so Claude knows it exists.
- The full `SKILL.md` loads only when invoked; supporting files load only when referenced.
- Invocation: user types `/skill-name`, or Claude loads it automatically when a request matches the description.
- Once invoked, its content stays in the conversation. After auto-compaction, the first 5,000 tokens of each recent skill are re-attached (25,000-token combined budget).
- Skill directory changes are live; `/reload-skills` if a new one doesn't appear.

## Key frontmatter (all optional; `description` strongly recommended)
| Field | Use |
|---|---|
| `name` | `/` command name (defaults to directory name) |
| `description` | what + when; drives auto-loading |
| `when_to_use` | extra trigger phrases, appended to description |
| `disable-model-invocation: true` | only the user can run it (side effects, e.g. deploy/push) |
| `user-invocable: false` | hidden from `/` menu; Claude-only background knowledge |
| `allowed-tools` / `disallowed-tools` | tool pre-approval / removal while active |
| `context: fork` + `agent` | run the skill in a forked subagent (e.g. `Explore`) |
| `paths` | globs limiting when it activates |
Unknown fields are ignored silently — check spelling.

## Skills + subagents
- A subagent's `skills:` frontmatter field **preloads full skill content at startup** (useful: every Nomad Lifters agent preloads `read-knowledge-first` and `team-handoff`). Skills with `disable-model-invocation: true` cannot be preloaded.
- A skill with `context: fork` runs as a subagent that sees the skill text as its task, not the conversation — it must contain an explicit task.

## Sources
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/sub-agents
