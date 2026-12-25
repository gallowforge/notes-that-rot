"""The command that both versions of the paper print: it is the one that was timed, and it shows an added, a deleted and a renamed file as the text says."""
import inspect
import re
import subprocess

from ntr import small3
from ntr.paths import ROOT


def test_the_printed_command_is_the_timed_one_and_works(tmp_path):
    texts = [(ROOT / f"paper/src/{v}.md").read_text() for v in ("short", "full")]
    printed = {c for t in texts for c in re.findall(r"`(git diff[^`]*)`", t)}
    assert printed == {"git diff-tree -r --name-status --no-renames OLD NEW"} and all("git diff-tree" in t for t in texts)
    words = printed.pop().split()
    assert '"' + '", "'.join(words[1:-2]) + '", old, shas[0]' in inspect.getsource(small3.diff)

    def git(*a):
        r = subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@example.invalid", *a], cwd=tmp_path, capture_output=True, text=True, check=True, env={"PATH": "/usr/bin:/bin", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"})
        return r.stdout
    git("init", "-q")
    (tmp_path / "docs/sub").mkdir(parents=True)
    for n in ("kept", "gone", "docs/old"):
        (tmp_path / n).write_text(n * 99)
    git("add", ".")
    git("commit", "-qm", "one")
    (tmp_path / "gone").unlink()
    (tmp_path / "docs/old").rename(tmp_path / "docs/sub/new")
    (tmp_path / "added").write_text("added")
    git("add", "-A")
    git("commit", "-qm", "two")
    old, new = git("rev-parse", "HEAD~1", "HEAD").split()
    got = dict(reversed(x.split("\t")) for x in git(*words[1:-2], old, new).splitlines())
    assert got == {"added": "A", "gone": "D", "docs/old": "D", "docs/sub/new": "A"}
