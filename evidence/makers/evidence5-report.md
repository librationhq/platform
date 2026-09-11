# MAKER REPORT — landing B4, the FOURTH EVIDENCE landing

The last report of the backlog enters `evidence/doors/`: the manifest2 landing's own
banner door, whose bytes were still being written when B2 was staged. This landing also
**holds room for one report that does not exist yet** — that landing's records door,
written after its pull request merges — and holds it by a refusal rather than by a
comment.

The shared material lives in `build/evidence3/MAKER-REPORT.md` (B2's): the split rule, the
guard oracle, the perturbation battery, the custody accounting. `build/evidence4/MAKER-REPORT.md`
is B3's, and its `## DELTA` records the two marker fixes this landing forced.

Everything below is measured. The founder's checkout was never written to; every execution
ran in a clone under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bmaker2/`, worker id
889 throughout. Landing C's gate was running on the founder's checkout while this was
built; nothing here touched it.

---

## 1. WHAT B4 CARRIES

| file | bytes | lines | sha256 (first 16) | kind | provenance | copied from |
|---|---|---|---|---|---|---|
| `banner-door-manifest2.md` | 58,834 | **827** | **`27e051b130a4ee09`** | banner doors | `PROV_DOOR` | `build/manifest2/doors/` |

**Both of the coordinator's figures verified**: 827 lines and `27e051b130a4ee09`. `cmp`
against the source is byte-identical, and the staged `sha256` equals the source `sha256`
— **no byte was edited**. The basename is not on `main`.

This report's verdict is `BANNER REFUSED`. Carrying it does not re-open that refusal or
settle it; a refused verdict is as much a record as an approving one, and B2's §8a is
where the earlier decision to wait for these bytes is recorded, with the measurement that
made waiting the right call.

### The measured diff, by the door's own expression

Package applied to a clone of `main` at `68f5d7a`, the window run, the result committed:

```sh
git diff 68f5d7a..HEAD -- . ':(exclude)evidence/captures/' | wc -c
```

| | diff bytes | headroom to the 800,000 cap |
|---|---|---|
| **B4, whole window output** | **75,087** | **724,913** |

Package alone 59,878; the banner (+80 lines), the `HANDOFF_LOG` entry (+37 lines) and the
re-derived doors README (5 changed lines) account for the rest. `git diff --numstat`:

```
   5	5	evidence/doors/README.md
   827	0	evidence/doors/banner-door-manifest2.md
   80	0	fix_plan.md
   37	0	session/HANDOFF_LOG.md
```

**`main` has not moved: it is `68f5d7a`.** Landing C's gate ran on the founder's checkout
while this was built and has now committed — that checkout reads `HEAD b47aa3b, main
68f5d7a, dirty 0`, so C's landing commit exists and is not yet merged. **There is no
post-C base to measure against until it is.** When C merges, this landing must be
re-filled, and that is forced rather than remembered — the pins carry `main  <sha40>` and
the window refuses unless `git rev-parse main` equals it, and the banner must be dated the
day the window opens.

---

## 2. THE ROOM HELD OPEN, AND HOW IT IS HELD

The manifest2 landing's records door is written after that landing's pull request merges.
**Its number is not known and is not invented anywhere in this tooling.**

Every landing in this family refuses a **staged** report that is undeclared. This one also
refuses a **declared** report that is **absent**, because it is the landing that waits, and
a short package that lands quietly is worse than one that refuses. The whole mechanism is
one constant and two checks in `build/fill-banner-evidence5.py`:

```python
EXPECTED = ["banner-door-manifest2.md"]
AWAITED = None      # e.g. "records-door-148.md", once landing C's pull request has merged
if AWAITED:
    EXPECTED = sorted(EXPECTED + [AWAITED])
```

**`AWAITED` is the one knob.** Setting it puts the file in `EXPECTED`, and from that moment
the fill refuses until the file is both staged and declared. The room is held by a refusal,
not by a comment nobody re-reads.

**Driven, both directions, on a clone of `main` at `68f5d7a`:**

| drive | the refusal |
|---|---|
| a report staged that is not declared (`banner-door-ruling.md` dropped into the package) | `REFUSE: this landing carries report(s) it does not declare: ['banner-door-ruling.md'] — add them to EXPECTED, or they belong to another landing` |
| a report declared that is not staged (`AWAITED` named in a **scratch copy**, file absent) | `REFUSE: this landing declares report(s) it does not carry: [...] — stage them or clear AWAITED` |
| control, unperturbed | 0 refusals, fill completes |

The second drive used a scratch copy of the fill so that **no invented number ever entered
the shipped file**; `AWAITED` is `None` in `build/fill-banner-evidence5.py` as delivered.

The banner draft carries the marked one-line note the coordinator asked for, under **ROOM
HELD, AND HELD BY A REFUSAL**, rendered from the derived marker `AWAITEDNOTE`:

> the records door of the manifest2 landing, whose number is not known yet because its
> pull request has not merged

When the number is given, `AWAITEDNOTE` renders the file's name instead and no draft needs
editing.

---

## 3. THE GUARDS — GREEN WITH NO EDIT

Clone of `main` at `68f5d7a`, package applied and committed, `SPINE_TEST_WORKER=889`:

```
python3 -m unittest packages.spine.tests.test_pii packages.spine.tests.test_fictional_register
   Ran 26 tests in 20.914s
   OK
python3 -m unittest -k STALE_REFUSAL packages.spine.tests.test_corpus
   Ran 1 test in 0.253s
   OK
```

No id needed dotting; `DOTTEDIDS` is `0` and `DOTTEDNOTE` is `none`, both measurements —
the fill drives `main`'s own `PHONE` pattern over the staged report and would refuse on a
hit before it could report a zero.

| marker | value | how |
|---|---|---|
| `PHONEHITS` | 0 | `main`'s `PHONE` minus `ALLOWED_PHONE`, plus `FICTIONAL_LOCAL_PHONE`, driven |
| `PINNEDTRAILER` | 0 | occurrences of the address `_COMMIT_TRAILER` pins under `evidence/` |
| `STALEHITS` | 0 | either retired claim string, read from `test_corpus.py`'s own `stale` tuple |
| `WALLQUOTES` / `WALLFILES` | 0 / 0 | `NEVER_OPEN` names, read from `tools/session.py`'s tuple |
| `TOKENFILES` / `TOKENFILENAMES` | 0 / none | `__[A-Z][A-Z0-9_]*__` over the package |

---

## 4. THE TOOLING

| file | bytes | sha256 (first 16) |
|---|---|---|
| `build/fill-banner-evidence5.py` | 26,296 | `65755f1be0c73070` |
| `build/free-tree-window-evidence5.sh` | 38,987 | `0e3409e4849a0481` |
| `build/banner-evidence5-draft.md` | 4,948 | `97934046d754a290` |
| `build/land-msg-evidence5-draft.txt` | 4,373 | `275143e3c2534031` |
| `build/doors-provenance.py` (shared, appended) | 5,950 | `d33498d81f4aa951` |

### Derived from B3's, and here is the whole list

**`fill-banner-evidence5.py` — 14 substitutions, each asserted to apply exactly once:**
the docstring's opening and its "WHY THE `5`" and derivation paragraphs (1–3); the usage
block (4); `A` → `build/evidence5/pkg` (5); `SPLIT` → `build/evidence6/pkg` (6, later
removed entirely by the glob fix of D3 in B3's report); `DRAFT`, `OUT`, `MSG_DRAFT`,
`MSG_OUT`, `PINS` → their `evidence5` names (7–11); the `DOTTED` comment plus **the whole
`EXPECTED`/`AWAITED` block of §2, which is new to this landing and to no other** (12); the
`SPLITCOUNT` and `MSGDIGEST` note texts (13–14).

**`free-tree-window-evidence5.sh` — 16 substitutions:** the header block (1–4); `A`,
`BANNER`, `DOORED`, `MSG`, `PINS` (5–9); the three `mktemp` templates (10–12); the
PHASE-1 and PHASE-3 sentinel greps →
`THE MANIFEST2 LANDING'S BANNER DOOR ENTERS THE RECORD` (13–14); the capture filename
(15); the `PY2` log-entry literal (16).

`bash -n` passes; the only `evidence4` strings left are the two deliberate prose references
naming B3's window as the parent.

### The word floor, measured for THIS entry

`PY2` sed-extracted into a standalone file and run against a clean clone of `main` at
`68f5d7a`:

```
-- log entry generated and checked (422 words), type `landing`; not yet written
independent count: 422 words
```

`FLOOR = 416`. Inheriting B3's would have described a different literal. The comment says
in so many words that **this floor must be re-measured when the awaited records door is
named**, because the entry's last bullet changes then.

### Every marker, measured on `main` at `68f5d7a`

| marker | value | how |
|---|---|---|
| `ADDS` / `TOTALPATHS` | 1 / 4 | the package, plus `fix_plan.md`, `session/HANDOFF_LOG.md`, `evidence/doors/README.md` |
| `PKGBYTES` | 58,834 | `os.path.getsize`, summed |
| `PKGDIGESTS` | `` `banner-door-manifest2` `27e051b130a4ee09` `` | `sha256(...)[:16]` per staged file |
| `MAINSHA` | `68f5d7a` | `git rev-parse --short main` |
| `MSGDIGEST` | `42be1e998215a01c` | `sha256` of the rendered land message, taken **before** the banner is filled |
| `DOORSBEFORE` / `DOORSAFTER` | 50 / 51 | `main`'s `evidence/doors/` minus `README.md`, plus the package |
| `KINDSPLIT` | `1 banner door` | per-kind counts under `RULES` sed-extracted from the ceremony script |
| `PROVDOOR` / `PROVCOORD` / `PROVUNSET` | 24 / 10 / 17 | the provenance split over the after-set; **sums to 51 = `DOORSAFTER`**, asserted |
| `SPLITCOUNT` / `SPLITBYTES` | 13 / 1,532,065 | door reports staged under **every other** `build/evidence*/pkg` and absent from `main` |
| `PENDING` / `PENDINGNAMES` | **0** / none | every `.md` under `build/*/doors/` that is on no evidence package and not on `main` |
| `AWAITEDNOTE` | the sentence of §2 | the fill's own `AWAITED` knob; `None` renders the sentence that names no number |
| `LANDDATE` | 2026-09-11 | `datetime.date.today()`; the window refuses unless it equals `date +%F` |

Zero markers measured and left unused. (The first draft of this fill also measured an
`AWAITED` 0/1 count that no draft used; it was **removed** rather than left printing —
B1's door named that exact shape as F-8.)

**`PENDING 0` is the close this landing exists to reach.** Every door report the campaign
has written is now on a landing's package or on `main`. The only report still owed is one
that does not exist yet, and §2 is how its absence stays a refusal.

---

## 5. THE DRY RUNS

Two fresh clones of `main` at `68f5d7a`, `LIBRATION_DRYRUN=1`, `SHA=68f5d7a`, run from a
scratch copy of the window whose default `LIBRATION_REPO` was `sed`-replaced with
`/nonexistent`.

| clone | dirty | doors README | banner bindings | log entry | verdict |
|---|---|---|---|---|---|
| run 1 | **4** = 1 + 3 | 51 files, 24 door / 10 coordinator / 17 unestablished | all 1 file digest, main `68f5d7a`, message digest | 422 words | **READY** |
| run 2 | 4 | 51 files, 24/10/17 | same | 422 words | **READY** |

Both: `fix_plan: +80 -0`; the copied file byte-identical to the staged package;
`doors README says 51; the directory holds 51`.

The perturbation battery of **B2's §7** — seventeen drives, every refusal leaving the tree
byte-identical — applies here unchanged apart from the sentinel string, plus the two
declared-set drives of §2 above, which are this landing's own and exist in no other.

---

## 6. WHAT THIS LANDING DOES NOT CLAIM

It re-adjudicates nothing. The report is a record of what its door measured on the day it
was written, against the commit it names; carrying it into the repository makes it
retrievable, not correct. **It does not settle that report's `BANNER REFUSED`**, and it
makes no claim about the banner that verdict was given on. One report is still owed and
this landing does not carry it — the manifest2 landing's records door, which does not
exist yet and whose number is not invented here. **The door reports of this landing are
written after it and ride a later one**, on the same rule.

---

## 7. CUSTODY

Founder's checkout **`68f5d7a`, HEAD and `main`**, at the start and at the close. It is
dirty with four staged paths — `tools/door.py`, `packages/spine/tests/test_door_verdict.py`,
`fix_plan.md`, `session/HANDOFF_LOG.md` — which are landing C's gate, running while this
was built. **None of them is mine, and nothing here wrote to that tree.** No
`free-tree-window-*.sh` was ever run against it; every scratch copy had its default
`LIBRATION_REPO` `sed`-replaced with `/nonexistent` and every run passed
`LIBRATION_REPO=<clone>` explicitly. All twelve render files across the three landings
were removed after the rehearsals, so no banner sits in `build/` ahead of a banner door.
No `__pycache__` or `.pyc` created. The package holds no symlink, no `.DS_Store` and no
bytecode; the fill refuses each by name. B1's files untouched. `build/doors-provenance.py`
was appended to only — 62 → 64 entries, `code-door-model.md` and `banner-door-manifest2.md`,
both `PROV_DOOR` — and nothing was removed. Worker **889** throughout; no model called, no
GitHub post, no wall opened, no `git stash`, no `pkill`.

---

# DELTA 2 — 2026-09-11, B2's code door reached this landing too

`build/evidence3/doors/code-door-evidence3.md` doored B2 and its SERIOUS 3 applies to
tooling this landing shares. **Nothing above is edited; where a figure below disagrees, the
later one is the measurement.** The full round is in `build/evidence3/MAKER-REPORT.md`
DELTA 2.

| stated above | superseded by |
|---|---|
| `WALLQUOTES` / `WALLFILES` **0 / 0** | **2 / 1**, over the whole wall |
| tooling digests (§4) | the table below |
| diff **75,087** | **75,783** |

**SERIOUS 3 — the whole wall.** The fill and window read `NEVER_OPEN` (4 walls) and never
`NEVER_OPEN_SUBSTR` (`("DOSSIER", ".env")`), where `tools/session.py:591` enforces both.
Both now parse both, refuse if either regex fails or yields an empty list, and the window
prints `(4 walls, 2 name substrings)`. This landing's count goes from **0 in 0** to
**2 in 1** — a zero that was a subset, which is the worst kind of zero. Both occurrences
are inside `banner-door-manifest2.md`'s own hygiene sentence naming the walls that door
declares it did not open. **Zero point at a real walled file**, and no staged path is
behind a wall — the window proves that separately over all six and refuses on it.

**SERIOUS 1/2, ported as guards.** This package needs neither cure — its one copy is
byte-identical to its source and carries no dotted id — but both checks are in its fill:
the staged bytes must still equal the door's own file under `build/*/doors/` (naming the
strict-prefix case, which is how a copy of a still-growing report goes stale — it happened
twice to B2 inside one afternoon), and a dotted copy must carry the landed
`> *Landed copy, marked redaction: …*` note at line 3. `BYTEFORBYTE` counts the files
proven equal — **1 of 1** — and the banner states it rather than asserting "byte-for-byte".

**The declared-set mechanism of §2 is unchanged and re-driven.** `AWAITED` is still `None`;
a report staged but not declared refuses, and a report declared but not staged refuses.

**Re-driven.** `SPINE_TEST_WORKER=889 python3 -m unittest packages.spine.tests.test_pii
packages.spine.tests.test_fictional_register` → `Ran 26 tests in 20.593s` … `OK`;
`-k STALE_REFUSAL packages.spine.tests.test_corpus` → `Ran 1 test in 0.300s` … `OK`. A
fresh clone of `main` at `68f5d7a`: **READY, dirty 4 = 1 + 3**, doors README 51 files /
24 door / 10 coordinator / 17 unestablished, log entry 422 words, **diff 75,783 bytes**,
headroom **724,217**.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence5.py` | 29,994 | `85a7f0147a9ffbdd` |
| `build/free-tree-window-evidence5.sh` | 39,620 | `eb8a229f5095b4aa` |
| `build/banner-evidence5-draft.md` | 5,610 | `03b0806048d24705` |
| `build/land-msg-evidence5-draft.txt` | 5,010 | `fd80cd1e01936f01` |
| `build/doors-provenance.py` | 5,950 | `d33498d81f4aa951` |

Package unchanged: `banner-door-manifest2.md`, 58,834 bytes, `27e051b130a4ee09`. Founder's
checkout never written to — branch
`door-the-door-no-longer-inlines-what-its-manifest-says-it-ex`, `HEAD b47aa3b`,
`main`/`origin/main` `68f5d7a`. Worker 889; render files removed; B1's files untouched.

---

# DELTA 4 — 2026-09-11: the room this landing held is FILLED, and everything re-measured on `main` at `4133a2b`

A second maker took this over. **Nothing above this line is edited.** Where a figure below
disagrees with one above it, the later one is the measurement, and the SUPERSEDED INDEX at
the end names every figure that moved. The shared round — the pre-proof mechanism, the eleven
findings of B2's scripts door, the split proposal and the custody accounting — is in
`build/evidence3/MAKER-REPORT.md`'s `## DELTA 4`. This section gives what is B4's alone.

**`main` HAS MOVED, AND THAT IS THIS LANDING'S WHOLE STORY.** Pull request 148 merged.
`main` is **`4133a2b`**, which *is* that merge — and the records door of the manifest2
landing, the report this landing was staged holding room for, was written against it.
Everything here was re-driven on fresh clones of `4133a2b`, scratch
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bmaker3/`, worker **919**. The founder's
checkout was cloned from and never written to.

**A ROUND THIS REPORT NEVER RECORDED.** Between DELTA 2 and this section the previous maker
ran one more round — the derived `BACKLOGCOUNT`, `BACKLOGBYTES`, `SHARE`, `PKGSWITHDOORS`,
`ORDINAL` and `WALLENVIRONNOTE` markers — and wrote its `## DELTA 3` only into
`build/evidence4/MAKER-REPORT.md`. Its artifacts (fill `24d2356cfdbc17ec`, banner draft
`397f4a346d02c293`, message draft `df1e7c4218fb81a4`, window `eb8a229f5095b4aa`) are the
baseline this section starts from; §4's digests are two rounds behind.

## J1. `records-door-148.md` IS STAGED, DECLARED AND CARRIED

| | |
|---|---|
| source | `build/manifest2/doors/records-door-148.md` |
| bytes | **52,956** |
| lines | 750 |
| `sha256` (first 16) | **`b3a93dec485a5229`** — **unchanged in the staged copy**; `cmp` against the source is byte-identical and no byte was edited |
| last line | **`RECORDS SAFE`** |
| its subject | *"Records door — pull request #148, 'the door's manifest fix' (landing C)"*, judged against head `b47aa3b…` and base `main` at `68f5d7a…` |
| kind | **records doors**, under the shared generator's own extracted prefix rules |
| provenance | **`PROV_DOOR`**, appended to `build/doors-provenance.py` |
| on `main`? | no — `git ls-tree --name-only main evidence/doors/` does not list it |

**The provenance row was appended, and the comment that held the room open was left
standing.** `build/doors-provenance.py`'s last block said the room was *"STILL EMPTY … the
number is not invented here."* That comment was **true when it was written**, so it is not
edited: the new block opens by saying the room is now filled and gives the row beneath it.
The original 5,950 bytes up to the file's closing brace are a **byte prefix** of the new
6,415 — proven, not asserted. `PROVENANCE` holds **65** entries.

**`AWAITED` is no longer `None`.** The one knob now reads `"records-door-148.md"`, with the
reason in its own comment: the merge that produced the report exists, so the name is
**measured rather than invented**. The mechanism is unchanged and was re-driven **both ways**:

| drive | result |
|---|---|
| a report staged that is not declared (`banner-door-ruling.md` dropped into the package) | `REFUSE: this landing carries report(s) it does not declare: ['banner-door-ruling.md'] — add them to EXPECTED, or they belong to another landing` — fill rc 1, **dirty 0** |
| a report declared that is not staged (`AWAITED` set to `records-door-149.md` in a **scratch copy**, file absent) | `REFUSE: this landing declares report(s) it does not carry: ['records-door-149.md'] — stage them or clear AWAITED` — fill rc 1, **dirty 0** |
| control | fill completes, 0 refusals |

The second drive used a scratch copy so **no invented number ever entered the shipped file**.

## J2. THE DRAFTS, THE SENTINEL AND THE LOG ENTRY, ALL REWRITTEN FOR TWO REPORTS

A second report means the whole landing described something that no longer exists. Every
place was changed, not left:

- **the sentinel**, in the window's PHASE-1 grep and its PHASE-3 wrap-safe read-back:
  `THE MANIFEST2 LANDING'S BANNER DOOR ENTERS THE RECORD` →
  **`THE MANIFEST2 LANDING'S REMAINING DOOR REPORTS ENTER THE RECORD`** — count-free, and
  true: that landing's four reports are its code and scripts doors (on B2) and these two;
- **the land-message subject**: *"evidence: the manifest2 landing's remaining door reports
  enter the record"* — 72 characters, inside the fill's own 80-column refusal;
- **the banner's `THE REPORT` section** became `THE REPORTS`, and every singular that
  followed it — the provenance sentence, the guards sentence, the copy sentence, the
  not-claimed sentence — was made plural or reworded;
- **`ROOM HELD, AND HELD BY A REFUSAL`** became **`THE ROOM THIS LANDING HELD, AND THE FILE
  THAT FILLED IT`**, which says that the room was held by a refusal rather than a comment,
  that the mechanism is unchanged, and that no number was ever invented while it was open;
- **the not-claimed paragraph** now says that one of the two is a `BANNER REFUSED` this
  landing does not settle and the other closes on `RECORDS SAFE`, and that both are carried
  on the same footing;
- **the log entry** was rewritten across all three of its bullets, and its guard-coverage
  bullet is now rendered from `$n` through a `WORDS` map — the cure B3's scripts door forced
  on its sibling, ported here so the same bullet cannot go stale again;
- **two grammar breaks** the previous round left — `"…in the shared provenance meanwhile And"`
  in both drafts — were closed.

**The word floor was re-measured, not carried.** `PY2` sed-extracted into a standalone file
and run against a clean clone of `4133a2b` with `n = 2`:

```
-- log entry generated and checked (493 words), type `landing`; not yet written
independent count: 493
```

`FLOOR = 487`. It was 416 for the one-report entry. **A floor left at 416 would have
described the entry this one replaces and passed anything** — the defect B1's door named at
7b, and the §4 comment above said in so many words that this floor must be re-measured when
the awaited records door was named. It was.

## J3. THE SPLIT RULE THIS LANDING ASSERTED IS NOT THE RULE IN FORCE

B2's scripts door (F-7) and B3's code door (SERIOUS 2b) both recorded it. This landing is the
clearest case: it carries **two of the manifest2 landing's four**, while the other two ride
B2. Both drafts now say the split is by what was final when each package was staged and by
what fits under the cap, **not** by a rule that keeps one landing's reports together — and
they name this landing as one of the two cases.

## J4. THE WINDOW'S AND FILL'S CURES, SHARED WITH B2 AND B3

Fourteen window cures and three fill cures went in; they are tabulated with their drives in
`build/evidence3/MAKER-REPORT.md` DELTA 4 §G1–G3. In one line: the **PHASE-1 pre-proof** that
runs the extracted doors generator against a mirror of the after-state and binds its README
digest into PHASE 3; the **anchor ORDER** check; `RULES`/`KINDS` **extracted** from the shared
generator; `$copied` compared with `$n` and a read-back that **counts its own iterations**;
writability of **every destination**; a **duplicate pins** refusal; the bindings **anchored on
their own sentences** plus a fourth over the pins file as a whole; `$MSGDOORED` as a proved,
`cmp`'d input; the splice guard on **both** renders; exactly **one ⟢-date**; `$TMPDIR` proved
absolute, a directory and writable; the **trap before the first `mktemp`**; the trailers in
**order**; the founder guard failing **closed**; and, in the fill, a symlinked **directory**
refused, the landed-note precedent **derived**, and a `PKGDIGEST` marker.

**This landing's own pre-proof run**, on the happy path:

```
-- pre-proof: the doors README re-derives on a mirror of the after-state, its four anchors
   once each and in order (digest bda910ed4e69d353); -- doors README re-derived: 52 files,
   25 door / 10 coordinator / 17 unestablished
```

and PHASE 3's compare against that digest passed.

## J5. EVERY MARKER, RE-DERIVED ON `4133a2b`

| marker | B4 |
|---|---|
| `ADDS` / `TOTALPATHS` | **2** / **5** |
| `PKGBYTES` | **111,790** |
| `PKGDIGEST` | `84722e2d296d8fc3` |
| `MSGDIGEST` | `1189d24abea0b99c` |
| `MAINSHA` | **`4133a2b`** |
| `DOORSBEFORE` / `DOORSAFTER` | 50 / **52** |
| `KINDSPLIT` | **1 records door and 1 banner door** |
| `PROVDOOR` / `PROVCOORD` / `PROVUNSET` | **25** / 10 / 17 — sums to 52 |
| `BYTEFORBYTE` | **2 of 2** |
| `AWAITEDNOTE` | **`records-door-148`** |
| `DOTTEDIDS` / `DOTTEDNOTE` | 0 / none — measurements, not omissions |
| `PHONEHITS` / `PINNEDTRAILER` / `STALEHITS` | 0 / **2** / 0 |
| `WALLQUOTES` / `WALLFILES` | **6** / **2** |
| `TOKENFILES` | 0 |
| `BACKLOGCOUNT` / `BACKLOGBYTES` / `SHARE` / `PKGSWITHDOORS` / `ORDINAL` | 15 / 1,688,986 / **6.6 %** / 4 / fourth |
| `SPLITCOUNT` / `SPLITBYTES` | **13** / 1,577,196 |
| `PENDING` | **5** |
| `LANDDATE` | 2026-09-11 |

**Zero markers measured and unused.** Both carried copies are byte-identical to their live
sources, re-checked at 05:12.

## J6. THE GUARDS AND THE HAPPY PATH

Clone of `main` at `4133a2b`, both reports applied and the window's output committed,
`SPINE_TEST_WORKER=919`:

```
python3 -m unittest packages.spine.tests.test_pii packages.spine.tests.test_fictional_register
   Ran 26 tests in 22.045s
   OK
python3 -m unittest -k STALE_REFUSAL packages.spine.tests.test_corpus
   Ran 1 test in 0.406s
   OK
```

**`records-door-148.md` was screened by the guards on its own account**, not carried on the
old package's green: `PHONEHITS 0` over both files by `main`'s own `PHONE` pattern; the
`PINNEDTRAILER` count rose 0 → **2**, which is the one address the guard already pins under
`evidence/`, and every other address would red; `STALEHITS 0` for either retired claim string
read from `test_corpus.py`'s own tuple; `WALLQUOTES` rose 0 → 6 across two files, all inside
hygiene sentences naming what a door declares it did not open, none a reference to a real
walled file; no staged path is behind any of the six walls, which `PYSEAL` proves separately
and refuses on.

Fresh clones, `LIBRATION_DRYRUN=1 SHA=4133a2b`, the window run from a scratch copy whose
default `LIBRATION_REPO` was `sed`-replaced with `/nonexistent`:

**READY — rc 0, dirty 5 = 2 + 3**, doors README **52 files / 25 door / 10 coordinator / 17
unestablished**, log entry **493 words** against a floor of 487, `fix_plan +110 −0`, both
copied files byte-identical to the staged package, 0 temporaries.

**The cap, by the door's own expression:**

```sh
git diff 4133a2b..HEAD -- . ':(exclude)evidence/captures/' | wc -c   ->  132153
```

**132,153 bytes — headroom 667,847.** Only `A` and `M`, no rename.

**A re-fill is coming.** The founder's checkout went dirty at 05:0x with 44 staged paths,
which is **B1's own window output**. When it merges, `evidence/doors/` gains two files on
`main`, `DOORSBEFORE` becomes 52 and every split marker moves. All derived; forced by the
pins' `main  <sha40>` line rather than remembered.

## J7. THE ARTIFACTS AFTER THIS ROUND

| file | bytes | sha256[:16] | change |
|---|---|---|---|
| `build/free-tree-window-evidence5.sh` | 50,708 | **`e61acd8c1b6a5052`** | +244 −87 over 20 hunks, 665 → 823 lines |
| `build/fill-banner-evidence5.py` | 35,316 | **`2a9fa8f7533348e5`** | +30 −5 over 4 hunks, 577 → 602 lines |
| `build/banner-evidence5-draft.md` | 7,080 | **`ed51ba57f462eaeb`** | +46 −31, 80 → 95 lines |
| `build/land-msg-evidence5-draft.txt` | 6,368 | **`47548da0eb1a5c3f`** | +35 −24, 69 → 80 lines |
| `build/doors-provenance.py` | 6,415 | **`daae31763eef0e41`** | +6 −0, appended only |

Package, both files:

| file | bytes | sha256[:16] |
|---|---|---|
| `banner-door-manifest2.md` | 58,834 | `27e051b130a4ee09` |
| **`records-door-148.md`** | **52,956** | **`b3a93dec485a5229`** |
| **total** | **111,790** | |

## J8. WHAT IS STILL OWED, AND WHAT THIS LANDING NOW CLAIMS

**`PENDING` is 5, not 0, and that is the marker working.** The five are the door reports
written after the packages were staged: this campaign's own B2 and B3 rounds (`code-door-evidence3`,
`scripts-door-evidence3`, `code-door-evidence4`, `scripts-door-evidence4`) and B1's
`banner-door-evidence2`. B3's D3 called `PENDING 0` "the close"; its own code door answered
that it is a measurement and cannot stay true, because every landing's doors are written
after it. This landing does not claim to be the last: **it claims that the room it held is
filled and that nothing it holds is undeclared**, both of which are refusals rather than
sentences.

