---
name: push-redeploy
description: Commit, push, deploy and prove the live version changed. Use only when the user asks to push, ship, redeploy, or "push when done".
---

# Push and redeploy

1. **Look.** Check the branch, the remote and the full diff. Other sessions may share the folder, so stage only files that belong to this task, by name. Stop and ask if the diff holds a secret, a local-only file such as a handoff or `.env`, or changes you cannot account for.
2. **Check.** Run the project's own checks. A failing check stops the push.
3. **Commit.** Subject under 50 characters, plain words, says what changed for the user. Leave out AI co-author lines and "generated with" footers if the user's rules say so.
4. **Push** to the branch the project deploys from. A rejected push means someone else pushed: fetch and integrate. Force-push or rewrite history only when the user asks for that exact thing.
5. **Deploy** the way the repo already does it (a push hook, `railway up`, `vercel --prod`, a release script). Read the config or README to find out which.
6. **Prove it.** Wait for the deploy to finish, then load the live URL, or the released file, and find the specific change. For a bot, check that the running process started after the push. For a desktop app, install the new version and read its version number.

Done when the live version shows the change. Report the commit, the live link and what you saw there. If the deploy failed, give the log line that says why.
