"""REPORT.md from RESULTS.json"""
import json
R = json.load(open("RESULTS.json"))
M, H, F, V = R["metrics"], R["hazards"], R["factors"], R.get("variant_without_copy_rule")
K = ["path", "command", "version"]
S = ["pooled", "cohort", "fresh"]
out = []
w = out.append


def n(x, d=3):
    return "-" if x is None else f"{x:.{d}f}"


def iv(e, key="est", d=3, scale=1.0):
    if e is None or e.get(key) is None:
        return "-"
    return f"{e[key]*scale:.{d}f} ({e['lo']*scale:.{d}f} to {e['hi']*scale:.{d}f})"


def table(head, rows):
    w("| " + " | ".join(head) + " |")
    w("|" + "---|" * len(head))
    for r in rows:
        w("| " + " | ".join(str(x) for x in r) + " |")
    w("")


B, C = R["B_confirmatory"], R["C_findings"]
w("# Second analysis of the held-out records")
w("")
w("Computed from the packet alone (PROTOCOL.md, DATA-DICTIONARY.md, records). No result of the study was seen. "
  "Intervals are 95%. 'Pooled' is both held-out samples. All programs are in `src/`, all numbers in `RESULTS.json`.")
w("")
w("## Limits that apply to everything")
w("")
w("1. The copy rule (dictionary 5.1) also searches the calibration slice and the pilot sample. Neither is in the packet, so copies were searched among the 4,000 held-out records only. Counts will therefore differ from a full computation. Section 'Without the copy rule' brackets the effect.")
w("2. The label files are not in the packet. The label-error step of the verdict rule (E1) is an approximation: not-real shares of 15/75 for instruction-file paths (from 'the 60 of 75' in section 6), 7/97 for README/CONTRIBUTING paths, and an ASSUMED 11/75 for commands and versions; the split of undone events into dropped / still true / corrected is unknown and was run four ways (equal thirds and each alone).")
w("3. E2 to E5, the corrected share of false claims (RQ1), and controls P1 were not computed (not asked, or need labels or other data).")
w("")
fu = R["funnel"]
w("## A. Sample")
w("")
table(["", "cohort", "fresh"], [[k, fu["cohort"][k], fu["fresh"][k]] for k in
      ("records", "error", "no_note_left", "history_error", "timeout", "no_rows", "analysed_history", "files_mirror", "files_copy", "repos_with_a_copy")])
for s in S:
    a = R["A_sample"][s]
    w(f"### {s}: {a['repositories']} repositories analysed")
    w("")
    keys = ["claims", "repos_with_claims", "events", "repos_with_events", "claim_months", "corrected_at_once",
            "note_ended_in_breaking_commit", "removed_while_true_competing", "repaired", "uses", "stale_uses"]
    cols = [f"{g}|{k}" for g in ("instruction", "comparison") for k in K]
    table(["count"] + [c.replace("|", " ") for c in cols], [[key] + [f"{a[c][key]:,.0f}" for c in cols] for key in keys])
w(f"Control N1 (claims that cannot break, approximate definition): {R['control_N1']['gone_stale']} of {R['control_N1']['claims']} went stale. "
  f"Control P2: check at every use caught {R['control_P2']['check_use_caught']:,.0f} of {R['control_P2']['stale']:,.0f} stale uses; never-flag caught {R['control_P2']['never_caught']:.0f}.")
w("")
w("## Correction factors (section 8.7, my own computation, 20,000 splits)")
w("")
table(["set", "hazard factor (max of N3, N4)", "N3 share p<0.05", "N4 share p<0.05"] ,
      [[s, n(F[s]["hazard"]), n(F[s]["N3"]["share_significant"]), n(F[s]["N4"]["share_significant"])] for s in S])
table(["N5 factor"] + S, [[k] + [n(F[s]["N5"][k]["factor"]) for s in S] for k in F["pooled"]["N5"]])
w("N3 and N4 geometric mean hazard ratios lie within 0.95 to 1.05 in every set.")
w("")
w("## B. Confirmatory tests")
w("")


def pfmt(p):
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


rows = []
for name, k in (("H2d docs against instruction files, path", "H2d"), ("H3a repair, command against path", "H3a"),
                ("H3b repair, version against path", "H3b")):
    b = B[k]; e = b["estimate"]
    rows.append([name, iv(e, "hr"), pfmt(e["p"]), n(b["holm_level"], 4), b["final"] + (" (small)" if b["small"] else "")])
