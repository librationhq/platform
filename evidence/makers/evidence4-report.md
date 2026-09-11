# MAKER REPORT — landing B3, the THIRD EVIDENCE landing

The cure landing's own four door reports enter `evidence/doors/`. This is the second half
of a split; **`build/evidence3/MAKER-REPORT.md` is the first, and it carries the shared
material in full** — the split rule, the guard runs for both packages, the perturbations
driven against this tooling's parent, the hygiene accounting, and everything I could not
do. This report gives what is B3's alone and points at that one for the rest.

Everything below is measured. The founder's checkout was never written to; every
execution ran in a clone under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bmaker2/`,
worker id 889 throughout.

---

## 1. WHY THESE FOUR RIDE A LANDING OF THEIR OWN

The split rule is **by the landing whose work each report doored; a landing's reports are
never split apart from one another** (B2's §1). The cure landing's four are **594,760
bytes** — the largest single block and more than half a 1,276,550-byte backlog against a
800,000-byte cap. They cannot share a landing with anything else, and splitting *them*
would put one landing's doors on two commits.

### The measured diff, by the door's own expression

Package applied to a clone of `main` at `68f5d7a`, the window run, the result committed:

```sh
git diff 68f5d7a..HEAD -- . ':(exclude)evidence/captures/' | wc -c
```

| | diff bytes | vs the 760,000 ceiling | vs the 800,000 cap |
|---|---|---|---|
| **B3, whole window output** | **620,696** | −139,304 | **headroom 179,304** |
| B2, whole window output | 709,871 | −50,129 | headroom 90,129 |

The package alone is 604,807; the banner (+79 lines), the `HANDOFF_LOG` entry (+35 lines)
and the re-derived doors README (8 changed lines) account for the remaining 15,889.
Contributors, `git diff --numstat`:

```
   8	8	evidence/doors/README.md
   898	0	evidence/doors/banner-door-cure.md
   2989	0	evidence/doors/code-door-cure.md
   669	0	evidence/doors/records-door-147.md
   4684	0	evidence/doors/scripts-door-cure.md
   79	0	fix_plan.md
   35	0	session/HANDOFF_LOG.md
```

### Re-measured on a post-C base — landing C staged its window while I worked

At 03:35 the founder's checkout went dirty with four staged paths — `tools/door.py`,
`packages/spine/tests/test_door_verdict.py`, `fix_plan.md`, `session/HANDOFF_LOG.md` —
which is landing C's own window, not mine. `HEAD` and `main` are still `68f5d7a`; nothing
in that tree is my hand's.

**C changes the door this landing is judged by, so I re-measured against it.** Read
`git diff --cached` (read-only), applied it to a clone as a stand-in for C's merge
(`6b19a8a`), re-filled, re-doored, and ran both windows there:

| | on `68f5d7a` | on the post-C stand-in `6b19a8a` | headroom to 800,000 |
|---|---|---|---|
| B2 | 709,871 | **709,859** | 90,141 |
| B3 | 620,696 | **620,684** | 179,316 |

Both reached **READY** with the same dirty counts (9 and 7) and the same doors README
figures (56 and 54).

C leaves `MAX_DIFF_BYTES = 800_000` and `MANIFEST_PREFIXES = ("evidence/captures/",)`
untouched. Its one change to the measurement is a second diff taken when a rename is
present, with `size = max(size, len(diff.encode()))`. **Neither of these landings has a
rename** — `git diff --name-status` over both yields only `A` and `M` — so the new branch
is a no-op for both and the figures above are what the cured door will read.

**When C merges, both landings must be re-filled.** That is forced, not remembered: the
pins carry `main  <sha40>` and the window refuses unless `git rev-parse main` equals it,
and the banner must be dated the day the window opens. Every marker is re-derived from
the tree by the fill, so a re-fill is one command.

---

## 2. WHAT B3 CARRIES

Every file is a byte-for-byte copy of the door's own report. **No byte of any of the four
was changed** — the staged `sha256` equals the source `sha256` for all four, which is the
difference between this landing and B2 (§4 there).

| file | bytes | sha256 (first 16) | kind | provenance | copied from |
|---|---|---|---|---|---|
| `banner-door-cure.md` | 67,883 | `1a46ac31c9c68999` | banner doors | `PROV_DOOR` | `build/cure/doors/` |
| `code-door-cure.md` | 160,135 | `1a7b85fc35b1c04f` | code doors | `PROV_DOOR` | `build/cure/doors/` |
| `records-door-147.md` | 56,817 | `f4bf5ae6a678fb21` | records doors | `PROV_DOOR` | `build/cure/doors/` |
| `scripts-door-cure.md` | 309,925 | `369cdaa94a3a450e` | scripts doors | `PROV_DOOR` | `build/cure/doors/` |
| **total** | **594,760** | | 4 kinds, one each | | |

These are the four doors of the landing that merged as pull request 147 — the commit
`main` sits on. **No basename collides with `main`**: `git ls-tree --name-only main
evidence/doors/` lists 50 reports plus the README and none of these four is among them.
Each places under a different one of the shared generator's six kinds, which is why this
landing's `KINDSPLIT` reads `1 records door, 1 banner door, 1 code door and 1 scripts
door` where B2's reads `3 code doors and 3 scripts doors`.

Provenance: four rows appended to `build/doors-provenance.py`, all `PROV_DOOR`. See B2's
§3 — the eight rows were appended in one block and nothing was removed.

---

## 3. THE GUARDS — GREEN WITH NO EDIT

```sh
SPINE_TEST_WORKER=889 python3 -m unittest packages.spine.tests.test_pii packages.spine.tests.test_fictional_register
   Ran 26 tests in 19.643s
   OK
SPINE_TEST_WORKER=889 python3 -m unittest -k STALE_REFUSAL packages.spine.tests.test_corpus
   Ran 1 test in 0.280s
   OK
```

**No id was dotted and no redaction of any kind was made in this package.** `DOTTEDIDS` is
`0` and `DOTTEDNOTE` is `none` — and both are measurements rather than omissions: the
fill drives `main`'s own `PHONE` pattern over all four reports and would refuse on a hit
before it could report a zero. The `DOTTED` pin list in `fill-banner-evidence4.py` is
empty and says so in its own comment, keeping the machinery for a later report that needs
it.

Other measured guard values for this package:

| marker | value | how |
|---|---|---|
| `PHONEHITS` | 0 | `main`'s `PHONE` minus `ALLOWED_PHONE`, plus `FICTIONAL_LOCAL_PHONE`, driven per file |
| `PINNEDTRAILER` | 3 | occurrences of the one address `_COMMIT_TRAILER` pins under `evidence/`; every other address would red |
| `STALEHITS` | 0 | either retired claim string, read from `test_corpus.py`'s own `stale` tuple |
| `WALLQUOTES` / `WALLFILES` | 54 / 4 | `NEVER_OPEN` names, read from `tools/session.py`'s tuple |
| `TOKENFILES` / `TOKENFILENAMES` | 2 / `records-door-147`, `scripts-door-cure` | `__[A-Z][A-Z0-9_]*__` over the package |

**All 54 wall-name occurrences were read line by line and classified.** Every one is either
a quotation of the `NEVER_OPEN` tuple itself or a decoy path under a scratch directory —
`walls/sheets/…`, `<W>/sheets/…`, `<x>/sheets/…`, `<W>/wallsym/sheets/…`. `code-door-cure.md`
alone carries 44, because it is the report of the door that attacked the wall hardest.
**Zero are references to a real walled file**, and `PYSEAL` proves separately that no
staged PATH is behind a wall and refuses on it.

---

## 4. THE TOOLING

| file | bytes | sha256 (first 16) |
|---|---|---|
| `build/fill-banner-evidence4.py` | 22,947 | `cdadd159abb2b67f` |
| `build/free-tree-window-evidence4.sh` | 38,812 | `09cb4167872786de` |
| `build/banner-evidence4-draft.md` | 4,938 | `76d4a869d34344e5` |
| `build/land-msg-evidence4-draft.txt` | 4,337 | `b035e1060b02424a` |
| `build/doors-provenance.py` (shared, appended) | 5,366 | `b3953b8461d3d4a1` |

### Derived from B2's, and here is the whole list

The two landings split one backlog and must measure it the same way, so B3's fill and
window are B2's with a **substitution list, each substitution asserted to apply exactly
once**. Nothing else differs. Applying a different set, or a set with a miss, would have
raised.

**`fill-banner-evidence4.py` — 13 substitutions:**

1. the docstring's opening (`SECOND`/`B2` → `THIRD`/`B3`, and what B3 carries)
2. the "WHY THE `3`" paragraph → "WHY THE `4`", plus a paragraph naming this derivation
3. the usage block
4. `A` → `build/evidence4/pkg`
5. `SPLIT` → `build/evidence3/pkg` (the siblings point at each other)
6–10. `DRAFT`, `OUT`, `MSG_DRAFT`, `MSG_OUT`, `PINS` → their `evidence4` names
11. the `DOTTED` pin list → `[]`, with the comment of §3 above
12. the `SPLITCOUNT` note text → `build/evidence3/pkg/`
13. the `MSGDIGEST` note text → `land-msg-evidence4.txt`

**`free-tree-window-evidence4.sh` — 16 substitutions:**

1–4. the header block: what the landing is, the package path, "WHY THE `4`" plus a
   paragraph naming this derivation, and the usage line
5–9. `A`, `BANNER`, `DOORED`, `MSG`, `PINS` → their `evidence4` names
10–12. the three `mktemp` templates → `evidence4-*`
13. the PHASE-1 sentinel grep → `THE CURE LANDING'S OWN FOUR DOOR REPORTS ENTER THE RECORD`
14. the PHASE-3 sentinel grep → the same phrase (checked wrap-safe)
15. the capture filename in the READY line
16. the `PY2` log-entry literal → this landing's own text