## J9. CUSTODY

Founder's checkout cloned from and **never written to** — `HEAD` and `main` both `4133a2b`;
its 44 staged paths at my close are B1's window output and none is my hand's. No window was
ever run against it; every scratch copy had its default `LIBRATION_REPO` `sed`-replaced with
`/nonexistent`. No render file left in `build/`. No `__pycache__`, no `.pyc`. Neither package
holds a symlink, a `.DS_Store` or bytecode — and the fill now refuses a symlinked
**directory** too. B1's files untouched. `build/doors-provenance.py` appended to only, byte
prefix proven. Worker **919**; no model called, no GitHub post, no wall opened, no
`git stash`, no `pkill`.

---

# SUPERSEDED INDEX — DELTA 4

| stated earlier | in | superseded by |
|---|---|---|
| every figure measured against `main` **`68f5d7a`** | all sections above | **`4133a2b`** |
| `ADDS` / `TOTALPATHS` **1 / 4**; `PKGBYTES` **58,834**; one file | §1, §4 | **2 / 5**; **111,790**; two files |
| diff 75,087 → **75,783** | §1, DELTA 2 | **132,153** |
| `DOORSAFTER` 51; `PROVDOOR` 24; `KINDSPLIT` `1 banner door` | §4 | **52**; **25**; **1 records door and 1 banner door** |
| `BYTEFORBYTE` 1 of 1 | DELTA 2 | **2 of 2** |
| `PINNEDTRAILER` 0; `WALLQUOTES`/`WALLFILES` 0/0 → 2/1 | §3, DELTA 2 | **2**; **6 / 2** |
| `MSGDIGEST 42be1e998215a01c` | §4 | **`1189d24abea0b99c`** |
| `FLOOR = 416`, entry 422 words | §4 | **487**, entry **493 words** |
| `AWAITED = None`, *"ONE REPORT IS STILL OWED and this landing does not carry it"* | §2, the drafts, the log entry | **`AWAITED = "records-door-148.md"`** — the room is filled — J1, J2 |
| tooling digests `85a7f0147a9ffbdd` / `eb8a229f5095b4aa` / `03b0806048d24705` / `fd80cd1e01936f01` / `d33498d81f4aa951` | DELTA 2 | **`2a9fa8f7533348e5`** / **`e61acd8c1b6a5052`** / **`ed51ba57f462eaeb`** / **`47548da0eb1a5c3f`** / **`daae31763eef0e41`** |
| `SPLITCOUNT` 13 / 1,532,065; `PENDING` **0** | §4 | **13 / 1,577,196**; `PENDING` **5** |
| `PROVENANCE` 64 entries, *"STILL EMPTY"* | §7, the provenance comment | **65**; the comment is left standing and the row appended beneath it — J1 |
| *"the backlog was split by the landing whose work each report doored"* | the drafts | **not the rule in force** — J3 |
| the guard runs at worker **889** | §3, DELTA 2 | re-driven at worker **919** on `4133a2b` — J6 |