b = B["H4"]
rows.append(["H4 difference in checks per use, by use", iv(b["by_use"], "est", 4), pfmt(b["by_use"]["p"]), n(b["holm_level"], 4), b["final"]])
rows.append(["H4 the same, by repository", iv(b["by_repository"], "est", 4), pfmt(b["by_repository"]["p"]), "", ""])
table(["test", "estimate (corrected interval)", "p (corrected)", "Holm level", "verdict"], rows)
w(f"H4's p-value in Holm is the larger of the two: {pfmt(B['H4']['p'])}.")
w("")
w("Uncorrected, and each sample alone:")
w("")
rows = []
for k, kk in (("H2d", "h2d"), ("H3a", "h3a"), ("H3b", "h3b")):
    rows.append([k] + [iv(H["pooled"][kk]["uncorrected"], "hr") + ", p " + pfmt(H["pooled"][kk]["uncorrected"]["p"])] +
                [iv(H[s][kk], "hr") for s in ("cohort", "fresh")] + [n(B[k]["samples"]["p_difference"])])
for m, lab in (("path|h4_combined_struct", "H4 by use"), ("path|h4_combined_struct|by_repo", "H4 by repository")):
    u = M["pooled"][m].get("uncorrected") or [M["pooled"][m]["lo"], M["pooled"][m]["hi"]]
    rows.append([lab, f"{M['pooled'][m]['est']:.4f} ({u[0]:.4f} to {u[1]:.4f})", iv(M["cohort"][m], "est", 4), iv(M["fresh"][m], "est", 4), n(B["H4"]["samples"][m]["p_difference"])])
table(["test", "pooled, no factor", "cohort", "fresh", "p of cohort-fresh difference"], rows)
w(f"In the fresh sample alone H4 by use has p = {pfmt(M['fresh']['path|h4_combined_struct']['p'])} against the margin (its interval contains 0.02). Both samples lie below the margin, so the rule's contradiction test is not met.")
w("")
w("Events (total; reference group, compared group(s)):")
w("")
for k in ("h2d", "h3a", "h3b", "kinds_version", "early"):
    w(f"- {k}: {H['pooled'][k]['events']}; {H['pooled'][k]['events_by_group']}")
w("")
w("The verdict steps:")
w("")
rows = []
for k in ("H2d", "H3a", "H3b"):
    b = B[k]
    rows.append([k, b["before_checks"], f"{n(b['without_one_range'][0])} to {n(b['without_one_range'][1])} (strongest: {b['most_influential']})",
                 b["repositories_that_change_answer"], b["answer_without_five"], ", ".join(f"{m}: {v}" for m, v in b["label_error_answers"].items())])
table(["test", "answer before checks", "HR without one repository", "repositories that change the answer", "answer without five strongest", "approx. E1"], rows)
w("H4: no single repository among the ten most influential (both weightings) lifts the difference to the margin or loses significance "
  f"({B['H4']['without_one_failures']} failures); approximate E1 holds in all four variants: {all(B['H4']['label_error_holds'].values())}.")
w("")
w("Label-error estimates (approximation, Rubin's rule, 20 repetitions each):")
w("")
E1 = R["label_error_E1_approx"]
table(["quantity"] + list(E1), [[k] + [iv(E1[m][k], "hr" if "hr" in E1[m][k] else "est", 4) for m in E1] for k in E1["thirds"]])
w("## C. The seven findings")
w("")
rows = []
for k, lab in (("versions_vs_paths_HR", "1. versions against paths, hazard ratio"), ("first_30_days_HR", "2. days 0-30 against 31-180, paths")):
    e = C[k]["estimate"]
    rows.append([lab, iv(e, "hr") + f", p {pfmt(e['p'])}", "uncorrected " + iv(e["uncorrected"], "hr") if "uncorrected" in e else "", C[k]["final"]])
for kn, num in (("path", "3"), ("command", "4")):
    c = C[f"slope_left_stale_{kn}"]
    rows.append([f"{num}. slope of share left stale, {kn}, points per quarter", "all: " + iv(c["all"], "est", 2) + "; inside repositories: " + iv(c["inside"], "est", 2),
                 f"shuffled 95% range {n(c['shuffled']['q025'],2)} to {n(c['shuffled']['q975'],2)} (mean {n(c['shuffled']['mean'],2)})", c["final"]])
