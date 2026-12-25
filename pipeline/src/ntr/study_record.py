"""Builds the folder for the public copy of the finished study: public-record/notes-that-rot/. The plan's own folder (`ntr.record`) stays as it was published.

    python -m ntr.study_record              the folder, from committed files
    python -m ntr.study_record --records    also the two archives with the records of the 4,000 projects, in public-record/notes-that-rot-records/

The records go out without the lines of text around a statement. Some of those lines hold e-mail addresses, and one looks like a key; no result uses them (`DATA-DICTIONARY.md`, section 4). Everything else in a record stays as it is,
but for e-mail addresses in other fields and login names in paths of home folders, which are masked. The records as they were frozen and time-stamped stay with the author; their hashes are released. Nothing is uploaded by this program.
"""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import release_texts as T
from .paths import DATA_DIR, ROOT
from .record import INTERNAL, MIT, check_folder, git, sha

OUT = ROOT / "public-record"
DEST, RECORDS = OUT / "notes-that-rot", OUT / "notes-that-rot-records"
KIT = ROOT.parent / "paper-kit"
KIT_OUT = KIT / "out"
KIT_FILES = ("paper", "pyproject.toml", ".python-version", "tools.lock", "uv.lock", "kit", "templates", "styles", "fonts", "tools")  # the program without other papers, examples and tests
PAPERS = ("notes-that-rot-short", "notes-that-rot-full")
TO_FILL = "to be filled in at publication"  # stands in both texts where the address of the data and code belongs
TEXT_FIELDS = ("ltext", "span", "false_subject", "false_changes")
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.I)
FINE = re.compile(r"example\.|@v?\d|noreply|\.(md|js|ts|py|json)$", re.I)
LOGIN = re.compile(r'(?<![\w./\]-])(/(?:home|Users)/|[A-Za-z]:(?:\\\\|/)Users(?:\\\\|/))([\w.-]+)(?=[/\\"])')  # in the text of a JSON file, where a backslash stands twice
NOBODY = {"user", "username", "runner", "ubuntu", "node", "app", "agent", "agents", "you", "yourname", "yourusername", "vscode", "coder", "name", "me", "root", "public", "shared", "dev", "developer", "admin", "claude", "git", "linuxbrew", "pi", "docker", "vagrant", "builder"}
EXCERPTS = re.compile(r"^validation/(packet-[\w-]+/(claims|events|still)\.(md|jsonl)|pilot_\w*(sheet|sample)\w*\.\w+|pilot_\w*labels\.jsonl|recall-v\d/(recall_sheet\.txt|missed\.jsonl|recall_files\.jsonl)|versions-v1/.*|(docs|heldout)-disagreements/items\.md|period-check/items\.jsonl|settled/packet_answers\.jsonl)$")
KNOWN = {"looks like an e-mail address: paper-kit/styles/ieee.csl",  # the authors of the citation style, in the credits that its licence asks to keep
         "login name in sample/fresh_candidates.jsonl"}  # the name of somebody's public project; the list holds nothing but names of projects, and its hash is public
NOT_OURS_TO_SHOW = (*INTERNAL, "pipeline/text/", "paper/FOR-THE-DESIGNER.md", "release/")


def not_filled(folder: Path) -> list[str]:
    """The texts in which the address of the data and code is still missing."""
    return [f"no address of the data and code in {f}" for n in PAPERS if TO_FILL in (folder / (f := f"paper/{n}/paper.md")).read_text()]


def words(t: str, n: int = 7) -> set[str]:
    w = t.split()
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def lines_of_notes(folder: Path) -> list[str]:
    """Files that hold text of the studied notes: runs of seven words that also stand in a held-back field of a record. A few are chance or a short quotation in a labeller's note."""
    there: dict[str, set[str]] = {}
    for f in sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix not in (".png", ".pdf", ".ttf", ".otf", ".woff2", ".ots")):
        for line in f.read_text(errors="replace").split("\n"):
            for w in words(line):
                there.setdefault(w, set()).add(str(f.relative_to(folder)))
    hits: dict[str, set[str]] = {}

    def look(x, key=""):
        if isinstance(x, dict):
            for k, v in x.items():
                look(v, k)
        elif isinstance(x, list):
            for v in x:
                look(v, key)
        elif isinstance(x, str) and key in TEXT_FIELDS:
            for w in words(x):
                for f in there.get(w, ()):
                    hits.setdefault(f, set()).add(w)

    for run in ("cohort", "fresh", "calib", "fresh215"):
        for p in (DATA_DIR / "stream" / run / "repos").glob("*.json.gz"):
            look(json.loads(gzip.decompress(p.read_bytes())))
    return [f"{len(w)} runs of words from studied notes in {f}: {sorted(w)[0]}" for f, w in sorted(hits.items()) if len(w) > 5]