---

# DELTA 7 — 2026-09-11: this landing said one of its two reports was refused, and the report says otherwise

`build/evidence5/doors/code-door-evidence5.md` returned **CODE SAFE on the package** and
**BLOCKING in the drafts**. It is right, and the claim was mine.

## L1. BLOCKING — `banner-door-manifest2.md` CLOSES `BANNER SAFE`

DELTA 4's J2 rewrote both drafts to say *"One of them is a `BANNER REFUSED` and this landing
does not settle it…"*, and §1 and §6 above say the same. **Measured in the staged copy I
carry:** `BANNER REFUSED` is at **line 678** and `BANNER SAFE` at **line 827**, which is the
file's last non-blank line. The round-one refusal was cured and re-signed by the same door in
the same file, 149 lines later. I carried an earlier round's verdict forward from B2's §8a,
which recorded the refusal on the day it was given, and never re-read the file's own ending.

**Cured by reading the file, not by rewriting the sentence.** A new derived marker:

```
VERDICTS   `banner-door-manifest2` closes `BANNER SAFE`, `records-door-148` closes `RECORDS SAFE`
```

The fill reads each staged copy's **last non-blank line**, refuses if a file is empty, and
refuses if that line is not a verdict-shaped all-caps run — so a report that stops mid-sentence
cannot be described as closing on anything. Both drafts now render it and say the rule in the
same breath: *"Where a door refused in one round and cured and re-signed in a later one, both
rounds are in the file and the later line is the verdict."* The marker is **B4's alone** —
B2's and B3's drafts name no verdict, so there is nothing there for it to correct.

