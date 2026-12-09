"""Keep Codex's skill list inside its budget. Re-run after updating skills or gstack.

Codex reads ~/.agents/skills recursively, so it also picks up copies nested in
subfolders (the gstack repo, synced/, plugin bundles) and the Claude-flavoured
gstack-* folders, which duplicate the Codex-flavoured ones in ~/.codex/skills.
This rewrites one marked block at the end of ~/.codex/config.toml that turns
those duplicates off and raises the list budget to the maximum.
"""
from pathlib import Path

home = Path.home()
shared = home / ".agents" / "skills"
codex_own = home / ".codex" / "skills"
config = home / ".codex" / "config.toml"
START, END = "# >>> shared-skills (sync-skills.py)", "# <<< shared-skills"

off = [p for p in shared.rglob("SKILL.md") if len(p.relative_to(shared).parts) > 2]
off += [d / "SKILL.md" for d in shared.iterdir() if (codex_own / d.name / "SKILL.md").exists()]

block = [START, "[skills]", "max_context_tokens = 10000", ""]
for p in sorted(set(off)):
    block += ["[[skills.config]]", f'path = "{p.as_posix()}"', "enabled = false", ""]
block.append(END)

# Matt Pocock ships handoff as $handoff-only; updates bring that back, so undo it.
policy = shared / "handoff" / "agents" / "openai.yaml"
if policy.exists():
    policy.write_text(policy.read_text(encoding="utf-8").replace(
        "allow_implicit_invocation: false", "allow_implicit_invocation: true"), encoding="utf-8")

text = config.read_text(encoding="utf-8")
if START in text:
    text = text[: text.index(START)] + text[text.index(END) + len(END):]
config.write_text(text.rstrip() + "\n\n" + "\n".join(block) + "\n", encoding="utf-8")
print(f"Codex: {len(set(off))} duplicate skills turned off, budget 10000 tokens")

# OpenCode only reaches skills through its skill tool, so skills meant to be typed
# (disable-model-invocation, e.g. handoff, grill-me) get a /command each.
oc = home / ".config" / "opencode"
existing = {p.stem for d in ("command", "commands") if (oc / d).is_dir() for p in (oc / d).glob("*.md")}
made = []
for skill in sorted(shared.glob("*/SKILL.md")):
    head = skill.read_text(encoding="utf-8", errors="ignore").split("---")[1:2]
    name = skill.parent.name
    if not head or "disable-model-invocation: true" not in head[0] or name in existing:
        continue
    desc = next((l.split(":", 1)[1].strip().strip("\"'") for l in head[0].splitlines() if l.startswith("description:")), name)
    (oc / "command" / f"{name}.md").write_text(
        f'---\ndescription: "{desc[:150].replace(chr(34), chr(39))}"\n---\n'
        f"Load the `{name}` skill with the skill tool and follow its instructions.\n\n$ARGUMENTS\n",
        encoding="utf-8")
    made.append(name)
print(f"OpenCode: {len(made)} new /commands: {' '.join(made)}")
