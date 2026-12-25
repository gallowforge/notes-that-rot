# Looks added after review 3: definitions, and what each outcome will change

25 December 2026. **Everything here is added after the results were known, in answer to a review.** Nothing here is part of the plan (`PROTOCOL.md`, version 1.2), nothing gets one of the plan's verdicts, and no verdict of the
plan is changed by it. This file was committed, and its hash was sent to public time-stamp servers, before any number below was computed.

## 0. What was known when this was written

- All results of the study, and the later looks in `results/afterwards/`. Of these the following bear on the looks below: the share of breaking changes to paths corrected in the same commit rose from 38% (2025Q4) to 85% (2026Q4); the rise by size of the
  commit, by project, by agent mark, with days allowed, for old statements and in a fixed set of projects.
- The review (`REVIEW-3.md`), with its own table for look A4 and its citation of the study's variant S16 for look D1. Those two are therefore not blind. The numbers of A1, A2, A3, B and C had not been computed by anybody we know of.
- One record was opened to see the names of its fields. No outcome was counted.

## 1. Terms used in all looks

Records: the frozen records of the 4,000 held-out repositories, as they are. Population: as in the main analysis (`DATA-DICTIONARY.md`, 5.1 and 5.2), notes files only, kind **path** unless another kind is named. Quarters: 2025Q4 to 2026Q4 in UTC.

- *Broken statement*: goes stale at a commit, or is corrected in the commit that breaks it. Notes that ended in that commit are outside, as in the main analysis (look A4 puts them back).
- *Breaking commit*: a commit of the main line with at least one broken path statement.
- *Slope*: the study's own model (`ntr.rates.share_trend`): points per quarter, with the age of the statement, once over all projects and once inside projects, errors grouped by project, 95% intervals.
- Every number is also given for each of the two samples alone. A sentence in the paper that holds in one sample only says so.

## 2. A: the tests that can sink the result

**The result under test:** *the commit that breaks a path now corrects it in the notes more often than a year ago.* **The rival:** *notes are rewritten more often, and broken lines go with the rest.*

### A1. Placebo: do the unbroken lines of the same notes vanish as often?

For a broken statement *s* of note *n* at commit *c*, take the other path statements that stood in *n* just before *c*, were true when written and still true, and were not broken by *c* (the program still finds them right after *c*). *Vanished* = the statement left the
note at *c* and no other note of the project says it. Statements that became not checkable at *c* are left out. The placebo of *s* is the share of these unbroken statements that vanished. A broken statement without any unbroken neighbour has no placebo and is left out of this look on both
sides; their number is given.

- *Share by quarter*: the mean of the placebo over the broken statements. So each note and commit weighs as much as in the main share. Beside it: the share of the same broken statements that were corrected.
- *Slopes* of both, and of their difference (corrected, 0 or 1, minus placebo), over all projects and inside projects.
- *Share above chance* = (corrected − placebo) / (1 − placebo), by quarter: what is left of the main share if a broken line also goes whenever its neighbours go.
- Second forms, which decide nothing: each unbroken statement counted once; statements of all three kinds as neighbours; without neighbours from the same source line as a broken statement; the share of broken statements whose note was edited at all in *c*, and the two shares among those only;
  the notes in which all unbroken statements vanished, counted.

| Outcome | Rule |
|---|---|
| **stands** | the slope of the difference lies above 0 with its whole interval, over all projects and inside projects, and the slope of the placebo is at most half that of the corrected share in both |
| **falls** | the slope of the difference over all projects does not lie above 0 with its whole interval, or inside projects the placebo rises at least as steeply as the corrected share |
| **weakened** | everything else |

### A2. Merge style

For each breaking commit GitHub is asked for the number of parents, the first line of the message, and whether the commit is still there. The number of those that are gone is given.

- *Merge*: two or more parents. *Numbered*: one parent, and the first line holds "(#n)" with n a number. *Direct*: one parent and no such mark.
- The share corrected by quarter and the slopes within each of the three; the mix of the three by quarter; the slope over all with indicators for the three; and the share per quarter if the mix had stayed that of 2025Q4.
- Second form: "direct" also without a merged pull request that GitHub ties to the commit.
- A group is fitted with at least 100 breaking changes, 30 left stale and 30 corrected, the rule of the plan.

| Outcome | Rule, for direct commits |
|---|---|
| **stands** | the slope lies above 0 with its whole interval over all projects and inside projects, and inside projects it is at least half the slope of all commits together |
| **falls** | the slope over all projects does not lie above 0 with its whole interval |
| **weakened** | everything else, also too few events |

### A3. How often are notes edited at all?

1. From the records: of all commits of the main line while a followed note existed, the share that edits a followed note (its first version not counted), by quarter, pooled and as the mean over projects.
2. The same for commits of similar size that break nothing. The records do not hold the size of a commit. So: one breaking commit per project and quarter, by lot; its up to 30 ancestors on the main line with their number of changed files, from GitHub; the partner is the ancestor in the same quarter that breaks no
   followed statement and has the nearest number of changed files, within a factor of two; ties go to the nearer commit. Given: the share of partners and of the breaking commits that edit a followed note, by quarter, and how many have no partner.

