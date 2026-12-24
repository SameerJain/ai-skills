---
name: human-code
description: Refactor code so it reads like a careful person wrote it, with behavior unchanged. Use for "make the code human", "this is AI slop", "unslop the repo", or "clean up the structure". For prose use humanizer instead.
---

# Human code

The test: someone new to the repo can open any file and follow it without a guide.

1. **Pin behavior.** Run the existing checks and note the result. For a site, keep the current output or screenshots to compare against.
2. **Find the house style.** Read two or three files the owner wrote or likes and the formatter config. Match them.
3. **Work through the files**, largest and messiest first. In each one:
   - Delete code nothing calls, wrappers with one caller, options nobody sets, and error handling for things that cannot happen.
   - Give each line one job. Split a dense one-liner into named steps. Fewer lines is good until a reader has to decode one.
   - Name things after what they are in the domain: `attendance_by_year`, not `processed_data`.
   - Keep comments that say why. Delete comments that repeat the code, section banners and changelog notes.
   - Move repeated values and per-item special cases into one config or data file.
   - Group files by feature, with names that say what is inside.
4. **Cut fake tests.** Delete a test that still passes when the code it covers is broken. Keep or write ones that fail.
5. **Run the formatter and the same checks from step 1.** Results must match. Report lines before and after, what moved, and anything left alone because changing it was risky.

Keep each change small enough to review on its own. If the project is shared or graded, follow its rules on AI use and disclosure.
