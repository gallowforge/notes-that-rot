# The second computation of the results

On 25 December 2026, after the results on the held-out repositories had been computed and hashed, a second language model (Claude Sonnet 5.6) computed them again. It had the plan (`PROTOCOL.md`, version 1.2), a dictionary of the
data and the 4,000 frozen records, wrote its own programs, and saw no result on the held-out repositories. Its report and numbers were locked before anybody compared them. It is a language model by the same maker as the two that wrote the
study's programs, not an independent researcher, and it started from the same records: an error in the program that made the records would be in both.

| File | What it is |
|---|---|
| `REPORT.md`, `RESULTS.json` | its report and all its numbers, unchanged |
| `src/` | its programs, unchanged |
| `LOCKED`, `SHA256SUMS` | the SHA-256 sums that were taken when it was done; `ntr.recount` stops if a file is another |
| `compare.json` | every number that both have, side by side, with the reason where they differ (`python -m ntr.recount`) |
| `same-files.json` | the study's own program run on the files that the second model could see (`python -m ntr.recount --same-files cohort fresh --held-out`) |

**What agrees.** All four tests have the same answer and the same six findings are replicated. The rise for commands is "not replicated" there and "not established" here: its interval inside repositories contains zero in both, and the study's program
adds that one repository decides it. Two numbers count as the same if counts differ by at most 0.5% and estimates by at most a twentieth of the width of their interval, with each end within a fifth of it. These limits were set after the numbers were known.

**What differs, and why.** `compare.json` lists each case.

1. *Copies.* The study looks for copied files among all repositories it ever collected, also those tried before the plan. The second model did not have those. On its files the study's program gives its numbers.
2. *Two files.* In `decryptus/covenant` and `thunder-id/thunderid` the file `CONTRIBUTING.md` is not in the study's table of the newest commit. The study leaves its 7 paths and 9 commands out, the second model keeps them.
3. *Repositories analysed* (3,802 and 3,786). With its files the study's program analyses 3,812, ten more, because fewer files count as copies. The second model does not count 24 of these, which have no claim, nor two whose history could not be read to the end.
4. *At most 50 claims per repository.* They are drawn by lot. The two also draw from different lists. `results/afterwards/draws.json` has 200 lots for each list: the numbers of both lie among them.

**What it could not do again:** the search for copies among the repositories tried before the plan, and the analysis with the measured label error, since it did not have the labels. Its report uses rough shares there, and nothing of that part is used.
