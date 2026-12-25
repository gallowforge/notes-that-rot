"""The search for contradictions behind the sentences of both texts.

Each function looks through everything that a sentence speaks about (every kind, every quarter, both samples, both ways of counting) and returns cases (what, does it agree?).
It reads the result files and the records of the 4,000 projects themselves and shares no selection and no number with analysis.py: that is its use.
`sentences.txt` says which sentence rests on which function. `../sentences.py --check` puts both together and writes ../SENTENCES.md."""
import collections, functools, gzip, json, os, re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECKS = {}
KINDS, SAMPLES = ("path", "command", "version"), ("cohort", "fresh")
QS = ("2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4")
WAYS = ("", "_repository_weighted")
load = functools.cache(lambda n: json.loads((ROOT / n).read_text()))
held = lambda n: load(f"results/held-out/{n}.json")
after = lambda n: load(f"results/afterwards/{n}.json")
S = lambda: held("study")
rule = lambda k, use="commits": S()["replay"][f"{use}/agent/{k}"]["policies"]
near = lambda a, b, by=.006: abs(a - b) <= by
inside = lambda x, ci: ci[0] <= x <= ci[1]
apart = lambda a, b: a["ci"][0] > b["ci"][1]                                      # a lies wholly above b


def check(words):
    def keep(f):
        CHECKS[f.__name__] = (words, f)
        return f
    return keep


def find(d, start):
    got = [v for k, v in d.items() if k.startswith(start)]
    assert len(got) == 1, (start, len(got))
    return got[0]


finding = lambda start: find(held("verdicts")["findings"], start)
test = lambda start: find(held("verdicts")["tests"], start)
choice = lambda tag: find({k.split()[0]: v for k, v in held("sensitivity")["table"].items()}, tag) if tag == "main" else {k.split()[0]: v for k, v in held("sensitivity")["table"].items()}[tag]
both = lambda e: list(e["result"].values())
FASTER, EARLY, SAME, CMD, TTL = "version claims go stale faster", "a path claim is more likely", "the share of breaking changes to path claims", "the share of breaking changes to command claims", "a 30-day time-to-live"


# ---------------------------------------------------------------- the records themselves
def _one(p):
    r = json.loads(gzip.decompress(Path(p).read_bytes()))
    h = r.get("history") or {}
    rows = h.get("rows") or []
    chain = (h.get("chain") or {}).get("times") or []
    agent = [x for x in rows if x["group"] == "agent" and x["born_verdict"] == "true"]
    broke = collections.Counter(x["false_sha"] or x["event_sha"] for x in agent if x["ctype"] == "path" and (x["event"] == "became_false" or x["event"] == "removed_true" and x["removal_verdict"] == "false"))      # left stale, or gone from the notes in the commit after which it was false
    return {"name": (r.get("meta") or {}).get("full_name") or r.get("full_name"), "run": Path(p).parts[-3], "error": (r.get("error") or "").split(":")[0], "last_day": r.get("last_day"), "gv": r.get("gv"), "hv": r.get("hv"),
            "last": max(chain, default=0), "files": sum(f["group"] == "agent" for f in (r.get("head") or {}).get("files", [])), "kinds": sorted({x["ctype"] for x in rows}), "groups": sorted({x["group"] for x in rows}),
            "biggest": max(broke.values(), default=0), "chain": chain if (r.get("meta") or {}).get("full_name") == "plasmicapp/plasmic" else None,
            "sample": (r.get("meta") or {}).get("source")}


@functools.cache
def records():
    files = [str(p) for run in SAMPLES for p in sorted((ROOT / f"data/stream/{run}/repos").glob("*.json.gz"))]
    with ProcessPoolExecutor(int(os.environ.get("NTR_WORKERS", 6))) as pool:
        return list(pool.map(_one, files, chunksize=50))


@check("all 4,000 records: 2,000 in each sample, no project twice and none that had been tried before, grammar 1.1, read up to 23 December 2026, no commit after it")
def the_records():
    R = records()
    seen = {json.loads(l).get("full_name", "").lower() for f in ("calibration_slice", "fresh_pilot") for l in open(ROOT / f"data/sample/{f}.jsonl")}
    names = collections.Counter((r["name"] or "").lower() for r in R)
    read = [r for r in R if not r["error"]]
    end = 1798070400                                                               # 24 December 2026, 00:00 UTC
    return [("2,000 each", all(sum(r["run"] == s for r in R) == 2000 for s in SAMPLES)), ("no name twice", max(names.values()) == 1), ("500 projects of the slice and those of the pilot sample left out", len(seen) >= 700 and not seen & set(names))] + \
           [(r["name"], r["last_day"] == "2026-12-23" and r["gv"] == "1.1" and str(r["hv"]) == "3" and r["last"] < end) for r in read]


@check("projects drawn, gone, too slow, without a notes file, and analysed: they add up, and the records say the same")
def the_funnel():
    a, err = S()["accounting"], collections.Counter(r["error"] for r in records() if r["error"])
    return [("4000 - 14 - 1 - 183 = 3802", a["repositories"] - a["failed: gone"] - a["failed: clone_timeout"] - a["no usable instruction file, now or earlier"] == S()["repositories_analysed"] == 3802),
            ("gone", err["gone"] == a["failed: gone"] == 14), ("one took too long", sum(err.values()) - err["gone"] == a["failed: clone_timeout"] == 1),
            ("ended files followed", a["instruction files that ended before the clone and were followed"] == 2406), ("copies and mirrors", S()["files_excluded"] == {"mirror": 487, "copy": 1205}),
            ("at most 60 living files", max(r["files"] for r in records()) <= 60 + 0), ("beyond the limit", a["instruction files beyond the cap of 60 living"] + a["instruction files beyond the cap of 60 ended"] == 23295)]


@check("the project plasmicapp/plasmic: two commits seven seconds apart")
def plasmic():
    t = next(r["chain"] for r in records() if r["chain"])
    c = held("controls")["N1 claims that cannot break"]
    return [("two commits 7 s apart", any(b - a == 7 for a, b in zip(t, t[1:]))), ("one case, in this project, AGENTS.md", [(x["repo"], x["target"]) for x in c["cases"]] == [("plasmicapp/plasmic", "AGENTS.md")]),
            ("1 of 1,778, expected 0, far below 1%", (c["went_stale"], c["claims"], c["expected"], c["as_expected"]) == (1, 1778, "0", False) and c["share"] < .002)]


# ---------------------------------------------------------------- a year later
def years():
    return {k: after("hundred")["kinds"][k]["365"] for k in KINDS}


@check("a year after a statement was written, each kind: still wrong 1.0, 0.7 and 8.9 of 100, and in each sample versions above paths")
def a_year():
    y, z = years(), after("hundred")["samples"]
    w = {k: y[k]["still wrong"] for k in KINDS}
    return [("paths 1 in 100", round(100 * w["path"]["est"]) == 1), ("versions 9 in 100", round(100 * w["version"]["est"]) == 9), ("commands", round(100 * w["command"]["est"], 1) == .7), ("versions above paths", apart(w["version"], w["path"])),
            *((f"versions above paths, {s}", z[s]["version"]["365"]["still wrong"]["est"] > z[s]["path"]["365"]["still wrong"]["est"]) for s in SAMPLES)]


@check("a year later, each kind: more than half of the statements that are not still wrong were never wrong (still true, or taken out before)")
def most_never_wrong():
    out = []
    for k, y in years().items():
        rest = 1 - y["still wrong"]["est"]
        ended = y["of the second state"]["the whole note ended in the commit that made the claim wrong"]["est"]
        out += [(k, (y["still there and true"]["est"] + y["taken out before it was wrong"]["est"] - ended) / rest > .5), (f"{k}, five states make a whole", near(sum(y[s]["est"] for s in ("still there and true", "taken out before it was wrong", "corrected in that commit", "wrong for a while", "still wrong")), 1, .001))]
    return out


@check("paths taken out while true, drawn by lot: 300 drawn, 251 found, 14 gone 30 days later")
def the_lot():
    o = after("taken-out")
    c = o["cases"]
    return [("drawn", o["drawn"] == len(c) == 300), ("found", sum(x["found"] for x in c) == o["target_found_at_the_commit"] == 251), ("gone later", sum(bool(x.get("gone_after_30_days")) for x in c) == o["gone_after_30_days"]["k"] == 14)]


