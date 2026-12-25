# Note on pass B

**Who made the pass.** A language model, Claude Opus 5.6 (`claude-opus-5-6`), working alone as an agent in Claude Code. Every item was read in the items files and decided by the model. Scripts were used only to search or show text, to write the typed decisions into `answers.csv` and to check the form of the sheet. Nothing outside the packet and this folder was used as material, and nothing on the web.

**How far the folders were used.** Where the item did not settle it, `files.txt`, `after.md`, `before.md`, `changes.txt` or `note.diff` in the item's folder were searched. For a few items longer passages of `after.md` were read. For no item were all five files read from beginning to end. A look-up showed, for example, that a name in the new notes is not in the list of files (K164).

**What was unclear in the codebook**

1. `new_place` against `taken_out` is not sharp when the thing is gone and the new notes describe a successor in general, a new parent folder, or a tool or skill that does the same job (K018, K023, K043, K048, K053, K115, K150, K163). The answer is the same, only `how` is open.
2. `confidence` does not say whether it is about `answer` or also about `how`. Here `low` was also used when only `how` was open, and the note then says so.
3. Rule 4 against rule 5 when a project is started anew and the new notes are mostly general rules, while a few folders keep their old names (K132), and when a large clean-up drops a list in which some entries still exist (K035).
4. A negated sentence ("this folder has no X of its own") does not fit the statement "a file exists at this path" (K073).
5. A new line that names a folder which is not in the repository, but is about the subject in general and not about the deleted thing (K084).
6. A path that leaves out its first folder both before and after the commit (K173, `specs/` in front). It was taken as put right, because the change follows the rename.

**What to know about the packet.** The look-up line "files or folders that end in" says "none" for relative paths with `../`, so these had to be resolved by hand. Long lines are cut in the items, so for some the full line is only in the folder.

**What went wrong.** The items files are too long to be read in one go and were read in pages. The work was interrupted once by a full context: from there on the earlier decisions were taken from the saved `answers.csv`, and K121 to K132 were saved from decisions written down before the interruption. No answers were lost.
