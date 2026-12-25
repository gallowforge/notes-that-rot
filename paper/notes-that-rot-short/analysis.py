"""Every number of the paper. Reads the result files of the study (data/, copied there by paper/make.py) and gives each number a name.
It estimates nothing: intervals come from the study's own programs. What it adds are sums and quotients of printed numbers, Wilson's interval for shares of both sets of labels together, and the data of the figures."""
import json
import re
from pathlib import Path

from kit.results import Results

import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hundred_and_rise import add                                            # the two signature figures, from the designer

R = Results(HERE / "derived")
read = lambda n: json.loads((HERE / "data" / f"{n}.json").read_text())
S, V, H, RISE = read("study"), read("verdicts"), read("hundred"), read("rise")
KINDS = ("path", "command", "version")
WORD = {"path": "file paths", "command": "commands", "version": "versions"}
A = {k: f"agent/{k}" for k in KINDS}
put = R.put
ci = lambda e: tuple(e["ci"])

add(R, H, RISE, S)
for k in KINDS:                                                               # the parts of "taken out", and the two samples alone
    y = H["kinds"][k]["365"]
    e = y["of the second state"]["the whole note ended in the commit that made the claim wrong"]
    put(f"year.{k}.ended", e["est"], *e["ci"], unit="pct", dp=1, says=f"{WORD[k]} whose whole note ended in the commit that would have made them wrong, within a year")
    put(f"year.{k}.stale", y["still wrong"]["est"] + y["wrong for a while"]["est"], unit="pct", dp=1, says=f"{WORD[k]} that a change left wrong within a year, for a while or still")
    for s in ("cohort", "fresh"):
        z = H["samples"][s][k]["365"]["still wrong"]
        put(f"year.{k}.still.{s}", z["est"], *z["ci"], unit="pct", dp=1, says=f"{WORD[k]} still wrong after a year, {s} sample alone")

# ---- the sample
acc = S["accounting"]
put("n.drawn", acc["repositories"], says="projects drawn")
put("n.repos", S["repositories_analysed"], says="projects analysed")
put("n.gone", acc["failed: gone"], says="projects that could not be cloned any more")
put("n.slow", acc["failed: clone_timeout"], says="projects whose clone took too long")
put("n.nofile", acc["no usable instruction file, now or earlier"], says="projects without a usable notes file, now or earlier")
assert acc["repositories"] - acc["failed: gone"] - acc["failed: clone_timeout"] - acc["no usable instruction file, now or earlier"] == S["repositories_analysed"]
put("n.statements", sum(S["decay"][A[k]]["claims"] for k in KINDS), says="statements that were true when written and were followed")
put("n.mirror", S["files_excluded"]["mirror"], says="notes files left out because they repeat another one of the same project")
put("n.copy", S["files_excluded"]["copy"], says="files left out because another project has the same text")
put("n.ended", acc["instruction files that ended before the clone and were followed"], says="notes files that had ended and were followed to their end")
put("n.beyond", acc["instruction files beyond the cap of 60 living"] + acc["instruction files beyond the cap of 60 ended"], says="notes files beyond the limit of 60 living and 60 ended per project")
for k in KINDS:
    d, dc, b = S["decay"][A[k]], S["decay_corrected"][k], S["born"][A[k]]
    put(f"n.{k}", d["claims"], says=f"{WORD[k]} followed")
    put(f"n.{k}.repos", d["repositories"], says=f"projects with {WORD[k]} that were followed")
    put(f"stale.{k}", d["became_false"] / d["claims"], k=d["became_false"], n=d["claims"], unit="pct", dp=1, says=f"{WORD[k]} that went stale while they were followed")
    put(f"months.{k}", round(d["claim_months"]), says=f"statement-months, {WORD[k]}")
    put(f"follow.{k}", d["median_days_followed"], says=f"median days a statement was followed, {WORD[k]}")
    e = d["stale_per_100_claim_months"]
    put(f"rate.{k}", e["est"], *ci(e), dp=2, says=f"{WORD[k]} gone stale per 100 statement-months, as the program reads it")
    put(f"rate.{k}.fixed", dc["est"], *dc["ci"], dp=2, says=f"the same, corrected with the labels")
    put(f"rate.{k}.fixed.hi", dc["ci"][1], dp=2, says="upper end of the interval of the corrected rate")
    put(f"times.{k}", dc["ci"][1] / e["est"], dp=1, says=f"upper end of the corrected rate over the raw rate, {WORD[k]}")
    n = V["numbers"][f"RQ2 gone stale per 100 claim-months, 2026, {k}"]
    put(f"rate26.{k}", n["est"], *n["ci"], dp=2, says=f"{WORD[k]} gone stale per 100 statement-months, mean of the four quarters of 2026")
    n = V["numbers"][f"RQ2 gone stale per 100 claim-months, 2026, by repository, {k}"]
    put(f"rate26.{k}.repo", n["est"], *n["ci"], dp=2, says=f"the same with every project weighing the same, {WORD[k]}")
    for i, h in enumerate(d["cif_event"]):
        put(f"gone{h['day']}.{k}", h["est"], *h["ci"], unit="pct", dp=1, says=f"{WORD[k]} gone stale {h['day']} days after they were written")
    put(f"born.{k}.nc", b["not_checkable"] / b["introduced"], k=b["not_checkable"], n=b["introduced"], unit="pct", dp=0, says=f"{WORD[k]} that the program could not check when written")
    for q, e in S["period"][A[k]]["by_quarter"].items():
        if q[0] == "2" and "earlier" not in q:
            e = e["stale_per_100_claim_months"]
            put(f"rate.{k}.y{q}", e["est"], *ci(e), dp=2, says=f"{WORD[k]} gone stale per 100 statement-months, {q}")
    c, raw = S["cross_section_corrected"][k], S["head"][A[k]]["flagged_false_of_checkable"]
    put(f"now.{k}.raw", raw["est"], *ci(raw), unit="pct", dp=1, says=f"{WORD[k]} that the program calls false at the newest commit, of those it can check")
    put(f"now.{k}.fixed", c["est"], *c["ci"], unit="pct", dp=1, says=f"{WORD[k]} that are false at the newest commit, corrected with the labels")
c, one = S["cross_section_corrected"]["path"], S["one_label_out"]["share false at the latest commit"]["path"]
put("now.path.without1", one["lowest"], unit="pct", dp=1, says="the corrected share of false paths without the one label that moves it most")
put("now.path.ratio", c["ci"][1] / c["ci"][0], dp=1, says="upper over lower end of the interval of the corrected share of false paths")
put("now.path.calledtrue", c["called_true"], says="paths that the program calls true at the newest commit")

# ---- answers of the plan's program
T = V["tests"]
key = lambda s: next(x for x in list(T) + list(V["findings"]) if x.startswith(s))
def ratio(name, e, says, dp=2):
    put(name, e["est"], *e["ci"], dp=dp, says=says)
for h, t in (("h2d", "README and CONTRIBUTING against notes files, rate of going stale of paths"), ("h3a", "commands against paths, rate of repair"), ("h3b", "versions against paths, rate of repair")):
    r = T[key(h[:1].upper() + h[1:])]
    ratio(h, r["result"], t + " (ratio, interval widened by the factor of the controls)")
    put(f"{h}.p", r["p"], dp=4 if r["p"] < .01 else 2, says=f"p-value, {t}")
    put(f"{h}.level", r["level"], dp=4, says=f"level that Holm's procedure gives this test, {t}")
    for s in ("cohort", "fresh"):
        ratio(f"{h}.{s}", r["samples"][0][s], f"{t}, {s} sample alone")
