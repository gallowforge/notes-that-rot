"""The study's numbers beside those of the blind recount.

    python -m ntr.recount                                      reads results/held-out and results/recount/RESULTS.json, writes results/recount/compare.json
    python -m ntr.recount --same-files RUN [RUN ...] --held-out     writes results/recount/same-files.json

The second line runs the study's analysis on the files that the recount could see: it had no records of the projects tried before the plan, so it looked for copies among the new projects
alone. If this is the whole reason why the counts differ, the study's program must then give the recount's counts.

The recount was made by another model with programs of its own, from the plan, the data dictionary and the frozen records, and was locked before anybody compared it. This program puts
every quantity that both have beside the other: counts, rates, shares after days, slopes, ratios, and what each rule catches and costs. Two numbers agree if
  - counts differ by at most 0.5% (or by 3);
  - estimates differ by at most a twentieth of the width of the study's interval;
  - each end of the interval differs by at most a fifth of that width (the widening is a random draw in both).
Whatever does not agree must have a reason that a computation shows, or the program stops: the study's program on the recount's files gives the recount's number (`same-files.json`), or both numbers
lie among those that 200 other lots give (`results/afterwards/draws.json`)."""

from __future__ import annotations

import hashlib
import json
import math
import sys

from .paths import ROOT

KINDS = ("path", "command", "version")
QS = ("2025Q4", "2026Q1", "2026Q2", "2026Q3", "2026Q4")
RULES = {"never": "never", "age>7d": "age7", "age>30d": "age30", "age>90d": "age90", "age>180d": "age180", "touched": "touched_any", "touched-struct": "touched_struct", "check-at-use": "check_use", "every-10-commits": "every10c", "every-50-commits": "every50c",
         "every-200-commits": "every200c", "every-1-days": "every1d", "every-7-days": "every7d", "every-30-days": "every30d", "ttl-7d": "ttl7", "ttl-30d": "ttl30", "ttl-90d": "ttl90", "trigger+check": "combined_any", "trigger-struct+check": "combined_struct"}
MEASURES = {"recall": "recall", "false_alarm_rate": "false_alarm", "checks_per_use": "checks_per_use", "missed_per_1000_uses": "uncaught_per_1000"}
TWO_FILES = ("doc/path", "doc/command", "ratio h2d")  # two projects have a CONTRIBUTING.md that is not in the study's table of the newest commit: the study leaves its 7 paths and 9 commands out, the recount keeps them
DRAWN = {"ratio h2d, at most 50 per project": "H2d", "ratio h3a, at most 50 per project": "H3a", "ratio h3b, at most 50 per project": "H3b", "ratio kinds_version, at most 50 per project": "versions against paths"}


def reason(p: dict, same: dict, cap: dict) -> str | None:
    """Why two numbers differ, as far as a computation shows it. None: not known."""
    if p["what"] in DRAWN:  # 200 other lots, drawn from the list that the recount draws from, and from the study's own
        ends = lambda rule: cap[rule][DRAWN[p["what"]]]["hazard_ratio_2.5_50_97.5"]
        inside = lambda v, rule: ends(rule)[0] <= v <= ends(rule)[2]
        return "the lot of 50 statements per project" if inside(p["recount"], "recount") and inside(p["study"], "study") else None
    r = same.get(p["what"])
    if r and p["what"] == "repositories analysed":  # the recount does not count a project without a single statement, nor two whose history failed
        return "how a project without statements is counted" if r["study_on_these_files"] - r["recount"] == 26 else None
    if r and r["same"]:
        return "copies looked for among the projects tried before the plan as well"
    if r and any(x in p["what"] for x in TWO_FILES) and abs(r["study_on_these_files"] - r["recount"]) <= .002 * abs(r["recount"]):
        return "copies, and two files of CONTRIBUTING"
    return None


def counted(S: dict, R: dict) -> list[tuple]:
    """(what, the study's count, the recount's), for everything that both count."""
    A = R["A_sample"]["pooled"]
    out = [("repositories analysed", S["repositories_analysed"], A["repositories"])]
    for g, w in (("agent", "instruction"), ("doc", "comparison")):
        for k in KINDS:
            d, r, u = S["decay"][f"{g}/{k}"], A[f"{w}|{k}"], S["replay"][f"commits/{g}/{k}"]
            out += [(f"{name}, {g}/{k}", a, b) for name, a, b in (
                ("statements", d["claims"], r["claims"]), ("projects with statements", d["repositories"], r["repos_with_claims"]), ("gone stale", d["became_false"], r["events"]), ("projects with a stale statement", d["repositories_with_an_event"], r["repos_with_events"]),
                ("statement-months", d["claim_months"], r["claim_months"]), ("corrected in the same commit", S["breaking_changes"][f"{g}/{k}"]["all"]["corrected_in_the_same_commit"], r["corrected_at_once"]),
                ("put right", int(S["repair"][f"{g}/{k}"]["repaired"]["num"]), r["repaired"]), ("uses", u["uses"], r["uses"]), ("stale uses", u["stale_uses"], r["stale_uses"]))]
    return out


