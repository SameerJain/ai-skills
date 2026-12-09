# Skills library audit — 2026-12-05

This covers the 320 skill folders under `~/.agents/skills` that carry a top-level
`SKILL.md` (321 directories; one has no manifest). `~/.claude/skills` points here, so
one install serves both.

Excluded from the pass: the `gstack` clone, the `synced/` cache, and every
`node_modules`, `vendor`, `dist`, `.venv` and `.git` directory. Those are
tool-managed copies, not files anyone here maintains. The repo already showed
198 modified files before this audit; those are left as they were.

## Fixes

| File | Change | Reason |
|---|---|---|
| `webapp-testing/scripts/with_server.py` | Removed the `stdout=PIPE` / `stderr=PIPE` on the server process | Nothing read the pipes. A chatty dev server fills the OS buffer and then hangs; startup errors were also hidden instead of shown. |
| `last30days/scripts/lib/prescriptions.py`, `health.py`, `backends.py`, `grok_x.py`, `references/setup-wizard.md` | Replaced `curl -fsSL https://x.ai/cli/install.sh \| bash` with `npm install -g @xai-official/grok` | Same tool, no pipe-to-shell install. Checked the package on npm: `@xai-official/grok` 1.0.104, binary `grok`. |
| `last30days/scripts/lib/health.py` | Updated the comment above the install map | It still called the shell installer the primary path after the map only kept npm. |
| `create-formal-verification-skill/SKILL.md` | Removed the `../statechart/SKILL.md` link | The target only exists in a full pstack plugin. The paragraph already tells the agent to call `/statechart` by name, so the link added nothing. |
| `c-review/*` | Flattened the plugin into this skill folder: links now point to `./workflows`, `./agents`, `./scripts`, `./AGENTS.md`; removed the nested `skills/c-review` copy; fixed the same paths in `README.md` and `AGENTS.md` | Upstream ships the skill one directory down. As installed it is one level up, so every link and the documented `plugin_root` were wrong. |
| `gstack-gstack-upgrade/` | Moved to `~/.agents/backups/2026-12-05/` | A stale generated copy: its frontmatter name was `gstack-upgrade` while the folder said otherwise, and a valid `gstack-upgrade/` already exists. |

## Installed

- `thermo-nuclear-code-quality-review` and `thermo-nuclear-review`, unmodified from
  `cursor/plugins`. Both carry `SOURCE.md` with the upstream path. That repo has no
  license file, which is fine for personal use and not fine for redistribution.
- `reframe`, `ketchup-video`, `statechart`, `no-prose` from `backnotprop/pstack`
  (MIT). `poteto-help` and `create-formal-verification-skill` link to them, and the
  local copies were missing.
- `python ~/.agents/sync-skills.py` ran afterwards: Codex disables 351 duplicate
  skills, OpenCode gained four new commands. The thermo commands were already there.

## Checks run

- **Frontmatter:** all 320 `SKILL.md` files parse. No name/folder mismatches remain.
- **Links:** 20 unresolved paths left. All are examples or placeholders except
  `poteto-help`'s `docs/` links, which sit outside a partial pstack install. The rest
  are documented samples like `/abs/path/checkout-timing.html`, link syntax inside
  code (`errors.As(err, ...)` read as `](err)`), and images that `gstack-make-pdf`
  generates at run time.
- **Secrets:** searched for AWS, GitHub, Anthropic, OpenAI, Slack, Stripe and Google
  key shapes plus private-key headers. Only the documented `AKIAIOSFODNN7EXAMPLE`
  and the redaction pattern lists match.
- **Dangerous shell:** the one remaining `shell=True` is `with_server.py`, where the
  user passes their own server command and the `cd x && y` form needs a shell.
  Remaining `curl … | bash` text sits in `gstack-careful` comments describing what
  its checker allows. No `pickle.load`, `yaml.load`, or `chmod 777` hits.
- **Python:** `py_compile` passes on all five edited scripts.
- **Shortcut markers:** 12 in the whole tree, none added by this pass.

## Left alone on purpose

- Prose and code inside vendored skills. Rewriting 320 upstream skills would change
  trigger wording and break invocation, and most of it was written by the projects
  that publish it. Only text touched here was rewritten in plain language.
- Oversized reference files such as `claude-api` (111 KB) and the gstack reviews.
  They are read on demand; splitting them adds paths without removing content.
- Anchor-only link drift in `archify`, `diagram-design`, `performance-optimization`
  and similar. The files exist; only the `#heading` moved upstream.
- `synced/` duplicates. The sync script already turns them off for Codex, and
  deleting the cache would just make the next sync fetch it again.

## Risks

- The two thermo skills have no upstream license. Keep them local.
- `gstack-gstack-upgrade` can be restored from `~/.agents/backups/2026-12-05/`.
- The npm package name is correct today. If xAI renames it, the install strings in
  `last30days` go stale again.