`bash -n` passes; the only `evidence3` strings left in the file are the two deliberate
prose references naming B2's window as the parent.

### The word floor, measured for THIS entry

Inheriting B2's `398` would have been a floor describing a different literal — the two log
entries differ. `PY2` was sed-extracted into a standalone file and run against a clean
clone of `main` at `68f5d7a`:

```
-- log entry generated and checked (409 words), type `landing`; not yet written
independent count: 409 words
```

`FLOOR = 403` — 409 minus six, the headroom B1's window used and its scripts door
accepted.

### Every marker, measured

| marker | value | how |
|---|---|---|
| `ADDS` | 4 | staged files, every one absent from `git ls-tree -r --name-only main` |
| `TOTALPATHS` | 7 | the package plus `fix_plan.md`, `session/HANDOFF_LOG.md`, `evidence/doors/README.md` |
| `PKGBYTES` | 594,760 | `os.path.getsize` over the staged package, summed |
| `PKGDIGESTS` | 4 pairs | `sha256(...)[:16]` per staged file |
| `MAINSHA` | `68f5d7a` | `git rev-parse --short main` |
| `MSGDIGEST` | `1aa1316d5ab85001` | `sha256` of the rendered land message, first 16, taken before the banner is filled |
| `DOORSBEFORE` / `DOORSAFTER` | 50 / 54 | `main`'s `evidence/doors/` minus `README.md`, plus the package |
| `KINDSPLIT` | `1 records door, 1 banner door, 1 code door and 1 scripts door` | per-kind counts under `RULES` sed-extracted from the ceremony script |
| `PROVDOOR` / `PROVCOORD` / `PROVUNSET` | 27 / 10 / 17 | the provenance split over the after-set; **sums to 54 = `DOORSAFTER`**, asserted |
| `SPLITCOUNT` / `SPLITBYTES` | 6 / 681,790 | `build/evidence3/pkg/`, minus anything already on `main` |
| `PENDING` / `PENDINGNAMES` | 1 / `banner-door-manifest2` | `ls build/manifest2/doors/` minus both packages, minus the tree |
| `LANDDATE` | 2026-09-11 | `datetime.date.today()`; the window refuses unless it equals `date +%F` |

Zero markers were measured and left unused in the two drafts. The `SPLITCOUNT` marker is
symmetric and self-correcting: after B2 lands, its six reports are on `main` and the
marker filters them out, so B3's banner will read `0` rather than a stale `6`.

### The land message

Rendered and re-wrapped at 80 columns
(`break_on_hyphens=False, break_long_words=False`) before its digest is taken, with the
subject line and the trailer block emitted verbatim. **The trailers were copied from
`build/land-msg-evidence-draft.txt`, never retyped** — `diff <(tail -2 …-evidence-draft.txt)
<(tail -2 …-evidence4-draft.txt)` is empty — and the window checks both, byte-for-byte, on
the message's last two lines.

---

## 5. THE DRY RUNS

Three fresh clones of `main` at `68f5d7a`, `LIBRATION_DRYRUN=1`, `SHA=68f5d7a`, run from a
scratch copy of the window whose default `LIBRATION_REPO` was `sed`-replaced with
`/nonexistent`.

| clone | dirty | doors README | banner sentinel | `fix_plan` | verdict |
|---|---|---|---|---|---|
| `s1` | **7** = 4 + 3 | 54 files, 27 door / 10 coordinator / 17 unestablished | 1, wrap-safe | +79 −0 | **READY** |
| `s2` | 7 | 54 files, 27/10/17 | 1 | +79 −0 | **READY** |
| `s3` | 7 | 54 files, 27/10/17 | 1 | +79 −0 | **READY** |

Every run: banner bindings hold (`it carries all 4 file digests, main 68f5d7a, and the land
message's 1aa1316d5ab85001`); all 4 copied files byte-identical to the staged package;
`doors README says 54; the directory holds 54`.

The perturbation battery — **seventeen drives: fourteen perturbations and three
controls** — was driven against this tooling's parent and is tabulated in **B2's §7**. The
fourteen are a left placeholder (P1); a moved staged byte with the pins hand-regenerated to
match (P2); an edit to a path already on `main`, at the fill and at the window (P3a, P3b);
an undeclared report at three layers — the fill, the window, and `PYANCHOR` over a report
already in the tree (P4a, P4b, P4c) — plus a declared-but-unplaceable name (P4c′) and a
provenance file missing `PROV_DOOR` (P4c″); the dry-run founder guard by device and inode
(P5); the repository-root check (P6); a stale banner date (P7); the ceremony script moved
aside (P8); and a mangled `Claude-Session` trailer (P9). The three controls are the
unperturbed run and the restorations after P2 and P9. Every refusal left the tree byte-identical to the clone it started from. The
sixteen apply here unchanged apart from the two sentinel strings, which are the only
behavioural difference between the two windows.

---

## 6. WHAT THIS LANDING DOES NOT CLAIM

It re-adjudicates nothing. Each of these four reports is a record of what its door measured
on the day it was written, against the commit it names; carrying it into the repository
makes it retrievable, not correct. **In particular it does not re-open the cure landing.**
`records-door-147.md` is that landing's records door and pull request 147 is already
merged — `main` is `68f5d7a`, which is that merge. Carrying the report changes nothing
about the verdict it already gave.

`banner-door-manifest2.md` is not here and rides a later landing, for two measured reasons
given in **B2's §8a**: its verdict is `BANNER REFUSED` and it will gain a delta round when
that banner is cured, and adding it to B2 measures 759,310 bytes — 690 under the ceiling
and only 40,690 under the cap. The manifest2 landing's records door does not exist yet; it
comes after that landing's pull request. **The door reports of this landing are written
after it and ride a later one.**

---

## 7. CUSTODY

Founder's checkout **clean at `68f5d7a`** at the start and at the close — `git status
--porcelain | wc -l` = 0, `HEAD` and `main` both `68f5d7a`. No `free-tree-window-*.sh` was
ever run against it. No render file left in `build/`: `banner-evidence4.txt`,
`banner-evidence4-as-doored.txt`, `land-msg-evidence4.txt` and
`evidence4-package-pins.txt` were written for the rehearsals and removed, so no banner sits
there ahead of a banner door. No `__pycache__` or `.pyc` created. The package holds no
symlink, no `.DS_Store` and no bytecode — driven, count 0. B1's files untouched. Worker
889 throughout; no model called, no GitHub post, no wall opened. Full accounting in
**B2's §9**.

---

# DELTA — 2026-09-11, the fifth report, and three markers that were counting the wrong set

The coordinator closed the loose end this report's §8c (in B2's) named: the eleventh
report nobody had placed joins B3. Building that surfaced two more markers with the same
defect as the one that hid it, and both are fixed at the root.

## D1. `code-door-model.md` JOINS B3

| | |
|---|---|
| source | `build/model/doors/code-door-model.md` |
| bytes | **85,117** — the coordinator's figure, verified |
| lines | 1,499 |
| sha256 (first 16) | `a53018f95ce09c40` — **unchanged in the staged copy**; no byte was edited |
| kind | code doors, under the shared generator's own extracted rules |
| provenance | `PROV_DOOR`, appended |
| on `main`? | no — `git ls-tree --name-only main evidence/doors/` does not list it |

`cmp` against the source is byte-identical. B3 now carries **5** reports, **679,877 bytes**.

**The guards, re-run on a clone of `main` at `68f5d7a` with the five-file package applied
and committed, `SPINE_TEST_WORKER=889`:**

```
python3 -m unittest packages.spine.tests.test_pii packages.spine.tests.test_fictional_register
   Ran 26 tests in 21.128s
   OK
