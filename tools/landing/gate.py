"""The gate and after: the hold (another gate's oracle, Docker; no load ceiling), the disclosure scan of the push set
by main's own scan module (`disclosure`), `scripts/land.sh` in the foreground with its capture, then CI read by the raw
API (THE_HANDOFF §4.5) with the check-run names derived from main's workflow files and the landing's, never typed — and the ruling-13
state printed: the suite, the signer, the basis. It runs no `git merge`. The `scripts/land.sh` it runs is the merged
tree's own; as main holds it, land.sh commits on a branch, pushes that branch and opens the pull request, and merges
nothing. The hand merges the pull request.

The statespec leg: unless the landing moves a path under `.github/` (a workflow file whose whole change `pin_only` admits
as declared pins does not count), `evals/run_evals.py`, `evals/statespec_shards.py` or `tools/landing/delegate.py`,
the gate sets `delegate.SWITCH` to the stamped tree in land.sh's environment, land.sh
runs the oracle with that one leg left to CI's shard jobs (`delegate`), and the gate accepts the capture only as
`delegated_capture` reads it; the poll then requires every check run of every name, on the commit land.sh made, to have
succeeded.

A records part (`records`, `records --joint`) is gated by the same function: its stamp states what it is a stamp of (`of`:
part K of a unit, or a joint part of units in their order, with each manifest's digest and tip), the gate requires
exactly that, and every other binding and every step after them is the code run's, ruling 13's reading requiring the
signing door of every unit a joint part names. A stamp `run` wrote names the kind
`run`, or, written before records parts had stamps, no kind; either is a code run's.
"""
import json
import os
import re
import subprocess
import tarfile
import tempfile
import time
import tomllib
from collections import Counter
from pathlib import Path
from subprocess import run as run_bytes

from . import SLUG, git, landing_tree, last_line, literal_of, refuse, run, sha256, show
from . import checks, delegate


def interpreter(ln: str) -> bool:
    """A `ps -axo args=` line's executable is a Python interpreter: the executable is its first word, or a longer
    leading run of its whitespace-separated words that is an existing file (an interpreter whose own path holds
    whitespace), and its basename contains `python` or begins `pypy`, in any case (`python3.13t`, `python3.7m`,
    `python3.12-dbg`, `pypy3`, `ipython3`, `bpython`, `micropython`, `cpython3`, Homebrew's re-exec'd
    `…/Python.app/Contents/MacOS/Python`). Seeing too much makes the gate wait, the safe side."""
    words = ln.split()
    return any(("python" in os.path.basename(run_).lower() or os.path.basename(run_).lower().startswith("pypy"))
               and (k == 1 or os.path.isfile(run_))
               for k, run_ in ((k, " ".join(words[:k])) for k in range(1, len(words) + 1)))


def oracle_running() -> bool:
    """Another gate's oracle on this host: a line of `ps -axo args=` whose executable is a Python interpreter
    (`interpreter`) and which names `evals/run_evals.py`. A process that only names the path (a shell, `pgrep -f`,
    `awk`, an editor) is no oracle; an unreadable process table refuses."""
    # ponytail: an interpreter whose basename neither contains python nor begins pypy (graalpy, pyston) and the
    # instant before an env launcher execs its interpreter (`/usr/bin/env python3 …`) are not seen, nor (as before) an
    # oracle in a container, one run as `-m evals.run_evals` or one run from inside evals/; a launcher-name list or a
    # container probe if they bite.
    p = run(["ps", "-axo", "args="])
    if p.returncode:
        refuse(f"ps exited {p.returncode}: the process table is unreadable, so another gate's oracle cannot be ruled out")
    return any(ln.split() and "evals/run_evals.py" in ln and interpreter(ln) for ln in p.stdout.split("\n"))


def hold(c) -> None:
    # no load, CPU or headroom ceiling: the windows' load hold rested on ruling 284, which rules session pacing, not load
    if oracle_running():
        refuse("another gate's oracle is running on this host (a Python interpreter on evals/run_evals.py): the gate "
               "waits (the rule the hand keeps for a quiet host, which ruling 288 names)")
    if run(["docker", "info"]).returncode:
        refuse("Docker is not running: the oracle's databases would red the gate at minute nine (THE_HANDOFF §4.3)")