def held_back(f: str) -> bool:
    return bool(EXCERPTS.match(f))


def internal(f: str) -> bool:
    return f in NOT_OURS_TO_SHOW or any(x.endswith("/") and f.startswith(x) for x in NOT_OURS_TO_SHOW)


def bare(x, key: str = ""):
    """A record without the lines of text, and with e-mail addresses masked."""
    if isinstance(x, dict):
        if key == "gd":  # of the package without a licence nothing is passed on; the scan time is the same in the licensed dataset
            x = {k: v for k, v in x.items() if k == "scanned_at"}
        return {k: bare(v, k) for k, v in x.items() if k not in TEXT_FIELDS}
    if isinstance(x, list):
        return [bare(v, key) for v in x]
    if isinstance(x, str) and "@" in x:
        return MAIL.sub(lambda m: m[0] if FINE.search(m[0]) else "[address]", x)
    return x


def without_logins(text: str) -> str:
    """Some statements are paths in somebody's own home folder. The login name is masked, each with a number of its own, so that two different paths stay different."""
    seen: dict[str, int] = {}
    return LOGIN.sub(lambda m: m[0] if m[2].lower() in NOBODY else f"{m[1]}[login {seen.setdefault(m[2], len(seen) + 1)}]", text)


def one(path: str) -> tuple[str, bytes]:
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", mtime=0) as g:
        g.write(without_logins(json.dumps(bare(json.loads(gzip.decompress(Path(path).read_bytes()))), ensure_ascii=False, separators=(",", ":"))).encode())
    return path, out.getvalue()


def records() -> None:
    RECORDS.mkdir(parents=True, exist_ok=True)
    sums = []
    for run, n in (("cohort", 2000), ("fresh", 2000), ("calib", 500), ("fresh215", 215)):  # the trial data too: the analysis looks for copies in them
        files = sorted(str(p) for p in (DATA_DIR / "stream" / run / "repos").glob("*.json.gz"))
        assert len(files) == n, (run, len(files))
        dest = RECORDS / f"records-{run}.tar"
        with ProcessPoolExecutor(2) as pool, tarfile.open(dest, "w") as tar:
            for path, body in pool.map(one, files, chunksize=40):
                info = tarfile.TarInfo(str(Path(path).relative_to(ROOT)))
                info.size = len(body)
                tar.addfile(info, io.BytesIO(body))
            for f in {"calib": ("calibration_slice.jsonl",), "fresh215": ("fresh_pilot.jsonl",)}.get(run, ()):  # which projects had been seen before
                body = "".join(json.dumps(bare(json.loads(x)), ensure_ascii=False) + "\n" for x in (DATA_DIR / "sample" / f).open()).encode()
                info = tarfile.TarInfo(f"data/sample/{f}")
                info.size = len(body)
                tar.addfile(info, io.BytesIO(body))
        sums.append(f"{hashlib.sha256(dest.read_bytes()).hexdigest()}  {dest.name}")
        print(dest, round(dest.stat().st_size / 1e6), "MB")
    (RECORDS / "SHA256SUMS").write_text("\n".join(sums) + "\n")


