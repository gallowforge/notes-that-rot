"""Read the records, apply the file rules (dictionary 5.1) and the population (5.2), replay every claim."""
import gzip, json, glob, os, sys, pickle, math
from itertools import accumulate
from multiprocessing import Pool
import core

DOCTYPES = None


def read(path):
    with gzip.open(path) as fh:
        return json.loads(fh.read())


def fingerprints(rec):
    """list of (fid, group, norm_hash, sketch) after mirrors are dropped; plus mirrored fids"""
    out, mirrored = {}, set()
    h = rec.get("history") or {}
    head = rec.get("head") or {}
    for f in head.get("files", []):
        if f.get("mirror_of"):
            mirrored.add(f["path"])
        else:
            out[f["path"]] = (f["group"], f.get("norm_hash"), f.get("sketch"))
    for f in h.get("ended_files", []):
        if f.get("mirror_of"):
            mirrored.add(f["fid"])
        else:
            out[f["fid"]] = ("agent", f.get("norm_hash"), f.get("sketch"))
    for f in h.get("files", []):
        if f["group"] == "doc" and f["fid"] not in mirrored:
            if f.get("sketch") is not None or f.get("norm_hash"):
                out[f["fid"]] = ("doc", f.get("norm_hash"), f.get("sketch"))
            elif f["fid"] not in out:
                out[f["fid"]] = ("doc", None, None)
    return out, mirrored


def first_pass(path):
    rec = read(path)
    meta = rec["meta"]
    info = dict(path=path, name=meta["full_name"], source=meta["source"], error=rec.get("error"),
                history_error=rec.get("history_error"), last_day=rec.get("last_day"), gv=rec.get("gv"), hv=rec.get("hv"))
    h = rec.get("history") or {}
    info["timeout"] = bool((h.get("stats") or {}).get("timeout"))
    info["nrows"] = len(h.get("rows") or [])
    fps, mirrored = fingerprints(rec) if not rec.get("error") else ({}, set())
    info["fps"] = fps
    info["mirrored"] = mirrored
    return info


def find_copies(infos, threshold=0.8):
    """returns {repo index: set of dropped fids}"""
    files = []
    for i, r in enumerate(infos):
        for fid, (g, nh, sk) in r["fps"].items():
            files.append((i, fid, nh, set(sk) if sk else set()))
    dropped = {}

    def drop(k):
        dropped.setdefault(files[k][0], set()).add(files[k][1])

    byhash = {}
    for k, f in enumerate(files):
        if f[2]:
            byhash.setdefault(f[2], []).append(k)
    for ks in byhash.values():
        if len({files[k][0] for k in ks}) > 1:
            for k in ks:
                drop(k)
    index = {}
    for k, f in enumerate(files):
        for v in sorted(f[3])[:16]:
            index.setdefault(v, []).append(k)
    seen = set()
    for ks in index.values():
        if len(ks) < 2 or len(ks) > 400:
            continue
        for x in range(len(ks)):
            a = ks[x]
            for b in ks[x + 1:]:
                if files[a][0] == files[b][0]:
                    continue
                key = (a, b)
                if key in seen:
                    continue
                seen.add(key)
                if core.similarity(files[a][3], files[b][3]) >= threshold:
                    drop(a)
                    drop(b)
    return dropped


def file_cat(t):
    t = t or ""
    if "copilot" in t.lower():
        return "copilot"
    if t in ("AGENTS.md", "CLAUDE.md"):
        return t
    return "other"