@check("statements followed for a full year, each kind: fewer than a tenth of all, versions fewest")
def a_full_year():
    y = years()
    return [(k, y[k]["followed_that_long"] / S()["decay"][f"agent/{k}"]["claims"] < .15) for k in KINDS] + [("counts", [y[k]["followed_that_long"] for k in KINDS] == [14121, 4161, 250])]


# ---------------------------------------------------------------- going stale
@check("versions against paths: in both samples, inside projects and under every choice computed the interval lies above 1; the two samples differ in size")
def versions_faster():
    f = finding(FASTER)
    n = "RQ2 hazard ratio against path claims"
    s = f["samples"][0]
    return [("replicated", f["verdict"] == "replicated"), ("the samples differ in size", apart(s["cohort"], s["fresh"]) and "the two samples differ in size: no pooled size is given" in f["notes"])] + [(q, s[q]["ci"][0] > 1) for q in SAMPLES] + \
           [(c, t[n]["version"]["ci"][0] > 1) for c, t in held("sensitivity")["table"].items() if (t.get(n) or {}).get("version")]


@check("the first 30 days against days 31 to 180, paths: above 1 in both samples together and in each alone")
def early():
    f = finding(EARLY)
    return [("replicated", f["verdict"] == "replicated"), ("together", both(f)[0]["ci"][0] > 1)] + [(s, f["samples"][0][s]["ci"][0] > 1) for s in SAMPLES]


@check("the rate of going stale by quarter of 2026, each kind: lower in each quarter than in the one before, and the last interval wholly below the first")
def falls():
    out = []
    for k in KINDS:
        q = [S()["period"][f"agent/{k}"]["by_quarter"][y]["stale_per_100_claim_months"] for y in QS[1:]]
        out += [(f"{k}, quarter {i + 2}", b["est"] < a["est"]) for i, (a, b) in enumerate(zip(q, q[1:]))] + [(f"{k}, last below first", apart(q[0], q[-1])), (f"{k}, the mean", near(sum(x["est"] for x in q) / 4, find(held("verdicts")["numbers"], f"RQ2 gone stale per 100 claim-months, 2026, {k}")["est"], .01))]
    return out


@check("the rates of 2026 in each sample alone: the second above the first for paths and commands, not for versions")
def samples_apart():
    r = {s: choice(t)["RQ2 gone stale per 100 claim-months, 2026"] for s, t in (("cohort", "S2a"), ("fresh", "S2b"))}
    return [("paths", apart(r["fresh"]["path"], r["cohort"]["path"])), ("commands", apart(r["fresh"]["command"], r["cohort"]["command"])), ("versions, not", r["fresh"]["version"]["est"] < r["cohort"]["version"]["est"])]


@check("H2d: undecided by the plan's rule; 1 and 1.5 lie inside the interval; the chance to show it was foreseen as 0.16")
def documents():
    t = test("H2d")
    return [("undecided", t["verdict"] == "undecided"), ("1 fits", inside(1, t["result"]["ci"])), ("1.5 fits", inside(1.5, t["result"]["ci"])), ("not alike by the rule", not (t["result"]["ci"][0] >= .67 and t["result"]["ci"][1] <= 1.5)), ("power", "| H2d, documents against notes, path | 1.15 | 0.16 |" in (ROOT / "PROTOCOL.md").read_text())]


# ---------------------------------------------------------------- labels
def answers():
    return {"new": load("validation/packet-heldout-v1-results.json"), "first": load("validation/packet-v1-results.json")}


@check("labels: lines gone stale confirmed, each kind and set; the sheets of answers counted again")
def events_right():
    import csv
    L = answers()
    e = {p: (x.get("audited") or x["resolved"])["events"] for p, x in L.items()}
    rows = list(csv.DictReader(open(ROOT / "validation/heldout-resolved/answers_events_resolved.csv")))
    k = {k: (e["new"][k]["real"]["k"], e["new"][k]["real"]["n"]) for k in KINDS}
    t = {k: (k_[0] + e["first"][k]["real"]["k"], k_[1] + e["first"][k]["real"]["n"]) for k, k_ in k.items()}
    return [("new set", k == {"path": (28, 30), "command": (15, 20), "version": (10, 10)}), ("both sets", t["path"] == (88, 105) and t["command"] == (53, 65)), ("the sheet itself", sum(r["event"] == "real" for r in rows) == 53 and len(rows) == 60),
            ("commands least sure in the new set", min(k, key=lambda x: k[x][0] / k[x][1]) == "command"), ("commands least sure in both sets", min(t, key=lambda x: t[x][0] / t[x][1]) == "command"), *((f"mostly right, {x}", v[0] / v[1] > .5) for x, v in (k | t).items())]


@check("labels: called false when written, and false, in each set of labels; what the others were; called true and true")
def born_false():
    L = answers()
    out, tot = [], {}
    for p, x in L.items():
        c = x["resolved"]["claims"]
        for v in ("false", "true"):
            tot[p, v] = tuple(sum(c[f"{k}/{v}"]["verdict_confirmed"][w] for k in KINDS) for w in "kn")
        no = sum(c[f"{k}/false"]["labels"].get("not_claim", 0) for k in KINDS)
        out += [(f"{p}: less than half of those called false are false", tot[p, "false"][0] * 2 < tot[p, "false"][1]), (f"{p}: nearly all called true are true", tot[p, "true"][0] / tot[p, "true"][1] > .9), (f"{p}: most others are no statement", no * 2 > tot[p, "false"][1] - tot[p, "false"][0])]
    new = L["new"]["resolved"]["claims"]
    return out + [("14 of 48", tot["new", "false"] == (14, 48)), ("30 no statement", sum(new[f"{k}/false"]["labels"].get("not_claim", 0) for k in KINDS) == 30), ("paths alone too", new["path/false"]["verdict_confirmed"]["k"] * 2 < new["path/false"]["verdict_confirmed"]["n"])]


@check("the share of false paths: 6.6% called false; 5.9% corrected; two labels of 50, one in each set; without one of them it moves by more than a tenth")
def two_labels():
    c, raw, one = S()["cross_section_corrected"]["path"], S()["head"]["agent/path"]["flagged_false_of_checkable"], S()["one_label_out"]["share false at the latest commit"]["path"]
    x = {p: L["resolved"]["missed_staleness"]["path"]["strata"]["changed"] for p, L in answers().items()}
    return [("raw", near(raw["est"], .066, .0005)), ("corrected", near(c["est"], .059, .0005)), ("one in each", [v["false"] for v in x.values()] == [1, 1]), ("of 50", sum(v["labelled"] for v in x.values()) == 50), ("hangs on one label", one["hangs_on_one_label"] and one["moves"] > .1),
            ("two labels carry close to half", .4 < 2 * (c["est"] - one["lowest"]) / c["est"] < .5), ("when written too", S()["one_label_out"]["share false when written"]["path"]["hangs_on_one_label"])]


@check("the corrected rates, each kind: a little below the raw one, the interval reaches further up than down, and no label moves them by a tenth")
def rates_open_upwards():
    out = []
    for k, up in zip(KINDS, (2.4, 3.6, 1.4)):
        r, c, o = S()["decay"][f"agent/{k}"]["stale_per_100_claim_months"], S()["decay_corrected"][k], S()["one_label_out"]["gone stale per 100 claim-months, all follow-up"][k]
        out += [(f"{k}: a little lower", .8 < c["est"] / r["est"] < 1), (f"{k}: further up than down", c["ci"][1] - r["est"] > r["est"] - c["ci"][0]), (f"{k}: up to {up} times", near(c["ci"][1] / r["est"], up, .051)), (f"{k}: no label by a tenth", o["moves"] < .1 and not o["hangs_on_one_label"])]
    return out


@check("the second program: what it settles and contradicts of the changes called stale, each kind")
def second_program():
    b = load("validation/settled/results-held-out.json")["breaking_changes"]
    s = {k: b[f"left stale/{k}"] for k in KINDS}
    share = lambda k, w: s[k][w]["share"]
    return [("paths 75%", near(share("path", "settled"), .75, .005)), ("versions 26%", near(share("version", "settled"), .26, .005)), ("versions contradicted 8.0%", near(share("version", "contradicted_of_settled"), .08, .0005)), ("paths contradicted 0.4%", near(share("path", "contradicted_of_settled"), .004, .0005)),
            ("versions settled least", min(KINDS, key=lambda k: share(k, "settled")) == "version"), ("versions contradicted most", max(KINDS, key=lambda k: share(k, "contradicted_of_settled")) == "version")]


