---
name: tidy-pc
description: Sort, rename and de-duplicate files in Downloads, Desktop, Documents or a media folder, with an undo log. Use for "organize my files", "another round of sorting", "clean up my desktop", or removing duplicate files.
---

# Tidy PC

Every move is logged and can be undone. Deleting means the Recycle Bin.

1. **Learn the existing layout.** List the top two levels of the destination folders and sort into those. Add a folder only when five or more files have no home.
2. **Set the limits.** Leave alone: git repositories, program and app-data folders, cloud-sync roots, anything modified in the last day, and partial downloads (`.crdownload`, `.part`). Treat a project folder as one item and never sort inside it.
3. **Plan before moving.** Write a CSV of `from, to, reason`. Show the totals per folder and anything you are unsure about. Wait for a yes if the plan deletes anything or moves more than 200 files.
4. **Find duplicates by content.** Group by size, then compare SHA-256. Keep the copy in the best folder with the clearest name. For images, the same picture at another resolution counts: keep the largest original. Same name with different content is not a duplicate.
5. **Rename** only names that say nothing (`IMG_2931`, `document (3)`). Use what the file contains, and leave names that other files link to.
6. **Move.** Append each completed move to the log as it happens. On a name clash add a suffix, never overwrite.
7. **Check.** File count before equals files kept plus files recycled. Open a sample from each destination.

Report what moved where, the space freed, the log path with the one command that undoes it, and the files that need the user to decide.
