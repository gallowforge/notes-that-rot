"""Names and tables of the text. Every answer comes from the plan's own program (results/held-out/judged.json, sensitivity.json, robust.json)."""
import json, re

T = lambda text, reason: f'[{text}]{{.typed reason="{reason}"}}'
NAMES = {"2025": T("2025", "a year of the calendar"), "2026": T("2026", "a year of the calendar"), "95%": T("95%", "level of the intervals, fixed in the plan"), "100": T("100", "unit in which shares are told"), "1,000": T("1,000", "unit in which shares are told"),
         "7 days": T("7 days", "parameter of a rule, fixed in the plan"), "30 days": T("30 days", "parameter of a rule, fixed in the plan"), "60 days": T("60 days", "parameter of a rule, fixed in the plan"),
         "90 days": T("90 days", "parameter of a rule, fixed in the plan"), "180 days": T("180 days", "parameter of a rule, fixed in the plan"), "50 commits": T("50 commits", "parameter of a rule, fixed in the plan"),
         "50": T("50", "a limit fixed in the plan"), "30": T("30", "a limit fixed in the plan"), "1": T("1", "the ratio at which nothing differs"), "0": T("0", "the value at which nothing differs"),
         "lastday": T("23 December 2026", "the last day of the data, fixed in the plan"), "two": T("2", "number of a point in the list"), "three": T("3", "number of a point in the list"), "five": T("5", "number of a point in the list"), "4": T("four", "the number of tests in the plan"), "2,000": T("2,000", "size of each sample, fixed in the plan"), "1.2": T("1.2", "version of the plan"),
         "0.67": T("0.67", "limit fixed in the plan"), "1.50": T("1.50", "limit fixed in the plan"), "200 bytes": T("200 bytes", "a limit fixed in the plan"), "80%": T("80%", "a limit fixed in the plan"), "31 to 180": T("31 to 180", "days, fixed in the plan"), "address": "https://github.com/gallowforge/notes-that-rot", **{h: T(h, "name of a hypothesis") for h in ("H2d", "H3a", "H3b", "H4")}, **{h: T(h, "a time in the log of the study") for h in ("00:59", "01:04", "01:27", "01:44", "25 December 2026")}, "month": T("30.44 days", "length of a month, fixed in the plan")}
load = lambda root, name: json.loads((root / "results/held-out" / f"{name}.json").read_text())

