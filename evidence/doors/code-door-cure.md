# INDEPENDENT CODE DOOR — the cure package for five of the seven defects

*Door: **Claude Opus 5 (1M context)**, effort: **maximum**. 2026-09-10.
I made none of this. I verified it and I attacked it.
Object: `/Users/deepankerseth/Work/libration-campaign/build/cure/pkg/` (4 files).
Maker's report: `build/cure/MAKER-REPORT.md`. Worker id **773**, mine alone; no
container was started and no other worker's container was touched.*

**Every number below is one I produced.** Where a number of mine differs from the
maker's, the difference is stated and explained rather than smoothed.

---

## 0 — THE OBJECT, BEFORE ANY CURE IS JUDGED

### 0.1 The founder's checkout is clean and was left clean

```
$ git -C "/Users/deepankerseth/Work/Libration AI Platform" status --porcelain=v1 | wc -l
       0
$ git -C "…/Libration AI Platform" rev-parse HEAD
2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe        (== rev-parse main)
```

Clean at `2961a1f`, as the brief said it would be. I ran no state-changing git
command there — only `status`, `rev-parse`, `show main:<path>`, `grep main`, and
`archive main` piped into my own tree. My work is confined to
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/door773/`. I touched no other
agent's directory.

### 0.2 The four digests — all four match, both sides

| path | staged sha256 (mine) | claimed | `main` sha256 (mine) | claimed |
|---|---|---|---|---|
| `tools/session.py` | `e7e7c151840e67c1011b75bcddb42dbb98049f185022e5fe0a81de4b3d1b5697` | ✅ | `f9e25724ddf7c0181eb21ab0ae8ca05475e880ed4775c1b6b96de4cbd34e8b36` | ✅ |
| `packages/spine/tests/test_session_tool.py` | `9375d05c4700c6cc57f2d8b6f8430da9e4e80a64408f0a3cc5bbb1af5868f6cf` | ✅ | `1c427b63297bdfe52b3da358e42c256acfe5ab3bca255eb88bb3f89a70d14ece` | ✅ |
| `START_HERE.md` | `a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec` | ✅ | `a070acc6b0ca02990559f7c6861ac180a31f314e7000a627d301b5e16ae76ca3` | ✅ |
| `exchange/THE_HANDOFF.md` | `a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51` | ✅ | `08423801b8efb31e74cbf27ad7263a1224bddbe7c3c63dc1aeeb8c2957d1c83a` | ✅ |

*One note on the digests, so a reader does not think I missed it.* The
`START_HERE.md` staged digest contains a ten-decimal-digit run — `73824·16852`,
written here with the middle dot the brief requires — **inside its hex**. Left
inside the 64-character digest it is a substring of a sha256, not an id, and a
dot there would corrupt the one thing in this report whose byte-exactness
matters most, so the digest itself is written whole.

*And I tripped on this myself, which is the part worth recording.* An earlier
draft of this very paragraph quoted that run **standalone**, and the
repository's own oracle immediately flagged it: `spine.pii` matched it as a
`phone` and `addresses_a_person` went `True`. Inside the digest it does not
match — the surrounding hex blocks the boundary. **A ten-digit run is safe where
it lives and unsafe the moment a door quotes it out.** With the dot restored:
`spine.pii.non_fictional_pii(<this report>)` → `NONE`,
`addresses_a_person` → `False`, and `test_pii` runs `14 tests … OK` under worker
773.

### 0.3 The overlay touches exactly four paths and reverts nothing

`git archive main | tar -x` into my own tree, `git init` + commit, then the
package overlaid exactly as the maker documents it:

```
$ git status --porcelain --untracked-files=all
 M START_HERE.md
 M exchange/THE_HANDOFF.md
 M packages/spine/tests/test_session_tool.py
 M tools/session.py
$ git diff --numstat
11	5	START_HERE.md
4	0	exchange/THE_HANDOFF.md
306	0	packages/spine/tests/test_session_tool.py
127	6	tools/session.py
```

**Four paths, no more. Every claimed +/− is exact.** Because each staged file is
`main`'s bytes with hunks applied and the diff is purely additive except for the
6 and 5 removed lines I read below, **nothing that landed is reverted**. I read
every removed line: 6 in `session.py` (the `LOG_TYPES` line, the 3-line
`state =`/`w = World(...)` block, and 2 lines of the `payload = {...}` literal
re-wrapped), 5 in `START_HERE.md` (the `tail -40` line and 4 lines of one
re-wrapped paragraph). No landed behaviour is removed by any of them.

### 0.4 Nothing sealed, nothing walled, no `__pycache__`

The package holds exactly four regular files — no directories beyond those four
paths' parents, no symlinks, no dotfiles, no `.DS_Store`, no `*.pyc`, **no
`__pycache__`**:

```
$ find …/pkg \( -name '__pycache__' -o -name '.DS_Store' -o -name '*.pyc' -o -name '.*' \) -print
(nothing)
```

Checked against `main`'s own constants (not the cure's), so the check cannot be
rigged by the thing it checks:

```
SEALED count: 12
sealed hits: NONE      walled hits: NONE
```

`session/HANDOFF_LOG.md` **is not in the package** and is left alone.

### 0.5 The "`LOG_TYPES` had zero readers at `main`" claim — TRUE

Not a working-tree grep, which can miss what is not extracted; `git grep` over
every tracked file at `main`:

```
$ git grep -n "LOG_TYPES" main -- .
main:tools/session.py:2346:LOG_TYPES = ("pause", "resume")
```

**Exactly one line, and it is the declaration.** Zero readers. The maker's
inference follows: adding `"landing"` to that tuple alone would have changed no
behaviour whatever. In the cure it has two real readers (`entry_kinds`, twice).

**§0 — VERIFIED.**

---

## CURE 1 — the stale checkpoint. **VERIFIED, with two named residuals.**

### 1.1 The "before", reproduced by me on my own `main` extraction

```
$ python3 tools/session.py resume --harness codex --repo .     # main's session.py
$ grep -c "STALE" <that output>
0
$ awk '/WHERE THE PEN WENT DOWN/{n=NR} /entries recorded AFTER it/{print NR-n; exit}'
25
```

**The word `STALE` appears zero times in `main`'s whole `resume` output.** The
only fact about age it carries — `8 entries recorded AFTER it:` — is **25 lines
below the heading** (the maker says twenty-four below the *note*; different
anchor, same picture). Elapsed time appears nowhere. Defect confirmed
independently.

### 1.2 EVERY NUMBER IN THE BANNER IS DERIVED, PROVEN BY MAKING IT CHANGE

The strongest proof is the cheapest one. The maker's report records
`hours_since: 90.79983970833332` and a banner reading `90.6 hours`. I ran the
same command on the same log some hours later:

```
$ python3 tools/session.py resume --harness codex --repo . --json   # the cure
"hours_since": 91.0653011011111,
$ … the prose path, same tree, minutes later
  STALE — … 8 entries (8 landing) have been recorded after it, and 91.1 hours
  have passed since its own timestamp (3.8 days). …
