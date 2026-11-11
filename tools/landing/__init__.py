"""One tool, driven by a per-unit TOML manifest (`tools/landing/manifests/<unit>.toml`),
performs each check of the eight bespoke landing windows except those its catalogue map marks
generated away or dropped, generates each sentence of the five landing texts that its own
measurements determine, carries the evidence in two lanes (ruling 279) with the home path of
the account redacted (ruling 287), splits records pull requests by the hand's size threshold
(ruling 290), each part under it unless it is one file over it alone, which `carry.size_line`
lets through (over the CI door's cap, that ruling's remainder), and drives a landing to its gate. Its own code runs no
`git commit`, no `git push` and no pull-request merge (a `merge` unit's merge is `--no-commit`,
then quit; a `merge-tree` unit's is `git merge-tree --write-tree`, then `git read-tree`): the hand merges.

tools/landing — THE LANDING ENGINE (the founder's ruling 278 of 2026-10-14).

    python3 -m tools.landing check   --manifest M --clone C --hand H
    python3 -m tools.landing dry     --manifest M --clone C --hand H --out DIR
    python3 -m tools.landing run     --manifest M --clone C --hand H --out DIR
    python3 -m tools.landing gate    --manifest M --clone C --hand H --out DIR
    python3 -m tools.landing records --manifest M --clone C --hand H --out DIR --part K

Every refusal the engine makes is one line opening `REFUSE: `, and the process then exits 1
(fail closed); a command line that argparse cannot parse is refused by argparse's own usage
message on stderr, with exit 2. `CATALOGUE_MAP.md` traces every row of the windows' catalogue
(`exchange/session-2026-10-11-claude/INV-LANDING-ENGINE-5141.md` §1) by its disposition: an
implemented row to the function that performs its check and the test that tampers a fixture so
that check refuses, or `—` with the reason no hermetic tamper reaches it; a generated-away row
to the fact the engine computes in place of the typed one; a dropped row to where its intent
survives (the manifest's `[deps]`).

This file holds what every module shares: the refusal, the git runner, and the
facts that are the same for every landing.
"""
import functools
import hashlib
import re
import subprocess
import sys
from pathlib import Path

#: The engine imports the tree's own modules by path (the person-data guard); it never writes their bytecode
#: into the tree it measures (as `evals/check_landing.py` does not).
sys.dont_write_bytecode = True

#: The GitHub remote, anchored: the windows' one regex (catalogue §1.D).
ANCHOR = re.compile(r"^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$")
SLUG = "librationhq/platform"
NOW_ANCHOR = "## Now (top unchecked item = next pass's work)\n\n"
REGISTER = "exchange/CHECKER_CHANGES.md"
FIX_PLAN, LOG = "fix_plan.md", "session/HANDOFF_LOG.md"
#: The walls (THE_HANDOFF §2): never opened, never carried, never staged.
WALLED = re.compile(r"(^|/)sheets/|exchange/founder-lane/|exchange/sealed-lane/|DOSSIER"
                    r"|crucible/ANSWERS|(^|/)\.env")


class Refused(Exception):
    """One refusal. `__main__` prints `REFUSE: <reason>` and exits 1."""


def refuse(reason) -> None:
    raise Refused(" ".join(str(reason).split()))     # always one line


def decode(data: bytes) -> str:
    """Bytes as text with nothing lost: no newline translated, a byte-order mark kept, and a byte that is not UTF-8 kept
    as a lone surrogate, so `encode` gives the same bytes back. Every read of file bytes in the engine decodes here."""
    return data.decode("utf-8", errors="surrogateescape")


def encode(text: str) -> bytes:
    return text.encode("utf-8", errors="surrogateescape")


def read_file(path) -> str:
    return decode(Path(path).read_bytes())


def write_file(path, text: str) -> None:
    Path(path).write_bytes(encode(text))


def run(argv, cwd=None, input=None, env=None) -> subprocess.CompletedProcess:
    p = subprocess.run([str(a) for a in argv], cwd=cwd, input=None if input is None else encode(input), env=env,
                       capture_output=True)
    p.stdout, p.stderr = decode(p.stdout), decode(p.stderr)
    return p


def git(repo, *args, input=None, ok=(0,)) -> str:
    """git -C repo ARGS, stdout; any status outside `ok` refuses (fail closed)."""
    p = run(["git", "-C", repo, *args], input=input)
    if p.returncode not in ok:
        refuse(f"git {' '.join(map(str, args))[:120]} exited {p.returncode}: "
               f"{(p.stderr.strip().splitlines() or [''])[0][:200]}")
    return p.stdout


def gitrc(repo, *args) -> int:
    return run(["git", "-C", repo, *args]).returncode


_BLOBS = {}