python3 -m unittest -k STALE_REFUSAL packages.spine.tests.test_corpus
   Ran 1 test in 0.276s
   OK
```

**No id needed dotting.** `DOTTEDIDS` stays `0`, `DOTTEDNOTE` stays `none`, and both remain
measurements rather than omissions — the fill drives `main`'s own `PHONE` pattern over all
five reports and would refuse on a hit before it could report a zero.

**The measured diff, `git diff 68f5d7a..HEAD -- . ':(exclude)evidence/captures/' | wc -c`
on a clone with the window run and committed:**

| | before this delta | **now** | headroom to the 800,000 cap |
|---|---|---|---|
| B3 | 620,696 (4 reports) | **708,872** (5 reports) | **91,128** |

Still under the 760,000 ceiling this split was drawn to. **`main` has not moved** — it is
`68f5d7a`, and landing C's gate is running on the founder's checkout with four staged
paths, so there is no post-C base to measure against yet. The post-C rehearsal in §1 above
(a stand-in built from C's staged diff) showed the shift is about **12 bytes**; when C
merges, both landings must be re-filled, and that is forced rather than remembered — the
pins carry `main  <sha40>` and the window refuses unless `git rev-parse main` equals it.

## D2. THIS LANDING IS NO LONGER "THE CURE LANDING'S FOUR", AND SAYS SO

A fifth report means the sentinel, the subject, three draft paragraphs and the log entry
were all describing a landing that no longer exists. Every one was changed, not left:

- **sentinel**, in the window's PHASE-1 grep and PHASE-3 wrap-safe read-back:
  `THE CURE LANDING'S OWN FOUR DOOR REPORTS ENTER THE RECORD` →
  **`THE CURE LANDING'S DOOR REPORTS AND A FIFTH NOBODY HAD PLACED ENTER THE RECORD`**
- **land-message subject**: `evidence: the cure landing's door reports, and a fifth nobody
  had placed` — 72 characters. The first attempt was 87 and **the fill refused it**:
  `REFUSE: 1 land-message line(s) exceed 80 columns after the re-wrap`. The subject is one
  of the two paragraphs the re-wrap emits verbatim, so the width check is the only thing
  standing between a long subject and a commit whose subject is two lines.
- **`KINDSPLIT`** now reads `1 records door, 1 banner door, 2 code doors and 1 scripts
  door`, derived, and still sums to `ADDS`.
- **the log entry** gained a paragraph naming the fifth report and why it was missed.

**The word floor was re-measured, not carried.** `PY2` sed-extracted and run standalone
against a clean clone of `main` at `68f5d7a`:

```
-- log entry generated and checked (477 words), type `landing`; not yet written
independent count: 477 words
```

`FLOOR = 471`. It was 403 for the four-report entry, which measured 409. **A floor left at
403 would have described the entry this one replaced and passed anything** — the same
defect B1's door named at 7b, met a second time and cured the same way.

## D3. TWO MARKERS WERE COUNTING THE WRONG SET — FIXED AT THE ROOT

`code-door-model.md` sat on disk, unstaged and undeclared, through two whole landings. It
was not bad luck: **nothing in this family of tooling counted over the whole campaign.**
B1's split marker named one sibling directory; my `PENDING` marker named one landing's
door directory. Both are blind by construction the moment a third package exists, and B4
made that concrete — its first fill reported `PENDING 2`, naming `code-door-manifest2` and
`scripts-door-manifest2`, **which B2 carries.** A marker that names carried reports as
pending is the same failure that hid the eleventh, pointed the other way.

Both are now derived over globs, in all three fills:

| marker | was | now |
|---|---|---|
| `PENDING` / `PENDINGNAMES` | `ls build/manifest2/doors/` minus this package and one sibling | every `.md` under `build/*/doors/` that is on **no** `build/evidence*/pkg` and not on `main` |
| `SPLITCOUNT` / `SPLITNAMES` / `SPLITBYTES` | one named sibling directory | **every other** `build/evidence*/pkg`, restricted to `evidence/doors/` |

Measured after the fix, on `main` at `68f5d7a`:

| | `PENDING` | `SPLITCOUNT` | `SPLITBYTES` |
|---|---|---|---|
| B2 | **0** | 8 | 909,109 |
| B3 | **0** | 9 | 911,022 |
| B4 | **0** | 13 | 1,532,065 |

**`PENDING 0` on all three is the close.** Every door report the campaign has written is
now on a landing's package or on `main`; the only report still owed is one that does not
exist yet.

Two things the fix had to learn, both driven rather than reasoned:

- the glob `build/evidence*/pkg` also matches **B1's** package, which carries
  `evidence/verify/`, a gate capture and an appended record. The undeclared-split check
  demanded a provenance row for each and refused on 36 raw artifacts. The split is now
  restricted to `evidence/doors/`, which is the only tree the provenance dict covers.
- B1's package is the landing *ahead*, not behind, so `"more are staged and ride the next
  evidence landing"` was wrong in both directions. Every draft now says **"staged under
  another evidence landing's package and absent from `main`"** — order-neutral and true
  whichever lands first.

## D4. B1'S HELD-BACK FIGURE IS STALE AGAIN — FLAGGING, NOT EDITING

The coordinator reports having taught B1's fill to read `evidence3` **and** `evidence4`,
giving `SPLITCOUNT 10, 1,276,550 bytes`. Both numbers moved while this delta ran:
`evidence4` gained `code-door-model.md` (+85,117) and `evidence5` now exists
(+58,834), so the true held-back set is **12 reports, 1,420,501 bytes**. Measured, not
estimated: 6 + 5 + 1 files, 681,790 + 679,877 + 58,834 bytes.

**B1's files are not mine to edit.** The durable fix is the one applied here — glob
`build/evidence*/pkg` rather than name two directories — and it is three lines.

## D5. WHAT WAS RE-DRIVEN, AND WHAT DID NOT MOVE

Fresh clones of `main` at `68f5d7a`, `LIBRATION_DRYRUN=1`, the window run from a scratch
copy whose default `LIBRATION_REPO` was `sed`-replaced with `/nonexistent`:

| | runs | dirty | doors README | log entry | verdict |
|---|---|---|---|---|---|
| B3 | 2 | **8** = 5 + 3 | 55 files, 28 door / 10 coordinator / 17 unestablished | 477 words | **READY** |
| B2 (regression — its fill and drafts changed too) | 1 | 9 = 6 + 3 | 56 files, 29/10/17 | 404 words | **READY** |
| B4 | 2 | 4 = 1 + 3 | 51 files, 24/10/17 | 422 words | **READY** |

Every run: banner bindings hold, all copied files byte-identical to the staged package,
`doors README says N; the directory holds N`. B2's diff is now **710,321** (headroom
89,679) — it moved by 450 bytes because its own banner grew when the split sentence was
corrected.

Unchanged by this delta: the split rule, the guard oracle, the perturbation battery of §7
in B2's report (the two sentinel strings are the only behavioural difference between the
windows), and the custody accounting of §9 there. The founder's checkout reads **`main 68f5d7a`,
`HEAD b47aa3b`, dirty 0** at the close: landing C's gate ran while this delta was built and
has now committed its landing, which is not yet merged. **`main` has not moved, so every
figure above stands, and nothing in that tree is my hand's.**
No render file was left in `build/`; all twelve were removed after the rehearsals.

---

# DELTA 2 — 2026-09-11, B2's code door reached this landing too

`build/evidence3/doors/code-door-evidence3.md` doored B2 and its findings touch tooling
this landing shares. **Nothing above is edited; where a figure below disagrees, the later
one is the measurement.** The full round is in `build/evidence3/MAKER-REPORT.md` DELTA 2.

