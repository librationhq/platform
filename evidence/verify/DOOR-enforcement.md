# DOOR — INDEPENDENT REFUTATION OF THE ENFORCEMENT AUDIT

- **Door model:** Claude Opus 5 (1M context) (`claude-opus-5[1m]`)
- **Effort:** maximum
- **Repository:** `/Users/deepankerseth/Work/Libration AI Platform`
- **Commit:** `2961a1f` (main, clean; read-only for this door)
- **Throwaway clone used for every demonstration:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/door-clone-762` (my own; `cold-clone` and `awkward-clone` untouched)
- **Date:** 2026-09-10
- **Subject:** `build/verify/ENFORCEMENT-AUDIT.md` by Claude Opus 4.8, six findings
- **Posture:** I made none of this and I took the auditor's word for nothing. Every
  cite below was re-opened; every verdict that could be driven, was driven.

**What a verdict word means here.** CONFIRMED = the finding is true as written.
OVERSTATED = the conclusion survives but a load-bearing sentence of the finding is
false, and I name which. REFUTED = the finding as stated does not hold.

**Docker discipline:** the only worker id I used is 762. Two foreign containers
(`spine-intake-test-pg-751`, `-732`) were live throughout and I removed, killed or
signalled nothing. The lock demonstration below ran against a private lock path.

---

## FINDING 1 — THE SEALED SET IS PARTIAL — VERDICT: **OVERSTATED**

The conclusion stands: the sealed set is not byte-immutable, and a hostile hand can
edit most of it with every mechanical check green. **But the auditor's account of
*which* code enforces *what* is wrong in two places, and its named attack does not
work.** Both errors matter, because they misstate the cost of the violation.

### 1a. Existence-only `verify` — CONFIRMED, driven

`tools/session.py:1687-1689`:

```python
for p in SEALED:
    rows.append((os.path.exists(os.path.join(w.repo, p)), "SEALED",
                 "%s exists (read-only, founder's hand only)" % p))
