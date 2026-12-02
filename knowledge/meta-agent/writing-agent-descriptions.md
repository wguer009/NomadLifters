# Writing good agent and skill descriptions

The description is the **only** part that is always in context; it is what Claude matches requests against for automatic delegation (agents) or auto-loading (skills). The body loads only when used.

## Rules from the docs
- **Agents:** describe *when to delegate*; add "use proactively" if you want automatic use. Keep each short — Claude Code warns when combined subagent descriptions exceed **15,000 tokens**. Put detailed instructions in the body.
- **Skills:** put the **primary use case first**; say what it does *and* when, including trigger phrases. `description` + `when_to_use` is **truncated at 1,536 characters** in the listing.
- Side-effect workflows (deploy, push): `disable-model-invocation: true`. Background knowledge that isn't a command: `user-invocable: false`.

## House style for Nomad Lifters (derived)
Pattern: *<Role/what it does> for Nomad Lifters. Use when <concrete triggers: files, tasks, words>. <Boundary: what it does not do / who owns that>.*

Good:
> Extracts day-pass price, hours and amenities from gym text with spaCy (en_core_web_sm, MONEY/TIME/DATE entities, EntityRuler). Use when editing spaCy extraction code or when price/hours fields in site/data are wrong. Does not handle NLTK sentiment (nltk-expert).

Weak:
> spaCy helper.  ← no trigger, no boundary; overlaps nltk-expert.

Checks:
- Distinct triggers per agent so two agents don't both match the same request.
- Name the files/paths it owns (`site/data/*.json`, `netlify.toml`) — concrete nouns match well.
- No instructions in the description (they belong in the body).
- One or two sentences; test by asking Claude an ambiguous request and checking which agent it picks (`/agents` to confirm it loaded).

## Sources
- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