| stated above | superseded by |
|---|---|
| `WALLQUOTES` / `WALLFILES` **54 / 4** | **219 / 5**, over the whole wall |
| tooling digests (§4, D-round) | the table below |
| diff **708,872** | **709,337** |

**SERIOUS 3 — the whole wall.** This landing's fill and window read `NEVER_OPEN` (4 walls)
and never `NEVER_OPEN_SUBSTR` (`("DOSSIER", ".env")`), where `tools/session.py:591`
enforces both. Both now parse both, refuse if either regex fails or yields an empty list,
and the window prints `(4 walls, 2 name substrings)`. The count re-derives from **54 in 4**
to **219 in 5** — a subset had been stated as a total. The banner's classification was
widened from two limbs to four: a quotation of the two tuples, a list of what a door
declares it did not open, a decoy path under a scratch directory built to test the wall, or
a row of a probe table. **B3's 219 were bucketed by predicate with the residual sampled,
not read line by line** — B2's 35 were read one by one, and that difference is stated
rather than smoothed over. Zero point at a real walled file; the machine-checked claim
remains the window's, over all six walls.

**SERIOUS 1/2, ported as guards.** This package needs neither cure — all five of its copies
are byte-identical to their sources and none carries a dotted id — but both checks are in
its fill regardless, because a later report may need them: the staged bytes must still
equal the door's own file under `build/*/doors/` (naming the strict-prefix case, which is
how a copy of a still-growing report goes stale), and a dotted copy must carry the landed
`> *Landed copy, marked redaction: …*` note at line 3. A new marker, `BYTEFORBYTE`, counts
the files proven equal — **5 of 5 here** — and the banner states it instead of asserting
"byte-for-byte".

**Re-driven.** `SPINE_TEST_WORKER=889 python3 -m unittest packages.spine.tests.test_pii
packages.spine.tests.test_fictional_register` → `Ran 26 tests in 20.959s` … `OK`;
`-k STALE_REFUSAL packages.spine.tests.test_corpus` → `Ran 1 test in 0.313s` … `OK`. A
fresh clone of `main` at `68f5d7a`: **READY, dirty 8 = 5 + 3**, doors README 55 files /
28 door / 10 coordinator / 17 unestablished, log entry 477 words, **diff 709,337 bytes**,
headroom **90,663**.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence4.py` | 27,911 | `4b883aece946fb87` |
| `build/free-tree-window-evidence4.sh` | 40,221 | `8d15b8941910ecad` |
| `build/banner-evidence4-draft.md` | 6,158 | `ed01da84822be836` |
| `build/land-msg-evidence4-draft.txt` | 5,552 | `d3a1e3ea56ea720b` |
| `build/doors-provenance.py` | 5,950 | `d33498d81f4aa951` |

Package unchanged: five reports, 679,877 bytes, every digest as in the D-round table.
Founder's checkout never written to — branch
`door-the-door-no-longer-inlines-what-its-manifest-says-it-ex`, `HEAD b47aa3b`,
`main`/`origin/main` `68f5d7a`. Worker 889; render files removed; B1's files untouched.

---

# DELTA 3 — 2026-09-11, B3's code door: two typed sentences and a count that named the wrong thing

`build/evidence4/doors/code-door-evidence4.md` returned **CODE SAFE with findings**. Its
SERIOUS 2 and MINOR 3 are closed below. **Nothing above is edited; the figures here
supersede.**

| stated above | superseded by |
|---|---|
| whole-window diff **709,337** | **709,726** |
| `WALLQUOTES` framing *"Every one is inside a report whose subject is the wall"* | five limbs plus a derived exception — §F2 |
| tooling digests (DELTA 2) | §F3 |

## F1. SERIOUS 2 — two typed sentences, both now derived

The door found the two claims in this banner that carried **no marker at all**, so the fill
passed them through and they reached the filled banner:

**(a) *"more than half a 1,276,550-byte backlog"*.** The door's arithmetic is right and I
re-drove it: `594,760 / 1,276,550 = 46.59 %` — **not more than half, short by 43,515 B** —
and the denominator was one instant's `evidence3 + evidence4-as-four`, already stale. **Both
halves of that sentence were typed; neither is now.** Three new markers, all derived from
the walk the split block already does:

| marker | B2 | B3 | B4 | how |
|---|---|---|---|---|
| `BACKLOGCOUNT` | 14 | 14 | 14 | this package's reports plus every other `build/evidence*/pkg`'s, minus anything on `main` |
| `BACKLOGBYTES` | 1,625,836 | 1,625,836 | 1,625,836 | bytes of the same, summed |
| `SHARE` | 44.1 % | **41.8 %** | 3.6 % | this package's bytes over `BACKLOGBYTES` — a division, not a word |

**14 reports / 1,625,836 B is the door's own independent figure at 04:31, to the byte.**
The claim the door confirmed as true — that the cure block is the largest of any single
landing's — is kept, and now says only that: *"The cure landing's block is the largest of
any single landing's, which is why it rides a landing of its own rather than being split
apart from itself."* No proportion is asserted in prose.

**(b) *"this is the second of the two"*.** Door reports sit in **four** packages, and the
banner contradicted itself nine lines later where its own `__SPLITCOUNT__` filled as 9
across three others. Two more derived markers:

| marker | B2 | B3 | B4 | how |
|---|---|---|---|---|
| `PKGSWITHDOORS` | 4 | 4 | 4 | `build/evidence*/pkg` packages holding ≥1 door report absent from `main` |
| `ORDINAL` | second | **third** | fourth | this package's place among them, sorted by directory name |

The fill **refuses** if its own package holds no unlanded door report, and refuses if there
are more packages than it has ordinal words — so a fifth package is a refusal, not a wrong
word.

**The same check was run on B2's and B4's drafts, as asked, and both had the same defect:**
B2 said *"this is the first of the two"* and B4 said *"Ten door reports queued behind that
ruling"* and *"this is the last of the split"* — a typed count, a typed total and a typed
position. All three are replaced by the five markers above. Every draft now carries the
same derived sentence and none carries a proportion, a total or an ordinal that a hand
typed.

## F2. MINOR 3 — the wall count, stated as what it counts

The count includes six `.env` hits that fall inside `os.environ` in reviewed Python in
`code-door-model.md`, whose subject is the door's model rule and not the wall. That file is
also the whole reason `WALLFILES` reads 5 rather than 4.

**Both cures the door offered, taken together, because each is one clause:**

1. the sentence is worded as what it measures — *"occurrences of the **six spellings** of
   the never-open wall"* — so it is true as counted;
2. a derived marker states the exception rather than a rule silently excluding it.
   **Nothing is subtracted from `WALLQUOTES`.** `WALLENVIRONNOTE` fills, for B3, as:

> The count is of the six wall spellings as strings, so 6 of those occurrences — all in
> `code-door-model` — are the `.env` inside `os.environ` in reviewed Python, which names
> no wall.

and for B2 and B4, where there are none, as: *"The count is of the six wall spellings as
strings; none of these falls inside a longer word such as `os.environ`."* Either way the
sentence is measured, so it cannot go stale against a package that changes.

The framing clause also gained the fifth limb the door's own bucket table shows — **26 of
the 219 are the substring rule's deliberate near-misses** (`.envrc`, `.env.example`,
`my.environment`), names chosen *because* they are not walled. The banner now lists five
limbs and the exception, instead of a universal with one class outside it.

**NIT 4 is not closed and is not mine to close.** `code-door-cure.md` records the cure
landing's `fix_plan.md` at `+92` and `records-door-147.md`, carried in the same package,
gives `+94`. Two carried records disagree; the banner's standing sentence — *"Where two of
these reports disagree, the disagreement is the record and is left standing"* — is exactly
what this landing claims to do, and editing either report to agree would be the forgery
this landing exists to avoid.

## F3. RE-DRIVEN

Fresh clones of `main` at `68f5d7a`, `LIBRATION_DRYRUN=1`, the window run from a scratch
copy whose default `LIBRATION_REPO` was `sed`-replaced with `/nonexistent`:

| | dirty | **diff bytes** | verdict |
|---|---|---|---|
| **B3** | **8** = 5 + 3 | **709,726** | **READY** |
| B2 | 9 = 6 + 3 | 746,985 | READY |
| B4 | 4 = 1 + 3 | 76,112 | READY |

No marker measured and unused in any of the six drafts. Headroom to the 800,000 cap:
B2 **53,015**, B3 **90,274**, B4 **723,888**.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence4.py` | 31,487 | `9ef1cd77587c720c` |
| `build/banner-evidence4-draft.md` | 6,385 | `87230fbcbd7dc95f` |
| `build/land-msg-evidence4-draft.txt` | 5,771 | `9330f58c6ee992c8` |
| `build/free-tree-window-evidence4.sh` | 40,221 | `8d15b8941910ecad` (unchanged — this round touched no window) |

