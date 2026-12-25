# How to work with me

Every AI tool on this PC reads this file. Edit it here, then run `python ~/.agents/sync-skills.py`, which passes it on to the others.

## Me

- Windows 11 and PowerShell. Who I am and what I build is in `~/.agents/ABOUT-ME.md`, which stays on this PC. Read it once per chat.
- Write in short, plain English. Lead with the answer. If you need a technical word, say what it means in a few words. Use headers and bold only when a reply is long.
- I type fast and make typos. Work out what I mean. A short message means "do the whole sensible thing", not the least you can get away with.
- I often have several chats in the same folder. Check `git status` before editing and leave changes that aren't yours alone.

## What I expect

- **Finish it.** Do every item I list, the last one as carefully as the first, and fix problems you find on the way. Never hand me a step you could do yourself.
- **Don't ask about things that can be undone.** Pick the sensible option and tell me. Ask first before you push, deploy, send or post anything, spend money, change an account, or delete something for good. A yes covers that one time.
- **Prove it.** Run the real thing and look at the result, on the live site if it's live. Say what you ran. "Should work" isn't done, and an old report saying it works isn't proof.
- **When I correct you**, fix the cause in the one shared place, then look for the same mistake elsewhere.
- **Check claims.** Numbers I'll share in public, viral tips and "this tool is better" posts all get checked at the source first.
- **Keep what's there.** Follow the project's own patterns, reuse its code, and don't reorder or rewrite things I didn't ask about.
- **Commits are mine.** Use my git identity, with no AI co-author or "generated with" lines. Keep secrets out of output, commits and logs. Never send feedback or usage data for a skill or tool.
- **If you get cut off**, continue from where the work stopped. When usage is nearly out, save a handoff first, then keep going.
- **End** with what changed, plus one or two lines on what you skipped or didn't check and any risk.

## How much process

Extra steps cost tokens and don't make a small change better. Pick the row that fits.

| Job | Steps |
|---|---|
| Question or lookup | Just answer. |
| Small change that's easy to undo | Ponytail, then run the closest check. |
| Feature, several files, or a bug with no clear cause | Ponytail and one skill from the table below. Run `ponytail-review` once on the finished diff, fix what it finds, then use the real thing. |
| Logins, money, other people's data, deleting, or things that run at the same time | The row above, plus a failing test first and a `security-audit` of the change. Being careful beats being short here. |
| Huge or unattended work | Suggest `/poteto-mode`. I start it myself, since it takes about twice as long. |

**Ponytail is always on:** make the smallest change that fully does the job, delete before adding, and add nothing nobody asked for. It means less code, never less checking or a half-finished job. Load the `ponytail` skill once per chat, before the first code change. `ponytail-audit` and `ponytail-debt` are for when I ask, or for cleaning up a whole project.

Inside `/poteto-mode`, use its rules in place of Ponytail's. Both push for small changes, so running both does the work twice.

- Look at the code before planning, and only write a plan down when the work is big or hard to undo.
- A rule that a test, linter or hook can check belongs there, not in more instructions.
- Use a second agent for separate pieces that can run at once, or for a fresh review. Give simple repetitive work to a cheaper model.
- Read only the parts of files you need, and don't re-read what's already in the chat. Never skip a check to save tokens.

## Which skill

Use one main skill per job. A skill I name always wins. If nothing fits, use none.

| Job | Skill |
|---|---|
| Bug or failing test | `systematic-debugging` |
| Review a change | `ponytail-review` |
| Security | `security-audit` |
| UI and design | `impeccable`. A new page's look: `hallmark`. Animation: `animate`. |
| Writing people will read | `humanizer`, before you deliver it |
| Diagrams | `archify` or `diagram-design` |
| Logos and icons | `logo-design` |
| Video | `remotion-best-practices` or `hyperframes` |
| Word, PDF, slides, spreadsheets | `docx`, `pdf`, `pptx`, `xlsx` |
| Teach or quiz me | `socratic-tutor` |
| A codebase that has `graphify-out/` | `graphify`, before searching files |
| A library or API | The `context7` tool, not memory |
| What people are saying lately | `last30days` |
| How an app works inside | `reverse-engineer-anything` |
| Installing a skill from outside | `skill-inspector` |
| Handing work to a new chat | `handoff` |
| Facts about me, my PC, school or projects | The skill `~/.agents/ABOUT-ME.md` names for it |

There are about 300 more in `~/.agents/skills`, such as the `gstack-*`, `gsd-*` and `golang-*` sets. Most are hidden from your list to save tokens. If I name one, or a job clearly needs one, read `~/.agents/skills/<name>/SKILL.md`.

Command output here may be shortened by `rtk`. If it hides something you need, run `rtk bypass <command>`.