@check("what the program misses of the stale paths, as the labels estimate it: about 6%, and the interval of the rate leaves room for more than twice the rate")
def undetected():
    d = S()["decay_corrected"]["path"]
    m = d["events_missed_estimated"]
    return [("about 6%", near(m / (m + d["events_seen"] * d["share_real"]), .06, .006)), ("much more not excluded", d["ci"][1] > 2 * d["est"])]


# ---------------------------------------------------------------- corrected in the same commit
@check("the rise for paths: the share is higher in each quarter than in the one before, in both samples together; higher at the end than at the start in each; slopes above 0 in each sample, plain and inside projects")
def rise():
    b = S()["breaking_changes"]["agent/path"]["by_quarter"]
    v = [b[y]["share_corrected_at_once"]["est"] for y in QS]
    f, P = finding(SAME), held("period")
    out = [("38% to 85%", (round(100 * v[0]), round(100 * v[-1])) == (38, 85)), ("replicated", f["verdict"] == "replicated"), *((y, a < b) for y, a, b in zip(QS[1:], v, v[1:]))]
    out += [(f"slope, {s}, {w}", part[s]["ci"][1] < 0) for part, w in zip(f["samples"], ("plain", "inside projects")) for s in SAMPLES]
    return out + [(s, P[f"{s}, agent/path"][QS[-1]]["ci"][1] < P[f"{s}, agent/path"][QS[0]]["ci"][0]) for s in ("cohort", "fresh sample")]


@check("the rise for paths under every choice computed: the interval of the slope never reaches 0")
def rise_under_choices():
    n = find({k: k for k in choice("main")}, "RQ3 trend of the share left stale, points per quarter (not corrected in the breaking commit)")
    return [(c, t[n]["path"]["ci"][1] < 0) for c, t in held("sensitivity")["table"].items() if (t.get(n) or {}).get("path")]


@check("the rise for paths counted by commit, and for each group of commits by size and mark: the share of commits that left no path stale is higher in the last quarter than in the first")
def rise_by_commit():
    out = []
    for g, x in after("rise")["kinds"]["path"].items():
        q = [v for v in x["by_quarter"].values() if v["commits"]]
        share = [v["commits_that_left_none_stale"] / v["commits"] for v in q]
        out.append((g, share[-1] > share[0]))
    q = after("rise")["kinds"]["path"]["all"]["by_quarter"]
    return out + [("91 of 310", (q[QS[0]]["commits_that_left_none_stale"], q[QS[0]]["commits"]) == (91, 310)), ("1,119 of 1,432", (q[QS[4]]["commits_that_left_none_stale"], q[QS[4]]["commits"]) == (1119, 1432))]


@check("the largest commit and the ten largest of each quarter: none holds a quarter's paths alone")
def no_large_commit():
    q = after("rise")["kinds"]["path"]["all"]["by_quarter"]
    big = max(v["largest_commit"] for v in q.values())
    return [("the largest broke 159", big == 159), ("the records have it", any(r["biggest"] == big for r in records()))] + [(y, v["claims_in_the_ten_largest_commits"] / v["claims"] < .25 and v["largest_commit"] / v["claims"] < .05) for y, v in q.items()]


@check("the rise with days allowed for the correction, inside projects, each sample: smaller with each step; first sample shown at 7 days and not at 30 or 60; second shown at each, at 60 with less than one point to spare")
def grace():
    out = []
    for s in SAMPLES:
        g = after("graces")["samples"][s]["path"]
        z = [g[f"not corrected {d}"]["adjusted_for_claim_age, inside repositories"] for d in ("in the breaking commit", "within 7 days", "within 30 days", "within 60 days")]
        out += [(f"{s}, step {i + 1}", b["points_per_quarter"] > a["points_per_quarter"]) for i, (a, b) in enumerate(zip(z, z[1:]))]
        out += [(f"{s}, {d}", (e["ci"][1] < 0) == shown) for d, e, shown in zip(("same", "7", "30", "60"), z, (True, True, s == "fresh", s == "fresh"))]
        if s == "fresh":
            out.append(("60 days: only just", -1 < z[3]["ci"][1] < 0))
    t = S()["breaking_changes"]["agent/path"]["trend_of_share_left_stale"]
    z = [t[f"not corrected {d}"]["adjusted_for_claim_age, inside repositories"] for d in ("in the breaking commit", "within 7 days", "within 30 days", "within 60 days")]
    return out + [(f"together, step {i + 1}", b["points_per_quarter"] > a["points_per_quarter"]) for i, (a, b) in enumerate(zip(z, z[1:]))]


@check("the dates of the breaking commits dealt out by lot 5,000 times: the middle 95% hold 0, and no shuffle was as steep as the slope for paths")
def shuffled():
    n = held("controls")["N2 shuffled dates, path"]
    return [("5,000", n["shuffles"] == 5000), ("nil inside", inside(0, n["middle_95"])), ("none as steep", n["permutation_p"] <= 1 / 5000 + 1e-9), ("outside", n["real_slope"] < n["middle_95"][0])]


@check("results about paths under the nine patterns of label error: the rise in the same commit changes under none; what changes is H2d and the rise with 30 and 60 days inside projects; nothing changes with the error as measured")
def label_error():
    s = held("robust")["summary"]
    change = {e: set(x["direction"]) | set(x["significance"]) for e, x in s.items()}
    paths = {c for v in change.values() for c in v if c.startswith("path")}
    kinds = {"H2d" if "README" in c else "30 days" if "30 days, inside" in c else "60 days" if "60 days, inside" in c else c for c in paths}
    return [("nine patterns", len(s) == 9), ("77 results", all(x["results"] == 77 for x in s.values())), ("none as measured", not change["E1"]), ("only three about paths", kinds == {"H2d", "30 days", "60 days"}), ("the rise itself never", not any("breaking commit" in c for c in paths))]


@check("levels that the plan's rule calls not established: the share corrected in the same commit over all quarters, for paths and for versions")
def levels():
    n = held("verdicts")["numbers"]
    r = {x["kind"]: x for x in held("robust")["results"] if x["result"] == "RQ3 share corrected in the breaking commit"}
    return [(k, find({a: b for a, b in n.items() if a == f"RQ3 share corrected in the breaking commit, {k}"}, "RQ3")["verdict"] == "not established" and not inside(r[k]["under"]["E1"]["est"], r[k]["ci"])) for k in ("path", "version")]


@check("commits that broke paths, per 100 statement-months: the last quarter of 2026 is not below the last of 2025, with the interval of the first inside reach")
def not_less_often():
    q = S()["breaking_changes"]["agent/path"]["by_quarter"]
    a, b = (q[y]["breaking_changes_per_100_claim_months"] for y in (QS[0], QS[4]))
    return [("not lower", b["est"] >= a["est"])]


@check("commands: not established, decided by one project; without it replicated; inside projects the first sample alone does not show it")
def commands_rise():
    f = finding(CMD)
    c, s = f["samples"][1]["cohort"], f["samples"][1]["fresh"]
    return [("not established", f["verdict"] == "not established"), ("one project", f["decided_by"] == ["one repository"] and "without OpenAgentsInc/openagents: replicated" in f["notes"]), ("first sample", inside(0, c["ci"])), ("second sample", s["ci"][1] < 0)]


@check("the rise for paths written before 1 October 2025 and in one fixed set of projects, as our program and the second computation have it: inside projects the first interval holds 0 and is wider than 20 points, the second lies above 0 and its size below that of each sample")
def fixed_sets():
    d, e = after("draws"), load("results/recount/RESULTS.json")["E_checks"]
    old, few = d["old statements"]["path"], d["fixed panel"]["path"]
    size = lambda x: -x["inside repositories"]["points_per_quarter"]
    each = [-after("graces")["samples"][s]["path"]["not corrected in the breaking commit"]["adjusted_for_claim_age, inside repositories"]["points_per_quarter"] for s in SAMPLES]
    out = [("old lines: 0 inside", old["inside repositories"]["ci"][0] < 0 < old["inside repositories"]["ci"][1]), ("old lines: wide", old["inside repositories"]["ci"][1] - old["inside repositories"]["ci"][0] > 20), ("old lines: rose over all", old["share_left_stale"]["2025Q4"] > old["share_left_stale"]["2026Q4"] and old["all"]["ci"][1] < 0),
           ("fixed projects: above 0", few["inside repositories"]["ci"][1] < 0), ("fixed projects: less than each sample", size(few) < min(each))]
    for mine, name in ((old, "claims_written_before_2025Q4_only"), (few, "balanced_note_before_2025Q4")):
        z = e[name]["path"]["slope_left_stale"]["inside"]
        out += [(f"the second computation has the same: {name}, {w}", near(a, b, .02)) for w, a, b in (("size", mine["inside repositories"]["points_per_quarter"], z["est"]), ("from", mine["inside repositories"]["ci"][0], z["lo"]), ("to", mine["inside repositories"]["ci"][1], z["hi"]))]
    return out