def same_files(runs: list[str]) -> None:
    from . import study

    study.B_CURVE, study.B, study.REFERENCE = 10, 100, ()  # no interval is kept; copies are looked for in these runs alone
    got = json.loads(json.dumps(study.run(runs, with_cox="main models", skip=study.seen_before())))
    rows = []
    for p in pairs(got):
        a, b = p["study"], p["recount"]
        room = 0 if p["type"] == "count" and "months" not in p["what"] else max(1.1e-4, 1.1e-4 * abs(b)) if "slope" not in p["what"] else .011  # the last printed digit of the study
        rows.append({"what": p["what"], "type": p["type"], "study_on_these_files": a, "recount": b, "same": abs(a - b) <= room})
    say = {t: [sum(r["same"] for r in rows if r["type"] == t), sum(r["type"] == t for r in rows)] for t in ("count", "estimate")}
    (ROOT / "results/recount/same-files.json").write_text(json.dumps({"same_and_compared": say, "rows": rows}, indent=1) + "\n")
    print(say, *[r for r in rows if not r["same"]], sep="\n")


def pairs(S: dict | None = None) -> list[dict]:
    """S: another run of the study's analysis in place of the published one; then only what that run itself holds is compared."""
    alone = S is not None
    get = lambda n: json.loads((ROOT / n).read_text())
    S, R, SE, C, G = S or get("results/held-out/study.json"), get("results/recount/RESULTS.json"), get("results/held-out/sensitivity.json")["table"], get("results/held-out/controls.json")["calibrated"]["results"], get("results/afterwards/graces.json")["samples"]
    out: list[dict] = []

    def number(name, a, ci, b, bci):
        out.append({"what": name, "type": "estimate", "study": a, "study_ci": ci and list(ci), "recount": b, "recount_ci": bci and list(bci)})

    out += [{"what": n, "type": "count", "study": a, "recount": b} for n, a, b in counted(S, R)]
    M, H = R["metrics"]["pooled"], R["hazards"]["pooled"]
    of = lambda e: (e["est"], e.get("uncorrected") or [e["lo"], e["hi"]])  # both without the factor of the controls
    for k in KINDS:
        a, u = f"agent/{k}", S["replay"][f"commits/agent/{k}"]
        for name, key, tail in (("by use", "", ""), ("by project", "_repository_weighted", "|by_repo")):
            for rule, theirs in RULES.items():
                for m, t in MEASURES.items():
                    e = u["policies"][rule][m + key]
                    number(f"{rule}: {m}, {k}, {name}", e["est"], e["ci"], *of(M[f"{k}|{theirs}|{t}{tail}"]))
            e = u["stale_per_1000_uses" + key]
            number(f"stale uses per 1,000, {k}, {name}", e["est"], e["ci"], *of(M[f"{k}|stale_per_1000_uses{tail}"]))
            way = "by_use" if not tail else "by_repository"
            e = u["tests"]["H4 checks per use, structural trigger minus 7-day time-to-live"][way]
            number(f"H4 difference, {k}, {name}", e["est"], e["ci"], *of(M[f"{k}|h4_combined_struct{tail}"]))
            for days in (30, 90):
                e = u["tests"]["structural touch minus age limit"][f"age>{days}d"]["false_alarm_rate" + ("_by_repository" if tail else "")]
                number(f"false alarms, structural touch minus {days} days, {k}, {name}", e["est"], e["ci"], *of(M[f"{k}|fa_touched_struct_minus_age{days}{tail}"]))
            for q in QS:
                e = S["breaking_changes"][a]["by_quarter"][q]["share_corrected_at_once" + key]
                number(f"corrected in the same commit, {q}, {k}, {name}", e["est"], e["ci"], *of(M[f"{k}|corrected_share|{q}{tail}"]))
        e = S["repair"][a]["repaired"]
        number(f"share put right, {k}", e["est"], e["ci"], *of(M[f"{k}|repaired"]))
        p = S["period"][a]
        for name, key, t in (("by statement", "standardised_2026", "by_claim"), ("by project", "standardised_2026_repository_weighted", "by_repo")):
            number(f"gone stale per 100 statement-months, 2026, {k}, {name}", p[key]["est"], p[key]["ci"], *of(R["D_rates_2026"][f"pooled|{k}|{t}"]))
        for q in QS[1:]:
            e = p["by_quarter"][q]["stale_per_100_claim_months"]
            number(f"gone stale per 100 statement-months, {q}, {k}", e["est"], e["ci"], R["D_rates_2026"][f"pooled|{k}|by_claim"]["quarters"][q], None)
        for i, days in enumerate((30, 90, 180, 365)):
            c, e, f = R["curves"][f"pooled|{k}|decay|{days}"], S["decay"][a]["cif_event"][i], S["decay"][a]["km_event_free"][i]
            number(f"gone stale after {days} days, {k}", e["est"], e["ci"], c["cum_incidence"], [c["cif_lo"], c["cif_hi"]])
            number(f"the same without counting removal as an end, {days} days, {k}", 1 - f["est"], [1 - x for x in f["ci"][::-1]], c["one_minus_km"], [c["km_lo"], c["km_hi"]])
        t = S["breaking_changes"][a]["trend_of_share_left_stale"]["not corrected in the breaking commit"]
        for name, key, s in (("all", "adjusted_for_claim_age", "all"), ("inside projects", "adjusted_for_claim_age, inside repositories", "inside")):
            b = R["slopes"][f"pooled|{k}"][s]
            number(f"slope of the share left stale, {k}, {name}", t[key]["points_per_quarter"], t[key]["ci"], b["est"], [b["lo"], b["hi"]])
            for sample in () if alone else ("cohort", "fresh"):
                x, b1 = G[sample][k]["not corrected in the breaking commit"][key], R["slopes"][f"{sample}|{k}"][s]
                if x and x.get("ci"):
                    number(f"slope of the share left stale, {k}, {name}, {sample} alone", x["points_per_quarter"], x["ci"], b1["est"], [b1["lo"], b1["hi"]])
    ratio = lambda m, v: (lambda x: (x["hr"], x["ci"]))(S["models"][m]["hazard_ratio"][v])
    theirs = lambda e: (e["hr"], [e["lo"], e["hi"]])
    alt = R["hazard_alternatives"]
    for tag, m, v, res, k in (("h2d", "group/path", "doc", "RQ2 hazard ratio, README and CONTRIBUTING against instruction files", "path"), ("h3a", "repair_kinds", "command", "RQ3 hazard ratio of repair against path claims", "command"), ("h3b", "repair_kinds", "version", "RQ3 hazard ratio of repair against path claims", "version"),
                             ("kinds_command", "kinds", "command", "RQ2 hazard ratio against path claims", "command"), ("kinds_version", "kinds", "version", "RQ2 hazard ratio against path claims", "version"), ("early", "early/path", "early", "RQ2 hazard ratio, first 30 days against days 31 to 180", "path")):
        number(f"ratio {tag}", *ratio(m, v), *theirs(H[tag]["uncorrected"]))
        wide = next((x for n, x in C.items() if n.lower().startswith((tag, "h2b" if tag == "kinds_command" else tag))), None)
        if wide and not alone:
            number(f"ratio {tag}, widened by the controls", wide["hr"], wide["ci"], *theirs(H[tag]))
        bare = lambda e: (e["hr"], [math.exp(e["log"] + z * 1.96 * e["se"]) for z in (-1, 1)])
        number(f"ratio {tag}, inside projects", *ratio(f"{m}, inside repositories", v), *bare(alt[f"inside_repositories|{tag}"]))
        if alone:
            continue
        e = SE["S1 at most 50 claims of a kind per repository"][res][k]
        number(f"ratio {tag}, at most 50 per project", e["est"], e["ci"], *bare(alt[f"cap50|{tag}"]))
    return out