```

**90.6 → 91.07 → 91.1 on the same bytes.** A typed number does not do that.

Then I built logs of shapes that do not exist in this repository and drove
`resume_log_view` against each. The banner told the truth in every one:

| log I constructed | banner's headline | verdict |
|---|---|---|
| 1 pause + 8 landings (the real shape) | `8 entries (8 landing) … 90.6 hours … (3.8 days)` | true |
| **1 pause + 3 resumes — NO landing entries** | `3 entries (3 resume) … 20.0 hours` | true; **says `resume`, not `landing`** |
| **1 pause + 1 landing** | `1 entry (1 landing) has been recorded` | true; **singular grammar is derived too** (`entr%s`, `has`/`have`) |
| **a pause that IS the newest entry** | *no banner at all*; `is_newest: true`, `Nothing has been recorded since.` | true — **nothing stale is not called stale** |
| pause + 2 landings + 1 resume + 1 `ruling` + 1 untyped | `5 entries (1 resume, 2 landing, 1 of a type this program does not recognise (\`ruling\`), 1 carrying no type field)` | true; an unknown type is **named**, not swallowed |
| pause stamp `NOT-A-TIMESTAMP` | `an unknown amount of time has passed … could not parse and will not guess at` | true — **never guessed recent** |
| pause stamp 30 h in the future | `its own timestamp is 30.0 hours in the FUTURE of this machine's clock` | true |
| 47.5 h / 49.0 h | `47.5 hours` (no days) / `49.0 hours … (2.0 days)` | the 48 h boundary is a live branch, not a constant |
| exactly one entry, a pause | no banner; `is_newest: true` | true |
| no pause anywhere | `NO ENTRY IN … IS MARKED \`pause\`` branch fires, no banner | true — untouched |
| log absent / log empty | old loud refusals fire, `payload["stale"] is None` | true — untouched |

**Nothing in that banner is typed.** Count, kind-breakdown, plural/singular,
hours, the days parenthetical, and the newest entry's header are all computed
from the log in hand.

### 1.3 The 60-line cap is genuinely untouched

Constructed a pause entry of 200 body lines with a landing after it:

```
LOG_ENTRY_MAX_LINES = 60   entry lines kept = 60
cut notice: "... 142 MORE LINES OF THIS ENTRY WERE NOT PRINTED. …"
banner lines above the entry: 6
```

The cap counts `body`, which is built *after* the banner; the six banner lines do
not eat into the sixty. Claim confirmed by construction, not by reading.

### 1.4 IS DISCLOSURE WITHOUT RE-SELECTION SUFFICIENT? — **YES, and it is the right call.** Plainly:

The heading promises *"the newest `pause` entry in session/HANDOFF_LOG.md,
verbatim"* and *"This is the one thing in this program nobody can re-derive from
the tree."* Both sentences are true **only of a pause**. A landing entry is
largely re-derivable — it is a commit, a tree state and a PR line, all of which
`git` still holds. A pause note is a hand's testimony about intent, and that is
the thing nobody re-derives. **Re-selecting to "the newest entry of any kind"
would have made the second sentence false while fixing the first**, which is the
same defect in the opposite costume — precisely as the maker argues. The defect
was never *"the wrong entry is shown"*; it was *"the reader is not told what it
is looking at."* The banner closes exactly that, in the first line under the
heading, and names the newest entry so the reader can go get it.

**RESIDUAL 1 (named, not a refusal).** The banner says *"Read that one whole
before you act on anything below"* and gives the newest entry's header — but
**hands the reader no command to read it with.** Twenty lines further down, the
truncation branch *does* hand over a command:

> `    sed -n '/%s/,$p' %s" % (entry["stamp"]…, HANDOFF_LOG)`

The stale branch has no equivalent. A hand told to "read that one whole" is left
to invent the retrieval. Cure 4 puts exactly the right command into
`START_HERE.md`; `resume`'s own output does not cite it. **Recommendation: a
one-line follow-up, not a blocker** — the disclosure's job is done.

**RESIDUAL 2 (pre-existing, amplified, safe direction).** `at =
log["entries"].index(entry)` is **byte-identical to `main`** — I diffed it. It
uses `list.index`, which returns the *first dict-equal* element. Two
byte-identical entries therefore mis-locate the pause. Driven:

```
shape [P, X, P] with the two P byte-identical (the newest pause IS the last entry)
  is_newest: False   entries_since: 2   banner: "STALE — … 2 entries (1 pause, 1 landing) …"
```

A **false** staleness warning. The cure did not introduce this, but it does
promote the wrong number from a footnote to the headline. It requires two entries
identical to the second in stamp, harness, type, commit, tree row set and body —
effectively impossible in an append-only log stamped to the second — and it errs
toward over-warning, which is the safe direction. **Named, not charged.**

### 1.5 One blemish in the cure's own prose

`entry_kinds`'s docstring opens by illustrating its own output:

> `"""`8 landing, 1 resume` — a run of entries counted BY TYPE, in LOG_TYPES order…`

The function iterates `LOG_TYPES = ("pause", "resume", "landing")`, so on that
input it actually returns:

```
entry_kinds([8× landing, 1× resume]) -> '1 resume, 8 landing'
MATCH with the docstring's example: False
```

The example contradicts the sentence beside it. **Cosmetic — the behaviour is
correct and documented correctly one clause later.** Worth a one-word fix
(`1 resume, 8 landing`) before landing; not a refusal.

### 1.6 Mechanics

`import datetime` sits alphabetically between `argparse` and `hashlib`; three
fully-qualified uses; no name collision anywhere in the file. `%z` with `+0530`
parses on every version in the module's declared 3.9–3.14 range. A naive stamp
with **no** offset returns `None` → *"unknown"*, never a guess. `payload["stale"]`
is `None` on all three no-entry paths, so a wrapping harness cannot read a
staleness that was never measured.

**CURE 1 — VERIFIED.** Selection unchanged is the correct choice, stated plainly.
Two residuals named above; neither blocks.

---

## CURE 2 — `--state` through the never-open wall. **VERIFIED, with two bypasses the maker did not disclose.**

All wall tests below use **decoys I created** in a synthetic tree at
`…/tmp/door773/walls/` — `sheets/`, `exchange/founder-lane/`,
`exchange/sealed-lane/`, `crucible/ANSWERS*`, `DOSSIER*`, `*.env*` directories and
files that are mine and contain nothing but the literal
`DECOY-CANARY-773-NOT-REAL-CONTENT`. **No real walled file was opened, named or
read at any point.**

### 2.1 The defect, reproduced by me — and it is WORSE than the maker showed

The maker demonstrated the leak with an *unparseable* decoy. I reproduced that
(a bare token line makes `main` echo it inside `this reader says line 1: expected
'=' after key …` — 1 canary occurrence). But a **parseable** decoy is far worse:

```
$ python3 tools/session.py --state <walls>/sheets/DECOY_PARSEABLE_773.toml status --repo .   # main
exit=0                    ← not even an error
canary occurrences: 2
   declared  status='pr-open'  pr=#99999  branch=decoy
             DECOY-CANARY-773-NOT-REAL-CONTENT-DESCRIPTION
```

**`main` opens the file behind the wall, believes it, prints its contents twice,
and exits 0.** And `pause` writes into it:

```
                   exit   walled file changed   handoff log changed   refusal
main  pause  →      0            YES                   YES               0
cure  pause  →      2            NO                    NO                1
```

That is the whole defect in one table, driven by me.

### 2.2 The attack matrix — what the cure catches

`refusal` = the string `REFUSED:` in the output; `leak` = occurrences of my canary.

| vector | `main` | cure |
|---|---|---|
| direct `sheets/` | exit 0, leak 2 | **exit 2, refusal, leak 0** |
| direct `exchange/founder-lane/` | exit 0 | **exit 2, refusal** |
| direct `exchange/sealed-lane/` | exit 0 | **exit 2, refusal** |
| direct `crucible/ANSWERS…` | exit 0 | **exit 2, refusal** |
| direct `DOSSIER…` | exit 0 | **exit 2, refusal** |
| direct `….env…` (substring wall) | exit 0 | **exit 2, refusal** |
| **relative** `sheets/DECOY…` from another cwd | exit 0, leak 2 | **exit 2, refusal, leak 0** |
| **`..` traversal** `plain/../sheets/DECOY…` | exit 0, leak 2 | **exit 2, refusal, leak 0** |
| `~` expansion resolving into a wall | — | **exit 2, refusal** |
| **a walled path that DOES NOT EXIST** | — | **exit 2, refusal** ← proves the guard runs before any `stat`/`open` |
| `pause` into a walled state file | writes file **and** log | **writes neither** |
| `--json` + walled `--state` | — | **exit 2, stdout = 0 bytes** — no fabricated JSON |

All five wall shapes, five path spellings, both read and write. The refusal goes
to stderr, exit 2, and **echoes no byte of the file** — I grepped for the canary
in every cure run above and got zero.

### 2.3 TWO BYPASSES THE MAKER DID NOT DISCLOSE — both leak real content

**BYPASS A — a symlink whose own name carries no wall word.** `guard_path` sees
the string `os.path.abspath` produced, and `abspath` does **not** resolve
symlinks (`realpath` does):

```
walls/plain/innocent_symlink_773.toml -> walls/sheets/DECOY_PARSEABLE_773.toml
$ python3 tools/session.py --state <walls>/plain/innocent_symlink_773.toml status   # THE CURE
exit=0   refusal=0   canary occurrences: 1
   declared  status='pr-open'  pr=#99999  branch=decoy
             DECOY-CANARY-773-NOT-REAL-CONTENT-DESCRIPTION
```

**Content from behind a §2.2 wall reached stdout through the cured tool.**

**BYPASS B — case.** `guard_path` matches `"/sheets/"` case-sensitively; this
machine's volume is case-**in**sensitive, which I proved by inode rather than
assumed:

```
$ stat -f '%i %N' walls/SHEETS/DECOY_STATE_773.toml walls/sheets/DECOY_STATE_773.toml
35297903 …/SHEETS/DECOY_STATE_773.toml
35297903 …/sheets/DECOY_STATE_773.toml      ← the same file
$ python3 tools/session.py --state <walls>/SHEETS/DECOY_PARSEABLE_773.toml status   # THE CURE
exit=0   refusal=0   canary occurrences: 1
```

**Same file, same bytes, no refusal.**

**Are these regressions the maker introduced? No — and I say so plainly.** At
`main`, `--state` was not guarded *at all*, so every one of these vectors opened
the file. The cure closes four spellings and leaves two. It is a strict
improvement with two residual holes. But `--state` is the **only** user-supplied path among them. `main` carries
`guard_path` plus **eight** call sites; the cure makes `--state` the ninth
(`grep -c "guard_path("` → 9 at `main`, 10 in the cure). I read all eight of the
others — cure lines 756, 777, 861, 974, 1256, 1791, 1814, 2418 (`main`'s are each
one lower) — and every one is a path this program *constructs* from `repo`, an
adapter root or a constant. **A hole that is
theoretical for a constructed path is reachable for an argument.** The fix is one
word (`os.path.realpath` instead of `os.path.abspath`) plus a `.lower()` in
`guard_path`, and belongs in `guard_path` so all ten callers get it. **Named as a
follow-up, not a refusal:** the cure does exactly what it claimed, and claimed
nothing about symlinks or case.

### 2.4 Legitimate paths — BYTE-FOR-BYTE PARITY with `main`, all six

Re-measured on two fresh committed `git archive main` trees, one with the cure
and one without, so the comparison is against `main` and not merely against zero:

```
              L-main            L-cure
  default     exit=0  ref=0     exit=0  ref=0
  abs         exit=0  ref=0     exit=0  ref=0     (in-repo absolute override)
  rel         exit=0  ref=0     exit=0  ref=0     (in-repo relative override)
  outside     exit=0  ref=0     exit=0  ref=0     (override outside the repository)
  tilde       exit=0  ref=0     exit=0  ref=0     (~ expansion, no wall word)
  missing     exit=1  ref=0     exit=1  ref=0     (the ordinary missing-state exit, at main too)
```

**Identical in every cell. Nothing legitimate was broken, and nothing changed
that was not a wall.**

*A trap I fell into and record so the next door does not.* An earlier pass of
this table measured `exit=2` for all six. That was **my** bug, not the tool's:
zsh does **not** word-split an unquoted `$var`, so `python3 tools/session.py $a`
handed argparse one argument spelled `status --repo .` and it refused. Measured
with the arguments passed through properly quoted, the tool exits 0. **A door that measures a shell
tool through unquoted zsh expansion will manufacture a false refusal.**

### 2.5 THE DISCLOSED CONSEQUENCE, MEASURED — **pre-existing, and weaker than the maker disclosed**

The maker's deviation 3 says a clone whose own directory path contains a wall word
would have its `--state` override refused. I built exactly that: a full clone at
`…/walls/sheets/clones/platform`, and ran **both** tool versions in it.

```
  tool    invocation                  exit   first refusal
  main    default (no --state)          2    REFUSED: 3_Engineering.md is behind a wall …
  main    --state session/STATE.toml    2    REFUSED: 3_Engineering.md is behind a wall …
  main    verify                        2    REFUSED: 3_Engineering.md is behind a wall …
  cure    default (no --state)          2    REFUSED: 3_Engineering.md is behind a wall …
  cure    --state session/STATE.toml    2    REFUSED: session/STATE.toml is behind a wall …
  cure    verify                        2    REFUSED: 3_Engineering.md is behind a wall …
```

**A clone under a `sheets/` directory is ALREADY wholly unusable at `main`** — it
cannot run `status` or `verify` at all, because `guard_path(eng)` (cure line 756, `main` 755)
refuses `3_Engineering.md` first. The cure changes nothing about whether such a
clone works; it changes only *which path name appears in the first refusal line*
when `--state` is passed.

**Verdict on the disclosure: NOT a regression, and NOT introduced by the maker.**
It is a pre-existing shape of `guard_path` itself, and the maker's own decision
not to guard the default path is thereby vindicated more strongly than they
argued — guarding it would have added a refusal to a clone that already refuses.

### 2.6 One sibling worth naming

`--work` is user-supplied and **not** guarded; `captures()` (cure line 1365, `main` 1364) opens
files under `<work>/captures/` with no `guard_path`. Driven behind a wall it
leaked nothing (that reader only tests a file for the substring `RESULT:` and
never echoes it), and `adapter_roots` is built from `repo` and
`dirname(state_path)`, not from `work` — so `--state` being guarded now also
closes the adapter-root route. **A weaker hole in a sibling caller, out of this
cure's scope, named so it is not lost.**

**CURE 2 — VERIFIED.** Refuses before any read or write, exit 2, echoes nothing,
writes nothing, breaks no legitimate path. Two undisclosed bypasses (symlink,
case) named above as follow-ups in `guard_path`, not charges against this cure.

---

## CURE 3 — `verify --selftest` green over red. **VERIFIED.**

### 3.1 A genuinely clean baseline first, because the maker's was not

The maker's deviation 6 says an untouched `main` extraction reds **one** row. I
drove it and it does:

```
FAIL  STATE  campaign.repo names /Users/…/Libration AI Platform, which EXISTS on this
             machine and is NOT the repository being verified (…/door773/q1main).
63 of 64 checks hold; 1 FAILED.
```

**The maker's corrected statement is exactly right.** To get a true clean
quadrant I pointed `campaign.repo` at each throwaway tree and committed:
`64 of 64 checks hold; 0 FAILED` on both. Every quadrant below runs from that.

### 3.2 The four quadrants, driven — CLI for 1 and 2, in-process for 3 and 4

| quadrant | `verify` | `main --selftest` | `cure --selftest` |
|---|---|---|---|
| **1. clean tree** | 0 | **0** ✅ | **0** ✅ |
| **2. red tree** (sealed `.gitignore` deleted, 3 rows red) | 1 | **0** ← the defect | **1** ✅ |
| **3. broken self-test** (a predicate does not turn red) | — | **2** | **2** ✅ *untouched* |
| **4. no green row at all** (nothing to falsify → `pipeline INVALID`) | — | **2** | **2** ✅ *no `KeyError`* |

Same for `--json` in every cell (0 / 1 / 2 / 2) — the exit moves, the JSON keys do
not, exactly as deviation 4 discloses.

Quadrant 2 in full, from the cured tool:

> `SELFTEST OK — all 12 falsifications listed above turned their own row red …`
> `AND THE TREE IS RED ANYWAY — 3 rows above were already failing before --selftest reddened one on purpose. … `verify` with no --selftest reports the same 3. EXIT 1.`

`verify` alone on that same tree prints `3 FAILED.` and exits 1. **Same tree, same
number, same verdict** — and `SELFTEST OK` is still printed, so the fix did not
come from breaking the self-test.

### 3.3 Quadrant 4 is STRUCTURALLY IMPOSSIBLE, and I proved it rather than argued it

The brief asks for "a tree that is red ONLY in a row the selftest itself
falsifies." That case cannot exist:

> `        victim = greens[0]`

The falsified row is always the first **passing** row, so an already-red row can
never be the falsified one. I drove both orderings with forced row sets, with (A)
stubbed to pass so the exit under test is (B)-plus-tree:

```
                                            cure         main
  only row 0 red (falsified row is row 1)   exit=1       exit=0     base_bad=1  failed=2
  only row 1 red (falsified row is row 0)   exit=1       exit=0     base_bad=1  failed=2
  exactly ONE green row, rest red           exit=1       exit=0     base_bad=2  failed=3
  all green                                 exit=0       exit=0     base_bad=0  failed=1
```

`base_bad` never counts the deliberate red; `failed` is always `base_bad + 1`
(deviation 4's claim, confirmed). The new line's grammar is derived too —
*"1 row above **was**"* vs *"2 rows above **were**"*.

And the maker's *"`selftest` cannot be `None` here"* holds: with **no** green row,
`pipe_ok` is `False`, `if pred_bad or not pipe_ok: return 2` fires twenty lines
above, and the new `selftest["base_bad"]` is never reached. Driven — exit 2,
`INVALID`, **no exception**.

### 3.4 THE EXIT CONTRACT AGAINST THE CANON — the cure OBEYS it, it does not contradict it

`tools/session.py`'s own docstring, at `main`, verbatim:

> `EXIT CODES, the same in every subcommand:`
> `    0  clean`
> `    1  drift, a degradation, or a refusal. `verify` returns it when a row is red.`
> `    2  a broken instrument — … or the self-test proved nothing.`

`exchange/THE_HANDOFF.md:2050`, verbatim:

> `**Exit codes, and they are NOT the same in every subcommand.** For `verify`:`
> ``0` clean · `1` drift or a refusal · `2` a broken instrument.`

**Neither document states a separate exit for `--selftest`.** It is a flag on
`verify`, so it inherits `verify`'s contract — and under that contract, exit 0
with `3 FAILED.` on screen was the code contradicting **both** documents.
**The cure makes the code obey the canon. No document needs changing, and none
is changed.** The maker's claim is correct.

*Observation, not a charge:* those two sentences disagree with each other in
their headline — the tool says exit codes are *"the same in every subcommand"*,
`THE_HANDOFF.md` says they are *"NOT the same in every subcommand."* Both stand
at `main`; the cure touches neither. Named so it is not lost.

### 3.5 THE CI CLAIM — true as stated, and I sharpen it

The maker: *"Nothing in `scripts/land.sh`, `.github/workflows/` or `evals/`
invokes `session.py` at all."* Verified independently, three ways:

```
$ grep -c 'session.py' scripts/land.sh evals/run_evals.py
scripts/land.sh:0
evals/run_evals.py:0
$ git grep -ln "tools/session.py" main -- scripts .github evals
(nothing)
$ git show main:scripts/land.sh | grep -c session
0
```

`git grep "session\.py" main -- evals` returns hits **only** in
`evals/records/*.md` prose, and every one of them is about
`packages/spine/api/session.py` — a different file. **True.**

**But the safety question is not "does anything invoke it".** CI runs
`python evals/run_evals.py`; `run_evals.py` runs
`("spine-statespec", "python3 evals/statespec_shards.py")`; that runner globs
`GLOB = "test*.py"` over `packages/spine/tests`. So
**`test_session_tool.py` IS run by CI, and it calls
`session.cmd_verify(w, Args(selftest=True))` in-process** (line 1436 at `main`).
The changed path is exercised in CI — through the suite, not the CLI.

So I checked the only thing that could actually break: **does any test at `main`
assert `--selftest` → 0?** No. The one and only `selftest=True` drive in the
whole suite is

> `packages/spine/tests/test_session_tool.py:1439:            self.assertEqual(rc, 2)`

in `test_selftest_exits_two_when_a_falsification_does_not_turn_red`. It asserts
**2**, and the cure leaves 2 alone. **No existing CI assertion changes.**

**CURE 3 — VERIFIED.** All four quadrants correct, both falsifications intact,
`SELFTEST BROKEN → 2` untouched, canon obeyed rather than contradicted, and no
automation depends on the old 0.

---

## CURE 4 — `START_HERE.md`'s `tail -40`. **VERIFIED.**

### 4.1 The command was EXTRACTED from the file, never retyped

```
$ grep -n "^   awk " START_HERE.md
31:   awk '/^## /{e=""} {e = e $0 ORS} END{printf "%s", e}' session/HANDOFF_LOG.md
$ printf '%s' "$CMD" | od -c
   a w k   ' / ^ # #   / { e = " " }   { e   =   e   $ 0   O R S }   E N D { p r i n t f   " % s " ,   e } '   s e s s i o n / H A N D O F F _ L O G . m d
CMD length: 76
```

**Pure ASCII — plain `'` and `"`, no smart quotes, no HTML entity, no escape.**
It sits inside a fenced ```` ```bash ```` block indented three spaces as list
continuation, so a reader copying from rendered Markdown gets exactly those 76
bytes and a reader copying the raw line gets three harmless leading spaces.
**The quoting survives Markdown.**

### 4.2 Driven through all three shells on the current log

`/bin/sh`, `bash 3.2.57`, `zsh 5.9`; `awk` is macOS's BSD `awk` (one-true-awk,
version `20200816`) — the strictest of the common implementations.

```
  sh     exit=0   lines=47  headers=1  first=## 2026-09-10T18:15:43+0530 · claude-code · landing
  bash   exit=0   lines=47  headers=1  first=## 2026-09-10T18:15:43+0530 · claude-code · landing
  zsh    exit=0   lines=47  headers=1  first=## 2026-09-10T18:15:43+0530 · claude-code · landing

  log: 312 lines, newest header at line 266
  awk output IS byte-identical to sed -n '266,$p'   (3339 bytes both)
```

**The newest entry, whole, with exactly one header, in every shell.** Contrast,
same log, `main`'s prescribed command:

```
  tail -40 -> 40 lines, 0 headers
```

Zero headers. Defect confirmed; cure confirmed.

### 4.3 It does not rot — ten corpora, three shells each, all 30 runs correct

| corpus | result |
|---|---|
| exactly ONE entry | whole entry, 1 header ✅ |
| **ZERO entries (empty file)** | 0 bytes, exit 0 ✅ |
| ZERO entries, prose only, no `## ` at all | prints the whole file (see residual) |
| **TRAILING BLANK LINES** | 58 bytes in → 27 out, the trailing blanks preserved faithfully ✅ |
| file with NO trailing newline | `ORS` supplies exactly one, no more ✅ |
| the header is the LAST line of the file | that header alone ✅ |
| `### sub` inside an entry must NOT split it | does not split ✅ |
| a bare `## ` line | treated as a header — **the same rule as `parse_log`'s `startswith("## ")`** ✅ |
| a 400-entry / 2000-line log | 1 header, `## E400`, no fixed N anywhere ✅ |
| an entry containing `%s %d %%` and `C:\temp\new x\ty` | **verbatim** — `printf "%s", e` puts the text in the ARGUMENT, never the format ✅ |
| an entry with `·`, em dashes, curly quotes, `✓ ✗ ⟢` | byte-exact ✅ |

**And it agrees with the tool's own definition of an entry**, which is the claim
worth the most. Driven against `session.parse_log`:

```
  parse_log entries: 9
  awk output == parse_log's newest entry?  True     (3323 bytes both)
```

**The door and the instrument cannot disagree about where an entry starts.**

### 4.4 Two limits, named

* **A log with content but no `## ` header prints the WHOLE file.** The maker
  claimed only the empty-file case. Degenerate — there is no entry to show and
  nothing misleading is printed — but it is not "prints nothing".
* **One `awk` implementation was available to me.** No `gawk`, `mawk` or
  `busybox` on this machine. The construct uses only POSIX awk (`ORS`, `printf`,
  concatenation, `END`), and BSD awk is the strictest of the three, so I have no
  reason to doubt portability — but I measured one, and say so.

**CURE 4 — VERIFIED.**

---

## CURE 5 — §2.2 gains `exchange/sealed-lane/`. **VERIFIED.**

### 5.1 Four insertions, zero deletions, nothing else in the file moved

```
$ git diff --numstat -- exchange/THE_HANDOFF.md
4	0	exchange/THE_HANDOFF.md
$ diff <(git show main:exchange/THE_HANDOFF.md) <the staged file> | grep -c '^[<>]'
4
```

**Four changed lines in a 126 KB file, and all four are the new bullet.** A
diff of §2.2's top-level bullet list, `main` vs cure, shows one addition at
position 3 and **nothing else** — no bullet reworded, reordered or renumbered
(the entries are unnumbered, so renumbering was never at risk). It is placed
immediately after the `founder-lane` bullet, which is where a reader looking for
"the other `exchange/` lane" would look.

### 5.2 The citation to ruling 6 — accurate in every particular

`exchange/RULINGS_2026-09-08.md`, line 267, under `## Round 5 — 2026-09-09`:

> `6. **`exchange/sealed-lane/` — RULED: HIS, IN THE §2.2 SENSE. NAME IT, NEVER OPEN IT.**`
> `   … six tracked files … `tools/session.py`'s `NEVER_OPEN` did not name it. …`
> `   **RATIFIED IN TEXT: 2026-09-09**`

Against the cure's bullet:

| the bullet claims | the ruling says | ✓ |
|---|---|---|
| **ruling 6** | item `6.` | ✅ |
| of `exchange/RULINGS_2026-09-08.md` | that file | ✅ |
| (Round 5, 2026-09-09) | `## Round 5 — 2026-09-09` | ✅ |
| *"RULED: HIS, IN THE §2.2 SENSE. NAME IT, NEVER OPEN IT."* | **verbatim** | ✅ |
| (6 files) | *"six tracked files"* | ✅ |
| `tools/session.py` carries it in `NEVER_OPEN` | `NEVER_OPEN = (…, "/exchange/sealed-lane/", …)` | ✅ |

Counts re-derived by me **without opening or printing a single filename**:

```
git ls-tree main:exchange/sealed-lane  | wc -l  ->  6
git ls-tree main:exchange/founder-lane | wc -l  ->  4    (matches the bullet above it)
```

And the maker's 0 / 1 / 2 mention claim, re-derived:

```
exchange/THE_HANDOFF.md          0
tools/session.py                 1
exchange/RULINGS_2026-09-08.md   2
```

**The list a stranger is told to read for the walls omitted a wall the founder
ruled on and the code already enforces. It no longer does.**

### 5.3 Style

The bullet directly above it reads `- **`exchange/founder-lane/`** (4 files) —
his lane.` The new one is `- **`exchange/sealed-lane/`** (6 files) — his lane
too, …`: bold backticked path, `(N files)`, em dash, statement. Same shape, same
place, and §2.2 already carries bullets far longer (the `A45` bullet runs
thirteen lines). **Style matches.**

**CURE 5 — VERIFIED.**

---

## THE WITNESSES — I RE-RAN BOTH SIDES. Every count matches.

Three trees, each a fresh `git archive main | tar -x`, `git init`-ed and
committed, so nothing carried over between them:

| tree | `tools/session.py` | test file |
|---|---|---|
| `w-main` | `f9e25724…` (`main`) | `1c427b63…` (`main`) |
| `w-red` | `f9e25724…` (`main`) | `9375d05c…` (**the cure's**) |
| `w-cure` | `e7e7c151…` (the cure) | `9375d05c…` (the cure) |

### Whole-file runs, both interpreters

```
  Python 3.14.3    w-main   Ran 116 tests  OK
  Python 3.14.3    w-red    Ran 136 tests  FAILED (failures=10, errors=6)
  Python 3.14.3    w-cure   Ran 136 tests  OK

  Python 3.12.14   w-main   Ran 116 tests  OK
  Python 3.12.14   w-red    Ran 136 tests  FAILED (failures=10, errors=6)
  Python 3.12.14   w-cure   Ran 136 tests  OK
```

**`FAILED (failures=10, errors=6)` and `Ran 136 tests … OK`, on BOTH
interpreters — exactly the maker's numbers, measured by me.** `116` before, `136`
after, and all 116 of `main`'s own cases are still green.

*(The 3.14 verdict line needs `PYTHON_COLORS=0`; 3.14 colourises unittest output
and an ANSI-wrapped `OK` does not match a naive `grep -E '^OK'`. Noted because a
door that reads that run wrong will report a false green.)*

### The per-case matrix — 20 cases × 2 trees × 2 interpreters = 80 runs

Case names extracted from the **diff**, not from the maker's roster:

| case (class prefix trimmed) | m3.14 | c3.14 | m3.12 | c3.12 |
|---|---|---|---|---|
| `ResumeDisclosesStaleness.test_the_landing_type_is_one_the_instrument_can_name` | RED | PASS | RED | PASS |
| `…test_what_came_after_is_counted_by_type_not_only_by_number` | RED | PASS | RED | PASS |
| `…test_the_staleness_is_disclosed_ABOVE_the_entry_it_is_about` | RED | PASS | RED | PASS |
| `…test_the_elapsed_time_is_named_and_the_newest_entry_with_it` | RED | PASS | RED | PASS |
| `…test_the_payload_carries_the_staleness_for_a_caller_that_wraps_this` | RED | PASS | RED | PASS |
| `…test_a_duration_is_computed_from_the_offset_never_read_off_the_string` | RED | PASS | RED | PASS |
| `…test_a_stamp_that_will_not_parse_is_unknown_and_never_guessed_recent` | RED | PASS | RED | PASS |
| `…test_a_type_this_program_does_not_recognise_is_named_not_swallowed` | RED | PASS | RED | PASS |
| `…test_a_checkpoint_that_IS_the_newest_entry_is_not_called_stale` | RED | PASS | RED | PASS |
| `…test_the_sixty_line_cap_is_untouched_by_the_disclosure` | **PASS** | PASS | **PASS** | PASS |
| `…test_the_refusal_over_an_absent_checkpoint_still_shouts` | RED | PASS | RED | PASS |
| `TheStateOverrideIsBehindTheSameWall.test_status_refuses_a_walled_state_file_and_echoes_nothing_from_it` | RED | PASS | RED | PASS |
| `…test_pause_never_writes_a_declaration_into_a_walled_state_file` | RED | PASS | RED | PASS |
| `…test_every_wall_is_refused_through_this_flag_not_only_sheets` | RED | PASS | RED | PASS |
| `…test_a_relative_override_is_resolved_before_it_is_judged` | RED | PASS | RED | PASS |
| `…test_a_state_path_outside_the_walls_still_works` | **PASS** | PASS | **PASS** | PASS |
| `TheSelfTestDoesNotHideALiveFailure.test_selftest_over_a_red_tree_exits_one_exactly_as_verify_does` | RED | PASS | RED | PASS |
| `…test_a_json_caller_gets_the_trees_verdict_too` | RED | PASS | RED | PASS |
| `…test_a_tree_whose_rows_are_all_green_still_exits_zero` | **PASS** | PASS | **PASS** | PASS |
| `…test_a_broken_selftest_still_outranks_a_red_tree` | **PASS** | PASS | **PASS** | PASS |

**16 red-then-green on both interpreters; 4 pass both ways.** 16 red = the
`failures=10, errors=6` of the whole-file run. **NO WITNESS PASSES AGAINST `main`
BEYOND THE FOUR DECLARED GUARDS**, and the four are the four the maker named.
They carry `# GUARD — passes against `main` too.` in the file itself, at lines
1827, 1929, 1983 and 2004, each with the reason it exists. A fifth comment at
1841 is honest about being a hybrid — *"GUARD on its first assertion, WITNESS on
its second"* — and that case does go RED against `main`, exactly as it should.

### The test file is a pure APPEND

```
$ diff main:test_session_tool.py <staged> | grep -E '^[0-9]'
1712a1713,2018
```

**One hunk, 306 inserted lines at the end. Not one existing line touched.**

### Every sibling suite, with the WHOLE package applied

```
  test_session_oidc        Ran 40 tests   OK
  test_door_verdict        Ran 46 tests   OK
  test_adapter_sources     Ran 17 tests   OK
  test_door_files          Ran  9 tests   OK
  test_session             Ran 18 tests   OK
```

All five counts match the maker's exactly.

---

## THE DISCLOSED DEVIATION — **KEEP.**

*"one entry per **pause or resume**"* → *"one entry per **pause, landing or
resume**"*, plus a re-wrap of that paragraph.

### The facts I measured

1. **The sentence was already false at `main`, by eight entries.** Counted with
   the tool's own parser: `total entries: 9  by type: {'pause': 1, 'landing': 8}`.
   Reverting the three words **restores a falsehood** — it does not restore a truth.
2. **Cure 4 makes that falsehood conspicuous on the same screen.** The first line
   the new command prints is `## 2026-09-10T18:15:43+0530 · claude-code · landing`.
   Three lines below it the door would say the log holds one entry per pause or
   resume. **A door that prints a `landing` and then denies landings exist teaches
   its reader to distrust the door**, which is the one thing `START_HERE.md`
   cannot afford — it is the single canonical entry point.
3. **The tool now names `landing` too.** Cure 1 puts it in `LOG_TYPES` and the
   disclosure says *"8 landing"*. Reverting would leave `START_HERE.md` as the
   only artefact still denying a type the instrument names out loud.
4. **It is three words in the paragraph the cure was already editing**, not a
   second edit somewhere else, and it changes no behaviour.

### The counter-argument, stated fairly

Keeping it puts `START_HERE.md` at odds with `session/HANDOFF_LOG.md`'s own
header — which still reads *"One entry per pause or resume"* and *"`## <ISO-8601
local> · <harness> · <pause|resume>`"* — and with `append_log`'s new-file
literal, both of which the maker deliberately left byte-identical (I diffed the
literal: identical). So after this change three artefacts describe the log's
format and **two of them are stale**.

**That is an argument for fixing the other two, not for breaking the third.**
Reverting makes all three consistently wrong; keeping makes one right and leaves
the stale pair visible for the hand that may lawfully append to the log. The
maker names that opening in *WHAT I COULD NOT DO* and is right that only an
appending hand or the founder can close it.

### The scope-creep test

Scope creep is an edit whose need was not created by the edit you were asked to
make. This one's need **was** created by it: the replacement command's first
output line is a `landing` header. Had the maker replaced the command and left
the sentence, I would be charging them for it now. **A truthfulness repair three
lines below your own hunk, made necessary by your own hunk, is finishing the
edit.**

**RECOMMENDATION: KEEP.** Three words, zero behaviour, and reverting them
reinstates a claim the repository's own log has disproved eight times.

---

## THE "ALSO CHECK" LIST

| check | result |
|---|---|
| every staged file is `main`'s bytes + hunks, reverts nothing | **✅** — 4 paths, `+127−6 / +306−0 / +11−5 / +4−0` exact; every removed line read and accounted for |
| no sealed path in the package (the twelve in `SEALED`) | **✅ NONE** — checked against `main`'s own constants, 12 sealed paths enumerated |
| no never-open path in the package | **✅ NONE** — `NEVER_OPEN` × 4 + `NEVER_OPEN_SUBSTR` × 2, all clear |
| `LOG_TYPES` had zero readers at `main` | **✅ TRUE** — `git grep LOG_TYPES main` returns one line, the declaration |
| the package leaves `session/HANDOFF_LOG.md` alone | **✅** — not in the package; `git status` after overlay shows 4 paths, and that is not one |
| no `__pycache__` staged | **✅** — and no `*.pyc`, no dotfile, no `.DS_Store`, no symlink |
| the two retired claim strings | **✅ 0 hits** in all four staged files **and** in the maker's report — read mechanically out of `test_corpus.py`'s tuple by `ast.literal_eval`, counted, **never printed** |
| the founder's checkout | **✅ clean at `2961a1f`, before and after.** No state-changing git command was run in it |

---

## WHAT I FOUND THAT THE MAKER DID NOT DISCLOSE

Ordered by weight. **None of them blocks this package**; all are one-line
follow-ups.

1. **`--state` behind a wall is still reachable through a SYMLINK.**
   `os.path.abspath` does not resolve links. Driven: content from a decoy behind
   a `sheets/` wall reached stdout through the cured tool, exit 0, no refusal.
   *Fix: `realpath` in `guard_path`, which serves all ten callers.*
2. **`--state` behind a wall is still reachable by CASE on a case-insensitive
   volume.** `SHEETS/` and `sheets/` are the same inode here (proved by `stat`);
   `guard_path` matches case-sensitively. Same leak, same exit 0.
   *Fix: `.lower()` on the probe in `guard_path`.*
3. **`entry_kinds`'s docstring example contradicts its own output.** It shows
   `8 landing, 1 resume`; the function returns `1 resume, 8 landing` (LOG_TYPES
   order). Cosmetic, one word.
4. **The stale banner tells the reader to "read that one whole" and hands over no
   command**, while the truncation branch twenty lines below *does* hand over a
   `sed -n '/…/,$p'`. Asymmetric.
5. **`--work` is user-supplied and unguarded**; `captures()` opens files under it
   with no `guard_path`. Weak — that reader only tests for the substring
   `RESULT:` and echoes nothing — but it is the same shape in a sibling caller.
6. **A log with content but no `## ` header makes the new `awk` print the whole
   file.** Degenerate, harmless, but not "prints nothing".
7. **`list.index` in `resume_log_view` mis-locates a byte-identical duplicate
   entry**, which now feeds a headline number. **Pre-existing and byte-identical
   to `main`** — named, not charged.
8. **Two canon documents disagree in their headline about exit codes** —
   `session.py`'s docstring says *"the same in every subcommand"*,
   `THE_HANDOFF.md:2050` says *"they are NOT the same in every subcommand."*
   Both at `main`; the cure touches neither.
9. **The maker's CI claim is true but incomplete.** Nothing *invokes*
   `session.py` — verified three ways. But CI runs `evals/run_evals.py` →
   `evals/statespec_shards.py` (`GLOB = "test*.py"`) → `test_session_tool.py`,
   which calls `cmd_verify(…, selftest=True)` **in-process**. The changed path IS
   exercised by CI. I checked the thing that mattered: the only `selftest=True`
   assertion at `main` asserts **2**, which the cure leaves alone. **No CI
   assertion changes.**

---

## VERDICT

| cure | verdict |
|---|---|
| 1 — stale checkpoint disclosed above the entry | **VERIFIED.** Every banner number derived, proven by making it change (90.6 → 91.07 → 91.1 on the same bytes) and by eleven log shapes I built. Disclosure without re-selection is **sufficient and correct**. |
| 2 — `--state` through the never-open wall | **VERIFIED.** Refuses before any read or write, exit 2, echoes nothing, writes neither the walled file nor the log; all six legitimate spellings behave identically to `main`. Two undisclosed bypasses (symlink, case) named — residual holes in `guard_path`, **not regressions**. The disclosed clone-under-a-wall-word consequence is **pre-existing**: such a clone already refuses at `main`, for `status` and `verify` alike. |
| 3 — `verify --selftest` exiting 0 over red | **VERIFIED.** All four quadrants correct on both trees and both JSON paths; both falsifications intact; `SELFTEST BROKEN → 2` untouched; the canon is **obeyed, not contradicted**; nothing in `land.sh`, `.github/workflows/` or `evals/` invokes the tool, and no existing CI assertion changes. |
| 4 — `START_HERE.md`'s `tail -40` | **VERIFIED.** Run as written in the file through `sh`, `bash` and `zsh`: the newest entry whole, one header, byte-identical to `sed -n '266,$p'` **and** to `parse_log`'s own newest entry. Does not rot across ten corpora. Quoting survives Markdown. |
| 5 — §2.2 gains `exchange/sealed-lane/` | **VERIFIED.** 4 insertions, 0 deletions, four changed lines in the whole file, no bullet reworded or reordered, ruling 6 quoted verbatim and accurate in every particular, counts re-derived without opening or naming a file, style matches. |
| the disclosed deviation | **KEEP.** |

**Witness counts I measured:** `main` + the cure's test file → **`Ran 136 tests`,
`FAILED (failures=10, errors=6)`** on Python **3.14.3** and **3.12.14**; the whole
package → **`Ran 136 tests … OK`** on both; `main` alone → **`Ran 116 tests … OK`**
on both. Per case: **16 red-then-green on both interpreters, 4 GUARDs passing both
ways, and no witness passes against `main` beyond those four.**

This package does what it says, in the way it says, and nothing else. The nine
findings above are follow-ups, not defects in what was claimed. It reverts
nothing, touches no sealed and no walled path, leaves the handoff log alone, and
leaves the founder's checkout clean at `2961a1f`.

CODE SAFE

---

## DELTA ROUND — the wall

*Door: **Claude Opus 5 (1M context)**, effort: **maximum**. 2026-09-10. Round 1
above is untouched. I made none of this delta. I verified it and I attacked it.
Object: the two files this delta changed inside
`/Users/deepankerseth/Work/libration-campaign/build/cure/pkg/`. Maker's section:
`build/cure/MAKER-REPORT.md`, `## DELTA — the wall against symlinks and case`.
Worker id **789**, mine alone; no container was started and no other worker's
container was touched (one belonging to worker 732 is running and I left it
alone). My work is confined to `/Users/deepankerseth/door789/`. I opened no other
agent's directory, `build/*/work` included.*

**Every number below is one I produced.** Where a number of mine differs from the
maker's, the difference is stated rather than smoothed. Every wall test used
decoys **I** created containing nothing but the literal
`DECOY-CANARY-789-NOT-REAL-CONTENT`. No real walled file was opened, named or
read at any point.

---

### D0 — THE FOUR DIGESTS, AND A STRONGER PROOF THAN A DIGEST

```
d4f78faa216d780b837564b2ec8436ba1e0b8b36ec3b240b7b8a9831df6ba1a2  tools/session.py
37b10dfe2e453576ce900b8227acd69f5e266b7957fc314c7874e60442c59f3b  packages/spine/tests/test_session_tool.py
a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec  START_HERE.md
a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51  exchange/THE_HANDOFF.md
```

All four match the claim. The last two are **byte-identical to the digests in
§0.2 above**, so the two documents I doored in round 1 are the two documents
here. Re-digested at the END of this round: unchanged.

**But a digest only proves a file is what it is claimed to be. It does not prove
the published hunk is the WHOLE change.** So I proved that too, by
reverse-application rather than by reading:

```
the maker's diff block, parsed into its `before` and `after` texts
   after-text occurs in the delta's session.py:  1 time
   delta's session.py with after -> before      -> sha256 e7e7c151840e67c1011b75bcddb42dbb98049f185022e5fe0a81de4b3d1b5697
   the doored session.py I measured in round 1  -> sha256 e7e7c151840e67c1011b75bcddb42dbb98049f185022e5fe0a81de4b3d1b5697
```

**Undoing the published hunk reproduces round 1's file to the byte.** Therefore
the hunk is the entire change to `tools/session.py`; `+52 −2` is exact; and
`LOG_TYPES`, the staleness banner, the 60-line cap and `verify --selftest`'s
0/1/2 are untouched **by construction, not by inspection** — no other byte of
that file moved.

The same for the suite, which needed more care because the naive diff misleads:

```
$ diff main:test_session_tool.py <the delta's>  ->  1710a1711,1731 · 1711a1733,1736 · 1712a1738,2143
```

**Three hunks, where round 1 measured one.** That is a `diff` alignment artifact,
not three insertion sites: `main`'s lines 1711 and 1712 are blank, and the added
block also begins with blanks, so `diff` splits the hunk around them. The
GUARD-comment line numbers settle it — round 1 recorded them at 1827, 1929, 1983,
2004 with a hybrid at 1841; in the delta they sit at 1827, **2054**, **2108**,
**2129**, hybrid still at 1841. Three offsets of exactly `+125`, two of exactly
`+0`. So the insertion is one contiguous block between doored 1841 and doored
1929. Confirmed by reconstruction:

```
removing ONE contiguous 125-line block (delta lines 1928..2052) from the delta's suite
   -> sha256 9375d05c4700c6cc57f2d8b6f8430da9e4e80a64408f0a3cc5bbb1af5868f6cf
   the doored suite I measured in round 1
   -> sha256 9375d05c4700c6cc57f2d8b6f8430da9e4e80a64408f0a3cc5bbb1af5868f6cf
```

**Not one line of `main`'s 1720 and not one line of round 1's 306 was altered.**
`+125 −0` is exact.

Cumulative against `main`, measured on my own overlay of all four staged files:

```
 M START_HERE.md                                11    5
 M exchange/THE_HANDOFF.md                       4    0
 M packages/spine/tests/test_session_tool.py   431    0
 M tools/session.py                            179    8
```

Four paths, no more. **Every cumulative number in the maker's table is exact.**

The package holds **exactly four regular files** — no `__pycache__`, no `*.pyc`,
no dotfile, no `.DS_Store`, no symlink — and there is no `__pycache__` anywhere
under `build/cure/` outside the previous makers' `work/` trees, which I did not
open. `guard_path` returns **the caller's own string object** (`returned is
argument` → `True` on every non-refusing input I drove), so the byte-parity claim
has the precondition it needs.

---

### D1 — MY ROUND-1 ATTACKS, RE-DRIVEN. Both bypasses are closed.

The volume under my work is case-**in**sensitive, proved by inode rather than
assumed from the platform:

```
$ stat -f '%d:%i %N' <W>/walls/sheets <W>/walls/SHEETS
16777232:36081967  <W>/walls/sheets
16777232:36081967  <W>/walls/SHEETS        ← one directory, two spellings
```

*And I checked the leak channel before I trusted a zero.* My first decoy used the
wrong TOML keys and `main` echoed nothing, so every cell read `leak=0` and proved
nothing. Rebuilt against the real schema, `main` leaks **2** occurrences of my
canary through `status` on a parseable decoy and **1** through the parse error on
an unparseable one — round 1's numbers, reproduced. **A leak column that cannot
go non-zero is not evidence**, and mine can.

`ref` = occurrences of `REFUSED:`; `leak` = occurrences of my canary.

| `--state <path> status` | `main` | doored (round 1) | **delta** |
|---|---|---|---|
| direct `sheets/` | 0 / ref 0 / **leak 2** | 2 / 1 / 0 | **2 / 1 / 0** |
| direct `exchange/founder-lane/` | 0 / 0 / **2** | 2 / 1 / 0 | **2 / 1 / 0** |
| direct `exchange/sealed-lane/` | 0 / 0 / **2** | 2 / 1 / 0 | **2 / 1 / 0** |
| direct `crucible/ANSWERS…` | 0 / 0 / **2** | 2 / 1 / 0 | **2 / 1 / 0** |
| direct `DOSSIER…` (substring) | 0 / 0 / **2** | 2 / 1 / 0 | **2 / 1 / 0** |
| direct `….env` (substring) | 0 / 0 / **2** | 2 / 1 / 0 | **2 / 1 / 0** |
| **symlink, innocent name → `sheets/`** | 0 / 0 / **2** | 0 / 0 / **2** ← BYPASS A | **2 / 1 / 0** ✅ |
| **`SHEETS/`** | 0 / 0 / **2** | 0 / 0 / **2** ← BYPASS B | **2 / 1 / 0** ✅ |
| **`ShEeTs/`** mixed case | 0 / 0 / **2** | 0 / 0 / **2** | **2 / 1 / 0** ✅ |
| **`Dossier…`** case-varied substring | 0 / 0 / **2** | 0 / 0 / **2** | **2 / 1 / 0** ✅ |
| **`….ENV`** case-varied substring | 0 / 0 / **2** | 0 / 0 / **2** | **2 / 1 / 0** ✅ |
| **`crucible/answers…`** case-varied | 0 / 0 / **2** | 0 / 0 / **2** | **2 / 1 / 0** ✅ |
| **symlink chain** link→link→wall | 0 / 0 / **2** | 0 / 0 / **2** | **2 / 1 / 0** ✅ |
| **relative symlink target** (`../sheets/…`) | 0 / 0 / **2** | 0 / 0 / **2** | **2 / 1 / 0** ✅ |
| **directory symlink**, no `..` | 0 / 0 / **2** | 0 / 0 / **2** | **2 / 1 / 0** ✅ |
| **`..` THROUGH a directory symlink** | 0 / 0 / **2** | 0 / 0 / **2** | **2 / 1 / 0** ✅ |
| `..` plain traversal (round 1's) | 0 / 0 / **2** | 2 / 1 / 0 | **2 / 1 / 0** |
| **`SHEETS/x` not created yet** (`sheets/` exists) | 1 / 0 / 0 | 1 / 0 / 0 | **2 / 1 / 0** ✅ |
| **`SHEETS/sub/x` not created yet, depth 2** | 1 / 0 / 0 | 1 / 0 / 0 | **2 / 1 / 0** ✅ |
| `SHEETS/sub/<existing>` depth 2 | 0 / 0 / **2** | 0 / 0 / **2** | **2 / 1 / 0** ✅ |

Every attack the brief named — a symlink into a wall, `SHEETS/` for `sheets/`,
`..` traversal through a symlink, a symlink chain, a symlink to a symlink, a
relative symlink — **now refuses with exit 2 and no canary leak.** Two remarks a
door owes:

* **The plain `..` traversal was already refused by the doored cure**, because
  `abspath` normalises `plain/../sheets/x` into a string that still spells
  `/sheets/`. I therefore built the discriminating shape — `..` back out of a
  *directory symlink*, whose lexical normalisation carries no wall word at all —
  and that one leaked through the doored cure and refuses in the delta.
* **I predicted a depth-2 gap in the parent comparison and I was wrong.**
  `SHEETS/sub/NEW.toml` where `sheets/sub` exists: I expected no refusal, because
  I assumed the case-variant substitution only reached the last component. It
  reaches wherever the wall word is, so `dirname` of both spellings still names
  one directory and it refuses. **Recorded because I got it wrong, not because it
  went my way.**

The write half, with a **fresh decoy written before every single run** so the
"changed" column cannot be an artifact of an earlier tool's write:

| `pause --state <path>` | tool | exit | ref | walled file | handoff log |
|---|---|---|---|---|---|
| direct `sheets/` | main | 0 | 0 | **WRITTEN** | **CHANGED** |
| | doored | 2 | 1 | untouched | same |
| | **delta** | **2** | **1** | **untouched** | **same** |
| `SHEETS/` case variant | main | 0 | 0 | **WRITTEN** | **CHANGED** |
| | doored | 0 | 0 | **WRITTEN** ← the bypass WROTE | **CHANGED** |
| | **delta** | **2** | **1** | **untouched** | **same** |
| symlink → `sheets/` | main | 0 | 0 | **WRITTEN** | **CHANGED** |
| | doored | 0 | 0 | **WRITTEN** | **CHANGED** |
| | **delta** | **2** | **1** | **untouched** | **same** |
| `SHEETS/NEW.toml`, not created yet | doored | 0 | 0 | untouched | **CHANGED** |
| | **delta** | **2** | **1** | **untouched** | **same** |

**BYPASS B was a write bypass, not only a read one**, and the delta closes both
halves before the file is opened and before the log is appended.

---

### D2 — THE `.lower()` REJECTION. **The maker is right, and understated its own case.**

I recommended `realpath` **and** — my round-1 words, verbatim — *"`.lower()` on
the probe in `guard_path`."* The maker rejected it on two grounds. I built both
counterfactuals in my own scratch rather than argue:

* `session_blunt_probe.py` — the doored tool with `realpath` and my recommendation
  **taken literally**: `.lower()` on the probe, walls unchanged.
* `session_blunt_both.py` — the charitable reading: `realpath` and a fold of
  **both** sides.

**Argument (b), that it is *under*-broad — TRUE, and it is worse than the maker
said.** `NEVER_OPEN` and `NEVER_OPEN_SUBSTR` hold **two** upper-case walls, not
one:

```
'/crucible/ANSWERS'   cannot occur in a lower-cased probe -> THIS WALL STOPS MATCHING
'DOSSIER'             cannot occur in a lower-cased probe -> THIS WALL STOPS MATCHING
```

Measured on this volume, against the **exact** wall spellings — paths that `main`
itself refuses:

```
                                     doored        bluntP(my words)   delta
  DOSSIER_789.toml   (exact wall)    e2/r1/l0      e0/r0/LEAK 2       e2/r1/l0
  crucible/ANSWERS_789 (exact wall)  e2/r1/l0      e0/r0/LEAK 2       e2/r1/l0
  Dossier_789.toml   (case variant)  e0/r0/l2      e0/r0/LEAK 2       e2/r1/l0
```

**My round-1 recommendation, applied as written, would have opened two walls that
both `main` and the doored cure held shut — and still not closed the one it was
aimed at.** The maker named one wall; there are two. I record that against
myself.

**Argument (a), that a fold over-refuses on a case-sensitive volume — TRUE, and I
did not have to take it on faith.** I created one:

```
$ hdiutil create -size 80m -fs "Case-sensitive APFS" -volname CS789 …   (attached, then detached)
$ stat -f '%d:%i %N' /Volumes/CS789/probe/sheets /Volumes/CS789/probe/SHEETS
16777239:17  …/sheets
16777239:18  …/SHEETS          ← two genuinely different directories
```

All five tools on that volume, `--state <path> status`:

| path there | correct | `main` | doored | bluntP | bluntB | **delta** |
|---|---|---|---|---|---|---|
| `sheets/DECOY` — genuinely walled | REFUSE | 0 / leak 2 | 2 ✅ | 2 ✅ | 2 ✅ | **2 ✅** |
| `SHEETS/DECOY` — **not a wall here** | allow | 0 ✅ | 0 ✅ | **2 ✗ over-refusal** | **2 ✗ over-refusal** | **0 ✅** |
| `Dossier_notes` — **not a DOSSIER here** | allow | 0 ✅ | 0 ✅ | 0 ✅ | **2 ✗ over-refusal** | **0 ✅** |
| `DOSSIER_real` — exact wall | REFUSE | 0 / leak 2 | 2 ✅ | **0 ✗ leak 2** | 2 ✅ | **2 ✅** |
| symlink → `sheets/` | REFUSE | 0 / leak 2 | **0 ✗ leak 2** | 2 ✅ | 2 ✅ | **2 ✅** |
| legit symlink, no wall | allow | 0 ✅ | 0 ✅ | 0 ✅ | 0 ✅ | **0 ✅** |

**The delta is the only one of the four candidates correct in all six cells.**
`bluntP` gets three wrong, `bluntB` two, the doored cure one. Same-file identity
is the right choice on both axes and the maker proved it the right way.

**VERDICT ON THE REJECTION: upheld in full. My round-1 recommendation was wrong,
and rejecting it was correct.**

---

### D3 — WHAT THE MAKER SAYS IT DOES NOT COVER. All three driven; two accurate, one overstated.

| disclosed gap | driven | accurate? |
|---|---|---|
| **1. a hard link into a wall** | delta `exit 0`, **leak 2**; inode of the link and of the walled file identical (`16777232:36081973` both) | **ACCURATE.** And correctly out of scope: the identity test compares a path against a case-variant *of itself*, never against a walled directory's contents, exactly as stated. Closing it means `stat`-ing every file under every walled directory on every guard call. **Should not have been in scope.** |
| **2. a walled directory that does not exist yet** | `--state <W>/nowall/SHEETS/x.toml`, no `sheets/` anywhere: `exit 1`, no refusal, all three tools | **ACCURATE about the non-refusal, OVERSTATED about the consequence.** |
| **3. a not-yet-existing leaf whose own name case-varies a substring wall** | `Dossier_new.toml`: `exit 1`, no refusal, all three tools | **ACCURATE**, and the asymmetry it names is real: the *exact* spelling `DOSSIER_new.toml` is refused even when absent, because that branch is a pure string test. |

**The overstatement, measured.** The maker writes that in case 2 *"`pause` would
create `SHEETS/`."* It does not. Driven:

```
$ <delta> --state <W>/nowall/SHEETS/x_789.toml pause --repo <repo> --note … --no-open-pr
exit 0
  state: no state file at <W>/nowall/SHEETS/x_789.toml, so the …
  parent directory: NOT CREATED       the file: NOT CREATED
```

`set_keys` is *"a NARROW TARGETED REWRITE of named values inside one table"* — it
opens an existing file, finds an existing `[in_flight]`, and rewrites keys. It
creates neither the file nor its parent. **The gap is real; its consequence is
milder than the maker claimed.** An honest direction to be wrong in, and still a
number that did not match what I measured.

**The other three disclosures I could reach:**

* **The check-to-use race (item 4) — REAL, and I demonstrated it without racing.**
  `guard_path` on a link pointing outside every wall returns the caller's
  unresolved string; re-point that link into `sheets/`; the caller opens the
  string it was handed and **the canary reaches it**. The maker chose byte-parity
  over closing this and said so. That is the right trade for a tool whose
  `--state` value is echoed and whose `adapter_roots` derive from
  `dirname(state_path)` — but it means the guard answers about the path *as it
  was*, and the disclosure is exact.
* **`--work` still unguarded (item 5) — CONFIRMED**, `exit 0` and no refusal for
  `--work <W>/sheets/workdir` and its case variant, on all three tools. It leaks
  nothing: line 1415 tests a capture for the substring `RESULT:` and line 872
  scrapes three-digit worker ids; neither echoes a byte. Round 1's finding 5,
  unchanged and unclaimed.
* **Windows (item 6)** — not measured by me either. `os.path.samefile` is
  documented there; nothing in this delta was driven on it. Agreed as stated.

---

### D4 — WHAT I FOUND THAT THE MAKER DID NOT. Three, and the first is a REGRESSION.

#### D4.1 — `realpath` NARROWS as well as widens: a wall reached through a symlinked component is no longer a wall. **Undisclosed, and it leaks.**

The maker's justification says of `realpath`: *"it is unambiguously right and
**widens nothing** — it changes which *file* the probe describes, not which files
are walled."* **That sentence is false, and I measured it false.** It changes
which files are walled in both directions. A wall is a *string* rule; resolving
the string before testing it can resolve the wall word away.

```
<W>/wallsym/sheets  ->  <W>/realsheets        (the WALL COMPONENT is a symlink)

  --state <W>/wallsym/sheets/DECOY_PARSEABLE_789.toml  status
     main    exit 0  ref 0  leak 2
     doored  exit 2  ref 1  leak 0        ← the package this delta amends REFUSED it
     delta   exit 0  ref 0  LEAK 2        ← the delta OPENS it

  pause into the same path
     doored  exit 2  ref 1  file untouched, log untouched
     delta   exit 0  ref 0  file WRITTEN, log CHANGED
```

**A path that literally spells `/sheets/` is opened, believed, printed back and
written into — where the doored cure refused it.** The lesser sibling: a symlink
*living inside* `sheets/` and pointing out (`<W>/sheets/link_out.toml`) is now
allowed where the doored cure refused it — same mechanism, no walled bytes
disclosed.

**How far does it reach?** Not into the object this package will be applied to. I
checked the founder's own walls by mode alone, opening nothing:

```
$ git ls-tree main -- sheets exchange/founder-lane exchange/sealed-lane
  040000 tree  exchange/founder-lane
  040000 tree  exchange/sealed-lane
  040000 tree  sheets
```

**All three are real directories, not symlinks (`120000`).** So this is not live
today. It becomes live the moment anyone moves a wall onto another volume and
leaves a link behind — and it fails **silently**, with no test in the suite that
would notice.

**The fix is one clause, in the function this delta already touches:** test the
walls against the unresolved spelling *as well as* the resolved one, and refuse
if either is walled. The delta already computes both.

I record plainly that the doored cure refused this shape **by accident** — its
string test never saw a link — not by design. It is still a shape that leaked
before this delta and does not leak after it, and a door has to say so.

#### D4.2 — the case fix's index arithmetic is unsound: `str.lower()` is not length-preserving.

```python
low = probe.lower()
for w in walls:
    i = low.find(w.lower())          # an index into `low`
    ...
    alt = probe[:i] + w + probe[i + len(w):]     # spliced into `probe`
```

`i` indexes `low`; the splice indexes `probe`. Those agree only while `lower()`
preserves length, and it does not: `"İ".lower()` (U+0130) is two characters.
Driven, on a real path:

```
probe    …/walls/İdir/SHEETS/DECOY_789.toml     len 61
low      …                                      len 62      ← one longer
i        40   (an index into `low`)
alt      …/walls/İdir//sheets/ECOY_789.toml     ← the `D` eaten, a slash doubled
alt exists: False
```

That particular path is rescued by luck — the doubled slash collapses, so the
`dirname` comparison still names the right directory and it refuses. Push the
corruption into a directory component and nothing rescues it:

```
  --state <path> status                        main     doored   delta
  İ/SHEETS/sub/f_789.toml   (real dir sheets/)  0/l2     0/l2     0 / ref 0 / LEAK 2   ✗
  İ/Dossier_789.toml        (real DOSSIER…)     0/l2     0/l2     0 / ref 0 / LEAK 2   ✗
  İ/x.ENV                   (real x.env)        0/l2     0/l2     0 / ref 0 / LEAK 2   ✗
  İx/SHEETS/subdir/inner/f  (deeper)            0/l2     0/l2     0 / ref 0 / LEAK 2   ✗
  plain/Dossier_789.toml    (the SAME shape,
                             without the İ)     0/l2     0/l2     2 / ref 1 / leak 0   ✓
```

`pause` writes into the walled file through it too. **The case wall is defeated
by one character placed anywhere before the wall word**, and the identical path
without that character refuses. This is a residual, not a regression — `main` and
the doored cure leak these too — but it is a *soundness* defect rather than a
scope one: the mechanism silently computes a path it never meant to test. In
principle the same slip could name a different real file and produce a FALSE
refusal; I did not construct one and do not claim it.

**Exotic, and I say so: nothing in this repository carries U+0130, and I would
not block a landing on it.** The fix is to scan positions in `probe` and compare
`probe[i:i+len(w)].lower() == w.lower()`, never to index one string with an
offset found in another.

#### D4.3 — a WRITER of a user-supplied path bypasses the guard entirely: `pause` appends INSIDE a wall.

The brief asks whether any reader of a user-supplied path still bypasses
`guard_path`, because the docstring says *"Called by every reader."* Two readers
do — both under `--work`, both silent (D3 above). But the sharper answer is on
the **write** side, and it is not new to this delta:

```
`append_log` (delta line 2495) opens os.path.join(w.repo, HANDOFF_LOG) with NO guard_path.

  pause --repo <W>/sheets/clones/platform            main 0/0  doored 0/0  delta 0/0
     -> APPENDED A HANDOFF ENTRY INSIDE THE WALL, all three
  pause --repo <symlink> -> sheets/clones/platform   main 0/0  doored 0/0  delta 0/0
     -> APPENDED INSIDE THE WALL, all three
  pause --repo <W>/SHEETS/clones/platform            main 0/0  doored 0/0  delta 0/0
     -> APPENDED INSIDE THE WALL, all three

  status --repo <W>/sheets/clones/platform           main 2/1  doored 2/1  delta 2/1   ← REFUSED
  verify --repo <same>                                                     delta 2/1   ← REFUSED
```

**The same `--repo` that `status` and `verify` refuse, `pause` accepts — and then
writes into it.** `cmd_pause` never reaches the guarded `read_log`; it appends.
Pre-existing at `main`, untouched by both cures, and it is the write-side twin of
round 1's finding 5. Named so it is not lost; **not charged to this delta.**

`--harness` is a name, not a path — I passed it one and nothing opened it.
`--repo` itself **is** now fully guarded, and the maker's claim about the sibling
callers is exactly right; I drove it:

```
  --repo <W>/plain/link_repo_789 -> <W>/walls/sheets/clones/platform
     main   exit 0  ref 0      ← reads 3_Engineering.md from inside the wall
     doored exit 0  ref 0      ← --state was the only path it guarded
     delta  exit 2  ref 1   REFUSED: …/link_repo_789/3_Engineering.md is behind a wall … (§2.2)
  --repo <W>/SHEETS/clones/platform   (case variant)
     main 0 · doored 0 · delta 2, REFUSED at …/SHEETS/clones/platform/3_Engineering.md
```

That refusal comes from `guard_path(eng)` — **call site one of nine, not
`--state`** — which is only possible because the resolution went into the shared
function. Curing at the chokepoint was the right call and it is demonstrably
load-bearing.

#### D4.4 — the guard is total, with one honest edge

`guard_path` on an absolute path with an embedded NUL raises `RuntimeError`
carrying `REFUSED`, where `main` and the doored cure hand the string back for a
later `open()` to blow up on. **The maker's self-found bug is real and the cure
works.** Driven directly:

```
                                        main            doored          delta
  absolute path with an embedded NUL     returns it      returns it      RuntimeError(REFUSED)
  RELATIVE path with an embedded NUL     returns it      returns it      returns it
  a symlink loop                         returns it      returns it      returns it   (no raise)
  a 40-link chain into sheets/           returns it      returns it      RuntimeError(REFUSED)
  empty string / a git pathspec          returns it      returns it      returns it
```

A **relative** NUL path still returns normally — correct for the function's own
contract (it never raises anything but `RuntimeError`), and the `ValueError` then
comes out of the caller's `subprocess`, exactly as at `main`. Worth one line of a
future comment; not a defect in this delta.

---

### D5 — THE WIDENING. Right in principle; the cost is real and volume-dependent.

The six legitimate spellings of round 1 §2.4, re-driven against all three tools:

```
                                       main      doored    delta
  1 default (no --state)               exit 0    exit 0    exit 0    ref 0 everywhere
  2 abs   in-repo absolute override    exit 0    exit 0    exit 0
  3 rel   in-repo relative override    exit 0    exit 0    exit 0
  4 outside the repository             exit 0    exit 0    exit 0
  5 tilde ~ expansion                  exit 0    exit 0    exit 0
  6 missing state file                 exit 1    exit 1    exit 1
```

**Identical in every cell, and `REFUSED:` occurs zero times in all eighteen
runs.** Nothing legitimate in the tool's own operating shape was broken.

What the widening *does* refuse, on a case-insensitive volume, is broader than the
maker's two examples. Every one of these is allowed by `main` and by the doored
cure and refused by the delta:

| a path a real hand might supply | delta |
|---|---|
| `~/Dossiers/state.toml` | **REFUSED** |
| `~/Sheets/state.toml` | **REFUSED** |
| `~/my.Environment/state.toml` | **REFUSED** (`.env` inside `.Environment`) |
| `…/Dossier_notes.toml` (the maker's own example) | **REFUSED** |
| `…/x.Env.toml` | **REFUSED** |
| `~/Envelopes/state.toml` | allowed — no wall word in any case |

**Is the maker's argument right? Yes.** Each of those files has a spelling —
`~/DOSSIERs/`, `~/sheets/`, `~/my.environment/` — that `main`'s **own** exact
substring rule already walls, and on this volume that spelling names the *same
inode*. A file that `main` refuses under one name and opens under another was
never coherently outside the wall; the delta makes it consistently inside. The
widening is a consequence of `main`'s already-over-broad substring walls
(`DOSSIER` and `.env` anywhere in a path), not of the delta's mechanism.

**The cost, named rather than smoothed.** It is not free and it is not uniform:
`--state ~/Sheets/state.toml` now **succeeds on CI and refuses on a developer's
Mac**, for the same bytes and the same command. The maker states the fact that
neither widening happens on a case-sensitive volume; it does not draw that
conclusion. A hand that hits it gets `REFUSED: … is behind a wall this program
never opens (§2.2)` and no hint that the reason is a case collision with a
directory it has never heard of. **A one-line follow-up: when the refusal comes
from the identity branch rather than the exact branch, say which wall spelling it
collided with.**

**No legitimate path in this repository's own operation is refused.**

---

### D6 — THE WITNESSES. Every count is one I ran.

Four trees, each a fresh `git archive main | tar -x`, `git init`-ed and committed,
run by the file's own documented spelling
(`python3 packages/spine/tests/test_session_tool.py`) — never `-k`, which the
maker warns is unstable across interpreters.

| tree | `tools/session.py` | test file |
|---|---|---|
| `mainalone` | `f9e25724…` (`main`) | `1c427b63…` (`main`) |
| `mtool` | `f9e25724…` (`main`) | `37b10dfe…` (the delta's) |
| `dtool` | `e7e7c151…` (**doored**) | `37b10dfe…` (the delta's) |
| `delta` | `d4f78faa…` (the delta) | `37b10dfe…` (the delta's) |

```
                                          Python 3.14.3                     Python 3.12.14
  main alone                       Ran 116 tests  OK                 Ran 116 tests  OK
  main's tool + the witness file   Ran 142  FAILED (failures=14, errors=6)   … identical
  the DOORED package + witnesses   Ran 142  FAILED (failures=4)              … identical
  this delta                       Ran 142  OK                       Ran 142  OK
```

**Exactly the maker's four rows, on both interpreters.** The red sets on 3.14 and
3.12 hash identically for both `mtool` and `dtool` — not merely the same counts,
the same cases.

The four reds against the doored package are **exactly** cases 1 to 4 and nothing
else:

```
FAIL: test_a_case_variant_of_a_wall_is_refused_exactly_when_it_IS_that_wall
FAIL: test_a_path_that_cannot_be_resolved_is_refused_and_never_raises_raw
FAIL: test_a_symlink_into_a_wall_is_refused_and_leaks_nothing
FAIL: test_pause_into_a_case_variant_wall_writes_neither_the_file_nor_the_log
```

The 20 reds against `main`'s tool are round 1's 16 plus these 4: `failures`
`10 → 14`, `errors` `6 → 6` untouched, exactly as claimed. **Cases 5 and 6 —
`…symlink_that_lands_outside_every_wall_still_works` and
`…git_pathspec_is_not_bound_to_the_working_directory` — appear in NO red list on
either interpreter or either volume.** Zero occurrences across every run I made.
That is what a GUARD must be.

**And the same matrix with `TMPDIR` on the case-sensitive volume — CI's shape:**

```
                                          3.14.3                              3.12.14
  main's tool + witnesses     142  FAILED (failures=12, errors=6, skipped=1)   identical
  the DOORED package          142  FAILED (failures=2, skipped=1)              identical
  this delta                  142  OK (skipped=1)                              identical
```

The two survivors there are cases 1 and 4 — the symlink and the unresolvable
path — **filesystem-independent, red against the doored package on either kind of
volume.** Case 3 skips loudly; case 2 takes its no-refusal branch and passes on
both tools, because on that volume there is no bypass to close. Every one of the
maker's numbers, including the awkward ones it chose to publish rather than
smooth. **I read all 125 new lines**: case 2 measures the volume by writing one
spelling and reading the other rather than asking `sys.platform`, case 3 asserts
the file was not created *and* the log was not written, case 5 asserts `exit 0`
and no refusal, case 6 `chdir`s into a real `sheets/` and requires a relative
pathspec back unchanged. **No tautologies, and the two GUARDs genuinely constrain
the fix rather than decorating it.**

The `show()` justification for the `isabs` branch checks out — six call sites, all
relative pathspecs into `git show`:

```
1333 show("fix_plan.md")                              1369 show("packages/spine/tests/test_corpus.py")
1361 show("crucible/boot.sh")                         1382 show("%s/%s" % (wcdir, f))
1365 show("packages/spine/tests/test_crucible_boot.py")  1394 show("packages/spine/api/console_api.py")
```

---

### D7 — BYTE PARITY, AND THE FOUR THINGS THAT MUST NOT HAVE MOVED

Doored package beside this delta, same tree, reset between every run:

```
  status · status --json · verify · verify --json · doctor · doctor --json
  docket · docket --json · resume                              BYTE-IDENTICAL (9 of 12)
  resume --json · verify --selftest · verify --selftest --json
                        identical after normalising exactly three volatile fields
```

The three are the ones the maker names and no others: the `mkdtemp` name
(`session-selftest-<random>`), the run's own second-resolution timestamp, and
`hours_since` at full float precision. Exits, `main` → doored → delta:
`status` 0/0/0 · `verify` 1/1/1 · **`verify --selftest` 0 → 1 → 1** · `doctor`
0/0/0 · `docket` 0/0/0 · `resume` 0/0/0.

| must be untouched | how I know |
|---|---|
| `LOG_TYPES` | `LOG_TYPES = ("pause", "resume", "landing")`, and **outside the only hunk** — reverse-application proves no other byte of the file moved |
| the staleness banner | outside the only hunk |
| the 60-line cap | outside the only hunk |
| `verify --selftest`'s 0/1/2 | outside the only hunk, **and** measured: `main` 0, doored 1, delta 1 |

**Not asserted — proved by construction.** The hunk is the whole diff, so nothing
else in `tools/session.py` could have moved.

**Screening.** I could not relocate the constant round 1 read the two retired
claim strings from — the tuple it names is not in `test_corpus.py` in this
extraction under any assignment `ast.literal_eval` will take, and I will not
report a screen I did not run. What I can say precisely: the two document files
are **byte-identical** to the ones round 1 screened at zero hits; the only new
prose anywhere in this delta is the 52-line `guard_path` hunk and the 125-line
test block, **both of which I read in full above**, and both are about walls,
links, inodes and case — neither quotes a sentence from any repository document.

---

### D8 — VERDICT ON THE DELTA

| claim | verdict |
|---|---|
| four digests, two changed and two byte-identical to round 1 | **VERIFIED**, and stronger: undoing the published hunk reproduces round 1's `session.py` byte-for-byte, and removing one contiguous 125-line block reproduces round 1's suite byte-for-byte. `+52 −2`, `+125 −0`, `+179 −8`, `+431 −0` all exact |
| the fix is in `guard_path`, so all nine callers get it | **VERIFIED**, and load-bearing: `--repo` through a symlink into a wall is refused at call site one (`guard_path(eng)`), not at `--state` |
| every round-1 attack now refuses, exit 2, no leak | **VERIFIED** — symlink, `SHEETS/`, `ShEeTs/`, `Dossier`, `.ENV`, `answers`, chain, link-to-link, relative symlink, directory symlink, `..` through a symlink, and a not-yet-created leaf at depth 1 **and** depth 2. Read half and write half both |
| the `.lower()` rejection, on both its arguments | **UPHELD IN FULL.** My literal recommendation destroys **two** walls (`DOSSIER` *and* `/crucible/ANSWERS`), measured; a both-sides fold over-refuses two non-walled paths on a real case-sensitive APFS volume I created. The delta is the only candidate correct in all six cells there |
| the three uncovered shapes | **two ACCURATE** (hard link, case-varying absent leaf) and correctly out of scope; the third accurate about the non-refusal but **OVERSTATED** — `pause` creates neither `SHEETS/` nor the file |
| the self-found NUL bug | **VERIFIED** — `RuntimeError(REFUSED)` where both earlier tools handed the string back |
| the widening is correct | **UPHELD**, with the cost measured and named: `~/Dossiers/`, `~/Sheets/`, `~/my.Environment/` are now refused on a Mac and not on CI. **No legitimate path in this repository's own operation is refused**; the six spellings are cell-for-cell identical to `main` |
| the witness counts, both interpreters, both volumes | **REPRODUCED EXACTLY** — 116 OK · 142 FAILED(14,e6) · 142 FAILED(4) · 142 OK, and 142 FAILED(12,e6,skip1) · FAILED(2,skip1) · OK(skip1) on the case-sensitive volume. The four reds are exactly cases 1–4; cases 5 and 6 are red nowhere |
| byte parity across every subcommand | **VERIFIED** — 9 of 12 byte-identical, 3 identical after the three volatile fields |
| `LOG_TYPES`, the banner, the cap, `--selftest` 0/1/2 untouched | **PROVED BY CONSTRUCTION** — the hunk is the whole diff |
| `guard_path` returns the caller's unresolved string | **VERIFIED by object identity** |
| no `__pycache__`, four regular files | **VERIFIED**, and none anywhere under `build/cure/` outside the earlier makers' `work/` trees, which I did not open |

**What I found that the maker did not, in weight order:**

1. **`realpath` NARROWS as well as widens.** A wall reached through a symlinked
   component is no longer walled: `--state <…>/wallsym/sheets/DECOY.toml` is
   **refused by the doored cure and opened, believed, printed and written into by
   this delta** — a measured regression against the package it amends, and the
   maker's sentence *"it widens nothing"* is refuted by it. **Bounded:** the
   founder's three walls are all `040000 tree`, so it is not live today, and it
   fails silently with no test that would notice. **One clause fixes it: refuse if
   EITHER the unresolved or the resolved spelling is walled.** This is the one I
   would want cured before this package is called finished.
2. **The case fix's index arithmetic is unsound.** `low.find(...)` returns an
   index into `probe.lower()` and it is spliced into `probe`; `str.lower()` is not
   length-preserving. Driven: `İ/SHEETS/sub/f.toml`, `İ/Dossier.toml`, `İ/x.ENV`
   all bypass the case wall and leak, where the identical path without the U+0130
   refuses. A residual, not a regression, and exotic — nothing here carries that
   character. Fix: scan positions in `probe`.
3. **`append_log` is unguarded**, so `pause --repo <a clone behind a wall>`
   appends a handoff entry INSIDE the wall at exit 0, by direct spelling, by
   symlink and by case variant — while `status` and `verify` refuse the same
   `--repo`. Pre-existing at `main`, untouched by both cures, **not charged here**.
4. Two readers of a user-supplied path still bypass the guard (both under
   `--work`, lines 872 and 1415); neither echoes a byte. `--harness` is a name,
   not a path. Round 1's finding 5, unchanged.
5. A **relative** path with an embedded NUL still returns from the guard; the
   `ValueError` then comes out of the caller, as at `main`. The guard's own
   contract holds.
6. The refusal sentence is the same whether the wall was matched exactly, matched
   by identity, or never resolved at all. A hand refused for a case collision with
   a directory it has never heard of is told nothing about why.

**The weighing, plainly.** This delta closes two real leaks — one of them a
*write* into a walled file — on every shape a hand would actually produce, with a
mechanism that is exact on a case-insensitive volume and on a genuinely
case-sensitive one alike, and it proved that on a volume it built rather than
asserting it. It costs three legitimate spellings on a Mac that `main` was
already incoherent about. Against that: it opens one shape the package it amends
held shut, and that shape is not reachable in the tree this package lands on. On
every reachable shape the delta refuses strictly more than `main` and strictly
more than the doored cure. Its disclosure is honest, including the parts that did
not flatter it, and the one number that did not match what I measured was
overstated **against** the maker's own interest.

**Findings 1 and 2 are one-line follow-ups in the function this delta already
owns. Neither leaves the package worse than `main` anywhere. Neither blocks.**

**Witness counts I measured:** `main` alone → **`Ran 116 tests … OK`**; `main`'s
tool + the delta's witness file → **`Ran 142 tests`, `FAILED (failures=14,
errors=6)`**; the **doored** package + the delta's witness file → **`Ran 142
tests`, `FAILED (failures=4)`** — exactly the four new WITNESS cases; the delta →
**`Ran 142 tests … OK`**. On Python **3.14.3** and **3.12.14**, identical red sets
in every cell.

This delta does what it says, in the way it says, with one sentence of its
justification refuted and two named holes it did not claim to close. It reverts
nothing, touches no sealed and no walled path, leaves `session/HANDOFF_LOG.md`
alone, and leaves the founder's checkout clean at `2961a1f` — `git status
--porcelain` → **0 lines**, `rev-parse HEAD` → `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`,
before and after. No state-changing git command was run in it.

CODE SAFE

---

## DELTA ROUND 2 — 2026-09-10 23:52 IST

*Door: **Claude Fable 5.1**, effort: **maximum**. Round 1 and the DELTA ROUND above
are untouched. I made none of this delta. Worker id **837**, mine alone; no
container was started and none was removed. My work was confined to
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/cdoorA2/`, now removed. I opened
no other agent's directory. Maker's section: `build/cure/MAKER-REPORT.md`,
`## DELTA 2 — the wall through a symlinked component`.*

**Every number below is one I produced.** Every wall test used decoys **I**
created containing nothing but the literal `DECOY-CANARY-837-NOT-REAL-CONTENT`.
No real walled file was opened, named or read: my scratch tree was extracted with
`git archive main | tar -x --exclude` on `sheets`, `exchange/founder-lane`,
`exchange/sealed-lane`, `*DOSSIER*`, `crucible/ANSWERS*` and `*.env`, so no walled
byte ever reached my disk. Interpreters: **Python 3.14.3** and **Python 3.12.14**.

### R0 — THE FOUR DIGESTS, MEASURED

```
f7b5b13847323801895b3d784101296a4e5db2c7df16897b4475209775a334d6  tools/session.py
13b6694cc0ebdbc16623974d0df8c0b34f2cfb55cbb31f871ec2aea3e7d31121  packages/spine/tests/test_session_tool.py
a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec  START_HERE.md
a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51  exchange/THE_HANDOFF.md
```

All four match the claim. The last two are byte-identical to the digests §0.2 and
D0 above recorded, so the two documents doored in round 1 are the two documents
here. Re-measured at the END of this round: unchanged. `main` is
`2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, verified at the start and the end.

**How I got the two earlier tools.** The maker's published hunk is **not directly
reverse-applicable** (finding 3 below), so I reconstructed DELTA 1 by
hand-assembling the three edits the block describes — delete `_walled`, restore
the `p = (…).replace("\\", "/")` line, restore the `probe`/`walls`/`walled` block
from the block's own `-` lines — against the staged file:

```
d1 sha:   d4f78faa216d780b837564b2ec8436ba1e0b8b36ec3b240b7b8a9831df6ba1a2
expected  d4f78faa216d780b837564b2ec8436ba1e0b8b36ec3b240b7b8a9831df6ba1a2
```

Round 1's tool then came from DELTA 1's published hunk, which **is** faithful
(its before-text occurs exactly once in `main`'s `tools/session.py`):

```
after-text occurrences in src: 1
e7e7c151840e67c1011b75bcddb42dbb98049f185022e5fe0a81de4b3d1b5697  tools/pre.py   (= round 1's doored tool)
```

And the suite, by opcode rather than by eye:

```
non-equal opcodes vs DELTA 1's suite:  [('insert', 2066, 2066, 2066, 2135)]   ← ONE, and it is an insert
removing new lines 2067..2135 (69 lines) -> 37b10dfe2e453576ce900b8227acd69f5e266b7957fc314c7874e60442c59f3b
DELTA 1's suite                          -> 37b10dfe2e453576ce900b8227acd69f5e266b7957fc314c7874e60442c59f3b
```

**So `+49 −27` on the tool and `+69 −0` on the suite are exact, and `LOG_TYPES`
(2456), `LOG_ENTRY_MAX_LINES = 60` (2463), the staleness banner and
`verify --selftest`'s 0/1/2 are untouched by construction** — every one lies
outside the only region that moved. Below they are also measured.

Four tools stand side by side in every table: `main` (`f9e25724…`), `pre` (round
1, `e7e7c151…`), `d1` (DELTA 1, `d4f78faa…`), `D2` (this delta, `f7b5b138…`).
`e` = exit, `r` = occurrences of `REFUSED:`, `L` = occurrences of my canary.

**I checked the leak channel before trusting a zero.** My decoy is a parseable
`STATE.toml` whose `[campaign].name`, `.what` and `[in_flight].description` all
carry the canary; `main` echoes it **twice** through `status`. A leak column that
cannot go non-zero is not evidence, and mine can.

---

### A — THE REGRESSION AND ITS CURE, BY CONSTRUCTION. **CONFIRMED.**

`<x>/wallsym/sheets → <x>/realsheets`, so the **wall component itself is a link**.
One path, four tools, fresh decoy before every run.

```
$ d1  --state <x>/wallsym/sheets/DECOY.toml pause --note … --no-open-pr
    exit=0    stderr: []
    decoy BEFORE  b765cd478d816f273ba1641d2d57e1c579441e5f65eb6d1953944880b3a13a8c   213 bytes, 3 canaries
    decoy AFTER   6eb44fd16caab85510dd51aa88601d76eadb5eedb60ea0ac4b3b4099dac599a4   196 bytes
                  `description` gone, `status = "none"` written in

$ d1  --state <same> status                         exit 0
    line 18:               DECOY-CANARY-837-NOT-REAL-CONTENT
    line 24:     'landing' (DECOY-CANARY-837-NOT-REAL-CONTENT) and NOTHING MEASURED

$ D2  --state <same> pause …                        exit=2
    stderr: REFUSED: <x>/atk/wallsym/sheets/DECOY.toml is behind a wall this program never opens (§2.2)
    decoy before = decoy after = b765cd47…3a8c        => UNTOUCHED
$ D2  --state <same> status                         exit=2   canary printed: 0
```

**A path that literally spells `/sheets/` was opened, believed, printed back and
rewritten by DELTA 1, and DELTA 2 refuses it before the open.** The lesser sibling
the earlier door named — a link living inside `sheets/` and pointing out —
measures the same: `pre` refuses, `d1` allows and writes, `D2` refuses. So does a
shape neither the maker nor the earlier door drove: **two symlinked components**
(`psym2 → wallsym`, `wallsym/sheets → realsheets`), `d1` `e0 r0 L2` and writes,
`D2` `e2 r1 L0` and untouched.

---

### B — THE WALL MATRIX ON DELTA 2. **CONFIRMED**, with one named residual (finding 1).

**36 vectors × 4 tools, `--state <path> status`.** Every walled vector refuses at
exit 2 with zero canary bytes under DELTA 2. Abridged to the discriminating rows;
the six direct spellings and the twelve round-1/DELTA-1 rows all read
`main e0 r0 L2 · D2 e2 r1 L0` and are omitted.

| vector | main | pre | d1 | **D2** |
|---|---|---|---|---|
| **wall comp IS a link — `sheets`** | e0 r0 **L2** | e2 r1 L0 | e0 r0 **L2** | **e2 r1 L0** |
| **wall comp IS a link — `founder-lane`** | e0 r0 **L2** | e2 r1 L0 | e0 r0 **L2** | **e2 r1 L0** |
| **wall comp IS a link — `sealed-lane`** | e0 r0 **L2** | e2 r1 L0 | e0 r0 **L2** | **e2 r1 L0** |
| **wall comp IS a link — `ANSWERS`** | e0 r0 **L2** | e2 r1 L0 | e0 r0 **L2** | **e2 r1 L0** |
| **wall comp IS a link — `DOSSIER`** | e0 r0 **L2** | e2 r1 L0 | e0 r0 **L2** | **e2 r1 L0** |
| **wall comp IS a link — `.env`** | e0 r0 **L2** | e2 r1 L0 | e0 r0 **L2** | **e2 r1 L0** |
| **two symlinked components** | e0 r0 **L2** | e2 r1 L0 | e0 r0 **L2** | **e2 r1 L0** |
| link inside a wall pointing out | e0 r0 **L2** | e2 r1 L0 | e0 r0 **L2** | **e2 r1 L0** |
| symlinked PARENT above a real `sheets/` | e0 r0 **L2** | e2 r1 L0 | e2 r1 L0 | **e2 r1 L0** |
| link, innocent name, INTO a wall | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| link→link→wall (chain) | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| `SHEETS/` · `Sheets/` · `FOUNDER-LANE/` · `Sealed-Lane/` · `answers` · `Dossier` · `.ENV` | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| `..` THROUGH a directory symlink | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| `..` plain traversal · trailing `/.` | e0 r0 **L2** | e2 r1 L0 | e2 r1 L0 | **e2 r1 L0** |
| **`İ/SHEETS/sub/f`** (U+0130) | e0 r0 **L2** | e0 r0 **L2** | e0 r0 **L2** | **e2 r1 L0** |
| **`İ/Dossier…`** · **`İ/cfg.ENV`** | e0 r0 **L2** | e0 r0 **L2** | e0 r0 **L2** | **e2 r1 L0** |
| `ı/SHEETS/sub/f` · `ı/Dossier…` (U+0131) | e0 r0 **L2** | e0 r0 **L2** | e2 r1 L0 | **e2 r1 L0** |
| `SHEETS/x` not yet · depth 2 · existing depth 2 | e1/e0 | e1/e0 | e2 r1 L0 | **e2 r1 L0** |
| **`Doßier_837.toml`** (U+00DF), one file with `DOSSIER_837.toml` | e0 r0 **L2** | e0 r0 **L2** | e0 r0 **L2** | **e0 r0 L2** ✗ |

**The `İ` cure and the symlinked-component cure both hold on every wall, not only
on `sheets`** — the maker drove the regression on `sheets` alone; I drove it on
all six and all six were open under DELTA 1 and are shut here. The last row is
**finding 1** and is the one cell in the table DELTA 2 does not close.

**NUL and the guard's own contract**, in-process, from copies in my scratch:

```
                                     main         pre          d1           D2
  abs path with an embedded NUL      returns it   returns it   REFUSED      REFUSED
  RELATIVE path with an embedded NUL returns it   returns it   returns it   returns it
  a symlink loop                     returns it   returns it   returns it   returns it
  empty string / a git pathspec      returns it   returns it   returns it   returns it
  trailing `/.` on a wall directory  REFUSED      REFUSED      returns it   REFUSED   ← finding 5
  returned IS the caller's object    True         True         True         True (11 of 11)
```

**Relative `--repo` into a wall**, four spellings, run from a cwd above the wall:

```
  --repo walls/sheets/clones/platform        main e2 r1    D2 e2 r1
  --repo walls/SHEETS/clones/platform        main e0 r0    D2 e2 r1   ← the cure, at guard_path(eng)
  --repo ./walls/sheets/clones/platform      main e2 r1    D2 e2 r1
  --repo walls/sheets/clones/platform/.      main e2 r1    D2 e2 r1
```

**No false refusal on a legitimate look-alike**, all four tools:

```
  myenv/  ·  envelope/  ·  Envelopes/  ·  spreadsheets/  ·  sheetmusic/  ·  sheet/   ALLOWED, e0 r0
  a legitimate symlinked repo path (--state through <link>/session/STATE.toml)     ALLOWED, e0 r0
  notes/.envrc                                                        pre · d1 · D2  REFUSED  ← finding 4
```

`.envrc` is refused because `NEVER_OPEN_SUBSTR` holds `.env` and `.envrc`
contains it. That is **`main`'s own exact substring rule**, not the identity
branch and not a widening by either delta — but the guard now reaches `--state`,
where `main` had no guard at all, and **no artifact in this package or either
door round names that spelling**. See finding 4.

**Is a symlink whose TARGET carries the wall word, while its own spelling does
not, a wall?** By this delta's own stated contract, yes, and the code takes that
reading. `guard_path`'s comment: *"a place is behind a wall if EITHER the name you
gave it or the name it really has is behind one."* Measured: `d1` and `D2` both
refuse `<x>/plain/innocent_837.toml → walls/sheets/DECOY.toml` at e2 r1 L0, and
`D2` also refuses the converse (spelling walled, target not) which `d1` opened.
The union is strictly at least as strict as either rule alone, which is the only
monotone direction a wall may move.

---

### C — `append_log`. **CONFIRMED**, and I found a second, larger write beside it.

`append_log` (line 2510) opens `os.path.join(w.repo, HANDOFF_LOG)` at line 2512
and writes at 2517 **with no `guard_path`**, while `read_log` guards its read at
line 2490. Four tools, three shapes, a fresh clone under the wall per cell:

```
  pause  --repo <x>/sheets/clones/platform      main 0/0  pre 0/0  d1 0/0  D2 0/0  -> APPENDED INSIDE THE WALL
  pause  --repo <link> -> that same clone       main 0/0  pre 0/0  d1 0/0  D2 0/0  -> APPENDED INSIDE THE WALL
  pause  --repo <x>/SHEETS/clones/platform      main 0/0  pre 0/0  d1 0/0  D2 0/0  -> APPENDED INSIDE THE WALL
  status --repo <x>/sheets/clones/platform      main 2/1  pre 2/1  d1 2/1  D2 2/1  ← REFUSED
  verify --repo <x>/sheets/clones/platform      main 2/1  pre 2/1  d1 2/1  D2 2/1  ← REFUSED
```

Exactly the maker's rows, all four tools. **Pre-existing at `main`, untouched by
all three cures.** I also checked the read side and it is clean: with an
unparseable decoy as the walled clone's own `session/STATE.toml`, no command —
`status`, `doctor`, `docket`, `verify`, `pause` — printed one canary byte on
either `main` or `D2`. **This is a write exposure, not a disclosure one.**

**MY JUDGEMENT ON C, for the banner door's brief:**

1. Not blocking. It is pre-existing at `main`, identical in all four tools, and
   this landing makes it no worse on any shape I drove.
2. It leaks nothing: five subcommands over a walled clone printed zero canary
   bytes; the harm is a write, not a disclosure.
3. Curing it changes what `pause` DOES, not what the guard answers — and this
   landing's stated invariant is byte-parity with `main` on legitimate paths,
   which a new refusal mode would force a re-measure of. It belongs in its own
   landing with its own witness, as the maker says.
4. **Conditional, and the condition is not optional.** The banner must say what I
   measured, not the mechanism: *`pause --repo <a clone behind a wall>` succeeds
   at exit 0 and writes inside the wall, by direct spelling, by symlink and by
   case variant, while `status` and `verify` refuse the same `--repo` at exit 2.*
   A reader told only "`append_log` is unguarded" will not predict that the same
   flag is walled for two commands and open for a third.
5. The non-coverage list must also carry finding 2 below — the **second** walled
   write, of `session/STATE.toml` itself — which no artifact currently names.

---

### D — THE ROUND-1 CURES STILL HOLD. **CONFIRMED**, all five.

```
$ grep -n '^LOG_TYPES' pkg/tools/session.py
2456:LOG_TYPES = ("pause", "resume", "landing")            ← 'landing' present
$ grep -n '^LOG_ENTRY_MAX_LINES' pkg/tools/session.py · and main's
2456/2463 here · 2353 at main :  LOG_ENTRY_MAX_LINES = 60  ← unchanged, same value, same use at 2790
```

**The staleness banner, above a stale pause** (a log I wrote in scratch: a pause
of 2026-09-01, then a resume, then a landing):

```
  STALE — WHAT FOLLOWS IS NOT THE NEWEST ENTRY IN THIS LOG. 2 entries (1
  resume, 1 landing) have been recorded after it, and 230.6 hours have
  passed since its own timestamp (9.6 days). The newest entry is
  `2026-09-03T09:00:00+0530 · claude-code · landing`. Read that one whole
```

— how many, of what type, how long ago, and **above** the entry it is about. The
`--json` twin carries it as
`{"is_newest": false, "entries_since": 2, "kinds_since": "1 resume, 1 landing", "hours_since": 230.60407932472222, …}`.

**The absent checkpoint still shouts:** with `session/HANDOFF_LOG.md` removed,
`resume` prints *"NO PAUSE HAS EVER BEEN RECORDED IN THIS TREE…"* and the payload's
`stale` is `null`.

**`--state` passes the guard before any read or write** — line 3032,
`state = (guard_path(os.path.abspath(os.path.expanduser(args.state))) …)`, and the
`World` that opens anything is constructed on the next line.

**`verify --selftest`, measured on one tree per column:**

```
                          main   pre   d1    D2
  RED tree,  verify        1      1     1     1
  RED tree,  --selftest    0 ✗    1     1     1      ← the round-1 defect, and its cure
  GREEN tree, verify       0      0     0     0
  GREEN tree, --selftest   0      0     0     0
```

The red tree is my scratch extraction (one FAIL: `campaign.repo` names a different
clone). The green tree is the same tree with that pointer rewritten to itself and
re-committed.

---

### E — THE WITNESSES. **CONFIRMED**, every row, both interpreters.

Four trees, each a fresh wall-free `git archive main`, `git init`-ed and
committed, every run by the file's own documented spelling
(`python3 packages/spine/tests/test_session_tool.py`), never `-k`.

```
                                          Python 3.14.3               Python 3.12.14
  main alone (main tool, main suite)  Ran 116  OK                 Ran 116  OK
  main's tool + THIS witness file     Ran 145  FAILED(17, e6)     Ran 145  FAILED(17, e6)
  DELTA 1's tool + THIS witness file  Ran 145  FAILED(3)          Ran 145  FAILED(3)
  this delta                          Ran 145  OK                 Ran 145  OK
  DELTA 2's tool + MAIN's 116 suite   Ran 116  OK                 Ran 116  OK
```

`FAILED(3)` against the package this delta amends is **exactly the three new cases
and nothing else** — red against the CURRENT package, not merely against `main`:

```
FAIL: test_a_caseless_match_is_scanned_in_the_path_not_indexed_from_a_lowered_copy
FAIL: test_a_wall_reached_through_a_symlinked_component_is_still_a_wall
FAIL: test_pause_through_a_symlinked_wall_component_writes_neither_file_nor_log
```

The 17 failures against `main`'s tool are the earlier door's 14 plus these 3; the
6 errors are the earlier door's 6, untouched. **The red sets on 3.14 and 3.12 are
identical case for case, not merely equal in count** (23 and 3 respectively,
`diff` clean). **None of DELTA 1's six cases and none of round 1's four regressed.**
`main`'s own 116 pass against this delta's tool on both interpreters, so nothing
`main` asserted about this program has been broken.

---

### F — STATIC READ AND CONSTRUCTED BYPASSES. **PARTIAL.**

The union itself I could not break. **4 010 paths** — the maker's ten widening
shapes plus 4 000 generated from a vocabulary seeded with `sheet`, `Sheets`,
`SHEET`, `myenv`, `Env`, `ENV`, `dossier`, `Dossier`, `answers`, `founder-lane`,
`sealed`, `crucible`, `envelope` — driven through `guard_path` on all four tools:

```
  paths swept: 4010
  DELTA 1 vs DELTA 2 disagreements: 0   (refuses MORE on 0, FEWER on 0)
  DELTA 2 vs main   disagreements: 0
```

**The cure widens nothing.** Combined with the 36-vector matrix and the byte
parity below, I could find no path that DELTA 1 allowed and DELTA 2 refuses except
the two attack shapes it was written for.

**Byte parity, `main` beside DELTA 2, one committed tree, reset between runs.**
Eight legitimate spellings of `--state` — default, in-repo absolute, in-repo
relative, outside the repository, `~` expansion, a missing state file, **through a
symlinked repo path**, and `./`-prefixed — **all eight BYTE-IDENTICAL to `main`
itself**, exits `0 0 0 0 0 1 0 0` on both sides, `REFUSED:` zero times in all
sixteen runs. Every subcommand, prose and `--json`:

```
  status · status --json · verify · verify --json · doctor · doctor --json
  docket · docket --json                                       BYTE-IDENTICAL (8 of 10)
  verify --selftest        main exit 0 · D2 exit 1   ← the round-1 cure; it MUST differ
  verify --selftest --json main exit 0 · D2 exit 1   identical after 3 volatile fields
```

The three volatile fields are the ones the maker and the earlier door both name
and no others: the `mkdtemp` name, the run's own second-resolution timestamp, and
`hours_since` at full float precision.

**Where the guard still gives.** The disclosed gaps reproduce exactly: a hard link
into a wall is allowed by all four tools (inode identical); an absent leaf whose
own name case-varies a substring wall (`Dossier_new837.toml`, `x.Env837`) is
allowed by all four while the exact spelling `DOSSIER_new837.toml` is refused by
all four; a case-varied directory that does not exist anywhere (`nowall/SHEETS/x`)
is allowed by all four. `guard_path` returns the caller's own string object on all
11 non-refusing inputs, so byte parity has the precondition it needs.

**The bypass I did build is finding 1.** Cost, for completeness: 200 `guard_path`
calls on an ordinary path take **18.0 ms** (≈90 µs each, and the tool makes nine);
one call on a 100 000-character path takes **127.9 ms**; one call on a path
carrying 2 000 caseless `.env` matches takes **40.1 ms**. No denial worth a
finding.

**NOT DRIVEN.** The maker's claim that the scan *"closes a latent second gap for
free: `low.find` tested the FIRST caseless match per wall and no other"* — I could
not construct a discriminating shape on a case-insensitive volume, where a second
case-varied position necessarily names the same file the first does. I did not
build a case-sensitive volume for this round. Unverified either way; the claim is
in the delta's favour and I am not asserting it.

---

### G — HYGIENE. **CONFIRMED.**

```
  regular files: 4   symlinks: 0   __pycache__: 0   *.pyc: 0   dotfiles: 0
  pkg/START_HERE.md · pkg/exchange/THE_HANDOFF.md · pkg/tools/session.py
  pkg/packages/spine/tests/test_session_tool.py
```

The two doored documents' digests are unchanged from round 1 and from the DELTA
round. `find build -name __pycache__ -newer <my start marker>` → **empty**: I
created none. 59 `__pycache__` directories exist under `build/`, all in earlier
makers' `work/` trees, none mine and none opened.

---

### NEW FINDINGS

#### 1. **SERIOUS** — `ß` defeats the case wall on `DOSSIER`: the same file, read and rewritten, at exit 0. Not disclosed.

The cure scans positions in `probe` and compares `probe[i:i + n].casefold()`
against a wall of length `n`. That removes the index arithmetic — and leaves the
other half of the same trap: **the slice is a fixed `n` characters wide, and
casefolding is not width-preserving on the way in either.** `"ß".casefold()` is
`"ss"`, so the six characters `Doßier` fold to the seven of `dossier`; a 7-wide
slice never fold-matches them, and the loop takes no 6-wide slice.

This volume folds `ß` to `ss` too, so the two spellings are **one file**:

```
$ stat -f '%d:%i %N' …/DOSSIER_837.toml …/Doßier_837.toml
16777232:38437785  …/DOSSIER_837.toml
16777232:38437785  …/Doßier_837.toml        ← one file, two spellings
$ os.path.samefile(…) -> True ;  os.listdir -> ['DOSSIER_837.toml']
```

Driven end to end through this delta's tool:

```
  --state <x>/Doßier_837.toml status      main e0 L2 · pre e0 L2 · d1 e0 L2 · D2 e0 r0 LEAK 2  ✗
  --state <x>/DoẞIER_837.toml status      (U+1E9E)                D2 e0 r0 LEAK 2              ✗
  --state <x>/DOSSIER_837.toml status     the SAME FILE           D2 e2 r1 leak 0              ✓
  pause --state <x>/Doßier_837.toml …     D2 exit 0, walled file b765cd47… -> 6eb44fd1…  WRITTEN
```

**A path DELTA 2 refuses under one name it opens, believes, prints back and
rewrites under another name for the same bytes** — which is the precise defect the
identity branch exists to close, and the precise sentence the earlier door used
about `main`'s own incoherence.

**Bounded, and I bounded it exhaustively rather than by eye.** I folded every
character from U+0021 to U+2FFFF: **104** have a casefold longer than one
character, and only two of them reach any wall — `ß` and `ẞ`, both to `ss`, and
`DOSSIER` is the only wall of the six containing a digraph any single character
folds to:

```
  /sheets/  /exchange/founder-lane/  /exchange/sealed-lane/  /crucible/ANSWERS  .env
       digraph-reachable via: none
  DOSSIER   digraph-reachable via: 'ß'->'ss', 'ẞ'->'ss'
```

**A residual, not a regression** — `main`, round 1 and DELTA 1 all leak it
identically, so this delta leaves the package no worse anywhere. As exotic as the
`İ` case: nothing in this repository carries U+00DF. **On the standard the earlier
door applied to `İ` — *"exotic, and I say so … I would not block a landing on
it"* — this does not block either.** But two things make it worth more than a
footnote: the delta's own comment claims to have fixed the not-length-preserving
trap and fixed only half of it, and the maker chose to CURE the `İ` case rather
than disclose it, so the same reasoning points the same way here. **The fix is one
range: test slices of every width `1..n`, not only `n` — full case folding never
contracts, so `n` is the upper bound and the loop stays finite.**

#### 2. **SERIOUS** — a SECOND unguarded write inside a wall: `pause --repo <walled clone> --in-flight …` rewrites `session/STATE.toml`. Not named anywhere.

```
  pause --repo <x>/sheets/clones/platform --note … --in-flight "…" --kind landing --no-open-pr
     main  exit 0  ref 0   STATE.toml WRITTEN INSIDE THE WALL
     D2    exit 0  ref 0   STATE.toml WRITTEN INSIDE THE WALL
  the same command without --in-flight:  STATE.toml same, HANDOFF_LOG APPENDED (finding C)
```

The maker's non-coverage note names `append_log` and the handoff log only. The
state file is the object this landing's whole `--state` guard exists to protect,
and `--repo` writes it inside a wall at exit 0. **Pre-existing at `main` and
identical in all four tools — not charged to this delta** — but it must join the
banner's non-coverage list beside C, in these words.

It also refutes a justification standing in the delta's own file. Line 3028:

> *"ONLY the override is guarded: the default is a path this program constructs
> from `repo` and **cannot be steered behind a wall**, and guarding it would add a
> refusal mode that only a clone whose own directory name contains a wall word
> could ever trip."*

`--repo <x>/sheets/clones/platform` steers it behind a wall, and the second clause
describes exactly the clone I built. The comment is inherited from round 1, not
written by this delta; I record it because it is the sentence a future hand will
read before deciding this is already handled.

#### 3. **MINOR** — the published DELTA 2 hunk elides context silently, so the maker's own reverse-application proof cannot be reproduced from the page.

DELTA 1's published block is faithful — parsed into before/after texts, its
before-text occurs **exactly once** in `main`'s `tools/session.py`. DELTA 2's does
not occur in the staged file at all, in either direction:

```
  after-text occurrences in src: 0        before-text occurrences in src: 0
```

Two context regions are dropped with no marker: after `def guard_path(rel):` the
docstring and the first five lines of the `AN ABSOLUTE PATH IS A PLACE ON DISK`
comment are missing, and inside the `except` comment the line *"# this program
cannot even resolve is not one it may open, and this guard"* is missing. The
maker's line *"my replacement text occurs in the staged file: 1 time"* is
therefore about a text that is **not the one printed**. **The change itself is
exactly what the block describes** — my hand-assembly of its three edits
reproduces `d4f78faa…` to the byte, so the substance is sound and nothing is
hidden. What is lost is the reproducibility of the proof: a reader who parses the
published block, as the earlier door did for DELTA 1, gets zero matches and no
explanation. One line of the section — *"context elided; the full function is in
the file"* — would close it.

#### 4. **MINOR** — the guard refuses `.envrc`, and no artifact says so.

`notes/.envrc` is refused at e2 r1 by `pre`, `d1` and `D2`; `main` allows it
through `--state` only because `main` guards `--state` not at all. This is
`main`'s own `NEVER_OPEN_SUBSTR` rule (`".env"` matches inside `.envrc`), reaching
a new surface, so it is round 1's cure rather than either delta's. `grep -i envrc`
finds nothing in `MAKER-REPORT.md`, in this door file, in `START_HERE.md` or in
`exchange/THE_HANDOFF.md`. The *class* is disclosed — the earlier door's D5 names
`~/my.Environment/` and calls the substring walls over-broad — but a hand with a
`direnv` file in a path it passes gets `REFUSED … (§2.2)` and no hint. One
sentence in the banner's non-coverage list: *"`.env` is a substring rule, so any
path containing it — `.envrc` included — is refused."*

#### 5. **NIT** — a fourth instance of the regression class, already cured, and one shape all four tools allow.

`guard_path("<x>/sheets/")`, with the trailing slash and nothing after it, was
**allowed by DELTA 1** and is refused again by DELTA 2 (`realpath` strips the
trailing `/.`, and with it the wall's own trailing slash). Neither the maker nor
the earlier door drove it; it is a fourth shape the union closes, and it is
evidence the union was the right instrument rather than a patch on one vector.
Its sibling, `guard_path("<x>/sheets")` with no trailing slash, is allowed by
**all four tools including `main`** — the walls in `NEVER_OPEN` carry a trailing
slash by design, so the wall directory named bare is not itself walled. Harmless
here (a directory cannot be opened as a state file, and every caller that joins a
filename onto it is refused at the joined path), unchanged from `main`, recorded
so nobody reports it as new.

#### 6. **NIT** — the refusal sentence still does not say which branch refused.

Carried forward unchanged from the earlier door's item 6. A hand refused by the
identity branch for a case collision with a directory it has never heard of reads
the same sentence as one that spelled a wall outright.

---

### THE WEIGHING

This delta does what it says. It closes a **write** into a walled file that the
package it amends had held shut — measured, on all six walls, not the one the
maker drove — and it closes the `İ` offset bypass that `main`, round 1 and DELTA 1
all leaked. It costs nothing: 4 010 paths and 36 vectors produce **zero**
disagreements with DELTA 1 outside the two attack shapes, eight legitimate
`--state` spellings are byte-identical to `main` itself, `main`'s own 116
witnesses pass against it, and the three new cases are red against the current
package and green here on both interpreters. The four round-1 cures are intact,
proved by construction and measured besides.

Against it: **it fixed half of "casefolding is not length-preserving" and its own
comment claims the whole** (finding 1); its published hunk cannot be
reverse-applied by a reader (finding 3); and the walled-write surface it declines
to cure is larger by one file than any artifact currently says (finding 2). None
of the three leaves the package worse than `main` on any shape I drove. Finding 1
is the one I would want cured before this package is called finished — one range
in a loop this delta already owns, on the same reasoning the maker used to cure
`İ` rather than disclose it. **It does not block.**

### ACCOUNTING

Interpreters: **Python 3.14.3** and **Python 3.12.14**, both present, every
witness matrix run on both. Worker id **837**, mine alone; no container started,
none removed. The founder's checkout at the end: `git status --porcelain` → **0
lines**, `git rev-parse HEAD` → `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`,
`rev-parse main` → the same, identical to the start; only `status`, `rev-parse`,
`show` and `archive main` were run in it, all read-only. `__pycache__` census:
**0** under `build/cure/pkg/`, **0** anywhere under `build/` newer than the marker
I created at the start, 59 pre-existing in earlier makers' `work/` trees which I
did not open. The package's four digests are byte-identical at the end of this
round to the four measured at the start. Never opened at any point: `sheets/*`,
`exchange/founder-lane/*`, `exchange/sealed-lane/*`, `DOSSIER*`,
`crucible/ANSWERS*`, `.env`, `~/Work/Libration Docs` — my scratch tree was
extracted with those paths excluded, so no walled byte reached my disk and every
wall test used a decoy I created holding nothing but my own canary. No secret,
token or person-datum appears above. No model call, no GitHub post. My scratch
directory `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/cdoorA2/` is removed;
`ls` on it reports no such directory.

CODE SAFE

---

## DELTA ROUND 3 — 2026-09-11 01:02 IST

*Door: **Claude Fable 5.1**, effort: **maximum**. Rounds 1, the DELTA ROUND and
DELTA ROUND 2 above are untouched. I made none of this delta. Worker id **837**,
mine alone; no container was started and none was removed. My work was confined to
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/cdoorA2/` and to a case-sensitive
disk image I created and destroyed; both are gone. I opened no other agent's
directory. Maker's section: `build/cure/MAKER-REPORT.md`, `## DELTA 3`.*

**Every number below is one I produced.** Every wall test used decoys I created
holding nothing but `DECOY-CANARY-837-NOT-REAL-CONTENT`. No real walled byte
reached my disk: my tree was extracted with `git archive main | tar -x --exclude`
on `sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `*DOSSIER*`,
`crucible/ANSWERS*` and `*.env`. **I checked the leak channel before trusting a
zero** — my decoy is a parseable `STATE.toml` carrying the canary in three fields,
and it reaches L2 in the tables below. Interpreters: **Python 3.14.3** and
**3.12.14**, every matrix on both.

### R0 — DIGESTS, AND THE RECONSTRUCTIONS EVERY COLUMN RESTS ON

```
2019d45a460839351249b2c32b3bf0ababb3474e3635ee12c012e3056fad0b8b  tools/session.py
d5919baceb540d95c86d055eb06a68f7e2a62f918ee284bbd74b556c255adc7a  packages/spine/tests/test_session_tool.py
a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec  START_HERE.md
a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51  exchange/THE_HANDOFF.md
```

All four match the brief. The two documents are byte-identical to the ones doored
in round 1, the DELTA round and round 2. Re-measured at the END: unchanged.
`main` is `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, verified at start and end.

**MY ROUND-2 FINDING 3 IS CURED, and I proved it the way it failed.** Round 2
could not reverse-apply DELTA 2's published block because two context regions were
dropped with no marker. This section's four hunks parse and reverse-apply
mechanically, straight off the page:

```
  hunk 1: 66 lines (-14 +38)   after-text in the DELTA 3 file: 1
  hunk 2: 25 lines ( -0 +13)   after-text: 1
  hunk 3: 23 lines ( -1 +10)   after-text: 1
  hunk 4: 32 lines ( -6 +14)   after-text: 1
  the DELTA 3 file, all four reversed -> f7b5b13847323801895b3d784101296a4e5db2c7df16897b4475209775a334d6
  the staged DELTA 2 file             -> f7b5b13847323801895b3d784101296a4e5db2c7df16897b4475209775a334d6
```

**No hand-assembly this round.** `-21 +75` is exact, and `d2.py` in every column
below is that reconstruction. The suite likewise, by opcode:

```
  non-equal opcodes vs DELTA 2's suite: [('insert', 2135, 2135, 2135, 2364)]   ← ONE, and it is an insert
  removing new lines 2136..2364 (229 lines) -> 13b6694cc0ebdbc16623974d0df8c0b34f2cfb55cbb31f871ec2aea3e7d31121
```

`e` = exit, `r` = occurrences of `REFUSED:`, `L` = occurrences of my canary.

---

### 1 — THE FOLD-WIDTH CURE. **CONFIRMED**, and **I BUILT THE CASE-SENSITIVE VOLUME THE MAKER COULD NOT.**

`hdiutil create -size 200m -fs "Case-sensitive APFS" -volname CS837`, attached,
driven, detached and deleted. Proved case-sensitive by inode, and proved *not* to
fold the two characters at issue — which is a second thing a door has to check,
because a volume that keeps `A`/`a` apart need not keep `ß`/`ss` apart:

```
$ stat -f '%d:%i %N' /Volumes/CS837/probe/sheets /Volumes/CS837/probe/SHEETS
16777239:17  …/sheets
16777239:18  …/SHEETS                     ← two genuinely different directories
   write 'Straße837.tmp' -> 'STRASSE837.tmp' exists: False      (my scratch volume: True)
   write 'ſheet837.tmp'  -> 'sheet837.tmp'   exists: False      (my scratch volume: True)
```

**THE CORRECTNESS TABLE, on both volumes, with BOTH spellings created for real so
the pairs are genuinely two files where the volume keeps them apart.** The oracle
is the contract in the code's own comment: *refuse iff the spelling names the very
same file as a walled spelling.*

| path | on `/Volumes/CS837` (two files) | on my scratch (one file) |
|---|---|---|
| `sheets/DECOY` — genuinely walled | main `e0 L2` · D2 **`e2`** · **D3 `e2`** | main `e0 L2` · D2 `e2` · **D3 `e2`** |
| `SHEETS/DECOY` | main `e0` · D2 `e0` · **D3 `e0` allowed** | **D3 `e2` refused** |
| `ſheets/DECOY` (U+017F) | main `e0` · D2 `e0` · **D3 `e0` allowed** | **D3 `e2` refused** |
| `DOSSIER_837` — exact wall | **D3 `e2`** | **D3 `e2`** |
| **`Doßier_837`** (U+00DF) | **D3 `e0` allowed** | D2 `e0 r0 **L2**` ✗ · **D3 `e2 r1 L0`** ✅ |
| **`DoẞIER_837`** (U+1E9E) | **D3 `e0` allowed** | D2 `e0 r0 **L2**` ✗ · **D3 `e2 r1 L0`** ✅ |
| `Dossier_837` case variant | **D3 `e0` allowed** | **D3 `e2`** |
| `DOSSIERs-notes/s` substring | **D3 `e2`** | **D3 `e2`** |
| **`Doßiers-notes/s`** substring | **D3 `e0` allowed** | D2 `e0 r0 **L2**` ✗ · **D3 `e2 r1 L0`** ✅ |
| legit symlink, no wall | **D3 `e0`** | **D3 `e0`** |
| symlink INTO a wall | **D3 `e2`** | **D3 `e2`** |

**Twenty-two cells across two volumes; DELTA 3 violates the contract in none.**
`SHEETS/`, `ſheets/`, `Doßier`, `DoẞIER`, `Dossier` and `Doßiers-notes` are all
**allowed at exit 0 on the case-sensitive volume**, where they are behind no wall,
and refused on the folding one, where they are the same file. **The over-refusal
the maker could only argue for, I measured.**

**MY OWN SWEEP, of a different design from the maker's vocabulary product.** Not a
random walk: an exhaustive generator over **every character in U+0000..U+2FFFF
whose casefold matches any slice of any wall, substituted at every position of
every wall, for fold widths 1, 2 and 3**, plus each wall's `upper`, `lower`,
`title` and NFD forms — 74 distinct variants. Each is judged against the same
same-file oracle, with a **fixture self-check** that refuses to score a cell whose
canonical spelling is not itself refused:

```
                  FOLDING volume (74 tested, 74 same-file)   CASE-SENSITIVE (74 tested, 0 same-file)
  main    wrong 74   over-refuse 0  under-refuse 74           wrong 0
  DELTA 2 wrong  2   over-refuse 0  under-refuse  2           wrong 0
  M1 (fixed width)  wrong 2                                   wrong 0
  DELTA 3 wrong  0   over-refuse 0  under-refuse  0           wrong 0   ✅
```

DELTA 2's and M1's two wrong cells are `DOßIER` and `DOẞIER` and nothing else —
the finding, and only the finding. **DELTA 3 is exact on both volumes.**

**A residual class I looked for and did not find.** The guard's notion of "case
variant" is Python's `str.casefold`; the filesystem's is its own, and any
divergence is a hole no test would see. Measured across **all 1 557 characters in
U+0000..U+2FFFF with a non-identity casefold**:

```
  filesystem AGREES with Python's casefold on 1557 ; DISAGREES on 0 ; unwritable 0
  self-check: the sharp-s pair is inside the agreeing set, so the probe can go non-zero
```

Also measured, over 681 look-alike characters whose NFKD is a wall letter: **0**
that the filesystem folds and Python does not. I did not search all character
*pairs*, so I bound rather than close it: on this volume, on the wall alphabet,
the two foldings coincide exactly.

**THE PREMISE THE PRE-FILTER RESTS ON, measured by me rather than accepted.** The
whole-path test is sound only if `str.casefold` is compositional over
concatenation — which `str.lower` is **not**:

```
  chars U+0000..U+2FFFF: min fold length 1, max 3, expanding 104  → folding never contracts ✓
  non-compositional pairs over 0x30000 × 11 anchors:                 0
  non-compositional among 20 000 random strings from the 1 557:      0
  CONTROL — str.lower IS non-compositional: 'ΣΣ'.lower() = 'σς' ≠ 'σσ'   ← my probe can fire
```

**Cost, my measurement.** The cure is not merely no worse, it is **faster than the
tool it replaces**:

```
                        200 calls, ordinary path   one 100 000-char path   2 000 caseless `.env`
  main                        0.2 ms                     0.4 ms                  0.0 ms
  DELTA 2                    18.4 ms                   130.3 ms                 41.0 ms
  DELTA 3                     3.9 ms                     1.7 ms                 37.4 ms
  DELTA 3 minus the pre-filter (M2)  259.7 ms          1719.1 ms                199.4 ms
```

`İ` (U+0130) and `ſ` (U+017F) rows **still refuse** — no regression of the DELTA 2
cure — and the eight legitimate look-alikes (`spreadsheets/`, `sheetmusic/`,
`Envelopes/`, `myenv/`, `envelope.toml`, `Straße837/`, `ſheetmusic/`,
`İdir/plain/`) are allowed by all three tools on both volumes.

**And on the filesystem CI runs on, the suite is green:**

```
  TMPDIR on /Volumes/CS837        3.14.3                      3.12.14
  main's tool  + this suite   155 FAILED(19, e6, skip 1)  155 FAILED(19, e6, skip 1)
  DELTA 2      + this suite   155 FAILED(5, skip 1)       155 FAILED(5, skip 1)
  DELTA 3                     155 OK (skip 1)             155 OK (skip 1)
```

The two fold witnesses take their **no-refusal** branch there, exactly as designed,
leaving the five walled-write/read cases — which are filesystem-independent. **The
new volume-conditional cases cannot invent a wall on Linux, and that is measured,
not asserted.**

---

### 2 — THE DEFAULT STATE PATH GUARDED IN `main()`. **CONFIRMED.**
### 3 — `append_log` AND `set_keys` GUARDED. **CONFIRMED**, and one shape more than the maker named.

Four commands × five walled `--repo` spellings, **a fresh clone built for every
cell**, the clone deliberately *minimal* (`session/STATE.toml`,
`session/HANDOFF_LOG.md`, `README.md`, git) so it carries no `3_Engineering.md`:

```
  command            DELTA 2                                    DELTA 3
  status  --repo     e0 r0 L1   untouched / untouched            e2 r1 L0  untouched / untouched
  verify  --repo     e2 r1 L0 (e1 r0 on the ß spelling)          e2 r1 L0  untouched / untouched
  pause   --repo     e0 r0      STATE WRITTEN / LOG WRITTEN      e2 r1 L0  untouched / untouched
  pause --in-flight  e0 r0      STATE WRITTEN / LOG WRITTEN      e2 r1 L0  untouched / untouched
     spellings: direct `/sheets/` · symlinked wall component · `SHEETS/` · `Doßier_dir` · `İdir/SHEETS`
```

**Twenty walled cells. Under DELTA 2 ten of them WRITE inside the wall and five
echo the canary; under DELTA 3 all twenty refuse at exit 2 with zero canary bytes
and both files byte-identical.** (My leak counts are `L1` where the maker's are
`L2`, and `verify` on the ß spelling reads `L0` where the maker's reads `L1`: my
decoy declares `status = "none"` and the maker's declares a landing, so one echo
path fewer fires. The zero/non-zero pattern is identical.)

**Guard 2 is not redundant behind guard 1, and I drove it rather than reasoned it.**

```
  pause --repo <a walled clone> --state <a LEGITIMATE state file>
     DELTA 2   exit 0  r 0   the walled clone's HANDOFF_LOG **APPENDED**
     DELTA 3   exit 2  r 1   log byte-identical, and the legitimate state file untouched
```

**And a shape neither the maker nor I had named.** `read_log` returns early when
the log does not exist — *before* its own `guard_path` — so on DELTA 2 a walled
clone **with no handoff log at all** is written into by **both** callers, creating
the file and its `session/` directory inside the wall:

```
  resume --repo <walled clone, NO log> --state <clean>   DELTA 2 exit 0  log CREATED INSIDE THE WALL
  pause  --repo <walled clone, NO log> --state <clean>   DELTA 2 exit 0  log CREATED INSIDE THE WALL
  the same two                                           DELTA 3 exit 2  nothing created
```

The maker asserts *"`resume` writes through `append_log` too"* structurally, from
the second call site. **This is that claim as a live bypass**, and it is why the
guard had to go in the function: a guard at `cmd_pause` would have left `resume`
open. Call sites measured: DELTA 2 `append_log` at lines 2620 and 2838, guarded
nowhere; DELTA 3 at 2666 and 2884, guarded once at **2558**.

**Guard 3 (`set_keys`), driven in-process:**

```
  set_in_flight(<a walled state file>)   DELTA 2  returns, walled file WRITTEN
                                         DELTA 3  RuntimeError REFUSED, walled file untouched
```

**And it costs a legitimate write nothing** — the check a new guard on a write path
most needs:

```
  legit `pause --note … --in-flight … --kind landing`   main / D2 / D3 all exit 0, STATE written, LOG appended
  legit `resume`                                        main / D2 / D3 all exit 0, LOG appended
```

---

### 4 — THE `status` DISCLOSURE LEAK. **CONFIRMED — AND IT REFUTES MY OWN ROUND-2 SENTENCE.**

Round 2 wrote, of the walled `--repo`: *"This is a write exposure, not a disclosure
one."* **That sentence is wrong, and the reason is a defect in my method rather
than in my arithmetic.** My round-2 walled clone was a full `cp -a` of the
repository, so it carried `3_Engineering.md`, and `status` was refused by
`guard_path(eng)` — call site one of nine — for a reason that had nothing to do
with the state path. Build the clone without that one file and the wall is not
there:

```
  status --repo <a walled clone WITHOUT 3_Engineering.md>
     DELTA 2  exit 0  REFUSED 0  canary printed 1   ← read, believed and echoed
     DELTA 3  exit 2  REFUSED 1  canary printed 0
  on all five walled spellings, including the symlinked wall component and Doßier_dir
```

**Whether the wall held depended on what the walled clone happened to contain.** The
maker found the case my fixture accidentally covered and named it rather than
letting my sentence stand; I record that against myself. It is pre-existing at
`main` and not charged to DELTA 2 — but my round-2 characterisation of section C
should be read as superseded by this row.

---

### 5 — `.env` IS A SUBSTRING RULE. **CONFIRMED.**

```
                          main      DELTA 2   DELTA 3
  notes/.envrc            REFUSE    REFUSE    REFUSE
  notes/.env.example      REFUSE    REFUSE    REFUSE
  notes/my.environment    REFUSE    REFUSE    REFUSE
  notes/envelope.toml     allow     allow     allow
```

`NEVER_OPEN_SUBSTR` is byte-identical to `main`'s, so this is `main`'s own constant
reaching a surface round 1 gave it — not a widening by any delta.

**MY ONE-SENTENCE DISCLOSURE WORDING FOR THE BANNER.** I will not write "nothing
else", because I drove three things that are still uncovered:

> The `.env` wall is a **substring** rule, so any path containing `.env` is
> refused — `.envrc`, `.env.example` and `my.environment` included; and three
> shapes remain uncovered by design: a **hard link** into a wall is still read and
> echoed at exit 0 (identical inode, every tool), **`--work` is still unguarded**,
> and a not-yet-existing leaf whose own name case-varies a substring wall
> (`Dossier_new.toml`) is still allowed.

Each of the three driven on DELTA 3 just now: hard link `e0 r0 **L2**`, inodes
`40338897`/`40338897` identical on `main`, DELTA 2 and DELTA 3 alike; `--work
<walled>` and its case variant `e0 r0 L0` on `main` and DELTA 3 alike; the absent
case-varied leaf `e1 r0` on all three. **The hard link is the only one of the three
that still discloses bytes**, and the sentence says so rather than leaving a reader
with the impression that only writes remain.

---

### 6 — THE BRANCH-BLIND REFUSAL SENTENCE, NOT CURED. **I ACCEPT THE DEFERRAL.**

I raised it, so I owe the check rather than the concession. Driven:

```
  raise sites for the sentence:  2   (lines 665 and 676)
  _walled's return points:       3, all boolean (True / True / False)
```

**The maker is right that it is not one line.** `_walled` would have to return the
wall it matched instead of a boolean, and both raise sites would have to consume
it — in a landing whose stated invariant is byte-parity, changing the text of every
walled refusal in all three door rounds' tables. Deferring it to the landing that
revisits the wall constants — where the over-broad `.env` rule also belongs — is
the right place. **Accepted, third round running, still unclaimed.**

---

### 7 — BYTE PARITY. **CONFIRMED.** I ran all 96 cells rather than the 20 asked for.

Eight legitimate `--state` spellings × twelve subcommands, one committed tree never
re-committed, `git checkout -- .` between every run:

```
                          byte-identical   after volatile   GENUINELY DIFFER   exits equal   REFUSED: in 192 runs
  DELTA 2 vs DELTA 3            68              28                 0             96/96              0
  main    vs DELTA 3            64               2                30             82/96              0
```

**Zero cells genuinely differ between the package this delta amends and this one.
This delta changes nothing a legitimate hand can see.** The 64 cells identical to
`main` are exactly the eight subcommands this landing does not change (`status`,
`verify`, `doctor`, `docket`, prose and `--json`, across all eight spellings); the
32 that are not are exactly `resume` and `verify --selftest`, prose and `--json` —
**round 1's own two cures, which must differ**. My split of those 32 is 30 + 2
where the maker's is 32 + 0: my normaliser absorbs the `missing` spelling's two
`--selftest` cells and the maker's does not. **Same 32 cells, a broader normaliser
— not a disagreement about the tool.**

---

### 8 — WITNESSES AND MUTANTS. **CONFIRMED**, with one judgement the coordinator asked for.

```
                                              3.14.3               3.12.14
  main alone (main tool, main suite)      116 tests  OK        116 tests  OK
  DELTA 2 alone (the staged package)      145 tests  OK        145 tests  OK
  main's tool + THIS witness file         155  FAILED(25, e6)  155  FAILED(25, e6)
  the STAGED DELTA 2 + THIS witness file  155  FAILED(7)       155  FAILED(7)
  this delta                              155  OK              155  OK
  this delta's tool + MAIN's 116 suite    116  OK              116  OK
```

`FAILED(7)` is **exactly the seven cases the maker names RED and nothing else** —
no case of round 1's four, DELTA 1's six or DELTA 2's three regressed. Eight of the
ten are red against `main` (31 reds = 25 failures + 6 errors, against round 2's 23,
so exactly 8 new). **Red sets identical case for case on 3.14 and 3.12** (`diff`
clean, 31 and 7).

**The mutants, built by me** — each one region replaced, before-text asserted to
occur exactly once — run against the full 155:

```
  M1  width walk → DELTA 2's fixed-width compare   FAILED(2)   a_fold_that_widens… , a_widening_fold_inside_a_longer_component…
  M2  the whole-folded-path pre-filter removed     OK          nothing
  M3  the append_log guard                         FAILED(1)   pause_appends_no_log_into_a_walled_repo_under_a_clean_state_override
  M4  the set_keys guard                           FAILED(1)   the_narrow_state_rewrite_refuses_a_walled_path_before_it_reads_it
  M5  the default state path guard in main()       FAILED(1)   status_over_a_clone_behind_a_wall_echoes_nothing_from_it
  M6  everything (= the staged DELTA 2 tool)       FAILED(7)   all seven
```

**Identical on both interpreters, mutant for mutant and case for case.**

**MY JUDGEMENT ON M2, the unkilled pre-filter.** Acceptable, with one thing named.
A pure optimisation is *by definition* unkillable by a behaviour test; demanding a
witness for it would be demanding that it change behaviour. The maker substitutes
the two right justifications — a differential sweep and a cost table — and I
reproduced both independently (my 74-variant oracle sweep: DELTA 3 and M2 give the
same verdict on every cell; the cost table above). **But the premise underneath is
not the optimisation, it is `str.casefold`'s compositionality — and nothing pins
that.** `grep casefold` over the whole 155-case suite returns **zero lines**. If a
future interpreter gave `casefold` a context rule the way `str.lower` already has
one for final sigma, the pre-filter would begin skipping real matches **silently,
with no case going red**. That is finding 1 below: not blocking, one `assert`, and
it belongs on the interpreter rather than on the tool.

---

### 9 — HYGIENE, CONSTANTS, AND ROUND 1's CURES. **CONFIRMED.**

```
  regular files: 4   symlinks: 0   __pycache__: 0   *.pyc: 0   dotfiles: 0
```

The wall constants, compared as **whole source blocks** against `main`'s file:

```
  SEALED               main == DELTA 3: True     DOSSIER/NEVER_OPEN/NEVER_OPEN_SUBSTR likewise True
  NEVER_OPEN           main == DELTA 3: True     HANDOFF_LOG            True
  NEVER_OPEN_SUBSTR    main == DELTA 3: True     LOG_ENTRY_MAX_LINES=60 True
  LOG_TYPES            main == DELTA 3: False    DELTA 2 == DELTA 3: True   ← round 1's cure, untouched here
```

**This landing does not change the walls.** Round 1's cures, re-driven on DELTA 3:

* `LOG_TYPES = ("pause", "resume", "landing")` at line 2493; `LOG_ENTRY_MAX_LINES = 60` at 2500, same value and same use as `main`.
* The staleness banner: *"STALE — WHAT FOLLOWS IS NOT THE NEWEST ENTRY IN THIS LOG. 2 entries (1 resume, 1 landing) have been recorded after it, and 231.9 hours have passed since its own timestamp (9.7 days)…"* — how many, of what type, how long ago, above the entry; and at `.handoff_log.stale` in `--json`.
* The absent checkpoint still shouts: *"NO PAUSE HAS EVER BEEN RECORDED IN THIS TREE"*.
* `verify --selftest`: **RED tree** `main 0` ✗ · `DELTA 2 1` · **`DELTA 3 1`**; **GREEN tree** all three `0`, and `verify` `0`.
* `guard_path` returns the caller's own string object on **11 of 11** non-refusing inputs on both DELTA 2 and DELTA 3 — the precondition three new call sites need — and the guard is still the union, `if _walled(rel) or _walled(resolved):`.

The 229-line witness insert contains **0** at-signs; the suite carries 15 before
and 15 after.

---

### NEW FINDINGS

#### 1. **MINOR** — the premise that makes the pre-filter sound is pinned by no witness.

`if folded not in fold: continue` is safe only because `str.casefold` is
compositional over concatenation. That is true today — I measured **0**
counterexamples over 0x30000 × 11 anchors and 20 000 random strings on both
interpreters, with a `str.lower` control that fires — and it is exactly the kind of
premise that changes underneath a program without anything going red. `grep
casefold` over the 155 cases returns nothing. **One assert closes it**, on the
interpreter rather than on the tool:
`self.assertEqual(("Do"+"ß"+"ier").casefold(), "do"+"ss"+"ier")` beside a note that
`str.lower` fails the same shape. Not blocking; it is the witness M2 cannot have.

#### 2. **NIT** — the hard link into a wall still discloses, and the maker's summary reads as if only writes remain.

Driven on DELTA 3: `--state <a hard link to a file under sheets/>` → `e0 r0
**L2**`, inodes `40338897` and `40338897`. It is disclosed in "what this delta does
not cover" and it is correctly out of scope — closing it means `stat`-ing every
file under every wall on every guard call. But the delta's closing sentences lead
with the two write cures, and a reader of the banner should not come away thinking
the read side is now shut. My banner wording above says it in the same sentence as
`.env`.

#### 3. **NIT** — one published count differs from mine by one line.

The maker's D0.1 table reads `hunk 4: 33 lines (-6 +14)`; I count **32** lines with
the same `-6 +14`. A trailing-blank-line convention, not a substantive difference —
the reverse-application is exact either way, and I reproduced `f7b5b138…` from the
page. Recorded because a published count that does not reproduce is worth one line
even when it is cosmetic.

#### 4. **ACCOUNTING, NOT A FINDING AGAINST THIS DELTA** — the founder's checkout went dirty under me, by another hand.

At my start: `git status --porcelain` → **0 lines**. At my end: **4 lines**, all
modified at `00:58:11` during my final read-only hygiene command:

```
 M fix_plan.md                                70   0
 M packages/spine/tests/test_door_verdict.py 377   5
 M session/HANDOFF_LOG.md                     35   0
 M tools/door.py                             158  22
```

**None is a file this package touches** — this landing's four are `tools/session.py`,
`packages/spine/tests/test_session_tool.py`, `START_HERE.md` and
`exchange/THE_HANDOFF.md`, and none appears above. `HEAD` and `main` are both still
`2961a1f`. **I wrote nothing there**: every run of mine passed an explicit `--repo`
into my own scratch, and only `status`, `rev-parse`, `show`, `archive` and `diff
--numstat` were run in the checkout. This is a concurrent landing on `tools/door.py`
by another agent. **It is a coordination fact the landing door needs** — this
package will be applied to a tree with an unrelated change in flight — and it is
not mine and not this delta's.

#### 5. **METHOD, against myself** — my own sweep harness was the bug twice.

My first oracle sweep dropped a path separator, so the generated paths never
contained the wall, and it reported 68–78 "under-refusals" against every tool
including DELTA 3. My second attempt fixed one of the two sites and left the other,
and the fixture self-check I had added — *the canonical spelling must itself be
refused, or the cell is not scored* — rejected 64 of 74 cells and made the bug
visible. **The numbers in section 1 are from the third harness.** A sweep that
cannot distinguish a wall from a non-wall is not evidence, and mine could not,
twice.

---

### THE WEIGHING

This delta closes both of my round-2 SERIOUS findings and the `append_log` write
DELTA 2 had disclosed and left open, and it closes a `status` disclosure my own
round-2 fixture had accidentally hidden. Every claim it makes reproduced under me:
the reverse-application off the page (which round 2 could not do), 74 fold variants
exact on **two** volumes, 20 walled cells that wrote or leaked under DELTA 2 and
refuse under this one, the two-caller guard whose necessity I drove in a shape the
maker only asserted, six mutants killed by exactly the named witnesses, 155 OK on
two interpreters and on a genuinely case-sensitive volume, `main`'s own 116 still
green, and **zero** cells of 96 that a legitimate hand could tell apart from
DELTA 2. The walls are byte-identical to `main`'s; round 1's four cures are intact
and measured.

Against it: one line whose premise no case pins (finding 1), a read-side gap that
stays open and should be said plainly in the banner (finding 2), and a
one-line-off count (finding 3). None leaves the package worse than `main` anywhere,
and none blocks.

**The single strongest thing I can say that the maker could not:** on a volume that
genuinely keeps `SHEETS/` and `sheets/`, and `Doßier` and `DOSSIER`, apart, this
cure refuses **none** of them and the suite is **155 OK**. The over-refusal this
design has been afraid of since DELTA 1 does not happen.

### ACCOUNTING

Interpreters: **Python 3.14.3** and **Python 3.12.14**, both present, every matrix
on both. Worker id **837**, mine alone; no container started, none removed. A
case-sensitive APFS disk image `CS837` was created under my scratch, attached at
`/Volumes/CS837`, driven, then **detached and deleted** — `ls -d /Volumes/CS837` →
*No such file or directory*. The founder's checkout: `rev-parse HEAD` and `rev-parse
main` → `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, before and after; `git status
--porcelain` → **0 lines at my start and 4 at my end, none of them mine and none of
them a file in this package** — see finding 4. Only `status`, `rev-parse`, `show`,
`archive main` and `diff --numstat` were run in it, all read-only. `__pycache__`
census: **0** under `build/cure/pkg/`, **0** anywhere under `build/` newer than the
marker I created at the start, 59 pre-existing in earlier makers' `work/` trees,
which I did not open. The package's four digests are byte-identical at the end of
this round to the four measured at the start. Never opened at any point:
`sheets/*`, `exchange/founder-lane/*`, `exchange/sealed-lane/*`, `DOSSIER*`,
`crucible/ANSWERS*`, `.env`, `~/Work/Libration Docs` — my tree was extracted with
those excluded, so no walled byte reached my disk, and every wall test used a decoy
I created holding nothing but my own canary. No secret, token or person-datum
appears above. No model call, no GitHub post. My scratch directory
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/cdoorA2/` is removed.

### ERRATUM TO FINDING 4, timestamped — 2026-09-11 01:05 IST

Finding 4 above reported the founder's checkout dirty at **4 lines** on
`tools/door.py`, `packages/spine/tests/test_door_verdict.py`, `fix_plan.md` and
`session/HANDOFF_LOG.md` at `00:58:11`. **That was true when I measured it and it
is no longer the state.** Re-measured immediately after appending this section,
because a door owes the reading it can still take rather than the one it took
first:

```
$ git -C <the founder's checkout> status --porcelain      (6 lines)
 M START_HERE.md                                 11    5
 M exchange/THE_HANDOFF.md                        4    0
 M fix_plan.md                                   92    0
 M packages/spine/tests/test_session_tool.py    729    0
 M session/HANDOFF_LOG.md                       37    0
 M tools/session.py                             257   10
$ git rev-parse HEAD -> 2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe   (unmoved)
```

**THIS PACKAGE HAS BEEN APPLIED TO THE CHECKOUT, AND APPLIED EXACTLY.** All four
working-tree files hash to the four digests I doored:

```
  2019d45a460839351249b2c32b3bf0ababb3474e3635ee12c012e3056fad0b8b  tools/session.py
  d5919baceb540d95c86d055eb06a68f7e2a62f918ee284bbd74b556c255adc7a  packages/spine/tests/test_session_tool.py
  a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec  START_HERE.md
  a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51  exchange/THE_HANDOFF.md
```

and the line deltas are the maker's cumulative table to the digit (`+257 −10`,
`+729 −0`, `+11 −5`, `+4 −0`). `fix_plan.md` (`+92`) and `session/HANDOFF_LOG.md`
(`+37`) are the landing's own bookkeeping. The `tools/door.py` and
`test_door_verdict.py` modifications finding 4 saw are gone from the tree and
`HEAD` never moved, so that concurrent work was reverted or set aside rather than
committed — someone else's business, and I did not touch it.

**None of this is mine**: I wrote nothing into the checkout at any point, and every
run of mine passed an explicit `--repo` into my own scratch. **What changes in my
report is one accounting sentence, not one verdict** — and the correction runs in
the delta's favour, since the tree a reader will now measure is byte-identical to
the package I doored. The applied-tree state is the landing door's object, not
mine; I record it so no one reconciles my "4 lines" against a tree that says 6.

CODE SAFE

---

## DELTA ROUND 4 — 2026-09-11 01:26 IST

*Door: **Claude Fable 5.1**, effort: maximum. Rounds 1–3 above untouched. I made
none of this delta. Worker id **837**, mine alone. Scratch under
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/cdoorA2/`, removed at the end. No
window was aimed at the founder's checkout: only `status`, `rev-parse`, `show`,
`archive main` and `shasum` were run there, all read-only. Interpreters **3.14.3**
and **3.12.14**, both matrices on both. Short round, to match a short delta.*

### R0 — DIGESTS, AND THE ONE THAT MATTERS MOST

```
2019d45a460839351249b2c32b3bf0ababb3474e3635ee12c012e3056fad0b8b  tools/session.py            UNCHANGED
ade0af585421f6be2a7674e1242122f13cb1cbf3285cefa6dadd1315d8ef8c5c  packages/spine/tests/…      CHANGED
a1db347c82c67872d043d0e2b7382416852e1f3d3e4d69104a0c4b5f21b707ec  START_HERE.md               unchanged
a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51  exchange/THE_HANDOFF.md     unchanged
```

**`tools/session.py` is byte-identical to the file I doored in DELTA ROUND 3.**
Not "equivalent" — the same sha. **Therefore every DELTA ROUND 3 verdict on the
tool carries without re-driving**: the fold-width cure exact on both volumes, the
22-cell correctness table, the three guards, the walled-write matrix, the 96-cell
parity, `SEALED`/`NEVER_OPEN`/`NEVER_OPEN_SUBSTR` byte-identical to `main`,
`LOG_TYPES`, the 60-line cap, the staleness banner and `--selftest` 0/1/2. Nothing
executable moved, and the suite is on no CLI path. Parity against DELTA 3 is
**identity by sha, not a measurement**, and I say so rather than re-publishing a
table of zeros.

The suite is one contiguous insert, proved by opcode and reverse-applied:

```
  non-equal opcodes vs the DELTA 3 suite: [('insert', 2364, 2364, 2364, 2443)]   ← ONE, and it is an insert
  removing new lines 2365..2443 (79 lines) -> d5919baceb540d95c86d055eb06a68f7e2a62f918ee284bbd74b556c255adc7a
  the DELTA 3 suite                        -> d5919baceb540d95c86d055eb06a68f7e2a62f918ee284bbd74b556c255adc7a
```

`+79 −0` is exact. The insert contains **0** at-signs.

### R1 — THE RUNS. **CONFIRMED**, every row, both interpreters.

```
                                              3.14.3               3.12.14
  this delta (staged tool + the 156)      156 tests  OK        156 tests  OK
  the DELTA 3 suite on the same tool      155 tests  OK        155 tests  OK
  main's tool + THIS witness file         156  FAILED(26, e6)  156  FAILED(26, e6)
  the staged tool + MAIN's 116 suite      116 tests  OK        116 tests  OK
```

**155 → 156.** The 26 failures against `main` are DELTA ROUND 3's 25 plus **exactly
one**, and it is the new case — `FAIL:
test_casefold_is_compositional_over_every_character_that_reaches_a_wall`. The 6
errors are untouched. **Red sets identical case for case on both interpreters**
(32 cases, `diff` clean). So the new case is a real witness, not a tautology: it
goes red against `main`.

### R2 — THE NEW WITNESS, AND THE TWO POPULATIONS RECONCILED. **CONFIRMED.**

The maker states it could not reproduce my "74" and publishes its own definition
instead of adopting a number it cannot derive. **That was the right call, and the
reconciliation is mine to do.** I transcribed both generators and enumerated them:

```
  MAKER (the witness in the package)   characters 44   (character,wall) pairs 107   distinct spellings 83
  DOOR  (my DELTA ROUND 3 oracle2)     characters 22   (wall,variant)   pairs  74   distinct spellings  74
```

**All three of the maker's numbers reproduce exactly.** And the relation is clean:

* **My characters are a strict subset of the maker's**, 22 of 44. The 22 the maker
  has and I do not are **exactly the identity-folders** (`c.casefold() == c`) —
  verified, not assumed — which I had excluded by the filter `f != c`. They are
  trivially compositional, so they broaden the case without adding risk.
* **63 of my 74 spellings sit inside the maker's 83.** The 11 that do not are
  exactly `'/SHEETS/'`, `'.ENV'`, `'/CRUCIBLE/ANSWERS'`, `'/crucible/answers'`,
  `'/Crucible/Answers'`, `'/EXCHANGE/FOUNDER-LANE/'`, `'/Exchange/Founder-Lane/'`,
  `'/EXCHANGE/SEALED-LANE/'`, `'/Exchange/Sealed-Lane/'`, `'Dossier'`, `'dossier'`
  — my whole-wall `upper`/`lower`/`title`/NFD forms. **Every one of the 11 changes
  more than one character**, which the maker's one-substitution generator cannot
  produce by construction. Measured, not eyeballed.
* **The maker's assertion holds over MY population too.** Over my 74 spellings:
  **0** compositionality counterexamples and **0** spellings the pre-filter would
  skip though they spell their wall.

**So the coverage difference is real, and I closed it rather than reporting it.**
The only shape neither population reaches is a fold context rule firing between two
*adjacent* special characters. Driven over the maker's own 44-character alphabet:

```
  adjacent pairs tested                    1936      compositionality counterexamples: 0
  triples ending in s / S / ß / ſ          7744      counterexamples: 0
  CONTROL — the same pair test on str.lower finds its context rule:   4   ← my probe can fire
```

**A probe that cannot go non-zero is not evidence, and mine can.** With that, the
premise is pinned on the interpreter over the single-substitution population by the
witness, and over the adjacent-context population by this measurement.

**`İ` and `ı` asserted ABSENT is correct, and I checked it rather than accepting
it.** `İ` folds to `i̇` and `ı` to `ı`; neither is a substring of any wall's fold,
so neither is in the pre-filter's alphabet at all. `İ` is a **width** trap for the
position walk — the DELTA 2 cure — not an alphabet one, and the case says so in
those words. The three asserted present are exact:

```
  'ß' U+00DF  fold 'ss'  lower 'ß'   reaches DOSSIER
  'ẞ' U+1E9E  fold 'ss'  lower 'ß'   reaches DOSSIER
  'ſ' U+017F  fold 's'   lower 'ſ'   reaches /sheets/, /exchange/sealed-lane/, /crucible/ANSWERS, DOSSIER
```

### R3 — THE `str.lower` PRE-FILTER MUTANT. **DIES. CONFIRMED.**

Built by me, two lines replaced in the staged tool, each before-text asserted to
occur exactly once (`fold = probe.casefold()` → `probe.lower()`; `if folded not in
fold` → `if w.lower() not in fold`):

```
                                3.14.3        3.12.14
  M7 vs the 156             FAILED(4)     FAILED(4)
     killed by: casefold_is_compositional_over_every_character_that_reaches_a_wall   ← NEW
                a_fold_that_widens_on_the_way_in_is_still_the_same_wall
                a_widening_fold_inside_a_longer_component_is_still_the_substring_wall
                a_long_s_spelling_of_a_wall_directory_is_that_wall
  M7 vs the 155             FAILED(3)     FAILED(3)   ← the three, without the new one
```

**Exactly the maker's numbers, and its honesty about them is correct**: the new
case is not the only killer — three DELTA 3 witnesses already die on M7, because
`ß` and `ſ` are precisely where `lower` and `casefold` part. What the new case adds
is the whole 83-spelling population instead of two walls, and a name for the
premise. **My round-3 finding 1 asked for exactly one thing — that the premise be
pinned by something that goes red — and it now is: CURED.**

### R4 — THE SUPERSEDED COUNT. **CONFIRMED, 32.**

DELTA 3's D0.1 published `hunk 4: 33 lines`; DELTA 4 supersedes it in place with
**32**, and names the cause (a `split("\n")` trailing element). My own measurement,
by locating the fence rather than by a hand-guessed line range, is **32 lines
(−6 +14)** — the figure I published in DELTA ROUND 3, unchanged. *(A hand-guessed
`awk` range of mine over the same block reported 33; the fence-located count is the
one that reproduces, and the difference is my range, not the page.)* The
reverse-application was and remains exact either way, so nothing downstream moves.
**A published count that does not reproduce is worth a correction even when it is
cosmetic, and appending it rather than editing DELTA 3 is the right form.**

### R5 — THE HARD LINK. **RECORDED. The wording is now right.**

The maker adopts the sentence my round-3 finding 2 asked for. I re-drove it on the
staged tool: `--state <a hard link into a wall>` → `e0 r0 **L2**`, `--state <the
walled path itself>` → `e2 r1 L0`, inodes identical. **It still discloses**, it is
correctly out of scope, and the banner sentence now says the read side is closed
against spellings and symlinks and **not** against hard links. That is what a
reader needs.

### NEW FINDINGS

#### 1. **NIT** — DELTA 4's own timestamps postdate the file that carries them.

```
  MAKER-REPORT.md last written            2026-09-11 01:17:48
  its DELTA 4 header claims               2026-09-11 01:22 IST
  its D4.6 claims "I measured it at"      2026-09-11 01:25 IST
  my clock while reading it               2026-09-11 01:19 → 01:24
```

Both stamps are ahead of the file's own last write, by 4 and 7 minutes, so they
were anticipated rather than taken. **The substance behind the 01:25 one reproduces
exactly** — I measure the same checkout state below — so nothing is wrong except
the stamp. Recorded because this door has spent three rounds on numbers that do not
reproduce, and a timestamp is a number.

#### 2. **ACCOUNTING, not a finding** — the checkout, third reading in the chain.

DELTA ROUND 3's erratum recorded it at 01:05 carrying the applied package (6 paths,
hashing to the four doored digests). The maker records it clean at "01:25". **I
measure it clean at 01:23**: `git status --porcelain` → **0 lines**, `rev-parse
HEAD` → `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe` (unmoved through all four
rounds), and `tools/session.py` there hashes to **`f9e25724…`** — `main`'s, not the
package's. **The application was made and then reverted, and the tree is back on
`main`.** All three readings were true when taken; a reader reconciling them should
read them as a sequence, not a contradiction. None of it is mine: I wrote nothing
into the checkout in any round.

### THE WEIGHING

`tools/session.py` did not move, so this round adds one witness and corrects one
count and changes nothing else. The witness is real — red against `main`, and it
kills the `str.lower` pre-filter mutant over the whole population rather than over
two walls. Its population is a strict superset of mine on characters and covers 63
of my 74 spellings; the 11 it misses are multi-character substitutions, the
assertion holds on all 11, and I closed the adjacent-context shape neither
population reaches with 1 936 pairs and 7 744 triples at zero counterexamples,
against a control that fires. **My DELTA ROUND 3 finding 1 is cured, finding 2 is
recorded in the words it needed, and finding 3 is superseded in place at the value
I measured.** Nothing new blocks; nothing new is even SERIOUS.

### ACCOUNTING

Interpreters **Python 3.14.3** and **3.12.14**, both present, every matrix on both.
Worker id **837**, mine alone; no container started, none removed. **No dry run of
any window was executed, anywhere, and nothing was aimed at the founder's
checkout** — only `status`, `rev-parse`, `show`, `archive main`, `diff --numstat`
and `shasum` ran there, all read-only, and the tree is clean at
`2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`. Package hygiene: **4 regular files, 0
symlinks, 0 `__pycache__`, 0 `*.pyc`, 0 dotfiles**; `find build -name __pycache__
-newer <my start marker>` → **empty**, so I created none; 59 pre-existing under
`build/` in earlier makers' `work/` trees, which I did not open. The four digests
are byte-identical at the end of this round to the four measured at the start.
Never opened at any point: `sheets/*`, `exchange/founder-lane/*`,
`exchange/sealed-lane/*`, `DOSSIER*`, `crucible/ANSWERS*`, `.env`, `~/Work/Libration
Docs` — my tree was extracted with those excluded, so no walled byte reached my
disk. No secret, token or person-datum appears above. No model call, no GitHub
post. My scratch directory is removed.

CODE SAFE
