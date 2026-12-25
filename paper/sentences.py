"""Every sentence of the two built versions, in plain words with its numbers filled in.
usage: sentences.py [short|full] [--all]     list those with a word that claims too much easily (--all: every sentence)
       sentences.py --check                  hold src/claims.py against src/sentences.txt and the texts, write SENTENCES.md, fail if a sentence has no entry or a claim is contradicted"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDERS = {"short": HERE / "notes-that-rot-short", "full": HERE / "notes-that-rot-full"}
WORDS = re.compile(r"\b(all|every|each|both|neither|nor|no|not one|never|nobody|nothing|none|only|always|other|others|same|most|mostly|nearly|more|less|fewer|larger|smaller|faster|slower|rose|fell|at most|at least|first|alone|any)\b", re.I)


def shown(e, how):
    pct, dp = e.get("unit") == "pct", e.get("dp") or 0
    f = lambda x: f"{(100 * x if pct else x):,.{dp}f}" + ("%" if pct else "")
    if how == "kn":
        return f"{e['k']:,} of {e['n']:,}"
    if how in ("k", "n"):
        return f"{e[how]:,}"
    return f"{f(e['lo'])} to {f(e['hi'])}" if how == "ci" else f(e["v"])


def plain(s, values):
    s = re.sub(r"\{\{([\w.]+)(?::(\w+))?\}\}", lambda m: shown(values[m[1]], m[2]), s)
    for _ in range(3):
        s = re.sub(r"\[([^\[\]]*)\]\{\.(?:typed|claim|limit)[^}]*\}", r"\1", s)
    s = re.sub(r"\s*\[@[^\]]*\]", "", s)
    s = re.sub(r"@(fig|sec|tab):([\w-]+)", r"(\1 \2)", s)
    s = re.sub(r"\s*\{#tab:[\w-]+(?: \.\w+)*(?: note=\"([^\"]*)\")?\}", lambda m: ". " + m[1] if m[1] else "", s)
    return re.sub(r"\s+", " ", re.sub(r"\*\*|(?<!\w)\*|\*(?!\w)|`", "", s)).strip()


def split(s):
    return [x.strip() for x in re.split(r"(?<=[.?!:])\s+(?=[A-Z“\"(\d])|(?<=[.?!][\"”)])\s+(?=[A-Z])", s) if x.strip()]


def of(version):
    """(place, sentence) for text, captions, figures and the lede. Rows of tables are filled by programs and are left to the tests."""
    folder = FOLDERS[version]
    v, out, place = json.loads((folder / "derived/results.json").read_text())["values"], [], "abstract"
    text = (folder / "paper.md").read_text()
    for block in re.split(r"\n\s*\n|\n(?=- |\d+\. |#)", text):
        b = block.strip()
        if not b or b.startswith("|") or (b.startswith("![") and "\n" not in b):
            continue
        if b.startswith("#"):
            place = plain(re.sub(r"\{[^}]*\}\s*$", "", b.lstrip("# ")), v)
            continue
        out += [(place + (", caption" if b.startswith(": ") else ""), x) for x in split(plain(re.sub(r"^(:::( abstract)?|: |- |\d+\. )", "", re.sub(r"\n:::$", "", b)), v))]
    for f in re.findall(r"\]\(figures/([\w-]+)\.toml\)", text):
        for key, s in re.findall(r'^(title|subtitle|note|alt) = "(.*)"$', (folder / f"figures/{f}.toml").read_text(), re.M):
            out += [(f"figure {f}, {key}", x) for x in split(plain(s.replace('\\"', '"'), v))]
    for key, s in re.findall(r'^(title|lede) = "(.*)"$', (folder / "paper.toml").read_text(), re.M):
        out += [(key, x) for x in split(plain(s, v))]
    return out


def key(s):
    """A sentence without its numbers: its entry must be written anew when its words change, not when a count does."""
    return re.sub(r"\d[\d,.]*\d|\d", "#", s)


def entries():
    """[(kind, what, [sentences])]"""
    out = []
    for l in (HERE / "src/sentences.txt").read_text().splitlines():
        if l.startswith("= "):
            kind, _, what = l[2:].partition(" ")
            out.append((kind, what.strip(), []))
        elif l.startswith("- "):
            out[-1][2].append(l[2:])
    return out


def run(made=None):
    """(faults, rows of the table). `made`: results of the searches, if they are there already."""
    import claims
    made = made if made is not None else {n: f() for n, (_, f) in claims.CHECKS.items()}
    where, first, blocks = {}, {}, {}
    for v, d in FOLDERS.items():
        values = json.loads((d / "derived/results.json").read_text())["values"]
        blocks[v] = [(b, plain(re.sub(r"\n", " ", b), values)) for b in (d / "paper.md").read_text().split("\n\n")]
        for p, s in of(v):
            where.setdefault(key(s), {}).setdefault(v, p)
            first.setdefault(key(s), s)
    faults, table, seen, asked = [], [], set(), set()
    for kind, what, sentences in entries():
        for k in sentences:
            if k in seen:
                faults.append(f"two entries: {k}")
            seen.add(k)
            if k not in where:
                faults.append(f"the entry matches no sentence any more: {k}")
                continue
            cases, against, ok = "–", "–", True
            if kind == "data":
                names = what.split()
                asked |= set(names)
                bad = [w for n in names for w, right in made[n] if not right]
                cases, against = f"{sum(len(made[n]) for n in names):,}", str(len(bad))
                if bad or cases == "0":
                    faults.append(f"CONTRADICTED by {len(bad)} of {cases} cases, as {bad[:1]}: {first[k]}")
                how, result = "; ".join(claims.CHECKS[n][0] for n in names), "no contradiction" if not bad else "CONTRADICTED"
            elif kind == "file":
                f, _, pat = what.partition(" | ")
                ok = bool(re.search(pat, re.sub(r"\*\*", "", (HERE.parent / f).read_text()), re.S))
                how, result = f"stands in {f}", "found there"
            elif kind == "cite":
                here = [b for v in where[k] for b, bare in blocks[v] if first[k] in bare]
                ok = bool(here) and all(re.search(rf"@{c}\b", b) for c in what.split() for b in here)
                how, result = "said by the cited work: " + what, "cited in the same paragraph; read at its source"
            else:
                assert kind in ("word", "limit", "advice"), kind
                how, result = f"{kind}: {what}", "read, not counted"
            if not ok:
                faults.append(f"not found ({what}): {first[k]}")
            table.append((k, first[k], where[k], how, cases, against, result))
    faults += [f"NO ENTRY in src/sentences.txt: {k}" for k in where if k not in seen]
    faults += [f"a search that no sentence uses: {n}" for n in claims.CHECKS if n not in asked]
    order = {k: i for i, k in enumerate(where)}
    return faults, sorted(table, key=lambda r: order[r[0]])


def write(table):
    n = lambda start: sum(r[6].startswith(start) for r in table)
    esc = lambda s: s.replace("|", "\\|")
    out = ["# Every sentence of the two texts, and the search for what contradicts it", "",
           "Made by `python3 paper/sentences.py --check`. The entries are in `src/sentences.txt`, the searches in `src/claims.py`. The searches read the result files and the records of the 4,000 projects, and share no selection with `analysis.py`. "
           "Cells of the tables are not in this list: programs fill them from the result files.", "",
           f"{len(table)} sentences: {sum(r[4] != '–' for r in table)} are searched in results and records, {n('found')} are looked up in a file of the study, {n('cited')} rest on a cited work, and {n('read')} are meanings, headings, limits and advice, "
           "which a record cannot contradict. Those were read by the language model that wrote the text and by nobody else.", "", "| # | Sentence | In | What was searched | Cases | Against it | Result |", "|---|---|---|---|---|---|---|"]
    out += [f"| {i} | {esc(s)} | {', '.join(f'{v}: {p}' for v, p in w.items())} | {esc(h)} | {c} | {a} | {r} |" for i, (_, s, w, h, c, a, r) in enumerate(table, 1)]
    (HERE / "SENTENCES.md").write_text("\n".join(out) + "\n")


def main(argv):
    if "--check" in argv:
        faults, table = run()
        write(table)
        print("\n".join(faults) or f"{len(table)} sentences, each with an entry, none contradicted")
        sys.exit(bool(faults))
    for version in [a for a in argv if a in FOLDERS] or FOLDERS:
        for place, s in of(version):
            if "--all" in argv or WORDS.search(s):
                print(f"{version} | {place} | {s}")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE / "src"))
    main(sys.argv[1:])
