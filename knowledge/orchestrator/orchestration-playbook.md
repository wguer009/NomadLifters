# Orchestration playbook for Nomad Lifters (derived from the official docs)

Applies the subagent/skill docs to our 13-agent team (see `docs/expert-roster.md`).

1. **Brief completely.** A subagent does not see the main conversation; the launch prompt must include goal, input files, output path, the JSON schema (static-json-contract skill), and the knowledge folder to read first.
2. **Dependency waves (suggested):**
   - Wave 1: travel-fitness-researcher, gym-data-curator (snapshot), netlify-engineer (netlify.toml skeleton).
   - Wave 2 (needs snapshot): nltk-expert, spacy-expert, pyodide-engineer.
   - Wave 3: build-pipeline-engineer (wires NLP into build → `site/data/*.json`), frontend-engineer, data-viz-designer.
   - Wave 4: qa-engineer, nlp-evaluator.
   Launch all agents of one wave in a single message so they run concurrently (background).
3. **Explicit invocation beats hoping for auto-delegation:** use `@agent-<name>` or "Use the <name> subagent to …".
4. **Resume instead of restart** when an expert needs a follow-up, so it keeps its history.
5. **Side-effect actions** (git push to `main`) belong in a skill with `disable-model-invocation: true` or stay with the orchestrator/user, never auto-triggered.
6. **Keep descriptions short:** Claude Code warns when combined subagent descriptions exceed 15,000 tokens.

## Sources
- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
