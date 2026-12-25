#!/usr/bin/env python3
"""Tests of both versions, on the folders that `make.py` and `paper analyse` have filled.   python3 paper/test_paper.py
1. Each sentence has an entry in src/sentences.txt and no search contradicts one; SENTENCES.md is the list as it stands.
2. The searches themselves: with a planted wrong result each of them must object.
3. Both folders stand on the committed result files and on the same analysis.
4. The sentence about the labels stands in both abstracts, and so does the rule that a rate for all of 2026 never stands without its quarters."""
import copy, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "src")]


def turned(claims, file, path, value):
    """Run with one number of one result file replaced; gives the names of the searches that object."""
    whole = copy.deepcopy(claims.load(file))
    d = whole
    path = list(path)
    for i, k in enumerate(path[:-1]):
        if isinstance(k, tuple):                                                      # a row of a figure, by its name
            k = path[i] = next(j for j, r in enumerate(d) if r.get(k[0]) == k[1])
        d = d[k]
    assert path[-1] in d if isinstance(d, dict) else len(d) > path[-1], path
    d[path[-1]] = value
    keep = claims.load
    claims.load = lambda n: whole if n == file else keep(n)
    try:
        return {n for n, (_, f) in claims.CHECKS.items() if any(not ok for _, ok in f())}
    finally:
        claims.load = keep


R, Q = "results/held-out/", "results/after-review-3/"
PLANTED = [  # file, place, wrong value, the search that must object
    (R + "study.json", ["breaking_changes", "agent/path", "by_quarter", "2026Q3", "share_corrected_at_once", "est"], .5, "rise"),
    (R + "study.json", ["period", "agent/command", "by_quarter", "2026Q3", "stale_per_100_claim_months", "est"], .9, "falls"),
    (R + "study.json", ["breaking_changes", "agent/path", "by_quarter", "2026Q4", "breaking_changes_per_100_claim_months", "est"], 1.0, "not_less_often"),
    (R + "study.json", ["replay", "commits/agent/path", "policies", "every-7-days", "false_alarm_rate", "est"], .01, "no_false_alarm"),
    (R + "study.json", ["replay", "commits/agent/version", "policies", "trigger-struct+check", "recall", "est"], .99, "by_construction"),
    (R + "study.json", ["repair", "agent/path", "repaired", "est"], .75, "put_right"),
    (R + "study.json", ["decay_corrected", "command", "ci"], [.1, .3], "rates_open_upwards"),
    (R + "verdicts.json", ["findings", "version claims go stale faster than path claims", "samples", 0, "fresh", "ci"], [.9, 3.5], "versions_faster"),
    (R + "verdicts.json", ["findings", "a path claim is more likely to go stale in its first 30 days than from day 31 to 180", "samples", 0, "cohort", "ci"], [.9, 4.4], "early"),
    (R + "verdicts.json", ["findings", "the share of breaking changes to command claims that the same commit corrects rose", "decided_by"], [], "commands_rise"),
    (R + "verdicts.json", ["tests", "H4 structural trigger costs at most the margin more than a 7-day time-to-live (path)", "samples", 1, "fresh", "ci"], [-.03, .01], "h4"),
    (R + "verdicts.json", ["tests", "H3a repair, command against path", "result", "ci"], [.6, 1.4], "commands_repair"),
    (R + "robust.json", ["summary", "E1", "significance"], ["path | RQ4 stale uses per 1,000"], "label_error"),
    (R + "controls.json", ["N2 shuffled dates, path", "permutation_p"], .01, "shuffled"),
    (R + "controls.json", ["N1 claims that cannot break", "went_stale"], 2, "plasmic"),
    ("results/afterwards/graces.json", ["samples", "fresh", "path", "not corrected within 60 days", "adjusted_for_claim_age, inside repositories", "ci"], [-9, .5], "grace"),
    ("results/afterwards/rise.json", ["kinds", "path", "commits with the mark of an agent", "by_quarter", "2026Q4", "commits_that_left_none_stale"], 5, "rise_by_commit"),
    ("results/afterwards/hundred.json", ["kinds", "path", "365", "still wrong", "est"], .02, "a_year"),
    ("results/forecast/held-out.json", ["questions", "Q08", "marks", "forecast_f1"], "right", "forecasts"),
    ("results/afterwards/draws.json", ["old statements", "path", "inside repositories", "ci"], [-15, -1], "fixed_sets"),
    ("results/afterwards/draws.json", ["cap", "study", "H2d", "draws_with_an_interval_above_1"], 90, "other_lots"),
    ("results/recount/RESULTS.json", ["B_confirmatory", "H3a", "final"], "undecided", "second_computation"),
    ("results/recount/compare.json", ["pairs", 3, "agree"], False, "second_computation"),
    (R + "study.json", ["replay", "commits/agent/path", "policies", "touched", "false_alarm_rate", "est"], .5, "any_change"),
    ("validation/packet-heldout-v1-results.json", ["resolved", "claims", "path/false", "verdict_confirmed", "k"], 15, "born_false"),
    (Q + "placebo.json", ["A1", "fresh", "slopes", "difference", "inside projects", "ci"], [-1, 9], "placebo"),
    (Q + "merge-style.json", ["both", "within", "direct", "slopes", "inside projects", "ci"], [1, 17], "styles"),
    (Q + "similar-commits.json", ["both", "rise_first_to_last_quarter", "partners_edit_a_note", "ci"], [1.3, 40], "partners"),
    (Q + "scales.json", ["fresh", "unbroken paths of the same notes that vanish", "first_to_last", "ratio", "est"], 1.5, "scales"),
    (Q + "placebo.json", ["A4", "both", "2026Q2", "ended_as_corrected"], .5, "ends"),
    (Q + "corrections.json", ["corrections", "2026Q1", "put_right", "k"], 25, "corrections"),
    (Q + "repairs.json", ["1", "changed", "1: corrected, now stale"], 180, "repaired"),
    (Q + "repairs.json", ["verdicts", "H3a repair, command against path", "repaired"], "undecided", "repaired_verdicts"),
    (Q + "small.json", ["D4", "by_labels", "all kinds, new projects", "really_false_ci"], [1748, 3000], "false_when_written"),
    (Q + "small.json", ["D3", "path", "2026Q2", "after_days", "180", "wrong_and_there"], .03, "by_start"),
    (Q + "small.json", ["D2", "one commit back", "ms_median"], .05, "noticing"),
    (Q + "counts.json", ["notes_files_beyond_the_cap", "projects"], 29, "holding"),
    (Q + "placebo.json", ["A1 second forms", "broken statements whose note was edited in the commit", "share_edited", "2026Q4", "edited"], .7, "edited_notes"),
    (Q + "corrections.json", ["each_pass_alone", "A", "put_right"], 140, "corrections"),
    ("results/afterwards/draws.json", ["old statements", "path", "inside repositories", "ci"], [-15, -1], "inside_rows"),
    (R + "sensitivity.json", ["table", "S17a one day allowed for the correction", "RQ3 trend of the share left stale, points per quarter (not corrected in the breaking commit)", "path", "est"], -9, "one_day"),
    ("validation/settled/results-held-out.json", ["breaking_changes", "corrected/path", "contradicted_of_settled", "k"], 300, "second_on_corrections"),
    (R + "study.json", ["replay", "commits/agent/path", "policies", "ttl-7d", "checks_per_use", "est"], .05, "margin"),
    (R + "study.json", ["replay", "commits/agent/path", "stale_use_concentration", "effective_repositories"], 460, "busy"),
    (Q + "placebo.json", ["A1 second forms", "broken statements whose note was edited in the commit", "among_those", "slopes", "corrected", "n"], 10042, "row_counts"),
    ("results/afterwards/graces.json", ["samples", "cohort", "path", "not corrected within 30 days", "breaking_changes"], 5829, "row_counts"),
    (Q + "repaired-main.json", ["corrected in the same commit", "path", "2026Q4", "repaired", "n"], 4495, "row_counts"),
    ("paper/notes-that-rot-full/derived/choices.json", ["rows", ("label", "Inside projects: commits that edited the note"), "n"], 10042, "row_counts"),
    ("paper/notes-that-rot-full/derived/rise.json", ["rows", ("label", "2026, Q4"), "n"], 4494, "row_counts"),
]