h4 = T[key("H4")]
per100 = lambda e: {"est": 100 * e["est"], "ci": [100 * c for c in e["ci"]]}
ratio("h4.use", per100(h4["result"]["by_use"]), "checks per 100 uses that the trigger costs more than the 7-day expiry, by use", 1)
ratio("h4.repo", per100(h4["result"]["by_repository"]), "the same with every project weighing the same", 1)
put("h4.p", h4["p"], dp=4, says="p-value of H4 against the margin")
put("h4.margin", 2, says="margin of H4, checks per 100 uses, fixed in the plan")
for s in ("cohort", "fresh"):
    ratio(f"h4.{s}", per100(h4["samples"][0][s]), f"H4 by use, {s} sample alone", 1)
    ratio(f"h4.repo.{s}", per100(h4["samples"][1][s]), f"H4 with every project weighing the same, {s} sample alone", 1)
F = V["findings"]
def finding(name, start, part, says, scale=1.0, dp=2):
    f = F[key(start)]
    res = [v for n, v in f["result"].items()]
    e = res[part]
    put(name, scale * e["est"], *sorted(scale * c for c in e["ci"]), dp=dp, says=says)
    s = f["samples"][part] if part < len(f["samples"]) else None
    for q in ("cohort", "fresh"):
        if s:
            put(f"{name}.{q}", scale * s[q]["est"], *sorted(scale * c for c in s[q]["ci"]), dp=dp, says=f"{says}, {q} sample alone")
finding("faster", "version claims", 0, "versions against paths, rate of going stale (ratio)", dp=1)
finding("early", "a path claim is more", 0, "paths, first 30 days against days 31 to 180, rate of going stale (ratio)", dp=1)
finding("ttl30.use", "a 30-day", 0, "stale uses of paths that a 30-day expiry catches, percent, by use", 100, 0)
finding("ttl30.repo", "a 30-day", 1, "the same with every project weighing the same", 100, 0)
for w, part in (("use", 0), ("repo", 1)):
    for s, e in F[key("a 30-day")]["samples"][part].items():
        put(f"miss30.{w}.{s}", 1 - e["est"], 1 - e["ci"][1], 1 - e["ci"][0], unit="pct", dp=0, says=f"stale uses of paths that a 30-day expiry misses, {'by use' if w == 'use' else 'by project'}, {s} sample alone")
for d in (30, 90):
    s = f"the structural touch flag raises fewer false alarms on path claims than an age limit of {d} days"
    finding(f"flag{d}.use", s, 0, f"false alarms, structural flag minus age limit of {d} days, points, by use", 100, 0)
    finding(f"flag{d}.repo", s, 1, "the same with every project weighing the same", 100, 0)

# ---- corrected in the same commit
for k in KINDS:
    b, t = S["breaking_changes"][A[k]], S["breaking_changes"][A[k]]["trend_of_share_left_stale"]
    n = b["all"]
    e = n["share_corrected_at_once"]
    put(f"once.{k}", e["est"], *ci(e), k=n["corrected_in_the_same_commit"], n=n["breaking_changes"], unit="pct", dp=0, says=f"{WORD[k]} made wrong and corrected in the same commit")
    x = next(r for r in read("robust")["results"] if r["result"] == "RQ3 share corrected in the breaking commit" and r["kind"] == k)
    put(f"once.{k}.e1", x["under"]["E1"]["est"], unit="pct", dp=0, says=f"the same under the measured label error, {WORD[k]}")
    put(f"once.{k}.commits", n["commits"], says=f"commits that made {WORD[k]} wrong")
    for name, day in (("same", "in the breaking commit"), ("d7", "within 7 days"), ("d30", "within 30 days"), ("d60", "within 60 days")):
        z = t[f"not corrected {day}"]
        for tag, col in (("", "adjusted_for_claim_age"), (".inside", "adjusted_for_claim_age, inside repositories")):
            put(f"slope.{k}.{name}{tag}", -z[col]["points_per_quarter"], *sorted(-c for c in z[col]["ci"]), dp=1, says=f"rise of the share corrected {day.replace('breaking', 'same')}, points per quarter{', inside projects' if tag else ''}, {WORD[k]}")
    for s, z in read("graces")["samples"].items():                          # the two samples alone, a look added afterwards
        for name, day in (("same", "in the breaking commit"), ("d7", "within 7 days"), ("d30", "within 30 days"), ("d60", "within 60 days")):
            for tag, col in (("", "adjusted_for_claim_age"), (".inside", "adjusted_for_claim_age, inside repositories")):
                e = z[k][f"not corrected {day}"][col]
                if e and e.get("ci"):
                    put(f"slope.{k}.{name}{tag}.{s}", -e["points_per_quarter"], *sorted(-c for c in e["ci"]), dp=1, says=f"rise of the share corrected {day.replace('breaking', 'same')}, points per quarter{', inside projects' if tag else ''}, {WORD[k]}, {s} sample alone")
    if k != "path":
        q = b["by_quarter"]
        for y in ("2025Q4", "2026Q4"):
            e = q[y]["share_corrected_at_once"]
            put(f"rise.{k}.y{y}", e["est"], *ci(e), k=q[y]["corrected_in_the_same_commit"], n=q[y]["breaking_changes"], unit="pct", dp=0, says=f"{WORD[k]} made wrong and corrected in the same commit, {y}")
G = RISE["kinds"]["path"]
SPLITS = (("one", "commits that broke 1"), ("few", "commits that broke 2 to 9"), ("many", "commits that broke 10 and more"), ("before", "repositories with a breaking change before 2026Q2"), ("without", "repositories without one before 2026Q2"), ("agent", "commits with the mark of an agent"), ("nomark", "commits without it"))
low = {}
for tag, g in SPLITS:
    q = G[g]["by_quarter"]
    have = [y for y in q if q[y]["commits"]]
    for w, y in (("first", have[0]), ("last", have[-1])):
        put(f"split.{tag}.{w}", q[y]["commits_that_left_none_stale"] / q[y]["commits"], k=q[y]["commits_that_left_none_stale"], n=q[y]["commits"], unit="pct", dp=0, says=f"{g}: commits that corrected every path they made wrong, {y}")
    low[tag] = R.values[f"split.{tag}.last"]["v"] - R.values[f"split.{tag}.first"]["v"]
put("split.rose", sum(v > 0 for v in low.values()), k=sum(v > 0 for v in low.values()), n=len(low), says="groups of commits in which the share was higher at the end than at the start")
q = G["all"]["by_quarter"]
tops = [q[y]["claims_in_the_ten_largest_commits"] / q[y]["claims"] for y in q]
put("rise.largest", max(q[y]["largest_commit"] for y in q), says="paths that the largest single commit of the five quarters made wrong")
put("top10.lo", min(tops), unit="pct", dp=0, says="share of a quarter's paths made wrong that its ten largest commits hold, lowest")
put("top10.hi", max(tops), unit="pct", dp=0, says="the same, highest")

# ---- repair
for k in KINDS:
    e = S["repair"][A[k]]
    put(f"repair.{k}", e["repaired"]["est"], *ci(e["repaired"]), k=int(e["repaired"]["num"]), n=int(e["repaired"]["den"]), unit="pct", dp=0, says=f"stale {WORD[k]} that were put right by the end")
    put(f"repair.{k}.days", e["median_days_to_repair"], *e["median_ci"], dp=0, says=f"median days until stale {WORD[k]} were put right")

# ---- the rules for trusting a note
SLUG = {"never": "never", "age>7d": "age7", "age>30d": "age30", "age>90d": "age90", "age>180d": "age180", "touched": "touch", "touched-struct": "flag", "check-at-use": "every", "every-10-commits": "c10", "every-50-commits": "c50",
        "every-200-commits": "c200", "every-1-days": "day1", "every-7-days": "day7", "every-30-days": "day30", "ttl-7d": "ttl7", "ttl-30d": "ttl30d", "ttl-90d": "ttl90", "trigger+check": "anychange", "trigger-struct+check": "trigger"}
