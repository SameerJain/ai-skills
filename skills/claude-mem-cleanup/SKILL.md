---
name: claude-mem-cleanup
description: Update, reconnect and clean claude-mem so every AI tool shares correct, current memory. Use when memory feels stale, bloated or contradictory, or when setting up a new machine or tool.
---

# Claude-Mem Cleanup

Reset and clean claude-mem (shared memory for Claude Code / OpenCode / Codex) so every
AI tool sees the same, correct, current context. Use when memory feels stale, bloated,
contradictory, or when setting up a new machine/tool.

## Principles

- One memory, many tools. Claude Code, OpenCode and Codex must all point at the same
  claude-mem MCP server; never run a second local instance per tool.
- Verified facts only. Every saved observation names its source (file, command output,
  commit). Opinions and guesses get marked as such or dropped.
- Stale beats wrong. When two observations conflict, the newer verified one wins and
  the older gets superseded, not deleted silently.

## Update and reconnect (do this before cleaning)

1. **Compare versions.** Running: `http://localhost:37741/api/version`. Latest:
   `npm view claude-mem version`. Auto-update can be off (`DISABLE_AUTOUPDATER`).
2. **Back up.** `npx claude-mem backup run` refuses unless backups are enabled. Otherwise
   snapshot `~/.claude-mem/claude-mem.db` with Python's `sqlite3` `Connection.backup()` and
   run `pragma quick_check` on the copy. A plain file copy misses the WAL. Also copy each
   tool's config.
3. **Update.** Run `npx -y claude-mem@latest update`. It edits OpenCode's config, so do not
   edit that file at the same time. Check `/api/health` afterwards.
4. **Reconnect each tool,** then run `npx claude-mem doctor`:
   - Claude Code and OpenCode: handled by `update`.
   - Muse: `npx claude-mem muse-code install`.
   - Codex: `npx claude-mem install --ide codex-cli`. If it hangs (it did when
     `codex plugin list` hung), use
     `codex mcp add claude-mem -- node <plugin>/scripts/mcp-server.cjs`. That gives Codex
     search and save, but not automatic capture.
   - An interrupted install can leave the worker stopped: `npx claude-mem start`.
5. **OpenCode 2.x:** servers belong under `mcp.servers`. Mixing in v1 entries directly under
   `mcp` loads none of them. Check with `opencode mcp list` after `opencode reload`.
6. **Local fallback model.** If `CLAUDE_MEM_OPENAI_COMPAT_PRESET` is `ollama`, look for
   `truncating input prompt` in Ollama's `server.log`. Raise `OLLAMA_CONTEXT_LENGTH` if found.
   claude-mem drops a request after about 80 seconds, so avoid thinking models, and use the
   same model as OpenCode's `local` agent so the two do not evict each other.

## Procedure

1. **Inventory.** Search claude-mem for each project (`search({query, project})`).
   List work-state lists (`work_state_read` with `includeClosed=true`) and note anything
   still marked "doing" that is actually finished or abandoned.
2. **Timeline pass.** For the top hits per project, pull context around them
   (`timeline({anchor})`) to find duplicates of the same fact saved by different tools.
3. **Fetch only what matters.** `get_observations({ids})` for the records you will keep,
   fix, or explicitly retire. Do not bulk-read the whole store.
4. **Rewrite, don't pile on.** Save one corrected observation per fact with the date and
   evidence (e.g. "verified 2026-12-15 via `git log`"). Mark superseded ones dropped in
   work-state rather than leaving both versions looking current.
   Projects split only by letter case: `npx claude-mem project merge <from> <into> --dry-run`,
   then without `--dry-run`.
5. **Close dead work.** Update every work-state list: finished -> done, abandoned ->
   dropped with a one-line reason, still-live -> doing with a concrete next step.
6. **Cross-tool check.** Confirm each tool's config references the same server:
   - OpenCode: `mcp.servers.claude-mem` in `~/.config/opencode/opencode.json`
   - Claude Code: plugin marketplace install (`thedotmack/claude-mem`)
   - Codex: same MCP server command in its config
7. **Skills are shared too.** All tools read skills from `~/.agents/skills`
   (`~/.claude/skills` is a symlink to it). After adding/removing a skill run
   `python ~/.agents/sync-skills.py` so every tool's skill list stays in sync.
8. **Report.** End with: counts before/after, what was superseded, what could not be
   verified, and the size of the memory store (so growth is visible).

## Guardrails

- Never delete observations en masse by age alone; old project facts may be the only
  record of why something was built.
- Never save credentials, tokens, or private material the user asked not to remember.
- If a "fact" cannot be re-verified against the disk/repo, say so in the report
  instead of laundering it into certainty.