# judged_as -> (tag, the prediction in short words, what was found, condition or None). The answer and whether it was seen before are read from the program's file
ROWS = {
    "H2d hazard, comparison documents against instruction files (path)": ("H2d", "Paths in README and CONTRIBUTING go stale at another rate than in notes files", "{{h2d:full}} times the rate", "with at most <<50>> statements per project {{h2d.capped:full}}"),
    "H3a repair, command against path": ("H3a", "Stale commands are corrected faster than stale paths", "{{h3a:full}} times the rate", "but with at most <<50>> statements per project {{h3a.capped:full}}"),
    "H3b repair, version against path": ("H3b", "Stale versions and stale paths are corrected at different rates", "{{h3b:full}} times the rate", "with at most <<50>> statements per project {{h3b.capped:full}}"),
    "H4 structural trigger costs at most the margin more than a 7-day time-to-live (path)": ("H4", "A check after a change costs at most {{h4.margin}} checks per <<100>> uses more than one every <<7 days>>", "by use {{h4.cohort:full}} in the first sample and {{h4.fresh:full}} in the second; by project {{h4.repo.cohort:full}} and {{h4.repo.fresh:full}}", "not sure to stay below {{h4.margin}} in the second sample by use, nor if only agents' commits count, {{h4.agentuse:full}}"),
    "version claims go stale faster than path claims": ("", "Versions go stale faster than paths", "{{faster.cohort:full}} times the rate in the first sample and {{faster.fresh:full}} in the second", None),
    "a path claim is more likely to go stale in its first 30 days than from day 31 to 180": ("", "A path goes stale most easily in its first <<30 days>>", "{{early:full}} times the rate of days <<31 to 180>>", None),
    "the share of breaking changes to path claims that the same commit corrects rose": ("", "More broken paths are corrected in the same commit", "+{{slope.path.same.cohort:full}} points per quarter in the first sample and +{{slope.path.same.fresh:full}} in the second; inside projects +{{slope.path.same.inside.cohort:full}} and +{{slope.path.same.inside.fresh:full}}", "inside projects no longer shown in the first sample with <<30 days>> allowed for the correction, @tab:grace, nor among single direct commits, {{style.direct.inside:full}}, or for paths written before October <<2025>>, {{old.path.inside:full}}, two analyses added later"),
    "the share of breaking changes to command claims that the same commit corrects rose": ("", "The same for commands", "+{{slope.command.same.cohort:full}} and +{{slope.command.same.fresh:full}}; inside projects +{{slope.command.same.inside.cohort:full}} and +{{slope.command.same.inside.fresh:full}}", None),
    "a 30-day time-to-live misses more than 5% of the stale uses of path claims": ("", "A check every <<30 days>> misses more than [5%]{.typed reason=\"limit fixed in the plan\"} of the stale uses of paths", "by use {{miss30.use.cohort:full}} in the first sample and {{miss30.use.fresh:full}} in the second; by project {{miss30.repo.cohort:full}} and {{miss30.repo.fresh:full}}", None),
    "the structural touch flag raises fewer false alarms on path claims than an age limit of 30 days": ("", "A mark after a change raises fewer false alarms on paths than an age limit of <<30 days>>", "by use {{flag30.use.cohort:full}} points in the first sample and {{flag30.use.fresh:full}} in the second; by project {{flag30.repo.cohort:full}} and {{flag30.repo.fresh:full}}. Any edit counted: more, but not in the first sample by project", None),
    "the structural touch flag raises fewer false alarms on path claims than an age limit of 90 days": ("", "The same against an age limit of <<90 days>>", "by use {{flag90.use.cohort:full}} and {{flag90.use.fresh:full}}; by project {{flag90.repo.cohort:full}} and {{flag90.repo.fresh:full}}. Any edit counted: more", None),
}
WORDS = {"supported": "held", "replicated": "held", "alike": "alike", "undecided": "no answer", "not established": "not established", "contradicted": "refuted", "not replicated": "refuted"}


def judged(root):
    ps = load(root, "judged")["predictions"]
    assert {p["judged_as"] for p in ps} == set(ROWS) and len(ps) == len(ROWS)
    return ps


def verdict(root, tag):
    return next(p["verdict"] for p in judged(root) if ROWS[p["judged_as"]][0] == tag)


def outcome(p):
    cond = ROWS[p["judged_as"]][3]
    w = WORDS[p["verdict"]]
    return w + (", with a condition" if cond and w in ("held", "alike") else "")


def fill(s):
    return re.sub(r"<<([^<>]+)>>", lambda m: NAMES[m[1]], s)


def _rows(root, new, wide):
    out = []
    for p in judged(root):
        tag, said, found, cond = ROWS[p["judged_as"]]
        if (not p["seen_on_the_slice_before_the_plan"]) == new:
            what = f"<<{tag}>>: {said}" if tag else said
            cells = [what, found + (f"; {cond}" if cond else ""), outcome(p)]
            if wide:
                cells.insert(2, p["verdict"])
            out.append("| " + " | ".join(cells) + " |")
    return out


def predictions(root):
    """All predictions of the plan in one table."""
    return fill("\n".join(["| What the plan said | What was found (95% interval) | Outcome |".replace("95%", NAMES["95%"]), "|:-------------------------------|:------------------------------------------|:--------------|", "| **Tests: open when the plan was fixed** | | |", *_rows(root, True, False), "| **Findings of the trial data, tried again on new projects** | | |", *_rows(root, False, False)]))