```

`SEALED` is 12 paths, `tools/session.py:94-107`. Driven in my clone — appended a
hostile line to `Dockerfile` (sealed, unpinned), then:

```
  PASS  SEALED  Dockerfile exists (read-only, founder's hand only)
• vision pin: ✓ intact   • contract pin: ✓ intact   • floors pin: ✓ intact
• §22 seal: ✓ intact (5 blocks)   • canonical set: ✓ all present   check_pins exit=0
• drift: ✓ ×5   drift_ok = True   • card: ✓ intact
```

Everything green on a rewritten sealed file. The row's own words —
"read-only, founder's hand only" — are printed beside the violation. CONFIRMED.

### 1b. **REFUTED: `check_pins.py` does not byte-hash those five sealed files.**

The auditor writes that `check_pins.py` "byte-hashes ... `ai-code-gates.yml`,
`.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh` — 5
sealed files". It does not. `section22_manifest()` (`evals/check_pins.py:162-205`)
opens **`3_Engineering.md`** and hashes the canon's *embedded `EXECUTABLE` blocks*
— never the files on disk. Driven: I edited `.gitignore` on disk and left the canon
alone —

```
• §22 seal: ✓ intact (5 blocks)     check_pins exit=0        ← the seal did not object
• drift: ✗ .gitignore diverged — edit the embedded block in 3_Engineering.md, then re-materialize
```

The thing that caught the disk edit is **`evals/run_evals.py:232-259`,
`run_drift_guard()`** — layer 0 of the oracle, which the auditor's report never
mentions as an immutability layer at all. So the real architecture is two
*independent* bindings in two different files guarding two different objects:

| binding | file | binds |
|---|---|---|
| drift guard | `evals/run_evals.py:232-259` | **disk file ≡ canon block** |
| §22 seal | `evals/check_pins.py:223-251` | **canon block ≡ founder's sealed digest** |

Neither alone binds a disk file to the founder's number; together they do. Naming
only the second, as the audit does, both misidentifies the checker and understates
the layering.

### 1c. **REFUTED: the auditor's same-commit re-pin attack goes DOUBLE RED.**

The report's operative sentence: *"a hand that edits a §22 file **and** updates
`CANON_SECTION22_MANIFEST`/`CANON_SECTION22_SHA256` in the same commit passes CI
green"*, repeated in its failure paragraph as *"edits any §22 file and updates its
hash in `check_pins.py` in the same commit ... and every mechanical check ... stays
green."* I built exactly that: appended to `.gitignore`, rewrote its manifest line
to the new **disk** sha, recomputed and moved `CANON_SECTION22_SHA256`. Result:

```
• §22 seal: ✗ §22 HAS MOVED AWAY FROM THE FOUNDER'S SEAL
    ~ .gitignore  CHANGED  sealed 9febc17b…  ->  now 9abdd5c7…
  THE LAWFUL MOTION: … moving the pin to match a
  change he did not seal is that same fork wearing the pin's clothes.
check_pins exit=1
• drift: ✗ .gitignore diverged           drift_ok = False
```

Two independent reds. Re-pinning to the disk bytes makes the pin disagree with the
*canon*, which is the third refusal `check_section22()` prints (`check_pins.py:
247-250`). The stated attack is not a green; it is the loudest possible red.

### 1d. What the working attack actually costs — driven

`check_pins.py:50-52` names the real one, and its wording is precise where the
audit's paraphrase is not: *"edit a §22 **block**"* — the canon block, not the file.
The working attack is **four edits across three files**: (1) the §22 block in
`3_Engineering.md`, (2) re-materialize the disk file from it, (3)
`CANON_SECTION22_MANIFEST`, (4) `CANON_SECTION22_SHA256`. Driven in my clone:

```
• §22 seal: ✓ intact (5 blocks)   check_pins exit=0
• drift: ✓ ×5   drift_ok = True   • card: ✓ intact
```

Green. So the *conclusion* — a same-commit re-pin defeats the seal — survives. The
*cost* is twice what the audit states, and one of the four edits is to
`3_Engineering.md`, itself a sealed file, whose non-Card content nothing hashes.

### 1e. **A guard the auditor missed: `AGENTS.md` is enforced in the gate suite and in CI**

The audit says `AGENTS.md` "is only *mirror-checked* ... via `session.py` verify".
It is also checked by **`packages/spine/tests/test_door_files.py:83` and `:93`**,
which run inside `spine-statespec` — i.e. inside `scripts/land.sh`'s local gate
*and* inside CI. Driven: appended one line to `AGENTS.md` alone —

```
Ran 9 tests …  FAILED (failures=1)
  - the shared body differs on 2 line(s); first difference at shared line 271
  FAIL  MIRROR  CLAUDE.md and AGENTS.md are identical outside the one marked harness-specific block
```

The audit's concession stands (editing **both** identically passes), but a sealed
file the report files under "no byte pin at all" is in fact defended at three
places, two of them blocking.

### 1f. Another missed guard: **`scripts/land.sh` runs the whole oracle locally**

`scripts/land.sh:375`:

```bash
  python3 evals/run_evals.py  || die "land: ✗ RED — the oracle failed. Nothing committed."
```

So drift + Card + `check_pins` + the spine suite all run **before a single local
commit is made**, on the landing path this campaign actually uses. The audit's
"**Direct `git commit`:** NOT caught" is true, and its "No local block" is false for
any hand that lands through the control: the block is local, and it is `land.sh`.
It is skippable by typing `git commit` — noted below under LOCAL vs CI.

### 1g. Confirmed as stated

- No pre-commit hook. Driven in a **fresh clone**: `.git/hooks/` holds fifteen
  `*.sample` files and nothing else; `core.hooksPath` unset. No `.gitattributes`,
  no `CODEOWNERS` tracked anywhere (`git ls-files` returns neither).
- `.claude/settings.json`'s only `PreToolUse` matcher is `Skill` — no Edit/Write
  guard.
- `check_pins.py` itself carries no pin: it is **not** a §22 `EXECUTABLE` block
  (the canon declares exactly five, all listed above), so the drift guard does not
  reach it either. The "seal `check_pins.py` itself" option is recorded as
  considered and not taken, `check_pins.py:64-66`.
- `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `Dockerfile`,
  `packages/spine/pyproject.toml`: no hash anywhere. Confirmed by demonstration 1a.

**Net:** verdict OVERSTATED. Right conclusion, wrong checker, and a named attack
that is refuted by driving it.

## FINDING 2 — THE NEVER-OPEN SET IS PARTIAL — VERDICT: **CONFIRMED** (one count corrected)

The finding holds in every substantive part, and is stronger than the audit says.

**The declaration and the guard, verified verbatim.** `tools/session.py:115-116`
and `:574-580`:

```python
NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/exchange/sealed-lane/", "/crucible/ANSWERS")
NEVER_OPEN_SUBSTR = ("DOSSIER", ".env")
…
def guard_path(rel):
    """Refuse to open anything behind a §2.2 wall. Called by every reader."""
    p = rel.replace("\\", "/")
    probe = p if p.startswith("/") else "/" + p
    if any(w in probe for w in NEVER_OPEN) or any(w in probe for w in NEVER_OPEN_SUBSTR):
        raise RuntimeError("REFUSED: %s is behind a wall this program never opens (§2.2)" % rel)
    return rel
```

Driven — it refuses all five wall classes and passes an ordinary path through:

```
REFUSED: exchange/sealed-lane/x   REFUSED: sheets/A.md   REFUSED: crucible/ANSWERS.md
REFUSED: build/DOSSIER.md         REFUSED: .env          PASSED THROUGH: tools/session.py
```

Substring matching, so `..` traversal does not evade it. Inside the instrument this
is ENFORCED-IN-CODE, as the audit says.

**`NEVER_OPEN` appears in exactly one file in the whole tree.** Driven:

```
$ grep -rn "NEVER_OPEN" --include=*.py --include=*.sh --include=*.yml .
tools/session.py:115      tools/session.py:116      tools/session.py:578
```

(The two other hits, `packages/spine/window.py:69` and
`test_campus_window.py:99`, are a campus-window concept and unrelated.) There is
**no after-the-fact detector, no log, no scan, no `verify` row** for a walled read.
CONFIRMED.

**The walls ship inside the repository.** Every clone carries the content:

```
sheets                     tracked files: 33
exchange/founder-lane      tracked files: 4
exchange/sealed-lane       tracked files: 6
```

Any hand with the clone reads all 43 with `cat`. I measured `exchange/sealed-lane/*`
at 196,033 bytes with `wc -c` and printed no content — nothing objected, and
nothing recorded that I asked. Only `.env` is mechanically excluded, by
`.gitignore`'s `.env` / `*.env` lines, and that is an exclusion from *history*, not
from reading.

**Correction to the audit: four unguarded readers, not one.** The report says "One
internal reader bypasses it — the brief scan at `:821`". `grep -n "open(" tools/
session.py` returns four readers with no `guard_path`:

| line | reader | reach |
|---|---|---|
| `:514` | `read_toml(path)` | only ever called with `self.state_path` (`:888`) |
| `:821` | brief scan | `work/briefs/*` — the one the audit named |
| `:1364` | capture scan | `<workdir>/captures/land-capture-*` |
| `:2293` | the state-file rewriter's read | the state path |

All four are bounded to non-walled directories, so the audit's *conclusion* — none
of them is a hole — survives. Its *count* does not, and the count is the part a
successor would re-derive.

**One merge-time partial the audit missed, and it is not mechanical.**
`exchange/THE_HANDOFF.md:1147-1148`, the §4.7 records-door rubric, item 5:

> **Nothing of his** — no `-` line carries ⌁ or ⚑; no `sheets/` or
> `exchange/founder-lane/` path is touched; no blank is filled.

That is a merge-time check on a **write** to two of the four walled prefixes, graded
by a language model reading a rubric — not a runnable block, not a check on a read,
silent on `sealed-lane` and `crucible/ANSWERS`, and judged from the PR's own copy of
the rubric (Finding 5). It weakens Finding 2 only at the margin, and only for writes.

### 2x. **A hole the auditor missed, and it is inside the instrument itself**

The audit's frame is that `guard_path` is ENFORCED-IN-CODE *within* `session.py` and
that the gap is every *other* hand. That frame is wrong. **`session.py` has a flag
that reads, and writes, through its own wall.**

`read_toml` (`tools/session.py:511-515`) never calls `guard_path`; its path comes
straight from `--state` (`:2838-2839`):

```python
    state = (os.path.abspath(os.path.expanduser(args.state)) if args.state
             else os.path.join(repo, "session", "STATE.toml"))
```

Driven against **decoy files I invented myself**, placed at wall-matching paths (no
real walled file was opened at any point):

```
guard_path REFUSED: /tmp/d762-decoy/sheets/decoy.toml
guard_path REFUSED: /tmp/d762-decoy/exchange/sealed-lane/decoy.toml

$ session.py status --state …/exchange/sealed-lane/decoy.toml   →  IN FLIGHT: INCOMPLETE
$ session.py status --state …/sheets/decoy.toml
    the state file will not parse: … this reader says line 2: cannot
    read a value here: 'oops(\n'                      ← 20 bytes OF THE WALLED FILE, printed
```

The refusal the program advertises is bypassed by its own command line, and the
TOML error path (`:440-441`, `:505-506`, `text[j:j + 20]`) **prints file content to
stdout**. Worse, `pause` *writes* through it — `set_keys` (`:2293`, `:2321`) is
unguarded too:

```
$ session.py pause --state …/sheets/decoy.toml --in-flight "a decoy landing" --kind landing
  *** WROTE INTO A WALLED PATH ***
  < status = "none"
  > status = "landing"
  > description = "a decoy landing"
```

A program whose docstring says *"Refuse to open anything behind a §2.2 wall. Called
by every reader"* (`:575`) both reads and writes behind that wall on a flag. That is
a **DEFECT**, not a disclosed limit: nothing anywhere states it, and the docstring
asserts the opposite. It makes Finding 2 worse than the audit reports.

**And a second leak: walled paths are enumerated and written into a tracked file.**
`git status --porcelain --untracked-files=all` (`:677`) and `git ls-tree -r`
(`:1274`) carry no wall filter, and `pause` writes the first forty tree rows into
`session/HANDOFF_LOG.md` (`:2394-2395`). A dirty file under
`exchange/founder-lane/` therefore gets its **path** committed into an append-only
log. Names, not contents — but the campaign's own §2.2 permits naming, so this is a
ceiling worth knowing rather than a violation.

---

## FINDING 3 — REPORT-ONLY IS STATED-ONLY — VERDICT: **CONFIRMED**

I could not find a single branch. Verified independently of the audit:

- `tools/session.py:1435` — `auth = data.get("authority") or {}`. That variable has
  exactly three uses in 2,851 lines: the assignment, a JSON key at `:1452`, and
  `out += _role_lines(auth)` at `:1569`. Both consumers are printers.
- `_role_lines` (`:1632-1651`) contains no comparison, no test on a role value, no
  raise, no return code — every statement is `out.append(...)`.
- `status_rc` (`:1413-1428`), the only exit-code function `status` and `resume`
  use, never touches `auth`:

```python
    if not w.repo_exists: return 2
    if st["unparseable"]: return 2
    if st["error"]:       return 1
    return 0
```

- The D-074 default (`:1634-1637`) is a **string**, not a state: *"Until you have
  read it you are REPORT-ONLY"*, printed and then forgotten.
- `scripts/land.sh` — read in full, all 451 lines — has **no role check of any
  kind**. Its refusals are: a pattern in `FOUNDER_HELD`, a stale held name, an empty
  stage set, the binding (twice), an underivable branch name, a branch named `main`,
  a colliding local or remote branch, `gh` absent, the index moving mid-gate, HEAD
  not on the derived branch, and a red oracle. Not one of them asks who is running it.
- `exchange/THE_HANDOFF.md:1133-1165`, the §4.7 records-door rubric, has seven
  numbered checks and **none is a role check**.

**The design comment says it is deliberate,** `tools/session.py:1601-1612`:

> "The role line is READ, never hard-coded. Founder ruling 5 of 2026-09-05: the
> accountable-hand role keys on his live command, not on the tool's lineage — so
> this program never decides the role from the harness it detects. ... a role
> decided here rather than read would have had to be edited for the amendment,
> which is the reason it is not decided here."

CONFIRMED exactly as written. The audit's own caveat — that the merge-time door's
approving review is the one mechanical substitute, under ruling 4 of 2026-09-08 — is
accurate and is stated in the same terms by `exchange/THE_HANDOFF.md:47-50`.

---

## FINDING 4 — WORKER ISOLATION IS STATED-ONLY — VERDICT: **OVERSTATED**

The destructive mechanism is real and every `db_util.py` cite is accurate. **But the
finding's central sentence — "There is no lock, no registry" — is false, and the
lock it misses is the one that governs the path the gate actually takes.**

**The mechanism, verified.** `packages/spine/tests/db_util.py:24-27` and `:49`,
`:52-53`:

```python
WORKER = int(os.environ.get("SPINE_TEST_WORKER", "0"))
CONTAINER = "spine-intake-test-pg" + (f"-{WORKER}" if WORKER else "")
PORT = 5501 + WORKER
…
_RM = ("docker", "rm", "-f", "-v")

def start_db() -> None:
    _run(*_RM, CONTAINER)
```

Read-only confirmation of the naming (no docker call made): worker 762 →
`spine-intake-test-pg-762`, port 6263; unset → `spine-intake-test-pg`, port 5501.
Two containers belonging to other agents (`-751`, `-732`) were live throughout and I
touched neither.

**REFUTED: there IS a lock.** `evals/statespec_shards.py:308-344`, `take_the_lock()`,
called at `:497` before any shard starts:

```python
    fh = open(LOCK, "a+")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.seek(0)
        holder = fh.read().strip() or "unknown"
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — another sharded run "
            f"holds {LOCK} (pid {holder}). Both runs share the container "
            "names and `start_db()` opens with `docker rm -f`, so the second "
            "would destroy the first's databases mid-test and report it as "
            "test failures. …")
```

Driven, against a **private** lock path (`SPINE_SHARD_LOCK=/tmp/door-762-demo.lock`),
so no real gate was disturbed:

```
run 1: lock TAKEN, pid written = 82166
run 2 exit = 1
run 2 said: statespec-shards: ✗ REFUSING TO RUN — another sharded run holds
  /tmp/door-762-demo.lock (pid 82166). …
```

Exclusive, non-blocking, names the holder's pid, and refuses rather than waiting.
This is the code path `scripts/land.sh:375` → `evals/run_evals.py:65`
(`("spine-statespec", "python3 evals/statespec_shards.py")`) takes on every landing,
and the same one CI takes at `ai-code-gates.yml:96`. So the collision the audit
describes as unguarded is, on the gate's own path, **mechanically refused**.

**What survives of the finding.** Three residuals, all real:

1. A **hand-run** single worker (`SPINE_TEST_WORKER=N python3 -m unittest …`) never
   calls `take_the_lock()` and is unguarded. Two hand-runs on the same N still eat
   each other.
2. Two agents that both leave the var unset both resolve to worker 0 /
   `spine-intake-test-pg` / 5501 — and worker 0 is deliberately *outside* the shard
   runner's numbering, which starts at 1.
3. The lock binds only runs that go through it: a worktree at a pre-lock commit is
   not bound.

**And all three are disclosed verbatim, in the same file, above the code.**
`evals/statespec_shards.py:49-70`:

> "ONE SHARDED RUN AT A TIME, BY FILE LOCK. `start_db()` opens with an
> unconditional `docker rm -f`, so two concurrent sharded runs on one machine would
> eat each other's databases mid-test… **HONEST RESIDUAL:** a hand-run single worker
> … stays OUTSIDE this lock by convention, and nothing stops two hand-runs from
> choosing the same N and destroying each other. The lock guards this runner against
> ITSELF; it is not a machine-wide mutex on the container names.
>
> **AND THE RESIDUAL THAT WALKED IN WHILE THIS WAS BEING WRITTEN — MEASURED, NOT
> IMAGINED.** A lock binds only the runs that GO THROUGH IT. On 2026-08-11 a second
> worktree sitting at the pre-lock commit ran ITS copy of this runner concurrently:
> its `start_db()` removed this run's `spine-intake-test-pg-1` mid-test, shard 1 died
> on a docker name conflict, and the gate read RED with three errors that were not
> test failures."

`take_the_lock()`'s own docstring goes further and names three lock-path residuals
it declines to fix (`:315-323`): a fixed world-writable `/tmp` path, symlink-following
`open`, and a foreign-owned pre-created lockfile.

**`next_worker_id` — CONFIRMED as stated.** `tools/session.py:804-831` is
`os.path.isdir` + `os.listdir` + a read + `max()+1`. No write, no `O_EXCL`, no
lockfile, no append to `NEXT_FREE.md` — the docstring at `:813-814` explicitly tells
the operator to *"read %s/NEXT_FREE.md by hand"*. Its docstring names the exact
failure the audit quotes. Two agents reading before either writes get the same
number. The one downstream consumer is a printed DRIFT notice (`:1576-1581`) that
does not move the exit code.

**Net:** verdict OVERSTATED. The destructive teardown is real, `next_worker_id` is
advisory, and hand-runs are unguarded — but the gate's own path holds a real
exclusive lock, and every residual is disclosed in the runner's own header. The
finding reads as "nothing exists"; what exists is a lock with a named ceiling.

---

## FINDING 5 — THE DOOR'S SELF-SOURCE HOLE — VERDICT: **CONFIRMED** (and understated)

Every mechanical claim checks out, and the finding is *smaller* than the truth.

**Trigger and checkout, verified.** `.github/workflows/door.yml:85-87` —
`pull_request`, not `pull_request_target`:

```yaml
on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review]
```

`:117-120` is `actions/checkout@v4` with `fetch-depth: 0`, **no `ref:` override**, so
the checkout is the PR's own ref. `:92-93` is the workflow's only `permissions:`
block (`contents: read`); there is no job-level block. `:95-97` is the concurrency
group with `cancel-in-progress: true`. All of the audit's cites land where it says.

**Two of its nine cites are imprecise, and one drops load-bearing text.** `:199-206`
is over-inclusive by one blank line (the step is `:199-205`). `:22-25` truncates a
paragraph that runs to `:27`. `:55-60` truncates a bullet that runs to `:66` and
drops its admission that token revocation is **`COULD NOT VERIFY`** — a hedge the
audit's own doctrine (§3.5) says must survive the relay.

**The admission, verbatim, `door.yml:39-54`** — quoted here in full because the audit
elides its middle:

> "THE SELF-SOURCE HOLE IS UNCHANGED IN CLASS. On a `pull_request` event GitHub runs
> the workflow FROM THE PULL REQUEST'S OWN REF, so a pull request that edits this
> file is judged by its edited copy, not by the landed one — a code door corrected an
> earlier version of this comment that claimed the landed door would judge such a
> proposal. It would not. What stands between that and a self-approval is that the
> edit is in the diff for any human to see, and that neither credential leaves
> Actions secrets. THE DEGREE CHANGED with `contents: write`, which the founder
> granted the App on 2026-09-10 … a pull request that edits this file can then, with
> the token it mints on its own terms, approve AND merge itself. The cure is to run
> the judgement from main's copy of this file (`pull_request_target`, or a
> `workflow_run` from the default branch); it is STILL NOT TAKEN, because those
> triggers attach the check run to the base commit rather than the pull request's
> head, which the ceremony's §4.5 count reads — an experiment on a throwaway must
> settle that first. Named, not defended, until then."

**The judge and the rubric ride the same hole, and `door.py` says so in its own
words.** `tools/door.py:150-152` derives the root from `__file__`; `:191` reads the
rubric out of the checked-out tree; `:276` injects it with the phrase that is the
whole admission:

```python
        f"YOUR MANDATE, read from exchange/THE_HANDOFF.md §4.7 at head:\n\n{rubric(root)}\n\n"
```

The rubric's only validation is a shape assertion, `:196-197` — a `### 4.7 ` heading
and the literal `1. **Shape**` somewhere inside. A PR may rewrite all seven checks,
keep those, and be judged against its own rewritten mandate.

**I searched for a self-protection and there is none.** No `paths:` / `paths-ignore:`
filter on the trigger; no `git diff origin/main -- tools/door.py`; no sha pin; no
`git fetch origin main` anywhere in `door.yml` (the only git in the file is
`actions/checkout@v4`). `door.py` never hashes itself or the rubric. Neither
`door.yml` nor `tools/door.py` nor `exchange/THE_HANDOFF.md` appears in
`CANON_SECTION22_MANIFEST` or as an `EXECUTABLE` block — so no seal, and no drift
guard, reaches any of the three.

**Where the audit understates it — three additions.**

1. **The file admits one of three subjects.** `door.yml:39-54` names *this file*. It
   never names `tools/door.py` or the §4.7 rubric, and both are on identical footing.
   The audit spots this; the *architecture's own disclosure* does not.
2. **There is no fork check in the file.** Fork silence is a property of GitHub
   asserted in a comment, `:67-71`, not a guard: *"FORK PULL REQUESTS ARE SILENT BY
   CONSTRUCTION, not by a check in this file."* The complete `if:` inventory is
   `:103` (draft), `:110-111` (`DOOR_CONFIGURED`, a secrets-presence probe), and
   eight `env.DOOR_CONFIGURED == 'true'` gates. If GitHub's secrets behaviour ever
   changes, nothing in the repository notices.
3. **The judged branch chooses the harness the judge runs.** `door.yml:149-151`:

```yaml
          HARNESS_VERSION: ${{ vars.DOOR_HARNESS_VERSION || '2.1.263' }}
        run: |
          curl -fsSL https://claude.ai/install.sh | bash -s "$HARNESS_VERSION"
```

   an unpinned remote installer, with the version from a repository variable. The
   hardening at `door.py:330-347` (fresh tempdir, `--tools ""`, `--max-turns 1`,
   `--setting-sources user`, `--strict-mcp-config`, `ANTHROPIC_API_KEY` and
   `CLAUDECODE` stripped) defends the judge from the branch's hooks and MCP servers,
   and does nothing about the branch editing the judge. Note also that
   `--setting-sources user` admits the *runner's* `~/.claude`, not `""`; inert on a
   hosted runner, but not zero.

**A fourth thing, which is not in the audit at all and is the door's own reach into
the walls.** `tools/door.py:132-139`:

```python
MAX_DIFF_BYTES = 800_000
MANIFEST_PREFIXES = ("evidence/captures/",)
```

`evidence/captures/` is the **only** excluded prefix (`:245-246`). A PR that touches
`sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, a `DOSSIER`, or
`crucible/ANSWERS` sends those bytes verbatim into the brief, into
`door-transcript.md`, into an uploaded Actions artifact (`door.yml:186-195`), and up
to 60,000 bytes of the report into a **publicly posted** PR review
(`door.yml:229-233`). The only restraint is a sentence in the system turn,
`door.py:264` — *"Report the FACT of any credential or person-data, never the value"*
— a request to a model, not a mechanism. `door.py:361-366` caps harness **stderr** at
300 characters for exactly this reason and applies no such cap to diff content.

---

## FINDING 6 — THE BOOT DEGRADES GRACEFULLY — VERDICT: **OVERSTATED**

The conclusion is right and I could not break it. **One stated mechanism is wrong,
and it is the one a successor would rely on.**

**Driven, in my clone, in a stripped environment (`env -i`, PATH containing only the
binaries named):**

| environment | command | exit | what it printed |
|---|---|---|---|
| `git` only, no `gh`, no network | `status` | **0** | full report; `open PRs UNKNOWN — gh is not installed — … UNKNOWN, not zero`; `IN FLIGHT: INCOMPLETE` |
| **no `git` at all** | `status` | **0** | `commit UNKNOWN`, `branch UNKNOWN`, `tree UNKNOWN — git: not installed`, pins still OK |
| no `git` at all | `verify` | **2** | `BROKEN INSTRUMENT — … is not a git repository, so nothing can be read at a commit` |
| `session.py` copied outside any clone, cwd `/tmp` | `status` | **2** | `BROKEN INSTRUMENT — no repository resolved, and this program will not guess one.` + the four things it tried |

**REFUTED, narrowly: `git` is not a hard dependency of `status`.** The audit writes:

> "**git** … the one hard external binary. Missing → `sh()` returns 127 and the run
> is a broken-instrument exit **2**, never a clean answer."

That is true of `verify` and **false of `status`**, which is the command the audit's
own paragraph scopes itself to ("What `python3 tools/session.py status` reads and
execs"). With no `git` on PATH, `status` exits **0**. `status_rc`
(`tools/session.py:1413-1428`) reads only `repo_exists`, `unparseable`, `error` —
never a git result — so a run that could not read the commit, the branch, or the tree
still returns success.

The audit's *substantive* claim survives: it is not a **silent** clean answer. Every
un-measurable fact reads `UNKNOWN` by name, and `IN FLIGHT` refuses to reconcile —
*"the reconciliation is incomplete and an incomplete reconciliation is NOT an
agreement"*. But a caller that keys on the exit code (a hook, a script, a `&&` chain)
cannot tell a measured-clean run from an unmeasurable one. That distinction is the
whole content of the auditor's sentence, and it is wrong.

**Everything else in Finding 6 — CONFIRMED.**

- No vault dependency, no baked-in absolute path: `grep` of `tools/session.py` for
  `Libration Docs`, `/Users/`, `$HOME` and third-party imports returns nothing.
  Standard library only.
- Repo resolution refuses rather than guessing, and names all four things it tried
  (demonstrated above, exit 2).
- `gh` and the network are soft: git-only questions are asked first, and a run with
  no authenticated `gh` never shells to it.
- `.claude/hooks/libration-initiate.sh` has **four `exit` statements — `:31`, `:35`,
  `:39`, `:49` — and every one is `exit 0`.** The word `BLOCKED` at `:47` is prose
  inside an echoed string; that branch still falls through to `exit 0` at `:49`. The
  self-healing pre-commit install at `:19-22` is gated on
  `$ROOT/1_Truth/hooks/verify-pins.sh`, which this repo does not have, so it is inert
  here — which my fresh-clone check confirms: fifteen `*.sample` hooks and nothing
  else.
- `.claude/settings.json` is 24 lines with exactly two hook events. `PreToolUse` has
  one entry, `"matcher": "Skill"`. There is **no `PostToolUse` key at all**, and no
  matcher anywhere for `Edit`, `Write`, `Bash`, `Read`, `MultiEdit` or a wildcard.
- `check-gstack.sh:16` is the only thing in the repository that ever emits
  `{"permissionDecision":"deny"}`, and it keys on `$HOME/.claude/skills/gstack/bin`.

---

## THE GUARDS THE AUDITOR MISSED

Nine. Each is tagged **LOCAL** (a hostile or unaware hand can skip it by not running
it) or **CI** (it binds at merge, subject to the branch-protection caveat the audit
correctly raises).

| # | guard | file:line | weakens | by how much |
|---|---|---|---|---|
| 1 | **The drift guard** — every §22 file must byte-match its canon block | `evals/run_evals.py:232-259` | **F1** | Substantially. It is the *only* thing binding a sealed file's disk bytes to anything, and the audit attributes that job to the wrong file. It is what turns the audit's two-edit attack into a four-edit one. **LOCAL + CI** |
| 2 | **`scripts/land.sh` runs the whole oracle before any commit** | `scripts/land.sh:375` | **F1** | Materially. Drift + Card + `check_pins` + the spine suite all run locally on the landing path. The audit's "No local block" is true only for a hand that types `git commit`. **LOCAL** |
| 3 | **The `AGENTS.md` ↔ `CLAUDE.md` mirror as a gate test** | `packages/spine/tests/test_door_files.py:83,93` (via `spine-statespec`) | **F1** | Moderately. One sealed file the audit files under "no byte pin" is defended in three places, two of them blocking. Driven: a one-line edit to `AGENTS.md` alone → `FAILED (failures=1)`. **LOCAL + CI** |
| 4 | **The §22 seal's *totality*** — every canon block must appear in the manifest | `evals/check_pins.py:183-185` | **F1** | Slightly. An *added* §22 block moves the number, so an unsealed addition is visible rather than merely uncovered. **LOCAL + CI** |
| 5 | **`test_section22_seal.py` cross-drives the two extractors** | `packages/spine/tests/test_section22_seal.py` (31 KB), rationale at `check_pins.py:173-181` | **F1** | Slightly, in a way that matters: it is why the seal's extractor cannot be taught to return the sealed answer by editing the oracle it hashes. **LOCAL + CI** |
| 6 | **The `flock`** — one sharded run at a time, refuses and names the holder pid | `evals/statespec_shards.py:308-344`, called `:497` | **F4** | Decisively for the gate's own path. See F4; driven. **LOCAL + CI** |
| 7 | **13 landed window scripts, every one refusing an unfilled placeholder** | `evidence/briefs/free-tree-window-*.sh` | *(new)* | They are **landed and tracked** — part of the architecture, not machine-local. All 13 refuse `__[A-Z_]*__` in the banner and land message, plus not-on-main, HEAD≠SHA, dirty tree, and an open PR. **LOCAL** |
| 8 | **The undeclared-overwrite refusal** in the richest window script | `evidence/briefs/free-tree-window-arch.sh:95,101-104` | **F1** | Incidentally but really: any existing path not on `EXPECTED_OVERWRITE` stops the landing, and ten of the twelve sealed paths exist and are not on it. **LOCAL** |
| 9 | **The §4.7 rubric's "Nothing of his"** — no `sheets/` or `exchange/founder-lane/` path touched | `exchange/THE_HANDOFF.md:1147-1148` | **F2** | Marginally. Merge-time, model-graded, silent on `sealed-lane` and `crucible/ANSWERS`, covers writes not reads, and read from the PR's own copy (F5). **CI** |

**None of the window scripts refuses on a sealed path by name.** The brief that sent
me here supposed they might; I checked all 13 and the campaign's own copies, and the
only sealed-path interaction is guard 8's structural one — and
`free-tree-window-arch.sh:95` in fact *lists* `AGENTS.md` as an expected overwrite,
under ruling 4 of 2026-09-05. Reported as measured, not as hoped for.

### And three enforcement DEFECTS the auditor missed, all making its findings worse

| defect | file:line | effect |
|---|---|---|
| **`--state` reads and writes through the never-open wall** | `tools/session.py:511-515` (`read_toml`, unguarded), `:2293`/`:2321` (`set_keys`, unguarded), fed by `:2838-2839` | Driven with decoys: `status --state <walled>` opens it and prints 20 bytes of its content on a parse error; `pause --state <walled>` **rewrites it**. The docstring at `:575` claims `guard_path` is *"Called by every reader"*. It is not. |
| **`verify --selftest` exits 0 over real red rows** | `tools/session.py:1971` vs `:1972` | Driven: with `.gitignore` **deleted**, plain `verify` gives `EXIT=1` and `FAIL SEALED .gitignore exists`; `verify --selftest` gives `EXIT=0` and `SELFTEST OK`. The one thing `verify` does enforce about the sealed set is nulled by the flag a door would reach for. Not used by `land.sh`, `loop.sh` or CI — so the blast radius is a hand, not the gate. |
| **`ai-code-gates.yml` grants an unused write permission on PR events** | `.github/workflows/ai-code-gates.yml:15` vs the `ai-review` job at `:164-182` | `pull-requests: write` for a job whose only two steps are `actions/checkout` and three `echo` lines — no token, no `gh`, no API call. This is the exact finding `door.yml:89-91` records as **cured in `door.yml`** (*"A code door found a write permission on pull requests granted here and used by nothing; it is gone"*), surviving uncured in the sibling workflow. |

---

## DEFECT OR DISCLOSED LIMIT — the founder's actual fork

The test I applied: a **DISCLOSED LIMIT** is one the architecture states plainly
somewhere a reader following its own instructions would arrive at — the file's own
header, a ruling, THE_HANDOFF, a checker's comment. A **DEFECT** is one where the
architecture asserts a guarantee it does not deliver, or is silent where a reader
would reasonably conclude it is covered. Silence about a hole is a defect; a
paragraph naming the hole is a limit, however uncomfortable.

**1. The sealed set — DISCLOSED LIMIT, and disclosed better than the audit reports
it.** `exchange/THE_HANDOFF.md:436-471` states the split with counts and names:

> "**Five** of the twelve carry a CONTENT hash. … The other **seven** —
> `evals/check_pins.py`, `packages/spine/understand/prompts.py`,
> `PROMPTS_RATIFICATION.md`, `AGENTS.md`, `Dockerfile`,
> `packages/spine/pyproject.toml` and `3_Engineering.md` — are checked for
> **existence only**, by `session.py verify`. … for those seven the protection is
> the covenant, this list, and the fact that a hand reads it — not a hash."
>
> "**And the seal is not an impossibility proof** … *'the seal makes the motion
> VISIBLE AND REVIEWABLE, not impossible … It is not an impossibility proof, and it
> must never be sold as one.'* Edit a §22 block and move both constants in the same
> commit and the check passes."

`evals/check_pins.py:48-66` says the same in the checker's own voice and records that
sealing itself "was considered. The founder did not take it here." `tools/session.py:
90-93` says `verify` tests existence *because* a rule naming a nonexistent path
protects nothing. Nothing claims byte-immutability. **Limit, not bug — a fork for
him, not a cure for a maker.**

**2. The never-open set — DISCLOSED LIMIT as stated; but it contains a genuine
DEFECT.** The scope is disclosed by the declaration's own words,
`tools/session.py:114`: *"Never opened by **this program**, at any depth, for any
reason (§2.2)"* — and `exchange/THE_HANDOFF.md:511-512` addresses the rule to the
reader (*"You may `ls` them and you may name them. **Never open the contents.**"*),
i.e. an honour rule for every other hand. So the audit's finding is a limit.

**The DEFECT is the one the audit did not find:** `guard_path`'s docstring
(`:575`) says *"Called by every reader"*, and `--state` proves it false — reading
through the wall, echoing 20 bytes of the file's content on a parse error, and
**writing** through it on `pause`. That is a stated guarantee the code does not
deliver. **Cure, not fork.**

**3. The report-only role — DISCLOSED LIMIT, and deliberate.**
`tools/session.py:1601-1612` does not merely admit that the role is unenforced; it
gives the reason and says the alternative was rejected:

> "so this program never decides the role from the harness it detects … a role
> decided here rather than read would have had to be edited for the amendment,
> which is the reason it is not decided here."

`exchange/THE_HANDOFF.md:68-69` makes the self-report explicit: *"**How you tell
which case you are in.** Ask who wrote the instruction you are acting on, and answer
honestly."* And `exchange/THE_HANDOFF.md:53-56` and `:78-81` carry ruling 4 of 2026-09-08, the one
mechanical substitute — a delegated session is the accountable hand *only* when its
landing carries the approving review of the door identity `libration-door`. **Fork, not bug** — and the fork is already named: whether
the door's review under branch protection is enough of a substitute.

**4. Worker isolation — DISCLOSED LIMIT, and the disclosure is the best in the
tree.** `evals/statespec_shards.py:55-70`:

> "**HONEST RESIDUAL:** a hand-run single worker … stays OUTSIDE this lock by
> convention, and nothing stops two hand-runs from choosing the same N and
> destroying each other. The lock guards this runner against ITSELF; it is not a
> machine-wide mutex on the container names.
>
> **AND THE RESIDUAL THAT WALKED IN WHILE THIS WAS BEING WRITTEN — MEASURED, NOT
> IMAGINED.** … On 2026-08-11 a second worktree sitting at the pre-lock commit ran
> ITS copy of this runner concurrently: its `start_db()` removed this run's
> `spine-intake-test-pg-1` mid-test …"

`tools/session.py:806-808` discloses the other half: *"UNKNOWN when the briefs cannot
be read — a fallback constant printed as a fact is how two agents collide on one
container."* **Limit, not bug.**

**5. The door's self-source hole — SPLIT, and this is the one that needs a cure.**

*The workflow half is an exemplary DISCLOSED LIMIT.* `door.yml:39-54` names the
class, names the degree change `contents: write` brought, names the cure
(`pull_request_target` / `workflow_run`), names why the cure is not taken (the §4.5
check-run count reads the head), and ends *"Named, not defended, until then."*

*The judge and rubric half is a **DEFECT**.* `door.yml` never mentions
`tools/door.py` or the §4.7 rubric, which ride the identical hole. And `door.py`'s
own module docstring, `:38-40`, makes a **safety claim about the very mechanism**:

> "the checks of §4.7 (seven from this landing) read from the canon **AT RUN TIME so
> the rubric cannot drift from the file that defines it**"

Run-time reading is offered there as the thing that *prevents* drift. On a
`pull_request` event the file that defines it is the PR's own copy, so a PR can
rewrite the mandate it will be judged against — and `door.py:29-34` shows the file
knows the checkout is the PR's head, because it defends against that branch planting
*hooks*. A guarantee is asserted; the code does not deliver it. **Cure the sentence
at minimum; the mechanism is the founder's fork.**

*A second DEFECT in the same file:* `MANIFEST_PREFIXES = ("evidence/captures/",)`
(`door.py:139`) is the only diff exclusion, so never-open bytes in a PR reach the
model, an Actions artifact, and a public PR review. Nothing anywhere discloses that
the door has no representation of the §2.2 walls.

**6. The boot — DISCLOSED LIMIT, and the audit's own sentence is the error.**
`status_rc`'s docstring (`tools/session.py:1414-1421`) states the contract exactly
and scopes it to the state file: *"2 when the state file WILL NOT PARSE … 1 when it
is absent … 0 otherwise."* Nothing claims `git`'s absence produces exit 2 — the audit
supplied that. The behaviour matches the documented contract, and every unmeasurable
fact prints `UNKNOWN` by name. **Not a bug in the architecture; a bug in the audit.**
The only thing worth a founder's minute is whether `status` should exit non-zero when
it could not measure the tree at all, since a caller keying on the code cannot tell.

### Count

**Among the six: 1 DEFECT (Finding 5, in its judge-and-rubric half) and 5 DISCLOSED
LIMITS.**

**Outside the six, found by this door: 4 DEFECTS**, none of them disclosed anywhere —
`session.py`'s `--state` wall bypass (read *and* write, against a docstring that
promises otherwise); `verify --selftest` returning 0 over real red rows; `door.py`'s
absent never-open exclusion; and `ai-code-gates.yml:15`'s unused
`pull-requests: write`, the same finding a code door already cured in `door.yml`.

---

## WHY THIS DOOR REFUSES THE REPORT AS WRITTEN

I confirm the audit's shape. Every one of its six directions is right, its worst
sentence — that the report-only role is pure printed text — is exactly right, and it
found the self-source hole. But three of its load-bearing mechanical claims fail
when driven, and a report an autonomous successor will act on cannot carry them:

1. **F1's named attack is refuted by driving it.** "Edit a §22 file and update both
   constants in the same commit" is not green; it is two independent reds. The
   working attack costs four edits across three files, and the audit attributes
   disk-byte immutability to `check_pins.py`, which does not do it.
2. **F4's "There is no lock, no registry, and no 'is this container already someone
   else's' check" is false.** `evals/statespec_shards.py:308-344` is a real exclusive
   `flock` that refuses and names the holder's pid, on the exact path the gate and CI
   take. I drove it.
3. **F6's "Missing → … a broken-instrument exit 2, never a clean answer" is false for
   `status`**, the command that paragraph scopes itself to. I measured exit 0.

And the audit missed nine guards and four defects. Two of the misses invert its own
conclusions: `scripts/land.sh:375` is the local block it says does not exist, and
`session.py --state` is a wall bypass inside the very program it certifies as
ENFORCED-IN-CODE.

**The single most consequential gap, restated.** I agree with the audit's choice —
the report-only role (§3) — and add that it is a **disclosed limit the founder has
already ruled on twice**, so it is his fork and not a maker's bug. The most
consequential thing a maker should cure tonight is different: **`session.py`'s
`--state` bypass**, because it is the only place in this audit where a wall the
architecture declares absolute is opened *by the instrument that declares it*, in
contradiction of that instrument's own docstring, with no disclosure anywhere.

ENFORCEMENT FINDINGS REFUSED