for k in KINDS:
    U = S["replay"][f"commits/{A[k]}"]
    put(f"uses.{k}", U["uses"], says=f"uses of {WORD[k]} replayed")
    for tag, e in (("use", U["stale_per_1000_uses"]), ("repo", U["stale_per_1000_uses_repository_weighted"])):
        put(f"exposed.{k}.{tag}", e["est"], *ci(e), dp=0 if k != "command" else 1, says=f"uses of stale {WORD[k]} per 1,000 uses, {'by use' if tag == 'use' else 'by project'}")
    put(f"exposed.{k}.effective", U["stale_use_concentration"]["effective_repositories"], says=f"effective number of projects behind the stale uses, {WORD[k]}")
    put(f"exposed.{k}.largest", U["stale_use_concentration"]["largest_share"], unit="pct", dp=0, says=f"share of the stale uses in the largest project, {WORD[k]}")
    for p, s in SLUG.items():
        P = U["policies"][p]
        for tag, end in (("use", ""), ("repo", "_repository_weighted")):
            says = f"{WORD[k]}, rule {p}, {'by use' if tag == 'use' else 'by project'}"
            a, f, c = P["recall" + end], P["false_alarm_rate" + end], P["checks_per_use" + end]
            put(f"{s}.{k}.caught.{tag}", a["est"], *ci(a), unit="pct", dp=0, says="stale uses caught: " + says)
            put(f"{s}.{k}.alarm.{tag}", f["est"], *ci(f), unit="pct", dp=0, says="uses of true statements flagged: " + says)
            put(f"{s}.{k}.checks.{tag}", 100 * c["est"], *(100 * x for x in c["ci"]), dp=1, says="checks per 100 uses: " + says)
    put(f"cost.{k}", S["check_cost"][k]["mean_milliseconds"], dp=1, says=f"mean milliseconds of one check on our computer, {WORD[k]}")
    # uses at which a rule without a check is wrong, per 1,000: stale and not flagged, or true and flagged
    st = U["stale_per_1000_uses"]["est"]
    for p, s in (("never", "never"), ("touched-struct", "flag"), ("age>30d", "age30"), ("age>7d", "age7")):
        P = U["policies"][p]
        put(f"harm.{s}.{k}", st * (1 - P["recall"]["est"]) + (1000 - st) * P["false_alarm_rate"]["est"], dp=0 if k != "command" else 1, says=f"uses per 1,000 at which the rule {p} is wrong, {WORD[k]}, by use")
D = S["replay"]["agent/agent/path"]["policies"]
for p, s in (("ttl-7d", "ttl7"), ("trigger-struct+check", "trigger")):
    put(f"{s}.path.checks.agentuse", 100 * D[p]["checks_per_use"]["est"], dp=1, says=f"checks per 100 uses when only commits with the mark of an agent count as uses, rule {p}")
SENS = {r["result"] + "|" + r["kind"]: r for r in read("sensitivity")["results"]}
x = {d["choice"][:3]: d for d in SENS["RQ4 checks per use, structural trigger minus 7-day time-to-live|path"]["differs_under"]}
for tag, s in (("agentuse", "S4a"), ("docs", "S13")):
    ratio(f"h4.{tag}", per100(x[s]), f"H4 by use under choice {s}", 1)
x = {d["choice"][:2]: d for d in SENS["RQ3 hazard ratio of repair against path claims|version"]["differs_under"]}
ratio("h3b.capped", x["S1"], "versions against paths, rate of repair, with at most 50 statements per project")
x = {d["choice"][:2]: d for d in SENS["RQ3 hazard ratio of repair against path claims|command"]["differs_under"]}
ratio("h3a.capped", x["S1"], "commands against paths, rate of repair, with at most 50 statements per project")
x = {d["choice"][:2]: d for d in SENS["RQ2 hazard ratio, README and CONTRIBUTING against instruction files|path"]["differs_under"]}
ratio("h2d.capped", x["S1"], "README and CONTRIBUTING against notes files, rate of going stale of paths, with at most 50 statements per project")
e = S["models"]["repair_kinds, inside repositories"]["hazard_ratio"]["command"]
ratio("h3a.inside", {"est": e["hr"], "ci": e["ci"]}, "commands against paths, rate of repair, inside projects")

# ---- what the second computation led to, and the second computation itself
DR = read("draws")
for tag in ("H2d", "H3a", "H3b"):
    e = DR["cap"]["study"][tag]
    lo, mid, hi = e["hazard_ratio_2.5_50_97.5"]
    way = "below" if tag == "H3b" else "above"
    put(f"lots.{tag.lower()}", e[f"draws_with_an_interval_{way}_1"], k=e[f"draws_with_an_interval_{way}_1"], n=e["draws"], says=f"{tag}: other lots of 50 statements per project under which the interval lies {way} 1")
    put(f"lots.{tag.lower()}.range", mid, lo, hi, dp=2, says=f"{tag}: middle of the ratios under these lots, and the range of the middle 95% of them")
for tag, part, w in (("old", "old statements", "paths written before 1 October 2025"), ("steady", "fixed panel", "projects with a notes file before 1 October 2025 and commits in all five quarters")):
    e = DR[part]["path"]
    for t, col in (("", "all"), (".inside", "inside repositories")):
        put(f"{tag}.path{t}", -e[col]["points_per_quarter"], *sorted(-c for c in e[col]["ci"]), dp=1, says=f"rise of the share corrected in the same commit, points per quarter{', inside projects' if t else ''}, {w}")
    put(f"{tag}.path.n", e["breaking_changes"], says=f"paths that a commit made wrong, {w}")
    for q in ("2025Q4", "2026Q4"):
        put(f"{tag}.path.y{q}", 1 - e["share_left_stale"][q], unit="pct", dp=0, says=f"paths corrected in the same commit, {q}, {w}")
RC, SF = read("recount"), read("same-files")["same_and_compared"]
put("recount.agree", RC["agree"], k=RC["agree"], n=RC["compared"], says="numbers of the study and of the second computation that agree within the limits of the comparing program")
put("recount.differ", RC["compared"] - RC["agree"], says="numbers that do not, each with its reason")
put("recount.same", SF["estimate"][0], k=SF["estimate"][0], n=SF["estimate"][1], says="estimates of the study's program on the recount's files that are the recount's to the last printed digit")

rob = [r["robust"] for r in SENS.values()]
put("choices.robust", sum(rob), k=sum(rob), n=len(rob), says="results that keep direction and conclusion under every choice")

# ---- labels, the second program, the controls
L = {"new": read("labels-held-out"), "first": read("labels-first")}
def wilson(k, n, z=1.959964):
    m, r = (k + z * z / 2) / (n + z * z), z * (k * (n - k) / n + z * z / 4) ** .5 / (n + z * z)
    return m - r, m + r
def share(name, k, n, says, w=None):
    put(name, k / n, *(w or ()), k=k, n=n, unit="pct", dp=0, says=says)
total = {}
for p, x in L.items():
    for k in KINDS:
        c = x["resolved"]["claims"][f"{k}/false"]["verdict_confirmed"]
        t = x["resolved"]["claims"][f"{k}/true"]["verdict_confirmed"]
        e = (x.get("audited") or x["resolved"])["events"][k]["real"]
        for tag, y, w in (("false", c, "called false when written, and false"), ("true", t, "called true when written, and true"), ("event", e, "said to have gone stale, and confirmed")):
            share(f"lab.{p}.{k}.{tag}", y["k"], y["n"], f"{WORD[k]} {w}, {p} packet", y["wilson95"])
            total.setdefault((p, tag), [0, 0])
            total[p, tag] = [total[p, tag][0] + y["k"], total[p, tag][1] + y["n"]]
for (p, tag), (k, n) in total.items():
    share(f"lab.{p}.{tag}", k, n, f"all kinds, {tag}, {p} packet", wilson(k, n))
for k in KINDS:
    a, b = (R.values[f"lab.{p}.{k}.event"] for p in ("first", "new"))
    share(f"lab.both.{k}.event", a["k"] + b["k"], a["n"] + b["n"], f"{WORD[k]} said to have gone stale, and confirmed, both packets", wilson(a["k"] + b["k"], a["n"] + b["n"]))
