"""Pass SKILL-ROUTING.md and its short skill list on to every AI tool.
Re-run after editing that file or updating skills or gstack.

Skills named in SKILL-ROUTING.md stay in each tool's list, along with the ones kept
out of git (.git/info/exclude), which are personal. The rest are hidden to save tokens.

Codex reads ~/.agents/skills recursively, so it also picks up copies nested in
subfolders (the gstack repo, synced/, plugin bundles) and the Claude-flavoured
gstack-* folders, which duplicate the Codex-flavoured ones in ~/.codex/skills.
This rewrites one marked block at the end of ~/.codex/config.toml that turns
those duplicates off and raises the list budget to the maximum.
"""
import json
import re
from pathlib import Path

home = Path.home()
shared = home / ".agents" / "skills"
codex_own = home / ".codex" / "skills"
config = home / ".codex" / "config.toml"
START, END = "# >>> shared-skills (sync-skills.py)", "# <<< shared-skills"

rules = home / ".agents" / "SKILL-ROUTING.md"
named = set(re.findall(r"`/?([a-z0-9-]+)`", rules.read_text(encoding="utf-8")))
named |= set(re.findall(r"skills/([a-z0-9-]+)", (home / ".agents/.git/info/exclude").read_text(encoding="utf-8")))
hidden = sorted(d.name for d in shared.iterdir() if (d / "SKILL.md").exists() and d.name not in named)

for link in (".gemini/GEMINI.md", ".qwen/QWEN.md", ".pi/agent/AGENTS.md",
             ".copilot/copilot-instructions.md", ".agents/AGENTS.md"):  # the last one is Goose's
    if not (home / link).exists():
        (home / link).symlink_to(rules)
        print(f"Linked ~/{link}")

# These two have no file of their own for global rules, so they get a copy inside one.
top, end = "<!-- my rules, copied from ~/.agents/SKILL-ROUTING.md by sync-skills.py -->", "<!-- end of my rules -->"
for name in ("AppData/Local/hermes/SOUL.md", ".openclaw/workspace/AGENTS.md"):
    if (home / name).exists():
        before, _, rest = (home / name).read_text(encoding="utf-8").partition(top)
        after = rest.partition(end)[2].strip()
        parts = [before.strip(), f"{top}\n{rules.read_text(encoding='utf-8').strip()}\n{end}", after]
        (home / name).write_text("\n\n".join(filter(None, parts)) + "\n", encoding="utf-8")

aider = home / ".aider.conf.yml"
if not aider.exists():
    aider.write_text(f"read: [{rules.as_posix()}]\n", encoding="utf-8")

# Hidden from Claude's list, but typing /name still works.
settings = home / ".claude" / "settings.json"
conf = json.loads(settings.read_text(encoding="utf-8"))
kept = {k: v for k, v in conf.get("skillOverrides", {}).items() if v != "user-invocable-only"}
conf["skillOverrides"] = {name: "user-invocable-only" for name in hidden} | kept
settings.write_text(json.dumps(conf, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Claude: {len(hidden)} skills hidden from the list")

off = [p for p in shared.rglob("SKILL.md") if len(p.relative_to(shared).parts) > 2]
off += [d / "SKILL.md" for d in shared.iterdir() if (codex_own / d.name / "SKILL.md").exists()]

off += [shared / name / "SKILL.md" for name in hidden]
off += [p for p in codex_own.glob("*/SKILL.md") if p.parent.name not in named]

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
print(f"Codex: {len(set(off))} duplicate or hidden skills turned off, budget 10000 tokens")

# In OpenCode the last matching rule wins, and a denied skill is left out of the list.
oc = home / ".config" / "opencode"
conf = json.loads((oc / "opencode.json").read_text(encoding="utf-8"))
conf["permissions"] = [p for p in conf.get("permissions", []) if p["action"] != "skill"] + [
    {"action": "skill", "resource": name, "effect": "deny"} for name in hidden]
(oc / "opencode.json").write_text(json.dumps(conf, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

# Skills meant to be typed (disable-model-invocation, e.g. grill-me) get a /command each,
# which reads the file, since the skill tool can't load a hidden one.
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
        f"Read {skill.as_posix()} and follow its instructions.\n\n$ARGUMENTS\n",
        encoding="utf-8")
    made.append(name)
print(f"OpenCode: {len(hidden)} skills hidden, {len(made)} new /commands: {' '.join(made)}")