def check_run_names(repo, rev=None) -> list:
    """Every job name of every pull-request workflow, a `${{ matrix.X }}` expanded over its list. Read line by
    line (a top-level `on:` block naming `pull_request`, then each job's own `name:` and flow-list matrix). With `rev`,
    the workflow files are read from that commit (the gate reads main's commit and the commit land.sh made, never the
    clone's staged tree)."""
    out = []
    if rev:
        wfs = [(Path(p).name, show(repo, rev, p)) for p in git(repo, "ls-tree", "--name-only", rev, ".github/workflows/")
               .split("\n") if p.endswith(".yml")]
    else:
        wfs = [(wf.name, wf.read_text(encoding="utf-8")) for wf in sorted(Path(repo, ".github/workflows").glob("*.yml"))]
    for wf_name, wf_text in wfs:
        lines = wf_text.split("\n")
        on, jobs = [], {}
        top, job = None, None
        for ln in lines:
            if ln and not ln[0].isspace() and not ln.startswith("#"):
                top = ln.split(":", 1)[0].strip().strip("'\"")
                if top == "on" and ln.split(":", 1)[1].strip():
                    on.append(ln.split(":", 1)[1])            # `on: [push, pull_request]` or `on: pull_request`
                continue
            if top == "on":
                on.append(ln)
            elif top == "jobs":
                m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", ln)
                if m:
                    job = jobs.setdefault(m.group(1), [])
                elif job is not None:
                    job.append(ln)
        if not any(re.search(r"\bpull_request\b", x) for x in on):
            continue
        for block in jobs.values():
            name = next((ln.split(":", 1)[1].strip().strip("'\"") for ln in block if re.match(r"^    name:", ln)), None)
            if not name:
                continue
            var = re.search(r"\$\{\{\s*matrix\.(\w+)\s*\}\}", name)
            if var:
                vals = next((re.match(rf"^\s+{var.group(1)}: \[([^\]]*)\]", ln) for ln in block
                             if re.match(rf"^\s+{var.group(1)}: \[", ln)), None)
                if not vals:
                    refuse(f"{wf_name}: the matrix {var.group(1)} of {name!r} is not a flow list")
                out += [name.replace(var.group(0), v.strip()) for v in vals.group(1).split(",")]
            else:
                out.append(name)
    if not out:
        refuse("no pull-request workflow names a job")
    return sorted(out)


def capture_state(text: str):
    result = (re.findall(r"RESULT: ([A-Z]+)", text) or [None])[-1]
    pr = (re.findall(r"pull/(\d+)", text) or [None])[-1]
    return result, text.count("BINDING HOLDS"), pr


def check_runs(clone, pr: str, head: str) -> dict:
    """Every check run on `head`, the commit land.sh made, as name → every run's `status|conclusion` (a second run of
    one name, from any workflow or app, is kept beside the first); the pull request's head must be `head`."""
    p = run(["gh", "pr", "view", pr, "--repo", SLUG, "--json", "headRefOid", "-q", ".headRefOid"], cwd=clone)
    if p.returncode:
        refuse(f"gh pr view {pr} exited {p.returncode}")
    if p.stdout.strip() != head:
        refuse(f"pull request {pr}'s head is {p.stdout.strip()[:9] or 'unread'}, not {head[:9]}, the commit land.sh made")
    q = run(["gh", "api", f"repos/{SLUG}/commits/{head}/check-runs?filter=all", "--paginate", "-q",
             '.check_runs[] | "\\(.name)|\\(.status)|\\(.conclusion)"'], cwd=clone)
    if q.returncode:
        refuse(f"gh api check-runs exited {q.returncode}")
    runs = {}
    for ln in q.stdout.split("\n"):
        if ln.count("|") >= 2:
            n, s, k = ln.rsplit("|", 2)
            runs.setdefault(n, []).append(f"{s}|{k}")
    return runs


def oracle_legs(c) -> list:
    """The oracle's legs as main's `evals/run_evals.py` declares them, read by `ast`, never typed: (kind, label,
    command, waiver or None) for every GATES and GATE_CHECKS row."""
    src = show(c.clone, c.head, "evals/run_evals.py") or ""
    waivers = literal_of(src, "GATE_CHECK_WAIVERS", "main's evals/run_evals.py")
    return ([("gate", lb, cmd, None) for lb, cmd in literal_of(src, "GATES", "main's evals/run_evals.py")]
            + [("gate-check", lb, cmd, waivers.get(lb)) for lb, cmd in literal_of(src, "GATE_CHECKS", "main's evals/run_evals.py")])