docs = read("labels-docs")["resolved"]["events"]
docs = next(v for v in docs.values() if "real" in v)["real"]
share("lab.docs.event", docs["k"], docs["n"], "paths of README and CONTRIBUTING said to have gone stale, and confirmed", docs["wilson95"])
M = read("settled")["breaking_changes"]
for k in ("all", *KINDS):
    for tag, w in (("stale", "left stale"), ("once", "corrected")):
        x = M[f"{w}/{k}"]
        for part, y in (("settled", x["settled"]), ("against", x["contradicted_of_settled"])):
            put(f"second.{tag}.{k}.{part}", y["share"], *y["wilson95"], k=y["k"], n=y["n"], unit="pct", dp=1 if part == "against" else 0, says=f"second program, changes called {w}, {k}: {part}")
C = read("controls")
n1 = C["N1 claims that cannot break"]
put("n1", n1["went_stale"] / n1["claims"], k=n1["went_stale"], n=n1["claims"], unit="pct", dp=2, says="statements that cannot break, and are said to have gone stale")
p1 = next(v for n, v in C.items() if n.startswith("P1"))
put("p1.found", p1["found"], n=p1["published_claims"], unit="pct", dp=1, says="published statements that our replication finds")
put("p1.same", p1["same_outcome"], unit="pct", dp=1, says="of these, with the same outcome")
put("factor", max(v["factor_on_standard_errors_for_5_percent"] for n, v in C.items() if "factor_on_standard_errors_for_5_percent" in v), dp=2, says="factor by which the intervals of rate ratios are widened")
fc = read("forecast")
for i, r in enumerate(fc["readers"].values(), 1):
    put(f"fore.r{i}", r["right"], k=r["right"], n=sum(r.values()), says=f"questions that reader {i} had right")
seen = [sum(m == "right" for m in q["marks"].values()) for q in fc["questions"].values()]
put("fore.both", sum(s == 2 for s in seen), k=sum(s == 2 for s in seen), n=len(seen), says="questions that both readers had right")
put("fore.none", sum(s == 0 for s in seen), k=sum(s == 0 for s in seen), n=len(seen), says="questions that neither reader had right")
put("fore.guess", fc["guessing"], dp=1, says="questions that guessing would have got right on average")
o = read("taken-out")
put("lot.found", o["target_found_at_the_commit"] / o["drawn"], k=o["target_found_at_the_commit"], n=o["drawn"], unit="pct", dp=0, says="paths taken out while true, drawn by lot, whose target could be found")
for d in (7, 30):
    e = o[f"gone_after_{d}_days"]
    put(f"lot.d{d}", e["est"], *e["ci"], k=e["k"], n=e["n"], unit="pct", dp=1, says=f"of these, target gone {d} days later")
N = [v for v in V["numbers"].values()]
put("levels.open", sum(v["verdict"] == "not established" for v in N), k=sum(v["verdict"] == "not established" for v in N), n=len(N), says="numbers without a null value that are not established")
put("named.differ", sum(r["differs"] for r in read("named")["results"]), k=sum(r["differs"] for r in read("named")["results"]), n=len(read("named")["results"]), says="results that differ without the statements written before their file was a notes file")
e1 = read("robust")["summary"]["E1"]
put("e1.change", len(set(e1["direction"]) | set(e1["significance"])), n=e1["results"], k=len(set(e1["direction"]) | set(e1["significance"])), says="results whose direction or conclusion changes under the measured label error")

# ---- what the sentences need beside these
MISSES = (("ttl7", "ttl-7d"), ("ttl30d", "ttl-30d"), ("age30", "age>30d"), ("c50", "every-50-commits"), ("flag", "touched-struct"), ("trigger", "trigger-struct+check"))
for k in KINDS:
    U = S["replay"][f"commits/{A[k]}"]["policies"]
    for s, name in MISSES:
        for tag, end in (("use", ""), ("repo", "_repository_weighted")):
            e = U[name]["recall" + end]
            put(f"{s}.{k}.missed.{tag}", 1 - e["est"], 1 - e["ci"][1], 1 - e["ci"][0], unit="pct", dp=0, says=f"stale uses not caught: {WORD[k]}, rule {name}, {'by use' if tag == 'use' else 'by project'}")
    e = S["repair"][A[k]]["repaired"]
    put(f"unrepaired.{k}", 1 - e["est"], 1 - e["ci"][1], 1 - e["ci"][0], k=int(e["den"]) - int(e["num"]), n=int(e["den"]), unit="pct", dp=0, says=f"stale {WORD[k]} that were not put right by the end")
    y = H["kinds"][k]["365"]
    put(f"year.{k}.followed", y["followed_that_long"], n=S["decay"][A[k]]["claims"], k=y["followed_that_long"], says=f"{WORD[k]} followed for a full year")
    put(f"year.{k}.groups", y["repositories_followed_that_long"], says=f"projects with {WORD[k]} followed for a full year")
for p, x in L.items():                                                        # what the statements called false when written were instead
    y = [x["resolved"]["claims"][f"{k}/false"]["labels"] for k in KINDS]
    rest = sum(sum(v.values()) - v.get("false", 0) for v in y)
    share(f"lab.{p}.noclaim", sum(v.get("not_claim", 0) for v in y), rest, f"called false when written and not false: no statement about the project, {p} packet")
y = sum(L["new"]["resolved"]["claims"][f"{k}/false"]["labels"].get("true", 0) for k in KINDS)
put("lab.new.wastrue", y, k=y, n=R.values["lab.new.false"]["n"], says="called false when written, and true by the labels, new packet")
lost = [L[p]["resolved"]["missed_staleness"]["path"]["strata"]["changed"] for p in L]      # the two labels behind the corrected share of false paths
put("missed.path", sum(x["false"] for x in lost), k=sum(x["false"] for x in lost), n=sum(x["labelled"] for x in lost), says="paths that the program still calls true, with a change since, that the models call false")
HEAD = S["cross_section_corrected"]["path"]["est"]
put("missed.path.weight", sum(x["false"] for x in lost) * (HEAD - one["lowest"]) / HEAD, unit="pct", dp=0, says="part of the corrected share of false paths that rests on these labels")
n = [x for x in read("robust")["summary"].items()]
for e, x in n:
    put(f"scenario.{e}", len(set(x["direction"]) | set(x["significance"])), k=len(set(x["direction"]) | set(x["significance"])), n=x["results"], says=f"results whose direction or conclusion changes under scenario {e}")
    put(f"scenario.{e}.moves", len(x["size"]), k=len(x["size"]), n=x["results"], says=f"results that move by more than a tenth under scenario {e}")

TWO = read("sensitivity")["table"]
for k in KINDS:                                                               # the rate of 2026 in each sample alone
    for s, col in (("cohort", "S2a the published cohort alone"), ("fresh", "S2b the fresh sample alone")):
        e = TWO[col]["RQ2 gone stale per 100 claim-months, 2026"][k]
        put(f"rate26.{k}.{s}", e["est"], *e["ci"], dp=2, says=f"{WORD[k]} gone stale per 100 statement-months in 2026, {s} sample alone")