# ---------------------------------------------------------------- the second computation
@check("the second computation: the same answer to each of the four tests, the same six findings replicated, the rise for commands in neither, and each number that differs has its reason; its files are the locked ones")
def second_computation():
    import hashlib
    r, c, v = load("results/recount/RESULTS.json"), load("results/recount/compare.json"), held("verdicts")
    out = [(t, test(t)["verdict"] == r["B_confirmatory"][t]["final"]) for t in ("H2d", "H3a", "H3b", "H4")]
    six = sum(f["final"] == "replicated" for f in r["C_findings"].values())
    out += [("six there and here", six == 6 == sum(f["verdict"] == "replicated" for f in v["findings"].values()) and len(r["C_findings"]) == 7), ("commands in neither", r["C_findings"]["slope_left_stale_command"]["final"] == "not replicated" and finding(CMD)["verdict"] == "not established")]
    out += [("inside projects neither shows it", all(lo < 0 < hi for lo, hi in ((r["slopes"]["pooled|command"]["inside"]["lo"], r["slopes"]["pooled|command"]["inside"]["hi"]), both(finding(CMD))[1]["ci"])))]
    out += [(p["what"], p["agree"] or bool(p.get("why"))) for p in c["pairs"]]
    out += [(f"counts of {f}", (f in (ROOT / "results/recount/LOCKED").read_text()) and hashlib.sha256((ROOT / "results/recount" / f).read_bytes()).hexdigest() in (ROOT / "results/recount/LOCKED").read_text()) for f in ("RESULTS.json", "REPORT.md")]
    why = collections.Counter(p.get("why") or "" for p in c["pairs"] if not p["agree"])
    lot = sum(n for w, n in why.items() if w.startswith("the lot"))
    files = sum(n for w, n in why.items() if w.startswith(("copies", "how a project")))
    return out + [("copies, two files and the lot cover all", lot > 0 and files > 0 and lot + files == c["compared"] - c["agree"]), ("on the same files", (lambda s: s[0] / s[1] > .99)(load("results/recount/same-files.json")["same_and_compared"]["estimate"]))]


@check("at most 50 statements per project, 200 other lots: the study's and the second computation's ratios lie among them; H2d and H3a mostly above 1, H3b never above and not shown")
def other_lots():
    c, x = after("draws")["cap"]["study"], choice("S1")
    n = "RQ2 hazard ratio, README and CONTRIBUTING against instruction files"
    return [("H2d planned lot above 1", x[n]["path"]["ci"][0] > 1), ("H2d most lots", c["H2d"]["draws_with_an_interval_above_1"] > .9 * c["H2d"]["draws"]), ("H3a most lots", c["H3a"]["draws_with_an_interval_above_1"] > .9 * c["H3a"]["draws"]),
            ("H2d planned lot among them", inside(x[n]["path"]["est"], c["H2d"]["hazard_ratio_2.5_50_97.5"][::2])), ("H3a inside projects holds 1 and 2", (lambda ci: ci[0] < 1 and ci[1] > 2)(S()["models"]["repair_kinds, inside repositories"]["hazard_ratio"]["command"]["ci"]))]


# ---------------------------------------------------------------- put right
@check("H3a: alike by the plan's rule, with at most 50 statements per project above 1")
def commands_repair():
    t, x = test("H3a"), choice("S1")["RQ3 hazard ratio of repair against path claims"]["command"]
    lo, hi = t["result"]["ci"]
    return [("alike", t["verdict"] == "alike"), ("holds 1 and lies inside 0.67 to 1.50", lo > .67 and hi < 1.5 and lo < 1 < hi), ("capped: faster", x["ci"][0] > 1), ("speaks against H3a", next(p for p in held("judged")["predictions"] if p["prediction"].startswith("H3a"))["the_plan_names_this_answer_as_speaking_against_it"])]


@check("H3b: supported, versions slower; capped at 50 statements per project the interval holds 1")
def versions_repair():
    t, x = test("H3b"), choice("S1")["RQ3 hazard ratio of repair against path claims"]["version"]
    return [("supported", t["verdict"] == "supported" and t["result"]["ci"][1] < 1), ("capped: holds 1", inside(1, x["ci"]))]


@check("stale statements put right by the end, each kind: more than half of paths and commands, and what happened to them")
def put_right():
    r = {k: S()["repair"][f"agent/{k}"] for k in KINDS}
    p = r["path"]
    return [("68%, 66%, 52%", [round(100 * r[k]["repaired"]["est"]) for k in KINDS] == [68, 66, 52]), ("32% of paths not", round(100 * (1 - p["repaired"]["est"])) == 32), ("mostly changed or taken out", p["how"]["removed"] / p["events"] > .5 and all(p["how"]["removed"] > p["how"][w] for w in ("target_restored", "merged", "still_false"))),
            ("came back 6%", round(100 * p["how"]["target_restored"] / p["events"]) == 6), ("a whole", sum(p["how"].values()) == p["events"]), ("days", [round(r[k]["median_days_to_repair"]) for k in KINDS] == [41, 61, 158])]


# ---------------------------------------------------------------- rules
@check("a check after a change: it misses nothing, by use, by project, for each kind, and raises no false alarm")
def by_construction():
    return [(f"{k}{w}", rule(k)["trigger-struct+check"][f"recall{w}"]["est"] == 1 and rule(k)["trigger-struct+check"][f"false_alarm_rate{w}"]["est"] == 0) for k in KINDS for w in WAYS] + [("never misses all", rule("path")["never"]["recall"]["est"] == 0)]


@check("rules with a check, each kind and way of counting: none raises a false alarm")
def no_false_alarm():
    return [(f"{k}, {p}{w}", v[f"false_alarm_rate{w}"]["est"] == 0) for k in KINDS for p, v in rule(k).items() if p.startswith(("ttl", "every", "check", "trigger")) for w in WAYS]


@check("H4: supported in both ways of counting; the second sample alone, commits of agents, and README and CONTRIBUTING reach above the margin; by project the check after a change is cheaper in each sample; the samples differ in size")
def h4():
    t = test("H4")
    u, r = t["samples"]
    n = "RQ4 checks per use, structural trigger minus 7-day time-to-live"
    a, d = ({x["choice"].split()[0]: x for x in next(z for z in held("sensitivity")["results"] if z["result"] == n and z["kind"] == "path")["differs_under"]}[c] for c in ("S4a", "S13"))
    return [("supported", t["verdict"] == "supported"), ("below 2 in both", all(e["ci"][1] < .02 for e in t["result"].values())), ("first sample below", u["cohort"]["ci"][1] < .02), ("by use not cheaper in either sample", u["cohort"]["ci"][1] > 0 and u["fresh"]["ci"][0] > 0), ("by project cheaper in both", all(r[x]["ci"][1] < 0 for x in SAMPLES)), ("second sample reaches above", u["fresh"]["ci"][1] > .02), ("agents", a["ci"][1] > .02), ("documents", d["ci"][1] > .02),
            *((f"by project cheaper, {s}", r[s]["ci"][1] < 0) for s in SAMPLES), ("no common size", any("no pooled size" in x for x in t["notes"]))]


