# Second analysis of the held-out records

Computed from the packet alone (PROTOCOL.md, DATA-DICTIONARY.md, records). No result of the study was seen. Intervals are 95%. 'Pooled' is both held-out samples. All programs are in `src/`, all numbers in `RESULTS.json`.

## Limits that apply to everything

1. The copy rule (dictionary 5.1) also searches the calibration slice and the pilot sample. Neither is in the packet, so copies were searched among the 4,000 held-out records only. Counts will therefore differ from a full computation. Section 'Without the copy rule' brackets the effect.
2. The label files are not in the packet. The label-error step of the verdict rule (E1) is an approximation: not-real shares of 15/75 for instruction-file paths (from 'the 60 of 75' in section 6), 7/97 for README/CONTRIBUTING paths, and an ASSUMED 11/75 for commands and versions; the split of undone events into dropped / still true / corrected is unknown and was run four ways (equal thirds and each alone).
3. E2 to E5, the corrected share of false claims (RQ1), and controls P1 were not computed (not asked, or need labels or other data).

## A. Sample

|  | cohort | fresh |
|---|---|---|
| records | 2000 | 2000 |
| error | 15 | 0 |
| no_note_left | 106 | 67 |
| history_error | 0 | 1 |
| timeout | 0 | 1 |
| no_rows | 7 | 17 |
| analysed_history | 1872 | 1914 |
| files_mirror | 130 | 357 |
| files_copy | 496 | 645 |
| repos_with_a_copy | 194 | 164 |

### pooled: 3786 repositories analysed

| count | instruction path | instruction command | instruction version | comparison path | comparison command | comparison version |
|---|---|---|---|---|---|---|
| claims | 199,542 | 31,005 | 4,174 | 39,534 | 8,186 | 1,583 |
| repos_with_claims | 3,538 | 2,622 | 1,318 | 2,297 | 1,339 | 707 |
| events | 4,623 | 494 | 586 | 946 | 161 | 107 |
| repos_with_events | 918 | 194 | 346 | 245 | 69 | 77 |
| claim_months | 891,076 | 181,981 | 19,469 | 126,588 | 31,138 | 4,595 |
| corrected_at_once | 9,144 | 1,174 | 388 | 2,466 | 380 | 163 |
| note_ended_in_breaking_commit | 3,449 | 248 | 23 | 0 | 0 | 0 |
| removed_while_true_competing | 56,936 | 6,979 | 1,183 | 11,043 | 2,058 | 504 |
| repaired | 3,152 | 325 | 306 | 767 | 129 | 69 |
| uses | 145,936,730 | 22,331,130 | 2,130,001 | 21,376,120 | 4,813,735 | 515,256 |
| stale_uses | 1,642,907 | 106,553 | 207,419 | 160,950 | 43,153 | 25,541 |

### cohort: 1872 repositories analysed

| count | instruction path | instruction command | instruction version | comparison path | comparison command | comparison version |
|---|---|---|---|---|---|---|
| claims | 100,915 | 18,545 | 2,395 | 12,735 | 3,330 | 719 |
| repos_with_claims | 1,791 | 1,415 | 721 | 1,105 | 605 | 333 |
| events | 1,943 | 271 | 431 | 262 | 58 | 62 |
| repos_with_events | 506 | 122 | 254 | 90 | 25 | 43 |
| claim_months | 568,910 | 134,753 | 12,423 | 54,070 | 16,378 | 2,430 |
| corrected_at_once | 4,122 | 675 | 277 | 687 | 135 | 89 |
| note_ended_in_breaking_commit | 1,991 | 188 | 17 | 0 | 0 | 0 |
| removed_while_true_competing | 29,621 | 4,164 | 776 | 2,313 | 559 | 227 |
| repaired | 1,260 | 191 | 244 | 170 | 41 | 38 |
| uses | 75,244,475 | 13,658,714 | 1,272,349 | 7,427,301 | 1,817,048 | 225,340 |
| stale_uses | 777,693 | 62,394 | 145,671 | 50,270 | 10,267 | 15,929 |

### fresh: 1914 repositories analysed

| count | instruction path | instruction command | instruction version | comparison path | comparison command | comparison version |
|---|---|---|---|---|---|---|
| claims | 98,627 | 12,460 | 1,779 | 26,799 | 4,856 | 864 |
| repos_with_claims | 1,747 | 1,207 | 597 | 1,192 | 734 | 374 |
| events | 2,680 | 223 | 155 | 684 | 103 | 45 |
| repos_with_events | 412 | 72 | 92 | 155 | 44 | 34 |
| claim_months | 322,166 | 47,228 | 7,046 | 72,518 | 14,760 | 2,165 |
| corrected_at_once | 5,022 | 499 | 111 | 1,779 | 245 | 74 |
| note_ended_in_breaking_commit | 1,458 | 60 | 6 | 0 | 0 | 0 |
| removed_while_true_competing | 27,315 | 2,815 | 407 | 8,730 | 1,499 | 277 |
| repaired | 1,892 | 134 | 62 | 597 | 88 | 31 |
| uses | 70,692,255 | 8,672,416 | 857,652 | 13,948,819 | 2,996,687 | 289,916 |
| stale_uses | 865,214 | 44,159 | 61,748 | 110,680 | 32,886 | 9,612 |

Control N1 (claims that cannot break, approximate definition): 1 of 1317 went stale. Control P2: check at every use caught 1,956,879 of 1,956,879 stale uses; never-flag caught 0.

## Correction factors (section 8.7, my own computation, 20,000 splits)

| set | hazard factor (max of N3, N4) | N3 share p<0.05 | N4 share p<0.05 |
|---|---|---|---|
| pooled | 1.085 | 0.069 | 0.051 |
| cohort | 1.018 | 0.054 | 0.054 |
| fresh | 1.097 | 0.074 | 0.053 |

| N5 factor | pooled | cohort | fresh |
|---|---|---|---|
| rate|path | 1.059 | 1.051 | 1.070 |
| recall|path | 1.055 | 1.048 | 1.055 |
| h4|path | 1.071 | 1.033 | 1.112 |
| rate|command | 1.021 | 1.046 | 1.058 |
| recall|command | 1.088 | 1.075 | 1.130 |
| h4|command | 1.049 | 1.022 | 1.095 |
| rate|version | 1.014 | 1.009 | 1.059 |
| recall|version | 1.026 | 1.058 | 1.060 |
| h4|version | 1.040 | 1.062 | 1.162 |

N3 and N4 geometric mean hazard ratios lie within 0.95 to 1.05 in every set.

## B. Confirmatory tests

| test | estimate (corrected interval) | p (corrected) | Holm level | verdict |
|---|---|---|---|---|
| H2d docs against instruction files, path | 1.210 (0.911 to 1.606) | 0.1878 | 0.0250 | undecided |
| H3a repair, command against path | 0.989 (0.727 to 1.345) | 0.9444 | 0.0500 | alike |
| H3b repair, version against path | 0.640 (0.508 to 0.806) | 0.0001 | 0.0125 | supported |
| H4 difference in checks per use, by use | 0.0077 (0.0036 to 0.0134) | 0.0003 | 0.0167 | supported |
| H4 the same, by repository | -0.0542 (-0.0597 to -0.0488) | <0.0001 |  |  |

H4's p-value in Holm is the larger of the two: 0.0003.

Uncorrected, and each sample alone:

| test | pooled, no factor | cohort | fresh | p of cohort-fresh difference |
|---|---|---|---|---|
| H2d | 1.210 (0.932 to 1.570), p 0.1530 | 1.365 (0.893 to 2.085) | 1.122 (0.809 to 1.555) | 0.472 |
| H3a | 0.989 (0.745 to 1.313), p 0.9397 | 1.287 (0.980 to 1.690) | 0.770 (0.452 to 1.311) | 0.092 |
| H3b | 0.640 (0.517 to 0.791), p <0.0001 | 0.727 (0.558 to 0.947) | 0.473 (0.310 to 0.720) | 0.089 |
| H4 by use | 0.0077 (0.0038 to 0.0130) | -0.0017 (-0.0055 to 0.0017) | 0.0177 (0.0082 to 0.0353) | 0.007 |
| H4 by repository | -0.0542 (-0.0597 to -0.0488) | -0.0838 (-0.0900 to -0.0777) | -0.0231 (-0.0320 to -0.0141) | 0.000 |