# ---- the full version
PER = read("period")
for k in KINDS:
    q = S["breaking_changes"][A[k]]["by_quarter"]
    tr = S["breaking_changes"][A[k]]["trend_of_share_left_stale"]
    for y in ("2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4"):
        e = q[y]["breaking_changes_per_100_claim_months"]
        put(f"breaks.{k}.y{y}", e["est"], *ci(e), dp=2, says=f"{WORD[k]} that a commit made wrong, corrected at once or not, per 100 statement-months, {y}")
        for g, day in (("same", "in the breaking commit"), ("d7", "within 7 days"), ("d30", "within 30 days"), ("d60", "within 60 days")):
            z = tr[f"not corrected {day}"]["share_left_stale"][y]
            put(f"intime.{k}.{g}.y{y}", 1 - z["crude"], n=z["breaking_changes"], unit="pct", dp=0, says=f"{WORD[k]} made wrong and corrected {day.replace('breaking', 'same')}, {y}")
        for s, name in (("cohort", "cohort"), ("fresh", "fresh sample")):
            z = PER[f"{name}, {A[k]}"].get(y) or {}
            if z.get("breaking_changes"):
                put(f"rise.{k}.{s}.y{y}", 1 - z["share_left_stale"], *(1 - c for c in reversed(z["ci"])), n=z["breaking_changes"], unit="pct", dp=0, says=f"{WORD[k]} made wrong and corrected in the same commit, {y}, {s} sample alone")
    how, n = S["repair"][A[k]]["how"], S["repair"][A[k]]["events"]
    for r, w in (("removed", "the line was changed or taken out"), ("target_restored", "what it names came back"), ("merged", "this copy went, another note still says it"), ("still_false", "still there and wrong at the end")):
        put(f"route.{k}.{r}", how[r] / n, k=how[r], n=n, unit="pct", dp=0, says=f"stale {WORD[k]}: {w}")
    b, c = S["born"][A[k]]["flagged_false_of_checkable"], S["born_corrected"][k]
    put(f"born.{k}.raw", b["est"], *ci(b), unit="pct", dp=1, says=f"{WORD[k]} that the program calls false when written, of those it can check")
    put(f"born.{k}.fixed", c["est"], *c["ci"], unit="pct", dp=1, says=f"{WORD[k]} that are false when written, corrected with the labels")
    d = S["decay_corrected"][k]
    real = d["events_seen"] * d["share_real"]
    put(f"undetected.{k}", d["events_missed_estimated"] / (d["events_missed_estimated"] + real), unit="pct", dp=0, says=f"stale {WORD[k]} that the program misses, as the labels estimate it")
    put(f"real.{k}", d["share_real"], unit="pct", dp=0, says=f"stale {WORD[k]} that are real, all packets together")
put("born.path.without1", S["one_label_out"]["share false when written"]["path"]["lowest"], unit="pct", dp=1, says="corrected share of paths false when written, without the one label that moves it most")
for p, x in L.items():
    for tag, key_ in (("claims", "claims_label_4_categories"), ("still", "still_label_4_categories"), ("events", "events_3_categories")):
        a = x["agreement"][key_]
        put(f"agree.{p}.{tag}", a["agreement"], n=a["n"], unit="pct", dp=0, says=f"same answer in both passes, {tag}, {p} packet")
        put(f"kappa.{p}.{tag}", a["kappa"], *a["ci95"], dp=2, says=f"Cohen's kappa of the two passes, {tag}, {p} packet")
for k in KINDS:
    c = C[f"N2 shuffled dates, {k}"]
    put(f"n2.{k}", -c["mean_slope"], *sorted(-v for v in c["middle_95"]), dp=1, says=f"rise per quarter inside projects when the dates are dealt out by lot, middle 95%, {WORD[k]}")
for t_, n in (("n3", "N3 repositories split by a coin"), ("n4", "N4 claims split by a coin per folder")):
    put(t_, C[n]["share_with_p_below_0.05"], unit="pct", dp=1, says=f"random halves that differ at the 5% level, {t_.upper()}")
n5 = [v["share_with_p_below_0.05"] for v in C["N5 the coin splits for the bootstrap"].values() if isinstance(v, dict)]
put("n5.lo", min(n5), unit="pct", dp=1, says="N5, lowest share of random halves that differ at the 5% level")
put("n5.hi", max(n5), unit="pct", dp=1, says="N5, highest share")
e = T[key("H2d")]["under"]["E1"][0]
put("h2d.e1", e["est"], *e["ci"], dp=2, says="README and CONTRIBUTING against notes files under the measured label error")

# ---- figures
g = read("groups")
dealt = [d for d in g["dealt"].values()]
put("deal.repos", g["repositories"], says="projects in the test that deals the outcomes out by lot")
put("deal.bad", sum(len(d["changed_without_a_reason"]) for d in dealt), k=sum(len(d["changed_without_a_reason"]) for d in dealt), n=sum(d["group_sizes_compared"] for d in dealt), says="group sizes that changed without a listed reason")

panels = []
for tag, end, name in (("use", "", "Counted by use"), ("repo", "_repository_weighted", "Counted by project")):
    U = S["replay"]["commits/agent/path"]
    pts = []
    for p, label in (("ttl-90d", "after 90 days"), ("ttl-30d", "after 30 days"), ("ttl-7d", "after 7 days"), ("trigger-struct+check", "after a change")):
        a, c = U["policies"][p]["recall" + end], U["policies"][p]["checks_per_use" + end]
        e = {"label": label, "x": 100 * c["est"], "v": 100 * (1 - a["est"]), "s": 1}
        pts.append(e | ({"exact": "holds by construction: the check defines what is stale"} if a["est"] == 1 else {"lo": 100 * (1 - a["ci"][1]), "hi": 100 * (1 - a["ci"][0])}))
    pts.insert(0, {"label": "never", "x": 0.0, "v": 100.0, "s": 1, "exact": "holds by construction: nothing is checked"})
    panels.append({"name": name, "n_text": f"{U['stale_uses']:,} stale of {U['uses']:,} uses" if tag == "use" else f"{U['repositories_with_stale_uses']:,} projects with a stale use, of {U['repositories']:,}", "points": pts})
R.figure("rules", {"x": {"min": 0, "max": 15, "ticks": [0, 5, 10, 15], "label": "checks per 100 uses of a path"}, "y": {"min": 0, "max": 100, "ticks": [0, 25, 50, 75, 100], "tick_unit": "%", "label": "stale uses not caught"}, "panels": panels})

TAB = read("sensitivity")["table"]
SHOWN = (("RQ2 hazard ratio against path claims", "version", 1, {"scale": "log", "min": 0.8, "max": 16, "ticks": [1, 2, 5, 10], "label": "ratio, log scale", "ref": {"v": 1, "label": "same rate"}}, "Going stale", 3),
         ("RQ3 trend of the share left stale, points per quarter (not corrected in the breaking commit)", "path", -1, {"min": -15, "max": 25, "ticks": [0, 10, 20], "label": "points per quarter", "ref": {"v": 0, "label": "no rise"}}, "Correction", 1),
         ("RQ4 checks per use, structural trigger minus 7-day time-to-live", "path", 100, {"min": -4, "max": 4, "ticks": [-4, -2, 0, 2, 4], "label": "per 100 uses", "ref": {"v": 2, "label": "margin"}}, "Price", 1))
NICE = {"main analysis": "Main analysis", "by repository": "Every project weighs the same", "inside repositories": "Inside projects", "S1": "At most 50 per project and kind", "S2a": "First sample alone", "S2b": "Second sample alone", "S2c": "Pilot data added",
        "S3a": "Copies: from 60% alike", "S3b": "Copies: from 95% alike", "S3c": "Copies kept", "S4a": "Uses: commits with an agent's mark", "S4b": "Uses: those and robots", "S4c": "Uses: 20 moments spread in time", "S5a": "Not checkable any more = stale", "S5b": "Not checkable any more = taken out",
        "S6": "Only exact matches", "S7": "Without directory trees", "S9": "Followed for 90 days or more", "S10": "Without generated notes", "S13": "README and CONTRIBUTING replayed", "S14": "Only files that still exist", "S15": "End of a note is no repair", "S16": "Found only elsewhere = stale",
        "S17a": "1 day allowed for the correction", "S17b": "7 days allowed", "S17c": "30 days allowed", "S17d": "60 days allowed"}