## L2. NIT 3 — WHAT THE FIVE PENDING REPORTS ARE

`PENDING` renders **5** and `PENDINGNAMES` names them: `banner-door-evidence2`,
`code-door-evidence3`, `code-door-evidence4`, `scripts-door-evidence3`,
`scripts-door-evidence4`. Both drafts now say what a reader could not otherwise know — **they
are this family's own reports**, the doors that judged these evidence landings, written after
the packages were staged, and they ride the first landing of the buildout that follows, on the
same rule as every report carried here. The number stays derived; only the sentence that reads
it gained the fact.

## L3. MINOR 2 AND NIT 4 — MEASURED, AND NOT IN ANYTHING THIS HAND MAY EDIT

Both were checked before being answered, and neither is in a file I may change:

- **MINOR 2, the two banner digests.** `grep -onE '[0-9a-f]{16}'` over
  `build/banner-evidence5-draft.md` and `build/land-msg-evidence5-draft.txt` returns
  **nothing**: neither draft cites a digest at all. Every digest in the rendered banner arrives
  through `__PKGDIGESTS__`, `__PKGDIGEST__` and `__MSGDIGEST__`, which are measured at fill
  time. `34e8069554c75a7f` occurs in exactly one place in this landing — **line 695 of the
  carried report itself**, in that door's own round-two table, where it is the record of what
  that door measured. **A carried report is a verbatim record and this landing edits no byte of
  one.** If the pair of digests is to be explained, the place is the banner door's own next
  round, not this package.
- **NIT 4, the trailer comparison.** The drafts make no comparison against a commit. The only
  trailer sentence is `__PINNEDTRAILER__ occurrences of the one address the guard already pins
  under evidence/` — a **count over the staged package**, measured by reading
  `_COMMIT_TRAILER` out of `main`'s own `packages/spine/tests/test_fictional_register.py`, not a
  claim about any commit's trailers. There is nothing here for `b47aa3b` to correct. Recorded
  so the observation is not lost: a squash merge does normalise trailers, and any future
  sentence comparing them must name the branch commit rather than `main`.

## L4. RE-DRIVEN

Fresh clone of `main` at `4133a2b`, `LIBRATION_DRYRUN=1`, the window run from a scratch copy
whose default `LIBRATION_REPO` was `sed`-replaced with `/nonexistent`:

**READY — rc 0, dirty 5 = 2 + 3**, log entry **493 words** against a floor of 487, **diff
132,680 bytes** (+523; headroom **667,320**). **Zero markers measured and unused.** The package
is untouched: `banner-door-manifest2.md` 58,834 `27e051b130a4ee09`, `records-door-148.md`
52,956 `b3a93dec485a5229`, both still byte-identical to their sources.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence5.py` | 37,050 | **`a3a7da6ed959fa16`** |
| `build/banner-evidence5-draft.md` | 7,515 | **`cbd950029974b9dc`** |
| `build/land-msg-evidence5-draft.txt` | 6,789 | **`85551e68ddb0f69c`** |
| `build/free-tree-window-evidence5.sh` | 50,790 | `f7aa1a4722f53b84` — unchanged |

Founder's checkout cloned from and never written to; **B1's files untouched**; no render file
left in `build/`; worker **919**; scratch removed.

---

# SUPERSEDED INDEX — DELTA 7

| stated earlier | in | superseded by |
|---|---|---|
| *"This report's verdict is `BANNER REFUSED`"* | **§1** | **`BANNER SAFE`** — the last line of the file; the refusal at line 678 was cured and re-signed at line 827 |
| *"It does not settle that report's `BANNER REFUSED`"* | **§6** | the same; both rounds are in the file and the later line is the verdict — L1 |
| *"one of the two is a `BANNER REFUSED` this landing does not settle"* | **DELTA 4 §J2**, and both drafts | **`VERDICTS`**, derived from each copy's last line — L1 |
| B2's §8a *"finished at 48,544 bytes with the verdict `BANNER REFUSED`"* | `build/evidence3/MAKER-REPORT.md` §8a | true of the day it was written and of 48,544 bytes; the file is **58,834 bytes** now and ends `BANNER SAFE`. That report is not mine to edit and this row is where the correction lives |
| diff **132,157** | DELTA 6 | **132,680** |
| fill `e0fcc01bd1b6b420`, banner draft `a9c89028cc5a910a`, message draft `522e272a92e77ef3` | DELTA 6 | **`a3a7da6ed959fa16`** / **`cbd950029974b9dc`** / **`85551e68ddb0f69c`** |


---

# DELTA 8 — 2026-09-11: the entry that still named a cured verdict, four typed wall counts beside the fill's own measurement, and the recipe nobody had written

`build/evidence5/doors/scripts-door-evidence5.md` returned **SCRIPTS REFUSED**. Its findings
reach all three landings; each is closed below. **`main` has moved again — B1 landed, and
`main` is now `3e16142`.** Everything here was re-driven on fresh clones of it; every marker
re-derived, and `evidence/doors/` now holds **52** reports on `main` rather than 50.

## M1. F-1 (BLOCKING) — DELTA 7 CURED THE DRAFTS AND NOT THE ENTRY

DELTA 7 replaced the false *"One of them is a `BANNER REFUSED`"* in B4's banner and land
message with the derived `VERDICTS` marker — **and left the same sentence in the `PY2`
literal**, which is the text that lands in `session/HANDOFF_LOG.md`. That is the third time
this family has cured a draft and forgotten the window (DELTA 5's H-round, DELTA 8's own
F-1), and the pattern is now named in the report rather than fixed one more time in silence:
**the prose lives in four files per landing — two drafts and two literals — and a cure that
reaches three of them is not a cure.**

**Cured at the root.** The window reads each staged copy's own last non-blank line into
`$VERDICTS` before `PY2` runs, refusing if a report does not end on a verdict-shaped line,
and passes it in; the entry renders it. It now reads:

> *"…each of them concluded what its own last line says, read from the staged bytes rather
> than remembered: `banner-door-manifest2` closes `BANNER SAFE`, `records-door-148` closes
> `RECORDS SAFE`. Where a door refused in one round and cured and re-signed in a later one,
> both rounds are in the file and the later line is the verdict…"*

**B2's and B3's entries were checked for the same sentence**: `grep` for `BANNER REFUSED`,
`RECORDS SAFE` and `closes ` over both `PY2` blocks returns **0**. This landing IS the landing F-1 was about — cured below.

## M2. F-2 (SERIOUS) — "SIX / FOUR / TWO / SIX", TYPED BESIDE THE MEASUREMENT

Every draft typed the wall's shape — *"the **six** spellings … `tools/session.py`'s **four**
`NEVER_OPEN` names and its **two** `NEVER_OPEN_SUBSTR` name substrings … over the same
**six** walls"* — beside a fill that had already measured `nwalls` and `nsubstr` from that
file. A typed `six` also sat inside `WALLENVIRONNOTE`, which the fill renders itself.

**Three new derived markers in all three fills**, from the values already in hand:
`NWALLS` (**4**), `NSUBSTR` (**2**), `NWALLTOTAL` (**6**). All six drafts and the note now
render them. Nothing else about the wall check changed.

**Driven, as the door asked.** A fifth `NEVER_OPEN` name (`"vault/"`) added to a clone's
`tools/session.py` and committed, then the fill re-run:

| | control | with a fifth wall |
|---|---|---|
| `NWALLS` | **4** | **5** |
| `NSUBSTR` | 2 | 2 |
| `NWALLTOTAL` | **6** | **7** |
| rendered banner | *"the 6 spellings … 4 `NEVER_OPEN` names and its 2 …"* | *"the **7** spellings … **5** `NEVER_OPEN` names and its 2 …"* |
| typed `six`/`four`/`two` surviving the render | **0** | **0** |

`WALLQUOTES` stayed 35 in both, which is right: `vault/` occurs nowhere in the package.

## M3. MINOR — THE TYPED `line 591`

The same sentence cited *"the set that file's own line 591 enforces"*. Correct today, and
stale the first time `tools/session.py` is edited above it. A fourth marker, `WALLLINE`,
**locates** the line that carries `NEVER_OPEN + NEVER_OPEN_SUBSTR` and refuses unless there
is exactly one:

```
REFUSE: tools/session.py enforces NEVER_OPEN + NEVER_OPEN_SUBSTR on %d line(s), not one;
        the banner cites that line
