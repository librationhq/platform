"""The disclosure scan of a push set: `python3 -I <the base's tools/landing>/scan.py <repo> <base> <probe>`.

The gate verb (`gate.disclosure`) archives the base's `tools/landing` into a temporary directory and runs this file from
there, so the rules are the base's, never those of the tree being pushed. It reads every object of
`git rev-list --objects <base>..<probe>` and the message of every commit in that range, and prints a report of kinds,
object paths and line numbers, never a matched span. The classes: a walled path (`WALLED`); person data (the base's
`packages/spine/pii.py`, `non_fictional_pii`); the home path and the account name (`carry.home` and `carry.account`, and
the same two read from the password database for the user the process runs as); hold-close and vault names (`HOLD`);
key and secret shapes (`KEYS`). A path that itself matches a rule is reported by its object id. The report names the
probe only as `probe`, so it is the same for every probe of one tree and message.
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

    objs = [o.partition(" ") for o in git("rev-list", "--objects", f"{base}..{probe}").decode().split("\n") if o]
    kinds = git("cat-file", "--batch-check", input="".join(f"{sha}\n" for sha, _, _ in objs).encode()).decode().split("\n")
    types = collections.Counter(k.split()[1] for k in kinds if k)
    blobs = [(sha, rel) for (sha, _, rel), k in zip(objs, kinds) if k.split()[1:2] == ["blob"]]
    out = git("cat-file", "--batch", input="".join(f"{sha}\n" for sha, _ in blobs).encode())
    walled, i = [], 0
    for sha, rel in blobs:
        j = out.index(b"\n", i)
        n = int(out[i:j].split()[2])
        text = out[j + 1:j + 1 + n].decode("utf-8", "replace")
        i = j + 1 + n + 1
        label = rel or f"object {sha[:12]}"
        if rel and (WALLED.search(rel) or line_classes(rel) or pii.non_fictional_pii(rel)):
            label = f"object {sha[:12]}"
            scan(f"{label} (its path)", rel)
            if WALLED.search(rel):
                walled.append(label)
        scan(label, text)
    msgs = [c for c in git("rev-list", f"{base}..{probe}").decode().split() if c]
    for k, c in enumerate(msgs, 1):
        scan("message" if len(msgs) == 1 else f"message {k}", git("log", "-1", "--format=%B", c).decode("utf-8", "replace"))
    print(f"push set {base[:9]}..probe: {len(objs)} objects {dict(sorted(types.items()))}; commits {len(msgs)}")
    print(f"walled paths: {len(walled)}" + (f" at {walled[:20]}" if walled else ""))
    print("hits by class:", dict(sorted(hits.items())) or "none")
    for k, v in sorted(where.items()):
        print(f"  {k}: {len(v)} at {v[:40]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
