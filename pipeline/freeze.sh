#!/usr/bin/env bash
# Steps 13 and 14 of FULL-RUN.md: checksums over everything that was collected, and the answers of GitHub packed into one file. Changes no record.
set -euo pipefail
cd "$(dirname "$0")/../data"
[ "$(tail -1 logs/ntr-chain.log | grep -c 'COLLECTION COMPLETE')" = 1 ] || { echo "the collection is not complete" >&2; exit 3; }
[ -e frozen/SHA256SUMS ] && { echo "already frozen" >&2; exit 3; }
mkdir -p frozen
nice -n 10 tar --sort=name --mtime='2026-12-25 00:00Z' --owner=0 --group=0 --numeric-owner -cf - cache/gh | nice -n 10 gzip -n -6 > frozen/api-answers.tar.gz
{ find stream/cohort stream/fresh -type f; ls sample/full_cohort.jsonl sample/fresh_candidates.jsonl sample/full_fresh.jsonl sample/full_fresh_decisions.jsonl sample/full_fresh_log.json sample/*_again.jsonl frozen/api-answers.tar.gz logs/full-run-commit.txt; } \
  | LC_ALL=C sort | xargs -d '\n' sha256sum > frozen/SHA256SUMS
chmod -R a-w stream/cohort/repos stream/fresh/repos frozen/SHA256SUMS frozen/api-answers.tar.gz
wc -l < frozen/SHA256SUMS; du -h frozen/api-answers.tar.gz; sha256sum frozen/SHA256SUMS
