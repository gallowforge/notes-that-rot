# Held-out labels, pass B

280 items of `packet-heldout-v1`: 120 claims, 60 history events, 100 claims at the latest commit.

- **Who:** a language model, claude-opus-5-6, in a session of its own. **It is the same model that wrote the program that is being checked.** The session knew nothing of that work, but the two can share habits of reading. No person labelled or checked an item.
- **What it saw:** the packet, and the public repositories through GitHub's read-only interface. Not the program's answers, and not the other pass.
- **Condensed once:** the session's context was replaced by its own summary once, during the sheet of claims at the latest commit. Items S044 to S077 were read before that point and written down after it.
- `answers_*.csv` and `LABELLER-NOTES.md` are unchanged copies of what was handed in. In the notes this pass is called p2.
- `changes.csv`: the first step of section 6 of the codebook. The labeller got the numbers of the eight disputed items, without the other answers, and read them again alone. It could change an answer only by citing the rule its first answer had broken. The first sheets stay as they were, and agreement is computed on them.