SHORT = {      # tag or the beginning of `judged_as` -> (the prediction, one short finding); the numbers stand in the full version
    "H3a": ("Stale commands are corrected faster than stale paths", "About as fast; faster if no project counts with more than <<50>> of each"),
    "H3b": ("Stale versions and stale paths are corrected at different rates", "Versions more slowly; not shown if no project counts with more than <<50>>"),
    "H2d": ("Paths in README and CONTRIBUTING go stale at another rate than in notes files", "Equal and quite different rates both fit the data; faster in README and CONTRIBUTING if no project counts with more than <<50>>"),
    "H4": ("A check after a change costs at most {{h4.margin}} checks per <<100>> uses more than one every <<7 days>>", "Yes in the first sample, and by project in both; not shown by use in the second, nor if only agents' commits count as uses"),
    "version claims": ("Versions go stale faster than paths", "Yes, in both samples"),
    "a path claim": ("A path goes stale most easily in its first <<30 days>>", "Yes, in both samples"),
    "the share of breaking changes to path": ("The breaking commit corrects more of the broken paths than before", "Yes; inside projects not shown for single direct commits, for old paths, or in the first sample with <<30 days>> allowed"),
    "the share of breaking changes to command": ("The same for commands", "One project decides the answer"),
    "a 30-day": ("A check every <<30 days>> misses more than [5%]{.typed reason=\"limit fixed in the plan\"} of the stale uses of paths", "Yes, in both samples"),
    "the structural touch flag raises fewer false alarms on path claims than an age limit of 30": ("Doubting a path after a change doubts fewer true ones than doubting it after <<30 days>>", "Yes, if only added, deleted and renamed files count as a change"),
    "the structural touch flag raises fewer false alarms on path claims than an age limit of 90": ("The same against <<90 days>>", "Yes, under the same condition"),
}


def predictions_short(root):
    """The same in words. The answers come from the plan's program, as in the long table."""
    head = ["| The plan predicted | We found | Answer |", "|:------------------------------------|:------------------------------------|:-----------|"]
    out, seen = [], 0
    for new, title in ((True, "**Open when the plan was fixed**"), (False, "**Seen on the trial projects before, tried again**")):
        out.append(f"| {title} | | |")
        for p in judged(root):
            if (not p["seen_on_the_slice_before_the_plan"]) == new:
                tag = ROWS[p["judged_as"]][0]
                said, found = SHORT[tag] if tag else next(v for k, v in SHORT.items() if p["judged_as"].startswith(k))
                out.append(f"| {said} | {found} | {outcome(p)} |")
                seen += 1
    assert seen == len(SHORT) == len(ROWS)
    return fill("\n".join(head + out))


def exact(root):
    """The same in the exact words of the plan, with the answer of its program."""
    esc = lambda s: re.sub(r"\s+", " ", s or "").replace("|", "\\|").replace("[@ghimire2026map]", "").replace("*", "")
    num = lambda s: re.sub(r"(?<![\w.{\"])(\d[\d.,]*\d%?|\d%?)(?![\w\"}])", lambda m: T(m[1], "a number in the exact words of the plan"), s)
    out = ["| As the plan judges it | It means | Against it speaks | Answer |", "|:-----------------------|:-----------------------|:----------------|:----------|"]
    for p in judged(root):
        out.append(f"| {num(esc(p['judged_as']))} | {num(esc(p['means']))} | {num(esc(p['against']))} | {p['verdict']} |")
    return "\n".join(out)


KIND = {"path": "paths", "command": "commands", "version": "versions"}
PLAIN = (("RQ1 share of claims that are false, corrected with the labels", "Share false at the newest commit, %, corrected", 100, 1), ("RQ2 gone stale per 100 claim-months, 2026", "Gone stale per 100 statement-months, 2026", 1, 2), ("RQ2 hazard ratio against path claims", "Rate of going stale against paths", 1, 2),
         ("RQ2 hazard ratio, first 30 days against days 31 to 180", "Rate in the first 30 days against days 31 to 180", 1, 2), ("RQ2 hazard ratio, README and CONTRIBUTING against instruction files", "Rate in README and CONTRIBUTING against notes files", 1, 2),
         ("RQ3 share corrected in the breaking commit", "Corrected in the same commit, %", 100, 0), ("RQ3 trend of the share left stale, points per quarter (not corrected in the breaking commit)", "Change of the share left stale, points per quarter", 1, 1),
         ("RQ3 share of stale claims repaired", "Stale statements corrected later, %", 100, 0), ("RQ3 hazard ratio of repair against path claims", "Rate of later correction against paths", 1, 2), ("RQ4 recall, 30-day time-to-live", "Stale uses caught by a check every 30 days, %", 100, 0),
         ("RQ4 recall, structural touch", "Stale uses caught by a mark after a change, %", 100, 0), ("RQ4 checks per use, structural trigger minus 7-day time-to-live", "Checks per 100 uses, after a change minus every 7 days", 100, 1))