Sibling tooling, changed by the same two cures: `fill-banner-evidence3.py` 31,057
`acc38a127dfb58ea`, `banner-evidence3-draft.md` 6,443 `da97ca0d47d0d375`,
`land-msg-evidence3-draft.txt` 5,789 `bd21a9fc9aba7880`; `fill-banner-evidence5.py` 33,570
`24d2356cfdbc17ec`, `banner-evidence5-draft.md` 5,855 `397f4a346d02c293`,
`land-msg-evidence5-draft.txt` 5,243 `df1e7c4218fb81a4`. Packages unchanged in all three.

Founder's checkout never written to — branch
`door-the-door-no-longer-inlines-what-its-manifest-says-it-ex`, `HEAD b47aa3b`,
`main`/`origin/main` `68f5d7a`. Worker 889; render files removed; B1's files untouched.

---

# DELTA 4 — 2026-09-11: the log entry's typed count, the fraction that did not divide, the anchor-order hole, and everything re-measured on `main` at `4133a2b`

A second maker took this over. **Nothing above this line is edited.** Where a figure below
disagrees with one above it, the later one is the measurement, and the SUPERSEDED INDEX at
the end names every figure that moved. The full round — the pre-proof mechanism, the eleven
findings of B2's own scripts door, the split proposal and the custody accounting — is in
`build/evidence3/MAKER-REPORT.md`'s `## DELTA 4`. This section gives what is B3's alone.

**`main` HAS MOVED.** Pull request 148 merged: `main` is **`4133a2b`**, not `68f5d7a`.
Every figure above was measured against `68f5d7a`. Everything here was re-driven on fresh
clones of `4133a2b`, scratch `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bmaker3/`,
worker id **919**. The founder's checkout was cloned from and never written to.

## H1. F-3 (SERIOUS) — THE LOG ENTRY THAT LANDS SAID "ALL FOUR REPORTS"

B3's scripts door found the entry generated into `session/HANDOFF_LOG.md` telling the record
that *"the tree's own person-data guard was driven over **all four** reports"* on a landing
that carries five — four bullets after the same entry says *"A FIFTH REPORT RIDES WITH
THEM."*

**Cured at the root rather than by one word.** `PY2` now takes `$n` — the count PHASE 1
validated — as its third argument and renders the numeral through a `WORDS` map, refusing if
it has no word for the count. The next report to join this landing cannot leave the bullet
behind, because the bullet no longer holds a number of its own.

```
- **what this entry corrects** … The tree's own
  person-data guard was driven over all %s reports and reds none of them …
    % (stamp, sha, sha, WORDS[NPKG])
```

Driven: the entry now generates **`all five reports`**, from `n = 5`.

## H2. B3's CODE DOOR, SERIOUS 2(a) — "MORE THAN HALF" WAS STILL IN THE LOG ENTRY

The previous maker's unrecorded DELTA-3 round replaced the typed fraction in the drafts with
the derived `SHARE`. **It did not reach `PY2`.** The entry that lands still said the cure
landing's block was *"the largest single block in the backlog, and more than half of it"* —
and 594,760 / 1,276,550 is **46.59 %**, short of half by 43,515 bytes, against a denominator
that was itself stale. The window is the file that generates the entry, and the windows were
untouched by that round.

**The false half is removed; the true half is kept.** The entry now reads *"the largest
single block in the backlog, which is why they ride a landing of their own"*. I re-measured
the surviving claim rather than trusting it — every landing's block, over every staged
package and `main`:

| landing's block | bytes |
|---|---|
| **cure** | **594,760** |
| manifest2 | 369,994 |
| ruling | 325,942 |
| identity | 187,190 |
| evidence (B1) | 125,983 |
| model | 85,117 |

Measured over every staged package and `main` at 05:12: cure = 67,883 + 160,135 + 56,817 +
309,925; manifest2 = 97,312 + 160,892 + 58,834 + 52,956; ruling = 103,787 + 155,544 +
66,611; evidence = 40,297 + 85,686. **The cure block is the largest.** The banner's neighbouring clause was reworded the same way: *"the cure landing's
four are the largest block any one landing's doors make up, which is why they were kept
together here rather than divided between two packages."*

## H3. THE SPLIT RULE THIS LANDING ASSERTED IS NOT THE RULE IN FORCE

B2's scripts door (F-7) and this landing's own code door (SERIOUS 2b) both recorded it:
*"the backlog is split by the landing whose work each report doored"* is false — the ruling
landing's reports ride B1 and B2, and the manifest2 landing's ride B2 and B4. Both of this
landing's drafts now say what the split is: by what was final when each package was staged
and by what fits under the cap, **not** by a rule that keeps one landing's reports together,
naming the two landings whose reports are split. No marker fixes a rule that was never true.

## H4. THE WINDOW'S OWN CURES, ALL SHARED WITH B2 AND B4

Fourteen cures went into all three windows and three into all three fills. They are
tabulated with their drives in `build/evidence3/MAKER-REPORT.md` DELTA 4 §G1–G3; in one line
each, this window now carries: the **PHASE-1 pre-proof** that runs the extracted doors
generator against a mirror of the after-state and binds its README digest into PHASE 3; the
**anchor ORDER** check; `RULES` and `KINDS` **extracted** from the shared generator rather
than restated; `$copied` compared with `$n` and a read-back loop that **counts its own
iterations**; writability of **every destination**, inside the loop over the copied paths; a
**duplicate pins** refusal; the three bindings **anchored on their own sentences** plus a
fourth over the pins file as a whole; `$MSGDOORED` as a proved input, `cmp`'d; the splice
guard on **both** renders; exactly **one ⟢-date**; `$TMPDIR` proved absolute, a directory and
writable **before the first `mktemp`**; the **trap installed before the first `mktemp`**; the
trailers checked **in order**; and the founder guard failing **closed** on a `stat` error.

**The three arms of the anchor-order hole, driven against this landing's own window:** they
are driven in B2's report on the shared shape; this window is byte-identical to B2's in every
block they touch, differing only in the package path, the sentinel, the log-entry literal and
`EXPECTED_DIRTY`.

**B3's own F-6 — the fill's symlink refusal inspected files only.** `os.walk` puts a symlinked
DIRECTORY in `dirs`, so a link holding a smuggled report returned rc 0 and was silently
omitted from what the fill measured. All three fills now test **every entry, directories
included**, with `os.lstat` through `os.path.islink`, and the package directory itself.
Driven: a symlinked directory holding `code-door-smuggled.md` →
`REFUSE: the staged package holds symlink(s): ['evidence/doors/sub'] — a landing copies
bytes, not links` (was: rc 0, no refusal).

**B3's own F-7 — the fill still called this a four-report landing, twice.** Both are gone:
the docstring now reads *"the cure landing's own, and one the campaign had never staged"*,
and the `DOTTED` comment *"driven over every staged report above"*.

## H5. THE WORD FLOOR, RE-MEASURED — AND THE OLD ONE HAD ZERO HEADROOM

`PY2` sed-extracted into a standalone file and run against a clean clone of `4133a2b` with
`n = 5`:

```
-- log entry generated and checked (471 words), type `landing`; not yet written
independent count: 471
```

The entry LOST six words when the false fraction came out. **The old floor was 471 — exactly
the new entry's length**, so it would have passed with zero headroom and described the entry
it replaced. `FLOOR = 465`.

## H6. EVERY MARKER, RE-DERIVED ON `4133a2b`