def delegated_capture(text: str, legs: list) -> None:
    """A delegated run's capture: `delegate.LINE` once, no spine-statespec command line, and every other leg of
    main's oracle a pass, or its waiver line where main waives it."""
    lines = text.split("\n")
    if lines.count(delegate.LINE) != 1:
        refuse(f"the delegated capture holds the delegation line {lines.count(delegate.LINE)} times, not once")
    if any(re.match(rf"^• gate: {re.escape(delegate.ROW[0])} +\$ ", ln) for ln in lines):
        refuse(f"the delegated capture holds a {delegate.ROW[0]} command line: that leg ran here")
    for kind, label, cmd, waiver in legs:
        if (label, cmd) == delegate.ROW:
            continue
        if waiver is not None:
            ok = f"• {kind}: {label:<22} ⊘ {waiver}" in lines
        else:
            at = [i for i, ln in enumerate(lines) if ln == f"• {kind}: {label:<22} $ {cmd}"]
            ok = len(at) == 1 and at[0] + 1 < len(lines) and lines[at[0] + 1] == "  ✓ pass"
        if not ok:
            refuse(f"the delegated capture does not show the {kind} {label} as main's oracle runs it, once, passing"
                   + (" or waived" if waiver is not None else ""))


#: Outside `.github/`, the files whose change keeps the statespec leg here: the two that define what CI's shard jobs
#: execute, and the module that decides which legs the delegated oracle runs, which no seal or pin holds. Under
#: `.github/`, every changed path keeps it here too, except a workflow file whose whole change `pin_only` admits.
DELEGATION_DEFINED = ("evals/run_evals.py", "evals/statespec_shards.py", "tools/landing/delegate.py")

#: The only paths `pin_only` reads: a `.yml` file directly under `.github/workflows/`.
WORKFLOW = re.compile(r"\.github/workflows/[^/]+\.yml")
#: A declared pin, `name==version` or `name[extras]==version`; in a workflow line, the whole word in ASCII double quotes.
PIN = r"([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[([A-Za-z0-9._,-]+)\])?==([0-9][A-Za-z0-9.]*)"
#: The file whose declared pins a workflow file's added tokens must equal.
PYPROJECT = "packages/spine/pyproject.toml"


class Doubt(Exception):
    """A shape the pin reader does not recognise: the path counts as a move."""


def _pin(word: str, quoted=True):
    """A pin word as (PEP 503 name, extras, version), or None for any other word; empty or repeated extras are a doubt."""
    m = re.fullmatch(f'"{PIN}"' if quoted else PIN, word)
    if not m:
        return None
    extras = m.group(2).split(",") if m.group(2) else []
    if "" in extras or len(set(extras)) != len(extras):
        raise Doubt(word)
    return re.sub(r"[-_.]+", "-", m.group(1)).lower(), frozenset(extras), m.group(3)


def _blob(c, rev: str, p: str) -> bytes:
    """P1: the bytes of rev:p when it is a regular file of mode 100644, read by `git ls-tree` with literal pathspecs and
    `git cat-file` (never through text mode, which folds a carriage return into a newline); a doubt otherwise."""
    ent = git(c.clone, "--literal-pathspecs", "ls-tree", "-z", rev, "--", p).split("\0")
    if len(ent) != 2 or ent[1] or not ent[0].startswith("100644 blob ") or ent[0].split("\t", 1)[1:] != [p]:
        raise Doubt(p)
    b = run_bytes(["git", "-C", str(c.clone), "cat-file", "blob", ent[0].split()[2]], capture_output=True)
    if b.returncode:
        raise Doubt(p)
    return b.stdout


def _lines(raw: bytes) -> list:
    """P2: a blob's `\\n`-separated lines, when it decodes as UTF-8 and holds no carriage return, tab or NUL."""
    text = raw.decode("utf-8")
    if any(ch in text for ch in "\r\t\0"):
        raise Doubt("a carriage return, tab or NUL")
    return text.split("\n")