for k, lab in (("ttl30_recall_paths", "5. recall of 30-day time-to-live, paths"), ("touch_minus_age30_false_alarms", "6. false alarms: structural touch minus age 30 d, paths"),
               ("touch_minus_age90_false_alarms", "7. false alarms: structural touch minus age 90 d, paths")):
    c = C[k]
    rows.append([lab, "by use: " + iv(c["by_use"]) + "; by repository: " + iv(c["by_repository"]), "", c["final"]])
table(["finding", "estimate", "beside it", "verdict"], rows)
w("The command slope is negative over all breaking changes and its interval contains zero inside repositories: that, under the plan's rule, is 'not replicated' for commands.")
w("")
w("Each sample alone:")
w("")
rows = []
for k, kk in (("versions/paths", "kinds_version"), ("first 30 days", "early")):
    rows.append([k] + [iv(H[s][kk], "hr") for s in ("cohort", "fresh")])
for kn in ("path", "command"):
    for x in ("all", "inside"):
        rows.append([f"slope {kn} {x}"] + [iv(R["slopes"][f"{s}|{kn}"][x], "est", 2) for s in ("cohort", "fresh")])
for m in ("path|ttl30|recall", "path|fa_touched_struct_minus_age30", "path|fa_touched_struct_minus_age90"):
    for suf in ("", "|by_repo"):
        rows.append([m + suf] + [iv(M[s][m + suf]) for s in ("cohort", "fresh")])
table(["quantity", "cohort", "fresh"], rows)
w("The separate rates behind findings 6 and 7 (paths, pooled):")
w("")
table(["policy", "false-alarm rate by use", "by repository", "recall by use", "by repository"],
      [[p] + [iv(M["pooled"][f"path|{p}|{m}{s}"]) for m in ("false_alarm", "recall") for s in ("", "|by_repo")]
       for p in ("touched_struct", "age30", "age90")])
w("## D. Sizes (instruction files)")
w("")
w("### Gone stale per 100 claim-months, 2026 (mean of four quarters)")
w("")
rows = []
for s in S:
    for kn in K:
        for wn in ("by_claim", "by_repo"):
            e = R["D_rates_2026"][f"{s}|{kn}|{wn}"]
            rows.append([s, kn, wn, iv(e), ", ".join(n(v) for v in e["quarters"].values())])
table(["set", "kind", "weighting", "rate", "Q1, Q2, Q3, Q4"], rows)
w("### Share gone stale after 365 days (pooled)")
w("")
rows = []
for kn in K:
    e = R["curves"][f"pooled|{kn}|decay|365"]
    rows.append([kn, f"{n(e['cum_incidence'],4)} ({n(e['cif_lo'],4)} to {n(e['cif_hi'],4)})", n(e["by_repo_cum_incidence"], 4),
                 f"{n(e['one_minus_km'],4)} ({n(e['km_lo'],4)} to {n(e['km_hi'],4)})", n(e["by_repo_one_minus_km"], 4), f"{e['at_risk']:.0f}"])
table(["kind", "cumulative incidence (removal competes) - main", "by repository", "1 - Kaplan-Meier (removal censored) - other choice", "by repository", "at risk"], rows)
w("Each sample and the horizons 30, 90, 180 days are in RESULTS.json (`curves`).")
w("")
w("### Breaking changes corrected in the same commit, per quarter")
w("")
for kn in K:
    rows = []
    for q in ("2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4"):
        a, b_, c = (M["pooled"][f"{kn}|{x}"] for x in (f"corrected_share|{q}", f"corrected_share|{q}|by_repo", f"corrected_share_by_commit|{q}"))
        rows.append([q, f"{a['num']:.0f} / {a['den']:.0f}", iv(a), iv(c) + f" [{c['den']:.0f} commits]", iv(b_) + f" [{b_['den']:.0f} repos]"])
    w(f"**{kn}** (pooled)")
    w("")
    table(["quarter", "corrected / breaking", "per claim", "one vote per commit", "one vote per repository"], rows)
    rows = []
    for q in ("2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4"):
        rows.append([q] + [f"{M[s][f'{kn}|corrected_share|{q}']['num']:.0f}/{M[s][f'{kn}|corrected_share|{q}']['den']:.0f} = " + iv(M[s][f'{kn}|corrected_share|{q}']) for s in ("cohort", "fresh")])
    table(["quarter", "cohort", "fresh"], rows)