CHOICE = {"by repository": "every project weighs the same", "inside repositories": "inside projects", "S1": "at most 50 statements of a kind per project", "S2a": "first sample alone", "S2b": "second sample alone", "S2c": "trial data added", "S4a": "uses: commits with an agent's mark", "S4b": "uses: those and robots",
          "S4c": "uses: 20 moments spread in time", "S7": "without directory trees", "S13": "README and CONTRIBUTING replayed", "S14": "only files that still exist", "S15": "the end of a file is no correction", "S16": "found only elsewhere counts as stale"}
N = lambda v, m, dp: T(f"{m * v:,.{dp}f}".replace("-", "−"), "from results/held-out/sensitivity.json, written here by paper/src/tables.py")
F = lambda e, ci, m, dp: f"{N(e, m, dp)} ({N(ci[0], m, dp)} to {N(ci[1], m, dp)})"


def choices_rates(root):
    return choices(root, lambda name: name.startswith(("RQ1", "RQ2")))


def choices_repair(root):
    return choices(root, lambda name: name.startswith("RQ3"))


def choices_rules(root):
    return choices(root, lambda name: name.startswith("RQ4"))


def choices(root, part=lambda name: True):
    """Every main result, and each choice under which its answer or its size changes (section 8.9 of the plan)."""
    rs = {(r["result"], r["kind"]): r for r in load(root, "sensitivity")["results"]}
    out, seen = ["| Result | Kind | Main analysis | Differs under |", "|:------------------------|:---------|:-----------------|:-----------------------------------------|"], 0
    for name, plain, m, dp in PLAIN:
        for k in KIND:
            r = rs.get((name, k))
            if r is None:
                continue
            seen += 1
            if not part(name):
                continue
            tag = lambda c: c if c in CHOICE else c.split()[0]
            d = "; ".join(f"{CHOICE[tag(x['choice'])]}: {F(x['est'], x['ci'], m, dp)}{', the other side' if x['other_side'] else ''}" for x in r["differs_under"])
            clean = re.sub(r"(?<![\w.])(\d+)(?![\w.])", lambda q: T(q[1], "part of the name of a result"), plain)
            main = f"{N(r['ci'][0], m, dp)} to {N(r['ci'][1], m, dp)}" if name.startswith("RQ1") and r["ci"][1] > 3 * r["ci"][0] else F(r["est"], r["ci"], m, dp)      # section 8.2 of the plan: too wide for an estimate
            out.append(f"| {clean} | {KIND[k]} | {main} | " + (re.sub(r"(?<=most )50|(?<=uses: )20", lambda q: T(q[0], "part of the name of a choice"), d) or "none of the " + T(r["choices_shown"], "choices computed for this result")) + " |")
    assert seen == len(rs), (seen, len(rs))
    return "\n".join(out)


SCEN = {"E1": "The share of wrong events that the labels measured", "E2": "The upper end of its interval", "E3a": "The same, large in the first quarter and none in the last", "E3b": "The same, none in the first quarter and large in the last", "E4a": "All errors in popular projects", "E4b": "All errors in the other projects",
        "E4c": "All errors in notes files", "E4d": "All errors in README and CONTRIBUTING", "E5": "Falling errors, and wrong corrections that rise"}


def scenarios(root):
    s = load(root, "robust")["summary"]
    assert set(s) == set(SCEN)
    short = lambda x: x.split(" | ")[0] + " · " + x.split(" | ")[1]
    out = ["| Errors put in | Results that change direction or conclusion | Of these about paths | Move by more than a tenth |", "|:--------------------------------------------|----------:|----------:|----------:|"]
    for e, w in SCEN.items():
        ch = set(s[e]["direction"]) | set(s[e]["significance"])
        out.append(f"| {w} | {{{{scenario.{e}:kn}}}} | " + T(sum(x.startswith("path") for x in ch), "counted from results/held-out/robust.json by paper/src/tables.py") + f" | {{{{scenario.{e}.moves:kn}}}} |")
    return "\n".join(out)