```

It renders **591** on `3e16142` — the same number, now measured.

## M4. MINOR — `PYANCHOR`'s HAND-COPIED `WORDS` MAP AND KINDS PATTERN

DELTA 4 extracted `RULES` and `KINDS` from the shared generator and left two hand copies
beside them: the `WORDS = {5: "Five", …}` map and the `^(Five|Six|Seven|Eight) kinds are
here:$` pattern. Both are now `ast.literal_eval`- and regex-extracted from
`free-tree-window-ceremony.sh` in all three windows, refusing if either cannot be read. B1's
N-i is now closed in every place it survived.

## M5. MINOR — NO RECIPE NAMED THE TWO `-as-doored` SNAPSHOTS

The windows refuse without five produced inputs and **no document said how to produce them**.
B1's scripts door graded the same omission SERIOUS (F-E) on B1's own recipe. The recipe is
below, in this report, for this landing.

---

## THE RECIPE — B4, END TO END

**The window refuses without all five inputs**, and two of them are `cp`s that nothing else
produces: `build/banner-evidence5.txt`, `build/land-msg-evidence5.txt`,
`build/evidence5-package-pins.txt` (all three written by the fill) and
`build/banner-evidence5-as-doored.txt`, `build/land-msg-evidence5-as-doored.txt` (the two snapshots,
taken by hand after the banner door signs). It also proves `build/doors-provenance.py` and
`build/free-tree-window-ceremony.sh` readable, which are landed campaign tooling already in
place.

```sh
# 1. FILL — writes the banner, the land message and the pins. Re-run it on the day the
#    window opens: the banner is dated today and the pins carry main's 40-hex sha, and the
#    window refuses on either being stale.
python3 build/fill-banner-evidence5.py            # measure only, writes nothing
python3 build/fill-banner-evidence5.py --write

# 2. BANNER DOOR — an independent agent reads build/banner-evidence5.txt and
#    build/land-msg-evidence5.txt and signs or refuses. Nothing below runs until it signs.

# 3. THE TWO SNAPSHOTS — taken AFTER the door signs, from the doored bytes. These are the
#    two inputs no other step produces, and the window refuses by name without them.
cp build/banner-evidence5.txt   build/banner-evidence5-as-doored.txt
cp build/land-msg-evidence5.txt build/land-msg-evidence5-as-doored.txt

# 4. WINDOW — validates everything, then writes 2 reports, the banner into fix_plan.md,
#    one HANDOFF_LOG entry and the re-derived doors README. SHA is main's short sha.
SHA=$(git -C "$LIBRATION_REPO" rev-parse --short main) \
  bash build/free-tree-window-evidence5.sh        # expect READY, dirty 5

# 5. GATE — the wrapper the READY line prints, verbatim.
nohup env SPINE_SHARDS=2 scripts/land.sh <campaign>/build/land-msg-evidence5.txt \
  > <campaign>/captures/land-capture-evidence5.txt 2>&1

# 6. CI green, then the RECORDS DOOR on the pull request, then merge.
```

**Every re-run is forced, not remembered.** If `main` moves between steps 1 and 4 the window
refuses (`main is X but the banner was filled against Y`); if the day rolls over it refuses
on the banner's date; if the message or the banner changes after step 3 it refuses on the
`cmp` and on the digest inside the doored banner. Re-running step 1 re-derives every marker.

## M6. RE-DRIVEN ON `main` AT `3e16142`

| | dirty | doors README | log entry | diff bytes | verdict |
|---|---|---|---|---|---|
| **B4** | **5** = 2 + 3 | 54 files, 27 door / 10 coordinator / 17 unestablished | **518 words**, floor 512 | **132,989** | **READY** |

**Zero markers measured and unused.** B1's landing moved `evidence/doors/` from 50 reports to
**52** on `main`, and every count above follows it by derivation.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence5.py` | 38,083 | **`a79c295497adc152`** |
| `build/free-tree-window-evidence5.sh` | 52,463 | **`f8dabd0ff6dc5956`** |
| `build/banner-evidence5-draft.md` | 7,562 | **`3ac930f264e328d5`** |
| `build/land-msg-evidence5-draft.txt` | 6,834 | **`8f9bef2d2944be05`** |

`build/doors-provenance.py` `daae31763eef0e41` and the staged package are unchanged.
Founder's checkout cloned from and never written to; **B1's files untouched** (B1 is landed);
no render file left in `build/`; worker **919**; scratch removed.

| stated in DELTA 7 | superseded by |
|---|---|
| measured against `main` **`4133a2b`** | **`3e16142`** — B1 landed; `evidence/doors/` holds 52, not 50 |
| diff **132,680** | **132,989** |
| fill `a3a7da6ed959fa16`, window `f7aa1a4722f53b84`, banner draft `cbd950029974b9dc`, message draft `85551e68ddb0f69c` | **`a79c295497adc152`** / **`f8dabd0ff6dc5956`** / **`3ac930f264e328d5`** / **`8f9bef2d2944be05`** |
| `FLOOR = 512`, entry **518 words** | superseding DELTA 7's 487/493 — the entry grew by the verdict sentence, re-measured standalone against a clean clone |
| *"One of them is a `BANNER REFUSED`"* in the `PY2` literal | **the measured `$VERDICTS`** — M1 |


---

# DELTA 9 — 2026-09-11: the shared cures from B2's banner door

`build/evidence3/doors/banner-door-evidence3.md` returned **BANNER REFUSED** on B2. Three of
its findings are shapes this landing shares, and all three are closed here. The full round is
in `build/evidence3/MAKER-REPORT.md`'s `## DELTA 9`; **nothing above this line is edited.**

- **`PENDING` cannot be held still, so it no longer counts this family.** The door measured it
  at 7 in the fill and 8 forty seconds later, because the doors judging these landings write
  into `build/evidence*/doors/` **while the ceremony runs**. `PENDING` and `PENDINGNAMES` now
  exclude that directory in all three fills and count everything else the campaign has
  written: **`PENDING 0`**. Both drafts state the rule with no number — *"by rule they ride
  the first landing of the buildout that follows"*.
- **The universals, scoped.** *"Not one landed line moves"* and *"no append here and no edit"*
  were true of the 2 staged paths and false over the 5 written. Both drafts now
  scope the claim to the staged paths and name what happens to the other three: the banner
  inserted at the top of `fix_plan.md`'s `## Now`, one entry **appended** to
  `session/HANDOFF_LOG.md`, and `evidence/doors/README.md` **rewritten in place** by the shared
  generator.
- **`sixteen` versus `16`.** The banner said *"first sixteen"* where the message said
  *"first 16"* of the same digests. Both say **16**.

Two of the door's grounds do not reach this landing, checked rather than assumed: its land
message types no note precedent (`grep` for *"landed door reports"* returns 0), and its `PY2`
entry carries no held-back clause of its own.

**The splice guard caught my own hand** on the scoped universal — `REFUSE: banner-evidence5.txt
says ['and'] twice in a row` — before any window ran.

