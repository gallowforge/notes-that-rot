# Added after the results were known

Nothing in this folder is part of the public plan. It was computed on 25 December 2026, when the results on the held-out repositories were known (`results/held-out`).
It answers no hypothesis and gets no verdict. A text that uses it says so where it is used.

| File | What it is | Program |
|---|---|---|
| `hundred.json` | what had become of a hundred claims that were true when written, after 90, 180 and 365 days, in five states, with intervals over repositories | `ntr.afterwards` |
| `rise.json` | the share of breaking changes that the same commit corrects, counted by commit, by the size of the commit, by whether the repository had one before, and by whether the commit carries the mark of a coding agent | `ntr.afterwards` |
| `taken-out.json` | 300 path claims, drawn by lot, that left their note while their target was there: was the target gone 7 and 30 days later? | `ntr.takenout` |
| `groups.json` | the outcomes dealt out by lot, and the analysis run again: no group changes its members but for the listed reasons | `ntr.groups` |
| `graces.json` | the planned slopes of the share corrected in time, with the planned times of grace, for each of the two samples alone; the slopes without grace are those of the verdicts, or the program stops | `ntr.graces` |
| `counts.json` | how many projects and statements stand behind each choice of section 8.6 that changes who is counted: the numbers beside the rows of the figure of choices. No estimate; without a choice the counts are those of the published results, or the program stops | `ntr.counts` |
| `draws.json` | three looks that the second computation (`results/recount/`) led to: 200 other lots of 50 claims per repository; the rise of correction for one fixed set of claims, written before 1 October 2025; the same in one fixed set of repositories | `ntr.draws` |

`hundred.json` agrees with the planned curves (`results/held-out/study.json`): the program stops if "wrong for a while" and "still wrong" together differ from the share gone stale by more than
0.2 points, or if the two ways of leaving the note before that differ by more than 0.3, or if a single claim more or less is counted. It was tried on planted git histories with known fates
(`validation/planted-truth/hundred.json`: largest difference 0.02 points, limit 0.5) and on made-up data whose shares can be worked out by hand (`pipeline/tests/test_afterwards.py`).

`groups.json` was made on all 4,000 records (3,802 analysed repositories), for both ways of dealing. The first full run, on the same records, found 12 of 18,834 group sizes that changed without a listed reason. All 12 belonged to two slopes of `rise.json`,
which exist only with 30 commits of each outcome or more: after the dealing one side had fewer, and the slope was not fitted. No group had changed its members. A smaller run on 250 repositories had not met the case. The rule for the number of commits was already
listed for the planned slopes, not for these two. It is listed for them now, and it was made stricter for all: it excuses a slope that is missing as a whole on one side, and nothing else. The second full run found no change without a reason.
