"""All result tables of the study in one page, straight from the result files: no number is typed, no sentence says what a number means.

    python -m ntr.tables RUN [--held-out] OUT.md

It stops when a result file is missing. The verdicts are those of `ntr.verdict`, copied as they stand; this program gives none.
"""

import json
import sys
from pathlib import Path

from .labels import FOLDER
from .numbers import KIND, ci, est, of, v
from .paths import DATA_DIR

KINDS, DAYS = ("path", "command", "version"), (30, 90, 180, 365)
NAME = {"agent": "instruction files", "doc": "README, CONTRIBUTING"}
USES = {"commits": "every commit", "agent": "commits marked as made with an agent", "agent_or_bot": "those and commits by bots", "uniform": "one use a day"}


def row(*cells: object) -> str:
    return "| " + " | ".join(str(c) for c in cells) + " |"


def head(*cells: str) -> list[str]:
    return [row(*cells), "|" + "---|" * len(cells)]


def share(x: dict | None, d: int = 1) -> str:
    return "" if not x or x.get("est") is None else est(x, d, 100) if x.get("ci") else v(x["est"], d, 100)


def num(x: dict | None, d: int = 2, sign: bool = False) -> str:
    return "" if not x or not {"est", "hr", "points_per_quarter"} & set(x) else est(x, d, 1, sign) if x.get("ci") else v(x["est"], d)


def exact(p: float | None) -> str:
    return "" if p is None else "< 0.0001" if p < 0.0001 else f"{p:.4f}"


def sample(S: dict) -> list[str]:
    rows = [row(k.strip(), f"{n:,}") for k, n in S["accounting"].items()] + [row(f"instruction files left out: {k}", f"{n:,}") for k, n in S["files_excluded"].items()]
    return ["## 1. Sample", "", *head("What", "Number"), row("repositories analysed", f"{S['repositories_analysed']:,}"), *rows]


def controls(C: dict) -> list[str]:
    def found(x: dict) -> str:
        return "; ".join(f"{k.replace('_', ' ')} {json.dumps(y) if isinstance(y, list) else y}" for k, y in x.items() if k not in ("expected", "as_expected", "cases", "cells") and not isinstance(y, dict))

    out = ["## 2. Controls with a known answer", "", *head("Control", "Expected", "Found", "As expected")]
    out += [row(k, x["expected"], found(x), "yes" if x["as_expected"] else "**no**") for k, x in C.items() if "as_expected" in x]
    five = next(x for k, x in C.items() if k.startswith("N5"))
    out += ["", *head("Coin splits for the bootstrap (N5)", "Share with p below 0.05", "Factor on the interval")]
    out += [row(k, share({"est": x.get("share_with_p_below_0.05")}), x.get("factor_on_intervals_for_5_percent", x.get("why", ""))) for k, x in five.items() if isinstance(x, dict)]
    return out + ["", f"Factor on the errors of the hazard ratios: {C['calibrated']['factor_on_hazard_ratios']}."]


def labels() -> list[str]:
    out = ["## 3. Validation: how often a verdict of the program is confirmed", "", *head("Packet", "Items", "Labels", "Confirmed (95% interval)")]
    agree = []
    for f in sorted(FOLDER.glob("packet-*-results.json")):
        d, p = json.loads(f.read_text()), f.name.removesuffix("-results.json")
        for s in ("pass_A", "pass_B", "resolved", "audited"):
            for k, x in (d.get(s) or {}).get("claims", {}).items():
                if "verdict_confirmed" in x and s != "audited":
                    out.append(row(p, f"claims called {k.split('/')[1]}, {k.split('/')[0]}", s, of(x["verdict_confirmed"])))
            out += [row(p, f"events, {k}", s, of(x["real"])) for k, x in (d.get(s) or {}).get("events", {}).items()]
            if s != "audited":
                out += [row(p, f"claims called still true, {k}: in fact false", s, share({"est": x["missed"]["share"], "ci": x["missed"]["ci95"]}) + "%") for k, x in (d.get(s) or {}).get("missed_staleness", {}).items()]
        agree += [row(p, k.replace("_", " "), x["n"], v(x["agreement"], 1, 100), num({"est": x["kappa"], "ci": x["ci95"]})) for k, x in d.get("agreement", {}).items() if x["n"]]
    return out + ["", *head("Packet", "The two passes", "Items", "Same answer, %", "Kappa"), *agree]


def prevalence(S: dict) -> list[str]:
    out = ["## 5. RQ1: share of checkable claims that are false at the latest commit, %", "", *head("Files", "Claims", "Checkable", "Raw reading, by claim", "Raw reading, by repository", "Corrected with the labels", "False when written, raw", "False when written, corrected")]
    for g in NAME:
        for k in KINDS:
            h, b, c = S["head"][f"{g}/{k}"], S["born"][f"{g}/{k}"], g == "agent"
            out.append(row(f"{NAME[g]}, {KIND[k]}", f"{h['claims']:,}", f"{int(h['flagged_false_of_checkable']['den']):,}", share(h["flagged_false_of_checkable"]), share(h["repository_weighted"]),
                           share(S["cross_section_corrected"].get(k)) if c else "", share(b["flagged_false_of_checkable"]), share(S["born_corrected"].get(k)) if c else ""))
    return out