def show(repo, rev, path):
    """The blob at rev:path as text (`decode`), or None where it does not exist. Cached for one command: the engine never
    moves HEAD, and `__main__` clears the cache at every command's start."""
    key = (str(repo), rev, path)
    if key not in _BLOBS:
        p = run(["git", "-C", repo, "show", f"{rev}:{path}"])
        _BLOBS[key] = p.stdout if p.returncode == 0 else None
    return _BLOBS[key]


show.cache_clear = _BLOBS.clear


def show_pairs(repo, pairs) -> list:
    """`show` for many (rev, path) pairs in one `git cat-file --batch` (one process, not one per blob); the same cache."""
    want = [rq for rq in dict.fromkeys(pairs) if (str(repo), *rq) not in _BLOBS]
    if want:
        out = subprocess.run(["git", "-C", str(repo), "cat-file", "--batch"], capture_output=True,
                             input=encode("".join(f"{rev}:{q}\n" for rev, q in want))).stdout
        i = 0
        for rev, q in want:
            j = out.index(b"\n", i)
            head = out[i:j].split()
            if len(head) == 3 and head[1] == b"blob":
                n = int(head[2])
                _BLOBS[(str(repo), rev, q)] = decode(out[j + 1:j + 1 + n])
                i = j + 1 + n + 1
            else:                                   # "<spec> missing", or not a blob: what `show` returns
                _BLOBS[(str(repo), rev, q)] = None
                i = j + 1
    return [show(repo, rev, q) for rev, q in pairs]


def show_many(repo, rev, paths) -> list:
    return show_pairs(repo, [(rev, q) for q in paths])


def landing_tree(repo) -> str:
    """The tree `land.sh` would commit: the index with every dirty path added, built in a temporary index so the real
    one is never touched (`land.sh` stages every dirty path, so a tree of the index alone would miss an unstaged edit)."""
    import os
    import shutil
    d = Path(repo)
    tmp = d / ".git" / "landing-engine-stamp.index"
    shutil.copyfile(d / ".git" / "index", tmp)
    try:
        env = {**os.environ, "GIT_INDEX_FILE": str(tmp)}
        for args in (["add", "-A", "--", "."], ["write-tree"]):
            p = run(["git", "-C", d, *args], env=env)
            if p.returncode:
                refuse(f"git {args[0]} for the landing tree exited {p.returncode}: {p.stderr.strip()[:200]}")
        return p.stdout.strip()
    finally:
        tmp.unlink(missing_ok=True)


def blob(repo, rev, path):
    """The blob id at rev:path (rev ':' alone is the index), or None."""
    spec = f":{path}" if rev == ":" else f"{rev}:{path}"
    p = run(["git", "-C", repo, "rev-parse", "-q", "--verify", spec])
    return p.stdout.strip() if p.returncode == 0 else None


@functools.lru_cache(maxsize=None)
def _names(repo, a, b, opts) -> tuple:
    return tuple(p for p in git(repo, "diff", "--name-only", "--no-renames", *opts, a, b).split("\n") if p)


def names(repo, a, b, *opts) -> list:
    return list(_names(str(repo), a, b, opts))


def sha256(data) -> str:
    return hashlib.sha256(data if isinstance(data, bytes) else encode(data)).hexdigest()


def last_line(text: str) -> str:
    """What `tail -n 1` prints: the last line, a trailing newline not counted."""
    lines = text.split("\n")
    return (lines[:-1] if text.endswith("\n") else lines)[-1] if text else ""


def fmt(n: int) -> str:
    return f"{n:,}"


def plural(n: int, one: str, many: str = None) -> str:
    return f"{fmt(n)} {one if n == 1 else (many or one + 's')}"


def listing(items) -> str:
    """'a', 'a and b', 'a, b and c' — the texts' own list form."""
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1] if items else ""


def literal_of(src: str, name: str, where: str):
    """A module-level literal of Python source, read by ast — never imported."""
    import ast
    for node in ast.walk(ast.parse(src)):
        tgt = node.target if isinstance(node, ast.AnnAssign) else (
            node.targets[0] if isinstance(node, ast.Assign) and len(node.targets) == 1 else None)
        if isinstance(tgt, ast.Name) and tgt.id == name and node.value is not None:
            return ast.literal_eval(node.value)
    refuse(f"{where} holds no literal {name}")


def tree_attr(repo: Path, rel: str, name: str):
    """A module-level literal of a file in the working tree."""
    return literal_of(read_file(Path(repo) / rel), name, rel)


def tree_attr_at(repo, rev, rel: str, name: str):
    """A module-level literal of a file at a revision."""
    return literal_of(show(repo, rev, rel) or "", name, f"{rev}:{rel}")