NICE = {k: v.replace("Pilot data", "Trial data").replace("End of a note is no repair", "End of a note is no correction").replace("Found only elsewhere", "Found only elsewhere") for k, v in NICE.items()}
N = read("counts")["choices"]
followed = lambda tag: N[tag if tag in N else "main"]["doc/path" if tag == "S13" else "agent/path"]["true_when_written"]      # a choice that is not in this list changes no selection: it weighs, or looks at, the same statements another way
rows = []
for c, cells in TAB.items():
    tag = c if c in NICE else c.split()[0]
    est = []
    for res, k, m, *_ in SHOWN:
        e = (cells.get(res) or {}).get(k)
        est.append({"v": m * e["est"], "lo": min(m * v for v in e["ci"]), "hi": max(m * v for v in e["ci"])} if e else None)
    if tag in NICE and any(est):
        rows.append({"label": NICE[tag], "n": followed(tag), "est": est} | ({"main": True} if c == "main analysis" else {}))
one_day = TAB["S17a one day allowed for the correction"]["RQ3 trend of the share left stale, points per quarter (not corrected in the breaking commit)"]["path"]
put("slope.path.d1", -one_day["est"], *sorted(-c for c in one_day["ci"]), dp=1, says="rise of the share corrected within one day, points per quarter, file paths")
# the rise inside the same projects, each way in which we computed it: the choices that weaken it are among them
IN, MS_, PL_ = "adjusted_for_claim_age, inside repositories", read("merge-style")["both"], read("placebo")
at = next(i for i, r in enumerate(rows) if r["label"] == "Inside projects") + 1
extra = []
def inside(label, n, slope, c):
    extra.append({"label": "Inside projects: " + label, "n": n, "est": [None, {"v": slope, "lo": min(c), "hi": max(c)}, None]})
# the number beside a row is the number of broken paths that its own slope is fitted on, read beside that slope; claims.row_counts looks for each one again
for s, w in (("cohort", "first sample"), ("fresh", "second sample")):
    G_ = read("graces")["samples"][s]["path"]
    for day, dw in (("in the breaking commit", ""), ("within 7 days", ", 7 days allowed"), ("within 30 days", ", 30 days allowed"), ("within 60 days", ", 60 days allowed")):
        e = G_[f"not corrected {day}"][IN]
        inside(w + dw, G_[f"not corrected {day}"]["breaking_changes"], -e["points_per_quarter"], [-x for x in e["ci"]])
for g, w in (("direct", "single direct commits"), ("numbered", "commits with a pull-request number"), ("merge", "merge commits")):
    e = MS_["within"][g]["slopes"]["inside projects"]
    inside(w, MS_["within"][g]["slopes"]["n"], e["points_per_quarter"], e["ci"])
e = MS_["with_indicators_for_the_style"]["inside projects"]
inside("kind of commit held in the model", MS_["statements"], e["points_per_quarter"], e["ci"])
e = PL_["A1 second forms"]["broken statements whose note was edited in the commit"]["among_those"]["slopes"]["corrected"]["inside projects"]
inside("commits that edited the note", PL_["A1 second forms"]["broken statements whose note was edited in the commit"]["among_those"]["slopes"]["corrected"]["n"], e["points_per_quarter"], e["ci"])
for part, w in (("old statements", "written before October 2025"), ("fixed panel", "one fixed set of projects")):
    n_, e = read("draws")[part]["path"]["breaking_changes"], read("draws")[part]["path"]["inside repositories"]
    inside(w, n_, -e["points_per_quarter"], [-x for x in e["ci"]])
e = read("repaired-main")["results"]["RQ3 trend of the share left stale, points per quarter (not corrected in the breaking commit, inside repositories)"]["path"]["repaired"]
inside("repaired program", sum(q["repaired"]["n"] for q in read("repaired-main")["corrected in the same commit"]["path"].values()), -e["est"], [-x for x in e["ci"]])
rows[at:at] = extra
rest = [r["est"][1] for r in rows if r["est"][1] and not r["label"].startswith("Inside projects: ")]
put("choice.rise.rest", min(e["lo"] for e in rest), dp=1, says="lowest end of an interval of the rise among the choices without the rows inside projects that follow the first")
put("choice.inside.n", 1 + len(extra), says="rows for the rise inside projects in the figure of choices")
put("choice.inside.open", sum(r["est"][1]["lo"] <= 0 for r in extra), k=sum(r["est"][1]["lo"] <= 0 for r in extra), n=1 + len(extra), says="of these, rows whose interval includes zero")
main_row = next(r for r in rows if r.get("main"))
same = [r for r in rows if r is not main_row and all(e is None or f"{e['v']:.1f}" == f"{m['v']:.1f}" for e, m in zip(r["est"], main_row["est"]))]      # a rule, not a choice: what shows the main analysis again is not drawn
put("choice.same", len(same), says="choices that give the main analysis again to the last printed digit in each panel, and are not drawn")
drawn = [r for r in rows if not any(r is x for x in same)]
HEADS = {"": ["Main analysis"],
         "How much each project weighs": ["Every project weighs the same", "Inside projects", "At most 50 per project and kind"],
         "Which statements": ["First sample alone", "Second sample alone", "Trial data added", "Copies kept", "Without directory trees", "Without generated notes", "Followed for 90 days or more", "Only files that still exist", "README and CONTRIBUTING replayed"],
         "What counts as stale": ["Not checkable any more = stale", "Only exact matches", "Found only elsewhere = stale"],
         "What counts as a use": ["Uses: commits with an agent's mark", "Uses: 20 moments spread in time"],
         "Days allowed for the correction": ["1 day allowed for the correction", "7 days allowed", "30 days allowed", "60 days allowed"],
         "Inside projects, computed in other ways": [r["label"] for r in extra]}      # the order of the figure only: which rows there are is settled above
by = {r["label"]: r for r in drawn}
assert sorted(by) == sorted(x for v in HEADS.values() for x in v), set(by) ^ {x for v in HEADS.values() for x in v}
short = lambda x: x[0].upper() + x[1:] if (x := re.sub(r"^(Inside projects|Uses): | allowed for the correction$| allowed$", "", x)) else x
grouped = [q for g, v in HEADS.items() for q in ([{"group": g, "label": ""}] if g else []) + [by[x] | ({"show": short(x)} if g.startswith(("What counts as a use", "Days", "Inside")) else {}) for x in v]]
R.figure("choices", {"value": {"dp": 1}, "n_label": "paths", "panels": [{"name": n, "s": s, "x": x} for _, _, _, x, n, s in SHOWN], "rows": grouped})
for i, name in enumerate(("faster", "rise", "h4")):
    got = [r["est"][i] for r in rows if r["est"][i]]
    put(f"choice.{name}.n", sum(1 for r in drawn if r["est"][i]), says=f"choices computed for the panel {SHOWN[i][4].lower()}")
    put(f"choice.{name}.lowest", min(e["lo"] for e in got), dp=1, says="lowest end of an interval among the choices")
    put(f"choice.{name}.highest", max(e["hi"] for e in got), dp=1, says="highest end of an interval among the choices")

# ---- the looks after review 3 (LOOKS-AFTER-REVIEW-3.md), and the repaired program
QS = ("2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4")
SIDE = (("", "both", "both samples"), (".cohort", "cohort", "first sample alone"), (".fresh", "fresh", "second sample alone"))
ends = lambda e, m=1: tuple(sorted(m * x for x in e["ci"]))
CO = read("counts3")
hold = CO["projects_that_hold_a_followed_statement"]
assert sum(CO["statements"].values()) == R.values["n.statements"]["v"]
put("n.holding", hold["any kind"], says="projects that hold a followed statement")
put("n.beyond.projects", CO["notes_files_beyond_the_cap"]["projects"], says="projects with notes files beyond the limit")
for k in KINDS:                                                               # raw counts, not the one-year estimate
    n, d = S["breaking_changes"][A[k]]["all"]["not_counted_the_note_ended_in_that_commit"], S["decay"][A[k]]["claims"]
    put(f"ended.{k}", n / d, k=n, n=d, unit="pct", dp=1, says=f"followed {WORD[k]} that left with the whole note, in the commit that would have made them wrong")
    e = S["repair"][A[k]]["repaired_not_counting_whole_file_deletions"]
    put(f"unrepaired.{k}.strict", 1 - e["est"], 1 - e["ci"][1], 1 - e["ci"][0], k=int(e["den"]) - int(e["num"]), n=int(e["den"]), unit="pct", dp=0, says=f"stale {WORD[k]} not put right by the end, if the end of the whole note is no repair")
