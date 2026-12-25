"""Every prediction of the public plan in the plan's own words, beside what became of it.

    python -m ntr.judged            reads results/held-out and PROTOCOL.md, writes results/held-out/judged.json and JUDGED.md

The words are cut out of `PROTOCOL.md`, section 3 and 8.7, whose SHA-256 has to be that of the public version 1.2; nothing is worded again here. The
answers come from `ntr.verdict`, which was public before the first held-out repository was opened and is the only program that gives them. Two predictions of
the plan had no program of their own: the larger claim at the end of section 3, and N1 to N5, P1 and P2, whose limits `ntr.controls` applies. All records of the
held-out repositories are in every number; the two samples and every single repository are looked at as section 8.8 says.
"""

from __future__ import annotations

import hashlib
import json
import re

from .paths import ROOT

PLAN = "5824eab0d69491a4cafdc707660462a1928071a16e078800d51e010a1bd16627"  # PROTOCOL.md of release v1.2, 24 December 2026
RESULTS = ROOT / "results" / "held-out"
KINDS = ("path", "command", "version")
WITHOUT_A_CHECK = ("never", "age>7d", "age>30d", "age>90d", "age>180d", "touched", "touched-struct")
# row of the plan's table "what speaks against it" -> the names under which ntr.verdict answers it; seen: the result was known on the slice before the plan
ROWS = {
    "H2d, documents against notes, path": ("tests", "H2d ", False), "H3a, commands repaired faster": ("tests", "H3a ", False),
    "H3b, versions against paths, repair": ("tests", "H3b ", False), "H4, structural trigger against 7-day time-to-live, paths": ("tests", "H4 ", False),
    "Versions go stale faster than paths": ("findings", "version claims go stale faster", True), "The first 30 days are the most dangerous (path)": ("findings", "a path claim is more likely", True),
    "More is corrected in the same commit (path, command)": ("findings", "the share of breaking changes", True), "A 30-day time-to-live misses more than 5% (path)": ("findings", "a 30-day time-to-live", True),
    "The structural touch flag raises fewer false alarms than an age limit (path)": ("findings", "the structural touch flag", True),
}


def plan(text: str | None = None) -> str:
    raw = (ROOT / "PROTOCOL.md").read_bytes()
    if hashlib.sha256(raw).hexdigest() != PLAN:
        raise SystemExit("PROTOCOL.md is not the public version 1.2: nothing is judged")
    return raw.decode()


def wording(P: str) -> dict:
    """What the plan predicts and what it says would speak against it, verbatim."""
    part = P[P.index("## 3. Research questions"):P.index("## 4. Population")]
    rows = [[c.strip() for c in l.strip("|").split("|")] for l in part.splitlines() if l.startswith("|")]
    table = {r[0]: {"means": r[1], "against": r[2]} for r in rows if len(r) == 3 and r[0] in ROWS}
    if set(table) != set(ROWS):
        raise SystemExit(f"rows of the plan not found: {set(ROWS) - set(table)}")
    for h in ("H2d", "H3a", "H3b", "H4"):
        m = re.search(rf"^- \*\*{h} \((.*?)\)[^*]*\*\* (.*?)(?=^- |^\n)", part, flags=re.S | re.M)
        name = next(n for n in table if n.startswith(h))
        table[name] |= {"direction": m[1], "wording": " ".join(m[2].split())}
    larger = part[part.index("The larger claim of the study"):].strip()
    control = {r[1]: {"what": r[2], "expected": r[3], "if_it_fails": r[4]} for l in P[P.index("### 8.7"):P.index("### 8.8")].splitlines() if l.startswith("| ") and len(r := l.split(" | ")) >= 4 and (r := ["", *[c.strip("| ") for c in r]]) and re.fullmatch(r"[NP]\d", r[1])}
    return {"rows": table, "larger": " ".join(larger.split()), "controls": control}


