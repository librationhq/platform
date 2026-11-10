"""The disclosure scan of a push set: `python3 -I <the base's tools/landing>/scan.py <repo> <base> <probe>`.

The gate verb (`gate.disclosure`) archives the base's `tools/landing` into a temporary directory and runs this file from
there, so the rules are the base's, never those of the tree being pushed. It reads paths and content apart.

Paths: every entry that `git diff-tree -r -z --no-renames --root -m` names for each commit of `git rev-list
<base>..<probe>`, and every entry of the net change `git diff -z --no-renames --raw <base> <probe>`, NUL-separated and
decoded with `surrogateescape`. A path added and removed inside the range is among them, and so is a path whose blob the
base already holds. Each path is read against the wall and every path rule, however many paths share its blob.

Content: every new blob of `git rev-list --objects --no-object-names <base>..<probe>`, read once by `cat-file --batch`,
and the message of every commit in the range.

The classes: a walled path (`WALLED`); person data (the base's `packages/spine/pii.py`, `non_fictional_pii`); the home
path and the account name (`carry.home` and `carry.account`, and the same two read from the password database for the
user the process runs as); hold-close and vault names (`HOLD`); key and secret shapes (`KEYS`). Two more refuse with no
override, as a walled path does: a path holding a control character (a code below 32, or 127), and an entry that does
not resolve to a blob in the repository (a missing object, or a gitlink, mode 160000), each read in the listing that
names it.

The report holds kinds, object ids, paths that match no rule and line numbers, never a matched span. A path that matches
a rule or holds a control character is named by its object id, or, where it has none, by its listing (`commit k`, the
k-th commit `git rev-list` prints, or `net`) and its ordinal there; the probe is named only as `probe`, so the report is
the same for every probe of one tree and message. Its first five lines stand at fixed positions: the push set, `walled paths: N`,
`hits by class: …`, `control-character paths: N`, `unresolved entries: N`. The exit status is 0 when nothing is found,
10 when only hits are, and 11 when a walled path, a control-character path or an unresolved entry is.
"""
import collections
import importlib.util
import os
import pwd
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HOLD = re.compile(r"2_Internal|5_Axis|2_Business|3_Data_Governance|Libration Docs")
KEYS = re.compile(r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}"
                  r"|xox[abpr]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}")
CONTROL = re.compile(r"[\x00-\x1f\x7f]")
CLEAN, HITS, OUTRIGHT = 0, 10, 11
GITLINK = "160000"


def entries(raw: bytes, where: str):
    """(path, object id or None, mode, label) for each record of a `-z --raw` listing; the label names the record by
    `where` and its ordinal, for a path that has no object id at this side (a deletion)."""
    rec = raw.split(b"\0")
    if rec[-1] != b"" or len(rec) % 2 != 1:
        raise SystemExit(f"a {where} listing is not NUL-separated records")    # fail closed: the gate refuses the exit
    for k in range(0, len(rec) - 1, 2):
        head = rec[k].decode("ascii").lstrip(":").split(" ")
        mode, sha = head[1], head[3]
        yield (rec[k + 1].decode("utf-8", "surrogateescape"), None if set(sha) == {"0"} else sha, mode,
               f"{where} path {k // 2 + 1}")