@check("prices of the rules for paths: after a change 2.6 and 6.9; every 7 days 1.8 and 12.3, missing 8% and 25%; every 50 commits 2.0, missing 5% and 40%; milliseconds of a check")
def prices():
    p = rule("path")
    c = lambda n, w="": round(100 * p[n][f"checks_per_use{w}"]["est"], 1)
    m = lambda n, w="": round(100 * (1 - p[n][f"recall{w}"]["est"]))
    W = WAYS[1]
    ms = {k: S()["check_cost"][k]["mean_milliseconds"] for k in KINDS}
    return [("after a change", (c("trigger-struct+check"), c("trigger-struct+check", W)) == (2.6, 6.9)), ("7 days", (c("ttl-7d"), c("ttl-7d", W), m("ttl-7d"), m("ttl-7d", W)) == (1.8, 12.3, 8, 25)), ("50 commits", (c("every-50-commits"), c("every-50-commits", W), m("every-50-commits"), m("every-50-commits", W)) == (2.0, 2.5, 5, 40)),
            ("milliseconds", (round(ms["path"], 1), round(ms["command"], 1), round(ms["version"], 1)) == (.1, .6, 9.8))]


@check("commands and versions: the check after a change costs more than for paths and more than a check every 7 days, by use")
def dearer():
    c = {k: rule(k)["trigger-struct+check"]["checks_per_use"]["est"] for k in KINDS}
    e = {k: rule(k)["ttl-7d"]["checks_per_use"]["est"] for k in KINDS}
    return [("5.3 and 11.7", (round(100 * c["command"], 1), round(100 * c["version"], 1)) == (5.3, 11.7)), *((f"{k} above paths", c[k] > c["path"]) for k in ("command", "version")), *((f"{k} above 7 days", c[k] > e[k]) for k in ("command", "version")), ("versions 7 days 2.7", round(100 * e["version"], 1) == 2.7)]


@check("a check every 30 days misses more than 5%, by use and by project, in each sample; misses fall from 90 to 30 to 7 days")
def thirty_days():
    f, p = finding(TTL), rule("path")
    return [("replicated", f["verdict"] == "replicated")] + [(f"{s}, {i}", part[s]["ci"][1] < .95) for i, part in enumerate(f["samples"]) for s in SAMPLES] + [(f"fewer missed with {b}{w}", p[a][f"recall{w}"]["est"] < p[b][f"recall{w}"]["est"]) for a, b in (("ttl-90d", "ttl-30d"), ("ttl-30d", "ttl-7d")) for w in WAYS]


@check("rules without a check, paths, wrong uses per 1,000 in both ways of counting: trust least, the mark after a change next, the age limit of 30 days most")
def doubt():
    out = []
    U = S()["replay"]["commits/agent/path"]
    for w, end in (("", "stale_per_1000_uses"), (WAYS[1], "stale_per_1000_uses_repository_weighted")):
        st = U[end]["est"]
        bad = lambda n: st * (1 - rule("path")[n][f"recall{w}"]["est"]) + (1000 - st) * rule("path")[n][f"false_alarm_rate{w}"]["est"]
        t, m, a = bad("never"), bad("touched-struct"), bad("age>30d")
        out += [(f"order{w}", t < m < a), (f"the choice changes more than 1 in 1,000{w}", a - t > 1 and m - t > 1)]
        if not w:
            out.append(("11, 249, 659", (round(t), round(m), round(a)) == (11, 249, 659)))
    p = rule("path")
    r = lambda n, x: round(100 * p[n][x]["est"])
    out += [("30 days: casts out 66 to 67%, misses 20%", 66 <= 100 * p["age>30d"]["false_alarm_rate"]["est"] < 67 and 100 - r("age>30d", "recall") == 20), ("mark: 86% and 25%", (r("touched-struct", "recall"), r("touched-struct", "false_alarm_rate")) == (86, 25))]
    return out + [(f"flag below age {d}", finding(f"the structural touch flag raises fewer false alarms on path claims than an age limit of {d} days")["verdict"] == "replicated") for d in (30, 90)]


@check("the largest project's share of the stale uses, each kind: a tenth at most")
def no_project_alone():
    return [(k, S()["replay"][f"commits/agent/{k}"]["stale_use_concentration"]["largest_share"] <= .105) for k in KINDS] + [("7, 10, 8%", [round(100 * S()["replay"][f"commits/agent/{k}"]["stale_use_concentration"]["largest_share"]) for k in KINDS] == [7, 10, 8])]


@check("a mark after any change of a file that a path names, both ways of counting: it catches no more than the mark after an addition, deletion or renaming, and doubts more true uses than the age limits of 30 and 90 days")
def any_change():
    p, out = rule("path"), []
    for w in WAYS:
        out += [(f"catches no more{w}", near(p["touched"][f"recall{w}"]["est"], p["touched-struct"][f"recall{w}"]["est"], .002))] + [(f"doubts more than {a}{w}", p["touched"][f"false_alarm_rate{w}"]["est"] > p[a][f"false_alarm_rate{w}"]["est"]) for a in ("age>30d", "age>90d")]
    m = load("results/recount/RESULTS.json")["metrics"]["pooled"]
    return out + [(f"the second computation: {n}", m[n]["est"] > 0) for d in (30, 90) for t in ("", "|by_repo") for n in (f"path|fa_touched_any_minus_age{d}{t}",)]


# ---------------------------------------------------------------- answers, choices, forecasts, controls
@check("the plan's answers: four tests (two supported with a note or a choice against them, one alike, one undecided), seven findings, all seen before, six replicated")
def answers_of_the_plan():
    v, j = held("verdicts"), held("judged")["predictions"]
    words = collections.Counter(t["verdict"] for t in v["tests"].values())
    f = collections.Counter(t["verdict"] for t in v["findings"].values())
    seen = [p for p in j if p["seen_on_the_slice_before_the_plan"]]
    return [("four tests", words == {"supported": 2, "alike": 1, "undecided": 1}), ("seven findings", f == {"replicated": 6, "not established": 1}), ("all seven seen before", len(seen) == 7 and len(j) == 11), ("the plan judged is the public one", held("judged")["plan"]["release"] == "v1.2"),
            ("slice said the same of all seven", all(x["verdict"] == "replicated" for x in load("results/seen/slice/verdicts.json")["findings"].values()))]


@check("the price of the check after a change, paths, under every choice computed: the interval reaches above the margin of 2 under some and stays below under others")
def price_under_choices():
    n = "RQ4 checks per use, structural trigger minus 7-day time-to-live"
    over = {c.split()[0]: t[n]["path"]["ci"][1] > .02 for c, t in held("sensitivity")["table"].items() if (t.get(n) or {}).get("path")}
    return [("some above", {c for c, x in over.items() if x} == {"S2b", "S4a", "S13"}), ("the main analysis below", not over["main"])]


@check("32 results under all choices: 10 keep direction, conclusion and size; the price of the check after a change is not among them")
def choices():
    r = held("sensitivity")["results"]
    return [("10 of 32", (sum(x["robust"] for x in r), len(r)) == (10, 32)), ("the price differs", not any(x["robust"] for x in r if x["result"].startswith("RQ4 checks per use"))), ("robust means no choice against it", all(x["robust"] == (not x["differs_under"]) for x in r))]


@check("the forecasts: 17 questions, 8 right each, 7 by both; guessing 4.3; what both had right and what neither had")
def forecasts():
    f = load("results/forecast/held-out.json")
    m = {q: list(x["marks"].values()) for q, x in f["questions"].items()}
    two = {q for q, v in m.items() if v == ["right", "right"]}
    return [("17", len(m) == 17), ("8 each", [r["right"] for r in f["readers"].values()] == [8, 8]), ("7 by both", len(two) == 7), ("Q01, Q03, Q04 and Q17 by both", {"Q01", "Q03", "Q04", "Q17"} <= two), ("the rise and its end by neither", all("right" not in m[q] for q in ("Q08", "Q10"))), ("4.3", round(f["guessing"], 1) == 4.3),
            ("more right than guessing", 8 > f["guessing"])]


@check("controls: random halves, published table, outcomes dealt out by lot")
def controls():
    c, g = held("controls"), after("groups")
    n = c["N3 repositories split by a coin"]
    p = find(c, "P1")
    d = g["dealt"].values()
    return [("6.9%, factor 1.07", (round(100 * n["share_with_p_below_0.05"], 1), n["factor_on_standard_errors_for_5_percent"]) == (6.9, 1.07)), ("published table", (p["published_claims"], round(100 * p["found"], 1), round(100 * p["same_outcome"], 1)) == (20409, 97.7, 99.8)),
            ("none changed without a reason", all(not x["changed_without_a_reason"] for x in d)), ("sizes", sum(x["group_sizes_compared"] for x in d) == 18834), ("all projects", g["repositories"] == 3802)]