def decay(S: dict) -> list[str]:
    out = ["## 6. RQ2: going stale", "", *head("Files", "Claims", "Repositories", "Went stale", "Claim-months", "Per 100 claim-months, 2026", "The same by repository", "All follow-up, corrected with the labels", "Share of the events in the ten strongest repositories, %")]
    for g in NAME:
        for k in KINDS:
            d, p = S["decay"][f"{g}/{k}"], S["period"][f"{g}/{k}"]
            out.append(row(f"{NAME[g]}, {KIND[k]}", f"{d['claims']:,}", f"{d['repositories']:,}", f"{d['became_false']:,}", f"{d['claim_months']:,.0f}", num(p["standardised_2026"]), num(p["standardised_2026_repository_weighted"]),
                           num(S["decay_corrected"].get(k)) if g == "agent" else "", v(d["event_concentration"]["top_10_share"], 0, 100)))
    out += ["", *head("Gone stale after, % (removals while true as the competing event)", *(f"{d} days" for d in DAYS))]
    out += [row(f"{NAME[g]}, {KIND[k]}", *(share(x) for x in S["decay"][f"{g}/{k}"]["cif_event"])) for g in NAME for k in KINDS]
    q = [x for x in S["period"]["agent/path"]["by_quarter"]]
    out += ["", *head("Gone stale per 100 claim-months", *q)]
    out += [row(f"{NAME[g]}, {KIND[k]}", *(num((S["period"][f"{g}/{k}"]["by_quarter"].get(x) or {}).get("stale_per_100_claim_months")) for x in q)) for g in NAME for k in KINDS]
    return out


def models(S: dict, C: dict) -> list[str]:
    out = ["## 7. Hazard ratios", "", f"The intervals here are not widened; the four tests, with the factor {C['calibrated']['factor_on_hazard_ratios']}, are in section 4.", "", *head("Model", "Variable", "Hazard ratio", "p", "Events", "Repositories")]
    for n, m in S["models"].items():
        out += [row(n, var, num(x), exact(x["p"]), m["events"], m.get("repositories", m.get("repositories_with_events", ""))) for var, x in (m.get("hazard_ratio") or {}).items() if x] if m.get("fitted") else [row(n, "", "not fitted", "", m.get("events", ""), "")]
    return out


def correction(S: dict) -> list[str]:
    B = S["breaking_changes"]
    q = list(B["agent/path"]["by_quarter"])
    out = ["## 8. RQ3: corrected in the breaking commit, and repaired later", "", *head("Breaking changes corrected in the same commit, %", *q)]
    out += [row(f"{NAME[g]}, {KIND[k]}", *(f"{share(x['share_corrected_at_once'], 0)} of {x['breaking_changes']}" if (x := B[f"{g}/{k}"]["by_quarter"].get(c)) and x["breaking_changes"] else "" for c in q)) for g in NAME for k in KINDS]
    out += ["", *head("Slope of the share left stale, points per quarter", "Not corrected", "Crude", "Claim age in the model", "The same, inside repositories")]
    for k in KINDS:
        for grace, t in B[f"agent/{k}"]["trend_of_share_left_stale"].items():
            out.append(row(KIND[k], grace.removeprefix("not corrected "), *(num(t.get(m), 1, True) for m in ("crude", "adjusted_for_claim_age", "adjusted_for_claim_age, inside repositories"))) if t.get("fitted") else row(KIND[k], grace.removeprefix("not corrected "), "too few", "", ""))
    out += ["", *head("Stale claims", "Went stale", "Repaired, %", "Repaired without counting deleted files, %", "Median days to repair", *(f"Not repaired after {d} days, %" for d in DAYS))]
    for g in NAME:
        for k in KINDS:
            r = S["repair"][f"{g}/{k}"]
            med = r.get("median_days_to_repair")
            out.append(row(f"{NAME[g]}, {KIND[k]}", r["events"], share(r.get("repaired")), share(r.get("repaired_not_counting_whole_file_deletions")), "" if med is None else v(med, 0) + (f" ({', '.join('no end' if x is None else v(x, 0) for x in r['median_ci'])})" if r.get("median_ci") else ""),
                           *(share(x) for x in r.get("still_unrepaired_after") or [{}] * 4)))
    return out