| marker | B3 |
|---|---|
| `ADDS` / `TOTALPATHS` | 5 / 8 |
| `PKGBYTES` | 679,877 — unchanged, no byte of any copy moved |
| `PKGDIGEST` | `812e5f74e5cbe2bc` |
| `MSGDIGEST` | `ad8384df7c17af25` |
| `MAINSHA` | **`4133a2b`** |
| `DOORSBEFORE` / `DOORSAFTER` | 50 / 55 |
| `KINDSPLIT` | 1 records door, 1 banner door, 2 code doors and 1 scripts door |
| `PROVDOOR` / `PROVCOORD` / `PROVUNSET` | 28 / 10 / 17 — sums to 55 |
| `BYTEFORBYTE` | **5 of 5** |
| `DOTTEDIDS` / `DOTTEDNOTE` | 0 / none — measurements, not omissions |
| `PHONEHITS` / `PINNEDTRAILER` / `STALEHITS` | 0 / 3 / 0 |
| `WALLQUOTES` / `WALLFILES` | 219 / 5 |
| `TOKENFILES` | 2 |
| `BACKLOGCOUNT` / `BACKLOGBYTES` / `SHARE` / `PKGSWITHDOORS` / `ORDINAL` | 15 / 1,688,986 / 40.3 % / 4 / third |
| `SPLITCOUNT` / `SPLITBYTES` | 10 / 1,009,109 |
| `PENDING` | **5** |
| `LANDDATE` | 2026-09-11 |

**Zero markers measured and unused.** **All five carried copies are still byte-identical to
their live sources** — re-checked at 05:12, `cmp` clean on all five; only B2's
`scripts-door-evidence2.md` went stale in this round, twice.

## H7. THE GUARDS AND THE HAPPY PATH

Clone of `main` at `4133a2b`, package applied and the window's output committed,
`SPINE_TEST_WORKER=919`:

```
python3 -m unittest packages.spine.tests.test_pii packages.spine.tests.test_fictional_register
   Ran 26 tests in 22.095s
   OK
python3 -m unittest -k STALE_REFUSAL packages.spine.tests.test_corpus
   Ran 1 test in 0.336s
   OK
```

Fresh clone, `LIBRATION_DRYRUN=1 SHA=4133a2b`, the window run from a scratch copy whose
default `LIBRATION_REPO` was `sed`-replaced with `/nonexistent`:

**READY — rc 0, dirty 8 = 5 + 3**, doors README **55 files / 28 door / 10 coordinator / 17
unestablished**, log entry **471 words** against a floor of 465, `fix_plan +110 −0`, all five
copied files byte-identical to the staged package, 0 temporaries, the pre-proof's README
digest equal to the real run's.

**The cap, by the door's own expression** on a clone with the whole window output committed:

```sh
git diff 4133a2b..HEAD -- . ':(exclude)evidence/captures/' | wc -c   ->  710230
```

**710,230 bytes** — 49,770 under the 760,000 ceiling, **89,770 under the 800,000 cap**.
`git diff --name-status` yields only `A` and `M`, no rename, so landing C's second-diff
branch is a no-op here.

**A re-fill is coming.** The founder's checkout went dirty at 05:0x with 44 staged paths,
which is **B1's own window output** — when it merges, `evidence/doors/` gains two files on
`main`, `DOORSBEFORE` becomes 52 and every split marker moves. All derived; a re-fill is one
command, and it is forced rather than remembered by the pins' `main  <sha40>` line.

## H8. THE ARTIFACTS AFTER THIS ROUND

| file | bytes | sha256[:16] | change |
|---|---|---|---|
| `build/free-tree-window-evidence4.sh` | 50,699 | **`f4f206af44fbbaa0`** | +213 −63 over 22 hunks, 670 → 821 lines |
| `build/fill-banner-evidence4.py` | 32,856 | **`562c3279262a85d1`** | +27 −6 over 5 hunks, 543 → 564 lines |
| `build/banner-evidence4-draft.md` | 6,850 | **`c40087be628ee73a`** | +13 −7, 83 → 89 lines |
| `build/land-msg-evidence4-draft.txt` | 6,077 | **`c3c4d50e427b87cf`** | +9 −5, 63 → 67 lines |
| `build/doors-provenance.py` | 6,415 | **`daae31763eef0e41`** | +6 −0, appended only |

Package unchanged: `banner-door-cure.md` 67,883 `1a46ac31c9c68999`; `code-door-cure.md`
160,135 `1a7b85fc35b1c04f`; `code-door-model.md` 85,117 `a53018f95ce09c40`;
`records-door-147.md` 56,817 `f4bf5ae6a678fb21`; `scripts-door-cure.md` 309,925
`369cdaa94a3a450e`. **679,877 bytes, five files, no byte edited.**

## H9. CUSTODY

Founder's checkout cloned from and **never written to** — `HEAD` and `main` both `4133a2b`;
its 44 staged paths at my close are B1's window output and none is my hand's. No window was
ever run against it. No render file left in `build/`. No `__pycache__`, no `.pyc`. B1's files
untouched. `build/doors-provenance.py` appended to only, byte prefix proven. Worker **919**;
no model called, no GitHub post, no wall opened.

---

# SUPERSEDED INDEX — DELTA 4