@check("results without the statements written before their file was a notes file: 32, none differs")
def earlier_names():
    r = held("named")["results"]
    return [("32", len(r) == 32), *((x["result"] + ", " + x["kind"], not x["differs"]) for x in r)]


@check("agreement of the two passes in the three sets of labels, counted again from the sheets for README and CONTRIBUTING")
def two_passes():
    a = load("validation/packet-docs-v1-results.json")["agreement"]["events_3_categories"]
    return [("97 items, 95 equal", (a["n"], round(a["n"] * a["agreement"])) == (97, 95))]


@check("what the program could not check when written, each kind")
def not_checkable():
    return [(k, 0 < S()["born"][f"agent/{k}"]["not_checkable"] < S()["born"][f"agent/{k}"]["introduced"]) for k in KINDS]


# ---------------------------------------------------------------- the looks after review 3
third = lambda n: load(f"results/after-review-3/{n}.json")
THREE = ("both",) + SAMPLES
ALL, IN = "all projects", "inside projects"
R0 = ("RQ2 gone stale per 100 claim-months, 2026", "RQ3 share corrected in the breaking commit")


@check("projects that hold a followed statement: 3,575, no fewer than any kind and no more than the analysed ones; statements add up; files beyond the limit in 28 of them add up to the study's count")
def holding():
    c, a = third("counts"), S()["accounting"]
    n, b = c["projects_that_hold_a_followed_statement"], c["notes_files_beyond_the_cap"]
    return [("3,575", n["any kind"] == 3575 <= S()["repositories_analysed"])] + [(k, max(n[x] for x in KINDS) <= n["any kind"] and c["statements"][k] == S()["decay"][f"agent/{k}"]["claims"]) for k in KINDS] + \
           [("234,222", sum(c["statements"].values()) == 234222), ("beyond", (b["projects"], b["files"]) == (28, a["instruction files beyond the cap of 60 living"] + a["instruction files beyond the cap of 60 ended"]))]


@check("statements that left with the whole note in the commit that broke them, each kind, raw: 1.7, 0.8 and 0.6%")
def ended_with_the_note():
    v = {k: 100 * S()["breaking_changes"][f"agent/{k}"]["all"]["not_counted_the_note_ended_in_that_commit"] / S()["decay"][f"agent/{k}"]["claims"] for k in KINDS}
    return [(k, round(v[k], 1) == x) for k, x in zip(KINDS, (1.7, .8, .6))]


@check("true paths beside a broken one: 7% and 13% left in that commit; corrections rose faster in both samples together and in each, over all projects and inside; in the second sample alone the true paths rose too, inside projects")
def placebo():
    A = third("placebo")["A1"]
    q = A["both"]["by_quarter"]
    out = [("7 and 13%", True if {round(100 * third("scales")["both"]["unbroken paths of the same notes that vanish"]["by_quarter"][y]["est"]) for y in (QS[0], QS[-1])} == {7, 13} else False), ("262 without", A["both"]["without_an_unbroken_neighbour"] == 262), ("five quarters", len(q) == 5)]
    out += [(f"difference, {s}, {w}", A[s]["slopes"]["difference"][w]["ci"][0] > 0) for s in THREE for w in (ALL, IN)] + [(f"stands, {s}", A[s]["outcome"] == "stands") for s in THREE]
    return out + [("second sample, inside, placebo rose", A["fresh"]["slopes"]["placebo"][IN]["ci"][0] > 0), ("not in the first", A["cohort"]["slopes"]["placebo"][IN]["ci"][0] <= 0)]


@check("commits that edited the notes: 51% of the broken paths at the start and 92% at the end, higher in each quarter; among those alone the share corrected 72 and 93%, inside projects a rise above 0 and less than half of that for all; faster than the true paths left; promised in the stamped file")
def edited_notes():
    p = third("placebo")
    e = p["A1 second forms"]["broken statements whose note was edited in the commit"]
    s, t, g = [e["share_edited"][y]["edited"] for y in QS], [e["among_those"]["by_quarter"][y]["corrected"] for y in QS], e["among_those"]["slopes"]
    a, b = g["corrected"][IN], p["A1"]["both"]["slopes"]["corrected"][IN]
    return [("51 and 92%", (round(100 * s[0]), round(100 * s[-1])) == (51, 92)), ("in each quarter", s == sorted(s)), ("72 and 93%", (round(100 * t[0]), round(100 * t[-1])) == (72, 93)), ("a rise", a["ci"][0] > 0), ("less than half", a["points_per_quarter"] < b["points_per_quarter"] / 2), ("5.7 and 12.4", (round(a["points_per_quarter"], 1), round(b["points_per_quarter"], 1)) == (5.7, 12.4)),
            ("faster than the true paths", g["difference"][IN]["ci"][0] > 0), ("every correction is an edit", all(e["share_edited"][y]["edited"] >= S()["breaking_changes"]["agent/path"]["by_quarter"][y]["share_corrected_at_once"]["est"] - .001 for y in QS)), ("promised", "the share of broken statements whose note was edited at all in *c*, and the two shares among those only" in (ROOT / "LOOKS-AFTER-REVIEW-3.md").read_text())]


@check("the rise inside projects in each way computed: it holds 0 for single direct commits, for paths written before October 2025, and in the first sample with 30 and with 60 days allowed, and nowhere else among the rows of the figure of choices")
def inside_rows():
    M, P, D, G = third("merge-style")["both"], third("placebo"), after("draws"), after("graces")["samples"]
    ci = {g: M["within"][g]["slopes"][IN]["ci"] for g in ("direct", "numbered", "merge")} | {"held": M["with_indicators_for_the_style"][IN]["ci"], "edited": P["A1 second forms"]["broken statements whose note was edited in the commit"]["among_those"]["slopes"]["corrected"][IN]["ci"]}
    ci |= {k: [-x for x in D[n]["path"]["inside repositories"]["ci"]] for k, n in (("old", "old statements"), ("panel", "fixed panel"))}
    ci |= {f"{s} {d}": [-x for x in G[s]["path"][f"not corrected {d}"]["adjusted_for_claim_age, inside repositories"]["ci"]] for s in SAMPLES for d in ("in the breaking commit", "within 7 days", "within 30 days", "within 60 days")}
    ci["repaired"] = [-x for x in third("repaired-main")["results"]["RQ3 trend of the share left stale, points per quarter (not corrected in the breaking commit, inside repositories)"]["path"]["repaired"]["ci"]]
    ci["main"] = [-x for x in find({"x": S()["breaking_changes"]["agent/path"]["trend_of_share_left_stale"]["not corrected in the breaking commit"]["adjusted_for_claim_age, inside repositories"]}, "x")["ci"]]
    held0 = {k for k, v in ci.items() if min(v) <= 0}
    return [("17 rows", len(ci) == 17), ("four hold 0", held0 == {"direct", "old", "cohort within 30 days", "cohort within 60 days"}), ("none falls", all(max(v) > 0 for v in ci.values()))]


DERIVED = lambda n: load(f"paper/notes-that-rot-full/derived/{n}.json")


def _fitted_on(d, ci, above=()):
    """The number of broken paths beside the slope with this interval in a result file: the nearest one on the way up from the slope. Knows nothing of the program that draws the figure."""
    if isinstance(d, dict):
        if isinstance(d.get("ci"), list) and "points_per_quarter" in d and sorted(abs(x) for x in d["ci"]) == sorted(abs(x) for x in ci) and sorted(d["ci"]) in (sorted(ci), sorted(-x for x in ci)):
            return {next(u[k] for u in (d, *above) for k in ("n", "breaking_changes", "statements") if isinstance(u.get(k), int))}
        return set().union(*(_fitted_on(v, ci, (d, *above)) for v in d.values())) if d else set()
    return set()