def paths_that_change(root):
    """For the text: the results about paths that change under some scenario."""
    s = load(root, "robust")["summary"]
    return {e: sorted(x for x in set(v["direction"]) | set(v["significance"]) if x.startswith("path")) for e, v in s.items()}


def rates(root):
    """Rates by quarter, one row per kind: never one without the others."""
    qs = ["2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4"]
    out = ["| | " + " | ".join(T(f"{q[:4]}, {q[4:]}", "a quarter") for q in qs) + " | Mean of <<2026>> |", "|:----------|" + "--------------:|" * 6]
    for k in ("path", "command", "version"):
        out.append(f"| {KIND[k].capitalize()} | " + " | ".join(f"{{{{rate.{k}.y{q}:full}}}}" for q in qs) + f" | {{{{rate26.{k}:full}}}} |")
    return fill("\n".join(out))


def grace_samples(root):
    """The rise for paths inside projects, with the four times of grace, for each sample alone."""
    out = ["| A correction counts within | First sample | Second sample |", "|:----------------------|----------------:|----------------:|"]
    for tag, w in (("same", "the same commit"), ("d7", NAMES["7 days"]), ("d30", NAMES["30 days"]), ("d60", NAMES["60 days"])):
        out.append(f"| {w} | {{{{slope.path.{tag}.inside.cohort:full}}}} | {{{{slope.path.{tag}.inside.fresh:full}}}} |")
    return "\n".join(out)


def grace(root):
    """The four rows of days allowed for the correction: never one without the others."""
    out = ["| Correction counts within | Paths | Paths, inside projects | Commands | Commands, inside projects | Versions | Versions, inside projects |", "|:------------------|" + "------------------:|" * 6]
    for tag, w in (("same", "the same commit"), ("d7", NAMES["7 days"]), ("d30", NAMES["30 days"]), ("d60", NAMES["60 days"])):
        out.append(f"| {w} | " + " | ".join(f"{{{{slope.{k}.{tag}{i}:full}}}}" for k in ("path", "command", "version") for i in ("", ".inside")) + " |")
    return "\n".join(out)


def rules(root):
    """What each rule catches and costs, for paths, both ways of counting."""
    L = (("**No check is run**", None), ("never doubt", "never"), ("doubt a line older than <<7 days>>", "age7"), ("older than <<30 days>>", "age30"), ("older than <<90 days>>", "age90"), ("older than <<180 days>>", "age180"), ("doubt after any change to what it names", "touch"), ("doubt after an addition, deletion or renaming", "flag"),
         ("**The check is run**", None), ("at every use", "every"), ("every [10]{.typed reason=\"parameter of a rule\"} commits", "c10"), ("every <<50 commits>>", "c50"), ("every [200]{.typed reason=\"parameter of a rule\"} commits", "c200"), ("every day", "day1"), ("every <<7 days>>, by the calendar", "day7"), ("every <<30 days>>, by the calendar", "day30"),
         ("at a use, if the last check is older than <<7 days>>", "ttl7"), ("at a use, if older than <<30 days>>", "ttl30d"), ("at a use, if older than <<90 days>>", "ttl90"), ("at the use after an edit of the notes or any change to what it names", "anychange"), ("at the use after an edit of the notes or an addition, deletion or renaming", "trigger"))
    out = ["| Rule | Stale uses caught: by use | Stale uses caught: by project | True uses doubted: by use | True uses doubted: by project | Checks per <<100>> uses: by use | Checks per <<100>> uses: by project |", "|:-----------------------------------|" + "----------:|" * 6]
    for w, s in L:
        out.append(f"| {w} |" + " |" * 6 if s is None else f"| {w} | " + " | ".join(f"{{{{{s}.path.{a}.{b}}}}}" for a in ("caught", "alarm", "checks") for b in ("use", "repo")) + " |")
    return fill("\n".join(out))