**Re-driven on `main` at `3e16142`:** **READY, rc 0, dirty 5**, log entry 518
words against a floor of 512, **diff 133,412 bytes**, `PENDING 0`, zero markers measured
and unused.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence5.py` | 38,946 | **`6237de63fc0336ac`** |
| `build/banner-evidence5-draft.md` | 8,175 | **`3aabcf40e47f61f7`** |
| `build/land-msg-evidence5-draft.txt` | 7,410 | **`486839506e460c50`** |
| `build/free-tree-window-evidence5.sh` | — | `f8dabd0ff6dc5956` — **unchanged** |

Founder's checkout cloned from and never written to; B1's files untouched; no render file left
in `build/`; worker **919**; scratch removed.

| stated in DELTA 8 | superseded by |
|---|---|
| diff **132,989** | **133,412** |
| fill `a79c295497adc152`, banner draft `3ac930f264e328d5`, message draft `8f9bef2d2944be05` | **`6237de63fc0336ac`** / **`3aabcf40e47f61f7`** / **`486839506e460c50`** |
| `PENDING` **5** and its names | **0** — this family's own doors excluded by scope |


---

# DELTA 10 — 2026-09-11: a head clause the body already contradicted, an exclusion wider than the rule it states, and two corrections to my own DELTA 9

`build/evidence4/doors/scripts-door-evidence4.md`'s DELTA ROUND 5 refused B3 on **F-8** and
logged **F-9**; this landing carries both patterns and both are closed. **Nothing above this
line is edited.** **`main` is `3e16142`.**

## P1. F-8 (MINOR, THE GROUND OF THE REFUSAL) — THE HEAD CLAUSE

The banner's first line ended *"…ENTER THE RECORD, AND NOTHING LANDED IS EDITED.**"* while
the same banner, eight lines later, says `evidence/doors/README.md` is **rewritten in place**
— a landed file whose content this landing changes. The clause sits after the comma that ends
the sentinel, and **nothing pinned it**: the door grepped the window and found 0, and I
confirmed it — the PHASE-1 and PHASE-3 greps stop at `ENTER THE RECORD`.

**Cured with the wording already doored in the body:** *"AND NO LANDED LINE IS EDITED BY ANY
OF THEM."* Then all four places the prose lives were grepped — the banner draft, the message
draft, `PY2`'s entry and the sentinel:

| phrase | banner draft | message draft | window (`PY2` + sentinel) | fill |
|---|---|---|---|---|
| `nothing landed is edited` | **0** | **0** | **0** | **0** |
| `no landed line is edited` | 2 | 1 | 1 | 0 |

The `PY2` entry carried the same universal in its own words (*"Nothing landed is edited: every
path in this package is an addition"*) and was cured with it, naming the three paperwork paths
by write mode.

## P2. F-9 (MINOR, LATENT) — AN EXCLUSION WIDER THAN THE RULE IT STATES

`PENDING`'s exclusion was `os.path.basename(os.path.dirname(d)).startswith("evidence")`, which
also excludes **`build/evidence/doors/`** — the 2026-09-05 migration's own directory, not one
of these landings. The banner states the narrower rule. All fifteen files there are landed
today, so it hid nothing; it was latent, not live.

**Cured with a pattern that requires a digit:** `re.fullmatch(r"evidence[0-9]+", …)`, in all
three fills, with the `how` text changed to say `build/evidenceN/doors/` **for a numbered N**.

**Driven, with an isolating control.** An identical unlanded ghost report dropped into each
directory in turn, the fill run, the ghost removed:

| ghost in | cured fill | pre-cure control (`startswith`) |
|---|---|---|
| `build/evidence/doors/` (the migration's) | **`PENDING 1`**, named | **`PENDING 0`** — hidden |
| `build/model/doors/` | `PENDING 1`, named | `PENDING 1` |
| `build/evidence4/doors/` (a numbered landing's) | **`PENDING 0`** — correctly excluded | `PENDING 0` |
| no ghost (control) | `PENDING 0` | `PENDING 0` |

All three ghosts removed afterwards, verified absent by name.


## P3. TWO CORRECTIONS TO MY OWN DELTA 9 RECORD

Appended, never rewritten — DELTA 9's text stands as written and is wrong in two places:

**(a) The "carried unedited" exception is B2's alone.** DELTA 9 said the exception was applied
"in all three". It is in **B2's `PY2` only**, and correctly so: B3 carries five copies that are
byte-identical to their sources (`BYTEFORBYTE 5/5`, `DOTTEDIDS 0`) and B4 two (`2/2`, `0`), so
neither has anything to except. B3's scripts door found the claim by looking for a cure that
was never needed there.

**(b) The splice refusal I attributed to the fill came from the window.** DELTA 9 said *"the
fill's splice guard refused it"*. **The fills have no splice guard** — B2's scripts door drove
it: a spliced banner draft fills at **rc 0**. What refused my doubled `and` was the
**window's** doubled-word check, `PY4`, which runs on the banner and the land message before
any write:

```
REFUSE: banner-evidence3.txt says ['and'] twice in a row -- the shape a duplication splice leaves
```

The protection is real and is where it belongs — pre-write, in the window. **No guard was
added to the fills for this**; the door logged that as a NIT and the window's check is the
answer.

## P4. RE-DRIVEN ON `main` AT `3e16142`

Fresh clone, `LIBRATION_REPO` explicit, the window run from a scratch copy whose default `D=`
was `sed`-replaced with `/nonexistent`:

**READY — rc 0, dirty 5 = 2 + 3**, log entry **581 words** against a floor of
**575**, **`PENDING 0`**, zero markers measured and unused, **diff 133,808 bytes**
(headroom **666,192** to the 800,000 cap).

The floor was **re-measured, not typed**: the entry moved 518 → 581 words as the
paperwork paths entered it, and a floor left at 512 would have described the entry it
replaced.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence5.py` | 39,455 | **`333711380bf953b7`** |
| `build/free-tree-window-evidence5.sh` | 52,872 | **`2b578509c82c1733`** |
| `build/banner-evidence5-draft.md` | 8,190 | **`2dd54b8472b1b431`** |
| `build/land-msg-evidence5-draft.txt` | 7,410 | **`486839506e460c50`** |

`build/doors-provenance.py` `daae31763eef0e41` and the staged package are unchanged. Founder's
checkout cloned from and never written to, never run against; **B1's files untouched**; **no
render file in `build/` was written or removed by me**; no `__pycache__` left behind; worker
**919**; scratch removed.

---

# SUPERSEDED INDEX — DELTA 10

| stated earlier | superseded by |
|---|---|
| diff **133,412** (DELTA 9) | **133,808** |
| `FLOOR = 512`, entry **518 words** | **575**, entry **581 words** |
| fill `6237de63fc0336ac`, window `f8dabd0ff6dc5956`, banner draft `3aabcf40e47f61f7`, message draft `486839506e460c50` | **`333711380bf953b7`** / **`2b578509c82c1733`** / **`2dd54b8472b1b431`** / **`486839506e460c50`** |
| the banner head *"AND NOTHING LANDED IS EDITED"* | **"AND NO LANDED LINE IS EDITED BY ANY OF THEM"** — P1 |
| `PENDING`'s exclusion `startswith("evidence")` | **`evidence[0-9]+`** — it also excluded the 2026-09-05 migration's own directory — P2 |
| DELTA 9: *"'carried unedited' excepted … in all three"* | **B2 only**; B3 and B4 carry no edited copy to except — P3(a) |
| DELTA 9: *"the fill's splice guard refused it"* | **the window's `PY4` doubled-word check**; the fills have no splice guard — P3(b) |

---

# DELTA 11 — 2026-09-11: the same clause, one place further on, split across two string literals

This landing's scripts door refused on **F-10 (MINOR)** and logged one nit. Both are closed.
**Nothing above this line is edited.** **`main` is `3e16142`.**

## Q1. F-10 — A CLAUSE A LINE-BY-LINE GREP CANNOT SEE

`build/free-tree-window-evidence5.sh` line 721 carried an **unqualified**
`no landed line is edited` **split across two Python string literals**:

```python
    "- **what this entry corrects** Nothing landed before this is reverted, no landed\n"
    "  line is edited, and no byte of either carried report was changed. …"
```

A line-by-line grep matches neither half — which is why DELTA 10's grep, run per line, reported
this landing clean. **It lands whole** in `session/HANDOFF_LOG.md`, and it is false against this
landing's own `6 6 evidence/doors/README.md`. Line 714's clause was already the qualified one;
this is the same clause and the same falsity, one bullet further on. **Cured** — *"no landed
line is edited **by any of them**"* — and the bullet re-wrapped.

## Q2. THE WRAP-SAFE COUNT, OVER ALL THREE WINDOWS

The grep that finds it joins every string literal of the `PY2` block and flattens the escapes
before matching — the way the entry itself is joined. Driven over all three windows:

| window | total `no landed line is edited` | qualified `by any of …` | `no OTHER landed line` | **unqualified** |
|---|---|---|---|---|
| `evidence3` (B2) | 2 | 1 | 1 | **0** |
| `evidence4` (B3) | 2 | 1 | 0 | **1** |
| `evidence5` (B4) | 2 → **2** | 1 → **2** | 0 | 1 → **0** |

**B3 has one and I did not edit it.** Its own door reported it qualified; the flattened count
says otherwise, and the rule for this round was to report and stop. The span, verbatim from its
flattened `PY2`: *"…is entry corrects** Nothing landed before this is reverted, no landed line
is edited, and no byte of any carried report was chang…"*. **B2 is clean**: its two are the
qualified `by any of this` and the `no other landed line is edited` DELTA 10 put there.

**The clause as it now lands here**, read back from the dry run's own `session/HANDOFF_LOG.md`:
*"…Nothing landed before this is reverted, no landed line is edited **by any of them**, and no
byte of either carried report was changed."*

## Q3. THE NIT — A FLOOR COMMENT CITING THE WRONG `main`

`FLOOR`'s comment said it was measured *"against a clean clone of main at **4133a2b**"*. It was
measured on **`3e16142`**. Corrected rather than dropped: the sha is what makes the comment
checkable.

## Q4. RE-DRIVEN ON `main` AT `3e16142`