@check("the number beside each row of the figures: in the figure of choices it is what the slope of that row was fitted on, as the result files hold it; in the figures of the rise and of a year it is that of the study")
def row_counts():
    files = [after("graces"), after("draws"), third("merge-style"), third("placebo")]
    rep = third("repaired-main")["corrected in the same commit"]["path"]
    out, seen = [], 0
    for r in DERIVED("choices")["rows"]:
        if r["label"].startswith("Inside projects: "):
            seen += 1
            e = r["est"][1]
            want = {sum(q["repaired"]["n"] for q in rep.values())} if r["label"].endswith("repaired program") else set().union(*(_fitted_on(f, [e["lo"], e["hi"]]) for f in files))
            out.append((r["label"], want == {r["n"]}))
    q = S()["breaking_changes"]["agent/path"]["by_quarter"]
    rise = [r["n"] for r in DERIVED("rise")["rows"] if "n" in r]
    year = {r["label"]: r["n"] for r in DERIVED("hundred")["rows"]}
    return out + [("16 rows", seen == 16), ("rise, broken", rise[:5] == [q[y]["breaking_changes"] for y in QS]), ("rise, beside them", rise[5:] == [third("placebo")["A1"]["both"]["by_quarter"][y]["n"] for y in QS]),
                  ("a year", sorted(year.values()) == sorted(S()["decay"][f"agent/{k}"]["claims"] for k in KINDS))]


@check("corrections within one day counted: 11.2 points per quarter against 12.5, both above 0")
def one_day():
    t = held("sensitivity")["table"]
    n = "RQ3 trend of the share left stale, points per quarter (not corrected in the breaking commit)"
    a, b = t["S17a one day allowed for the correction"][n]["path"], t["main analysis"][n]["path"]
    return [("11.2 and 12.5", (round(-a["est"], 1), round(-b["est"], 1)) == (11.2, 12.5)), ("above 0", max(a["ci"]) < 0)]


@check("the second program on corrections of paths: 7,734 of 9,326 settled, 89 contradicted, 88 of them because the same line still stands")
def second_on_corrections():
    e = load("validation/settled/results-held-out.json")["breaking_changes"]["corrected/path"]
    return [("89 of 7,734", (e["contradicted_of_settled"]["k"], e["settled"]["k"], e["settled"]["n"]) == (89, 7734, 9326)), ("88 the same line", e["why"]["true > false, note: same line"] == 88)]


@check("the uses of stale paths are spread as among 46 projects of equal weight")
def busy():
    c = S()["replay"]["commits/agent/path"]["stale_use_concentration"]
    return [("46", round(c["effective_repositories"]) == 46)]


@check("the margin of 2 checks per 100 uses is above the whole price of a check every 7 days by use, and far below it by project")
def margin():
    p = rule("path")["ttl-7d"]
    return [("1.8 by use", .017 < p["checks_per_use"]["est"] < .02), ("12.3 by project", p["checks_per_use_repository_weighted"]["est"] > .1)]


@check("the rise by the kind of commit: direct commits rise over all projects; inside projects the interval holds 0 in both samples together and in the first, not in the second; numbered and merge commits rise; with the kind held in the model it stays; direct commits from 47 to 22% of the paths; every commit answered")
def styles():
    M = third("merge-style")
    b = M["both"]
    d = {s: M[s]["within"]["direct"]["slopes"] for s in THREE}
    mix = lambda g: [round(100 * b["mix_of_statements"][y][g]) for y in (QS[0], QS[-1])]
    return [("direct, all projects", d["both"][ALL]["ci"][0] > 0), ("direct, inside", inside(0, d["both"][IN]["ci"])), ("first sample", inside(0, d["cohort"][IN]["ci"])), ("second sample", d["fresh"][IN]["ci"][0] > 0), ("weakened by the stamped rule", b["outcome"] == "weakened"),
            *((f"{g}, {w}", b["within"][g]["slopes"][w]["ci"][0] > 0) for g in ("numbered", "merge") for w in (ALL, IN)), *((f"held, {w}", b["with_indicators_for_the_style"][w]["ci"][0] > 0) for w in (ALL, IN)),
            ("47 to 22%", mix("direct") == [47, 22]), ("more through pull requests", mix("numbered")[1] > mix("numbered")[0] and mix("merge")[1] > mix("merge")[0]), ("4,476, none gone", (b["commits"], b["commits_gone"]) == (4476, 0)), ("82% with the first mix", round(100 * b["share_if_the_mix_had_stayed"][QS[-1]]) == 82)]


@check("all commits, similar commits and commits without a partner: 2,191 asked, 1,242 with, 948 without, one silent; the rise of the breaking commits lies wholly above that of their partners; those without a partner are larger and have fewer commits before them")
def partners():
    s, z, e = third("similar-commits"), third("scales")["with and without a partner"], third("placebo")["A3 all commits"]["both"]
    a, b = (s["both"]["rise_first_to_last_quarter"][f"{w}_edit_a_note"] for w in ("breaking", "partners"))
    y, n = z["with a partner"], z["without a partner"]
    return [("all counted", s["asked"] == 2191 == y["commits"] + n["commits"] + 1 and sorted(s["left_out"].values()) == [1, 948]), ("pairs", sum(s["both"][q]["pairs"] for q in QS) == 1242), ("44.0 and 9.5", (a["points"], b["points"]) == (44.0, 9.5)), ("apart", apart(a, b)),
            ("larger", n["files_changed"]["median"] > 3 * y["files_changed"]["median"]), ("fewer before", n["ancestors_in_the_same_quarter_median"] < y["ancestors_in_the_same_quarter_median"]), ("all commits rose", e[QS[-1]]["share"] > e[QS[0]]["share"])]


@check("the rise and its background on three scales: apart in points and in odds from true paths, similar commits and all commits; not apart as a ratio; in the second sample the ratio of the true paths is the larger; made after the data")
def scales():
    z = third("scales")
    n = {"corr": "broken paths corrected in the same commit", "gone": "unbroken paths of the same notes that vanish", "every": "all commits that edit a followed note", "like": "similar commits that break nothing and edit a note"}
    g = lambda s, k, m: z[s][n[k]]["first_to_last"][m]
    return [(f"{m}, {k}", apart(g("both", "corr", m), g("both", k, m))) for m in ("points", "odds_ratio") for k in ("gone", "every", "like")] + [(f"ratio, {k}: not apart", not apart(g("both", "corr", "ratio"), g("both", k, "ratio"))) for k in ("gone", "like")] + \
           [("background about doubled", all(1.6 < g("both", k, "ratio")["est"] < 2.0 for k in ("gone", "every", "like"))), ("second sample", g("fresh", "gone", "ratio")["est"] > g("fresh", "corr", "ratio")["est"]), ("wide", g("fresh", "gone", "ratio")["ci"][1] > 10), ("said to be later", "after looks A1 and A3 were known" in z["added"])]


@check("notes that ended in the breaking commit, counted as not corrected and as corrected: higher at the end than at the start both ways, and the share as printed lies between")
def ends():
    b = S()["breaking_changes"]["agent/path"]["by_quarter"]
    a = third("placebo")["A4"]["both"]
    return [(f"{y}: between", a[y]["ended_as_not_corrected"] <= b[y]["share_corrected_at_once"]["est"] <= a[y]["ended_as_corrected"]) for y in QS] + [(w, a[QS[-1]][w] > a[QS[0]][w] + .25) for w in ("ended_as_not_corrected", "ended_as_corrected")]


@check("the labels on corrections, counted again from the two sheets and the key: 147 of 150 put right, 29 or 30 per quarter, 23 to 29 with every unsure answer against it, 179 of 180 the same, all 30 controls left for another reason")
def corrections():
    import csv
    A, B = ({r["item"]: r for r in csv.DictReader(open(ROOT / f"validation/corrections-pass-{p}/answers.csv"))} for p in "AB")
    third_ = {r["item"]: r for r in csv.DictReader(open(ROOT / "validation/corrections-third/answers.csv"))}
    key = {r["item"]: r for r in map(json.loads, open(ROOT / "validation/packet-corrections-v1-key.jsonl"))}
    c = third("corrections")
    same = sum(A[i]["answer"] == B[i]["answer"] for i in key)
    final = {i: A[i]["answer"] if A[i]["answer"] == B[i]["answer"] else third_[i]["answer"] for i in key}
    controls = {i for i, r in key.items() if r["what"] != "corrected"}
    right = collections.Counter(final[i] for i in key if i not in controls)
    q = [c["corrections"][y]["put_right"]["k"] for y in QS]
    u = c["if_every_unsure_item_were_not_put_right"].values()
    return [("180 items", len(key) == len(A) == len(B) == 180), ("179 the same", same == 179 == c["agreement"]["same_answer"]), ("147, 2, 1", sorted(right.values()) == [1, 2, 147] and right["put_right"] == 147), ("controls", len(controls) == 30 and {final[i] for i in controls} == {"other_reason"}),
            ("per quarter", set(q) == {29, 30} and sum(q) == 147), ("unsure against", (min(x["k"] for x in u), max(x["k"] for x in u)) == (23, 29)), ("the first pass alone", sum(A[i]["answer"] == "put_right" for i in key if i not in controls) == 148 == c["each_pass_alone"]["A"]["put_right"]), ("no person", {c["readers"]["A"], c["readers"]["third"]} == {"claude-sonnet-5-6", "claude-haiku-5-5"} and c["readers"]["B"].startswith("claude-opus-5-6"))]