| stated earlier | in | superseded by |
|---|---|---|
| every figure measured against `main` **`68f5d7a`** | all sections above | **`4133a2b`** |
| diff 620,696 → 708,872 → **709,337** | §1, D1, DELTA 2 | **710,230** |
| tooling digests `4b883aece946fb87` / `8d15b8941910ecad` / `ed01da84822be836` / `d3a1e3ea56ea720b` / `d33498d81f4aa951` | DELTA 2 | **`562c3279262a85d1`** / **`f4f206af44fbbaa0`** / **`c40087be628ee73a`** / **`c3c4d50e427b87cf`** / **`daae31763eef0e41`** |
| `FLOOR = 471`, entry 477 words | D2 | **465**, entry **471 words** — the old floor had zero headroom |
| `MSGDIGEST 1aa1316d5ab85001` | §4 | **`ad8384df7c17af25`** |
| *"more than half a 1,276,550-byte backlog"* | §1 and the log entry | **removed** — 46.59 % of a stale denominator; the "largest single block" half is kept and re-measured — H2 |
| *"the guard was driven over all four reports"* | the log entry | **derived from `n`** — renders `all five reports` — H1 |
| *"the backlog is split by the landing whose work each report doored"* | §1 and the drafts | **not the rule in force** — H3 |
| `SPLITCOUNT` 9 / 911,022 | DELTA 2 / D3 | **10 / 1,009,109** |
| `PENDING` **0**, *"`PENDING 0` on all three is the close"* | D3 | **5** — a measurement, never a close (its own code door's NIT 6) |
| `PROVENANCE` 64 entries | D3 | **65** |
| the guard runs at worker **889** | §3, DELTA 2 | re-driven at worker **919** on `4133a2b` — H7 |

---

# DELTA 5 — 2026-09-11: the log entry still asserted the split rule its own banner had retired

`build/evidence4/doors/code-door-evidence4.md`'s delta round returned **CODE SAFE** with a new
**SERIOUS 7**: DELTA 4's H3 retired *"the backlog is split by the landing whose work each report
doored"* from both drafts, but the `PY2` literal in `build/free-tree-window-evidence4.sh` — the
entry that lands in `session/HANDOFF_LOG.md` — still said *"the reports of one landing are kept
together and the backlog is split between landings rather than within one."* The banner and the
land message said the opposite in the same landing. **The drafts were cured and the window was
not**, which is the same shape as DELTA 4's H2: the windows are a fourth place the prose lives.

**Cured.** The clause now states the split as the drafts do, and keeps the one half that is
measured:

> *"…the largest single block any one landing's doors make up, which is why they were kept
> together here rather than divided between two packages. The backlog is split across evidence
> landings by what was final when each package was staged and by what fits under the cap the
> records door reads the whole diff against, NOT by a rule that keeps one landing's reports
> together: the ruling landing's reports and the manifest2 landing's each ride two different
> evidence landings."*

**B2's and B4's entries were checked for the same sentence and carry none** — `grep` for
`kept together`, `split by`, `split between`, `one landing`, `whose work each` and
`rides a landing of its own` over both `PY2` blocks returns nothing. B3 was the only one.

**The floor was re-measured, not carried.** `PY2` sed-extracted into a standalone file and run
against a clean clone of `main` at `4133a2b` with `n = 5`:

```
-- log entry generated and checked (499 words), type `landing`; not yet written
independent count: 499
```

`FLOOR = 493`. DELTA 4's floor of 465 would have passed the new 499-word entry, so it was not
wrong — but it would have described the entry this one replaces, which is the 7b defect, and the
comment's own "PREVIOUS ROUND" line now reads 471/465.

**Re-driven**, fresh clones of `4133a2b`, `LIBRATION_DRYRUN=1`, the window run from a scratch copy
whose default `LIBRATION_REPO` was `sed`-replaced with `/nonexistent`:

| | dirty | log entry | diff bytes | verdict |
|---|---|---|---|---|
| **B3** | **8** = 5 + 3 | **499 words**, floor 493 | **710,427** (+197) | **READY** |
| B2 (regression) | 9 = 6 + 3 | 416 words | 758,310 — unchanged | READY |
| B4 (regression) | 5 = 2 + 3 | 493 words | 132,153 — unchanged | READY |

| file | bytes | sha256[:16] |
|---|---|---|
| `build/free-tree-window-evidence4.sh` | **50,910** | **`ac63616e4b518a4d`** |

Nothing else moved: `build/fill-banner-evidence4.py` `562c3279262a85d1`,
`build/banner-evidence4-draft.md` `c40087be628ee73a`,
`build/land-msg-evidence4-draft.txt` `c3c4d50e427b87cf`,
`build/doors-provenance.py` `daae31763eef0e41`, and the package's five files are unchanged at
679,877 bytes. Founder's checkout cloned from and never written to; B1's files untouched; no
render file left in `build/`; worker **919**; scratch removed.

| stated in DELTA 4 | superseded by |
|---|---|
| diff **710,230** | **710,427** |
| `FLOOR = 465`, entry **471 words** | **493**, entry **499 words** |
| window `f4f206af44fbbaa0` (50,699 B) | **`ac63616e4b518a4d`** (50,910 B) |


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
`RECORDS SAFE` and `closes ` over both `PY2` blocks returns **0**. This landing carries no verdict sentence in its log entry — checked, 0 hits.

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

## THE RECIPE — B3, END TO END

**The window refuses without all five inputs**, and two of them are `cp`s that nothing else
produces: `build/banner-evidence4.txt`, `build/land-msg-evidence4.txt`,
`build/evidence4-package-pins.txt` (all three written by the fill) and
`build/banner-evidence4-as-doored.txt`, `build/land-msg-evidence4-as-doored.txt` (the two snapshots,
taken by hand after the banner door signs). It also proves `build/doors-provenance.py` and
`build/free-tree-window-ceremony.sh` readable, which are landed campaign tooling already in
place.

```sh
# 1. FILL — writes the banner, the land message and the pins. Re-run it on the day the
#    window opens: the banner is dated today and the pins carry main's 40-hex sha, and the
#    window refuses on either being stale.
python3 build/fill-banner-evidence4.py            # measure only, writes nothing
python3 build/fill-banner-evidence4.py --write

# 2. BANNER DOOR — an independent agent reads build/banner-evidence4.txt and
#    build/land-msg-evidence4.txt and signs or refuses. Nothing below runs until it signs.

# 3. THE TWO SNAPSHOTS — taken AFTER the door signs, from the doored bytes. These are the
#    two inputs no other step produces, and the window refuses by name without them.
cp build/banner-evidence4.txt   build/banner-evidence4-as-doored.txt
cp build/land-msg-evidence4.txt build/land-msg-evidence4-as-doored.txt

# 4. WINDOW — validates everything, then writes 5 reports, the banner into fix_plan.md,
#    one HANDOFF_LOG entry and the re-derived doors README. SHA is main's short sha.
SHA=$(git -C "$LIBRATION_REPO" rev-parse --short main) \
  bash build/free-tree-window-evidence4.sh        # expect READY, dirty 8

# 5. GATE — the wrapper the READY line prints, verbatim.
nohup env SPINE_SHARDS=2 scripts/land.sh <campaign>/build/land-msg-evidence4.txt \
  > <campaign>/captures/land-capture-evidence4.txt 2>&1

# 6. CI green, then the RECORDS DOOR on the pull request, then merge.
```

**Every re-run is forced, not remembered.** If `main` moves between steps 1 and 4 the window
refuses (`main is X but the banner was filled against Y`); if the day rolls over it refuses
on the banner's date; if the message or the banner changes after step 3 it refuses on the
`cmp` and on the digest inside the doored banner. Re-running step 1 re-derives every marker.

## M6. RE-DRIVEN ON `main` AT `3e16142`

| | dirty | doors README | log entry | diff bytes | verdict |
|---|---|---|---|---|---|
| **B3** | **8** = 5 + 3 | 57 files, 30 door / 10 coordinator / 17 unestablished | **499 words**, floor 493 | **710,384** | **READY** |

**Zero markers measured and unused.** B1's landing moved `evidence/doors/` from 50 reports to
**52** on `main`, and every count above follows it by derivation.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence4.py` | 34,455 | **`918e880ba6e5a724`** |
| `build/free-tree-window-evidence4.sh` | 51,438 | **`5c332b6ef53af9c7`** |
| `build/banner-evidence4-draft.md` | 6,737 | **`c603d5f5f6ef50c8`** |
| `build/land-msg-evidence4-draft.txt` | 5,966 | **`bf9fee90851877ca`** |

`build/doors-provenance.py` `daae31763eef0e41` and the staged package are unchanged.
Founder's checkout cloned from and never written to; **B1's files untouched** (B1 is landed);
no render file left in `build/`; worker **919**; scratch removed.

| stated in DELTA 6 | superseded by |
|---|---|
| measured against `main` **`4133a2b`** | **`3e16142`** — B1 landed; `evidence/doors/` holds 52, not 50 |
| diff **710,246** | **710,384** |
| fill `52ceafd99e64be4a`, window `ecab206652560e1b`, banner draft `5ffacfd7d88ed668`, message draft `6986122df676f618` | **`918e880ba6e5a724`** / **`5c332b6ef53af9c7`** / **`c603d5f5f6ef50c8`** / **`bf9fee90851877ca`** |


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
  were true of the 5 staged paths and false over the 8 written. Both drafts now
  scope the claim to the staged paths and name what happens to the other three: the banner
  inserted at the top of `fix_plan.md`'s `## Now`, one entry **appended** to
  `session/HANDOFF_LOG.md`, and `evidence/doors/README.md` **rewritten in place** by the shared
  generator.
- **`sixteen` versus `16`.** The banner said *"first sixteen"* where the message said
  *"first 16"* of the same digests. Both say **16**.

Two of the door's grounds do not reach this landing, checked rather than assumed: its land
message types no note precedent (`grep` for *"landed door reports"* returns 0), and its `PY2`
entry carries no held-back clause of its own.

**The splice guard caught my own hand** on the scoped universal — `REFUSE: banner-evidence4.txt
says ['and'] twice in a row` — before any window ran.

**Re-driven on `main` at `3e16142`:** **READY, rc 0, dirty 8**, log entry 499
words against a floor of 493, **diff 711,053 bytes**, `PENDING 0`, zero markers measured
and unused.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence4.py` | 35,318 | **`4ec44cd47c8c963b`** |
| `build/banner-evidence4-draft.md` | 7,595 | **`db3dee87a6a576dd`** |
| `build/land-msg-evidence4-draft.txt` | 6,779 | **`5aa4d16fc6c46d28`** |
| `build/free-tree-window-evidence4.sh` | — | `5c332b6ef53af9c7` — **unchanged** |

Founder's checkout cloned from and never written to; B1's files untouched; no render file left
in `build/`; worker **919**; scratch removed.

| stated in DELTA 8 | superseded by |
|---|---|
| diff **710,384** | **711,053** |
| fill `918e880ba6e5a724`, banner draft `c603d5f5f6ef50c8`, message draft `bf9fee90851877ca` | **`4ec44cd47c8c963b`** / **`db3dee87a6a576dd`** / **`5aa4d16fc6c46d28`** |
| `PENDING` **5** and its names | **0** — this family's own doors excluded by scope |


---

# DELTA 10 — 2026-09-11: a head clause the body already contradicted, an exclusion wider than the rule it states, and two corrections to my own DELTA 9

This landing's own scripts door (DELTA ROUND 5) refused on **F-8** and logged **F-9** and
**N-j**. All three are closed. **Nothing above this line is edited.** **`main` is `3e16142`.**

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
| `no landed line is edited` | 1 | 1 | 1 | 0 |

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

## P2b. N-j — A BOLDED LOWER-CASE SENTENCE OPENING

Banner draft line 93 opened a sentence with **`**by rule`**. The sentence wants the capital,
not the loss of the bold: it is now **`**By rule`**. B4's draft was checked for the same shape
and already reads `**By rule`; the message drafts render it as `BY RULE` in full caps.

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

**READY — rc 0, dirty 8 = 5 + 3**, log entry **562 words** against a floor of
**556**, **`PENDING 0`**, zero markers measured and unused, **diff 711,455 bytes**
(headroom **88,545** to the 800,000 cap).

The floor was **re-measured, not typed**: the entry moved 499 → 562 words as the
paperwork paths entered it, and a floor left at 493 would have described the entry it
replaced.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence4.py` | 35,827 | **`b13b9f78fa133a85`** |
| `build/free-tree-window-evidence4.sh` | 51,857 | **`8d3223ff505b15e7`** |
| `build/banner-evidence4-draft.md` | 7,610 | **`bc6c5771473d5c40`** |
| `build/land-msg-evidence4-draft.txt` | 6,779 | **`5aa4d16fc6c46d28`** |

`build/doors-provenance.py` `daae31763eef0e41` and the staged package are unchanged. Founder's
checkout cloned from and never written to, never run against; **B1's files untouched**; **no
render file in `build/` was written or removed by me**; no `__pycache__` left behind; worker
**919**; scratch removed.

---

# SUPERSEDED INDEX — DELTA 10

| stated earlier | superseded by |
|---|---|
| diff **711,053** (DELTA 9) | **711,455** |
| `FLOOR = 493`, entry **499 words** | **556**, entry **562 words** |
| fill `4ec44cd47c8c963b`, window `5c332b6ef53af9c7`, banner draft `db3dee87a6a576dd`, message draft `5aa4d16fc6c46d28` | **`b13b9f78fa133a85`** / **`8d3223ff505b15e7`** / **`bc6c5771473d5c40`** / **`5aa4d16fc6c46d28`** |
| the banner head *"AND NOTHING LANDED IS EDITED"* | **"AND NO LANDED LINE IS EDITED BY ANY OF THEM"** — P1 |
| `PENDING`'s exclusion `startswith("evidence")` | **`evidence[0-9]+`** — it also excluded the 2026-09-05 migration's own directory — P2 |
| DELTA 9: *"'carried unedited' excepted … in all three"* | **B2 only**; B3 and B4 carry no edited copy to except — P3(a) |
| DELTA 9: *"the fill's splice guard refused it"* | **the window's `PY4` doubled-word check**; the fills have no splice guard — P3(b) |
| the banner draft's bolded lower-case `**by rule` | **`**By rule`** — P2b |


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

The land message is not the log entry, and no `PY2` literal moved. Re-driven: **562
words**, the same count as before this round, against the same floor of **556**.

## R4. RE-DRIVEN ON `main` AT `3e16142`

**READY — rc 0, dirty 8 = 5 + 3**, log entry **562 words** / floor 556,
**`PENDING 0`**, zero markers measured and unused, **diff 711,455 bytes** (headroom 88,545).

| file | bytes | sha256[:16] |
|---|---|---|
| `build/land-msg-evidence4-draft.txt` | 6,801 | **`6c98cf31c210dda9`** |

Nothing else moved: fill `b13b9f78fa133a85`, window `8d3223ff505b15e7`, banner draft `bc6c5771473d5c40`,
`build/doors-provenance.py` `daae31763eef0e41`, package unchanged. Founder's checkout cloned from
and never written to, never run against; B1's files untouched; no render file in `build/` written
or removed by me; no `__pycache__` left; worker **919**; scratch removed.

| stated earlier | superseded by |
|---|---|
| diff **711,455** | **711,455** |
| message draft `5aa4d16fc6c46d28` | **`6c98cf31c210dda9`** |
| the message opener's bare *"and nothing edited"* | **"and no landed line edited by any of them"** — R1 |

---

# DELTA 13 — 2026-09-11: the clause this landing's own door reported qualified, and was not

**Nothing above this line is edited.** **`main` is `3e16142`.** This round touched **only**
`build/free-tree-window-evidence4.sh`; B2 and B4 were not opened.

## S1. THE CLAUSE, FOUND ONLY WRAP-SAFE

B4's scripts door asked for a flattened count over all three windows' `PY2` blocks. Run that
way — every string literal of the block joined, escapes flattened, as the entry itself is
joined — **this landing had one unqualified `no landed line is edited`** that a line-by-line
grep could not see, because it is split across two literals:

```python
    "- **what this entry corrects** Nothing landed before this is reverted, no landed\n"
    "  line is edited, and no byte of any carried report was changed. …"
```

It lands whole in `session/HANDOFF_LOG.md`, and it is false against this landing's own
`8 8 evidence/doors/README.md` — the same clause and the same falsity B3's F-8 and B4's F-10
each refused, in the one place three rounds of grepping missed. **This landing's own door
reported its clause qualified; it was not.** The flattened count is the one to trust, and it is
why DELTA 11 reported this and stopped rather than editing it in passing.

**Cured** — *"no landed line is edited **by any of them**"* — and the bullet re-wrapped.

## S2. THE SECOND HALF OF THE SENTENCE — MEASURED, AND LEFT

The same sentence ends *"and no byte of any carried report was changed"*. Before leaving it I
measured the package rather than trusting the marker:

| staged file | byte-identical to its source | line-3 disclosure note |
|---|---|---|
| `banner-door-cure.md` | **yes** | no |
| `code-door-cure.md` | **yes** | no |
| `code-door-model.md` | **yes** | no |
| `records-door-147.md` | **yes** | no |
| `scripts-door-cure.md` | **yes** | no |

**5 of 5 identical, 0 notes, 0 dottings** — `BYTEFORBYTE 5/5`, `DOTTEDIDS 0` confirmed by walk.
The middle dots inside four of these files are their own doors' bytes, present identically in
the sources; none is this landing's edit. **The clause is true as written and is left alone** —
B2's exception exists because B2 has two edited copies; this landing has none to except.

## S3. THE FLATTENED COUNTS AFTER THE CURE

| place | total `no landed line is edited` | qualified | `no OTHER` | **unqualified** | `nothing edited` |
|---|---|---|---|---|---|
| `PY2`, joined literals | 2 | **2** | 0 | **0** | **0** |
| whole window incl. sentinel | 1 | 1 | 0 | **0** | **0** |
| banner draft | 2 | 2 | 0 | **0** | **0** |
| land-message draft | 1 | 1 | 0 | **0** | **0** |
| fill | 0 | 0 | 0 | **0** | **0** |

**As it lands**, read back from the dry run's own `session/HANDOFF_LOG.md`: *"…Nothing landed
before this is reverted, no landed line is edited **by any of them**, and no byte of any carried
report was changed."* (The third flattened hit in that file is **B1's entry 12**, already on
`main` — not this landing's.)

## S4. THE NIT B4 HAD TOO

This window's `FLOOR` comment also cited *"main at **4133a2b**"* where the measurement was made
on **`3e16142`**. Corrected rather than dropped — the sha is what makes the comment checkable.

## S5. RE-DRIVEN ON `main` AT `3e16142`

Fresh clone, `LIBRATION_REPO` explicit, the window run from a scratch copy whose default `D=`
was `sed`-replaced with `/nonexistent`:

**READY — rc 0, dirty 8 = 5 + 3**, log entry **566 words** against a floor of **560**,
**`PENDING 0`**, zero markers measured and unused, **diff 711,470 bytes** (headroom **88,530**).
The floor was re-measured because the entry moved 562 → 566 words on the three added words and
the re-wrap.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/free-tree-window-evidence4.sh` | 51,872 | **`8b64524a76a982b7`** |

The fill (`b13b9f78fa133a85`), banner draft (`bc6c5771473d5c40`), message draft
(`6c98cf31c210dda9`), `build/doors-provenance.py` (`daae31763eef0e41`) and the five staged
reports did not move. Founder's checkout cloned from and never written to, never run against;
**B2's and B4's files were not opened**; B1's files untouched; no render file in `build/` written
or removed; no `__pycache__` left; worker **919**; scratch removed.

---

# SUPERSEDED INDEX — DELTA 13

| stated earlier | superseded by |
|---|---|
| diff **711,455** (DELTA 12) | **711,470** |
| `FLOOR = 556`, entry **562 words** | **560**, entry **566 words** |
| window `8d3223ff505b15e7` | **`8b64524a76a982b7`** |
| DELTA 10's grep table reporting this window clean | **1 unqualified**, visible only wrap-safe — the clause was split across two literals — S1 |
| the `FLOOR` comment's *"main at 4133a2b"* | **`3e16142`**, the main it was measured on — S4 |