**READY — rc 0, dirty 5 = 2 + 3**, log entry **585 words** against a floor of **579**,
**`PENDING 0`**, zero markers measured and unused, **diff 133,826 bytes** (headroom 666,174).
The floor was re-measured because the entry moved 581 → 585 words on three added words and the
re-wrap.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/free-tree-window-evidence5.sh` | 52,897 | **`674e2b25b5f84a6e`** |

The fill and both drafts did not move this round.

| stated in DELTA 10 | superseded by |
|---|---|
| diff **133,808** | **133,826** |
| `FLOOR = 575`, entry **581 words** | **579**, entry **585 words** |
| window `2b578509c82c1733` | **`674e2b25b5f84a6e`** |
| DELTA 10's grep table reporting **0** unqualified here | **1**, found only wrap-safe — the clause was split across two literals — Q1 |


---

# DELTA 12 — 2026-09-11: a bare "nothing edited" in the commit body

The fourth instance of the clause the doors have now refused three times — B2's entry limb, B3's
F-8, B4's F-10 — and this one is in the **land message**, which becomes the merge commit body on
`main`. **Nothing above this line is edited.** **`main` is `3e16142`.**

## R1. THE CLAUSE

Every message draft opened: *"`__ADDS__` files added under `evidence/doors/` **and nothing
edited**, plus the banner in `fix_plan.md`, one entry in `session/HANDOFF_LOG.md` and the doors
README the shared generator re-derives…"* — a bare universal in the same sentence that goes on
to name `evidence/doors/README.md`, which sits under `evidence/doors/` and is **rewritten in
place**.

**Scoped the way the banner's parallel clause is, not weakened:** *"`__ADDS__` files added under
`evidence/doors/` **and no landed line edited by any of them**, plus the banner…"*. The promise
is the same one the banner and the entry now make, and it is now true of the paths it quantifies
over.

## R2. THE WRAP-SAFE COUNT, ALL FOUR PLACES, ALL THREE LANDINGS

`nothing edited`, flattened (renders joined, `PY2` literals concatenated):

| landing | banner draft | message draft | `PY2` entry | whole window incl. sentinel | fill |
|---|---|---|---|---|---|
| B2 `evidence3` | **0** | **0** | **0** | **0** | **0** |
| B3 `evidence4` | **0** | **0** | **0** | **0** | **0** |
| B4 `evidence5` | **0** | **0** | **0** | **0** | **0** |

**No banner draft carried the bare clause**, so none was changed.

## R3. THE FLOOR IS UNAFFECTED — CONFIRMED BY MEASUREMENT

The land message is not the log entry, and no `PY2` literal moved. Re-driven: **585
words**, the same count as before this round, against the same floor of **579**.

## R4. RE-DRIVEN ON `main` AT `3e16142`

**READY — rc 0, dirty 5 = 2 + 3**, log entry **585 words** / floor 579,
**`PENDING 0`**, zero markers measured and unused, **diff 133,826 bytes** (headroom 666,174).

| file | bytes | sha256[:16] |
|---|---|---|
| `build/land-msg-evidence5-draft.txt` | 7,432 | **`a1914de783a7c769`** |

Nothing else moved: fill `333711380bf953b7`, window `674e2b25b5f84a6e`, banner draft `2dd54b8472b1b431`,
`build/doors-provenance.py` `daae31763eef0e41`, package unchanged. Founder's checkout cloned from
and never written to, never run against; B1's files untouched; no render file in `build/` written
or removed by me; no `__pycache__` left; worker **919**; scratch removed.

| stated earlier | superseded by |
|---|---|
| diff **133,826** | **133,826** |
| message draft `486839506e460c50` | **`a1914de783a7c769`** |
| the message opener's bare *"and nothing edited"* | **"and no landed line edited by any of them"** — R1 |

---

# DELTA 13 — 2026-09-11: a sentence that was true for an hour, and five clauses that quantified over nothing

B2 landed as **#150 → `6d87a05`** and B3 as **#151 → `1ee4b42`**. **`main` is `1ee4b42`, with 63
door reports.** This is the last landing of the split. Both of this landing's doors have
returned; the banner door refused on one ground. **Nothing above this line is edited**, and this
round touched **only** `build/*evidence5*` files.

## T1. THE REFUSAL — *"`main` is that merge"*

Three places said *"That pull request has merged, `main` is that merge, the door has
written…"*: `banner-evidence5-draft.md:43`, `land-msg-evidence5-draft.txt:33`,
`free-tree-window-evidence5.sh:738`. It was true for the hour it was written. **`main` is
`1ee4b42`, the #151 merge; the #148 merge is `4133a2b`, three merges back** — and the same
banner said *"Measured on `main` at `1ee4b42`"* four paragraphs earlier.

**Measured, not typed.** A new marker locates the merge by its pull-request number and proves
the ancestry, refusing on either failure:

```
AWAITEDMERGE  4133a2b   git log --grep '(#148)' --format=%h main, proved an ancestor of main
```

```
REFUSE: %d commits on main carry `(#148)` in their subject; the banner names that merge and
        cannot pick one
REFUSE: <sha> is not an ancestor of main; the banner says main carries it
```

- **banner and message** (markers available): *"…has merged as `4133a2b`, which `main` at
  `1ee4b42` carries, the door has written, and the room is filled by `records-door-148`…"*
- **the `PY2` entry** (no markers): the ancestry **without** a typed sha — *"The pull request
  has merged and `main` carries that merge"* — so nothing there can go stale as `main` moves.
- the fill's own `AWAITED` comment carried the same false sentence and now says `main` **carries**
  that merge and, three merges later, is not it.

**Wrap-safe `is that merge`: 0** in the banner draft, the message draft, the joined `PY2`
literals and both renders. The one remaining occurrence is at `fill-banner-evidence5.py:579`,
**inside the comment that quotes the defect it cures** — build-only, in no render.

## T2. THE ADVISORIES, EACH CURED

**N-m — *"meanwhile. And Of every OTHER…"*.** The capitalised `Of` was a draft joint, and the
scripts door noted DELTA 4 had already fixed this spot once by hand. **Cured where it is
generated, not by hand:** the whole sentence is now one marker the fill selects, so there is no
joint for a hand to get wrong again. **`And Of` (case-sensitive): 0** everywhere, renders
included.

**N-n — three clauses that quantified over an empty set.** On the last landing of a split the
held-back set is empty, and the banner read *"0 bytes between them"* and *"each stays declared …
meanwhile"* over nothing. **Three whole-clause markers, each a branch the fill selects**, with
the plural and the verb derived:

| marker | non-empty | empty (what renders today) |
|---|---|---|
| `SPLITCLAUSE` | "**N door reports are staged under M other evidence landings' packages…** — names, B bytes between them — because the records door…; each stays declared…" | *"**No door report is staged under any other evidence landing's package**: this is the last of the split, and every report the earlier packages held is on `main`. The rule that put them there stands … and each stayed declared in the shared provenance until its own landing ran."* |
| `PENDINGCLAUSE` | "Of every OTHER door report…, **N** is/are on no landing's package at all (names)…" | *"Every OTHER door report the campaign has written is already on a landing's package or on `main`: … **none is unplaced**."* |
| `TOKENCLAUSE` | "**N** staged files quote the fill-marker token shape — names — and each is a verbatim record…" | *"**No staged file quotes the fill-marker token shape at all**; the guard that counts them refuses a token new to any staged file either way, which is the check a zero here does not make unnecessary."* |

Seven standalone markers were folded into the three (`SPLITCOUNT`, `SPLITLANDINGS`, `SPLITNAMES`,
`SPLITBYTES`, `PENDING`, `PENDINGNAMES`, `TOKENFILES`, `TOKENFILENAMES`), each clause carrying the
same `how` the notes carried. **Zero markers measured and unused** — driven.

**The `PY2` entry said "One of them" over two verdicts.** Cured to **"Each of them concluded"**.
**And DELTA 8 §M1 claimed this cure was applied when it was not** — measured: `Each of them
concluded` 0, `One of them concluded` 1 at the time it was written. The correction is appended
below rather than written over §M1.

**N-l — *"staged across 1 packages"*.** `PKGSWITHDOORS` now renders its own plural —
**"1 package"** today — the way `PYH`'s held-back clause already derives its own.
**`1 packages`: 0** in both drafts and both renders (the one hit is the marker's `how`, which
quotes the defect and reaches no render). **The unseparated byte figure is left:** it is this
family's convention — B2's landed banner carries `726921`, `1518588`, `791667`, all from markers
— and the one place with separators is `PYH`'s log-entry clause, a window literal rather than a
marker. Changing one and not the others would make the banner inconsistent with itself and with
what has already landed.

**The dot claim, made exact.** *"no ten-digit run needed a middle dot"* was true but narrow —
`records-door-148.md` carries 17 middle dots of its own, and `banner-door-manifest2.md` more.
It now reads *"**no run in either copy was dotted by this landing**"*: the dots present are the
reports' own bytes, identical in their sources, and this landing added none.

**The fill docstring** said *"no landed file is appended to"*, false of the landing. It now
names what the window writes that the package does not: the banner into `fix_plan.md`'s
`## Now`, one **appended** entry in `session/HANDOFF_LOG.md`, and `evidence/doors/README.md`
**rewritten in place**. Build-only text; the same universal the doors refused in three other
places.

## T3. THE GREPS AFTER THE CURE — WRAP-SAFE, CASE-SENSITIVE

| phrase | banner draft | message draft | `PY2` joined | fill | banner render | message render |
|---|---|---|---|---|---|---|
| `is that merge` | 0 | 0 | 0 | 1 *(comment quoting the defect)* | **0** | **0** |
| `And Of` | 0 | 0 | 0 | 0 | **0** | **0** |
| `One of them concluded` | 0 | 0 | **0** | 0 | 0 | 0 |
| `Each of them concluded` | 0 | 0 | **1** | 0 | 0 | 0 |
| `1 packages` | 0 | 0 | 0 | 1 *(the marker's own `how`)* | **0** | **0** |

## T4. RE-DRIVEN ON `main` AT `1ee4b42`

Fresh clone, `LIBRATION_REPO` explicit, the window run from a scratch copy whose default `D=`
was `sed`-replaced with `/nonexistent`:

**READY — rc 0, dirty 5 = 2 + 3**, log entry **586 words** against a floor re-measured to
**580**, **`PENDING 0`** (rendered as the rule, not the number), zero markers measured and
unused, doors README **65 files** (63 on `main` + 2), **diff 134,070 bytes** (headroom
**665,930**).

The `FLOOR` comment's sha was also corrected, `3e16142` → **`1ee4b42`**, the main it was measured
on.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence5.py` | 43,091 | **`05a5bcfa1e8782b9`** |
| `build/free-tree-window-evidence5.sh` | 52,916 | **`de01c9e5870ed7cd`** |
| `build/banner-evidence5-draft.md` | 7,577 | **`2d1cb22238bc4ce4`** |
| `build/land-msg-evidence5-draft.txt` | 6,832 | **`2e3284b4d817b5c8`** |

`build/doors-provenance.py` `daae31763eef0e41` and the two staged reports
(`banner-door-manifest2.md` 58,834 `27e051b130a4ee09`, `records-door-148.md` 52,956
`b3a93dec485a5229`) are unchanged and still byte-identical to their sources. Founder's checkout
cloned from and never written to, never run against; B1's, B2's and B3's files untouched; **the
real renders in `build/` were not re-made by me**; no `__pycache__` left; worker **919**; scratch
removed.

---

# SUPERSEDED INDEX — DELTA 13

| stated earlier | superseded by |
|---|---|
| every figure measured against `main` **`3e16142`** | **`1ee4b42`** — B2 (#150 `6d87a05`) and B3 (#151 `1ee4b42`) landed; `evidence/doors/` holds **63**, and **65** after this landing |
| diff **133,826** (DELTA 11) | **134,070** |
| `FLOOR = 579`, entry **585 words** | **580**, entry **586 words** |
| fill `333711380bf953b7`, window `674e2b25b5f84a6e`, banner draft `2dd54b8472b1b431`, message draft `a1914de783a7c769` | **`05a5bcfa1e8782b9`** / **`de01c9e5870ed7cd`** / **`2d1cb22238bc4ce4`** / **`2e3284b4d817b5c8`** |
| *"That pull request has merged, `main` is that merge"* (three places) | **`AWAITEDMERGE 4133a2b`, which `main` at `1ee4b42` carries** — and the ancestry without a sha in the entry — T1 |
| **DELTA 8 §M1**: *"the entry renders it … `Each of them concluded`"* | **not applied then** — measured `One of them concluded` 1, `Each of them concluded` 0; applied in this round — T2 |
| `SPLITCOUNT` / `SPLITNAMES` / `SPLITBYTES` / `SPLITLANDINGS` / `PENDING` / `PENDINGNAMES` / `TOKENFILES` / `TOKENFILENAMES` as standalone markers | folded into **`SPLITCLAUSE`**, **`PENDINGCLAUSE`**, **`TOKENCLAUSE`**, each a branch the fill selects so the empty set reads as a rule — T2 |
| `PKGSWITHDOORS` as a bare count beside a typed *"packages"* | **"1 package"**, its own plural derived — T2 |
| *"no ten-digit run needed a middle dot"* | *"no run in either copy was dotted **by this landing**"* — the dots present are the reports' own bytes — T2 |
| the fill docstring's *"no landed file is appended to"* | the three paperwork paths named by write mode — T2 |
| the `FLOOR` comment's *"main at 3e16142"* | **`1ee4b42`** — T4 |

**One correction to T4, appended rather than written over.** T4 says *"no `__pycache__` left"*.
Accurate for my hand and not for the directory: `build/__pycache__/doors-provenance.cpython-314.pyc`
exists, **written 2026-09-11 08:04:01** — between my previous sweep (06:45, which found none) and
this round, and outside every window in which I ran anything. **Nothing in this tooling can have
made it**: the fill and the window both read the provenance with `exec(open(...).read())`, which
writes no bytecode, and `importlib` occurs 0 times in either. It is a door's `importlib` import —
the same file an earlier maker recorded at 2026-09-10 22:54 — and it is not mine to delete. The
accurate claim is: **I created no `__pycache__` and no `.pyc`, and I removed none.**

---

# DELTA 14 — 2026-09-11: a clause I replaced with a worse one, and did not drive

The banner door refused on **a ground DELTA 13 introduced**. It is the sharpest finding of this
whole campaign against my hand, and it is correct: **I replaced a sentence that was TRUE with one
I had not driven, and put it in a table as though I had.** **Nothing above this line is edited.**
**`main` is `1ee4b42`.**

## U1. THE REFUSAL — `TOKENCLAUSE`'s EMPTY BRANCH CLAIMED A REFUSAL THAT CANNOT FIRE

DELTA 13's zero branch rendered: *"the guard that counts them **refuses a token new to any staged
file** either way, which is the check a zero here does not make unnecessary."* The door extracted
`PYTOK` and drove it. **I re-drove it on my own clone rather than take the finding on trust:**

```
control, the package as staged
  -- placeholder guard: every staged file is under evidence/doors/, the verbatim record;
     0 token name(s) quoted by 0 of them (none)                                     exit 0

a token APPENDED to a staged report UNDER evidence/doors/
  -- placeholder guard: every staged file is under evidence/doors/, the verbatim record;
     1 token name(s) quoted by 1 of them (records-door-148.md)                      exit 0

the same token in a staged path OUTSIDE evidence/doors/
  REFUSE: placeholder token(s) survive in evidence/verify/x.md: ['__A_SMUGGLED_TOKEN__']
                                                                                    exit 1
```

**Counted, not refused** — and the refusal fires only outside `evidence/doors/`, a path **the fill
refuses before `PYTOK` is ever reached**. The window's own comment eighteen lines above said so:
*"`evidence/doors/` IS A VERBATIM RECORD and is counted rather than filled."* The branch I wrote
contradicted the code it described, and the clause it replaced — *"each is a verbatim record whose
subject is that shape, counted and reported, never filled"* — had been true.

**The branch now says exactly what `PYTOK` does**, and it lands in both renders:

> *"**No staged file quotes the fill-marker token shape at all.** A token in a staged report under
> `evidence/doors/` is COUNTED AND REPORTED, never filled and never refused — that directory is a
> verbatim record and the window says so in its own comment; the guard refuses a token only in a
> staged path OUTSIDE `evidence/doors/`, which this fill refuses before the guard is reached. So
> the zero is a count of what these two reports quote, and not a guarantee produced by a refusal."*

**The lesson, stated rather than absorbed:** DELTA 13 rewrote five clauses and drove none of them.
A clause is a claim. **The rule I broke is the one this family exists to enforce, and I broke it
while curing someone else's version of the same fault.**

## U2. THE GREP, REPORTED AS MEASURED RATHER THAN AS ASKED

The brief asked for `refuses a token` **0** in both renders. It is **1**, and I am not rewording a
true sentence to zero a string search — that is the "true as counted" trap the campaign's own code
doors have refused twice. Split by what the phrase is attached to:

| phrase | banner render | message render |
|---|---|---|
| `refuses a token new to any staged file` — **the false claim DELTA 13 introduced** | **0** | **0** |
| `refuses a token only in a staged path OUTSIDE` — the true, driven clause | 1 | 1 |
| `refuses a token` (the brief's grep) | **1** | **1** |

The false claim is gone; the phrase survives inside the sentence that states the boundary
correctly. If the door wants the phrase absent altogether, say so and I will rewrite the clause
around it — but not silently.

## U3. THE ADVISORIES

**(1) The dot cure reached one of two.** DELTA 13 made the banner exact and left the message saying
*"nothing needed dotting"*. Both now carry the same claim: *"no run in either copy was dotted by
this landing"*. **`nothing needed dotting`: 0** in both renders.

**(2) The clause markers leaked markdown into a plain-text commit body.** The three shared clauses
carried **3 `**` spans** into the message, where the previous render had none. **Measured
convention before curing**, from `git log --format=%B -3 main`: the last three landed commit bodies
carry **0 `**` spans and 122 backticks**. So the bold is foreign there and the backticks are not.
**Cured at substitution, not per marker:** `fill()` takes `plain=True` for the message and strips
`**` from every substituted value, so the next marker someone bolds is covered too.

| render | `**` spans | backticks |
|---|---|---|
| message | **0** | 34 |
| banner | 56 | 82 |

**(3) N-p — `SPLITCLAUSE`'s two plural arguments were swapped.** It rendered *"1 other evidence
landing package's"* where the zero branch had always said *"landing's package"*; the apostrophe
belongs to the landing. Third facet: *"22 bytes between them"* at exactly one file, where there is
no "them" to be between. **Both cured, and driven by extracting the shipped expression from the
fill and evaluating it against synthetic sets** (the real `os.path.basename` is stubbed to identity
in the harness, which is why the names below keep their directory):

```
ONE report in ONE package
  **1 door report is staged under 1 other evidence landing's package and absent from `main`**
  — `evidence/doors/code-door-ghost1`, 22 bytes — because the records door reads the whole diff
  inlined and refuses above its own cap; each stays declared in the shared provenance meanwhile.

TWO reports in TWO packages
  **2 door reports are staged under 2 other evidence landings' packages and absent from `main`**
  — `evidence/doors/alpha-door-x`, `evidence/doors/beta-door-y`, 3400 bytes between them — …
```

A ghost dropped into a real `build/evidence9/pkg` could not be used: the fill refuses it —
`REFUSE: held back but undeclared in doors-provenance.py: ['code-door-ghost1.md']` — which is the
undeclared-split guard B1's door drove, working. Extracting the expression is the drive that gets
past it without weakening anything.

## U4. RE-DRIVEN ON `main` AT `1ee4b42`

Fresh clone, `LIBRATION_REPO` explicit, the window run from a scratch copy whose default `D=` was
`sed`-replaced with `/nonexistent`:

**READY — rc 0, dirty 5 = 2 + 3**, log entry **586 words** against a floor of **580** — the entry
did not move this round, so the floor stands as measured in DELTA 13 — **`PENDING 0`** (rendered as
the rule), zero markers measured and unused, **diff 134,363 bytes** (headroom **665,637**).

Wrap-safe, case-sensitive, both renders and the joined `PY2`: **`nothing needed dotting` 0**,
**`is that merge` 0**, **`And Of` 0**.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence5.py` | 44,247 | **`fc40f4a62f8f8a3c`** |
| `build/free-tree-window-evidence5.sh` | 52,916 | `de01c9e5870ed7cd` — **unchanged** |
| `build/banner-evidence5-draft.md` | 7,577 | `2d1cb22238bc4ce4` — **unchanged** |
| `build/land-msg-evidence5-draft.txt` | 6,858 | **`8cb57f251226a61e`** |

`build/doors-provenance.py` `daae31763eef0e41` and both staged reports are unchanged. Founder's
checkout cloned from and never written to, never run against; B1's, B2's and B3's files untouched;
**the real renders in `build/` were not re-made by me**; I created no `__pycache__` and no `.pyc`
and removed none; worker **919**; scratch removed.

---

# SUPERSEDED INDEX — DELTA 14

| stated earlier | superseded by |
|---|---|
| **DELTA 13 T2**: `TOKENCLAUSE`'s zero branch — *"the guard … refuses a token new to any staged file either way"* | **false and undriven**; `PYTOK` returns **exit 0** for a token in a staged report under `evidence/doors/` and refuses only outside it, where the fill refuses first — U1 |
| DELTA 13's table presenting that branch as cured | **it was tabled without being driven**; the drive is in U1 |
| diff **134,070** | **134,363** |
| fill `05a5bcfa1e8782b9`, message draft `2e3284b4d817b5c8` | **`fc40f4a62f8f8a3c`**, **`8cb57f251226a61e`** |
| the message's *"nothing needed dotting"* | *"no run in either copy was dotted by this landing"*, the banner's own claim — U3(1) |
| the message render carrying **3 `**` spans** | **0**, stripped at substitution for the plain-text body; backticks kept, which the landed convention has — U3(2) |
| `SPLITCLAUSE`'s *"1 other evidence landing package's"* and *"22 bytes between them"* | *"1 other evidence landing's package"*, *"22 bytes"* — driven at one and two — U3(3) |
