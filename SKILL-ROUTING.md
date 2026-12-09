# Shared rules for every AI coding tool
This one file is read by Claude Code, Codex, OpenCode and Muse. Edit it here; the other tools link to it.

Don't write more code than what is necessary. Simple beats complex.
If a response is short, keep it short. If it is long, use headers and bold so it is easy to read.
Always follow the existing code's design patterns and framework.

# Ponytail, always
Ponytail applies to every task in every project, with no exceptions and without being asked. It outranks the routing list below when they disagree.

Every task goes through this loop:
1. Load `ponytail` first and work by it the whole time: the smallest change that fully solves the task, deletion over addition, no abstraction nobody asked for. This also covers non-code work (docs, config, research, answers).
2. Before changing code, run `ponytail-audit` on the folder or files the task touches and fix what it finds that is in scope.
3. After changing anything, run `ponytail-review` on the full diff and fix every finding before saying the work is done.
4. Then run `ponytail-debt` and report the count of `shortcut:` markers, including any added in this task.
5. End every reply the ponytail way: one or two lines on what was skipped or not checked, and any risk.

`ponytail-gain` and `ponytail-help` are display cards with no work in them. Show them when asked.

# Skill routing
For tasks that need skills, after loading Ponytail run `python C:/Users/samee/.agents/skills/agent-token-saver-skill-router/scripts/agent_token_saver.py route "<short task summary>" --strict --json`. Use its selected paths as suggestions; the required skills below and project rules still win. Load each skill only when its phase starts. If the router fails or misses a required skill, use the routing list below directly. Do not read the router's full manual for ordinary tasks.

For Codex shell output, read `C:/Users/samee/.codex/RTK.md`. RTK is already installed. Use explicit `rtk` commands for supported noisy output when the host does not apply its hook; recover the full output when details are needed. RTK's output estimates are not subscription savings.

You have a large library of installed skills. Before starting a task, match it against the skill names and descriptions you were given and load the ones that clearly fit; do not work from memory when a skill covers the task. If two fit, use both. Keep it efficient: load a skill once per task and reuse it, read its extra files only when its SKILL.md points you to them for this task, and don't load skills for a quick question or chat.

How to load one, per tool:
- Claude Code: the Skill tool. User-only skills run as `/name`.
- Codex: read the skill's SKILL.md from the available-skills list. The user can force one with `$name`.
- OpenCode: the skill tool. The user can type `/name` for user-only skills like `/handoff` and `/grill-me`.
- If a skill the user names isn't in your list, look for `~/.agents/skills/<name>/SKILL.md` and read it before saying it's missing.
- Handing work to a fresh session: `handoff`.

Every tool reads skills from one shared folder, `~/.agents/skills` (Claude's `~/.claude/skills` points to it). Install new skills there with `npx skills add <owner/repo> -g`, then run `python ~/.agents/sync-skills.py` so Codex stays inside its skill-list budget and OpenCode gets `/commands`. If your tool didn't load `~/.claude-mem/MY-RULES.md`, read it: it holds the user's personal rules.

Defaults by task:
- Any coding task (write, fix, refactor): `ponytail` — smallest change that fully solves it. Also `karpathy-guidelines`.
- Bugs and failing tests: `systematic-debugging` or `diagnosing-bugs`.
- Reviewing a diff or PR: `ponytail-review` and `code-review`. Whole repo: `ponytail-audit`.
- Security questions or audits: `security-audit`.
- New UI, pages, components, redesigns: `impeccable`, `ui-ux-pro-max`, and `hallmark` for brand-new pages. Animation: `animate`.
- Prose for humans (docs, emails, posts, READMEs): `humanizer` before delivering.
- Diagrams and explainers: `archify` or `diagram-design`.
- Questions about how a codebase fits together: `graphify`. If the project has `graphify-out/graph.json`, run `graphify query "<question>"` before searching or reading files, and read files only for what the graph does not answer.
- Library or framework APIs: use the `context7` MCP for current docs instead of guessing from memory.
- Research on recent topics or reading links (Reddit, YouTube, GitHub, X): `last30days` and `agent-reach`. They work without API keys on their free sources; never ask the user for keys, just use what works.
- Understanding how an installed app or binary works: `reverse-engineer-anything`.
- Planning multi-step work: `writing-plans`, or `gsd-plan-phase` / `gstack-spec` when the user names GSD or gstack.
- Before saying work is done: `verification-before-completion`.