If the share among partners rises by at least as many points from the first to the last quarter as that among the breaking commits, look A counts as **weakened** at best.

### A4. Notes that ended in the breaking commit

The share corrected by quarter if these statements count as not corrected, and if they count as corrected, with our program. Both rows go into the paper whatever they show, and Figure 2 says that they are outside.

### What A changes in the paper

| A1 and A2 | Title line and abstract | Figure 2 |
|---|---|---|
| both stand | the sentence on the rise stays, with "corrects" as far as look B allows. The placebo and the direct commits are named beside it, in the abstract in half a sentence | the title stays; the placebo is drawn in it |
| one or both weakened, none falls | the abstract gives the rise together with the number that weakens it, in the same sentence; the title line does not name the rise | the placebo is drawn in it, and the title says both |
| one or both fall | the paper says that notes are **rewritten** more often, not that they are corrected more often. Title line, abstract, conclusion and advice follow. The rise is no longer called a result | the title says that broken and unbroken lines leave the notes together, or that the rise goes with the way commits are merged |

## 3. B: labels for "corrected"

**Packet.** 150 path statements that the program calls corrected in the breaking commit, 30 per quarter, drawn by lot over both samples together, at most one per project in the whole packet. 30 controls: path statements that left a note while the program still found them true, 6 per quarter, from projects not among the 150, not moved, not gone
with their note. Items are shuffled. Quarter, sample and the program's verdict are not shown. If the text of a commit cannot be fetched, the next one in the order of the lot takes its place; replacements are counted.

**Question.** What did this commit do about the statement? `put_right` / `still_wrong` (reworded, but the new words are wrong too) / `other_reason` (the line left for another reason, or the thing is still there) / `cannot_tell`. The codebook gives an order of decisions and examples from outside the packet.

**Readers.** Two passes by two language models, a third model for the items where they differ. No person labels. The author of this program does not label. The answers are committed before they are joined with the key.

- *Controls*: if fewer than 27 of 30 are called `other_reason`, the labels do not tell the two apart. Then they are reported and not used, and the paper says "takes out or rewords".
- *Share put right* = put_right / (put_right + still_wrong + other_reason), by quarter and in all, with exact 95% intervals. `cannot_tell` is counted apart.
- *Share corrected by the labels*, by quarter = the main share × the share put right in that quarter. Its rise from 2025Q4 to 2026Q4 with a 95% interval: projects drawn again for the first factor, a beta distribution (k + 1/2, n − k + 1/2) for the second.

| Outcome | Word in the paper |
|---|---|
| at least 90% put right in all, and at least 80% in each quarter | "corrects" stays, with the numbers |
| at least 75% in all, and the rise by the labels above 0 with its whole interval | "takes out or rewords"; the share corrected by the labels stands beside it in the text and in Figure 2 |
| less, or the rise by the labels not above 0 | the paper does not speak of corrections. Figure 2 shows the share by the labels, and look A counts as fallen |

## 4. C: three faults of the program

The numbers of the plan's program (history rules 3) stay the main ones. A second version stands beside it, with tests written first: the reviewer's made-up repositories.

1. *A changed statement inside one note.* If a statement leaves a note in the commit that breaks it, and the same commit writes into the same note a statement of the same type that is false there, and it names the same thing (the same target with another folder, filter or file argument; else for a path the same last name; else for a version the same tool), then the old statement was
   not corrected: it goes stale at that commit. If the new one is true, it was corrected. If it cannot be checked, it counts as corrected and is counted apart. The number of new statements that are false, true and not checkable is given.
2. *Tracked files in folders with a generator's name.* A path that was once found at its exact place may become false, whatever its folder is called. Paths that the project's ignore file covers stay not checkable.
3. *A folder replaced by a link.* A path that still opens through a link inside the repository is true.

*Size.* 1 and 2 can be read from the frozen records (new statements stand there with their commit and verdict; for 2 the commit at which the statement became not checkable, or left the note, and the reason). For 3 GitHub is asked whether a folder above the target is a link at the breaking commit. Given: the rate of going stale, the
share corrected by quarter and its slope, for each repair alone and for all together; and the four planned tests and seven findings as far as they use these events. What the records cannot give is named. If a planned verdict would change, work stops there and the change is reported before anything else is written.

## 5. D: small looks

1. *A match elsewhere counts as stale* (the plan's variant S16; also S6, only exact matches): rate, share corrected, slope. Already computed; it is moved into the text.
2. *The price of noticing a change.* On the local clones of the 215 pilot projects: the time of `git diff-tree -r --name-status` between the two newest commits, and between the newest and the one ten commits back; median and 90th percentile, beside the time of one look-up. Read-only, warm cache, one process.
3. *Figure 1 by starting quarter.* The share wrong and still there, by days since writing, for paths and versions written in each quarter from 2025Q4 to 2026Q3, each as far as at least 100 statements are still followed.
4. *Checking when a line is written.* Of the paths that an agents' note received, how many the program called false at that commit; times the share of these that the labels found false (new projects 14 of 48, and both label sets together), with an interval; beside it the number that went stale later.

## 6. What is not done

No new data after 2026-12-23, no new repository, no change of the plan's thresholds, no other quarter boundaries. Looks that come to mind while computing are listed as "not planned here" when they are reported.