QS = ("2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4")


def shares(root):
    """Broken statements corrected in time, by quarter: the four rows of days allowed, for every kind."""
    out = ["| | " + " | ".join(T(f"{q[:4]}, {q[4:]}", "a quarter") for q in QS) + " |", "|:------------------------|" + "-----------:|" * 5]
    for k in KIND:
        out.append(f"| **{KIND[k].capitalize()}** " + "| " * 5 + "|")
        for g, w in (("same", "in the same commit"), ("d7", "within <<7 days>>"), ("d30", "within <<30 days>>"), ("d60", "within <<60 days>>")):
            out.append(f"| {w} | " + " | ".join(f"{{{{intime.{k}.{g}.y{q}}}}} of {{{{intime.{k}.{g}.y{q}:n}}}}" for q in QS) + " |")
    return fill("\n".join(out))


def by_sample(root):
    """The share corrected in the same commit, paths, each sample alone."""
    out = ["| | " + " | ".join(T(f"{q[:4]}, {q[4:]}", "a quarter") for q in QS) + " |", "|:-------------------|" + "-------------:|" * 5]
    for s, w in (("cohort", "First sample"), ("fresh", "Second sample")):
        out.append(f"| {w} | " + " | ".join(f"{{{{rise.path.{s}.y{q}:full}}}}" for q in QS) + " |")
    return "\n".join(out)


ASKED = {"Q01": "Paths going stale per <<100>> statement-months in <<2026>>", "Q02": "The same for versions", "Q03": "Which kind goes stale fastest?", "Q04": "Paths: first <<30 days>> against days <<31 to 180>>", "Q05": "Paths: notes files against README and CONTRIBUTING",
         "Q06": "Share of broken paths corrected in the same commit", "Q07": "Which kind has the largest such share?", "Q08": "Does that share of paths rise or fall?", "Q09": "The share in the last quarter of <<2025>>", "Q10": "The share in the last quarter of <<2026>>",
         "Q11": "Stale paths corrected by the end", "Q12": "Are stale versions corrected faster or slower than paths?", "Q13": "Stale uses of paths known with a check every <<30 days>>, by use", "Q14": "The same, by project", "Q15": "True uses of paths doubted by an age limit of <<90 days>>, by use",
         "Q16": "Which rule runs more checks, by project?", "Q17": "Share left stale with <<60 days>> allowed, inside projects"}


def forecast(root):
    qs = json.loads((root / "results/forecast/held-out.json").read_text())["questions"]
    assert set(qs) == set(ASKED)
    say = {"right": "right", "near": "near", "wrong": "wrong"}
    num = lambda s: re.sub(r"\d[\d.]*%?", lambda m: T(m[0], "a limit of an answer in the forecast packet"), s)
    out = ["| Question | Answer of the data | Reader 1 | Reader 2 |".replace("1 ", T("1", "name of a reader") + " ").replace("2 |", T("2", "name of a reader") + " |"), "|:---------------------------------------------|:------------------|:--------|:--------|"]
    for q, w in ASKED.items():
        m = list(qs[q]["marks"].values())
        out.append(f"| {w} | {num(qs[q]['right'])} | {say[m[0]]} | {say[m[1]]} |")
    return fill("\n".join(out))


