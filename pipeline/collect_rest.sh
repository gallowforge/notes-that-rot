#!/usr/bin/env bash
# Steps 10 to 12 of FULL-RUN.md, one after the other, once steps 8 and 9 are done. Runs as a unit of its own, so that nothing depends on a session.
# It stops, and says why, instead of going on: when a step leaves no complete result, or when more than 5% of a run failed for another reason than "gone".
# Prints counts of repositories and failures, never a result. Given again, it goes on where it stopped: every step skips what is done.
set -euo pipefail
cd "$(dirname "$0")"
data="$(cd .. && pwd)/data"
say() { echo "$(date '+%F %T') $*"; }
running() { case "$(systemctl --user show "$1" -p ActiveState --value)" in active | activating | reloading | deactivating) return 0 ;; esac; return 1; }
finish() { while running "$1"; do sleep 20; done; say "$1 has ended"; }
lines() { wc -l < "$1"; }
records() { find "$data/stream/$1/repos" -name '*.json.gz' | wc -l; }
step() { local n=$1 unit=$2; shift 2; until NTR_WORKERS=$n ./run.sh detach "$unit" "$@"; do say "$unit cannot start yet"; sleep 120; done; finish "$unit"; }

healthy() { # RUN: at most 5% of its repositories failed for a reason other than "gone"
  .venv/bin/python - "$data/stream/$1/stats.jsonl" <<'P'
import json, sys
last = {}
for line in open(sys.argv[1]):
    r = json.loads(line)
    last[r["full_name"]] = r.get("error") or r.get("history_error") or ""
bad = [e for e in last.values() if e and not e.startswith("gone")]
print(f"{len(last)} repositories, {sum(e.startswith('gone') for e in last.values())} gone, {len(bad)} failed otherwise")
sys.exit(len(bad) > 0.05 * len(last))
P
}

finish ntr-cohort
finish ntr-walk
[ -s "$data/sample/full_fresh.jsonl" ] || { say "STOP: the walk left no sample"; exit 3; }
healthy cohort || { say "STOP: too many failures in the cohort"; exit 3; }
say "cohort: $(records cohort) records of $(lines "$data/sample/full_cohort.jsonl"); fresh sample: $(lines "$data/sample/full_fresh.jsonl") repositories"
step 5 ntr-fresh stream fresh ../data/sample/full_fresh.jsonl
healthy fresh || { say "STOP: too many failures in the fresh sample"; exit 3; }
say "fresh: $(records fresh) records"
for run in cohort fresh; do
  extra=(); [ "$run" = cohort ] && extra=(--calibrate)
  # what failed for a passing reason gets another pass, then what met a time limit its one second attempt, alone
  step 5 "ntr-$run-open" stream "$run" "../data/sample/full_$run.jsonl" "${extra[@]}"
  .venv/bin/python -m ntr.fullrun again "$run"
  n=$(lines "$data/sample/${run}_again.jsonl"); say "$run: $n met a time limit"
  [ "$n" = 0 ] || step 1 "ntr-$run-again" stream "$run" "../data/sample/${run}_again.jsonl" "${extra[@]}"
  .venv/bin/python -m ntr.stream "$run" "../data/sample/full_$run.jsonl" --close
  [ "$(records "$run")" = "$(lines "$data/sample/full_$run.jsonl")" ] || { say "STOP: $run has $(records "$run") records"; exit 3; }
done
say "COLLECTION COMPLETE"