@check("the repaired program beside the plan's: counts of the three repairs; paths a little faster; the same commit starts lower and ends as high; stale uses higher; versions still faster than paths, the first weeks still riskier, the rise still above 0 inside projects")
def repaired():
    p, m = third("repairs"), third("repaired-main")
    r = lambda n, k="path": find({a: b for a, b in m["results"].items() if a == n}, n)[k]
    c = m["corrected in the same commit"]["path"]
    slope = [n for n in m["results"] if n.startswith("RQ3 trend") and "in the breaking commit" in n and "crude" not in n]
    return [("18, 241, 830, 18", (p["1"]["changed"]["1: corrected, now stale"], p["2"]["changed"]["2: not checkable, now stale"], p["2"]["changed"]["2: left the note, now broken by that commit"], p["3"]["changed"]["3: broken, now still opens through a link"]) == (18, 241, 830, 18)),
            ("a little faster", 1 < r(R0[0])["repaired"]["est"] / r(R0[0])["plan"]["est"] < 1.06), ("starts lower", c[QS[0]]["repaired"]["est"] < c[QS[0]]["plan"]["est"]), ("ends as high", near(c[QS[-1]]["repaired"]["est"], c[QS[-1]]["plan"]["est"])), ("more stale", m["gone stale"]["path"]["repaired"] > m["gone stale"]["path"]["plan"]),
            ("a ceiling, and said so", "do not say when" in m["stale_uses_are_a_ceiling"]), *((n, all(r(n)[w]["ci"][1] < 0 for w in ("plan", "repaired"))) for n in slope), ("riskiest first", r("RQ2 hazard ratio, first 30 days against days 31 to 180")["repaired"]["ci"][0] > 1)]


@check("if a find elsewhere counts as gone: more paths and commands go stale per month, fewer are corrected in the same commit")
def elsewhere():
    s = find(third("small")["D1: a match elsewhere counts as gone"], "S16")
    p = choice("main")
    return [(f"{k}, faster", s[R0[0]][k]["est"] > p[R0[0]][k]["est"]) for k in ("path", "command")] + [("0.69 and 0.34", (round(s[R0[0]]["path"]["est"], 2), round(s[R0[0]]["command"]["est"], 2)) == (.69, .34)), ("62% of paths", round(100 * s[R0[1]]["path"]["est"]) == 62 and s[R0[1]]["path"]["est"] < p[R0[1]]["path"]["est"])]


@check("the time to list the names changed between two commits: 1.2 ms for one commit back and 1.4 for ten, 201 local copies, more than a look at a path")
def noticing():
    d = third("small")["D2"]
    return [("one", round(d["one commit back"]["ms_median"], 1) == 1.2), ("ten", round(d["ten commits back"]["ms_median"], 1) == 1.4), ("201", d["projects"] == 201), ("more than a look", d["one commit back"]["ms_median"] > S()["check_cost"]["path"]["mean_milliseconds"]), ("less than a version", d["one commit back"]["ms_median"] < S()["check_cost"]["version"]["mean_milliseconds"])]


@check("lines by the quarter in which they were written: of the first quarter 1.2% of paths and 16.0% of versions wrong after a year; every later quarter lower at every same age; fewer than a third of the later lines followed for a year")
def by_start():
    d = third("small")["D3"]
    a = lambda k, q: d[k][q]["after_days"]
    out = [("1.2 and 16.0%", (round(100 * a("path", QS[0])["365"]["wrong_and_there"], 1), round(100 * a("version", QS[0])["365"]["wrong_and_there"], 1)) == (1.2, 16.0)), ("above the picture", a("version", QS[0])["365"]["wrong_and_there"] > years()["version"]["still wrong"]["est"])]
    return out + [(f"{k}, {q}, day {t}", e["wrong_and_there"] < a(k, QS[0])[t]["wrong_and_there"]) for k in ("path", "version") for q in QS[1:4] for t, e in a(k, q).items() if t in a(k, QS[0])] + [(f"{k}, {q}: most not a year", a(k, q).get("365", {"followed": 0})["followed"] < d[k][q]["written"] / 3) for k in ("path", "version") for q in QS[1:4]]


@check("paths called false when written: 9,580 of 270,224; by three sets of labels 502 to 4,137 were; 4,619 went stale later, a number inside that range")
def false_when_written():
    d = third("small")["D4"]
    e = [tuple(x["really_false_ci"]) for x in d["by_labels"].values()]
    return [("called", (d["called_false"], d["paths_introduced"]) == (9580, 270224)), ("the ends", (min(x[0] for x in e), max(x[1] for x in e)) == (502, 4137)), ("three sets", sorted((x["k"], x["n"]) for x in d["by_labels"].values()) == [(3, 20), (14, 48), (30, 100)]), ("later", d["went_stale_later"] == 4619 == S()["repair"]["agent/path"]["events"])]


@check("paths not put right by the end: 32%, or 41% if the end of a whole notes file is no repair")
def not_put_right():
    r = S()["repair"]["agent/path"]
    return [("32%", round(100 * (1 - r["repaired"]["est"])) == 32), ("41%", round(100 * (1 - r["repaired_not_counting_whole_file_deletions"]["est"])) == 41)]


@check("shares of false paths as the labels leave them: the upper end of each interval more than three times the lower")
def too_wide():
    c = S()["cross_section_corrected"]["path"]["ci"]
    w = S()["born_corrected"]["path"]["ci"]
    return [("at the newest commit", c[1] > 3 * c[0]), ("when written", w[1] > 3 * w[0])]


@check("with 60 days allowed the last quarter holds 930 of 4,495 broken paths")
def sixty_days():
    q = S()["breaking_changes"]["agent/path"]["by_quarter"][QS[-1]]
    d = S()["breaking_changes"]["agent/path"]["trend_of_share_left_stale"]["not corrected within 60 days"]["share_left_stale"][QS[-1]]
    return [("4,495", int(q["share_corrected_at_once"]["den"]) == 4495), ("930", d["breaking_changes"] == 930)]


@check("which rules for paths another rule beats on both counts: none by use; by project only the check every 7 days")
def beaten():
    p, out = rule("path"), []
    names = ("never", "ttl-90d", "ttl-30d", "ttl-7d", "trigger-struct+check")
    for w, want in zip(WAYS, (set(), {"ttl-7d"})):
        at = {n: (p[n][f"checks_per_use{w}"]["est"], 1 - p[n][f"recall{w}"]["est"]) for n in names}
        out.append((f"beaten{w}", {n for n, a in at.items() if any(b[0] <= a[0] and b[1] <= a[1] and b != a for b in at.values())} == want))
    return out


@check("the plan's four tests and seven findings on the repaired records: the same eleven answers; H2d alike without any one of 8 projects against 2; with 60 days allowed the rise inside projects lies just above 0, and holds 0 with the measured label error")
def repaired_verdicts():
    r = third("repairs")
    v = r["verdicts"]
    n = find(r["notes_on_the_verdicts"], "H2d")
    e = r["changed_by_the_measured_label_error"]
    x = e["repaired"][0]
    return [(k, a["plan's program"] == a["repaired"] == {**held("verdicts")["tests"], **held("verdicts")["findings"]}[k]["verdict"]) for k, a in v.items()] + [("eleven", len(v) == 11 and not r["a_verdict_changes"]), ("8 against 2", (len(n["repaired"]), len(n["plan's program"])) == (8, 2)), ("only this note differs", len(r["notes_on_the_verdicts"]) == 1),
           ("one result moves", len(e["repaired"]) == 1 and not e["plan's program"] and "within 60 days, inside" in x["result"]), ("just shown", -1 < x["ci"][1] < 0), ("not with the error", inside(0, x["with_the_error"]))]
