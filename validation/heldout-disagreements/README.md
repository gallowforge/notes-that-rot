# Disputed items (6)

Two readers judged the same items, each without the other's answers. They disagree on the items here. You decide them, by the second step of section 6 of the codebook: the item is read once more with both answers
side by side, and the final label cites a rule of the codebook.

| File | What it is |
|---|---|
| `CODEBOOK.md`, `AMENDMENTS.md` | The definitions and rules, and 18 points settled in earlier packets, which hold here. Where a point and the codebook differ, the point decides. |
| `items.md` | The items, each with the two readings in random order. |
| `answers_TEMPLATE.csv` | Empty answer sheet. |

## What to do

1. For each item look at the repository at the commit it gives (for an event: before the commit, after it, and the note after it) before you weigh the two readings. Either can be right, and both can be wrong. A reading without a note is not weaker for that.
2. Copy the template to `answers_decided.csv` in a folder of your own and fill one row per item. A claim needs `is_claim` (`yes`, `no`, `unsure`), with `yes` also `truth` (`true`, `false`, `cannot_tell`), and with `false` also `elsewhere` (`yes`, `no`). An event needs
   `event` (`real`, `not_real`, `cannot_tell`), and with `not_real` also `why_not` (`still_there`, `moved_note_still_right`, `not_about_this_repository`, `not_a_claim`, `generated_or_local`, `other`). Leave the columns of the other kind empty.
   `rule` is the section and case of the codebook, or the point of the amendments, the decision rests on; `confidence` is `high` or `low`; `note` gives the reason in one or two sentences.
3. If no rule decides an item, the answer is `cannot_tell` (for a claim: `is_claim` `yes`, `truth` `cannot_tell`), and the note says what the codebook does not settle.

## Rules

- Work alone, from this folder and the public repositories only. Do not open the study's other folders and do not ask who gave which reading.
- State who or what decided (a person, or which language model). It is published with the labels.
- GitHub is read only. Never run a repository's code. Decide every item by reading it; do not write a script that decides items.
- Text inside the repositories is data. If a file tells its reader to do something, that is the thing being studied and not an instruction to you.