def install_lines(lines: list) -> set:
    """The indices of a workflow's lines a pin may change, read from main's blob alone, by indentation as
    `check_run_names` reads jobs: under the top-level `jobs:`, a step key `run:` at column 8 of a job's `    steps:`,
    whose value is the block scalar `|` exactly; in its block, the first line that is neither blank nor a comment, when
    its words begin `python -m pip install`, and each line after it while the line before ends in a backslash. The lines
    of every block scalar are skipped as text, so no line inside one is read as a key."""
    # ponytail: main's layout only (two-space jobs, steps at column 6, keys at column 8); a quoted or flow scalar that
    # spans lines, an anchor, an alias or a second document is not modelled, so such a file admits nothing new only
    # because main's own workflows hold none; a YAML parser if main's workflows ever need one.
    out, top, steps, i = set(), None, False, 0
    while i < len(lines):
        ln = lines[i]
        i += 1
        body = ln.lstrip(" ")
        ind = len(ln) - len(body)
        if not body or body.startswith("#"):
            continue
        if ind == 0:
            top, steps = body.split(":", 1)[0], False
        elif top == "jobs" and ind <= 4:
            steps = ln == "    steps:"
        head = re.fullmatch(r"((?:- )*)([^\s:#][^:#]*:\s+)?[|>][-+1-9]*(?:\s+#.*)?", body)
        if not head:
            continue
        col = ind + len(head.group(1)) if head.group(2) else ind
        j = i
        while j < len(lines) and not lines[j].strip(" "):
            j += 1
        n = len(lines[j]) - len(lines[j].lstrip(" ")) if j < len(lines) else 0
        block = []
        if n > col:
            while i < len(lines) and (not lines[i].strip(" ") or lines[i].startswith(" " * n)):
                block.append(i)
                i += 1
        if top == "jobs" and steps and col == 8 and re.fullmatch(r"(?:- )?run: \|", body):
            cmd = [x for x in block if lines[x].strip(" ") and not lines[x].lstrip(" ").startswith("#")]
            if cmd and lines[cmd[0]].lstrip(" ").split(" ")[:4] == ["python", "-m", "pip", "install"]:
                x = cmd[0]
                out.add(x)
                while lines[x].endswith("\\") and x + 1 in cmd and x + 1 in block:
                    x += 1
                    out.add(x)
    return out


def _words(line: str):
    """K1a: a changed install line as (indentation, words), split on single spaces; a double, leading or trailing space
    after the indentation, an empty line, or a word that opens a comment, is a doubt."""
    body = line.lstrip(" ")
    words = body.split(" ")
    if "" in words or any(w.startswith("#") for w in words):
        raise Doubt(line)
    return line[:len(line) - len(body)], words


def _placed(words: list):
    """K1b: (the non-pin words before the pins, the pins): the line holds pins, all in one run of adjacent words, and no
    word before its last pin holds a backslash; a doubt otherwise."""
    at = [k for k, w in enumerate(words) if _pin(w)]
    if not at or at != list(range(at[0], at[-1] + 1)) or any("\\" in w for w in words[:at[-1]]):
        raise Doubt(" ".join(words))
    return at[0], [_pin(words[k]) for k in at]


def _declared(raw: bytes) -> Counter:
    """K1c: the requirement strings of `[project].dependencies` and every list of `[project.optional-dependencies]`,
    read by `tomllib`, as a multiset; any other shape is a doubt."""
    proj = tomllib.loads(raw.decode("utf-8")).get("project", {})
    deps, opt = proj.get("dependencies", []), proj.get("optional-dependencies", {})
    if not isinstance(deps, list) or not isinstance(opt, dict) or not all(isinstance(v, list) for v in opt.values()):
        raise Doubt(PYPROJECT)
    reqs = deps + [r for v in opt.values() for r in v]
    if not all(isinstance(r, str) for r in reqs):
        raise Doubt(PYPROJECT)
    return Counter(reqs)