In the fresh sample alone H4 by use has p = 0.7848 against the margin (its interval contains 0.02). Both samples lie below the margin, so the rule's contradiction test is not met.

Events (total; reference group, compared group(s)):

- h2d: 5569; [4623, 946]
- h3a: 3783; [3152, 325, 306]
- h3b: 3783; [3152, 325, 306]
- kinds_version: 5703; [4623, 494, 586]
- early: 2706; [1404, 1302]

The verdict steps:

| test | answer before checks | HR without one repository | repositories that change the answer | answer without five strongest | approx. E1 |
|---|---|---|---|---|---|
| H2d | undecided | 1.133 to 1.261 (strongest: OpenAgentsInc/openagents) | 2 | alike | thirds: undecided, drop: undecided, true: undecided, corr: undecided |
| H3a | alike | 0.949 to 1.065 (strongest: POWERFULMOVES/PMOVES.AI) | 0 | alike | thirds: alike, drop: alike, true: alike, corr: alike |
| H3b | supported | 0.629 to 0.686 (strongest: OpenAgentsInc/openagents) | 0 | supported | thirds: supported, drop: supported, true: supported, corr: supported |

H4: no single repository among the ten most influential (both weightings) lifts the difference to the margin or loses significance (0 failures); approximate E1 holds in all four variants: True.