w("### Share of stale claims later repaired")
w("")
rows = []
for s in S:
    for kn in K:
        g = lambda x: iv(M[s][f"{kn}|{x}"])
        rows.append([s, kn, f"{M[s][f'{kn}|repaired']['num']:.0f}/{M[s][f'{kn}|repaired']['den']:.0f}", g("repaired"), g("repaired|by_repo"), g("repaired_without_note_end"),
                     g("repaired_within_1_simple"), g("repaired_within_30_simple"), g("repaired_within_180_simple")])
table(["set", "kind", "count", "share", "by repository", "without note-ended", "within 1 d", "within 30 d", "within 180 d"], rows)
w("The 'within d days' columns are the plain share of all stale claims. The other choice, cumulative incidence with unrepaired claims censored (pooled): " +
  "; ".join(f"{kn}: " + ", ".join(f"{d} d {n(R['curves'][f'pooled|{kn}|repair|{d}']['cum_incidence'])} ({n(R['curves'][f'pooled|{kn}|repair|{d}']['cif_lo'])} to {n(R['curves'][f'pooled|{kn}|repair|{d}']['cif_hi'])})" for d in (1, 30, 180)) for kn in K) + ".")
w("")
w("### Stale uses per 1,000 uses")
w("")
table(["set", "kind", "by use", "by repository"], [[s, kn, iv(M[s][f"{kn}|stale_per_1000_uses"], d=2), iv(M[s][f"{kn}|stale_per_1000_uses|by_repo"], d=2)] for s in S for kn in K])
w("### All policies (pooled; beyond what was asked)")
w("")
pols = [k.split("|")[1] for k in M["pooled"] if k.startswith("path|") and k.endswith("|recall") ]
for kn in K:
    w(f"**{kn}**")
    w("")
    rows = []
    for p in pols:
        rows.append([p] + [iv(M["pooled"][f"{kn}|{p}|{m}{s}"]) for m in ("recall", "false_alarm", "checks_per_use", "uncaught_per_1000") for s in ("", "|by_repo")])
    table(["policy", "recall", "recall by repo", "false alarms", "FA by repo", "checks/use", "checks by repo", "uncaught/1000", "uncaught by repo"], rows)

# ------------------------------------------------------------------ E
w("## E. Own checks on the rise of the share corrected in the same commit")
w("")
w("Each row: share corrected per quarter (count), then the slope of the share LEFT STALE (negative = more is corrected), over all breaking changes and inside repositories.")
w("")
E = R["E_checks"]
labels = {"main": "as planned (reference)", "balanced_note_before_2025Q4": "E-a only repositories with a note before 1 Oct 2025 and commits in all five quarters",
          "balanced_note_before_2026Q1": "E-b the same with a note before 1 Jan 2026", "without_10_most_breaking": "E-c without the 10 repositories with most breaking changes",
          "without_10_most_events": "E-d without the 10 repositories with most stale events", "only_commits_breaking_at_most_1": "E-e only commits that broke one claim",
          "only_commits_breaking_at_most_5": "E-f only commits that broke at most 5 claims", "only_commits_breaking_at_most_20": "E-g only commits that broke at most 20 claims",
          "claims_written_before_2025Q4_only": "E-h one fixed set of claims: written before 1 Oct 2025", "repos_with_breaks_in_3_or_more_quarters": "E-i only repositories with breaking changes in at least 3 quarters"}
for kn in K:
    w(f"**{kn}**")
    w("")
    rows = []
    for lab, text in labels.items():
        o = E[lab][kn]
        row = [text]
        for q in ("2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4"):
            x = o[q]
            row.append("-" if x["share"] is None else f"{x['share']:.2f} ({x['corrected']}/{x['breaking']}, {x['repos']} repos)")
        sl = o["slope_left_stale"]
        row += [iv(sl["all"], "est", 1) if "est" in sl["all"] else "too few", iv(sl["inside"], "est", 1) if "est" in sl["inside"] else "too few"]
        rows.append(row)
    table(["check", "2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4", "slope all", "slope inside"], rows)