def larger(replay: dict) -> dict:
    """The larger claim: uses changed by each policy without a check (stale ones missed, true ones flagged), per 1,000, in both weightings.
    By repository it is the share missed plus the share of true uses flagged, the second taken over all uses with the first."""
    out = {}
    for k in KINDS:
        x = replay[f"commits/agent/{k}"]
        stale, by_repo = x["stale_uses"] / x["uses"], x["stale_per_1000_uses_repository_weighted"]["est"] / 1000
        for p in WITHOUT_A_CHECK:
            y = x["policies"][p]
            out[f"{k}, {p}"] = {"by_use": round(1000 * (stale * (1 - y["recall"]["est"]) + (1 - stale) * y["false_alarm_rate"]["est"]), 2),
                                "by_repository": round(y["missed_per_1000_uses_repository_weighted"]["est"] + 1000 * (1 - by_repo) * y["false_alarm_rate_repository_weighted"]["est"], 2)}
    least = {w: min(out.items(), key=lambda i: i[1][w]) for w in ("by_use", "by_repository")}
    wrong = {w: all(v[w] < 1 for v in out.values()) for w in ("by_use", "by_repository")}
    return {"uses_changed_per_1000": out, "least": {w: {"policy": n, "per_1000": v[w]} for w, (n, v) in least.items()}, "wrong_by_the_plan": any(wrong.values())}


def judge() -> dict:
    W = wording(plan())
    V, S, C = (json.loads((RESULTS / f"{n}.json").read_text()) for n in ("verdicts", "study", "controls"))
    out = {"plan": {"file": "PROTOCOL.md", "sha256": PLAN, "release": "v1.2"}, "predictions": [], "controls": []}
    for name, (where, start, seen) in ROWS.items():
        got = {n: x for n, x in V[where].items() if n.startswith(start)}
        if not got:
            raise SystemExit(f"no answer for {name}")
        for n, x in got.items():
            word = x["verdict"]
            against = W["rows"][name]["against"]
            out["predictions"].append({"prediction": name, "judged_as": n, **W["rows"][name], "seen_on_the_slice_before_the_plan": seen, "verdict": word, "before_the_checks": x["answer_before_the_checks"],
                                       "the_plan_names_this_answer_as_speaking_against_it": bool(re.search(rf"\b{re.escape(word)}\b", against)), "result": x.get("result"), "p": x.get("p"), "level": x.get("level"), "notes": x["notes"], "samples": x.get("samples")})
    out["larger_claim"] = {"wording": W["larger"], **larger(S["replay"])}
    for c, w in W["controls"].items():
        got = {n: x for n, x in C.items() if n.startswith(c + " ")}
        if not got:
            raise SystemExit(f"no result for control {c}")
        out["controls"].append({"control": c, **w, "as_expected": all(x["as_expected"] for x in got.values()), "result": got})
    return out


def page(J: dict) -> str:
    e = lambda x: f"{x['est']:.3g} ({x['ci'][0]:.3g} to {x['ci'][1]:.3g})"
    show = lambda r: "" if not r else e(r) if "est" in r else "; ".join(e(x) for x in r.values())
    out = ["# What became of every prediction", "", "Generated by `python -m ntr.judged`. The first three columns are cut from `PROTOCOL.md`, version 1.2; the answers are those of `ntr.verdict`.", "",
           "| Prediction | It means | What speaks against it | Known on the slice before the plan | Result | Answer | Notes |", "|---|---|---|---|---|---|---|"]
    out += [f"| {x['judged_as']} | {x['means']} | {x['against']} | {'yes' if x['seen_on_the_slice_before_the_plan'] else 'no'} | {show(x['result'])} | {x['verdict']}{' (speaks against it)' if x['the_plan_names_this_answer_as_speaking_against_it'] else ''} | {'; '.join(x['notes'])} |" for x in J["predictions"]]
    L = J["larger_claim"]
    out += ["", L["wording"], "", f"The policy without a check that changed the fewest uses: {L['least']['by_use']['policy']}, {L['least']['by_use']['per_1000']} per 1,000 by use; {L['least']['by_repository']['policy']}, {L['least']['by_repository']['per_1000']} by repository. "
            + ("By its own words the claim is wrong." if L["wrong_by_the_plan"] else "By its own words the claim is not wrong."), "", "| Control | Expected | As expected |", "|---|---|---|"]
    out += [f"| {x['control']} | {x['expected']} | {'yes' if x['as_expected'] else '**no**'} |" for x in J["controls"]]
    return "\n".join(out) + "\n"


def main() -> None:
    J = judge()
    (RESULTS / "judged.json").write_text(json.dumps(J, indent=1))
    (RESULTS / "JUDGED.md").write_text(page(J))
    print(page(J))


if __name__ == "__main__":
    main()