def agree(p: dict) -> bool:
    a, b = p["study"], p["recount"]
    if p["type"] == "count":
        return abs(a - b) <= max(3, .005 * max(a, b))
    ci, width = p["study_ci"], (p["study_ci"][1] - p["study_ci"][0]) if p["study_ci"] else 0
    room, printed = max(width, 1e-4), 1e-5  # the study prints five decimals
    return abs(a - b) <= .05 * room + printed and all(abs(x - y) <= .2 * room + printed for x, y in zip(ci or (), p["recount_ci"] or ()))


def main(argv: list[str]) -> None:
    if "--same-files" in argv:
        return same_files([a for a in argv if not a.startswith("--")])
    src = ROOT / "results/recount"
    locked = {l.split()[1].removeprefix("./"): l.split()[0] for l in (src / "LOCKED").read_text().splitlines()}
    for n, want in locked.items():
        assert hashlib.sha256((src / n).read_bytes()).hexdigest() == want, f"{n} is not the locked file"
    ps = pairs()
    same = {r["what"]: r for r in json.loads((src / "same-files.json").read_text())["rows"]}
    cap = json.loads((ROOT / "results/afterwards/draws.json").read_text())["cap"]
    for p in ps:
        p["agree"] = agree(p)
        if not p["agree"]:
            p["why"] = reason(p, same, cap)
    out = {"compared": len(ps), "counts": sum(p["type"] == "count" for p in ps), "estimates": sum(p["type"] == "estimate" for p in ps), "agree": sum(p["agree"] for p in ps), "pairs": ps}
    (src / "compare.json").write_text(json.dumps(out, indent=1) + "\n")
    print({k: v for k, v in out.items() if k != "pairs"})
    left = [p for p in ps if not p["agree"]]
    for p in left:
        print(p["what"], "|", p["study"], p.get("study_ci"), "|", p["recount"], p.get("recount_ci"), "|", p["why"])
    if any(p["why"] is None for p in left):
        raise SystemExit(f"{sum(p['why'] is None for p in left)} differences without a known reason")


if __name__ == "__main__":
    main(sys.argv[1:])