w("**E-j** balanced panel (note before 1 Jan 2026), one vote per repository and quarter:")
w("")
p = E["balanced_2026Q1_one_vote_per_repository"]
table(["kind", "2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4"], [[kn] + [f"{v['mean_share']:.2f} ({v['repos']} repos)" for v in p[kn].values()] for kn in K])
w("What they show:")
w("")
w("- Paths: the rise is in every variant when all breaking changes are taken: big commits, the busiest repositories and the weighting do not make it. It is weaker inside a fixed panel of older repositories (E-a), and for one fixed set of old claims the slope inside repositories is near zero with a wide interval (E-h): there, the data do not show that the same claims' projects changed their behaviour; part of the rise may come from which repositories and which newer claims enter later quarters. E-h is also small, and claim age and calendar time are nearly inseparable in it.")
w("- Commands: over all breaking changes the slope is negative in most variants; inside repositories it is not robust (interval contains zero in the reference, and the sign changes in E-a). The rise for commands should not be stated as a change inside projects.")
w("- Versions: the slope is negative in most variants including inside repositories, but the step is concentrated in the last two quarters.")
w("")

# ------------------------------------------------------------------ choices
w("## Choices the plan or the dictionary left open, and what the other choice gives")
w("")
ex = R["extra_choices"]
A = R["hazard_alternatives"]


def a(k):
    return iv(A[k], "hr")


rows = [
    ["1 Comparison of kinds: one model with three kinds (chosen) or one model per pair", "versions/paths " + iv(H["pooled"]["kinds_version"], "hr") + "; H3a " + iv(H["pooled"]["h3a"], "hr") + "; H3b " + iv(H["pooled"]["h3b"], "hr"),
     "versions/paths " + a("pairwise|kinds_version") + "; H3a " + a("pairwise|h3a") + "; H3b " + a("pairwise|h3b")],
    ["2 Inside repositories (check a of 8.3)", "main models", "; ".join(f"{k} {a('inside_repositories|' + k)}" for k in ("h2d", "kinds_version", "h3a", "h3b", "early"))],
    ["3 Only claims matched exactly when written (check c)", "main models", "; ".join(f"{k} {a('exact_only|' + k)}" for k in ("h2d", "kinds_version", "h3a", "h3b", "early"))],
    ["4 Cap of 50 claims per repository, kind and group (S1)", "main models", "; ".join(f"{k} {a('cap50|' + k)}" for k in ("h2d", "kinds_version", "h3a", "h3b", "early"))],
    ["5 Structural trigger also re-checks after an edit of the note's file (chosen, as the dictionary's 'combined')", "H4 " + iv(M["pooled"]["path|h4_combined_struct"], d=4) + "; by repo " + iv(M["pooled"]["path|h4_combined_struct|by_repo"], d=4),
     "without note edits: " + iv(M["pooled"]["path|h4_combined_struct_no_note"], d=4) + "; by repo " + iv(M["pooled"]["path|h4_combined_struct_no_note|by_repo"], d=4)],
    ["6 'Structural touch flag' counts structural changes only (chosen) or any change", "FA minus age30 " + iv(M["pooled"]["path|fa_touched_struct_minus_age30"]) + "; minus age90 " + iv(M["pooled"]["path|fa_touched_struct_minus_age90"]),
     "any change: " + iv(M["pooled"]["path|fa_touched_any_minus_age30"]) + "; " + iv(M["pooled"]["path|fa_touched_any_minus_age90"]) + "; by repo " + iv(M["pooled"]["path|fa_touched_any_minus_age30|by_repo"]) + "; " + iv(M["pooled"]["path|fa_touched_any_minus_age90|by_repo"])],
    ["7 Slope interval: clustered normal (dictionary)", "see C", "cluster bootstrap: " + "; ".join(f"{k.split('|',1)[1]} {v[0]:.2f} to {v[1]:.2f}" for k, v in ex.items() if k.startswith("bootstrap"))],
    ["8 Slope with claim-age bands (dictionary)", "see C", "without: " + "; ".join(f"{k.split('|',1)[1]} {v:.2f}" for k, v in ex.items() if k.startswith("slope_without"))],
    ["9 N2: the quarter of each breaking commit is dealt out again, claim age kept (chosen)", "see C", "recomputing age with the new date was not run"],
    ["10 Factor on intervals of rates and recalls by claim/use only; none for false alarms, by-repository numbers or slopes", "as tables", "factor 1 for all: the 'uncorrected' fields in RESULTS.json"],
    ["11 H3a/H3b: a stale claim leaving one note while another says it is censored", "dictionary", "no other choice run"],
]
table(["choice", "chosen", "other"], rows)
w("Further choices without a second run: living notes' fingerprints are taken from `head.files`, ended notes' from `ended_files`, comparison documents' from `history.files`; "
  "'repositories analysed' means a note left after the file rules, a history without error or timeout, and at least one row (repositories with no rows are out); "
  "the first-30-days model takes claims whose `observed_days` is at least 180; the cap and the coin splits use seed 20261225; N4 takes the split per (repository, top folder) as defined; "
  "per-commit share means the mean over breaking commits of the share of that commit's claims that were corrected.")