def recount(root):
    """The study's numbers beside those of the second computation, from results/recount/compare.json and the two lists of answers."""
    ps = {p["what"]: p for p in json.loads((root / "results/recount/compare.json").read_text())["pairs"]}
    R, V = json.loads((root / "results/recount/RESULTS.json").read_text()), load(root, "verdicts")
    n = lambda v, dp: T(f"{v:,.{dp}f}".replace("-", "−"), "from results/recount/compare.json, written here by paper/src/tables.py")
    def cell(v, ci, m, dp):
        ends = sorted(m * x for x in ci) if ci else None
        return n(m * v, dp) + (f" ({n(ends[0], dp)} to {n(ends[1], dp)})" if ends else "")
    row = lambda words, what, m=1, dp=0, said="", hers="": f"| {words} | {cell(ps[what]['study'], ps[what].get('study_ci'), m, dp)}{said} | {cell(ps[what]['recount'], ps[what].get('recount_ci'), m, dp)}{hers} |"
    mine = lambda start: next(v["verdict"] for part in ("tests", "findings") for k, v in V[part].items() if k.startswith(start))
    # the answer of each, in the plan's words; the program stops if the two should part
    two = lambda start, box, name: [f"; {mine(start)}", f"; {R[box][name]['final']}"]
    same = [("H2d", "B_confirmatory", "H2d"), ("H3a", "B_confirmatory", "H3a"), ("H3b", "B_confirmatory", "H3b"), ("H4", "B_confirmatory", "H4"), ("version claims", "C_findings", "versions_vs_paths_HR"), ("a path claim is more", "C_findings", "first_30_days_HR"), ("the share of breaking changes to path", "C_findings", "slope_left_stale_path")]
    assert all(mine(a) == R[b][c]["final"] for a, b, c in same)
    out = ["| | This study | Second computation |", "|:-----------------------------------------|:------------------------------|:------------------------------|",
           row("Projects analysed", "repositories analysed"), row("Paths followed", "statements, agent/path"), row("Commands followed", "statements, agent/command"), row("Versions followed", "statements, agent/version"),
           row("Paths gone stale", "gone stale, agent/path"), row("Commands gone stale", "gone stale, agent/command"), row("Versions gone stale", "gone stale, agent/version"),
           row("<<H2d>>: rate in README and CONTRIBUTING against notes files", "ratio h2d, widened by the controls", 1, 2, *two(*same[0])), row("The same, at most <<50>> statements per project", "ratio h2d, at most 50 per project", 1, 2),
           row("<<H3a>>: rate of later correction, commands against paths", "ratio h3a, widened by the controls", 1, 2, *two(*same[1])), row("The same, at most <<50>> statements per project", "ratio h3a, at most 50 per project", 1, 2), row("The same, inside projects", "ratio h3a, inside projects", 1, 2),
           row("<<H3b>>: rate of later correction, versions against paths", "ratio h3b, widened by the controls", 1, 2, *two(*same[2])),
           row("<<H4>>: checks per <<100>> uses, after a change minus every <<7 days>>, by use", "H4 difference, path, by use", 100, 1, *two(*same[3])), row("The same by project", "H4 difference, path, by project", 100, 1),
           row("Rate of going stale, versions against paths", "ratio kinds_version", 1, 1, *two(*same[4])), row("Paths, first <<30 days>> against days <<31 to 180>>", "ratio early", 1, 1, *two(*same[5])),
           row("Rise of the share of broken paths corrected in the same commit, inside projects", "slope of the share left stale, path, inside projects", -1, 1, *two(*same[6])), row("The same for commands", "slope of the share left stale, command, inside projects", -1, 1, f"; {mine('the share of breaking changes to command')}", f"; {R['C_findings']['slope_left_stale_command']['final']}"),
           row("Stale uses of paths caught by a check every <<30 days>>, %, by use", "ttl-30d: recall, path, by use", 100, 0), row("False alarms on paths, mark after a change minus <<30 days>>, points, by use", "false alarms, structural touch minus 30 days, path, by use", 100, 0), row("The same minus <<90 days>>", "false alarms, structural touch minus 90 days, path, by use", 100, 0)]
    return fill("\n".join(out))


def scales(root):
    """The rise and its three backgrounds, on three scales."""
    out = ["| Share in the commit | " + T("2025, Q4", "a quarter") + " | " + T("2026, Q4", "a quarter") + " | Points | Ratio | Ratio of odds |", "|:-----------------------------------------|-------:|-------:|-----------------:|-----------------:|-----------------:|"]
    for tag, w in (("corr", "Broken paths corrected"), ("gone", "True paths of the same notes that left"), ("brk", "Breaking commits, with a partner, that edit a note"), ("like", "Their partners: similar commits that break nothing"), ("every", "All commits that edit a followed note")):
        out.append(f"| {w} | {{{{scale.{tag}.y2025Q4}}}} | {{{{scale.{tag}.y2026Q4}}}} | {{{{scale.{tag}.points:full}}}} | {{{{scale.{tag}.ratio:full}}}} | {{{{scale.{tag}.odds_ratio:full}}}} |")
    return "\n".join(out)