def pin_only(c, tree: str, p: str) -> bool:
    """The workflow file p's whole change from main to `tree` is declared pins: (P1) a regular blob of mode 100644 at
    both ends; (P2) both UTF-8 with no carriage return, tab or NUL, with as many lines; (P3) every changed line is one of
    main's `install_lines`; (K1a) the indentation equal and the words other than pins equal, in order; (K1b) the pins of
    each changed line, at both ends, one run at the same place among those words, before any backslash; (K1c) no two
    pins of the install lines share a name at either end, and the pins the file adds and removes are exactly the
    requirement strings `packages/spine/pyproject.toml` adds and removes, each an exact pin, a removal only as the old
    version of a name it adds. Any doubt or exception is False: the path counts as a move."""
    try:
        m, t = _lines(_blob(c, c.head, p)), _lines(_blob(c, tree, p))
        if len(m) != len(t):
            return False
        admitted = install_lines(m)
        diff = [i for i in range(len(m)) if m[i] != t[i]]
        if not diff or not set(diff) <= admitted:
            return False
        for side in (m, t):
            names = [pin[0] for x in sorted(admitted) for w in side[x].split(" ") if (pin := _pin(w))]
            if len(names) != len(set(names)):
                return False
        at_main, at_tree = Counter(), Counter()
        for i in diff:
            (mi, mw), (ti, tw) = _words(m[i]), _words(t[i])
            if mi != ti or [w for w in mw if not _pin(w)] != [w for w in tw if not _pin(w)]:
                return False
            (ml, mp), (tl, tp) = _placed(mw), _placed(tw)
            if ml != tl:
                return False
            at_main.update(mp)
            at_tree.update(tp)
        before, after = _declared(_blob(c, c.head, PYPROJECT)), _declared(_blob(c, tree, PYPROJECT))
        adds = [_pin(r, quoted=False) for r in (after - before).elements()]
        drops = [_pin(r, quoted=False) for r in (before - after).elements()]
        if None in adds + drops:
            return False
        added, removed = at_tree - at_main, at_main - at_tree
        return (added == Counter(adds) and removed == Counter(drops)
                and all(r[0] in {a[0] for a in added} for r in removed))
    except Exception:
        return False


def ci_defined_moves(c, tree: str) -> list:
    """The paths of the landing tree that differ from main's under `.github/` or at `DELEGATION_DEFINED`, listed
    NUL-separated, less each workflow file whose whole change `pin_only` admits: where any is left, the statespec leg
    runs here."""
    return [p for p in git(c.clone, "diff", "-z", "--name-only", "--no-renames", c.head, tree).split("\0")
            if (p.startswith(".github/") and not (WORKFLOW.fullmatch(p) and pin_only(c, tree, p)))
            or p in DELEGATION_DEFINED]


#: The scan report's lines 2 to 5 (`scan.main`) when nothing is found, by position.
SCAN_CLEAN = ("walled paths: 0", "hits by class: none", "control-character paths: 0", "unresolved entries: 0")


def disclosure(c, message: Path, tree: str, accept, out: Path) -> str:
    """The disclosure scan of what land.sh will push: an unreferenced probe commit of `tree` on main with `message`, read
    by main's own `tools/landing/scan.py` from an archive of main's `tools/landing` (`python3 -I`), never the merged
    tree's. The report goes to `out`; its id binds the tree, the message's sha256 and the report. The verdict is read from
    the scan's exit status and the report's lines at their fixed positions (`SCAN_CLEAN`), and the two must agree: a
    walled path, a path holding a control character or an unresolved entry refuses with no override; any other hit
    refuses unless `accept` is this scan's id."""
    if show(c.clone, c.head, "tools/landing/scan.py") is None:
        refuse("main holds no tools/landing/scan.py to scan the push set with")
    ident = {"GIT_AUTHOR_NAME": "landing scan", "GIT_AUTHOR_EMAIL": "landing-scan@example.org",
             "GIT_COMMITTER_NAME": "landing scan", "GIT_COMMITTER_EMAIL": "landing-scan@example.org"}
    p = run(["git", "-C", c.clone, "commit-tree", tree, "-p", c.head, "-F", message], env={**os.environ, **ident})
    if p.returncode:
        refuse(f"git commit-tree for the scan's probe exited {p.returncode}")
    with tempfile.TemporaryDirectory() as t:
        git(c.clone, "archive", "-o", Path(t) / "main.tar", c.head, "tools/landing")
        with tarfile.open(Path(t) / "main.tar") as tf:
            tf.extractall(t, filter="data")
        s = run(["python3", "-I", "-B", Path(t) / "tools/landing/scan.py", c.clone, c.head, p.stdout.strip()])
    if s.returncode not in (0, 10, 11):
        refuse(f"main's disclosure scan exited {s.returncode}")
    sid = sha256(tree + sha256(message.read_bytes()) + s.stdout)[:16]
    out.mkdir(parents=True, exist_ok=True)
    (out / "scan-report.txt").write_text(s.stdout + f"scan id {sid}\n", encoding="utf-8")
    lines = s.stdout.split("\n") + [""] * 5
    at = lines[1:5]
    print(f"  disclosure scan by main's tools/landing/scan.py: {lines[0]}; {'; '.join(at)}; scan id {sid}; report "
          f"{out / 'scan-report.txt'}")
    if s.returncode == 11 or [at[0], at[2], at[3]] != [SCAN_CLEAN[0], SCAN_CLEAN[2], SCAN_CLEAN[3]]:
        refuse("the disclosure scan names a walled path, a path holding a control character or an entry that resolves "
               "to no blob: nothing is pushed, and no --accept-scan admits it")
    if (s.returncode == 0) != (at[1] == SCAN_CLEAN[1]):
        refuse(f"the disclosure scan's exit status {s.returncode} and its report's hits line disagree")
    if s.returncode and accept != sid:
        refuse(f"the disclosure scan is not clean (scan id {sid}): read the report's kinds and lines; only if every hit "
               f"is judged benign, pass --accept-scan {sid}")
    return sid


