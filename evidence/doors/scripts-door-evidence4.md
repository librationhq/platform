# SCRIPTS DOOR — the THIRD EVIDENCE landing (B3), ceremony tooling

**Door:** independent scripts door. **Model:** Claude Opus 5 (1M context) —
`claude-opus-5[1m]`. **Effort:** maximum. **Worker id:** `SPINE_TEST_WORKER=901`.
**Driven:** 2026-09-11, against five fresh clones of `main` at `68f5d7a` under
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB3/`, with a scratch copy of every
input whose only difference from the original is the `W` line (and the window's
`D=` default, sed to `/nonexistent`).

**I did not make this and I did not judge the package; I judged the tooling.**

---

## VERDICT IN ONE PARAGRAPH

The happy path is right, three times over on three fresh clones, and it is
deterministic: **rc 0, 8 dirty, `fix_plan +95 −0`, a 477-word log entry against a
floor of 471, doors README 55 (28 door / 10 coordinator / 17 unestablished), 0
temporaries, no `__pycache__`.** Every marker I re-derived with my own commands
agrees — `ADDS 5`, `PKGBYTES 679877`, `SPLITCOUNT 9`, `SPLITBYTES 911022`,
`PENDING 0`, the 28/10/17 provenance split — and **all five staged files are
byte-identical to their live sources**, which is this landing's central claim.
The cap measures **709,147 B** against 800,000. Fifty-two perturbations driven;
**every PHASE-1 refusal fired pre-write at 0 dirty**, including the three bindings,
the device+inode founder guard (defeated a symlink and a `../`), and F-A/F-B/F-C's
cures. **But the write-phase pre-proof has one hole, and it has three arms I drove:
`PYANCHOR` proves the doors-README anchors' COUNTS and never their ORDER, while the
shared generator splices the text and then looks its later anchors up in the
MUTATED string. One arm writes seven paths and dies with `ValueError` and ZERO
`REFUSE:` lines. One arm reaches `READY` with a silently corrupted landed README.**
Two further defects put false counts into landed text: the drafts say **"this is the
second of the two"** while the same banner derives nine held-back reports across
three sibling packages, and the log entry that lands in `session/HANDOFF_LOG.md`
says the person-data guard was driven over **"all four reports"** when the landing
carries five. **SCRIPTS REFUSED**; the cure list is §9.

---

## §0 — THE OBJECTS, AND A DISCLOSURE: THEY MOVED UNDER ME

The brief named five first-16 digests. **All five matched at my start**, and I doored
those bytes:

| object | digest at my START (= brief) | digest at my CLOSE | moved |
|---|---|---|---|
| `build/fill-banner-evidence4.py` | `d6682d0881f35130` | **`b22dfc41ddb41eab`** | 04:24:32 |
| `build/free-tree-window-evidence4.sh` | `a1f5ad6cb08af0a1` | **`8d15b8941910ecad`** | 04:23:58 |
| `build/banner-evidence4-draft.md` | `17135f44269b8887` | **`c3f21ae80d54618f`** | 04:25:48 |
| `build/land-msg-evidence4-draft.txt` | `44d592fda89ed748` | **`ab68c8fe318057de`** | 04:25:48 |
| `build/doors-provenance.py` | `d33498d81f4aa951` | `d33498d81f4aa951` | — |

**The tooling was edited three times while I was driving it.** I say so rather than
report a verdict on bytes that no longer exist. What changed, diffed by reverting my
`W`/`D` seds and comparing (5 hunks in the fill, 3 in the window):

- both the fill and the window's `PYSEAL` now read **`NEVER_OPEN_SUBSTR` alongside
  `NEVER_OPEN`** — `main:tools/session.py` line 591 enforces `NEVER_OPEN +
  NEVER_OPEN_SUBSTR`, and this family read four of the six walls. `WALLQUOTES` moves
  **54 → 219** and `WALLFILES` **4 → 5**; both are derived and self-correct, and the
  banner's wall sentence was rewritten to describe both tuples.
- the fill's `DOTTED` block gained a refusal requiring the landed
  `> *Landed copy, marked redaction: …*` note at line 3. **Dead code for this
  landing** — `DOTTED = []` and `DOTTEDIDS` is 0.

**Every finding below was then re-driven against the bytes on disk at my close and
reproduces there unchanged**, with line numbers shifted. The package never moved:

| staged file | bytes | sha256 (first 16) | vs its live source |
|---|---|---|---|
| `banner-door-cure.md` | 67,883 | `1a46ac31c9c68999` | **`cmp` identical** |
| `code-door-cure.md` | 160,135 | `1a7b85fc35b1c04f` | **identical** |
| `code-door-model.md` | 85,117 | `a53018f95ce09c40` | **identical** |
| `records-door-147.md` | 56,817 | `f4bf5ae6a678fb21` | **identical** |
| `scripts-door-cure.md` | 309,925 | `369cdaa94a3a450e` | **identical** |
| **total** | **679,877** | | 5 files, 0 bytes changed |

**`MAKER-REPORT.md` §4's tooling-digest table (`cdadd159abb2b67f` etc.) and its
`MSGDIGEST 1aa1316d5ab85001` are pre-DELTA** and were already stale before these
edits; the DELTA restates neither. N-c below.

---

## §1 — THE EXIT-SITE CENSUS I MEASURED

**79 termination sites** in `free-tree-window-evidence4.sh` — counted as `exit 1`
plus `sys.exit(` plus the `${SHA:?…}` at line 54, with comment lines excluded.

| phase | lines | sites |
|---|---|---|
| before PHASE 1 (`${SHA:?}`, not-a-dir, not-a-repo, not-a-ROOT) | 42–80 | **4** |
| PHASE 1 | 82–581 | **70** |
| **PHASE 2** | 582–628 | **0** |
| PHASE 3 | 629–659 | **5** (635, 638, 643, 649, 654) |

**PHASE 2 carries no refusal of its own** — B1's window had two, in a `PYCAPS` this
landing does not have. But PHASE 2's line 627 runs the shared generator, and the
`PYDOORS` block sed-extracted from `free-tree-window-ceremony.sh` (116 lines) carries
**7 `sys.exit` sites plus 3 `str.index` calls that raise**. **Ten write-phase
terminations in all.** I mapped every one to its PHASE-1 pre-proof:

| PYDOORS site | pre-proven by | verdict |
|---|---|---|
| L28 unclassifiable name | `PYANCHOR` L497 | ✓ |
| L31 undeclared provenance | `PYANCHOR` L487 | ✓ |
| L44 kinds sentence ≠ 1 | `PYANCHOR` L457 — **byte-identical regex** | ✓ |
| L54 code-doors bullet ≠ 1 | branch unreachable: `PYANCHOR` proves `- **scripts doors**` occurs once | ✓ (dead) |
| L58 kind defined ≠ 1 | `PYANCHOR` L468–470 over the same six names | ✓ |
| L63 head/tail anchor ≠ 1 | `PYANCHOR` L464–467 | ✓ |
| L65 `s.index(head/tail)` | guarded by L63 | ✓ |
| **L91 `s.index("## Counted here…")`** | **count only — never the ORDER** | **✗ F-1** |
| **L92 `s.index("**A split that sums…**")`** | **count only — never the ORDER** | **✗ F-1** |
| **L110 line-count sentence ≠ 1** | checked on the PRE-splice text | **✗ F-1** |

**First line that writes to the repository: line 587–588** (`mkdir -p` / `cp` inside
PHASE 2). An `awk` sweep for any `cp`/`mkdir`/redirect into `$D` before line 585
returns nothing, and every one of the 52 perturbations below measured **dirty = 0**
after its refusal, which is the proof.

---

## §2 — THE HAPPY PATH, THREE FRESH CLONES

`fill --write`, banner doored, message snapshotted, window with
`LIBRATION_DRYRUN=1 SHA=<clone short HEAD>`:

| | c1 | c2 | c3 | round 2 (current bytes) |
|---|---|---|---|---|
| window rc | **0** | **0** | **0** | **0** |
| dirty paths | **8** | 8 | 8 | 8 |
| `fix_plan` | **+92 −0** | +92 −0 | +92 −0 | **+95 −0** |
| log entry | **477 words**, floor 471 | 477 | 477 | 477 |
| doors README | **55** — 28 door / 10 coordinator / 17 unestablished | same | same | same |
| PHASE 1 validated | 5, all adds | 5 | 5 | 5 |
| sentinel, wrap-safe | 1 | 1 | 1 | 1 |
| banner prose | 937 words, 0 repeated | same | same | 987 words |
| temporaries left | **0** | 0 | 0 | 0 |

**Determinism:** the three landed trees are byte-identical except for the
`HANDOFF_LOG` timestamp — `md5` of `fix_plan.md` and of `evidence/doors/README.md`
agree across all three, and the porcelain sets hash identically.

**The word floor, re-measured rather than accepted.** `PY2` sed-extracted into a
standalone file and run against a clean clone of `main` at `68f5d7a`:

```
-- log entry generated and checked (477 words), type `landing`; not yet written
independent word count: 477          FLOOR = 471
```
**477 / 471 — the maker's figures, exactly.** Six words of headroom on a literal that
the comment tells the next hand to re-measure.

**The cap, the door's own expression**, on c1 with the whole landing committed:

```sh
git diff 68f5d7a..HEAD -- . ':(exclude)evidence/captures/' | wc -c   ->  708872
```
**708,872 B — the maker's D1 figure to the byte**, headroom 91,128. On the current
tooling it is **709,147** (headroom 90,853): the banner grew 275 bytes when the wall
sentence was rewritten. `git diff --name-status` yields only `A` and `M`, **no
rename**, so landing C's new rename branch is the no-op the maker said it is.
`tools/session.py verify` reads **63 of 64, 1 FAILED** on the landed tree — *identical
to a pristine clone's baseline*, so this landing costs it nothing.

---

## §3 — EVERY MARKER, RE-DERIVED BY MY OWN WALK

| marker | fill | mine | my command |
|---|---|---|---|
| `ADDS` / `TOTALPATHS` | 5 / 8 | **5 / 8** | `git ls-tree` miss per path; +3 |
| `PKGBYTES` | 679,877 | **679,877** | `find … \| xargs stat -f %z \| awk` |
| `DOORSBEFORE` / `DOORSAFTER` | 50 / 55 | **50 / 55** | `git ls-tree -r --name-only main evidence/doors/` |
| `PROVDOOR`/`PROVCOORD`/`PROVUNSET` | 28 / 10 / 17 | **28 / 10 / 17**, sums to 55 | own `exec` of the provenance |
| `KINDSPLIT` | 1 records, 1 banner, 2 code, 1 scripts | **same**, sums to `ADDS` | own `re.match` over the ceremony's rules |
| `SPLITCOUNT` / `SPLITBYTES` | 9 / 911,022 | **9 / 911,022** | own `find` over `evidence{2,3,5}/pkg/evidence/doors` |
| `PENDING` | 0 | **0** | `comm -23` of on-disk basenames against staged ∪ main |
| `MSGDIGEST` | `cb357a023d3b2df6` | **same** | `sha256` of the render |
| `PINNEDTRAILER` | 3 | 3 | the guard's own `_COMMIT_TRAILER` pin |
| `TOKENFILES` | 2 | 2 | `__[A-Z][A-Z0-9_]*__` over the package |

**Zero markers are wrong, and zero are measured-but-unused** — the fill printed no
`-- measured but unused` line, which is a real improvement over B1's four.

**`PENDING 0` re-derived independently and confirmed.** The glob fix works: while I
drove, `build/evidence3/doors/code-door-evidence3.md` and
`build/evidence4/doors/code-door-evidence4.md` appeared, and the marker moved to
**2**, naming both — derived, not remembered. `SPLITBYTES` likewise moved to 941,695.
**This report becomes the third the moment it is written**, which the banner's own
closing paragraph already discloses.

---

## §4 — THE DRAFTS

**The strip rule holds.** Every non-empty line of the banner draft starts with `>`
(0 offenders); **7 draft paragraphs → 7 rendered**; **every literal span of every
paragraph survives verbatim and in order** (0 failures, checked span-by-span between
markers); **0 `> ` prefixes** and **0 markers** survive; it opens `**⟢`.

| claim | driven |
|---|---|
| the two retired claim strings | **0** in both drafts and both renders, read from `test_corpus.py`'s own `stale` tuple |
| no undotted ten-digit id | 0 — `main`'s own `PHONE` minus `ALLOWED_PHONE` reds nothing in the package or either render |
| trailers byte-identical to B1's draft | **`diff <(tail -2 land-msg-evidence-draft.txt) <(tail -2 land-msg-evidence4-draft.txt)` is EMPTY** |
| the window's typed trailer literals | match the render `grep -qx`, both lines |
| land message ≤ 80 columns | **max 80 characters** (82 *bytes* — the fill measures characters, which is the right unit); subject **72 chars** |
| duplication guard | banner 937/987 words, 0 repeated; message clean |
| **no typed date beside a live sha** | **CLEAN.** `__MAINSHA__` occurs once in each draft, in the live binding sentence *"Measured on `main` at `__MAINSHA__`"*. The one typed date (`2026-09-05`) sits beside "the founder's ruling 3", not beside a digest. **B1's F-D species is absent here.** |
| which landing's reports these are | **stated correctly and explicitly**: *"They are the four doors of the landing that merged as pull request 147 … and **a fifth that had never been staged for any landing**: the model-rule landing's code door"* |

**Every typed numeral in both drafts, extracted with the markers stripped** (6 in the
banner, 10 in the message): `3`/`2026-09-05` (the founder's ruling), `800,000` (the
door's cap — N-d), `147` (the pull request), `256`/`16` (`sha256`, "first 16"),
`2` ("two landings had missed"), and the trailer's `5.1`/`01…`. **None is a
measurement standing beside its own marker** — B1's `PROBEREDACTIONS` species does not
recur. `800,000` is correct today: `main:tools/door.py` reads `MAX_DIFF_BYTES =
800_000`.

---

## §5 — THE REFUSAL TABLE. 52 DRIVEN; EVERY PHASE-1 REFUSAL AT 0 DIRTY

Each row is one run: reset, perturb, (re-fill and re-door where the perturbation
precedes the ceremony), window. `dirty` is `git status --porcelain
--untracked-files=all | wc -l` after the run.

### 5a. The banner, the message and the pins

| # | perturbation | message | dirty |
|---|---|---|---|
| R1 | placeholder left in the banner | `a placeholder survives in the banner or the land message` + `grep -on` | 0 |
| R2/R3/R4 | banner missing / unreadable / empty | `is missing` · `is unreadable` · `is empty` — **three distinct messages** | 0 |
| R5 | doored snapshot missing | `is missing` | 0 |
| R6 | banner changed since doored | `has changed since it was doored`, both byte counts | 0 |
| R7 | message changed after the ceremony | `does not end with its Claude-Session trailer` | 0 |
| R7b | message **body** changed and re-snapshotted | `the doored banner does not carry the land message's digest a5c253c898c90763` | 0 |
| R8/R9 | pins / message missing | `is missing` | 0 |
| R10 | pins carry no `main` line | `nothing binds it` | 0 |
| R11 | malformed pins line | `pins line 2 is not <sha>  <path>` — **a REFUSE, not a `ValueError`** | 0 |
| R13 | pins `main` line not 40-hex | `is not a 40-hex sha: 'deadbeef'` | 0 |
| **R12** | **duplicate pins line** | **`READY` — rc 0, no refusal** | **8** |
| **R12b** | **duplicate pins KEY, wrong digest FIRST** | **`READY` — rc 0, last-wins** | **8** |
| R12c | duplicate pins KEY, wrong digest LAST | `staged file(s) moved since the banner was filled` — **misdiagnosed** | 0 |
| R14 | a staged byte moved, **pins regenerated by hand** | `the doored banner does not carry the sha256 prefix of […]` | 0 |
| R15 | main moved, **pins' `main` line rewritten by hand** | `the doored banner does not carry main's short sha 364edd8` | 0 |
| R16 | banner dated yesterday | `re-fill so the banner and the log entry share a day` | 0 |
| R17 | sentinel removed (re-doored together) | `PHASE 3 would have nothing to find` | 0 |
| P | duplication splice in the banner | `the banner says ['the'] twice in a row` | 0 |
| P | `Claude-Session` trailer mangled | `does not end with its Claude-Session trailer` | 0 |

**The three bindings all fire pre-write**, each on a state that passes every other
guard: the pins match the bytes, the message matches its snapshot, live main matches
the pinned main. Only the doored banner catches them.

### 5b. The package

| # | perturbation | fill | window |
|---|---|---|---|
| p_edit | a staged path already on `main` | `this landing EDITS NOTHING; these staged paths already exist on main` | `the pinned set is not the staged set` |
| p_undecl | an undeclared report | `undeclared in doors-provenance.py: ['records-door-999.md']` | (post-fill un-declaration) `undeclared in doors-provenance.py` |
| p_unplace | a **declared** but unplaceable name | `the shared doors generator cannot classify 'mystery-report.md'` | pins-set |
| p_notdoor | a provenance row that is not `PROV_DOOR` | `every row must be PROV_DOOR; these are not: […]` | — |
| p_symlink | a symlinked **file** | `holds symlink(s) … a landing copies bytes, not links` | `staged … is a symlink` |
| **p_symdir** | a symlinked **DIRECTORY** | **rc 0 — NO REFUSAL (F-6)** | `staged evidence/doors/sub is a symlink` |
| p_dsstore | `.DS_Store` | `holds junk that must not land` | pins-set |
| p_pyc | `__pycache__/*.pyc` | `holds junk that must not land` | pins-set |
| p_readme | `evidence/doors/README.md` staged | `REGENERATED by the shared generator, never copied` | pins-set |
| p_nonmd | a `.txt` in the package | ``a door report is a `.md` `` | pins-set |
| p_outside | a path outside `evidence/doors/` | `may only ADD under evidence/doors/` | pins-set |
| p_pkgempty | empty package | `the staged package is empty` | — |

All at **dirty 0**.

### 5c. Inputs, the world, and the tree

| # | perturbation | message | dirty |
|---|---|---|---|
| — | provenance file missing | `… /doors-provenance.py is missing` | 0 |
| **F-C** | provenance builds `PROVENANCE` but **defines no `PROV_DOOR`** (valid Python) | fill: `does not define PROV_DOOR, which the shared generator reads`; window: same, in `PYANCHOR` | **0** |
| F-A | ceremony script missing | `… /free-tree-window-ceremony.sh is missing` | 0 |
| — | `PYDOORS` heredoc tag renamed | `the shared doors generator could not be extracted from …` | 0 |
| — | `PYDOORS` does not parse | traceback in `ast.parse`, **pre-write** | 0 |
| — | the ceremony declares 5 kinds, not 6 | `the shared generator declares 5 kinds, not the six this banner describes` | 0 |
| — | a draft marker with no measurement | `the banner draft uses markers with no measurement: ['NO_SUCH_MARKER']` | 0 |
| — | `__MSGDIGEST__` used in the message draft | `which is measured FROM it — the message … cannot state its own digest` | 0 |
| — | banner does not open with its head | `the banner does not open with its own head: 'NOT-THE-HEAD **⟢ …'` | 0 |
| T1 | `## Now` duplicated in `fix_plan.md` | `the ## Now anchor occurs 2 times in fix_plan.md, not once` | 0 |
| T2 | a doors-README prose anchor reworded | `doors README anchor '## Counted here, with the definitions' occurs 0 times, not once` | 0 |
| T3 | an undeclared report already in the tree | `after this landing evidence/doors would hold undeclared file(s)` | 0 |
| T4 | an unplaceable report already in the tree | `after the copy evidence/doors would hold unclassifiable file(s): ['zzz-mystery.md']` | 0 |
| — | `fix_plan.md` read-only (`chmod 444`) | `… /fix_plan.md is not writable` | 0 |
| — | repo path is a **subdirectory** of a repo | `is not a repository ROOT (its root is …)` | 0 |
| — | repo path not a git repo / not a directory | `is not inside a git repository` · `is not a directory` | 0 |
| — | `SHA` unset / `HEAD != SHA` / tree dirty / not on main | `${SHA:?}` · `HEAD 68f5d7a != deadbee` · `the tree is not clean:` + porcelain · `not on main` | 0 |
| **G** | **dry run pointed at the FOUNDER (a STAND-IN, `FOUNDER=` sed to a clone)** | `a DRY RUN STILL WRITES … (same device and inode as …)` | 0 |
| G′ | the same stand-in reached **through a symlink** | same refusal — string differs, device+inode do not | 0 |
| G″ | the same stand-in reached **through `../`** | same refusal | 0 |
| — | `TMPDIR` relative / unwritable / nonexistent | **raw `mktemp: mkstemp failed …`, not a `REFUSE:` line** (N-a) | 0 |

**Post-write refusals reached: three, all in `PYDOORS` (§6).** No other refusal in
the whole battery fired after a byte was written.

---

## §6 — WHAT DRIVING FOUND

### F-1 (SERIOUS) — `PYANCHOR` proves the doors-README anchors' COUNTS and never their ORDER, and the shared generator splices before it looks

`PYDOORS` reads the README once (its L5) and then **mutates `s` twice**: L89 replaces
the whole span from `"called a *door*."` to the end of `"rather than from the
directory."`, and L95 replaces the span from `"## Counted here, with the
definitions"` to `"**A split that sums is not a check.**"`. The anchors of the
*second* splice, and the line-count pattern of L110, are looked up **in the mutated
string**. `PYANCHOR` (window L464–470) proves each anchor occurs **exactly once in
the untouched file** and nothing more. Counts are order-blind; the splices are not.

Three arms, each driven by committing the perturbation to the clone so the tree
stayed clean, re-filling and re-dooring against it, then running the window.
**All three reproduce identically on the tooling as it stands at my close.**

| arm | precondition | result |
|---|---|---|
| **a** | the counted section moved **inside** the `head…tail` span | `ValueError: substring not found` at `PYDOORS` line 91 — rc 1, **dirty 7, ZERO `REFUSE:` lines in the entire run** |
| **b** | the two sentences swapped so **`tail` precedes `head`** (both still occur once) | **`READY` — rc 0, dirty 8**, and the landed README is **silently corrupted** |
| **c** | the line-count sentence moved **inside** the `[a,b)` span | `REFUSE: the doors README line-count sentence matched 0 times, not once.` — **after the copy, dirty 7** |

Arm **a** is the exact signature B1's door refused this family for: PHASE 1 printed
`-- anchors: fix_plan ## Now once; doors README's 6 kinds, 4 prose anchors and both
counted sentences intact`, PHASE 2 wrote five reports plus `fix_plan` plus
`HANDOFF_LOG`, and the run died with a stack trace. A hand reading that sees a broken
script, not a refused landing, with the package already in the tree.

Arm **b** is worse than a crash. With `i > j`, `s[:i] + new_prose + s[j:]` duplicates
the span and raises nothing:

| | measured |
|---|---|
| landed README, clean landing (c1) | 12,671 B |
| landed README, arm **b** | **15,116 B** (+2,445) |
| `"called a *door*."` in the landed file | **2** occurrences (must be 1) |
| `"rather than from the directory."` | **2** occurrences (must be 1) |
| window verdict | **`READY — gate with:`**, dirty 8 |
| PHASE 3 | passed every check — `doors README says 55; the directory holds 55` |

PHASE 3's read-backs cannot see it: they check the dirty count, the copied bytes, the
sentinel, and the README's `**N files, measured …**` headline — and the headline is
correct. **The next landing's `PYANCHOR` would then refuse** (`anchor … occurs 2
times, not once`), so this window's green verdict blocks the following one on a file
this window corrupted.

The window's own header states the universal all three arms falsify: *"Every refusal
that can be decided from the staged bytes, the banner, the pins and the untouched
tree fires in PHASE 1."* The ordering **can** be decided from the untouched tree.

### F-2 (SERIOUS) — the banner and the commit message assert a two-way split that the same banner's own derived marker contradicts

Both drafts carry, once each (banner draft line 16, message draft line 7):

> *"The backlog is split by the landing whose work each report doored, and **this is
> the second of the two**."*

`two` is **typed**. Four paragraphs later the same banner **derives**:

> *"**9** door reports are staged under another evidence landing's package and absent
> from `main`"* — `banner-door-manifest2`, `banner-door-ruling`, `code-door-evidence2`,
> `code-door-manifest2`, `code-door-ruling`, `records-door-146`,
> `scripts-door-evidence2`, `scripts-door-manifest2`, `scripts-door-phase2`.

Those nine live in **three** sibling packages, which I walked: `evidence2/pkg` (2),
`evidence3/pkg` (6), `evidence5/pkg` (1). With this landing's own, that is **four
evidence landings**, not two. `build/evidence5/pkg` was created at **03:44**, ahead of
the 03:53 draft that still says "the two", and the maker's own **D4 names `evidence5`
by name**. B2's drafts carry the mirror sentence, *"this is the first of the two."*

**B3's fill has no `SPLITLANDINGS` marker** (`grep -c` = 0). **B1's fill already has
one** — `note("SPLITLANDINGS", len(SPLITS), …)` at its line 218 — and B1's door
measured it at **3**. So the campaign already owns the measurement this sentence
needs and this fill does not import it. This is the species of the cure landing's
F-13 and of B1's F-D: a typed numeral standing next to the measurement of itself, on
the wrong side of a split that grew.

**It is live in the coordinator's own render.** The `build/banner-evidence4.txt`
written at 04:27:24 contains the sentence, and so does `build/land-msg-evidence4.txt`
— which becomes the commit message.

### F-3 (SERIOUS) — the log entry that LANDS says the guard was driven over "all four reports"; the landing carries five

`PY2` (window line 555 at my close, 544 at my start) generates, into
`session/HANDOFF_LOG.md`:

> *"- **what this entry corrects** … The tree's own person-data guard was driven over
> **all four** reports and reds none of them, so this landing carries no dotted id and
> no redaction of any other kind."*

The guard was driven over **five**. The same entry, four bullets earlier, says *"A
FIFTH REPORT RIDES WITH THEM"* — so the landed record contradicts itself, and
understates the coverage of the one guard the bullet exists to vouch for. I confirmed
it in the entry as generated (`$ENTRY` line 32), not only in the source.

The DELTA's D2 claims *"A fifth report means the sentinel, the subject, three draft
paragraphs and the log entry were all describing a landing that no longer exists.
**Every one was changed, not left**."* The `what was done` bullet was changed; **this
one was not.** One word.

### F-4 (MINOR) — a duplicate pins line is silently resolved last-wins and never refused, and when it bites the message misdiagnoses

`PYPIN` builds `pinned[right] = left` in a loop. A repeated path silently overwrites.

| | result |
|---|---|
| the second pins line duplicated verbatim | **`READY`**, rc 0, dirty 8 |
| the same path pinned twice, **wrong digest first** | **`READY`**, rc 0, dirty 8 — the bad line is discarded in silence |
| the same path pinned twice, **wrong digest last** | `REFUSE: staged file(s) moved since the banner was filled: ['evidence/doors/banner-door-cure.md']` |

**It cannot smuggle bytes** — the doored banner is checked against the *actual*
digest, not the pinned one, so the binding holds. The defect is that a structurally
ill-formed pins file is accepted with no complaint, and in the one arm that does
refuse, the message blames a staged file that never moved and sends the hand to
re-fill and re-door a package that is fine. That is the I1 shape B1's door had
already named once.

### F-5 (MINOR) — the `EXIT` trap is installed after both `mktemp`s, so a failure of the second leaks the first

Lines 76–79: `LIST=$(mktemp …)`, `ENTRY=$(mktemp …)`, `PYDOORS_SRC=""`, `trap …`.
`PYDOORS_SRC` is pre-declared before the trap **because B1's F-B taught exactly this
lesson**; `LIST` and `ENTRY` were not given the same treatment.

Driven with an isolating control — the shipped window with **only** line 77's template
pointed at an unwritable path:

```
mktemp: mkstemp failed on /no/such/dir/evidence4-entry.XKRaFG: No such file or directory
  evidence4 temps in TMPDIR before=0 after=1
evidence4-list.yJbUq5
```

**One temporary left behind.** Pre-write and 0 dirty, so it fails safe; the leak is
the whole of it. On every one of the 52 real perturbations the trap held: **0
temporaries left, on every path, including the successes.**

### F-6 (MINOR) — the fill's symlink refusal inspects files only, and a symlinked DIRECTORY passes it

The fill's own comment (lines 53–55) states the rule: *"A SYMLINK, A `.DS_Store` OR A
BYTECODE FILE IS A REFUSAL, NOT A SILENT SKIP. B1's walk filtered them out of the list
it measured; a filtered file still sits in the package directory, and the next hand to
write a `cp -R` copies it in. Refuse instead."*

Its loop is `for f in fs` — files only. `os.walk` puts a symlinked directory in `dirs`
and does not descend it. Driven with a symlinked directory holding a smuggled report:

- **the fill returns rc 0 with no refusal**, and measures a package that omits it;
- the window refuses: `REFUSE: staged evidence/doors/sub is a symlink; a landing copies
  bytes, not links` — its `find "$A" -type f -o -type l` sees it.

So it fails safe, but the fill's stated universal is false one level up, in precisely
the `cp -R` scenario its own comment names.

### F-7 (MINOR) — the fill still calls this a four-report landing, twice

- line 4, the docstring: *"This landing (B3) carries DOOR REPORTS ONLY — **the cure
  landing's own four**."*
- line 143, the `DOTTED` comment: *"the repository's own `PHONE` pattern was driven
  over **all four** staged reports above."*

Both are build-only text that does not land, which is why this is MINOR and F-3 is
not. Both are still present at my close.

### Nits

- **N-a.** A `TMPDIR` that is relative, unwritable or missing exits with a raw
  `mktemp: mkstemp failed …` and no `REFUSE:` line. Pre-write, 0 dirty; cosmetic.
- **N-b.** `PYANCHOR`'s `RULES` (window L493–496) is still a **hand copy** while both
  the fill and `PYPKG` sed-extract them from the ceremony script. Measured: the six
  patterns and the six kind names are **identical** to the ceremony's today, so B1's
  N-i is true by inspection in the one place it survives rather than by construction.
- **N-c.** `MAKER-REPORT.md` §4's tooling digests and its `MSGDIGEST` predate the
  DELTA and are now stale by two further edits; the DELTA restates neither. The rest
  of the report supersedes itself explicitly and correctly.
- **N-d.** The `800,000`-byte cap is typed in both drafts rather than read from
  `main:tools/door.py`. Correct today — `MAX_DIFF_BYTES = 800_000`, verified.
- **N-e.** Large numbers render unformatted: `679877 bytes of records`, `911022 bytes
  between them`. Every neighbouring typed figure uses separators.
- **N-f.** `PYANCHOR`'s refusal reads *"the doors README's **the** line-count sentence
  matches 0 times"* — B1's N-b, the doubled article, carried unchanged.
- **N-g.** The fill reads `tools/session.py` from the **working tree** (`REPO`) while
  every other oracle is read from `main:`. The window is immune (it proves the tree
  clean and on `main` first); the fill is not, and it is the fill that runs against a
  checkout which may be on another branch.

### Not findings

- **One doored snapshot, not two.** This window has no `MSGDOORED`; the land message
  is bound through the banner's `MSGDIGEST`, and I drove it: changing the message body
  and re-snapshotting it together still refuses (`the doored banner does not carry the
  land message's digest`). The `build/land-msg-evidence4-as-doored.txt` named in my
  brief is read by nothing in this family — creating it is inert.
- **A declared-but-absent provenance row is not a refusal, by design.** The shipped
  provenance carries 64 rows for 55 files; **10** already name no file after this
  landing. A spurious row is indistinguishable from those ten. Driven: fill rc 0,
  window `READY`.
- **B2's package carries stale copies of B1's two reports** — staged
  `scripts-door-evidence2.md` is 48,769 B against a live 71,228 B, and
  `code-door-evidence2.md` 39,941 vs 39,939. **That is B2's landing, not B3's**, and
  B3's own five are byte-identical to their sources. Recorded so it is not lost.
- `nadds`-style backstops, `PHONEHITS 0` as a literal reached only when the loop
  found nothing: the loop is the binding.

---

## §7 — THE TOOLING MOVED WHILE I DROVE IT

Recorded plainly because a door that measured bytes nobody has is worth nothing:

| time | what changed |
|---|---|
| 04:23:58 | window: `NEVER_OPEN_SUBSTR` added to `PYSEAL` (3 hunks) |
| 04:24:32 | fill: `NEVER_OPEN_SUBSTR` + a dead `DOTTED` disclosure refusal (5 hunks) |
| 04:25:48 | both drafts: the wall sentence rewritten for both tuples |
| ~04:26 | `build/evidence3/doors/code-door-evidence3.md` and `build/evidence4/doors/code-door-evidence4.md` appear — `PENDING` moves 0 → **2**, correctly and by derivation |
| 04:27:24 | the coordinator runs the real ceremony in `build/` |

I re-synced, proved my scratch differs from the current files only in the `W`/`D`
lines (reverting reproduces `b22dfc41ddb41eab` and `8d15b8941910ecad` exactly), and
**re-drove the happy path and all seven findings against the current bytes.** Every
one reproduces. The `NEVER_OPEN_SUBSTR` cure is real and correct: `main`'s
`tools/session.py` line 591 is `walls = NEVER_OPEN + NEVER_OPEN_SUBSTR`, and the fill
and window now read both, refusing symmetrically if either regex fails.

---

## §8 — WHAT MUST CHANGE BEFORE THE WINDOW OPENS

1. **F-1.** In `PYANCHOR`, prove the ORDER the generator needs, not only the counts.
   The lazy and complete fix is four lines: copy `evidence/doors/` to a temp,
   run the already-extracted `"$PYDOORS_SRC"` against the copy in PHASE 1, and refuse
   on a non-zero rc — then no ordering PHASE 2 can meet is one PHASE 1 did not see.
   The narrow fix is three comparisons: `d.index(head) < d.index(tail)`, and both
   `"## Counted here…"` and the line-count sentence outside `[index(head),
   index(tail)+len(tail))`.
2. **F-2.** One marker. Port `SPLITLANDINGS` from `build/fill-banner-evidence.py`
   line 218 and let the sentence read the number, or delete "of the two". **The
   sentence is false as written and it lands in `fix_plan.md` and in the commit.**
3. **F-3.** One word: `all four reports` → `all five reports` in `PY2`. Better, render
   it from `len(pkg)` so the next report to join cannot leave it behind again.
4. **F-4.** Refuse a repeated path in `PYPIN`: `if right in pinned: sys.exit(...)`.
   One line.
5. **F-5.** `LIST=""; ENTRY=""; PYDOORS_SRC=""` then `trap`, then the two `mktemp`s —
   the shape already used for the third temporary.
6. **F-6.** The fill's walk should refuse a symlinked directory too: check `_d` as
   well as `fs`, or `os.walk(A, followlinks=False)` with an explicit `dirs` scan.
7. **F-7, N-a…N-g** — cosmetic or carried; none blocks the window.

Nothing in §8 touches the package, and none of items 3–7 changes the happy path's
numbers. Item 2 lengthens the banner by a few characters and moves `fix_plan +N`.

---

## ACCOUNTING

- **Objects driven:** 3 (the fill, the window, and the shared `PYDOORS` block
  sed-extracted and censused standalone), plus `PY2` sed-extracted and run standalone
  for the floor.
- **Exit sites censused:** **79** in the window — **PRE 4 / PHASE 1 70 / PHASE 2 0 /
  PHASE 3 5** — plus **10** write-phase terminations inside `PYDOORS` (7 `sys.exit`,
  3 raising `.index`). **Seven of the ten are genuinely pre-proven; three are not
  (F-1).**
- **Perturbations driven: 52. Fired pre-write at 0 dirty: 49.** Failed: **R12 and
  R12b** (duplicate pins, `READY`) and **F-1 arm b** (`READY` on a corrupted README).
  Reached a write-phase termination: **F-1 arms a and c** (7 paths written).
- **Markers re-derived: 10 of 10 by my own commands. Wrong markers: 0. Measured but
  unused: 0.**
- **Happy paths:** 3 fresh clones on the doored bytes + 1 on the current bytes, all
  `READY`, all dirty 8, deterministic but for a timestamp.
- **Cap:** **708,872 B** on the doored bytes (the maker's figure exactly), **709,147 B**
  on the current bytes; **no rename**; headroom 90,853 of 800,000.
- **Findings:** **3 SERIOUS** (F-1, F-2, F-3), **4 MINOR** (F-4…F-7), **7 nits**,
  3 recorded not-findings.
- **Founder's checkout** — `/Users/deepankerseth/Work/Libration AI Platform`:
  **at start** branch `door-the-door-no-longer-inlines-what-its-manifest-says-it-ex`,
  HEAD `b47aa3b7cba886606cd6cc63a4b7181a725f678f`, `main` `68f5d7a`, **dirty 0**;
  **at close** identical — same branch, same HEAD, same `main`, **dirty 0**. It was
  **cloned from and never run against**: every scratch copy of the window carries
  `D="${LIBRATION_REPO:-/nonexistent}"`, every run passed `LIBRATION_REPO` at a clone,
  and the founder-guard drives used a **stand-in** with `FOUNDER=` sed to a clone.
  Never stashed, nothing killed.
- **Real render files** — `banner-evidence4.txt`, `land-msg-evidence4.txt`,
  `evidence4-package-pins.txt`, `banner-evidence4-as-doored.txt`,
  `land-msg-evidence4-as-doored.txt`: **all five ABSENT at my start** (measured first
  thing). **At my close four are PRESENT and they are not mine**, on three
  independent proofs: (i) my scratch scripts carry
  `W="…/tmp/sdB3/campaign2"`, so no run of mine could write to `build/`; (ii) their
  mtime is **04:27:24** while my last fill ran at **04:28:24** into scratch, and their
  banner is `1a62adf913e7a7ff` against my `693868c29701a551`; (iii) **my ceremony
  always writes five, theirs wrote four** — `land-msg-evidence4-as-doored.txt` is
  present in my scratch and absent from `build/`. The pins file agrees byte for byte
  with mine (`d8a08f2b644f825a`), which is the cross-check that our two runs measured
  the same package. **I created no file in `build/` but this report.**
- **`__pycache__` census:** 59 directories and 528 `.pyc` under `build/` at my start;
  **59 and 528 at my close, `diff` of the two sorted listings EMPTY.** Nothing added,
  nothing removed.
- **`$TMPDIR`:** 0 `evidence4-*` temporaries at the close (the one leaked by the F-5
  isolating control was removed by me).
- **Package digest unmoved**; B1's, B2's and B4's files untouched; no wall opened, no
  key or person-datum printed, no model called, no GitHub post; worker **901**
  throughout, no other worker's container touched. **Scratch
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB3/` removed.**

The restructure is real and most of it holds: PHASE 2 carries no refusal of its own,
the ceremony script and all four provenance names are proven in PHASE 1, the trap
holds on every path I drove, `ast.parse` writes no bytecode, the three bindings each
refuse a state that passes every other guard, the founder guard defeats a symlink and
a `../`, the floor is measured for this entry, and the backlog markers now count over
the whole campaign — which I watched self-correct from 0 to 2 while I worked. **It is
refused for one hole and two false counts: a write-phase pre-proof that checks how
many times an anchor occurs and never where, which in one arm writes seven paths and
prints no refusal and in another reaches READY over a corrupted landed README; a
banner and commit message that type "the second of the two" over a derived nine
across three sibling packages; and a landed log entry that credits the person-data
guard with four reports out of five.** Four lines fix the first, one marker the
second, one word the third.

SCRIPTS REFUSED

---

# DELTA ROUND — 2026-09-11 05:33 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker `SPINE_TEST_WORKER=901`. Scratch
under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB3d/`, every copy's default
`D=` / `LIBRATION_REPO` sed to `/nonexistent`. **`main` has moved** — pull request 148
merged and `main` is **`4133a2b`**, not `68f5d7a`. The founder's checkout is on B1's
branch mid-gate (`evidence-the-verification-campaign-s-own-records-land-and-tw`, HEAD
`3c45d8e`); I cloned from it, checked my clones out on `main`, and never ran against it.
B1's five real render files were present at my start and at my close and I did not touch
them. Checker only; no wall opened, no model called, no render written in the real
`build/`.

**Identity, and the diff DRIVEN.** All five digests are the coordinator's, exactly:
fill `562c3279262a85d1` (434 → **564** lines), window `f4f206af44fbbaa0` (659 → **821**),
banner draft `c40087be628ee73a`, land draft `c3c4d50e427b87cf`, provenance
`daae31763eef0e41`. **Package unchanged** — five files, 679,877 B, the same five
`sha256` prefixes. I reverted my two `W`/`D` seds in each scratch script and hashed:
`562c3279262a85d1` and `f4f206af44fbbaa0`. **My copies differ from the originals in
those lines and nothing else.**

## D1 — F-1 (SERIOUS): **CURED.** All three arms refuse pre-write, and two mechanisms share the work

| arm | round-1 result | now |
|---|---|---|
| counted section moved **inside** `head…tail` | `ValueError`, **7 paths written, 0 `REFUSE:` lines** | `REFUSE: the doors README's anchors are out of order — the generator splices on the first pair and then indexes the second in the mutated string` — rc 1, **0 dirty, 0 temps** |
| `tail` transposed **before** `head` | **`READY`, dirty 8, README silently corrupted** (+2,445 B, two anchors doubled) | the same order refusal — rc 1, **0 dirty, 0 temps** |
| line-count sentence moved **inside** the `[a,b)` span | `REFUSE` in PHASE 2, **7 paths written** | `REFUSE: the doors README generator fails on a mirror of what PHASE 2 will see:` followed by the generator's own `REFUSE: the doors README line-count sentence matched 0 times, not once.` — rc 1, **0 dirty, 0 temps** |

Two different cures catch them and the division is the right one. `PYANCHOR`'s
`pos = [d.index(a) for a in ANCHORS]; if pos != sorted(pos)` catches the two arms that
are about order. The **pre-proof** catches the third, which is not — it is about a
pattern the generator looks for in text it has already rewritten, and no static check
short of running the generator would have modelled it.

**The pre-proof is the stronger of the two, and I checked its fidelity rather than its
description.** I rebuilt the mirror exactly as the window does — `mkdir`, copy
`$D/evidence/doors/*.md`, `git init`, `add -A`, `commit`, then `find "$A/evidence/doors"
-name '*.md' -exec cp` on top:

| | measured |
|---|---|
| `git ls-tree --name-only HEAD evidence/doors/` in the mirror vs the real tree's | **identical, 51 entries** |
| untracked in the mirror, by basename | **exactly the 5 staged reports** |
| the mirror's `README.md` vs the tree's before the run | **`cmp` identical** |

So `PYDOORS`'s `_tracked` and its `NEW` set are the same in the mirror as in the real
run, which is what makes the pre-proof's output comparable — and the happy path proves
it empirically: `PREDIGEST` `bc3d59f34614433b` equals the real run's, on both clones.

**The digest compare is live, not decorative.** Isolating control — the shipped window
with one line inserted that appends `<!-- nudged -->` to the real README between the
pre-proof and PHASE 2's generator run:

```
REFUSE: the re-derived doors README differs from the pre-proof's (bc3d59f34614433b);
        the package and the tree are written — inspect before re-running
```
dirty 8. That is a read-back and it is correctly placed after the write.

**All ten of `PYDOORS`'s write-phase terminations — 7 `sys.exit` and 3 raising
`.index` — are now pre-proven by running the generator itself on the exact input**,
which is the strongest form the pre-proof can take. Round 1 had eight of ten pre-proven
by inspection.

## D2 — F-2 (SERIOUS): **CURED.** No typed count, ordinal or fraction survives either render

Grepped over the filled `banner-evidence4.txt` and `land-msg-evidence4.txt`:

| string | banner | message |
|---|---|---|
| `second of the two` / `first of the two` / `of the split` | **0** | **0** |
| `more than half` | **0** | **0** |
| `1,276,550` / `Ten door reports` | **0** | **0** |

The banner now reads *"**This is the third of them** and carries **40.3 %** of those
bytes"*, both filled. **Every typed digit-run left in the two drafts, extracted with
the markers stripped (8 and 12 of them), is a constant or an identifier** — the
founder's ruling `3` of `2026-09-05`, the `800,000`-byte cap, pull request `147`,
`sha256`/`first 16`, `line 591`, and the trailer's `5.1`/`session_01…`. **None is a
measurement standing beside its own marker.**

**The five new markers, re-derived by my own walk over the real `build/`:**

| marker | fill | mine |
|---|---|---|
| `PKGSWITHDOORS` | 4 | **4** — `evidence2`, `evidence3`, `evidence4`, `evidence5` |
| `ORDINAL` | third | **third** — `evidence4` is 3rd of those four, sorted |
| `BACKLOGCOUNT` / `BACKLOGBYTES` | 15 / 1,688,986 | **15 / 1,688,986** |
| `SHARE` | 40.3 % | **679,877 / 1,688,986 = 40.25 %** |
| `SPLITCOUNT` / `SPLITBYTES` | 10 / 1,009,109 | **10 / 1,009,109** |
| `PENDING` | 5 | **5** — and correctly includes **this report** and `code-door-evidence4`, which the mechanism found without being told |
| `BYTEFORBYTE` | 5 | **5 of 5**, `cmp` against each live source |

The fill **refuses** if its own package holds no unlanded door report and if there are
more packages than ordinal words — a fifth package is a refusal, not a wrong word.

**H3's rule correction stands up to a walk.** The drafts now say the split is by what
was final when each package was staged and by what fits under the cap, *"not by a rule
that keeps one landing's own door reports together … the ruling landing's reports and
the manifest2 landing's each ride two different evidence landings."* Driven: ruling's
ride **`evidence2` + `evidence3`**; manifest2's ride **`evidence3` + `evidence5`**.
Both are two. The sentence is typed and true.

## D3 — F-3 (SERIOUS): **CURED at the root, not by one word**

`PY2` takes `$n` as its third argument and renders the numeral through a `WORDS` map:

| `n` | the bullet renders |
|---|---|
| 5 (this landing) | **`the person-data guard was driven over all five reports`** |
| 7 | `over all seven reports` |
| 99 | `REFUSE: this entry renders the package count as a word and has none for 99` |

**The bullet no longer holds a number of its own**, so the next report to join cannot
leave it behind. The false *"more than half of it"* is also gone from the entry (H2),
and the surviving claim — the cure block is the largest single block — I take as
measured by the maker and re-check only that no proportion is asserted: **none is.**

## D4 — THE FOUR MINORS: all four **CURED**, each driven

| | round 1 | now |
|---|---|---|
| **F-4** duplicate pins key | `READY`, rc 0, dirty 8 — last-wins, silent | `REFUSE: the pins name 'evidence/doors/banner-door-cure.md' twice — a malformed pins file`, **0 dirty**. Driven both ways: a verbatim duplicate and a duplicate with a wrong digest. The misdiagnosis is gone with it. |
| **F-5** trap after the two `mktemp`s | isolating control leaked **1** (`evidence4-list.yJbUq5`) | `LIST=""; ENTRY=""; PYDOORS_SRC=""; PRE=""` then `trap`, then the `mktemp`s. **Same isolating control, same unwritable second template: 0 temporaries left.** |
| **F-6** fill's symlink guard skipped directories | rc 0, silently omitted | `REFUSE: the staged package holds symlink(s): ['evidence/doors/sub'] — a landing copies bytes, not links`, driven with a symlinked directory holding a smuggled report |
| **F-7** the fill called it a four-report landing twice | 2 occurrences | **0.** Docstring: *"the cure landing's own, and one the campaign had never staged"*; comment: *"driven over every staged report above"* |

**N-a is cured too, and better than I asked.** `$TMPDIR` is now proved **absolute, a
directory and writable before the first `mktemp`** — which also closes a hazard I had
not named: the window has already `cd`'d into the repository, so a relative `$TMPDIR`
would have written its temporaries **inside the tree**. Four shapes driven:

```
REFUSE: TMPDIR reldir is not an absolute path; the temporaries would be written inside the repository
REFUSE: TMPDIR …/nowrite is not writable
REFUSE: TMPDIR …/no/such/dir is not a directory
REFUSE: TMPDIR …/afile is not a directory
```

**The founder guard now fails CLOSED.** A `stat` that cannot run prints `yes`, the
admit-refusal verdict. Driven on a **stand-in** (`FOUNDER=` sed to `/nonexistent/stand-in`;
the real checkout was never named in a run of mine): `REFUSE: a DRY RUN STILL WRITES…`,
0 dirty. Round 1's version printed `no` on an `OSError` and would have proceeded.

## D5 — THE HAPPY PATH, TWO FRESH CLONES OF `4133a2b`

| | c1 | c2 |
|---|---|---|
| window rc | **0** | **0** |
| dirty paths | **8** | **8** |
| `fix_plan` | **+110 −0** | +110 −0 |
| log entry | **471 words**, floor **465** | 471 |
| doors README | **55** — 28 door / 10 coordinator / 17 unestablished | same |
| pre-proof digest = real run's | **`bc3d59f34614433b`** | same |
| all copied files byte-identical | 5 of 5, the loop **counting its own iterations** | same |
| temporaries left | **0** | **0** |

Deterministic: `md5` of `fix_plan.md` and of `evidence/doors/README.md` identical across
both. **The floor, re-measured standalone** with `PY2` sed-extracted and `n = 5`:
**471 words against `FLOOR = 465`** — six words of headroom, and the old floor of 471
would have had none.

**The cap, the door's own expression**, on c1 with the whole window output committed:

```sh
git diff 4133a2b..HEAD -- . ':(exclude)evidence/captures/' | wc -c   ->  710230
```

**710,230 bytes — the maker's figure to the byte**, headroom **89,770** of 800,000.
`--name-status` gives **5 `A` and 3 `M`, no rename**. The typed cap is correct:
`main:tools/door.py` line 147 reads `MAX_DIFF_BYTES = 800_000`.

**My own wall counts, computed from `main`'s own two tuples:** 4 `NEVER_OPEN` + 2
`NEVER_OPEN_SUBSTR` = **6 spellings**; **`WALLQUOTES` 219** and **`WALLFILES` 5** —
both exactly the fill's. `WALLENVIRONNOTE`'s **6** `os.environ` occurrences are **all in
`code-door-model.md`**, which is what it says, and the note is derived rather than
typed. The framing is now true as counted.

## D6 — CENSUS DELTA, AND WHY PHASE 2 GAINED TWO

| | round 1 | now |
|---|---|---|
| total termination sites | 79 | **102** |
| PRE | 4 | **7** |
| PHASE 1 | 70 | **87** |
| **PHASE 2** | **0** | **2** |
| PHASE 3 | 5 | **6** |

**The two new PHASE-2 sites are not a regression, and I say so having looked at both.**
Line 743 is `[ "$copied" = "$n" ]` and line 783 is the README digest compare. Each reads
back the write it follows; neither can be decided before the write, which is the one
exemption the window's own header grants. **PHASE 2 still contains no check that could
have fired in PHASE 1** — which is the property round 1 refused this tooling for
failing.

## D7 — REGRESSION SWEEP, AND NOTHING NEW

Twelve of round 1's refusals re-driven on the cured window. **All twelve fire in
PHASE 1 at 0 dirty with 0 temporaries**, several with better messages:

| perturbation | result |
|---|---|
| a placeholder in the banner | `a placeholder survives in the banner or the land message` |
| a staged byte moved, **pins regenerated by hand** | `the doored banner does not carry `<name>` `<sha256[:16]>` for [...]` — now **anchored on the binding sentence** |
| the land message's body changed **and re-snapshotted** | `does not carry the land message's digest 481e6309b92a9291 **in its binding sentence**` |
| banner dated yesterday | `re-fill so the banner and the log entry share a day` |
| the `Claude-Session` trailer mangled in **both** copies | `the land message's last two lines are not its two trailers **in order**` |
| the sentinel removed from the banner | `PHASE 3 would have nothing to find` |
| `evidence/doors/README.md` read-only | `… is not writable` — **every destination**, not just `fix_plan.md` |
| the ceremony script missing | `… free-tree-window-ceremony.sh is missing` |
| a provenance file without `PROV_DOOR` | `does not define PROV_DOOR, which the shared doors generator reads` |
| a staged path already on `main` | `the pinned set is not the staged set` |
| duplicate pins line (×2 shapes) | `the pins name … twice — a malformed pins file` |
| symlinked directory in the package | fill: `holds symlink(s): ['evidence/doors/sub']` |

**No new finding of any severity.** Three residual nits, each verified correct today
rather than assumed:

- **N-h.** The drafts type *"line 591"* of `tools/session.py`. Verified against `main`
  at `4133a2b`: line 591 is exactly `walls = NEVER_OPEN + NEVER_OPEN_SUBSTR`. It is a
  line number in a landed banner and goes stale on any insertion above it.
- **N-d, carried.** The `800,000` cap is typed rather than read from `tools/door.py`;
  verified correct on the new `main`.
- **N-i.** *"each ride two different evidence landings"* types a `2` that my walk
  confirms; it moves if a package moves.

`PENDING 5` now names `banner-door-evidence2`, `code-door-evidence3`,
`code-door-evidence4`, `scripts-door-evidence3` and **`scripts-door-evidence4` — this
report**. A re-fill is due anyway: B1's window output is staged on the founder's
checkout, and when it merges `DOORSBEFORE` becomes 52 and every split marker moves. The
pins' `main  <sha40>` line forces that re-fill rather than leaving it to be remembered.

## ACCOUNTING — DELTA ROUND

- **Findings judged:** F-1 **CURED** (three arms, two mechanisms, mirror fidelity
  checked independently), F-2 **CURED**, F-3 **CURED at the root**, F-4/F-5/F-6/F-7 all
  **CURED**, N-a **CURED and widened**. **Failed to fire: 0.**
- **Perturbations driven this round: 27** — three F-1 arms, twelve regressions, four
  `TMPDIR` shapes, two duplicate-pins shapes, the symlinked directory, two isolating
  controls (the trap and the digest compare), the fail-closed founder guard, and two
  happy paths.
- **Markers re-derived by my own commands: 12 of 12, all agreeing**, including every new
  one. **Measured but unused: 0.**
- **Census:** 79 → **102**; PHASE 2's two new sites are both read-backs of the write.
- **Happy path:** two fresh clones of `4133a2b`, rc 0, dirty 8, 471 words / floor 465,
  `fix_plan +110 −0`, deterministic. **Cap 710,230**, no rename.
- **Custody.** Founder's checkout `evidence-the-verification-campaign-s-own-records-land-and-tw`,
  HEAD `3c45d8e`, `main` `4133a2b`, **dirty 0 at the start and at the close** — cloned
  from, never run against, never written; the guard drives used a stand-in path only.
  **B3's five render files absent at both ends**; **B1's five present and untouched at
  both ends**. `__pycache__` **59 dirs / 528 `.pyc`, unchanged**. `$TMPDIR` holds **0**
  `evidence4-*`. Package digest unmoved; all five copies still byte-identical to their
  sources. Worker 901 throughout; no wall opened, no model called, no GitHub post.
  **Scratch removed.**

The hole this door refused the tooling for is closed twice over: the anchors' order is
asserted where the counts always were, and the generator is now *run* in PHASE 1 against
a mirror whose tracked set, untracked set and README I verified are the real ones, with
its output's digest carried into PHASE 3. The two false counts are gone from the landed
text and neither can come back, because neither sentence holds a number any more — one
is a division and the other is a word looked up from the count PHASE 1 validated. The
four minors are cured, and the `$TMPDIR` cure closed a hazard I had not found: a
relative `$TMPDIR` would have written this window's temporaries inside the repository it
was about to declare clean.

SCRIPTS SAFE

---

## DELTA ROUND 2 — 2026-09-11 05:38 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker `SPINE_TEST_WORKER=901`, scratch
under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB3e/` with the default `D=` /
`LIBRATION_REPO` sed to `/nonexistent`. Founder's checkout on B1's branch, cloned from and
never run against. `main` `4133a2b`.

**Both digests, recorded.** `build/free-tree-window-evidence4.sh` is now **50,910 B,
`ac63616e4b518a4d`, 823 lines**; I doored **`f4f206af44fbbaa0`, 50,699 B, 821 lines** in the
delta round above. Everything else is **unmoved**: fill `562c3279262a85d1`, banner draft
`c40087be628ee73a`, land draft `c3c4d50e427b87cf`, provenance `daae31763eef0e41`, and the
package's five files at 679,877 B with the same five prefixes. My scratch copy reverts to
`ac63616e4b518a4d` on undoing my two `W`/`D` seds, so I judged the shipped bytes.

**I CANNOT BYTE-PROVE THE DIFF, AND I SAY SO RATHER THAN IMPLYING I DID.** In every previous
round I proved "exactly these spans moved" by reverting the claimed change and reproducing
the prior digest. **That is not available here:** `libration-campaign` is not a git
repository, no backup of the prior file exists, and I removed my own scratch at the close of
the last round. `f4f206af44fbbaa0` names an object nobody can now retrieve, so it neither
convicts nor acquits. **Four independent checks bound the change instead, and all four
hold:**

1. **The clause swap, by grep.** Every retired phrase is **absent** — `kept together and the
   backlog is split between` 0, `split between landings rather than within one` 0,
   `rides a landing of their own` 0, `whose work each report doored` 0 — and each new phrase
   occurs **exactly once**: `largest single block any one`, `kept together here rather than`,
   `NOT by a rule that keeps one landing`, `ruling landing's reports and the manifest2
   landing's each`, `ride two different evidence landings`. `FLOOR = 493`. **No other
   split-rule prose survives anywhere in the file** (`split by the landing` / `reports of one
   landing`: 0).
2. **The exit-site census is unchanged, to the site.** **102 termination sites — PRE 7 /
   PHASE 1 87 / PHASE 2 2 / PHASE 3 6** — identical to the figures I measured and doored on
   `f4f206af44fbbaa0`. **No refusal was added, removed or moved between phases**, which is
   what a prose-only edit must look like.
3. **Every hunk against B2's window, enumerated.** `free-tree-window-evidence3.sh`
   (`d11decc56bf29399`), which DELTA 5 did not touch, differs from B3's current window in
   **19 hunks and I classified all nineteen**: 9 landing path/name, 2 sentinel, 4 the PY2
   literal and `FLOOR`, and 4 landing-specific — the header line, `"$n"` passed to `PY2`, the
   `WORDS`/`NPKG` block (B3's own F-3 cure), and the `FLOOR` comment's `PREVIOUS ROUND` line.
   **There is no structural difference between the two windows.**
4. **An in-file witness to the state I doored.** That `PREVIOUS ROUND` line now reads
   *"the entry measured 471 against a floor of 465"* — **exactly the two figures I measured
   independently and recorded in the delta round above**, and B2's same line reads 404/398.
   The file testifies to the prior state my own measurement recorded, which is the closest
   thing to the retrievable object I do not have.

**The entry, measured standalone.** `PY2` sed-extracted and run against a clean clone of
`4133a2b` with `n = 5`:

```
-- log entry generated and checked (499 words), type `landing`; not yet written
independent count: 499          FLOOR = 493
```

**499 / 493 — the maker's figures, six words of headroom, re-measured for this entry.** The
old floor of 465 would indeed have passed 499; the point of moving it is that it would have
described the entry this one replaced, which is the 7b defect. The clause as it lands:

> *"…the largest single block any one landing's doors make up, which is why they were kept
> together here rather than divided between two packages. The backlog is split across
> evidence landings by what was final when each package was staged and by what fits under the
> cap the records door reads the whole diff against, NOT by a rule that keeps one landing's
> reports together: the ruling landing's reports and the manifest2 landing's each ride two
> different evidence landings."*

**That is the drafts' own rule, in the entry's own words, and my delta round already walked
it: ruling's reports ride `evidence2` + `evidence3`; manifest2's ride `evidence3` +
`evidence5`.** Both are two. The window is no longer the fourth place a retired rule lives.
The guard bullet still renders from the count — `all five reports`.

**Happy path, one fresh clone of `4133a2b`:** **rc 0**, **dirty 8**, log entry **499 words**,
`fix_plan` **+110 −0** (unchanged), doors README **55** — 28 door / 10 coordinator / 17
unestablished, pre-proof digest **`bc3d59f34614433b`** — **the same digest as the delta
round**, which is the direct evidence that the README generator and its mirror were not
touched, all 5 copied files byte-identical, **0 temporaries**.

**The cap:** `git diff 4133a2b..HEAD -- . ':(exclude)evidence/captures/' | wc -c` →
**710,427**, the maker's figure to the byte, **+197** on the delta round's 710,230, headroom
**89,573** of 800,000. Only `A` and `M`, **no rename**. The whole +197 is the entry:
`session/HANDOFF_LOG.md` is now `42 0` and `fix_plan.md` is unchanged at +110.

**Spot regressions, to confirm the prose edit changed no behaviour:** banner dated yesterday
→ `REFUSE: the banner is dated 2026-09-10 but today is 2026-09-11 — re-fill…`, **0 dirty**;
a duplicate pins line → `REFUSE: the pins name 'evidence/doors/banner-door-cure.md' twice — a
malformed pins file`, **0 dirty, 0 temporaries**. Both messages byte-for-byte what the delta
round recorded.

**No new finding of any severity.** The three residual nits stand unchanged (N-h the typed
`line 591`, N-d the typed `800,000` cap, N-i the typed `two`), each verified correct against
`main` at `4133a2b` in the round above.

**Accounting.** Founder's checkout `evidence-the-verification-campaign-s-own-records-land-and-tw`,
HEAD `3c45d8e`, `main` `4133a2b`, **dirty 0 at the start and the close** — cloned from, never
run against, never written. **B3's five render files absent at both ends; B1's five present
and untouched at both ends.** `__pycache__` 59 dirs / 528 `.pyc`, unchanged. `$TMPDIR` holds
0 `evidence4-*`. Package digest unmoved. Worker 901; no wall opened, no model called, no
GitHub post. **Scratch removed.**

The one clause that still asserted a rule this landing had retired is gone, the floor was
re-measured rather than carried, and nothing else about the window moved that I can detect by
census, by hunk-by-hunk comparison with its sibling, or by driving it.

SCRIPTS SAFE

---

## DELTA ROUND 3 — 2026-09-11 05:47 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker `SPINE_TEST_WORKER=901`, scratch
under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB3f/`, default `D=` /
`LIBRATION_REPO` sed to `/nonexistent`. Founder's checkout on B1's branch, cloned from and
never run against. `main` `4133a2b`.

**Digests, and the full sha256 this time so a later round has something to compare
against.** All four match the coordinator's:

| object | sha256 | bytes |
|---|---|---|
| `fill-banner-evidence4.py` | `52ceafd99e64be4aa1de5f24c2af46f17069dd7e5585da8623712151888a80a6` | 33,422 |
| `free-tree-window-evidence4.sh` | `ecab206652560e1b007d53ded6333145f1b327baea2f75fbefc9f538020e1f25` | **50,992** (was 50,910, **+82 B, +1 line**) |
| `banner-evidence4-draft.md` | `5ffacfd7d88ed6686dabacc25c33d3df91b0bf07a74baad2f7943c52c51f5bc1` | 6,690 |
| `land-msg-evidence4-draft.txt` | `6986122df676f6184e6981ac1ba47e676a09240a97d6213ebcf3cd06151515fe` | 5,921 |

`doors-provenance.py` `daae31763eef0e41` and the package's five files are **unchanged**.

**THE SAME RETRIEVABILITY LIMIT, FOR THE THIRD ROUND RUNNING.** I am asked to diff against
`ac63616e4b518a4d`; `libration-campaign` is not a git repository, no backup exists, and the
hard rules require me to remove my scratch at the close of each round, so that object is
gone the moment I finish. **I cannot revert-and-hash, and I will not write a sentence that
reads as though I did.** One line would end this for every future round —
`cp build/free-tree-window-evidence4.sh build/.doored/$(shasum -a 256 … | cut -c1-16)`
before each edit, or `git init` in `build/`. I raise it once and do not refuse over it.

**What moved in the window, established four ways.**

1. **The trap comment, read and checked against the code it describes.** It now says
   *"FOUR of them — `$LIST`, `$ENTRY`, `$PYDOORS_SRC` and the pre-proof directory `$PRE`"*,
   and the trap line is
   `trap 'rm -f "$LIST" "$ENTRY" "$PYDOORS_SRC"; [ -n "$PRE" ] && rm -rf "$PRE"' EXIT` —
   **exactly those four, and the fourth is a directory, which is why it needs `rm -rf` and
   its own test.** My delta round recorded the comment saying THREE while the trap already
   covered four; the count now matches the code.
2. **Driven, not read.** A refusal that fires **after** the pre-proof directory exists —
   the digest-compare control from Delta Round 2, `REFUSE: the re-derived doors README
   differs from the pre-proof's (bc3d59f34614433b)` — leaves **0 `evidence4-*` entries in
   `$TMPDIR`**, files and directory alike. (My first attempt at this refused earlier than
   intended because a perturbation of mine was still in place; I re-ran it clean rather than
   keep the result.)
3. **The exit-site census is unchanged, to the site: 102 — PRE 7 / PHASE 1 87 / PHASE 2 2 /
   PHASE 3 6**, identical to the two rounds above. A comment edit must look exactly like
   this.
4. **Every hunk against B2's window, enumerated: 19, and zero uncategorised** — 9 landing
   path/name, 2 sentinel, 4 PY2 literal/`FLOOR`, 1 header line, 2 the `$n`/`WORDS` cure,
   1 the `FLOOR` comment's `PREVIOUS ROUND` line. **The same 19 as Delta Round 2.** The trap
   comment does not appear as a hunk because B2's window carries the identical cure — which
   is itself evidence the edit was the shared comment and nothing local.

**The `PKGDIGEST` sentence is in the FILL, not the window** (`fill-banner-evidence4.py`
lines 463–471), and it makes a falsifiable claim, so I drove it rather than reading it:

> *"THE LINE ORDER OF THE FILE IS NOT BOUND: the window rebuilds this string from the pins
> it PARSED, sorted, so a pins file whose lines are reversed yields the same digest and
> reaches READY — a scripts door drove it. What it binds is the set."*

| perturbation | result |
|---|---|
| the pins' file lines **reversed** (the `main` line kept first) | **`READY`, rc 0, dirty 8** — exactly as the note says |
| one staged path **re-hashed** after the banner was doored | `REFUSE: staged file(s) moved since the banner was filled: ['evidence/doors/records-door-147.md']` — **0 dirty** |

**The note is accurate in both directions.** It documents a real weakness in plain words
instead of implying a strength the code does not have, which is the right way to carry a
property a door has driven.

**The renders.** The removed clause is gone and the derived marker is in:

| | banner | message |
|---|---|---|
| `does not exist yet` | **0** | **0** |
| `__SPLITLANDINGS__` in the draft | **1** | **1** |

`SPLITLANDINGS` measures **3**, and **my own walk gives the same three** — `evidence2`,
`evidence3`, `evidence5` are the sibling packages holding at least one unlanded door report.
The sentence renders as *"**10 door reports are staged under 3 other evidence landings'
packages** and absent from `main`"*, so the singular "package" that described a four-package
campaign is gone and the plural is derived rather than typed. (`SPLITCOUNT` is 10 this
round, up one: `records-door-148` joined a sibling package. Derived, so it moved on its own.)

**Happy path, one fresh clone of `4133a2b`:** **rc 0**, **dirty 8**, log entry **499 words**
against `FLOOR = 493` (both unchanged), doors README **55** — 28 door / 10 coordinator / 17
unestablished, pre-proof digest **`bc3d59f34614433b`** — **the same digest as both rounds
above**, which is the direct evidence the generator and its mirror were not touched again,
all five copied files byte-identical, **0 temporaries**. `fix_plan` is **+107 −0**, three
lines fewer than Delta Round 2's +110 — derived, and the arithmetic of a banner that lost
the *"does not exist yet"* clause.

**The cap:** `git diff 4133a2b..HEAD -- . ':(exclude)evidence/captures/' | wc -c` →
**710,246** — the maker's figure to the byte, **−181** on Delta Round 2's 710,427, headroom
**89,754** of 800,000. Only `A` and `M`, no rename.

**One guard I met by accident and then drove deliberately.** With a stray byte still on a
staged copy, the fill refused with a message neither of my earlier rounds had seen:
`REFUSE: records-door-147.md is not the bytes of its source …/cure/doors/records-door-147.md
— re-copy it`. That is `BYTEFORBYTE` refusing rather than merely reporting 5 of 5, and it
names the source path a hand would need. Driven again on purpose: same refusal, 0 dirty.

**No new finding of any severity.** The three residual nits stand unchanged and were
verified correct against `main` at `4133a2b` two rounds ago: **N-h** the typed `line 591`,
**N-d** the typed `800,000` cap, **N-i** the typed `two` in *"each ride two different
evidence landings"*. To them I add, as process rather than product, the retrievability note
above.

**Accounting.** Founder's checkout `evidence-the-verification-campaign-s-own-records-land-and-tw`,
HEAD `3c45d8e`, `main` `4133a2b`, **dirty 0 at the start and the close** — cloned from,
never run against, never written. **B3's five render files absent at both ends; B1's five
present and untouched at both ends.** `__pycache__` 59 dirs / 528 `.pyc`, unchanged.
`$TMPDIR` holds 0 `evidence4-*`. Package and provenance digests unmoved; the one staged file
I perturbed was restored and `cmp`s identical to the real package. Worker 901; no wall
opened, no model called, no GitHub post. **Scratch removed.**

The comment now counts the temporaries the trap actually removes, and I drove the fourth one
away on a refusal that reaches it; the marker that replaced a singular noun measures three
and three is what the campaign holds; the removed clause is gone from both renders; and the
one sentence that describes a weakness describes it correctly, which I checked by making the
weakness happen.

SCRIPTS SAFE

---

## DELTA ROUND 4 — 2026-09-11 06:16 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker `SPINE_TEST_WORKER=901`, scratch
under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB3g/`, default `D=` /
`LIBRATION_REPO` sed to `/nonexistent`. Founder's checkout is on **`main` `3e16142`, dirty
0** — cloned from, never run against. B2's four real render files present at both ends and
untouched.

**Digests, all four the coordinator's.** fill `918e880ba6e5a724` (34,455 B), window
`5c332b6ef53af9c7` (**51,438 B, 833 lines**; was `ecab206652560e1b`, 50,992 B, 824 —
**+446 B, +9 lines**), banner draft `c603d5f5f6ef50c8`, land draft `bf9fee90851877ca`.
Provenance `daae31763eef0e41` and the package's five files at 679,877 B **unchanged**. My
scratch reverts to both doored digests on undoing the `W`/`D` seds. **I again could not
revert-and-hash against `ecab206652560e1b` — fourth round, same reason** (no git, no backup,
scratch removed each round) — but this time the change is code rather than comment, and
§(3b) below proves it behaviourally, which is stronger than a diff.

**WHAT MOVED IN THE WINDOW.** `PYANCHOR` now sed-extracts the shared generator's **own
`WORDS` map and its own `kpat`**, the way `RULES` already was, and the hand-copied kinds
regex in `checks` is gone:

```python
wm = re.search(r"^WORDS = (\{.*?\})$", gen, re.M)      # REFUSE if absent
km = re.search(r'^kpat = re\.compile\(r"([^"]+)", re\.M\)$', gen, re.M)   # REFUSE if absent
if len(PAIRS) not in WORDS: sys.exit("REFUSE: the generator now has %d kinds …")
checks = [(KPAT, "the kinds sentence"), …]
```

**The census confirms the shape: 104 sites — PRE 7 / PHASE 1 89 / PHASE 2 2 / PHASE 3 6.**
Two more than the 102 I doored, **both in PHASE 1**, and they are exactly the two new
extraction refusals. PHASE 2 and PHASE 3 unmoved.

**(3) THE EXTRACTED PATTERN, DRIVEN FOUR WAYS — all pre-write at 0 dirty, 0 temporaries:**

| perturbation | result |
|---|---|
| **(3a)** the tree's README kinds sentence hand-edited to *"Six kinds are listed:"* | `REFUSE: the doors README's the kinds sentence matches 0 times, not once — the shared generator would refuse after the copy` |
| **(3b)** the **generator's own `kpat`** changed to `kinds live here:`, the tree's README left saying `are here:` | **`REFUSE`, same message.** **A hand copy would still have matched `are here:` and passed.** It refuses, so the window is reading the generator's pattern and not a copy of it |
| **(3c)** the generator's `WORDS` rewritten as `dict([...])` so the regex cannot lift it | `REFUSE: could not sed-extract WORDS from the shared generator` |
| **(3d)** the generator given three more kinds (9 in all) | `REFUSE: the shared generator declares 9 kinds, not the six this banner describes` (the fill, first) |

(3b) is the one that matters: it is the only test that distinguishes an extraction from a
hand copy that happens to agree, and it is the test B1's **N-i** asked for in its third and
last place. **N-i is closed.**

**(2) `WALLLINE` — derived, and refusing.** Both drafts carry `__WALLLINE__` and **zero
typed `591`**; the render's *"line 591"* is the marker's filled value, which I checked
against the clone: `591: walls = NEVER_OPEN + NEVER_OPEN_SUBSTR`. The locator refuses rather
than guessing when the line is not unique:

| perturbation | result |
|---|---|
| the enforcing line **duplicated** in `tools/session.py` | `REFUSE: tools/session.py enforces NEVER_OPEN + NEVER_OPEN_SUBSTR on 2 line(s), not one; the banner cites that line` |
| the enforcing line **removed** | the same refusal, `on 0 line(s)` |

**My round-1 nit N-h — a typed line number in a landed banner — is CURED.**

**(1) A FIFTH `NEVER_OPEN` WALL, added to a clone and committed.** Every wall count in the
render follows it:

| marker | on `main` | with a fifth wall |
|---|---|---|
| `NWALLS` | 4 | **5** |
| `NSUBSTR` | 2 | 2 |
| `NWALLTOTAL` | 6 | **7** |

The sentence renders *"…`py`'s **5** `NEVER_OPEN` names and its **2** `NEVER_OPEN_SUBSTR`
name substrings, the set that file's own line 591 enforces — appear inside 5 of these
reports"*, and `WALLENVIRONNOTE` renders *"the count is of the **7** wall spellings"*.
**Zero typed wall counts survive anywhere**: `six wall spellings` 0, `four NEVER_OPEN` 0,
`two NEVER_OPEN_SUBSTR` 0, in both renders. **Every typed digit-run left in the two drafts
(6 and 10, markers stripped) is a constant or an identifier** — ruling `3` of `2026-09-05`,
the `800,000` cap (verified: `main:tools/door.py` line 147 `MAX_DIFF_BYTES = 800_000`),
pull request `147`, `sha256`/`16`, the typed `two` of *"each ride two different evidence
landings"* (verified by walk: ruling → `evidence2` + `evidence3`, manifest2 → `evidence3` +
`evidence5`), and the trailer.

**THE RECIPE AGAINST THE WINDOW'S INPUTS — they match exactly.** The window's
readable-inputs loop proves **seven** paths: `$BANNER $MSG $PINS $DOORED $MSGDOORED $PROV
$CEREMONY`. The recipe names **the five an accountable hand produces** — three written by
the fill, two snapshotted after the banner door signs — and names `doors-provenance.py` and
`free-tree-window-ceremony.sh` separately as landed tooling already in place. Five plus two
is seven; nothing in the loop is unnamed and nothing named is absent. **`$MSGDOORED` is now
a proved input and `cmp`'d at line 152** — the gap my round-1 report recorded, where B3's
window read only the banner snapshot and the fifth render file was inert, is closed, and the
recipe's step 3 takes both snapshots.

**HAPPY PATH on `main` `3e16142`:** **rc 0**, **dirty 8**, doors README **57** — 30 door /
10 coordinator / 17 unestablished, log entry **499 words** against `FLOOR = 493`, pre-proof
digest `60584d38e01c6ab8` equal to the real run's, all five copied files byte-identical,
**0 temporaries**, `fix_plan +107 −0`.

**THE CAP — I MEASURE 710,409, NOT THE 710,384 STATED.** `git diff 3e16142..HEAD -- .
':(exclude)evidence/captures/' | wc -c` on a clone with the window output committed:
**710,409**, **+25** on the coordinator's figure, headroom **89,591** of 800,000. **The
cause is the markers working, not failing.** `PENDINGNAMES` and `SPLITNAMES` render into the
banner, and the campaign gained door reports while this round ran —
`evidence3/doors/banner-door-evidence3.md` at **06:12:28**, `scripts-door-evidence5.md`
06:04, `code-door-evidence5.md` 05:56, `records-door-149.md` 05:53. `PENDING` is **9** and
**my own walk over `build/*/doors/` gives the same nine names**. A figure derived from a
directory that is still growing is stale the moment it is quoted; both numbers are far under
the cap and a re-fill is due anyway on the day the window opens.

**TWO CORRECTIONS TO MY OWN CONDUCT THIS ROUND, BOTH CAUGHT BEFORE THEY REACHED THIS PAGE.**
My first fifth-wall run printed no marker lines at all; rather than write it up I re-ran it
with the full output, and only the corrected run — the one above — is reported. My first
(3a) reached `READY`, which would have been a finding: the helper I was using reset the
clone **after** the perturbation, so the window ran on an unedited README and the test tested
nothing. I rebuilt it to perturb, commit, then fill and door, and it refuses. **A door that
reports a broken test as a result is worse than one that runs no test**, and both of these
were mine.

**No new finding of any severity.** Of my three residual nits, **N-h is cured** by
`WALLLINE`; **N-d** (the typed `800,000` cap) and **N-i** (the typed `two`) stand, both
re-verified against `3e16142` this round. The retrievability note of Delta Round 3 stands
unchanged: four rounds in, nothing retains the bytes a later round is asked to diff against.

**Accounting.** Founder's checkout `main` `3e16142`, **dirty 0 at the start and the close**
— cloned from, never run against, never written. **B3's five render files absent at both
ends; B2's four present and untouched at both ends.** `__pycache__` 59 dirs / 528 `.pyc`,
unchanged. `$TMPDIR` holds 0 `evidence4-*`. Package and provenance digests unmoved. Every
perturbation was made in a clone or in my scratch copy of the ceremony script, and each was
restored and re-verified before the next. Worker 901; no wall opened, no model called, no
GitHub post. **Scratch removed.**

Every wall count the drafts quote is now read from the tuples that define it, the line
number they cite is located and refuses when it is not unique, and the generator's kinds
pattern is lifted from the generator — which I proved by changing the generator and watching
the window follow it onto a README a hand copy would have waved through.

### Closing note — the fill and both drafts moved again while I was signing

Measured at 06:17, after the drives above: `fill-banner-evidence4.py` is **`4ec44cd47c8c963b`**
(35,318 B, 593 lines; I doored `918e880ba6e5a724`, 34,455 B, at 06:14:23), and both drafts moved
too — banner draft 7,595 B at 06:17:13, land draft 6,779 B at 06:15:55. **`free-tree-window-evidence4.sh`
is still `5c332b6ef53af9c7`**, the bytes this round's headline claim is about, so §(3a)–(3d),
the census of 104 and the recipe check all stand on the object I judged.

**I re-checked every fill-side and draft-side conclusion against the new bytes rather than
leave them resting on digests that had moved. All five survive:** the `WALLLINE` locator and
its not-exactly-one refusal are present; `NWALLS`, `NSUBSTR` and `NWALLTOTAL` are all three
still derived; both drafts still carry `__WALLLINE__`; **typed `591`: 0 in each draft**;
**typed wall counts (`six wall spellings`, `four NEVER_OPEN`, `two NEVER_OPEN_SUBSTR`): 0 in
each draft**; and the `BYTEFORBYTE` refusal is still there. What I have *not* driven is
whatever else those three files gained after 06:14 — that is a later round's work, and I name
the boundary rather than let this verdict imply a coverage it does not have.

SCRIPTS SAFE

---

## DELTA ROUND 5 — 2026-09-11 06:28 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker `SPINE_TEST_WORKER=907`, scratch
under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB3h/`, default `D=` /
`LIBRATION_REPO` sed to `/nonexistent` and `LIBRATION_REPO` passed explicitly on every run.
Founder's checkout **`main` `3e16142`, dirty 0** — cloned from, never run against, never
written. Nothing under `build/` edited but this report. **This round judges the part I
named as a later round's work and did not judge: what the fill and both drafts gained
after 06:14.**

**Every digest I measure is the coordinator's**, and I quote what I measured:

| object | sha256[:16] | bytes |
|---|---|---|
| `build/fill-banner-evidence4.py` | `4ec44cd47c8c963b` | 35,318 (593 lines) |
| `build/banner-evidence4-draft.md` | `db3dee87a6a576dd` | 7,595 |
| `build/land-msg-evidence4-draft.txt` | `5aa4d16fc6c46d28` | 6,779 |
| `build/free-tree-window-evidence4.sh` | `5c332b6ef53af9c7` | 51,438 — **unchanged, the bytes I judged in Delta Round 4**, so that round's census of 104 (PRE 7 / P1 89 / P2 2 / P3 6) stands |
| `build/evidence4/MAKER-REPORT.md` | `1c4a53660a6468cb` | 60,573 |
| `build/doors-provenance.py` | `daae31763eef0e41` | 6,415 |

Package **unchanged**: five files, **679,877 B**, the same five prefixes. B3's five render
files **absent at both ends, by design** — I made my own in scratch from a clone at
`3e16142`.

**Happy path on `main` `3e16142`:** **rc 0**, **dirty 8**, doors README **57** — 30 door /
10 coordinator / 17 unestablished, log entry **499 words** against `FLOOR = 493`, pre-proof
digest `60584d38e01c6ab8` equal to the real run's, all five copied files byte-identical,
**0 temporaries**, `fix_plan +115 −0`.

### The cap, and the question asked: the delta is NOT the `PENDING` exclusion

`git diff 3e16142..HEAD -- . ':(exclude)evidence/captures/' | wc -c` → **711,053** — **the
maker's figure to the byte**, headroom 88,947. Against the **710,409** I measured last
round, **+644**, and it lands in exactly one file:

| path | last round | now |
|---|---|---|
| the five reports | 898 / 2989 / 1499 / 669 / 4684 | **identical** |
| `evidence/doors/README.md` | 8 / 8 | **identical** |
| `session/HANDOFF_LOG.md` | 42 / 0 | **identical** |
| `fix_plan.md` | 107 / 0 | **115 / 0** |

**The whole +644 is the banner, and the `PENDING` exclusion pushed the other way** — it
replaced a nine-name list with a clause, which *shortens* the banner. The increase is the
scoped-universals paragraph and the sentence naming the three written paths' write modes.
So: something else, and specifically the second cure, not the first.

### The four DELTA 9 claims, judged

| claim | verdict |
|---|---|
| `PENDING` / `PENDINGNAMES` exclude `build/evidence*/doors/`; **`PENDING 0`** | **TRUE, and my own walk agrees** — 0 with the exclusion, **9 without it**, and all nine are this family's own (`banner-door-evidence2/3`, `code-door-evidence3/4/5`, `records-door-149`, `scripts-door-evidence3/4/5` — including this report) |
| the drafts state the rule with no number | **TRUE as written.** For the excluded family the drafts give no count — *"are not counted anywhere … **by rule they ride the first landing of the buildout that follows**"*. `__PENDING__` still renders, but over the other population, and the sentence says so: *"Of every **OTHER** door report the campaign has written, **0** are on no landing's package"* |
| `16` not `sixteen` | **TRUE** — `sixteen` 0 and `first 16` 1, in **both** renders |
| the universals scoped, the three written paths named with their write mode | **TRUE IN THE BODY, FALSE IN THE HEADLINE** — see below |

**The rest, re-derived by my own walk rather than read:** `SPLITCOUNT` **8** / `SPLITBYTES`
**838,711** (mine: 8 / 838,711), `PKGSWITHDOORS` **3**, `ORDINAL` **second**,
`BACKLOGCOUNT` **13** / `BACKLOGBYTES` **1,518,588**, `SHARE` **44.8 %**, `BYTEFORBYTE`
**5**, `DOTTEDIDS` **0**, `DOORSBEFORE`/`DOORSAFTER` **52 / 57**. **Zero markers measured
and unused.** B1 has merged since my last round — `DOORSBEFORE` moved 50 → 52 and
`evidence2/pkg` left the split — and every one of these followed it without an edit.

### F-8 (MINOR) — the scoped universal was applied to the body and left in the headline

The banner's first line, verbatim:

> `**⟢ 2026-09-11 · THE CURE LANDING'S DOOR REPORTS AND A FIFTH NOBODY HAD PLACED ENTER THE RECORD, AND NOTHING LANDED IS EDITED.**`

Three sentences later the same banner discloses the truth, in bold:

> *"…`evidence/doors/README.md` is **rewritten in place** by the shared generator from the
> directory as it then stands."*

`evidence/doors/README.md` **is a landed file** — `git ls-tree main` lists it — and this
landing changes its content: **8 lines removed, 8 added**, measured on my own landed clone.
`fix_plan.md` and `session/HANDOFF_LOG.md` are landed files too and both are written. So
**"NOTHING LANDED IS EDITED" is false over the 8 written paths** — which is precisely the
finding B2's banner door made and precisely what this cure exists to close. The body was
scoped (*"no landed line is edited by any of **them**"*, *"Of the **5 staged paths** there
is no append and no edit"*); the headline was not, and the headline is the most prominent
line of a banner that lands in `fix_plan.md`.

**Nothing catches it:** `grep -c "NOTHING LANDED IS EDITED"` over the window is **0** — only
the sentinel phrase is pinned, and the offending clause sits *after* the comma that ends
it, so **the cure costs four words and cannot disturb the sentinel**. Suggested:
`…ENTER THE RECORD, AND NO LANDED LINE IS EDITED BY ANY OF THEM.` — the body's own wording,
already doored. The land message does not share the defect (`nothing landed is edited`: 0;
its subject carries no universal).

### F-9 (MINOR, latent) — the exclusion is by name prefix, and reaches one directory outside the family it names

The rule is `if not os.path.basename(os.path.dirname(d)).startswith("evidence")`. That
excludes five directories — and **`build/evidence/doors/` is the 2026-09-05 evidence
*migration*'s, not one of the evidence landings** the comment describes. Driven in scratch
with one declared, unlanded, unstaged report:

| where the identical file sits | `PENDING` |
|---|---|
| `build/model/doors/` | **1** |
| `build/evidence/doors/` | **0** |

**It hides nothing today** — I checked every one of the 15 `.md` in `build/evidence/doors/`
against `main` and all 15 are landed — so this is latent, not live. But it is the shape the
maker's own earlier round cured (*"blind by construction the moment a third package
exists"*), pointed at a different directory. **Cure: one character — `evidence[0-9]*`**,
which matches the four numbered landings and not the migration.

### N-j (NIT) — a sentence that begins in lower case, in the banner only

*"…so any number for them is stale before it is doored. **by rule they ride the first
landing of the buildout that follows**…"* — a full stop followed by a bolded lower-case
`by`. The land message capitalises the same clause (`BY RULE THEY RIDE…`), so the two
renders disagree and the banner is the one that reads as a splice. My scan for the shape
returns exactly this one instance in the banner and none in the message.

### Not findings

- **The "carried unedited excepts the two note lines and the dot" claim is not in B3's
  drafts at all** — `grep` for `unedited`, `except`, `note line`, `marked redaction` over
  both returns nothing. B3 needs no exception: `BYTEFORBYTE` is **5 of 5** and `DOTTEDIDS`
  **0**, both measured per file at fill time, and the paragraph says exactly that. That
  cure is B2's; the brief attributed it here.
- **One contaminated reading of my own, discarded.** My cap step commits the landing on the
  clone, which advances the clone's `main`; a fill I ran afterwards therefore refused with
  `this landing EDITS NOTHING; these staged paths already exist on main` and the renders I
  first read were the pre-commit ones. I reset the clone to `origin/main` and re-ran
  everything in this round from the clean state; **only the clean readings are reported.**

### Accounting

Founder's checkout `main` `3e16142`, **dirty 0 at the start and the close**, cloned from and
never run against. **B3's five render files absent at both ends.** `__pycache__` **59 dirs /
528 `.pyc`, unchanged** — I created none. `$TMPDIR` holds 0 `evidence4-*`. Package and
provenance digests unmoved; the window is the byte-identical object I judged last round.
Every perturbation was made in my scratch copy or a clone and restored before the next.
Worker **907**; the never-open set was never opened, no key or person-datum printed, no
model called, no GitHub post. **Scratch removed.**

The fill's new work is sound and every number in it re-derives against my own walk: the
volatile count is gone, the rule that replaces it is stated without a figure it cannot hold
still, the split and backlog markers followed B1's merge without an edit, and `16` agrees
with `16`. **I refuse on one clause: the universal this round's cure exists to scope is
still absolute in the banner's headline, three sentences before the same banner admits that
a landed README is rewritten in place.** Four words, outside the pinned sentinel, and the
wording to use is already doored in the body.

SCRIPTS REFUSED

---

## DELTA ROUND 6 — 2026-09-11 06:43 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker `SPINE_TEST_WORKER=911`, scratch
under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB3i/`, default `D=` sed to
`/nonexistent` and `LIBRATION_REPO` passed explicitly on every run. Founder's checkout
**`main` `3e16142`, dirty 0** — cloned from, never run against, never written. Nothing under
`build/` edited but this report. B3's five render files **absent at both ends, by design**;
I made my own in scratch from a clone at `3e16142`.

**Every digest is the coordinator's, and I quote what I measured:**

| object | sha256[:16] | bytes | vs what I judged |
|---|---|---|---|
| `build/fill-banner-evidence4.py` | `b13b9f78fa133a85` | 35,827 | was `4ec44cd47c8c963b`, 593 → **600 lines** |
| `build/free-tree-window-evidence4.sh` | `8d3223ff505b15e7` | 51,857 | was `5c332b6ef53af9c7`, 833 → **838 lines** |
| `build/banner-evidence4-draft.md` | `bc6c5771473d5c40` | 7,610 | was `db3dee87a6a576dd` |
| `build/land-msg-evidence4-draft.txt` | `5aa4d16fc6c46d28` | 6,779 | **unchanged** |
| `build/evidence4/MAKER-REPORT.md` | `c8ee4e8b2c64224b` | 67,061 | — |
| `build/doors-provenance.py` | `daae31763eef0e41` | 6,415 | **unchanged** |

Package **unchanged**: five files, **679,877 B**, the same five prefixes.

### The census, re-taken because the window moved

**104 termination sites — PRE 7 / PHASE 1 89 / PHASE 2 2 / PHASE 3 6.** Identical to the
figures I doored in Delta Rounds 4 and 5. **The `PY2` cure changed prose inside a string
literal and added no exit site**, which is what a cure of a false sentence should look like.

### F-8 — **CURED**, and read wrap-safe

The banner's first line now reads, verbatim:

> `**⟢ 2026-09-11 · THE CURE LANDING'S DOOR REPORTS AND A FIFTH NOBODY HAD PLACED ENTER THE RECORD, AND NO LANDED LINE IS EDITED BY ANY OF THEM.**`

**Counted after flattening all whitespace, because a line-by-line grep misses any phrase
that wrapped** — and it did: my first pass read `0` for the message render and that was a
wrap artefact, not a result.

| | `nothing landed is edited` | `no landed line is edited` |
|---|---|---|
| banner draft | **0** | 1 |
| message draft | **0** | 1 |
| window (`PY2` + sentinel) | **0** | 1 |
| fill | **0** | 0 |
| rendered banner | **0** | **2** (head clause and body) |
| rendered land message | **0** | **1** |
| the generated log entry | **0** | **2** |

**The entry's own universal was cured too, not just the banner's.** `PY2` sed-extracted and
run standalone against a clean clone of `3e16142` with `n = 5` renders:

> *"No landed line is edited by any of this: every path in the package is an addition, and a
> staged path that already existed on `main` refuses the window before a byte is copied. The
> three paths the window writes besides the package are the landing's own paperwork rather
> than additions — the banner is inserted at the top of `fix_plan.md`'s `## Now` and nothing
> there is removed, one entry is appended to this file, and `evidence/doors/README.md` is
> rewritten in place by the shared generator from the directory as it then stands."*

The banner's body says the same in its own words, naming each of the three by write mode.
**The clause I refused on is gone from every place the prose lives, and the sentinel is
untouched** — the census proves no exit site moved with it.

### F-9 — **CURED**, with an isolating control that separates the two predicates

The exclusion is now `re.fullmatch(r"evidence[0-9]+", …)` at the fill's line 464. I dropped
one identical declared, unlanded, unstaged ghost report into each directory in turn and ran
**both** the cured fill and a copy of it with only that one predicate reverted:

| ghost in | **cured fill** | pre-cure control (`startswith("evidence")`) |
|---|---|---|
| nowhere (control) | `PENDING 0` | `PENDING 0` |
| `build/evidence/doors/` — the 2026-09-05 **migration's** | **`PENDING 1`**, named `records-door-777` | **`PENDING 0` — hidden** |
| `build/model/doors/` | `PENDING 1`, named | `PENDING 1` |
| `build/evidence4/doors/` — a **numbered** landing's | **`PENDING 0`**, correctly excluded | `PENDING 0` |

**One row separates them, and it is the row the finding named.** The ghost and the
provenance row were removed afterwards and `doors-provenance.py` re-measures
`daae31763eef0e41`. **My own scoped walk over `build/*/doors/`, skipping only
`evidence[0-9]+`, gives `PENDING 0`** — the fill's figure.

### N-j — **CURED**

The banner draft carries `**By rule` (count 1). My scan for a full stop followed by a
lower-case word returns **none** in either render; the two renders now agree on the
capitalisation where before only the message did.

### The happy path on `main` `3e16142`

**rc 0**, **dirty 8**, doors README **57** — 30 door / 10 coordinator / 17 unestablished,
log entry **562 words** against `FLOOR = 556` (independently counted: **562**), pre-proof
digest **`60584d38e01c6ab8`** equal to the real run's **and unchanged from Delta Round 5**,
all five copied files byte-identical, **0 temporaries**, `fix_plan +116 −0`.

**The cap:** `git diff 3e16142..HEAD -- . ':(exclude)evidence/captures/' | wc -c` →
**711,455** — **the maker's figure to the byte**, headroom **88,545**. Against last round's
711,053, **+402**, and it is the longer entry: `session/HANDOFF_LOG.md` **42 → 47 lines**
and `fix_plan.md` **115 → 116**, with the five reports and the README numstat byte-identical.

### Nothing new

41 markers, **0 measured and unused**, 45 refusal sites in the fill. The residual typed
digit-runs in the two drafts are down to constants and identifiers only — the founder's
ruling `3` of `2026-09-05`, the `800,000` cap, the typed `2` of *"each ride two different
evidence landings"*, pull request `147`, `sha256`/`16`, and the trailer. **`591` is gone**,
replaced by `WALLLINE`, which closed N-h two rounds ago. **N-d** (the typed cap) and **N-i**
(the typed `two`) stand, both verified against `3e16142` in earlier rounds. The
retrievability note of Delta Round 3 stands: I could not revert-and-hash against
`5c332b6ef53af9c7` or `4ec44cd47c8c963b`, so the census, the wrap-safe counts and the
isolating control are what bound the change, not a diff.

**One correction of my own, caught before it reached this page.** My first F-8 pass read
the message render line by line and reported `no landed line is edited` as **0**. The
message is re-wrapped at 80 columns and the phrase had wrapped; flattened, it is **1**.
Only the wrap-safe counts are reported above.

### Accounting

Founder's checkout `main` `3e16142`, **dirty 0 at the start and the close**, cloned from and
never run against. **B3's five render files absent at both ends.** `__pycache__` under
`build/` **59 dirs / 528 `.pyc`, unchanged**; I created none anywhere and swept my scratch to
confirm. `$TMPDIR` holds 0 `evidence4-*`. Package and provenance digests unmoved, and the
one provenance row and one ghost file I added in scratch were removed and re-measured.
Worker **911**; the never-open set was never opened, no key or person-datum printed, no
model called, no GitHub post. **Scratch removed.**

All three of the findings I logged last round are closed, each by the narrowest change that
closes it: four words from the banner's own body for the head clause, one digit-requiring
pattern for the exclusion, one capital letter for the splice. The entry that lands carries
the scoped universal too, which is the place the previous cure stopped short of, and the
census shows the whole of it cost the window no refusal and gained it none.

SCRIPTS SAFE

---

## DELTA ROUND 7 — 2026-09-11 06:59 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker `SPINE_TEST_WORKER=913`, scratch
under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB3j/`, default `D=` sed to
`/nonexistent` and `LIBRATION_REPO` explicit on every run. Founder's checkout **`main`
`3e16142`, dirty 0** — cloned from, never run against, never written. Nothing under `build/`
edited but this report. B3's five renders **absent at both ends, by design**; mine were made
in scratch from a clone at `3e16142`.

| object | sha256[:16] | bytes | vs what I judged |
|---|---|---|---|
| `build/free-tree-window-evidence4.sh` | `8b64524a76a982b7` | 51,872 | was `8d3223ff505b15e7`; **838 lines, unchanged** |
| `build/land-msg-evidence4-draft.txt` | `6c98cf31c210dda9` | 6,801 | was `5aa4d16fc6c46d28` |
| `build/fill-banner-evidence4.py` | `b13b9f78fa133a85` | 35,827 | **unchanged** |
| `build/banner-evidence4-draft.md` | `bc6c5771473d5c40` | 7,610 | **unchanged** |
| `build/evidence4/MAKER-REPORT.md` | `985db890e19ba4a3` | 74,546 | — |
| `build/doors-provenance.py` | `daae31763eef0e41` | 6,415 | **unchanged** |

Package **unchanged**: five files, **679,877 B**.

### A CORRECTION TO MY OWN ROUND-6 EVIDENCE — I COUNTED THIS CLAUSE AND DID NOT READ IT

Delta Round 6 reported *"`no landed line is edited` … the generated entry **2**"* and treated
both as cured. **One of those two was unqualified** — *"…, no landed line is edited, and no
byte…"* between commas — and B4's door charged it in its own window as F-10 while I passed
it. **The mistake was methodological and I want it on the record, because it will recur
otherwise: the cured wording is a PREFIX of the uncured sentence.** `no landed line is
edited` matches inside `no landed line is edited by any of them`, so a plain count of the
cure cannot distinguish a cured occurrence from an uncured one — it reports the same number
either way. Counting is not reading. **The discriminator is a negative lookahead**, and it
is what I should have reached for the moment the cure's wording became a prefix of the
defect's:

```
no landed line is edited(?! by any of)
```

I also had the second warning and did not act on it: the clause is **split across `PY2`
literals**, so my per-line grep saw only one of the two. This round every count below is
taken over text with **adjacent string literals joined and all whitespace flattened**.

### DELTA 13 — **CURED**, measured with the discriminator

| target | **unqualified** | qualified | `nothing edited` | `nothing landed is edited` |
|---|---|---|---|---|
| the generated ENTRY (joined `PY2`) | **0** | 2 | 0 | 0 |
| the whole WINDOW source | **0** | 2 | 0 | 0 |
| banner draft | **0** | 2 | 0 | 0 |
| message draft | **0** | 1 | 0 | 0 |
| the FILL | **0** | 0 | 0 | 0 |
| rendered banner | **0** | 2 | 0 | 0 |
| rendered land message | **0** | 1 | 0 | 0 |

Both occurrences in the generated entry, printed in full rather than counted:

> *"**No landed line is edited by any of this**: every path in the package is an addition, and
> a staged path that already existed on `main` refuses the window before a byte is copied…"*
>
> *"**what this entry corrects** Nothing landed before this is reverted, **no landed line is
> edited by any of them**, and no byte of any carried report was changed."*

### DELTA 12 — **CURED**

The rendered land message reads *"…**NO LANDED LINE IS EDITED** by any of them. Of the 5
staged paths there is no append and no edit…"*, and the bare **`and nothing edited` is 0**.

### The sentence's second half, verified by my own walk

*"no byte of any carried report was changed"* — driven two independent ways, not read:

1. **Per-file `cmp` against the door's own file** under `build/*/doors/`, excluding this
   family's own directories: **5 of 5 byte-identical** — `banner-door-cure`, `code-door-cure`,
   `records-door-147`, `scripts-door-cure` against `build/cure/doors/`, and `code-door-model`
   against `build/model/doors/`.
2. **The one class of edit this fill can make.** My sweep for a middle dot between digits
   found **28** spans in the package, which at first reading sits oddly beside `DOTTEDIDS 0`.
   It does not: counted per file against the sources, they are **28 there too** —
   `code-door-cure` 1 and 1, `records-door-147` 27 and 27. **Every dotted span is the door's
   own content and none was introduced here**, which is what byte-identity already implies
   and what this confirms independently. `BYTEFORBYTE 5`, `DOTTEDIDS 0`. **No exception is
   needed and none is claimed.**

### The census, re-taken because the window moved

**104 termination sites — PRE 7 / PHASE 1 89 / PHASE 2 2 / PHASE 3 6**, identical to Delta
Rounds 4, 5 and 6. The cure changed prose inside a string literal and **added no exit site**.

### The floor and its provenance

`FLOOR = 560`; `PY2` sed-extracted and run standalone against a clean clone of `3e16142`
with `n = 5` prints **566 words**, and my independent count is **566** — six words of
headroom. The comment's sha is corrected: it now reads **`main at 3e16142`**, the commit the
measurement was taken on, where it had said `4133a2b`.

### The happy path on `main` `3e16142`

**rc 0**, **dirty 8**, doors README **57** — 30 door / 10 coordinator / 17 unestablished,
log entry **566 words** against 560, **`PENDING 0`**, pre-proof digest **`60584d38e01c6ab8`**
equal to the real run's and unchanged across three rounds, all five copied files
byte-identical, **0 temporaries**, `fix_plan +116 −0`.

**The cap:** `git diff 3e16142..HEAD -- . ':(exclude)evidence/captures/' | wc -c` →
**711,470** — **the maker's figure to the byte**, headroom **88,530**. Against Delta Round
6's 711,455, **+15**, and `session/HANDOFF_LOG.md` is still **47** lines and `fix_plan.md`
still **116**: the growth is the two added qualifiers inside existing lines, not new ones,
which is what a four-word prose cure should cost.

### Nothing new

No finding of any severity this round. **N-d** (the typed `800,000` cap) and **N-i** (the
typed `two` in *"each ride two different evidence landings"*) stand, both verified against
`3e16142` in earlier rounds; `591` remains gone via `WALLLINE`. The retrievability note of
Delta Round 3 stands — I could not revert-and-hash against `8d3223ff505b15e7`, so the
unchanged census, the literal-joined counts and the per-file walk are what bound this change.

### Accounting

Founder's checkout `main` `3e16142`, **dirty 0 at the start and the close**, cloned from and
never run against. **B3's five render files absent at both ends.** `__pycache__` under
`build/` **59 dirs / 528 `.pyc`, unchanged**; I created none and swept my scratch to confirm.
`$TMPDIR` holds 0 `evidence4-*`. Package and provenance digests unmoved. Worker **913**; the
never-open set was never opened, no key or person-datum printed, no model called, no GitHub
post. **Scratch removed.**

Both halves of the corrected sentence are now true and both are measured: the first because
every occurrence of the universal carries its qualifier in all seven places the prose lives,
the second because the five carried copies are byte-identical to the files their doors wrote
and the only edit this fill could make was made nowhere. **The finding I should have made at
round 6 was found by another door and is closed here; the reason I missed it — counting a
phrase that is a prefix of the sentence containing it — is recorded above so the next hand
uses the lookahead instead.**

### Correction to the accounting line above — the checkout went dirty at 06:57:59, and it is not mine

The Accounting paragraph says the founder's checkout was *"dirty 0 at the start and the
close"*. **That was true at my start and is false at my close, so I correct it rather than
leave it standing.** Measured after I signed: `main` `3e16142`, **dirty 9**.

The nine are **B2's window output, not mine**, on three independent grounds:

- **the paths are B2's package**, not B3's — `code-door-evidence2`, `code-door-manifest2`,
  `code-door-ruling`, `scripts-door-evidence2`, `scripts-door-manifest2`,
  `scripts-door-phase2`, which are the six `.md` of `build/evidence3/pkg`, plus
  `evidence/doors/README.md`, `fix_plan.md` and `session/HANDOFF_LOG.md`. **Not one of B3's
  five is among them**;
- **the count is B2's `EXPECTED_DIRTY`** — 9 = 6 + 3, where B3's is 8 = 5 + 3;
- **all nine carry the same mtime, 06:57:59**, one write; every run of mine was
  `LIBRATION_REPO=<clone>` against a clone under
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB3j/`, with the window's default `D=`
  sed to `/nonexistent`, and every scratch directory of mine is gone.

**`HEAD` and `main` are both still `3e16142`**, so nothing I measured this round moved: the
cap, the census, the counts and the happy path were all taken against that commit and stand.
B2 landing is also the event B3's own renders wait on — they are absent by design until it
merges — so this is the expected next step of the campaign, observed in passing and recorded
because my own accounting sentence would otherwise be wrong.

SCRIPTS SAFE

---

## DELTA ROUND 8 — 2026-09-11 08:00 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker `SPINE_TEST_WORKER=917`, scratch
under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB3k/`, default `D=` sed to
`/nonexistent` and `LIBRATION_REPO` explicit on every run. **B2 has merged: `main` is
`6d87a05`** and `evidence/doors/` holds **58** reports. Founder's checkout clean at that
commit, cloned from and never run against. **I did not touch the three real renders and
wrote no snapshot into `build/`** — the two snapshots my happy path needs were made in my
scratch copy only, and the real `build/` still holds **0** of them, which is right while a
banner door is reading the renders in parallel.

**The tooling is unmoved — confirmed by digest, all five:** fill `b13b9f78fa133a85`, window
`8b64524a76a982b7`, banner draft `bc6c5771473d5c40`, message draft `6c98cf31c210dda9`,
provenance `daae31763eef0e41`. Package unchanged: five files, **679,877 B**. My scratch
copies revert to the fill's and window's doored digests on undoing the `W`/`D` seds.

### The real renders — I reproduced all three byte for byte

Measured on disk, then re-made from my own fill against my own clone of `6d87a05`:

| file | on disk | my fill | bytes | |
|---|---|---|---|---|
| `build/banner-evidence4.txt` | `cf84debc69a06373` | `cf84debc69a06373` | 7,638 | **`cmp` identical** |
| `build/land-msg-evidence4.txt` | `b8e46e0675b45eff` | `b8e46e0675b45eff` | 7,015 | **identical** |
| `build/evidence4-package-pins.txt` | `3855dd46c6b368d3` | `3855dd46c6b368d3` | 550 | **identical** |

The pins' first line is `main  6d87a05070de63789001a7a8acd51c1a9d06afa1` and the file holds
**6 lines** — `main` plus the five package pins. The banner's own `MSGDIGEST` is
`b8e46e0675b45eff`, which **is** the land message's digest as I measure it, so the binding
the window checks is already closed in the bytes on disk.

### Every marker the brief named, against my own walk

| marker | the fill | **my own walk** |
|---|---|---|
| `DOORSBEFORE` / `DOORSAFTER` | 58 / 63 | **58 / 63** |
| `SPLITCOUNT` / `SPLITBYTES` | 2 / 111,790 | **2 / 111,790** — `banner-door-manifest2`, `records-door-148` |
| `SPLITLANDINGS` | 1 | **1** — `evidence5` alone |
| `BACKLOGCOUNT` / `BACKLOGBYTES` | 7 / 791,667 | **7 / 791,667** |
| `SHARE` | 85.9 % | **679,877 / 791,667 = 85.9 %** |
| `PKGSWITHDOORS` / `ORDINAL` | 2 / first | **2 / first** — holders sorted by name are `evidence4`, `evidence5` |
| `PENDING` | 0 | **0** |
| `PROVDOOR` / `PROVCOORD` / `PROVUNSET` | 36 / 10 / 17 | **sums to 63 = `DOORSAFTER`** |

**Zero markers measured and unused.** Every one of these moved because B2 landed, and every
one moved without an edit to the tooling — which is the property the derivation exists for.

### The happy path on `main` `6d87a05`

**rc 0**, **dirty 8**, log entry **566 words** against `FLOOR = 560`, **`PENDING 0`**, all
five copied files byte-identical, **0 temporaries**, `fix_plan +114 −0`.

**The doors README goes 58 → 63, and the split is `36 door / 10 coordinator / 17
unestablished`** — 36 + 10 + 17 = 63. Read back on the landed clone: the directory holds
**63** `.md` besides the README and the file's own headline says **`**63 files, measured
2026-09-11.**`**. The pre-proof digest is `f9bfdf666c0865b7` and the real run reproduced it.

### The cap on `6d87a05`, and why it moved

`git diff 6d87a05..HEAD -- . ':(exclude)evidence/captures/' | wc -c` → **711,578**, headroom
**88,422** of 800,000. On `3e16142` it was 711,470, so **+108**. Attributed per path:

| path | diff bytes |
|---|---|
| the five reports | 691,623 — **unchanged**, the package never moved |
| `fix_plan.md` | 8,444 (114 lines, was 116) |
| `evidence/doors/README.md` | 7,625 (8 / 8) |
| `session/HANDOFF_LOG.md` | 3,886 (47 lines) |
| **total** | **711,578** |

**The package contributes not one byte of the change.** The +108 is entirely the three
paperwork paths re-derived against a `main` that gained six reports: the README now counts
63 and splits 36/10/17 where it counted 57 and split 30/10/17, and the banner carries
`DOORSBEFORE 58`, `SPLITCOUNT 2`, `SHARE 85.9 %`, `ORDINAL first` and `BACKLOGCOUNT 7` where
it carried 52, 8, 44.8 %, second and 13. The banner is **two lines shorter** and still 108
bytes heavier in the diff, which is what a shorter list of longer numbers looks like.

### No typed figure in either render contradicts the new main

Every typed digit-run in the two renders, each checked against `6d87a05` rather than carried:

- **`800,000`** — `main:tools/door.py` reads `MAX_DIFF_BYTES = 800_000`. Verified.
- **`591`** — derived by `WALLLINE`, and `main:tools/session.py` line 591 is
  `walls = NEVER_OPEN + NEVER_OPEN_SUBSTR`. Verified on the new commit.
- **`147`** — the cure landing's merge, named once; unaffected by B2.
- **the typed `two`** in *"the ruling landing's reports and the manifest2 landing's each ride
  two different evidence landings"* — **re-walked on the new main, and it still holds**:
  ruling's rode `evidence2` + `evidence3`, manifest2's ride `evidence3` + `evidence5`. Two
  each. B1 and B2 merging does not change which landings carried them, so the sentence is
  about a fact that no merge can stale.
- **ruling `3` of `2026-09-05`**, `first 16`, and the trailer's `5.1` — constants.

*(My first pass reported this sentence absent from the renders. It is present in both; my
regex looked for `NOT by a rule` and the banner writes `**not** by a rule`. Corrected by
reading the span rather than trusting the pattern — and two other helpers of mine misfired
this round, an ordinal index and a per-path attribution run against an already-reset clone.
All three were re-run and only the corrected results are above.)*

### Accounting

Founder's checkout **`main` `6d87a05`, dirty 0 at the start and the close** — cloned from,
never run against, never written. **The three real renders are untouched**: re-measured at
the close as `cf84debc69a06373`, `b8e46e0675b45eff`, `3855dd46c6b368d3`, the digests I was
given. **No snapshot written into `build/`** — 0 present, mine were made in scratch.
`__pycache__` under `build/` **59 dirs / 528 `.pyc`, unchanged**; I created none and swept
my scratch to confirm. `$TMPDIR` holds 0 `evidence4-*`. Worker **917**; the never-open set
was never opened, no key or person-datum printed, no model called, no GitHub post. **Scratch
removed.**

The renders on disk are the ones this fill produces from this package against this `main` —
I re-made all three and they are byte-identical — every marker that had to move when B2
landed moved on its own and agrees with my own walk, the directory the README describes
holds the 63 it claims, the entry clears its floor by six words, and the whole landing
measures 711,578 against a cap of 800,000 with the package contributing exactly what it did
before. **The banner door reading these bytes in parallel is reading the same bytes I did.**

SCRIPTS SAFE
