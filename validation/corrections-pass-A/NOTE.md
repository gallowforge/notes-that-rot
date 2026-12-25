# Pass A: who did it, what was unclear, what went wrong

Pass made by a language model: Claude Sonnet 5.6 (model ID claude-sonnet-5-6), as a subagent in Claude Code.
Every row was decided by the model after reading that item. A small helper (w.py, in this folder) only wrote
the decisions into answers.csv and decided nothing.

## Unclear in the codebook

- new_place or taken_out when the successor is of a different kind, is only described without a path, or is
  one of several files now named in place of the old one. I marked such rows low where it mattered.
- Step 4 against step 5 when a commit deletes the thing and also rewrites or cuts the whole notes file, so that
  lines about kept things leave too, and the new text does not describe the new layout.
- A notes file that is itself removed: I used other_reason when the thing still exists, and treated removal
  together with the thing as taken_out.
- How to read a bare file name, or a path that only comes from a chain of `cd` lines: I used the place the
  surrounding text points to.

## What went wrong

- The work was interrupted once by a context compaction. Decisions saved before it were kept in answers.csv;
  a few made but not yet saved were written from the summary after checking two item folders.
- Long lines in the items files are cut with [...]; for some items I had to look into the item folder.
- I opened parts of item folders (searches or partial prints), not necessarily every file of a folder in full.