PL, MS, SC, CR = read("placebo"), read("merge-style"), read("scales"), read("corrections")
for tag, s, w in SIDE:
    c = PL["A1"][s]
    for what in ("corrected", "placebo", "difference"):
        for t_, col in (("", "all projects"), (".inside", "inside projects")):
            e = c["slopes"][what][col]
            put(f"plac.{what}{t_}{tag}", e["points_per_quarter"], *ends(e), dp=1, says=f"look A1, {what}, points per quarter{', inside projects' if t_ else ''}, {w}")
    put(f"plac.outcome{tag}", int(c["outcome"] == "stands"), says=f"look A1 stands by the rule stamped before it, {w}: 1 yes")
    for name, key_ in (("corr", "broken paths corrected in the same commit"), ("gone", "unbroken paths of the same notes that vanish"), ("every", "all commits that edit a followed note"), ("brk", "breaking commits, with a partner, that edit a note"), ("like", "similar commits that break nothing and edit a note")):
        z = SC[s][key_]
        for q in QS:
            e = z["by_quarter"][q]
            put(f"scale.{name}.y{q}{tag}", e["est"], *e["ci"], n=e["n"], unit="pct", dp=1 if name in ("gone", "every") else 0, says=f"{key_}, {q}, {w}")
        for m, u in (("points", 1), ("ratio", 1), ("odds_ratio", 1)):
            e = z["first_to_last"][m]
            put(f"scale.{name}.{m}{tag}", e["est"], *e["ci"], dp=1, says=f"{key_}: last quarter against the first, {m}, {w}")
    x = MS[s]
    for g, key_ in (("direct", "direct"), ("numbered", "numbered"), ("merge", "merge")):
        z = x["within"][key_]
        for t_, col in (("", "all projects"), (".inside", "inside projects")):
            e = z["slopes"][col]
            put(f"style.{g}{t_}{tag}", e["points_per_quarter"], *ends(e), dp=1, says=f"rise of the share corrected in the same commit among {g} commits, points per quarter{', inside projects' if t_ else ''}, {w}")
        for q in QS:
            e = z["by_quarter"][q]
            put(f"style.{g}.y{q}{tag}", e["corrected"], n=e["n"], unit="pct", dp=0, says=f"broken paths corrected in the same commit, {g} commits, {q}, {w}")
            put(f"style.mix.{g}.y{q}{tag}", x["mix_of_statements"][q][g], unit="pct", dp=0, says=f"broken paths whose commit is {g}, {q}, {w}")
for t_, col in (("", "all projects"), (".inside", "inside projects")):
    e = MS["both"]["with_indicators_for_the_style"][col]
    put(f"style.held{t_}", e["points_per_quarter"], *ends(e), dp=1, says=f"the rise with the style of the commit in the model, points per quarter{', inside projects' if t_ else ''}")
E2 = PL["A1 second forms"]["broken statements whose note was edited in the commit"]
for q in QS:
    e = E2["share_edited"][q]
    put(f"plac.edited.y{q}", e["edited"], n=e["n"], unit="pct", dp=0, says=f"broken paths whose note the breaking commit edited at all, {q}")
    e = E2["among_those"]["by_quarter"][q]
    put(f"plac.among.y{q}", e["corrected"], n=e["n"], unit="pct", dp=0, says=f"of these, with an unbroken path in the same note, corrected in the same commit, {q}")
for what in ("corrected", "difference"):
    e = E2["among_those"]["slopes"][what]["inside projects"]
    put(f"plac.among.{what}.inside", e["points_per_quarter"], *ends(e), dp=1, says=f"among commits that edited the note: {what}, points per quarter, inside projects, both samples")
put("style.commits", MS["both"]["commits"], says="breaking commits whose style was asked")
put("style.stayed", MS["both"]["share_if_the_mix_had_stayed"]["2026Q4"], unit="pct", dp=0, says="broken paths corrected in the same commit in the last quarter if the mix of styles had stayed that of the first")
put("style.gone", MS["both"]["commits_gone"], says="of these, no longer there")
put("plac.without", PL["A1"]["both"]["without_an_unbroken_neighbour"], says="broken paths without an unbroken path in the same note")
sd = SC["with and without a partner"]
put("partner.asked", read("similar-commits")["asked"], says="breaking commits for which a similar commit was sought")
assert sum(d["commits"] for d in sd.values()) + 1 == R.values["partner.asked"]["v"]     # one got no answer from GitHub
for tag, key_ in (("yes", "with a partner"), ("no", "without a partner")):
    put(f"partner.{tag}", sd[key_]["commits"], says=f"breaking commits {key_}")
    put(f"partner.{tag}.files", sd[key_]["files_changed"]["median"], dp=0, says=f"median number of changed files, breaking commits {key_}")
    put(f"partner.{tag}.before", sd[key_]["ancestors_in_the_same_quarter_median"], dp=0, says=f"median number of the 30 commits before that lie in the same quarter, breaking commits {key_}")
    for q in (QS[0], QS[-1]):
        e = sd[key_]["edits_a_note"][q]
        put(f"partner.{tag}.y{q}", e["k"] / e["n"], k=e["k"], n=e["n"], unit="pct", dp=0, says=f"breaking commits {key_} that edit a note, {q}")
for q in QS:
    e = PL["A4"]["both"][q]
    put(f"ends.low.y{q}", e["ended_as_not_corrected"], unit="pct", dp=0, says=f"broken paths corrected in the same commit, {q}, if notes that ended there count as not corrected")
    put(f"ends.high.y{q}", e["ended_as_corrected"], unit="pct", dp=0, says=f"the same, {q}, if they count as corrected")
# the labels on corrections
e = CR["corrections"]["all"]["put_right"]
put("fix.all", e["share"], *e["ci"], k=e["k"], n=e["n"], unit="pct", dp=0, says="corrections that the labels call put right, exact interval")
put("fix.agree", CR["agreement"]["same_answer"], k=CR["agreement"]["same_answer"], n=CR["agreement"]["items"], says="items of the packet on corrections with the same answer in both passes")
put("fix.kappa", CR["agreement"]["kappa_on_corrections"], dp=2, says="Cohen's kappa of the two passes on the corrections alone")
e = CR["controls"]["other_reason"]
put("fix.controls", e["share"], *e["ci"], k=e["k"], n=e["n"], unit="pct", dp=0, says="controls that the labels call left for another reason")
put("fix.still", CR["corrections"]["all"]["still_wrong"]["k"], says="corrections that the labels call still wrong")
put("fix.other", CR["corrections"]["all"]["other_reason"]["k"], says="corrections that the labels call removed for another reason")
e = CR["each_pass_alone"]["A"]
put("fix.first", e["put_right"] / e["of"], k=e["put_right"], n=e["of"], unit="pct", dp=0, says="corrections that the first pass alone, by a model that did not work on the program, calls put right")
u, z = CR["if_every_unsure_item_were_not_put_right"], [CR["corrections"][q]["put_right"] for q in QS]
put("fix.q.lo", min(x["k"] for x in z), n=z[0]["n"], k=min(x["k"] for x in z), says="put right per quarter, lowest")
put("fix.q.hi", max(x["k"] for x in z), n=z[0]["n"], k=max(x["k"] for x in z), says="put right per quarter, highest")
put("fix.q.end", min(x["ci"][0] for x in z), unit="pct", dp=0, says="lowest end of an exact interval of a quarter")
put("fix.unsure.lo", min(x["k"] for x in u.values()), n=z[0]["n"], k=min(x["k"] for x in u.values()), says="the same with every unsure answer counted against us, lowest")
put("fix.unsure.hi", max(x["k"] for x in u.values()), n=z[0]["n"], k=max(x["k"] for x in u.values()), says="the same, highest")
e = CR["share_by_the_labels"]["rise_first_to_last_quarter"]
put("fix.rise", 100 * e["by_labels"], *(100 * c for c in e["ci"]), dp=0, says="rise of the share corrected from the first to the last quarter, with the labels, points")
# the repaired program beside the plan's
RM, RP = read("repaired-main"), read("repairs")
MAINS = (("rate26", "RQ2 gone stale per 100 claim-months, 2026", 1, 2), ("once", "RQ3 share corrected in the breaking commit", 100, 0), ("slope", "RQ3 trend of the share left stale, points per quarter (not corrected in the breaking commit)", -1, 1), ("slopein", "RQ3 trend of the share left stale, points per quarter (not corrected in the breaking commit, inside repositories)", -1, 1),
         ("repair", "RQ3 share of stale claims repaired", 100, 0), ("early", "RQ2 hazard ratio, first 30 days against days 31 to 180", 1, 1), ("against", "RQ2 hazard ratio against path claims", 1, 2), ("docs", "RQ2 hazard ratio, README and CONTRIBUTING against instruction files", 1, 2), ("putright", "RQ3 hazard ratio of repair against path claims", 1, 2), ("exposed", "RQ4 stale uses per 1,000", 1, 1), ("price", "RQ4 checks per use, structural trigger minus 7-day time-to-live", 100, 1),
         ("pricerepo", "RQ4 checks per use, structural trigger minus 7-day time-to-live, by repository", 100, 1), ("ttl30", "RQ4 recall, 30-day time-to-live", 100, 0), ("flag", "RQ4 recall, structural touch", 100, 0))