def replay(S: dict) -> list[str]:
    out = ["## 9. RQ4: the policies", "", "Each cell: by use / by repository. The intervals of the results that carry a statement are in sections 4 and 10."]
    for u in USES:
        out += ["", f"### A use is: {USES[u]}", "", *head("Claims", "Uses", "Uses of a stale claim", "Stale per 1,000 uses", "The same by repository")]
        out += [row(KIND[k], f"{t['uses']:,}", f"{t['stale_uses']:,}", num(t["stale_per_1000_uses"]), num(t["stale_per_1000_uses_repository_weighted"])) for k in KINDS if (t := S["replay"].get(f"{u}/agent/{k}")) and t["uses"]]
        out += ["", *head("Policy", *(f"{KIND[k]}: {m}" for k in KINDS for m in ("caught, %", "false alarms, %", "checks per use")))]
        two = lambda p, m, s, d: " / ".join("" if (x := (p.get(m + w) or {}).get("est")) is None else v(x, d, s) for w in ("", "_repository_weighted"))
        for pol in S["replay"][f"{u}/agent/path"]["policies"]:
            out.append(row(pol, *(two(S["replay"][f"{u}/agent/{k}"]["policies"].get(pol, {}), m, s, d) for k in KINDS for m, s, d in (("recall", 100, 1), ("false_alarm_rate", 100, 1), ("checks_per_use", 1, 3)))))
    return out


def strongest(I: list[dict]) -> list[str]:
    out = ["## 10. Every headline number without its strongest repository and without the five strongest", "", "Intervals with the factors of the controls.", "", *head("Number", "Value", "Lowest and highest without one", "The strongest", "Without the five strongest", "Hangs on")]
    d = lambda x: 4 if abs(x) < 0.1 else 2
    for x in I:
        e, five = x["estimate"], x["without_the_five_strongest"] or {}
        s = (x.get("strongest") or {}).get("repository", "")
        out.append(row(x["what"], f"{v(e, d(e))} ({ci(x['ci'], d(e))})" if e is not None and x["ci"] else "", f"{v(x['lowest'], d(e))} to {v(x['highest'], d(e))}" if x.get("lowest") is not None else "", f"`{s}`" if s else "",
                       f"{v(five['estimate'], d(e))} ({ci(five['ci'], d(e))})" if five.get("ci") else "", x["conclusion"]))
    return out


def choices(D: dict, R: dict) -> list[str]:
    out = ["## 11. Under every other choice of section 8.6", "", *head("Result", "Claims", "Main", "Rows that differ")]
    out += [row(r["result"], KIND.get(r["kind"], r["kind"]), num({"est": r["est"], "ci": r["ci"]}), "none" if r["robust"] else "; ".join(x["choice"] for x in r["differs_under"])) for r in D["results"]]
    out += ["", "## 12. Under the measured label error", "", *head("Scenario", "Results", "Change direction", "Change significance", "Move by more than 10%")]
    return out + [row(f"{s} {R['scenarios'][s]}", x["results"], *(len(x[c]) for c in ("direction", "significance", "size"))) for s, x in R["summary"].items()]


def settled(M: dict) -> list[str]:
    out = ["## 13. The breaking changes against a program that shares no code with the checker", "", *head("The checker says", "Breaking changes", "Settled", "Contradicted, of those settled")]
    return out + [row(k, f"{x['changes']:,}", of(x["settled"]), of(x["contradicted_of_settled"], 1) if x["contradicted_of_settled"]["n"] else "") for k, x in M["breaking_changes"].items()]


def named(N: dict | None) -> list[str]:
    out = ["## 14. Without the claims written before their note had the name of an instruction file", "", "Added after the plan was public and before any result on the held-out repositories (`DEVIATIONS.md`, 25 December 2026).", ""]
    if not N:
        return out + ["Not computed for these runs."]
    out += [f"Claims left out: {sum(N['claims_left_out'].values()):,}.", "", *head("Result", "Claims", "Main analysis", "Without them", "Differs")]
    return out + [row(x["result"], KIND[x["kind"]], num(x["main"]), num(x["without_the_early_claims"]), "**yes**" if x["differs"] else "no") for x in N["results"]]


def page(base: Path, held: str) -> str:
    load = lambda n: json.loads((base / f"{n}{held}.json").read_text())
    S, C = load("study"), load("controls")
    M = json.loads((FOLDER / "settled" / ("results-held-out.json" if held else "results.json")).read_text())
    said = "\n".join(x for x in (base / f"verdicts{held}.md").read_text().split("\n")[4:])
    parts = [sample(S), controls(C), labels(), ["## 4. Verdicts", "", said.strip()], prevalence(S), decay(S), models(S, C), correction(S), replay(S), strongest(load("influence")), choices(load("sensitivity"), load("robust")), settled(M), named(load("named") if held or (base / "named.json").exists() else None)]
    top = ["# Result tables: " + ("the held-out repositories" if held else "data already seen, no result of the study"), "",
           f"Generated by `python -m ntr.tables`. Runs: {', '.join(S['runs'])}. Claim grammar {S['grammar']}, history rules {S['history_rules']}. The plan is `PROTOCOL.md`; an interval in brackets is a 95% interval over repositories.", ""]
    return "\n".join(top) + "\n\n".join("\n".join(p) for p in parts) + "\n"


def main(argv: list[str]) -> None:
    run, out = (a for a in argv if not a.startswith("--"))
    Path(out).write_text(page(DATA_DIR / "stream" / run, "_held_out" if "--held-out" in argv else ""))
    print("written", out)


if __name__ == "__main__":
    main(sys.argv[1:])
