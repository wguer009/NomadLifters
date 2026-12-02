# Claude Code subagents — what the orchestrator needs to know

A subagent is a Markdown file with YAML frontmatter. The body becomes its system prompt; it runs in **its own context window** with its own tools. It gets that prompt plus basic environment details, **not** the main Claude Code system prompt and **not** our conversation history — so every launch prompt must carry the inputs the expert needs (file paths, schema, what is already done).

## Where our agents live
| Location | Scope | Priority on name clash |
|---|---|---|
| `--agents` CLI JSON | this session only | 2 |
| `.claude/agents/` | this project (commit it) | 3 |
| `~/.claude/agents/` | all your projects | 4 |
| plugin `agents/` | where plugin enabled | 5 (lowest) |
Managed (org) settings are priority 1. Nomad Lifters agents go in **`.claude/agents/<name>.md`** (project scope). Folders are scanned recursively; identity comes only from `name`, so keep names unique. Edits are picked up within seconds; `/agents` lists what is loaded and where from.

## How to invoke an expert
- **Automatic:** Claude matches the request against each agent's `description`.
- **Natural language:** "Use the gym-data-curator subagent to refresh the Orlando snapshot."
- **@-mention:** type `@agent-gym-data-curator` (or pick `@"gym-data-curator (agent)"`) to force that agent.
- **Whole session as one agent:** `claude --agent orchestrator`, or `"agent": "orchestrator"` in `.claude/settings.json`.

## Running in parallel
- **Foreground** subagents block the main conversation; permission prompts pass through.
- **Background** subagents run concurrently (default for subagents Claude spawns); their permission prompts surface in the main session. Ctrl+B moves a running task to background.
- Default: at least 20 can run at once (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`). Subagents can spawn subagents up to 3 layers deep (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`).
- Background subagents get a **smaller built-in tool set** — don't rely on unusual tools there.
- Each invocation is a fresh instance; to continue earlier work, resume it (Claude uses `SendMessage` with the agent's ID/name) — resumed agents keep their full history.

## Practical rules for this project
- Launch independent experts together only when their inputs exist (e.g. nltk-expert and spacy-expert both need the committed gym snapshot from gym-data-curator first).
- Use subagents for high-volume or self-contained work (scraping, test runs); keep iterative back-and-forth in the main conversation.
- Restrict tools when an agent should be read-only (e.g. nlp-evaluator reviewing output).
- `Agent(worker, researcher)` in `tools` limits which subagent types a session agent can spawn — only for an agent started with `claude --agent`.

## Sources
- https://code.claude.com/docs/en/sub-agents