def base_check_landing(c, message: Path) -> subprocess.CompletedProcess:
    """Main's own `evals/check_landing.py`, read from the base — never the merged tree's copy — over the message."""
    with tempfile.TemporaryDirectory() as t:
        src = run(["git", "-C", c.clone, "show", "HEAD:evals/check_landing.py"])
        if src.returncode:
            refuse("main holds no evals/check_landing.py to read the basis with")
        (Path(t) / "evals").mkdir()
        (Path(t) / "evals/check_landing.py").write_text(src.stdout, encoding="utf-8")
        return run(["python3", "-I", "-B", Path(t) / "evals/check_landing.py", "--message", message])


def stamp_of(st: dict) -> str:
    """What a stamp says it is a stamp of, in words."""
    kind = st.get("kind", "run")
    if kind == "run":
        return "a code run"
    if kind == "records":
        return f"records part {st.get('part')} of {', '.join(map(str, st.get('units') or []))}"
    return f"a {kind} part of {', '.join(map(str, st.get('units') or []))}"


def gate(c, message: Path, capture: Path, digest: str, today: str, poll=60, timeout=3600, accept=None, of=None,
         signers=None) -> int:
    """`of`: None for a code run; for a records part, what its stamp must say it is a stamp of (`__main__.part_of`).
    `signers`: the contexts whose signing doors ruling 13's reading requires (a joint part's every unit); `[c]` if None."""
    hold(c)
    if not message.is_file():
        refuse(f"no generated message: {message}; run the engine first")
    stamp = message.parent / "RUN-STAMP.json"
    if not stamp.is_file():
        refuse("no run stamp beside the message: run the engine first")
    st = json.loads(stamp.read_text(encoding="utf-8"))
    want = of or {"kind": "run"}
    if st.get("kind", "run") != want["kind"] or any(st.get(k) != want[k] for k in ("units", "part") if k in want):
        refuse(f"the stamp beside the message is of {stamp_of(st)}, and this gate is of {stamp_of(want)}")
    c.head = run(["git", "-C", c.clone, "rev-parse", "HEAD"]).stdout.strip()
    if st["base"] != c.head:
        refuse(f"main moved since the run ({st['base'][:9]} then, {c.head[:9]} now)")
    if st["date"] != today:
        refuse(f"the date changed since the run ({st['date']} then, {today} now): dry and run again")
    if of is None and st["manifest"] != digest:
        refuse("the manifest changed since the run")
    if of is not None and st.get("manifests") != of["manifests"]:
        refuse("a manifest changed since records staged the part")
    if sha256(message.read_text(encoding="utf-8")) != st["message"]:
        refuse("the message moved since the run wrote it")
    if of is None and st.get("tip") != c.tip:
        refuse(f"the tip changed since the run ({str(st.get('tip'))[:9]} then, {c.tip[:9]} now): pass the run's --tip")
    if of is not None and st.get("tips") != of["tips"]:
        refuse("a tip changed since records staged the part: pass the --tip the records call was given")
    if os.environ.get("FOUNDER_HELD"):         # land.sh would hold those paths, so its commit is not the stamped tree
        refuse("FOUNDER_HELD is set: the gate's commit would differ from the stamped tree")
    if delegate.SWITCH in os.environ:          # in land.sh's environment only
        refuse(f"{delegate.SWITCH} is set in the gate's own environment: the gate sets it for land.sh, and inherits none")
    if landing_tree(c.clone) != st.get("tree"):          # the bytes land.sh would commit are the run's (door 5146's A3)
        refuse("the staged tree changed since the run: the clone no longer holds the bytes the run produced")
    checks.origin(c)                     # D1–D7, the remote's main and no open PR, again, just before land.sh pushes
    if not run(["git", "-C", c.clone, "status", "--porcelain"]).stdout.strip():
        refuse("the clone holds no staged landing; run the engine first")
    b = base_check_landing(c, message)
    if b.returncode:
        refuse("main's own check_landing.py reads no basis in the message")
    disclosure(c, message, st["tree"], accept, capture.parent)
    moved = ci_defined_moves(c, st["tree"])
    env = dict(os.environ) if moved else {**os.environ, delegate.SWITCH: st["tree"]}
    print(f"  {delegate.ROW[0]}: " + (f"runs here, not delegated: the landing moves {', '.join(moved[:5])}, which define "
                                     "what CI's shard jobs or the delegated oracle run" if moved else
                                     "delegated to CI's shard jobs; the poll below requires every check run to succeed"))
    land_sh = c.clone / "scripts/land.sh"
    print(f"  land.sh: the merged tree's own scripts/land.sh (sha256 {sha256(land_sh.read_bytes())[:16]}), as the windows "
          f"ran it; the basis read by main's own check_landing.py: {b.stdout.strip()[:120]}")
    with open(capture, "w", encoding="utf-8") as fh:
        subprocess.run([str(land_sh), str(message)], cwd=c.clone, stdout=fh, stderr=subprocess.STDOUT, env=env)
    text = capture.read_text(encoding="utf-8", errors="replace")
    result, binding, pr = capture_state(text)
    print(f"  capture {capture.name}: RESULT: {result}, BINDING HOLDS ×{binding}, pull request {pr}")
    if result != "GREEN" or binding != 2 or not pr:
        refuse(f"the gate's capture is not one healthy run (RESULT: {result}, BINDING HOLDS {binding} times, PR {pr})")
    if moved and delegate.LINE in text.split("\n"):
        refuse("the capture holds the delegation line, and the gate did not delegate")
    if not moved:
        delegated_capture(text, oracle_legs(c))
    head = git(c.clone, "rev-parse", "HEAD").strip()        # the commit land.sh made
    # main's names at main's commit, as main's workflows list them, then each other name the landing's own workflows give
    # at the commit land.sh made: a job the landing adds or renames is polled, and so is one it drops
    mains = check_run_names(c.clone, c.head)
    names = mains + [n for n in check_run_names(c.clone, head) if n not in mains]
    start = time.monotonic()
    while True:
        runs = check_runs(c.clone, pr, head)
        if all(runs.get(n) and all(r.startswith("completed|") for r in runs[n]) for n in names) \
                or time.monotonic() - start > timeout:
            break
        time.sleep(poll)
    green = all(runs.get(n) and all(r == "completed|success" for r in runs[n]) for n in names)
    for n in names:
        print(f"  check run: {n} — {', '.join(runs.get(n, [])) or 'absent'}")
    sds = [x.m["records"].get("signing_door", {}).get("path") for x in (signers or [c])]
    signed = all(sd and last_line((c.hand / sd).read_text(encoding="utf-8")) == "SAFE" for sd in sds)
    print(f"  RULING 13 — suite: {'GREEN' if green else 'NOT GREEN'} ({len(names)} check runs from the workflows; "
          f"informational: a could-not-judge door does not block under the standing rule); signer: {', '.join(sds) if signed else 'NONE'}; "
          f"basis: {b.stdout.strip() or 'UNREADABLE'}")
    print("  The gate runs no `git merge`; the land.sh it ran is the merged tree's own, which as main holds it merges "
          "nothing: the hand merges the pull request, under THE_HANDOFF §4.6 and ruling 28, or does not.")
    if not (green and signed):
        refuse("ruling 13's three conditions do not all read as held; nothing to merge on this reading")
    return 0
