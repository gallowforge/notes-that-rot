# Where each limit of the short version stands

25 December 2026. The short version was written anew. Its earlier text (commit `63b1f62`) held the limits below. The rule: no limit of a claim that stays in the short version may go. "Short" names the section where the limit stands now. "Full" names the section of the full version for what is no longer in the short one.

## Still in the short version

| Limit | Where |
|---|---|
| The rise in the abstract has its limits in the same sentence: single direct commits, and now also paths written before October 2025 | abstract; 4.2; What follows |
| The price of a check after a change is shown in one of two samples by use, in both by project | abstract; 4.3; Table 2; What follows |
| The labels come from language models, no person checked any | abstract; 1; 4.2; Limits; Statements |
| Statements could go stale faster than counted: 2.4 times for paths, 3.6 for commands, 1.4 for versions; for paths this rests on 2 of 50 labels. The 2.4 comes from 2,000 random draws; with 300,000 draws it is 2.35, so what holds is "more than twice" | abstract; 1 |
| If later corrections count too, the rise is smaller | abstract; 4.2; Table 1 |
| Old paths: a part of the rise may come from statements and projects that enter later | 4.2 |
| What the program cannot check is left out | 1 |
| Advice 5 (name the file, not the version) was not tested, nor were 3 and 4 | 1.1 |
| Paths called false when written: 9,580 of 270,224, of which 502 to 4,137 really were | 1.1 |
| Ratio for README and CONTRIBUTING: they go stale faster if no project counts with more than 50 statements | Table 2 |
| The labels' main pattern (right on what became false, wrong on what never was true) had been seen before | 2 |
| By use the two samples differ in the price: −0.2 and 1.8 checks | 4.3; note of Figure 3 |
| Not every stamped rule was kept, above all who labels | 4.2; Changes from the plan |
| Figure 1 is an estimate, dates mixed, few statements followed for a full year (the three counts), one real group had 16.0% | 1; Figure 1 |
| Figure 1 holds only statements that were true when written | 1 |
| For 1.7% of paths the breaking commit also ended the whole notes file | 1 |
| The labels are few: 30, 20 and 10, with their intervals | 1 |
| A use is a later commit, not an agent reading | 1 |
| The advice for paths is inferred from the price and was not tested; it holds for paths only | 1.1 |
| No alarm does not mean true, with the three cases (a moved file, a command that fails, a statement that cannot be read) | 1.1 |
| Times in milliseconds are from local copies | 1.1 |
| 41% instead of 32% if the end of a whole notes file is no correction | 1.1 |
| What the program calls false from the start is mostly not false; so no share of paths that are false today | 1.1; 3 |
| Most of what we found about paths was known | 2 |
| Neither sample stands for all of GitHub | 3 |
| The loose match of paths, with both numbers under the strict one | 3 |
| Three faults of the program, found after the results; the rise and the uses of stale paths with the repaired one, the second as an upper value | 3 |
| The second program was partly tuned to labels and contradicts 8.0% of the versions that it settles | 3 |
| The limit of 2 checks was chosen after the results on the trial projects (new here) | 3 |
| The second computation could not redo two steps | 3 |
| The samples differ too much for one common rate | 4.1 |
| The models that judged corrections: one had finished the program, against our own rule (new); both saw the commit message; no trend can be read; 23 to 29 of 30 if unsure answers count against us | 4.2 |
| More breaking commits touch the notes at all: 51 to 92% (new) | 4.2 |
| True paths left more often over time too in the second sample; all commits edited notes 1.9 times as often; the ratios are closer; this comparison came after the data | 4.2 |
| Not shown for single direct commits, for old paths, or in the first sample with 30 days or more | 4.2; Tables 1 and 2 |
| We cannot say why the share rose | 4.2; What follows |
| 60 days: the last quarter rests on 930 of 4,495 paths | Table 1 |
| Whole notes files that ended: 68% or 88% instead of 85% | Figure 2 |
| A check after a change misses nothing by construction | 4.3 |
| The price if only agents' commits count as uses | 4.3 (without the number); Table 2 |
| Commands and versions cost more to check after a change | 1.1 |
| Doubt: a false doubt is weighed like a missed error; the mark misses more than a check; 73% if an edit inside a file counts | 4.3 |
| Commands corrected faster, and versions no longer slower, if no project counts with more than 50 statements | Table 2 |
| Statements that cannot be read are not counted; true ones can be useless; files watched, not agents; main branches, last day | Limits |
| Most analyses of 4.2, Figure 1 and Table 1 came after the results; one control missed its aim | Changes from the plan |
| That the labels were final before the results rests on our own log | Statements |
| The author's interest in Holdfast, now also beside the advice | 1.1; Statements |

## Now only in the full version

| Limit | The claim it belongs to | Where in the full version |
|---|---|---|
| 30 of the 48 statements called false from the start were no statement about the project | The short version gives 14 of 48 | 4.1 |
| 6.8% of paths called false at the newest commit, 3.8 to 12.2% with the labels | The short version says that no share is given | 4.1 |
| Rates with the label error put in (paths 0.46 instead of 0.52, up to 1.27) | The short version keeps "up to 2.4 times" | 4.1 |
| Commands are the least sure: the changes confirmed in both sets of labels together | The short version keeps 15 of 20 and 3.6 times | 4.1 |
| In a set from the trial projects one pass had filled in the same answer for 129 of 150 | Only labels of the new projects are quoted in the short version | 3.5 |
| What each of the three faults was, and the monthly rate with the repaired program | The short version gives the rise, the uses and the answers with it | 3.3; 4.8 |
| Which two steps the second computation could not redo; that it started from the same records | The short version says that there were two | 4.9 |
| Rates of commands and versions by sample and quarter | These rates are no longer in the short version | 4.2 |
| Merge commits in the first sample alone: 3.9 points per quarter (−9.7 to 17.5) | The short version says that three places matter most | 4.3; Table 8 |
| Direct commits by sample; the rise with the kind of commit held in the model; the same in odds | The short version keeps the result for both samples | 4.3 |
| The size by which true paths left more often in the second sample (4.9 points per quarter) | The short version says that they did | 4.3 |
| Other causes that are possible: more agents, other projects | The short version says that the reason is open | 4.3 |
| The share of stale uses that the mark catches (86%) | The short version says that it misses more than a check | 4.5 |
| The numbers of each prediction, the ratio with at most 50 statements among them | Table 2 says it in words | 4.6; Table 11 |
| What two models foretold | The claim is gone from the short version | 4.6; Appendix |
| Treude and Baltes read 23.0% as no precise prevalence; outdated references in other documentation last for years | The short version keeps "a feasibility signal" | 2 |
| The hours of the time stamps, and which analyses came before and which after the second computation | The short version names the analyses | Statements; Changes from the plan |
| Intervals come from drawing whole projects again and again | The short version says "95% intervals" | 3.8 |
