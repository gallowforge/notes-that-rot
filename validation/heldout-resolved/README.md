# Resolved labels of packet-heldout-v1

One label for each of the 280 items, from the two passes and the rule in section 6 of the codebook.

**Who did what.** All of them are language models. No person labelled, decided or checked an item.

| Step | Model | What it saw |
|---|---|---|
| Pass A (`../heldout-pass-A`) | claude-sonnet-5-6, which had not worked on the program that is being checked | the packet |
| Pass B (`../heldout-pass-B`) | claude-opus-5-6, the model that wrote that program, in a session that knew nothing of it | the packet |
| First step: each pass reads its disputed items again (`../heldout-reread`, `changes.csv` in both folders) | the same two sessions | the numbers of the eight disputed items, not the other answers |
| Third reader (`third_reader_answers.csv`, `THIRD-READER-NOTES.md`, unchanged copies) | claude-haiku-5-5 | the six items still disputed with both answers, not which pass gave which (`../heldout-disagreements`) |

**Result.** Both passes agree on 272 items; their answer stands. In the first step pass A took back two answers and cited the rule it had broken (S060, E006); pass B changed none. The third reader decided the other six, all with low confidence.
Two of its decisions agree with pass A, four with pass B. `decisions.csv` holds every step of the eight items.

**C073: an item with the wrong file name.** The note is `AGENTS.md`, but at the commit of the claim the same text stood in `docs/plan.md`, which was renamed to `AGENTS.md` later. The study follows a note back through renames (PROTOCOL.md, section 5.5), so the claim
is dated to that commit, as planned. The program that writes the packet looked for the older name among names of instruction files only, and showed no text. All three readers found the text and noticed the mismatch. The label was decided on the
text as it stood. How often a note began under a name that is no instruction file's is in `DEVIATIONS.md`.

**What agreement does not show.** Two models that read alike can be wrong together. Pass B comes from the model that built the program, and all three models have the same maker.