Label-error estimates (approximation, Rubin's rule, 20 repetitions each):

| quantity | thirds | drop | true | corr |
|---|---|---|---|---|
| h2d | 1.4030 (0.9739 to 2.0214) | 1.4000 (0.9733 to 2.0138) | 1.4052 (0.9739 to 2.0275) | 1.4032 (0.9738 to 2.0220) |
| kinds_command | 0.6143 (0.4505 to 0.8377) | 0.6130 (0.4500 to 0.8349) | 0.6152 (0.4504 to 0.8404) | 0.6143 (0.4503 to 0.8379) |
| kinds_version | 5.8305 (4.2152 to 8.0646) | 5.9054 (4.3094 to 8.0925) | 5.7688 (4.1392 to 8.0399) | 5.8187 (4.2008 to 8.0596) |
| h3a | 0.9802 (0.6803 to 1.4125) | 0.9802 (0.6803 to 1.4125) | 0.9802 (0.6803 to 1.4125) | 0.9802 (0.6803 to 1.4125) |
| h3b | 0.6365 (0.4929 to 0.8218) | 0.6365 (0.4929 to 0.8218) | 0.6365 (0.4929 to 0.8218) | 0.6365 (0.4929 to 0.8218) |
| early | 3.4915 (2.4226 to 5.0321) | 3.4916 (2.4237 to 5.0300) | 3.4970 (2.4261 to 5.0406) | 3.4859 (2.4185 to 5.0244) |
| slope|path|all | -10.8732 (-13.4087 to -8.3376) | -11.5175 (-13.9897 to -9.0452) | -11.5175 (-13.9897 to -9.0452) | -9.8454 (-12.3957 to -7.2951) |
| slope|path|inside | -10.2498 (-15.0854 to -5.4142) | -10.8142 (-15.7001 to -5.9284) | -10.8142 (-15.7001 to -5.9284) | -9.1640 (-13.9300 to -4.3981) |
| slope|command|all | -8.0537 (-11.8106 to -4.2968) | -8.3023 (-12.0400 to -4.5646) | -8.3023 (-12.0400 to -4.5646) | -7.5423 (-11.3018 to -3.7829) |
| slope|command|inside | -3.5515 (-10.0519 to 2.9490) | -3.6527 (-10.2527 to 2.9473) | -3.6527 (-10.2527 to 2.9473) | -3.4148 (-9.6322 to 2.8025) |
| h4 | 0.0077 (0.0027 to 0.0126) | 0.0077 (0.0027 to 0.0126) | 0.0077 (0.0027 to 0.0126) | 0.0077 (0.0027 to 0.0126) |
| h4|by_repo | -0.0543 (-0.0598 to -0.0488) | -0.0543 (-0.0598 to -0.0488) | -0.0542 (-0.0597 to -0.0487) | -0.0543 (-0.0598 to -0.0488) |
| recall | 0.7548 (0.6969 to 0.8126) | 0.7548 (0.6969 to 0.8126) | 0.7548 (0.6969 to 0.8126) | 0.7548 (0.6969 to 0.8126) |
| recall|by_repo | 0.5462 (0.5144 to 0.5780) | 0.5462 (0.5144 to 0.5780) | 0.5462 (0.5144 to 0.5780) | 0.5462 (0.5144 to 0.5780) |
| fa30 | -0.4133 (-0.4546 to -0.3719) | -0.4138 (-0.4551 to -0.3726) | -0.4125 (-0.4539 to -0.3711) | -0.4136 (-0.4550 to -0.3721) |
| fa30|by_repo | -0.3996 (-0.4103 to -0.3889) | -0.4001 (-0.4108 to -0.3894) | -0.3987 (-0.4094 to -0.3880) | -0.4001 (-0.4107 to -0.3894) |
| fa90 | -0.1229 (-0.1656 to -0.0802) | -0.1233 (-0.1660 to -0.0806) | -0.1222 (-0.1649 to -0.0795) | -0.1232 (-0.1659 to -0.0804) |
| fa90|by_repo | -0.1818 (-0.1921 to -0.1715) | -0.1823 (-0.1926 to -0.1720) | -0.1809 (-0.1913 to -0.1706) | -0.1823 (-0.1926 to -0.1720) |

## C. The seven findings

| finding | estimate | beside it | verdict |
|---|---|---|---|
| 1. versions against paths, hazard ratio | 5.478 (4.445 to 6.752), p <0.0001 | uncorrected 5.478 (4.519 to 6.642) | replicated |
| 2. days 0-30 against 31-180, paths | 3.470 (2.550 to 4.720), p <0.0001 | uncorrected 3.470 (2.613 to 4.607) | replicated |
| 3. slope of share left stale, path, points per quarter | all: -12.53 (-14.89 to -10.18); inside repositories: -11.76 (-16.35 to -7.18) | shuffled 95% range -3.54 to 3.42 (mean -0.02) | replicated |
| 4. slope of share left stale, command, points per quarter | all: -9.03 (-12.70 to -5.37); inside repositories: -4.15 (-11.11 to 2.80) | shuffled 95% range -6.13 to 6.19 (mean -0.03) | not replicated |
| 5. recall of 30-day time-to-live, paths | by use: 0.758 (0.699 to 0.799); by repository: 0.554 (0.529 to 0.579) |  | replicated |
| 6. false alarms: structural touch minus age 30 d, paths | by use: -0.414 (-0.453 to -0.369); by repository: -0.400 (-0.411 to -0.389) |  | replicated |
| 7. false alarms: structural touch minus age 90 d, paths | by use: -0.123 (-0.168 to -0.083); by repository: -0.182 (-0.193 to -0.172) |  | replicated |

The command slope is negative over all breaking changes and its interval contains zero inside repositories: that, under the plan's rule, is 'not replicated' for commands.

Each sample alone:

| quantity | cohort | fresh |
|---|---|---|
| versions/paths | 9.279 (7.273 to 11.839) | 2.577 (1.808 to 3.672) |
| first 30 days | 3.180 (2.262 to 4.471) | 3.723 (2.234 to 6.203) |
| slope path all | -10.81 (-14.09 to -7.53) | -14.20 (-16.95 to -11.44) |
| slope path inside | -7.53 (-12.83 to -2.23) | -16.82 (-20.70 to -12.95) |
| slope command all | -5.05 (-9.33 to -0.77) | -15.75 (-20.98 to -10.51) |
| slope command inside | -2.30 (-9.44 to 4.84) | -14.10 (-22.24 to -5.97) |
| path|ttl30|recall | 0.763 (0.658 to 0.838) | 0.754 (0.699 to 0.790) |
| path|ttl30|recall|by_repo | 0.611 (0.579 to 0.643) | 0.484 (0.447 to 0.521) |
| path|fa_touched_struct_minus_age30 | -0.457 (-0.514 to -0.376) | -0.367 (-0.396 to -0.328) |
| path|fa_touched_struct_minus_age30|by_repo | -0.511 (-0.523 to -0.499) | -0.283 (-0.299 to -0.267) |
| path|fa_touched_struct_minus_age90 | -0.204 (-0.256 to -0.136) | -0.037 (-0.069 to -0.006) |
| path|fa_touched_struct_minus_age90|by_repo | -0.291 (-0.305 to -0.278) | -0.067 (-0.081 to -0.053) |

The separate rates behind findings 6 and 7 (paths, pooled):

| policy | false-alarm rate by use | by repository | recall by use | by repository |
|---|---|---|---|---|
| touched_struct | 0.252 (0.237 to 0.268) | 0.195 (0.189 to 0.201) | 0.856 (0.809 to 0.895) | 0.859 (0.839 to 0.878) |
| age30 | 0.665 (0.625 to 0.703) | 0.595 (0.585 to 0.606) | 0.801 (0.748 to 0.845) | 0.670 (0.645 to 0.694) |
| age90 | 0.375 (0.335 to 0.421) | 0.377 (0.367 to 0.387) | 0.515 (0.421 to 0.614) | 0.440 (0.414 to 0.467) |

## D. Sizes (instruction files)

### Gone stale per 100 claim-months, 2026 (mean of four quarters)

| set | kind | weighting | rate | Q1, Q2, Q3, Q4 |
|---|---|---|---|---|
| pooled | path | by_claim | 0.571 (0.468 to 0.691) | 1.035, 0.608, 0.384, 0.257 |
| pooled | path | by_repo | 0.387 (0.340 to 0.438) | 0.747, 0.408, 0.206, 0.187 |
| pooled | command | by_claim | 0.248 (0.181 to 0.325) | 0.415, 0.325, 0.153, 0.097 |
| pooled | command | by_repo | 0.219 (0.165 to 0.278) | 0.335, 0.306, 0.110, 0.124 |
| pooled | version | by_claim | 2.801 (2.401 to 3.221) | 3.900, 2.971, 2.430, 1.902 |
| pooled | version | by_repo | 2.477 (2.165 to 2.807) | 2.934, 3.189, 2.078, 1.709 |
| cohort | path | by_claim | 0.341 (0.270 to 0.441) | 0.568, 0.356, 0.235, 0.203 |
| cohort | path | by_repo | 0.269 (0.227 to 0.314) | 0.511, 0.263, 0.159, 0.141 |
| cohort | command | by_claim | 0.163 (0.113 to 0.222) | 0.243, 0.205, 0.097, 0.108 |
| cohort | command | by_repo | 0.171 (0.120 to 0.229) | 0.218, 0.221, 0.074, 0.170 |
| cohort | version | by_claim | 3.184 (2.724 to 3.668) | 4.006, 3.505, 3.171, 2.054 |
| cohort | version | by_repo | 2.847 (2.436 to 3.285) | 3.360, 3.813, 2.449, 1.766 |
| fresh | path | by_claim | 1.095 (0.822 to 1.409) | 2.323, 1.112, 0.614, 0.332 |
| fresh | path | by_repo | 0.690 (0.558 to 0.839) | 1.464, 0.754, 0.289, 0.254 |
| fresh | command | by_claim | 0.549 (0.298 to 0.838) | 1.116, 0.713, 0.291, 0.075 |
| fresh | command | by_repo | 0.375 (0.220 to 0.559) | 0.738, 0.530, 0.182, 0.049 |
| fresh | version | by_claim | 2.145 (1.431 to 2.968) | 3.647, 1.977, 1.280, 1.676 |
| fresh | version | by_repo | 1.640 (1.231 to 2.096) | 1.701, 1.774, 1.463, 1.621 |

### Share gone stale after 365 days (pooled)

| kind | cumulative incidence (removal competes) - main | by repository | 1 - Kaplan-Meier (removal censored) - other choice | by repository | at risk |
|---|---|---|---|---|---|
| path | 0.0331 (0.0290 to 0.0378) | 0.0291 | 0.0421 (0.0365 to 0.0484) | 0.0330 | 14141 |
| command | 0.0220 (0.0167 to 0.0289) | 0.0195 | 0.0261 (0.0193 to 0.0352) | 0.0220 | 4166 |
| version | 0.2005 (0.1775 to 0.2271) | 0.1942 | 0.2604 (0.2272 to 0.2988) | 0.2376 | 250 |

Each sample and the horizons 30, 90, 180 days are in RESULTS.json (`curves`).

### Breaking changes corrected in the same commit, per quarter

**path** (pooled)

| quarter | corrected / breaking | per claim | one vote per commit | one vote per repository |
|---|---|---|---|---|
| 2025Q4 | 271 / 712 | 0.381 (0.275 to 0.485) | 0.320 (0.260 to 0.382) [310 commits] | 0.313 (0.251 to 0.376) [183 repos] |
| 2026Q1 | 1149 / 2316 | 0.496 (0.413 to 0.579) | 0.418 (0.375 to 0.458) [785 commits] | 0.392 (0.349 to 0.436) [394 repos] |
| 2026Q2 | 1456 / 2638 | 0.552 (0.484 to 0.617) | 0.510 (0.472 to 0.548) [910 commits] | 0.502 (0.461 to 0.543) [482 repos] |
| 2026Q3 | 2295 / 3247 | 0.707 (0.654 to 0.761) | 0.668 (0.632 to 0.703) [1048 commits] | 0.668 (0.632 to 0.705) [517 repos] |
| 2026Q4 | 3853 / 4514 | 0.854 (0.818 to 0.885) | 0.810 (0.784 to 0.834) [1433 commits] | 0.790 (0.762 to 0.818) [622 repos] |

| quarter | cohort | fresh |
|---|---|---|
| 2025Q4 | 168/381 = 0.441 (0.280 to 0.570) | 103/331 = 0.311 (0.196 to 0.441) |
| 2026Q1 | 580/1050 = 0.552 (0.441 to 0.655) | 569/1266 = 0.449 (0.344 to 0.568) |
| 2026Q2 | 696/1159 = 0.601 (0.520 to 0.674) | 760/1479 = 0.514 (0.414 to 0.613) |
| 2026Q3 | 800/1154 = 0.693 (0.623 to 0.759) | 1495/2093 = 0.714 (0.642 to 0.791) |
| 2026Q4 | 1809/2111 = 0.857 (0.796 to 0.907) | 2044/2403 = 0.851 (0.808 to 0.886) |

**command** (pooled)

| quarter | corrected / breaking | per claim | one vote per commit | one vote per repository |
|---|---|---|---|---|
| 2025Q4 | 125 / 215 | 0.581 (0.416 to 0.717) | 0.490 (0.381 to 0.593) [87 commits] | 0.473 (0.356 to 0.591) [64 repos] |
| 2026Q1 | 146 / 261 | 0.559 (0.413 to 0.705) | 0.565 (0.468 to 0.662) [123 commits] | 0.583 (0.488 to 0.677) [101 repos] |
| 2026Q2 | 227 / 358 | 0.634 (0.498 to 0.759) | 0.628 (0.547 to 0.712) [157 commits] | 0.634 (0.549 to 0.716) [124 repos] |
| 2026Q3 | 272 / 343 | 0.793 (0.693 to 0.870) | 0.771 (0.696 to 0.840) [163 commits] | 0.778 (0.705 to 0.847) [120 repos] |
| 2026Q4 | 362 / 405 | 0.894 (0.824 to 0.944) | 0.868 (0.818 to 0.914) [182 commits] | 0.861 (0.804 to 0.912) [143 repos] |

| quarter | cohort | fresh |
|---|---|---|
| 2025Q4 | 98/151 = 0.649 (0.452 to 0.785) | 27/64 = 0.422 (0.175 to 0.700) |
| 2026Q1 | 100/154 = 0.649 (0.493 to 0.782) | 46/107 = 0.430 (0.230 to 0.704) |
| 2026Q2 | 157/220 = 0.714 (0.579 to 0.837) | 70/138 = 0.507 (0.271 to 0.752) |
| 2026Q3 | 107/139 = 0.770 (0.634 to 0.882) | 165/204 = 0.809 (0.660 to 0.906) |
| 2026Q4 | 188/220 = 0.855 (0.739 to 0.939) | 174/185 = 0.941 (0.886 to 0.977) |

**version** (pooled)

| quarter | corrected / breaking | per claim | one vote per commit | one vote per repository |
|---|---|---|---|---|
| 2025Q4 | 26 / 110 | 0.236 (0.133 to 0.347) | 0.219 (0.130 to 0.317) [89 commits] | 0.219 (0.131 to 0.313) [77 repos] |
| 2026Q1 | 31 / 154 | 0.201 (0.126 to 0.287) | 0.203 (0.133 to 0.280) [123 commits] | 0.213 (0.138 to 0.293) [105 repos] |
| 2026Q2 | 52 / 194 | 0.268 (0.181 to 0.358) | 0.272 (0.188 to 0.358) [160 commits] | 0.240 (0.172 to 0.311) [138 repos] |
| 2026Q3 | 97 / 218 | 0.445 (0.347 to 0.549) | 0.447 (0.367 to 0.527) [160 commits] | 0.451 (0.371 to 0.533) [141 repos] |
| 2026Q4 | 178 / 257 | 0.693 (0.615 to 0.766) | 0.703 (0.632 to 0.770) [213 commits] | 0.696 (0.627 to 0.762) [165 repos] |

| quarter | cohort | fresh |
|---|---|---|
| 2025Q4 | 22/83 = 0.265 (0.138 to 0.400) | 4/27 = 0.148 (0.030 to 0.318) |
| 2026Q1 | 25/114 = 0.219 (0.133 to 0.316) | 6/40 = 0.150 (0.021 to 0.348) |
| 2026Q2 | 38/147 = 0.259 (0.161 to 0.359) | 14/47 = 0.298 (0.118 to 0.508) |
| 2026Q3 | 62/158 = 0.392 (0.284 to 0.515) | 35/60 = 0.583 (0.404 to 0.736) |
| 2026Q4 | 127/178 = 0.713 (0.618 to 0.801) | 51/79 = 0.646 (0.500 to 0.772) |

### Share of stale claims later repaired

| set | kind | count | share | by repository | without note-ended | within 1 d | within 30 d | within 180 d |
|---|---|---|---|---|---|---|---|---|
| pooled | path | 3152/4623 | 0.682 (0.629 to 0.730) | 0.570 (0.540 to 0.599) | 0.650 (0.594 to 0.702) | 0.214 (0.153 to 0.282) | 0.416 (0.351 to 0.481) | 0.630 (0.573 to 0.682) |
| pooled | command | 325/494 | 0.658 (0.561 to 0.750) | 0.639 (0.572 to 0.704) | 0.638 (0.540 to 0.732) | 0.223 (0.143 to 0.311) | 0.393 (0.299 to 0.488) | 0.573 (0.476 to 0.666) |
| pooled | version | 306/586 | 0.522 (0.462 to 0.582) | 0.501 (0.451 to 0.551) | 0.482 (0.421 to 0.545) | 0.049 (0.031 to 0.070) | 0.212 (0.167 to 0.260) | 0.444 (0.388 to 0.500) |
| cohort | path | 1260/1943 | 0.648 (0.574 to 0.721) | 0.565 (0.525 to 0.605) | 0.610 (0.540 to 0.679) | 0.214 (0.132 to 0.304) | 0.409 (0.320 to 0.506) | 0.592 (0.513 to 0.674) |
| cohort | command | 191/271 | 0.705 (0.584 to 0.806) | 0.650 (0.564 to 0.733) | 0.680 (0.558 to 0.786) | 0.240 (0.137 to 0.348) | 0.369 (0.240 to 0.489) | 0.590 (0.458 to 0.707) |
| cohort | version | 244/431 | 0.566 (0.499 to 0.632) | 0.541 (0.483 to 0.599) | 0.521 (0.451 to 0.589) | 0.053 (0.031 to 0.079) | 0.237 (0.182 to 0.295) | 0.476 (0.413 to 0.538) |
| fresh | path | 1892/2680 | 0.706 (0.634 to 0.767) | 0.575 (0.531 to 0.619) | 0.679 (0.598 to 0.747) | 0.214 (0.134 to 0.312) | 0.421 (0.334 to 0.509) | 0.657 (0.581 to 0.723) |
| fresh | command | 134/223 | 0.601 (0.454 to 0.753) | 0.620 (0.512 to 0.725) | 0.590 (0.441 to 0.745) | 0.202 (0.090 to 0.350) | 0.422 (0.286 to 0.585) | 0.552 (0.412 to 0.695) |
| fresh | version | 62/155 | 0.400 (0.286 to 0.525) | 0.391 (0.295 to 0.489) | 0.384 (0.265 to 0.514) | 0.039 (0.012 to 0.075) | 0.142 (0.082 to 0.215) | 0.355 (0.245 to 0.475) |

The 'within d days' columns are the plain share of all stale claims. The other choice, cumulative incidence with unrepaired claims censored (pooled): path: 1 d 0.216 (0.154 to 0.288), 30 d 0.427 (0.361 to 0.498), 180 d 0.697 (0.643 to 0.747); command: 1 d 0.225 (0.145 to 0.314), 30 d 0.403 (0.306 to 0.503), 180 d 0.630 (0.528 to 0.731); version: 1 d 0.050 (0.032 to 0.071), 30 d 0.221 (0.173 to 0.270), 180 d 0.532 (0.472 to 0.594).

### Stale uses per 1,000 uses

| set | kind | by use | by repository |
|---|---|---|---|
| pooled | path | 11.26 (9.05 to 14.12) | 11.68 (10.13 to 13.36) |
| pooled | command | 4.77 (3.05 to 6.89) | 6.67 (4.89 to 8.69) |
| pooled | version | 97.38 (72.39 to 125.13) | 87.04 (76.15 to 98.34) |
| cohort | path | 10.34 (8.17 to 12.70) | 10.93 (9.14 to 12.92) |
| cohort | command | 4.57 (2.61 to 7.19) | 7.14 (4.81 to 9.89) |
| cohort | version | 114.49 (84.22 to 147.22) | 121.13 (104.07 to 138.89) |
| fresh | path | 12.24 (8.53 to 18.65) | 12.46 (9.98 to 15.27) |
| fresh | command | 5.09 (2.23 to 9.01) | 6.12 (3.53 to 9.24) |
| fresh | version | 72.00 (34.25 to 120.63) | 44.68 (33.68 to 56.63) |

### All policies (pooled; beyond what was asked)

**path**

| policy | recall | recall by repo | false alarms | FA by repo | checks/use | checks by repo | uncaught/1000 | uncaught by repo |
|---|---|---|---|---|---|---|---|---|
| never | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 11.258 (9.048 to 14.117) | 11.679 (10.129 to 13.362) |
| age7 | 0.945 (0.911 to 0.966) | 0.858 (0.840 to 0.876) | 0.887 (0.868 to 0.902) | 0.782 (0.774 to 0.791) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.623 (0.377 to 1.031) | 1.469 (0.939 to 2.223) |
| age30 | 0.801 (0.748 to 0.845) | 0.670 (0.645 to 0.694) | 0.665 (0.625 to 0.703) | 0.595 (0.585 to 0.606) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 2.244 (1.687 to 3.011) | 3.581 (2.710 to 4.614) |
| age90 | 0.515 (0.421 to 0.614) | 0.440 (0.414 to 0.467) | 0.375 (0.335 to 0.421) | 0.377 (0.367 to 0.387) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 5.461 (4.129 to 7.260) | 5.951 (4.863 to 7.180) |
| age180 | 0.267 (0.190 to 0.359) | 0.239 (0.217 to 0.261) | 0.165 (0.129 to 0.204) | 0.202 (0.194 to 0.210) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 8.252 (6.601 to 10.437) | 8.215 (6.961 to 9.598) |
| touched_any | 0.856 (0.809 to 0.895) | 0.859 (0.839 to 0.878) | 0.726 (0.707 to 0.741) | 0.610 (0.602 to 0.618) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 1.617 (1.148 to 2.228) | 1.126 (0.890 to 1.385) |
| touched_struct | 0.856 (0.809 to 0.895) | 0.859 (0.839 to 0.878) | 0.252 (0.237 to 0.268) | 0.195 (0.189 to 0.201) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 1.617 (1.148 to 2.228) | 1.126 (0.890 to 1.385) |
| check_use | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| every10c | 0.988 (0.984 to 0.991) | 0.821 (0.801 to 0.840) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.100 (0.100 to 0.100) | 0.107 (0.105 to 0.109) | 0.130 (0.093 to 0.178) | 1.799 (1.108 to 2.703) |
| every50c | 0.949 (0.931 to 0.961) | 0.602 (0.577 to 0.627) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.020 (0.020 to 0.020) | 0.025 (0.023 to 0.027) | 0.574 (0.407 to 0.800) | 4.361 (3.377 to 5.506) |
| every200c | 0.854 (0.810 to 0.886) | 0.367 (0.343 to 0.392) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.005 (0.005 to 0.005) | 0.010 (0.008 to 0.011) | 1.645 (1.189 to 2.214) | 7.400 (6.199 to 8.736) |
| every1d | 0.977 (0.969 to 0.982) | 0.808 (0.787 to 0.827) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.187 (0.140 to 0.243) | 3.805 (3.413 to 4.244) | 0.260 (0.186 to 0.361) | 1.516 (1.022 to 2.248) |
| every7d | 0.923 (0.902 to 0.940) | 0.714 (0.691 to 0.736) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.027 (0.020 to 0.034) | 0.541 (0.485 to 0.603) | 0.862 (0.633 to 1.175) | 2.412 (1.804 to 3.210) |
| every30d | 0.791 (0.727 to 0.840) | 0.569 (0.545 to 0.593) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.006 (0.005 to 0.008) | 0.127 (0.114 to 0.141) | 2.355 (1.689 to 3.298) | 4.182 (3.283 to 5.237) |
| ttl7 | 0.919 (0.882 to 0.943) | 0.749 (0.727 to 0.771) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.018 (0.013 to 0.023) | 0.123 (0.119 to 0.128) | 0.909 (0.597 to 1.393) | 1.879 (1.332 to 2.640) |
| ttl30 | 0.758 (0.699 to 0.799) | 0.554 (0.529 to 0.579) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.005 (0.004 to 0.006) | 0.051 (0.048 to 0.054) | 2.722 (2.071 to 3.633) | 4.261 (3.358 to 5.319) |
| ttl90 | 0.481 (0.405 to 0.558) | 0.345 (0.322 to 0.368) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.001 (0.001 to 0.002) | 0.021 (0.019 to 0.023) | 5.845 (4.499 to 7.642) | 6.488 (5.391 to 7.728) |
| combined_any | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.050 (0.039 to 0.064) | 0.146 (0.141 to 0.151) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| combined_struct | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.026 (0.019 to 0.034) | 0.069 (0.066 to 0.073) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| combined_struct_no_note | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.007 (0.005 to 0.009) | 0.019 (0.018 to 0.020) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |

**command**

| policy | recall | recall by repo | false alarms | FA by repo | checks/use | checks by repo | uncaught/1000 | uncaught by repo |
|---|---|---|---|---|---|---|---|---|
| never | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 4.772 (3.047 to 6.894) | 6.675 (4.889 to 8.694) |
| age7 | 0.935 (0.869 to 0.984) | 0.817 (0.768 to 0.864) | 0.905 (0.886 to 0.920) | 0.786 (0.776 to 0.797) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.308 (0.084 to 0.640) | 1.170 (0.472 to 2.104) |
| age30 | 0.822 (0.701 to 0.918) | 0.661 (0.602 to 0.718) | 0.719 (0.683 to 0.750) | 0.602 (0.590 to 0.615) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.850 (0.364 to 1.524) | 2.163 (1.143 to 3.446) |
| age90 | 0.592 (0.450 to 0.719) | 0.441 (0.380 to 0.501) | 0.448 (0.409 to 0.487) | 0.381 (0.369 to 0.393) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 1.946 (1.094 to 3.026) | 3.286 (2.082 to 4.729) |
| age180 | 0.307 (0.186 to 0.446) | 0.238 (0.189 to 0.290) | 0.227 (0.196 to 0.262) | 0.204 (0.195 to 0.214) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 3.304 (1.978 to 4.937) | 4.546 (3.141 to 6.201) |
| touched_any | 0.973 (0.942 to 0.992) | 0.952 (0.925 to 0.976) | 0.868 (0.850 to 0.883) | 0.644 (0.631 to 0.658) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.131 (0.043 to 0.261) | 0.356 (0.118 to 0.665) |
| touched_struct | 0.973 (0.942 to 0.992) | 0.952 (0.925 to 0.976) | 0.781 (0.746 to 0.811) | 0.514 (0.498 to 0.530) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.131 (0.043 to 0.261) | 0.356 (0.118 to 0.665) |
| check_use | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| every10c | 0.982 (0.973 to 0.987) | 0.788 (0.739 to 0.835) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.100 (0.100 to 0.100) | 0.104 (0.102 to 0.106) | 0.087 (0.062 to 0.120) | 1.292 (0.530 to 2.353) |
| every50c | 0.924 (0.885 to 0.948) | 0.545 (0.487 to 0.603) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.020 (0.020 to 0.020) | 0.023 (0.021 to 0.025) | 0.360 (0.262 to 0.487) | 2.793 (1.665 to 4.207) |
| every200c | 0.791 (0.703 to 0.849) | 0.333 (0.278 to 0.388) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.005 (0.005 to 0.005) | 0.008 (0.006 to 0.010) | 0.998 (0.715 to 1.356) | 4.829 (3.264 to 6.632) |
| every1d | 0.973 (0.956 to 0.984) | 0.731 (0.678 to 0.782) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.249 (0.209 to 0.296) | 3.272 (2.875 to 3.734) | 0.129 (0.080 to 0.202) | 1.081 (0.554 to 1.760) |
| every7d | 0.919 (0.862 to 0.958) | 0.640 (0.583 to 0.695) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.035 (0.030 to 0.042) | 0.465 (0.409 to 0.531) | 0.388 (0.204 to 0.657) | 1.753 (0.981 to 2.741) |
| every30d | 0.795 (0.681 to 0.870) | 0.508 (0.450 to 0.564) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.008 (0.007 to 0.010) | 0.109 (0.096 to 0.125) | 0.978 (0.548 to 1.598) | 2.527 (1.586 to 3.716) |
| ttl7 | 0.915 (0.839 to 0.962) | 0.678 (0.620 to 0.733) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.024 (0.020 to 0.028) | 0.117 (0.112 to 0.122) | 0.406 (0.186 to 0.766) | 1.542 (0.782 to 2.528) |
| ttl30 | 0.770 (0.646 to 0.859) | 0.498 (0.440 to 0.554) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.006 (0.005 to 0.008) | 0.045 (0.042 to 0.048) | 1.097 (0.615 to 1.770) | 2.647 (1.602 to 3.950) |
| ttl90 | 0.582 (0.443 to 0.701) | 0.333 (0.281 to 0.386) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.002 (0.002 to 0.002) | 0.018 (0.016 to 0.020) | 1.993 (1.190 to 3.018) | 3.761 (2.526 to 5.233) |
| combined_any | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.055 (0.047 to 0.065) | 0.141 (0.134 to 0.148) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| combined_struct | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.053 (0.045 to 0.062) | 0.132 (0.125 to 0.138) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| combined_struct_no_note | 1.000 (0.999 to 1.000) | 0.999 (0.998 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.039 (0.033 to 0.046) | 0.086 (0.080 to 0.091) | 0.001 (0.000 to 0.003) | 0.001 (0.000 to 0.001) |

**version**

| policy | recall | recall by repo | false alarms | FA by repo | checks/use | checks by repo | uncaught/1000 | uncaught by repo |
|---|---|---|---|---|---|---|---|---|
| never | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 97.380 (72.389 to 125.131) | 87.040 (76.152 to 98.343) |
| age7 | 0.976 (0.965 to 0.985) | 0.936 (0.913 to 0.956) | 0.900 (0.882 to 0.914) | 0.753 (0.736 to 0.769) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 2.321 (1.415 to 3.367) | 4.869 (2.545 to 7.768) |
| age30 | 0.896 (0.861 to 0.927) | 0.847 (0.816 to 0.877) | 0.707 (0.672 to 0.736) | 0.544 (0.526 to 0.562) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 10.168 (6.956 to 13.747) | 11.291 (8.076 to 14.985) |
| age90 | 0.673 (0.583 to 0.754) | 0.647 (0.606 to 0.688) | 0.406 (0.366 to 0.451) | 0.312 (0.296 to 0.329) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 31.877 (23.073 to 41.734) | 27.741 (22.531 to 33.341) |
| age180 | 0.324 (0.224 to 0.431) | 0.372 (0.331 to 0.414) | 0.192 (0.157 to 0.233) | 0.150 (0.139 to 0.163) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 65.836 (46.694 to 87.597) | 50.951 (43.460 to 58.770) |
| touched_any | 0.996 (0.993 to 0.998) | 0.992 (0.985 to 0.997) | 0.951 (0.931 to 0.965) | 0.817 (0.801 to 0.832) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.416 (0.209 to 0.680) | 0.687 (0.157 to 1.504) |
| touched_struct | 0.996 (0.993 to 0.998) | 0.992 (0.985 to 0.997) | 0.951 (0.931 to 0.965) | 0.817 (0.801 to 0.832) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.416 (0.209 to 0.680) | 0.687 (0.157 to 1.504) |
| check_use | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| every10c | 0.989 (0.985 to 0.992) | 0.838 (0.808 to 0.867) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.100 (0.100 to 0.100) | 0.106 (0.103 to 0.110) | 1.077 (0.843 to 1.379) | 9.725 (6.987 to 12.949) |
| every50c | 0.940 (0.917 to 0.955) | 0.565 (0.523 to 0.607) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.020 (0.020 to 0.020) | 0.022 (0.020 to 0.024) | 5.866 (4.622 to 7.427) | 31.646 (25.900 to 37.807) |
| every200c | 0.824 (0.763 to 0.866) | 0.339 (0.299 to 0.380) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.005 (0.005 to 0.005) | 0.008 (0.006 to 0.010) | 17.186 (13.481 to 21.817) | 52.401 (44.534 to 60.720) |
| every1d | 0.984 (0.979 to 0.988) | 0.850 (0.820 to 0.877) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.307 (0.256 to 0.374) | 3.281 (2.796 to 3.840) | 1.518 (1.169 to 1.962) | 6.988 (5.081 to 9.383) |
| every7d | 0.948 (0.934 to 0.958) | 0.771 (0.737 to 0.803) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.044 (0.036 to 0.053) | 0.470 (0.401 to 0.549) | 5.090 (3.834 to 6.617) | 10.966 (8.475 to 13.911) |
| every30d | 0.836 (0.797 to 0.865) | 0.634 (0.596 to 0.670) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.010 (0.008 to 0.012) | 0.110 (0.093 to 0.128) | 15.980 (11.970 to 20.555) | 19.361 (15.982 to 23.140) |
| ttl7 | 0.951 (0.936 to 0.963) | 0.788 (0.753 to 0.820) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.027 (0.023 to 0.033) | 0.118 (0.111 to 0.126) | 4.742 (3.616 to 6.077) | 9.926 (7.266 to 13.073) |
| ttl30 | 0.852 (0.821 to 0.876) | 0.660 (0.621 to 0.698) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.008 (0.006 to 0.009) | 0.046 (0.042 to 0.051) | 14.422 (10.925 to 18.375) | 18.251 (14.696 to 22.225) |
| ttl90 | 0.552 (0.440 to 0.646) | 0.448 (0.409 to 0.486) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.002 (0.002 to 0.003) | 0.019 (0.016 to 0.022) | 43.578 (29.474 to 62.299) | 35.852 (30.486 to 41.527) |
| combined_any | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.117 (0.098 to 0.138) | 0.234 (0.222 to 0.245) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| combined_struct | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.117 (0.098 to 0.138) | 0.234 (0.222 to 0.245) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| combined_struct_no_note | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.107 (0.089 to 0.127) | 0.197 (0.186 to 0.208) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |

## E. Own checks on the rise of the share corrected in the same commit

Each row: share corrected per quarter (count), then the slope of the share LEFT STALE (negative = more is corrected), over all breaking changes and inside repositories.

**path**

| check | 2025Q4 | 2026Q1 | 2026Q2 | 2026Q3 | 2026Q4 | slope all | slope inside |
|---|---|---|---|---|---|---|---|
| as planned (reference) | 0.38 (271/712, 183 repos) | 0.50 (1149/2316, 394 repos) | 0.55 (1456/2638, 482 repos) | 0.71 (2295/3247, 517 repos) | 0.85 (3853/4514, 622 repos) | -12.5 (-14.9 to -10.2) | -11.8 (-16.3 to -7.2) |
| E-a only repositories with a note before 1 Oct 2025 and commits in all five quarters | 0.42 (136/323, 93 repos) | 0.52 (316/605, 116 repos) | 0.63 (437/695, 129 repos) | 0.67 (371/552, 130 repos) | 0.86 (1206/1401, 147 repos) | -11.0 (-15.2 to -6.8) | -6.1 (-11.8 to -0.4) |
| E-b the same with a note before 1 Jan 2026 | 0.40 (237/587, 145 repos) | 0.52 (657/1267, 194 repos) | 0.62 (662/1073, 196 repos) | 0.70 (778/1104, 205 repos) | 0.86 (1566/1819, 229 repos) | -11.7 (-14.9 to -8.4) | -9.3 (-14.6 to -3.9) |
| E-c without the 10 repositories with most breaking changes | 0.34 (211/617, 180 repos) | 0.54 (1018/1898, 387 repos) | 0.56 (1317/2369, 474 repos) | 0.72 (1818/2541, 510 repos) | 0.84 (3050/3646, 613 repos) | -11.8 (-13.9 to -9.7) | -11.3 (-14.4 to -8.3) |
| E-d without the 10 repositories with most stale events | 0.33 (211/637, 181 repos) | 0.55 (983/1773, 386 repos) | 0.58 (1364/2347, 474 repos) | 0.73 (1913/2604, 509 repos) | 0.86 (3740/4357, 616 repos) | -12.1 (-14.2 to -10.1) | -13.1 (-16.4 to -9.8) |
| E-e only commits that broke one claim | 0.31 (57/183, 128 repos) | 0.36 (150/422, 277 repos) | 0.47 (228/480, 319 repos) | 0.62 (346/556, 359 repos) | 0.79 (606/767, 434 repos) | -13.4 (-15.0 to -11.9) | -12.9 (-15.6 to -10.2) |
| E-f only commits that broke at most 5 claims | 0.30 (123/413, 174 repos) | 0.43 (479/1112, 368 repos) | 0.52 (682/1304, 448 repos) | 0.68 (1018/1489, 495 repos) | 0.81 (1644/2029, 583 repos) | -13.4 (-14.8 to -12.1) | -11.6 (-13.9 to -9.3) |
| E-g only commits that broke at most 20 claims | 0.35 (223/636, 183 repos) | 0.49 (889/1813, 392 repos) | 0.51 (1108/2162, 477 repos) | 0.69 (1570/2280, 517 repos) | 0.83 (2788/3342, 617 repos) | -12.8 (-14.4 to -11.1) | -11.9 (-14.4 to -9.3) |
| E-h one fixed set of claims: written before 1 Oct 2025 | 0.21 (37/178, 81 repos) | 0.46 (69/149, 71 repos) | 0.52 (108/209, 45 repos) | 0.64 (38/59, 33 repos) | 0.74 (62/84, 32 repos) | -12.8 (-19.6 to -6.0) | -1.5 (-15.3 to 12.2) |
| E-i only repositories with breaking changes in at least 3 quarters | 0.40 (148/367, 75 repos) | 0.50 (627/1251, 160 repos) | 0.54 (804/1497, 211 repos) | 0.72 (1404/1958, 205 repos) | 0.89 (2123/2375, 201 repos) | -13.5 (-17.4 to -9.7) | -11.7 (-17.0 to -6.5) |

**command**

| check | 2025Q4 | 2026Q1 | 2026Q2 | 2026Q3 | 2026Q4 | slope all | slope inside |
|---|---|---|---|---|---|---|---|
| as planned (reference) | 0.58 (125/215, 64 repos) | 0.56 (146/261, 101 repos) | 0.63 (227/358, 124 repos) | 0.79 (272/343, 120 repos) | 0.89 (362/405, 143 repos) | -9.0 (-12.7 to -5.4) | -4.2 (-11.1 to 2.8) |
| E-a only repositories with a note before 1 Oct 2025 and commits in all five quarters | 0.64 (89/138, 37 repos) | 0.31 (22/70, 31 repos) | 0.52 (49/95, 40 repos) | 0.74 (53/72, 29 repos) | 0.90 (96/107, 43 repos) | -6.8 (-12.5 to -1.1) | 1.5 (-3.4 to 6.3) |
| E-b the same with a note before 1 Jan 2026 | 0.65 (115/178, 48 repos) | 0.55 (69/125, 47 repos) | 0.53 (59/112, 53 repos) | 0.71 (95/134, 44 repos) | 0.90 (143/159, 55 repos) | -5.7 (-10.7 to -0.6) | -0.4 (-6.4 to 5.7) |
| E-c without the 10 repositories with most breaking changes | 0.54 (101/186, 62 repos) | 0.63 (139/222, 97 repos) | 0.60 (147/243, 116 repos) | 0.76 (188/247, 114 repos) | 0.89 (326/366, 140 repos) | -8.6 (-11.9 to -5.3) | -7.6 (-13.9 to -1.2) |
| E-d without the 10 repositories with most stale events | 0.57 (100/176, 62 repos) | 0.64 (139/218, 96 repos) | 0.73 (200/275, 117 repos) | 0.83 (267/321, 117 repos) | 0.92 (353/382, 141 repos) | -9.0 (-12.0 to -6.0) | -9.2 (-15.3 to -3.1) |
| E-e only commits that broke one claim | 0.54 (22/41, 34 repos) | 0.56 (28/50, 44 repos) | 0.60 (39/65, 53 repos) | 0.76 (44/58, 51 repos) | 0.89 (54/61, 55 repos) | -9.9 (-13.9 to -5.9) | -5.8 (-13.3 to 1.8) |
| E-f only commits that broke at most 5 claims | 0.49 (45/92, 50 repos) | 0.52 (68/132, 83 repos) | 0.63 (109/172, 99 repos) | 0.71 (120/170, 99 repos) | 0.86 (152/177, 103 repos) | -9.8 (-12.9 to -6.7) | -5.6 (-10.9 to -0.2) |
| E-g only commits that broke at most 20 claims | 0.55 (109/199, 64 repos) | 0.62 (143/229, 98 repos) | 0.55 (156/286, 120 repos) | 0.76 (205/270, 117 repos) | 0.87 (275/317, 135 repos) | -8.2 (-11.7 to -4.7) | -5.5 (-10.7 to -0.4) |
| E-h one fixed set of claims: written before 1 Oct 2025 | 0.52 (45/86, 35 repos) | 0.62 (18/29, 18 repos) | 0.46 (18/39, 17 repos) | 0.86 (31/36, 15 repos) | 0.73 (11/15, 10 repos) | -2.9 (-15.2 to 9.4) | -15.0 (-36.6 to 6.5) |
| E-i only repositories with breaking changes in at least 3 quarters | 0.52 (50/96, 25 repos) | 0.62 (60/97, 42 repos) | 0.58 (88/153, 54 repos) | 0.81 (180/223, 58 repos) | 0.96 (181/188, 52 repos) | -11.3 (-17.0 to -5.6) | -3.0 (-9.7 to 3.7) |

**version**

| check | 2025Q4 | 2026Q1 | 2026Q2 | 2026Q3 | 2026Q4 | slope all | slope inside |
|---|---|---|---|---|---|---|---|
| as planned (reference) | 0.24 (26/110, 77 repos) | 0.20 (31/154, 105 repos) | 0.27 (52/194, 138 repos) | 0.44 (97/218, 141 repos) | 0.69 (178/257, 165 repos) | -13.2 (-16.1 to -10.2) | -13.1 (-17.0 to -9.1) |
| E-a only repositories with a note before 1 Oct 2025 and commits in all five quarters | 0.23 (13/57, 41 repos) | 0.29 (12/42, 31 repos) | 0.31 (20/64, 41 repos) | 0.33 (19/58, 31 repos) | 0.72 (64/89, 49 repos) | -10.9 (-15.2 to -6.6) | -14.0 (-19.0 to -8.9) |
| E-b the same with a note before 1 Jan 2026 | 0.22 (21/97, 68 repos) | 0.23 (19/82, 57 repos) | 0.28 (29/105, 72 repos) | 0.44 (37/84, 52 repos) | 0.76 (85/112, 67 repos) | -13.3 (-17.1 to -9.5) | -15.2 (-19.8 to -10.7) |
| E-c without the 10 repositories with most breaking changes | 0.25 (25/101, 73 repos) | 0.21 (30/142, 101 repos) | 0.24 (41/172, 131 repos) | 0.48 (89/187, 135 repos) | 0.72 (157/219, 157 repos) | -13.6 (-16.6 to -10.5) | -12.4 (-17.0 to -7.7) |
| E-d without the 10 repositories with most stale events | 0.25 (26/104, 74 repos) | 0.23 (31/137, 102 repos) | 0.30 (52/175, 132 repos) | 0.51 (93/183, 135 repos) | 0.72 (173/239, 160 repos) | -13.6 (-16.6 to -10.7) | -13.8 (-18.0 to -9.6) |
| E-e only commits that broke one claim | 0.19 (13/69, 61 repos) | 0.19 (19/98, 88 repos) | 0.26 (31/120, 105 repos) | 0.41 (51/123, 112 repos) | 0.71 (120/170, 138 repos) | -14.1 (-17.1 to -11.1) | -10.9 (-16.4 to -5.3) |
| E-f only commits that broke at most 5 claims | 0.24 (25/106, 74 repos) | 0.20 (27/135, 100 repos) | 0.26 (47/181, 133 repos) | 0.48 (88/183, 137 repos) | 0.68 (159/233, 158 repos) | -13.2 (-16.3 to -10.2) | -12.6 (-17.2 to -8.0) |
| E-g only commits that broke at most 20 claims | 0.24 (26/110, 77 repos) | 0.20 (31/154, 105 repos) | 0.25 (48/190, 136 repos) | 0.43 (91/212, 140 repos) | 0.69 (172/249, 163 repos) | -13.0 (-16.1 to -10.0) | -12.7 (-16.7 to -8.7) |
| E-h one fixed set of claims: written before 1 Oct 2025 | 0.27 (13/48, 37 repos) | 0.29 (8/28, 24 repos) | 0.41 (7/17, 14 repos) | 0.36 (5/14, 10 repos) | 0.50 (7/14, 14 repos) | -7.0 (-16.5 to 2.5) | -29.9 (-54.8 to -5.0) |
| E-i only repositories with breaking changes in at least 3 quarters | 0.16 (8/50, 32 repos) | 0.26 (21/82, 50 repos) | 0.24 (15/63, 42 repos) | 0.42 (47/113, 53 repos) | 0.70 (79/113, 56 repos) | -13.5 (-17.9 to -9.0) | -13.9 (-18.7 to -9.2) |

**E-j** balanced panel (note before 1 Jan 2026), one vote per repository and quarter:

| kind | 2025Q4 | 2026Q1 | 2026Q2 | 2026Q3 | 2026Q4 |
|---|---|---|---|---|---|
| path | 0.30 (145 repos) | 0.39 (194 repos) | 0.54 (196 repos) | 0.63 (205 repos) | 0.83 (229 repos) |
| command | 0.52 (48 repos) | 0.57 (47 repos) | 0.64 (53 repos) | 0.75 (44 repos) | 0.84 (55 repos) |
| version | 0.22 (68 repos) | 0.23 (57 repos) | 0.24 (72 repos) | 0.51 (52 repos) | 0.74 (67 repos) |

What they show:

- Paths: the rise is in every variant when all breaking changes are taken: big commits, the busiest repositories and the weighting do not make it. It is weaker inside a fixed panel of older repositories (E-a), and for one fixed set of old claims the slope inside repositories is near zero with a wide interval (E-h): there, the data do not show that the same claims' projects changed their behaviour; part of the rise may come from which repositories and which newer claims enter later quarters. E-h is also small, and claim age and calendar time are nearly inseparable in it.
- Commands: over all breaking changes the slope is negative in most variants; inside repositories it is not robust (interval contains zero in the reference, and the sign changes in E-a). The rise for commands should not be stated as a change inside projects.
- Versions: the slope is negative in most variants including inside repositories, but the step is concentrated in the last two quarters.

## Choices the plan or the dictionary left open, and what the other choice gives

| choice | chosen | other |
|---|---|---|
| 1 Comparison of kinds: one model with three kinds (chosen) or one model per pair | versions/paths 5.478 (4.445 to 6.752); H3a 0.989 (0.727 to 1.345); H3b 0.640 (0.508 to 0.806) | versions/paths 5.497 (4.456 to 6.780); H3a 0.992 (0.728 to 1.353); H3b 0.648 (0.514 to 0.817) |
| 2 Inside repositories (check a of 8.3) | main models | h2d 1.153 (0.834 to 1.593); kinds_version 6.403 (5.078 to 8.073); h3a 1.414 (0.889 to 2.248); h3b 0.623 (0.368 to 1.055); early 2.634 (1.864 to 3.723) |
| 3 Only claims matched exactly when written (check c) | main models | h2d 1.227 (0.895 to 1.683); kinds_version 5.426 (4.310 to 6.832); h3a 1.065 (0.767 to 1.479); h3b 0.593 (0.468 to 0.750); early 3.375 (2.317 to 4.914) |
| 4 Cap of 50 claims per repository, kind and group (S1) | main models | h2d 1.332 (1.051 to 1.688); kinds_version 6.981 (5.912 to 8.242); h3a 1.369 (1.024 to 1.831); h3b 0.826 (0.674 to 1.014); early 3.004 (2.418 to 3.732) |
| 5 Structural trigger also re-checks after an edit of the note's file (chosen, as the dictionary's 'combined') | H4 0.0077 (0.0036 to 0.0134); by repo -0.0542 (-0.0597 to -0.0488) | without note edits: -0.0109 (-0.0149 to -0.0077); by repo -0.1045 (-0.1092 to -0.0998) |
| 6 'Structural touch flag' counts structural changes only (chosen) or any change | FA minus age30 -0.414 (-0.453 to -0.369); minus age90 -0.123 (-0.168 to -0.083) | any change: 0.061 (0.015 to 0.105); 0.351 (0.299 to 0.398); by repo 0.015 (0.004 to 0.026); 0.233 (0.221 to 0.244) |
| 7 Slope interval: clustered normal (dictionary) | see C | cluster bootstrap: path|all -14.79 to -10.16; path|inside -16.17 to -7.55; command|all -12.81 to -5.53; command|inside -12.99 to 0.98 |
| 8 Slope with claim-age bands (dictionary) | see C | without: path|all -12.23; path|inside -11.84; command|all -9.14; command|inside -4.73 |
| 9 N2: the quarter of each breaking commit is dealt out again, claim age kept (chosen) | see C | recomputing age with the new date was not run |
| 10 Factor on intervals of rates and recalls by claim/use only; none for false alarms, by-repository numbers or slopes | as tables | factor 1 for all: the 'uncorrected' fields in RESULTS.json |
| 11 H3a/H3b: a stale claim leaving one note while another says it is censored | dictionary | no other choice run |

Further choices without a second run: living notes' fingerprints are taken from `head.files`, ended notes' from `ended_files`, comparison documents' from `history.files`; 'repositories analysed' means a note left after the file rules, a history without error or timeout, and at least one row (repositories with no rows are out); the first-30-days model takes claims whose `observed_days` is at least 180; the cap and the coin splits use seed 20261225; N4 takes the split per (repository, top folder) as defined; per-commit share means the mean over breaking commits of the share of that commit's claims that were corrected.

### Without the copy rule (bracket for limit 1)

| number | with copy rule (main) | without |
|---|---|---|
| repositories analysed | 3786 | 3916 |
| instruction path claims | 199542 | 203355 |
| instruction path events | 4623 | 4676 |
| instruction command claims | 31005 | 31763 |
| instruction command events | 494 | 498 |
| instruction version claims | 4174 | 4292 |
| instruction version events | 586 | 602 |
| comparison path claims | 39534 | 40412 |
| comparison path events | 946 | 959 |
| comparison command claims | 8186 | 8387 |
| comparison command events | 161 | 166 |
| comparison version claims | 1583 | 1642 |
| comparison version events | 107 | 113 |
| H2d | 1.210 (0.911 to 1.606) | 1.214 (0.922 to 1.598) |
| H3a | 0.989 (0.727 to 1.345) | 0.987 (0.730 to 1.334) |
| H3b | 0.640 (0.508 to 0.806) | 0.646 (0.517 to 0.808) |
| versions/paths | 5.478 (4.445 to 6.752) | 5.527 (4.512 to 6.772) |
| first 30 days | 3.470 (2.550 to 4.720) | 3.446 (2.549 to 4.658) |
| path|h4_combined_struct | 0.0077 (0.0036 to 0.0134) | 0.0073 (0.0034 to 0.0128) |
| path|h4_combined_struct|by_repo | -0.0542 (-0.0597 to -0.0488) | -0.0565 (-0.0618 to -0.0511) |
| path|ttl30|recall | 0.7582 (0.6989 to 0.7995) | 0.7634 (0.7037 to 0.8065) |
| path|ttl30|recall|by_repo | 0.5540 (0.5292 to 0.5787) | 0.5586 (0.5342 to 0.5829) |
| path|fa_touched_struct_minus_age30 | -0.4136 (-0.4525 to -0.3693) | -0.4150 (-0.4530 to -0.3724) |
| path|fa_touched_struct_minus_age90 | -0.1232 (-0.1683 to -0.0827) | -0.1221 (-0.1668 to -0.0823) |
| path|repaired | 0.6818 (0.6287 to 0.7300) | 0.6803 (0.6274 to 0.7280) |
| slope path all | -12.53 (-14.89 to -10.18) | -12.52 (-14.83 to -10.20) |
| slope path inside | -11.76 (-16.35 to -7.18) | -11.73 (-16.25 to -7.20) |
| slope command all | -9.03 (-12.70 to -5.37) | -8.93 (-12.59 to -5.27) |
| slope command inside | -4.15 (-11.11 to 2.80) | -4.18 (-11.16 to 2.79) |
| rate 2026 path | 0.571 (0.468 to 0.691) | 0.564 (0.464 to 0.680) |
| rate 2026 command | 0.248 (0.181 to 0.325) | 0.241 (0.177 to 0.314) |
| rate 2026 version | 2.801 (2.401 to 3.221) | 2.794 (2.397 to 3.213) |

## Where a result depends on one repository

Numbers that leave their own interval when one repository is left out: none among shares, rates, recalls, checks and uses.

- h2d: without one repository 1.133 to 1.261 (strongest OpenAgentsInc/openagents); without the five strongest 1.070 (0.871 to 1.315).
- kinds_command: without one repository 0.567 to 0.609 (strongest POWERFULMOVES/PMOVES.AI); without the five strongest 0.533 (0.433 to 0.657).
- kinds_version: without one repository 5.386 to 5.696 (strongest fjacquet/finwiz); without the five strongest 6.141 (5.195 to 7.259).
- h3a: without one repository 0.949 to 1.065 (strongest POWERFULMOVES/PMOVES.AI); without the five strongest 1.082 (0.856 to 1.367).
- h3b: without one repository 0.629 to 0.686 (strongest OpenAgentsInc/openagents); without the five strongest 0.718 (0.598 to 0.862).
- early: without one repository 3.200 to 3.638 (strongest fjacquet/finwiz); without the five strongest 3.060 (2.471 to 3.789).
- slope path|all: without one repository -13.14 (OpenAgentsInc/openagents) to -12.21 (fjacquet/finwiz); highest upper interval end -9.90.
- slope path|inside: without one repository -13.91 (OpenAgentsInc/openagents) to -11.17 (buzzer-re/Rikugan); highest upper interval end -6.74.
- slope command|all: without one repository -9.99 (OpenAgentsInc/openagents) to -8.48 (lacymorrow/paperclip-hub); highest upper interval end -4.98.
- slope command|inside: without one repository -8.21 (OpenAgentsInc/openagents) to -3.10 (SocketDev/socket-registry); highest upper interval end 3.40.

Large shares of the stale uses sit in few repositories. Effective number of repositories behind the path numbers by use: recall 46, stale uses per 1,000 40.

## How firm the confirmatory answers are (read with section B)

- H2d: undecided in the main model and inside repositories; with the cap of 50 claims per repository (S1) its interval lies above 1. The main analysis decides.
- H3a: 'alike' by the plan's rule, but it is the least firm of the four. Its interval leaves the band 0.67 to 1.50 inside repositories and under the cap of 50 (where it also excludes 1). The two samples alone lie on opposite sides of 1; their difference is not significant at 5%, so the rule's contradiction test is not met. 'Alike' should not be read as robust.
- H3b: supported; the direction holds in every variant run, but inside repositories and under the cap of 50 its interval includes 1.
- H4: supported; by use it rests on the pooled sample (in the fresh sample alone the interval contains the margin). It counts the re-check after edits of the note; leaving that out only lowers the difference.