def styles(root):
    """The rise by the way the breaking commit came to the main branch."""
    out = ["| Breaking commit | Of all broken paths, first and last quarter | Corrected, first and last quarter | Points per quarter | Inside projects | First sample, inside | Second sample, inside |", "|:----------------------|-----------:|-----------:|-----------------:|-----------------:|-----------------:|-----------------:|"]
    for g, w in (("direct", "direct: one parent, no number"), ("numbered", "with a pull-request number"), ("merge", "merge: two parents or more")):
        out.append(f"| {w} | {{{{style.mix.{g}.y2025Q4}}}}, {{{{style.mix.{g}.y2026Q4}}}} | {{{{style.{g}.y2025Q4}}}}, {{{{style.{g}.y2026Q4}}}} | {{{{style.{g}:full}}}} | {{{{style.{g}.inside:full}}}} | {{{{style.{g}.inside.cohort:full}}}} | {{{{style.{g}.inside.fresh:full}}}} |")
    return "\n".join(out)


def starting(root):
    """Figure 1 by the quarter in which a statement was written."""
    days = ("30", "90", "180", "300", "365")
    have = json.loads((root / "results/after-review-3/small.json").read_text())["D3"]
    out = ["| Written in | " + " | ".join(T(f"{d} days", "a time after writing, fixed before the analysis") for d in days) + " |", "|:----------------|" + "---------------:|" * 5]
    for k in ("path", "version"):
        out.append(f"| **{KIND[k].capitalize()}** " + "| " * 5 + "|")
        for q in QS[:4]:
            out.append(f"| {T(f'{q[:4]}, {q[4:]}', 'a quarter')} | " + " | ".join(f"{{{{start.{k}.y{q}.d{d}}}}} of {{{{start.{k}.y{q}.d{d}:n}}}}" if d in have[k][q]["after_days"] else "" for d in days) + " |")
    return "\n".join(out)


def repaired(root):
    """Every main number with the plan's program and with the repaired one."""
    out = ["| | Program of the plan | Repaired program |", "|:---------------------------------------------------|----------------------:|----------------------:|"]
    L = [(f"{KIND[k].capitalize()} stale a year after they were written, %", f"year.{k}") for k in KIND] + [(f"{KIND[k].capitalize()} gone stale per <<100>> statement-months, <<2026>>", f"rate26.{k}") for k in KIND]
    L += [("Versions against paths, rate of going stale", "against.version"), ("Paths, first <<30 days>> against days <<31 to 180>>", "early.path"), ("<<H2d>>: README and CONTRIBUTING against notes files", "docs.path")]
    L += [("Broken paths corrected in the same commit, %", "once.path"), ("The same, last quarter of <<2025>>", "rise.path.y2025Q4"), ("The same, last quarter of <<2026>>", "rise.path.y2026Q4"), ("Rise, points per quarter", "slope.path"), ("Rise inside projects", "slopein.path"), ("The same for commands, inside projects", "slopein.command"), ("The same for versions, inside projects", "slopein.version")]
    L += [(f"Stale {KIND[k]} corrected later, by the end, %", f"repair.{k}") for k in KIND] + [("<<H3a>>: rate of later correction, commands against paths", "putright.command"), ("<<H3b>>: rate of later correction, versions against paths", "putright.version")]
    L += [("Stale uses per <<1,000>> uses of a path", "exposed.path"), ("<<H4>>: checks per <<100>> uses, after a change minus every <<7 days>>, by use", "price.path"), ("The same by project", "pricerepo.path"), ("Stale uses of paths caught by a check every <<30 days>>, %, by use", "ttl30.path"), ("The same by a mark after a change", "flag.path")]
    for w, n in L:
        most = n == "exposed.path" or n.startswith("year.")
        out.append(f"| {w} | {{{{rep.{n}:full}}}} | {'at most ' if most else ''}{{{{rep.{n}.fixed:full}}}} |")
    return fill("\n".join(out))