def process_rows(rec, dropped):
    """claims of the population with their replay; dropped = fids not counted"""
    h = rec["history"]
    meta = rec["meta"]
    chain = h["chain"]
    offset = chain["offset"]
    times = chain["times"]
    ct = list(accumulate(times, max))
    latest_pos = offset + len(times) - 1
    latest_time = times[-1]
    files = {f["fid"]: f for f in h["files"]}
    out = []
    for r in h["rows"]:
        if r["born_verdict"] != "true" or r.get("truncated") or r.get("prevalent"):
            continue
        if r["fid"] in dropped:
            continue
        ev = r["event"]
        days = r["event_days"]
        kind = core.kind_of(r["ctype"])
        c = dict(group=r["group"], kind=kind, born=r["born_time"], days=days, born_idx=r["born_idx"],
                 ftype=file_cat(r["file_type"]), exact=r.get("born_reason") == "exact", observed=r["observed_days"],
                 stale=ev == "became_false",
                 comp=ev == "removed_true" and not r.get("moved"),
                 end_idx=r["end_idx"], removed_with_file=bool(r.get("removed_with_file")))
        age_file = (r["born_time"] - files[r["fid"]]["first_time"]) / core.DAY
        c["fage"] = 0 if age_file <= 0.5 else (1 if age_file <= 90 else 2)
        c["corrected"] = c["comp"] and r.get("removal_verdict") == "false" and not c["removed_with_file"]
        c["ended_break"] = c["comp"] and r.get("removal_verdict") == "false" and c["removed_with_file"]
        f = None
        if c["stale"]:
            f = r["false_idx"]
            c["false_idx"] = f
            c["repair"] = r["repair"]
            c["repair_days"] = r["repair_days"]
            c["repaired"] = r["repair"] in ("removed", "target_restored")
            c["repair_by_end"] = r["repair"] == "removed" and c["removed_with_file"]
        bidx = f if c["stale"] else r["end_idx"]
        c["break_commit"] = bidx if (c["stale"] or c["corrected"]) else None
        if c["break_commit"] is not None:
            i = c["break_commit"] - offset
            c["trace"] = chain["trace"][i] if 0 <= i < len(chain["trace"]) else 0
        # replay
        ended = ev in ("removed_true", "censored_nc") or (c["stale"] and r["repair"] in ("removed", "target_restored", "merged"))
        last = r["end_idx"] - 1 if ended else latest_pos
        versions = []
        moves = r.get("moves") or []
        seq = [(None, r["fid"])] + [(p, fid) for p, fid in moves]
        for k, (p, fid) in enumerate(seq):
            lo = -1 if p is None else p
            hi = seq[k + 1][0] if k + 1 < len(seq) else 10 ** 12
            fl = files.get(fid)
            if fl:
                versions += [v for v in fl["version_idx"] if lo <= v < hi]
        rp = core.replay(r["born_idx"], last, f, r["line_touch"], r["target_touch"], r["struct_touch"], versions, ct,
                         offset, r["ctype"])
        c["rp"] = rp
        if c["stale"]:  # variants used by the label-error runs: still true, or corrected in the breaking commit
            a = (r["born_idx"], last, None, r["line_touch"], r["target_touch"], r["struct_touch"], versions, ct, offset,
                 r["ctype"])
            c["rp_true"] = core.replay(*a)
            c["rp_corr"] = core.replay(a[0], f - 1, *a[2:])
        tgt = str(r["target"]).strip("/")
        note = r["file"].strip("/")
        c["folder"] = tgt.split("/")[0].lower()
        c["cannot_break"] = (kind == "path" and c["exact"] and not moves and ev != "removed_true"
                             and (note == tgt or note.startswith(tgt + "/")))
        out.append(c)
    return out, latest_time


def second_pass(arg):
    info, dropped = arg
    rec = read(info["path"])
    claims, latest = process_rows(rec, dropped)
    h = rec["history"]
    meta = rec["meta"]
    # commit times per quarter, for the balanced panel
    times = h["chain"]["times"]
    qs = sorted({core.period_of(t) for t in times})
    first_note = min([f["first_time"] for f in h["files"] if f["group"] == "agent" and f["fid"] not in dropped] or [None],
                     key=lambda x: x)
    return dict(name=info["name"], source=info["source"], stars=meta.get("stars") or 0, claims=claims, periods=qs,
                first_note=first_note, shallow=bool(h.get("shallow")))


def load_all(packet, copy_rule=True):
    paths = sorted(glob.glob(os.path.join(packet, "records", "cohort", "*.json.gz"))) + \
        sorted(glob.glob(os.path.join(packet, "records", "fresh", "*.json.gz")))
    with Pool(6) as pool:
        infos = pool.map(first_pass, paths, chunksize=8)
    days = {i["last_day"] for i in infos if not i["error"]}
    assert days == {"2026-12-23"}, days
    assert {(i["gv"], i["hv"]) for i in infos} == {("1.1", "3")}
    names = [i["name"].lower() for i in infos]
    assert len(set(names)) == len(names)
    dropped = find_copies(infos) if copy_rule else {}
    funnel = {}
    jobs = []
    for src in ("cohort", "fresh"):
        funnel[src] = dict(records=0, error=0, no_note_left=0, history_error=0, timeout=0, no_rows=0, analysed_history=0,
                           files_mirror=0, files_copy=0, repos_with_a_copy=0, errors={})
    for k, i in enumerate(infos):
        F = funnel[i["source"]]
        F["records"] += 1
        if i["error"]:
            F["error"] += 1
            key = str(i["error"]).split(":")[0]
            F["errors"][key] = F["errors"].get(key, 0) + 1
            continue
        d = set(dropped.get(k, set()))
        F["files_mirror"] += len(i["mirrored"])
        F["files_copy"] += len(d)
        F["repos_with_a_copy"] += bool(d)
        notes = [fid for fid, v in i["fps"].items() if v[0] == "agent" and fid not in d]
        if not notes:
            F["no_note_left"] += 1
            continue
        if i["history_error"]:
            F["history_error"] += 1
            continue
        if i["timeout"]:
            F["timeout"] += 1
            continue
        if not i["nrows"]:
            F["no_rows"] += 1
            continue
        F["analysed_history"] += 1
        jobs.append((i, d | i["mirrored"]))
    with Pool(6) as pool:
        repos = pool.map(second_pass, jobs, chunksize=4)
    return repos, funnel


if __name__ == "__main__":
    packet, out, rule = sys.argv[1], sys.argv[2], sys.argv[3] != "nocopy"
    repos, funnel = load_all(packet, rule)
    with open(out, "wb") as fh:
        pickle.dump((repos, funnel), fh, protocol=4)
    print(json.dumps(funnel), len(repos), sum(len(r["claims"]) for r in repos))