w("")
if V:
    w("### Without the copy rule (bracket for limit 1)")
    w("")
    rows = [["repositories analysed", R["A_sample"]["pooled"]["repositories"], V["A_sample"]["pooled"]["repositories"]]]
    for g in ("instruction", "comparison"):
        for kn in K:
            for key in ("claims", "events"):
                rows.append([f"{g} {kn} {key}", R["A_sample"]["pooled"][f"{g}|{kn}"][key], V["A_sample"]["pooled"][f"{g}|{kn}"][key]])
    for k, kk in (("H2d", "h2d"), ("H3a", "h3a"), ("H3b", "h3b"), ("versions/paths", "kinds_version"), ("first 30 days", "early")):
        rows.append([k, iv(H["pooled"][kk], "hr"), iv(V["hazards"]["pooled"][kk], "hr")])
    for m in ("path|h4_combined_struct", "path|h4_combined_struct|by_repo", "path|ttl30|recall", "path|ttl30|recall|by_repo", "path|fa_touched_struct_minus_age30", "path|fa_touched_struct_minus_age90", "path|repaired"):
        rows.append([m, iv(M["pooled"][m], d=4), iv(V["metrics"]["pooled"][m], d=4)])
    for kn in ("path", "command"):
        for x in ("all", "inside"):
            rows.append([f"slope {kn} {x}", iv(R["slopes"][f"pooled|{kn}"][x], "est", 2), iv(V["slopes"][f"pooled|{kn}"][x], "est", 2)])
    for kn in K:
        rows.append([f"rate 2026 {kn}", iv(R["D_rates_2026"][f"pooled|{kn}|by_claim"]), iv(V["D_rates_2026"][f"pooled|{kn}|by_claim"])])
    table(["number", "with copy rule (main)", "without"], rows)

# ------------------------------------------------------------------ one repository
w("## Where a result depends on one repository")
w("")
moved = [f"{s} {k} (moves to {v['without_one']['value']:.4f} without {v['without_one']['repo']})" for s in M for k, v in M[s].items() if v.get("outside_ci_without_one")]
moved += [f"rate {k}" for k, v in R["D_rates_2026"].items() if v["outside_ci_without_one"]]
w("Numbers that leave their own interval when one repository is left out: " + ("; ".join(moved) if moved else "none among shares, rates, recalls, checks and uses") + ".")
w("")
for k, v in R["loo_hazards"].items():
    w(f"- {k}: without one repository {n(v['hr_min'])} to {n(v['hr_max'])} (strongest {v['repo']}); without the five strongest {iv(v['without_five'], 'hr')}.")
for k, v in R["loo_slopes"].items():
    w(f"- slope {k}: without one repository {v['min']:.2f} ({v['min_repo']}) to {v['max']:.2f} ({v['max_repo']}); highest upper interval end {v['highest_upper_end']:.2f}.")
w("")
w("Large shares of the stale uses sit in few repositories. Effective number of repositories behind the path numbers by use: " +
  f"recall {M['pooled']['path|ttl30|recall']['effective_repos']:.0f}, stale uses per 1,000 {M['pooled']['path|stale_per_1000_uses']['effective_repos']:.0f}.")
w("")
open("REPORT.md", "w").write("\n".join(out))
print(len(out))

notes = """## How firm the confirmatory answers are (read with section B)

- H2d: undecided in the main model and inside repositories; with the cap of 50 claims per repository (S1) its interval lies above 1. The main analysis decides.
- H3a: 'alike' by the plan's rule, but it is the least firm of the four. Its interval leaves the band 0.67 to 1.50 inside repositories and under the cap of 50 (where it also excludes 1). The two samples alone lie on opposite sides of 1; their difference is not significant at 5%, so the rule's contradiction test is not met. 'Alike' should not be read as robust.
- H3b: supported; the direction holds in every variant run, but inside repositories and under the cap of 50 its interval includes 1.
- H4: supported; by use it rests on the pooled sample (in the fresh sample alone the interval contains the margin). It counts the re-check after edits of the note; leaving that out only lowers the difference.
"""
with open("REPORT.md", "a") as fh:
    fh.write("\n" + notes)