def main(argv) -> int:
    if len(argv) != 3:
        print("usage: python3 -I scan.py <repo> <base> <probe>")
        return 2
    repo, base, probe = argv
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))      # the archive's root: the base's tools/landing
    from tools.landing import WALLED
    from tools.landing.carry import account, home

    def git(*a, input=None) -> bytes:
        return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True, input=input).stdout

    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "pii.py").write_bytes(git("show", f"{base}:packages/spine/pii.py"))
        spec = importlib.util.spec_from_file_location("pii_base", Path(t) / "pii.py")
        pii = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pii)
    real = pwd.getpwuid(os.getuid()).pw_dir          # a changed $HOME adds a rule, never removes the account's own
    homes = {home(), real}
    names = {account().lower(), Path(real).name.lower()}
    hits, where = collections.Counter(), collections.defaultdict(list)

    def hit(cls, at):
        hits[cls] += 1
        where[cls].append(at)

    def line_classes(line):
        out = [cls for cls, rx in (("hold-close-or-vault-name", HOLD), ("key-shape", KEYS)) if rx.search(line)]
        if any(h in line for h in homes):
            out.append("home-path")
        elif any(n in line.lower() for n in names):
            out.append("account-name")
        return out

    def scan(label, text):
        for k in pii.non_fictional_pii(text):
            hit("person-data:" + k, label)
        for i, line in enumerate(text.split("\n"), 1):
            for cls in line_classes(line):
                hit(cls, f"{label}:{i}")

    commits = git("rev-list", f"{base}..{probe}").decode().split()
    listed = {}                                       # (path, object id, mode) -> the label of its first record
    for k, c in enumerate(commits, 1):
        for rel, sha, mode, label in entries(git("diff-tree", "-r", "-z", "--no-renames", "--no-commit-id", "--no-abbrev",
                                                 "--root", "-m", c), f"commit {k}"):
            listed.setdefault((rel, sha, mode), label)
    for rel, sha, mode, label in entries(git("diff", "-z", "--no-renames", "--no-abbrev", "--raw", base, probe), "net"):
        listed.setdefault((rel, sha, mode), label)
    new = git("rev-list", "--objects", "--no-object-names", "--missing=allow-any", f"{base}..{probe}").decode().split()
    ids = sorted({sha for _, sha, mode in listed if sha and mode != GITLINK} | set(new))
    kind = dict(zip(ids, (k.split()[1] if len(k.split()) > 1 else "missing" for k in git(
        "cat-file", "--batch-check", input="".join(f"{s}\n" for s in ids).encode()).decode().split("\n")[:len(ids)])))
    walled, control, unresolved, named = [], [], [], {}
    for (rel, sha, mode), label in listed.items():
        tag = f"object {sha[:12]}" if sha else label
        bad = bool(CONTROL.search(rel))
        if bad:
            control.append(tag)
        if any(WALLED.search(part) for part in CONTROL.split(rel)):
            walled.append(tag)
        if sha and (mode == GITLINK or kind.get(sha) != "blob"):
            unresolved.append(tag)
        if bad or WALLED.search(rel) or line_classes(rel) or pii.non_fictional_pii(rel):
            scan(f"{tag} (its path)", rel)
        elif sha:
            named.setdefault(sha, rel)                # a path that matches no rule may name its blob in the report
    blobs = [s for s in new if kind.get(s) == "blob"]
    out, i = git("cat-file", "--batch", input="".join(f"{s}\n" for s in blobs).encode()), 0
    for sha in blobs:
        j = out.index(b"\n", i)
        n = int(out[i:j].split()[2])
        scan(named.get(sha, f"object {sha[:12]}"), out[j + 1:j + 1 + n].decode("utf-8", "replace"))
        i = j + 1 + n + 1
    for k, c in enumerate(commits, 1):
        scan("message" if len(commits) == 1 else f"message {k}",
             git("log", "-1", "--format=%B", c).decode("utf-8", "replace"))
    types = collections.Counter(kind.get(s, "missing") for s in new)
    at = lambda xs: f" at {xs[:20]}" if xs else ""
    print(f"push set {base[:9]}..probe: {len(new)} objects {dict(sorted(types.items()))}; commits {len(commits)}; "
          f"paths {len(listed)}")
    print(f"walled paths: {len(walled)}" + at(walled))
    print("hits by class:", dict(sorted(hits.items())) or "none")
    print(f"control-character paths: {len(control)}" + at(control))
    print(f"unresolved entries: {len(unresolved)}" + at(unresolved))
    for k, v in sorted(where.items()):
        print(f"  {k}: {len(v)} at {v[:40]}")
    return OUTRIGHT if walled or control or unresolved else HITS if hits else CLEAN


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