def two(name, d, m, dp, says):
    for n, tag in (("plan", ""), ("repaired", ".fixed")):
        put(f"rep.{name}{tag}", m * d[n]["est"], *(sorted(m * c for c in d[n]["ci"]) if d[n].get("ci") else ()), dp=dp, says=f"{says}, {'the program of the plan' if n == 'plan' else 'the repaired program'}")
for name, key_, m, dp in MAINS:
    for k, d in RM["results"][key_].items():
        two(f"{name}.{k}", d, m, dp, f"{key_}, {k}")
for k in KINDS:
    two(f"year.{k}", RM["still wrong after a year"][k], 100, 1, f"{WORD[k]} wrong and still there after a year, percent")
    for q in (QS[0], QS[-1]):
        two(f"rise.{k}.y{q}", RM["corrected in the same commit"][k][q], 100, 0, f"{WORD[k]} corrected in the same commit, {q}, percent")
    two(f"stale.{k}", {n: {"est": v} for n, v in RM["gone stale"][k].items()}, 1, 0, f"{WORD[k]} gone stale")
for i, want in (("1", "1: corrected, now stale"), ("2", "2: not checkable, now stale"), ("3", "3: broken, now still opens through a link")):
    put(f"rep.n{i}", RP[i]["changed"][want], says=f"statements that repair {i} changes: {want[3:]}")
put("rep.n2b", RP["2"]["changed"]["2: left the note, now broken by that commit"], says="statements that repair 2 calls broken in the commit in which they left the note")
vs = RP["verdicts"]
put("rep.same", sum(v["plan's program"] == v["repaired"] for v in vs.values()), n=len(vs), k=sum(v["plan's program"] == v["repaired"] for v in vs.values()), says="answers of the plan's program of verdicts that are the same on the repaired records")
h2 = RP["notes_on_the_verdicts"][next(n for n in vs if n.startswith("H2d"))]
for w, tag in (("plan's program", ""), ("repaired", ".fixed")):
    put(f"rep.h2d.alike{tag}", sum(x.endswith(": alike") for x in h2[w]), says=f"projects without any one of which H2d is alike, {w}")
e, = RP["changed_by_the_measured_label_error"]["repaired"]
assert "within 60 days, inside repositories" in e["result"] and e["kind"] == "path" and not RP["changed_by_the_measured_label_error"]["plan's program"]
put("rep.sixty.fixed", -e["est"], *sorted(-c for c in e["ci"]), dp=1, says="rise inside projects with 60 days allowed, repaired program, points per quarter")
put("rep.sixty.error", -sum(e["with_the_error"]) / 2, *sorted(-c for c in e["with_the_error"]), dp=1, says="the same with the measured label error put in, middle of the interval")
# small looks
SM = read("small")
D1 = SM["D1: a match elsewhere counts as gone"]
S16 = next(v for k, v in D1.items() if k.startswith("S16"))
for k in ("path", "command"):
    e = S16["RQ2 gone stale per 100 claim-months, 2026"][k]
    put(f"strict.rate26.{k}", e["est"], *e["ci"], dp=2, says=f"{WORD[k]} gone stale per 100 statement-months in 2026 if a match elsewhere counts as gone")
    e = S16["RQ3 share corrected in the breaking commit"][k]
    put(f"strict.once.{k}", e["est"], *e["ci"], unit="pct", dp=0, says=f"{WORD[k]} corrected in the same commit if a match elsewhere counts as gone")
D2, D4 = SM["D2"], SM["D4"]
put("notice.one", D2["one commit back"]["ms_median"], dp=1, says="median milliseconds to list the names changed since the commit before, local clones on our computer")
put("notice.ten", D2["ten commits back"]["ms_median"], dp=1, says="the same, ten commits back")
put("busy.path", S["replay"]["commits/agent/path"]["stale_use_concentration"]["effective_repositories"], says="projects of equal weight that would spread the uses of stale paths as they are spread")
put("notice.one.p90", D2["one commit back"]["ms_90th_percentile"], dp=1, says="90th percentile of the time for one commit back")
put("notice.ten.p90", D2["ten commits back"]["ms_90th_percentile"], dp=1, says="90th percentile of the time for ten commits back")
put("notice.projects", D2["projects"], says="local clones on which this was timed")
put("wrote.false", D4["called_false"], n=D4["paths_introduced"], k=D4["called_false"], says="paths called false when written, of all paths written")
for tag, key_ in (("all", "all kinds, new projects"), ("new", "paths, new projects"), ("both", "paths, both label sets")):
    e = D4["by_labels"][key_]
    put(f"wrote.{tag}", e["really_false"], *e["really_false_ci"], k=e["k"], n=e["n"], says=f"paths really false when written, by the labels: {key_}")
put("wrote.lo", min(e["really_false_ci"][0] for e in D4["by_labels"].values()), says="lowest end over the three sets of labels")
put("wrote.hi", max(e["really_false_ci"][1] for e in D4["by_labels"].values()), says="highest end over the three sets of labels")
put("wrote.later", D4["went_stale_later"], says="paths that went stale later")
for k in ("path", "version"):
    for q, d in SM["D3"][k].items():
        for day, e in d["after_days"].items():
            put(f"start.{k}.y{q}.d{day}", e["wrong_and_there"], n=e["followed"], unit="pct", dp=1, says=f"{WORD[k]} written in {q}, wrong and still there after {day} days")
# figure 2: the broken paths, and the other paths of the same notes
fig = []
for g, lab, count, s_ in (("corr", "Broken paths: corrected in that commit", "count: broken paths", 2), ("gone", "True paths beside them: taken out in that commit", "count: broken paths that had true paths beside them", 1)):
    fig.append({"group": lab, "n_label": count})
    for q in QS:
        e = R.values[f"rise.y{q}"] if g == "corr" else R.values[f"scale.gone.y{q}"]
        fig.append({"label": f"{q[:4]}, {q[4:]}", "v": 100 * e["v"], "lo": 100 * e["lo"], "hi": 100 * e["hi"], "n": e["n"], "s": s_} | ({"sub": "to 23 Dec"} if q == QS[-1] else {}))
R.figure("rise", {"value": {"dp": 0, "unit": "%"}, "n_label": "broken paths", "x": {"min": 0, "max": 100, "ticks": [0, 25, 50, 75, 100], "tick_unit": "%", "label": "share in the same commit"}, "rows": fig})
R.save()
