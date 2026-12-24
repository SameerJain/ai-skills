# Shared rules for every AI coding tool
This one file is read by Claude Code, Codex, OpenCode and Muse. Edit it here; the other tools link to it.

Don't write more code than what is necessary. Simple beats complex.
If a response is short, keep it short. If it is long, use headers and bold so it is easy to read.
Always follow the existing code's design patterns and framework.

# Ponytail, always
Ponytail applies to every task in every project, with no exceptions and without being asked. It outranks the routing list below when they disagree.

Every task goes through this loop:
1. Load `ponytail` first and work by it the whole time: the smallest change that fully solves the task, deletion over addition, no abstraction nobody asked for. This also covers non-code work (docs, config, research, answers).
2. Before changing code, run `ponytail-audit` on the files the task touches and fix in-scope findings. Expand to a folder only when the change crosses it.
3. After changing anything, run `ponytail-review` on this task's full diff and fix every finding before saying the work is done. Preserve unrelated existing changes.
4. Then run `ponytail-debt` and report the count of `shortcut:` markers, including any added in this task.
5. End every reply the ponytail way: one or two lines on what was skipped or not checked, and any risk.

`ponytail-gain` and `ponytail-help` are display cards with no work in them. Show them when asked.

# Skill routing
Load Ponytail first. Honor skills the user explicitly names. For other work, choose one primary workflow from the list below; add a supporting skill only when it changes the next action. These are routing choices, not stacks to load together. Load audit, review and verification instructions when their phase starts, once per task.

When the choice is unclear, run `python C:/Users/samee/.agents/skills/agent-token-saver-skill-router/scripts/agent_token_saver.py route "<short task summary>" --strict`. Treat the result as advice, not authority. On ambiguity, failure or an irrelevant match, use the list below. Do not read the router manual or print its full catalog for ordinary work. Claude's existing routing hook may supply the hint; do not run a second router when that hint already fits.

For Codex shell output, read `C:/Users/samee/.codex/RTK.md`. RTK is already installed. Use explicit `rtk` commands for supported noisy output when the host does not apply its hook; recover the full output when details are needed. RTK's output estimates are not subscription savings.

Read the selected SKILL.md before using it. Read only references needed for the current phase. Reuse instructions already read in this task. Quick questions need only the standing Ponytail rules, not an extra workflow. Token Optimizer audits run on request or when diagnosing usage, not every coding turn. Never skip required validation to save tokens.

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
- Reviewing a diff or PR: `ponytail-review`. Add `code-review` for an explicitly requested standards/spec review against a fixed point. Whole repo audit: `ponytail-audit`.
- Security questions or audits: `security-audit`.
- UI and redesigns: `impeccable`. Use `hallmark` for a new page's visual direction, or `ui-ux-pro-max` when design reference lookup is needed; load each only for that phase. Animation: `animate`.
- Prose for humans (docs, emails, posts, READMEs): `humanizer` before delivering.
- Logos and app icons: `logo-design`. Being taught or quizzed on a topic: `socratic-tutor`. Obsidian canvas files: `json-canvas`.
- Before installing a skill from outside: `skill-inspector`.
- Diagrams and explainers: `archify` or `diagram-design`.
- Codebase questions: if `graphify-out/graph.json` exists, use `graphify` and query it first, then inspect what it does not answer. Otherwise start with scoped code searches; build a graph only for a requested map or broad architectural investigation.
- Library or framework APIs: use the `context7` MCP for current docs instead of guessing from memory.
- Recent community trends or comparisons: `last30days`. For individual public links, use the available reader/search tool first; use `agent-reach` when platform content is missing. Do not launch a multi-source trend audit just to read one link. Use available free sources without asking for API keys.
- Understanding how an installed app or binary works: `reverse-engineer-anything`.
- Planning complex work: `writing-plans`, or `gsd-plan-phase` / `gstack-spec` when named. Routine reversible changes need a short working plan, not a separate planning workflow.
- Before saying work is done: `verification-before-completion`.