def main():
    import claims, make, sentences
    bad = []
    made = {n: f() for n, (_, f) in claims.CHECKS.items()}
    faults, table = sentences.run(made)
    bad += faults
    old = (HERE / "SENTENCES.md").read_text()
    sentences.write(table)
    if old != (HERE / "SENTENCES.md").read_text():
        bad.append("SENTENCES.md was not the list as it stands; it is written anew")
    for file, path, value, name in PLANTED:
        if name not in turned(claims, file, path, value):
            bad.append(f"planted fault not found by {name}: {file} {path}")
    folders = [HERE / n for n in make.VERSIONS.values()]
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    for d in folders:
        bad += [f"{d.name}: data/{k}.json is not {v}" for k, v in make.DATA.items() if sha(d / f"data/{k}.json") != sha(HERE.parent / v)]
        text = (d / "paper.md").read_text()
        if "The labels were made by language models, and no person checked any of them." not in text.split("\n:::")[0]:
            bad.append(f"{d.name}: the sentence about the labels is not in the abstract")
        for k in ("path", "command", "version"):
            if f"{{{{rate26.{k}" in text and not all(f"{{{{rate.{k}.y2026Q{q}" in text for q in (1, 2, 3, 4)):
                bad.append(f"{d.name}: the rate of 2026 for {k} stands without its quarters")
    if (folders[0] / "derived/results.json").read_text() != (folders[1] / "derived/results.json").read_text():
        a, b = (json.loads((d / "derived/results.json").read_text())["values"] for d in folders)
        if any(a[k]["v"] != b[k]["v"] for k in a.keys() & b.keys()):
            bad.append("the two versions have different numbers")
    print("\n".join(bad) or f"all right: {len(table)} sentences, {len(claims.CHECKS)} searches, {len(PLANTED)} planted faults found")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