def kit() -> list[str]:
    """The program that sets the paper, as it is committed there, without the other papers that lie beside it."""
    in_kit = lambda *a: subprocess.run(["git", "-C", str(KIT), *a], check=True, capture_output=True, text=True).stdout
    for f in in_kit("ls-files", *KIT_FILES).splitlines():
        (DEST / "paper-kit" / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(KIT / f, DEST / "paper-kit" / f)  # with its mode: two of them are commands
    (DEST / "paper-kit/README.md").write_text(T.KIT)
    return ["the paper kit has changes that are not committed"] if in_kit("status", "--porcelain") else []


def main(argv: list[str]) -> None:
    if DEST.exists():
        assert (DEST / "SHA256SUMS").exists() and DEST.parent == OUT, f"{DEST} was not made by this program"
        shutil.rmtree(DEST)  # only this program writes here
    DEST.mkdir(parents=True)
    (DEST / "SHA256SUMS").write_text("")
    tracked, held = git("ls-files").split("\n")[:-1], {}
    problems = [f"not committed: {f}" for f in git("diff", "--name-only", "HEAD").split() if not internal(f)]
    for f in tracked:
        p = ROOT / f
        if internal(f) or not p.exists():
            continue
        if held_back(f):
            held[f] = sha(p.read_bytes())
            continue
        (DEST / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, DEST / f)
    for name in PAPERS:
        pdf = KIT_OUT / name / f"{name}.pdf"
        if pdf.exists() and pdf.stat().st_mtime >= max(p.stat().st_mtime for p in (ROOT / "paper/src").rglob("*") if p.is_file() and p.suffix != ".pyc" and p.name not in ("claims.py", "sentences.txt")):
            shutil.copyfile(pdf, DEST / "paper" / pdf.name)
        else:
            problems.append(f"{pdf.name} is older than its text, or missing")
    for f in sorted((ROOT / "validation").glob("packet-*-key.jsonl")):  # the labels are done, so the keys can be read by all
        shutil.copyfile(f, DEST / "validation" / f.name)
    (DEST / "data/stamps/looks").mkdir(parents=True, exist_ok=True)
    for f in sorted((DATA_DIR / "stamps/looks").iterdir()):
        if f.suffix != ".bak":
            shutil.copyfile(f, DEST / "data/stamps/looks" / f.name)
    (DEST / "sample").mkdir(exist_ok=True)
    for f in ("calibration_slice.jsonl", "fresh_pilot.jsonl", "full_cohort.jsonl"):
        rows = [json.loads(x) for x in (DATA_DIR / "sample" / f).open()]
        (DEST / "sample" / f.replace(".jsonl", ".txt")).write_text("".join(r["full_name"] + "\n" for r in rows))
    fresh = sorted(json.loads(gzip.decompress(p.read_bytes()))["meta"]["full_name"] for p in (DATA_DIR / "stream/fresh/repos").glob("*.json.gz"))
    (DEST / "sample" / "full_fresh.txt").write_text("".join(x + "\n" for x in fresh))
    for f in ("fresh_candidates.jsonl", "full_fresh_decisions.jsonl"):  # the plan promises both: the list whose hash it names, and what became of each entry
        shutil.copyfile(DATA_DIR / "sample" / f, DEST / "sample" / f)
    held["data/sample/full_cohort.jsonl"] = sha((DATA_DIR / "sample" / "full_cohort.jsonl").read_bytes())  # it has fields of the package without a licence
    (DEST / "HELD-BACK.sha256").write_text("".join(f"{h}  {f}\n" for f, h in sorted(held.items())))
    (DEST / "LICENSE-CODE.txt").write_text(MIT)
    (DEST / "LICENSE-TEXT.txt").write_text(T.LICENCE_TEXT)
    shutil.copyfile(DATA_DIR.parent.parent / "blind/notes-frozen/SHA256SUMS.ots", DEST / "data/frozen/SHA256SUMS.ots")  # the time stamp of the list of frozen records, which was sent from there
    for line in (ROOT / "forecast/forecast-sheets.sha256").read_text().splitlines():  # the two sealed sheets; their hashes are public since before the run
        want, name = line.split()
        shutil.copyfile(ROOT.parent / "blind/notes-forecast" / name, DEST / "forecast" / name)
        if sha((DEST / "forecast" / name).read_bytes()) != want:
            problems.append(f"{name} is not the sheet that was sealed")
    problems += kit()
    v = json.loads((ROOT / "paper/notes-that-rot-full/derived/results.json").read_text())["values"]
    status = re.search(r'(?m)^status = "([^"]*)"', (ROOT / "paper/notes-that-rot-full/paper.toml").read_text())[1]
    (DEST / "README.md").write_text(T.README.format(address=T.ADDRESS, plan=T.PLAN, v=T.VERSION, commit=git("rev-parse", "HEAD").strip(), status_line=status + ".", path=v["year.path.in100"]["v"], version=v["year.version.in100"]["v"],
                                                    times=f"{v['times.path']['v']:.1f}", first=f"{100 * v['rise.y2025Q4']['v']:.0f}%", last=f"{100 * v['rise.y2026Q4']['v']:.0f}%"))
    (DEST / "CITATION.cff").write_text(T.CITATION.format(title=T.TITLE, v=T.VERSION, address=T.ADDRESS, plan=T.PLAN))
    (DEST / ".zenodo.json").write_text(json.dumps(T.ZENODO, indent=1) + "\n")
    (DEST / ".gitattributes").write_text("* -text\n")
    (DEST / ".gitignore").write_text(T.IGNORE)
    if "--records" in argv:
        records()
    shutil.copyfile(RECORDS / "SHA256SUMS", DEST / "RECORDS.sha256")
    files = sorted(p for p in DEST.rglob("*") if p.is_file() and p != DEST / "SHA256SUMS")
    (DEST / "SHA256SUMS").write_text("".join(f"{sha(p.read_bytes())}  {p.relative_to(DEST)}\n" for p in files))
    problems += [x for x in check_folder(DEST) if x not in KNOWN] + not_filled(DEST) + lines_of_notes(DEST)
    print(f"{DEST}: {len(files) + 1} files, {len(held)} held back")
    print("ready to publish" if not problems else "NOT READY:\n  " + "\n  ".join(problems))


if __name__ == "__main__":
    main(sys.argv[1:])
