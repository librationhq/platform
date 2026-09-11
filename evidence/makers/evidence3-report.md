# MAKER REPORT — landing B2, the SECOND EVIDENCE landing

> *Landed copy, marked redaction: the two ten-digit runs quoted in this report are written with a middle dot after their fifth digit (51663·07677, a GitHub review id, 2 spans; 21658·03894, a git blob sha prefix whose ten hex digits are all decimal, 1 span; 3 spans in all) because the tree's fictional-register guard reads a ten-digit run as a telephone number. The original at `build/evidence3/MAKER-REPORT.md` in the campaign directory carries them whole; nothing else differs.*

The door-report backlog enters `evidence/doors/`. Ten reports were owed, 1,276,550 bytes
between them as staged (1,276,546 at source, before the two two-byte id dottings of §4); the door's cap is 800,000 bytes of inlined diff, so the backlog is split
across two landings. **This report is B2's.** Its sibling is
`build/evidence4/MAKER-REPORT.md`.

Everything below is measured. Every command that produced a number is written beside it.
The founder's checkout was never written to; every execution ran in a clone under
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bmaker2/`, worker id 889 throughout.

---

## 1. THE SPLIT RULE

**Split by the landing whose work each report doored; a landing's reports are never
split apart from one another.**

The cure landing's four reports are 594,760 bytes — the largest single block and more
than half the backlog. They cannot share a landing with anything else and stay under the
cap, and splitting *them* would put one landing's doors on two commits. So they ride a
landing of their own (B3), and every other landing's reports ride B2:

| landing | reports | B2 | B3 |
|---|---|---|---|
| the ruling landing | `code-door-ruling` | ✓ | |
| the identity landing, phase 2 | `scripts-door-phase2` | ✓ | |
| the evidence landing (B1) | `code-door-evidence2`, `scripts-door-evidence2` | ✓ | |
| the manifest2 landing (C) | `code-door-manifest2`, `scripts-door-manifest2` | ✓ | |
| the cure landing (A) | `code-door-cure`, `scripts-door-cure`, `banner-door-cure`, `records-door-147` | | ✓ |

A ceiling of **760,000 bytes** was set for each landing — 40,000 below the cap — so a
late arrival, a re-derived README that grows, or a longer banner cannot push either
landing over. Both measured landings are under it.

### The measured diffs, by the door's own expression

Package applied to a clone of `main` at `68f5d7a`, the window run, the result committed,
then:

```sh
git diff 68f5d7a..HEAD -- . ':(exclude)evidence/captures/' | wc -c
```

This is the expression `tools/door.py` uses (line 245–248), over `MANIFEST_PREFIXES =
("evidence/captures/",)` and `MAX_DIFF_BYTES = 800_000`, both read from `main`.

| | diff bytes | vs 760,000 ceiling | vs 800,000 cap |
|---|---|---|---|
| **B2, whole window output** | **709,871** | −50,129 | **headroom 90,129** |
| B3, whole window output | 620,696 | −139,304 | headroom 179,304 |

The figure is the WHOLE window output, not the package alone — B1's code door recorded
that the package-only number and the window-output number are different measurements and
that the records door meets the second. For B2 the package alone is 694,415 bytes; the
banner (+85 lines), the `HANDOFF_LOG` entry (+36 lines) and the re-derived doors README
(6 changed lines) account for the remaining 15,456. Contributors, `git diff --numstat`:

```
   6	6	evidence/doors/README.md
   732	0	evidence/doors/code-door-evidence2.md
   1527	0	evidence/doors/code-door-manifest2.md
   2584	0	evidence/doors/code-door-ruling.md
   869	0	evidence/doors/scripts-door-evidence2.md
   2121	0	evidence/doors/scripts-door-manifest2.md
   3513	0	evidence/doors/scripts-door-phase2.md
   85	0	fix_plan.md
   36	0	session/HANDOFF_LOG.md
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

## 2. WHAT B2 CARRIES

Every file is a byte-for-byte copy of the door's own report, with the ONE declared
exception in §4. `sha256` is of the STAGED copy.

| file | bytes | sha256 (first 16) | kind | provenance | copied from |
|---|---|---|---|---|---|
| `code-door-evidence2.md` | 39,941 | `cc2142a66b7a162b` | code doors | `PROV_DOOR` | `build/evidence2/doors/` |
| `code-door-manifest2.md` | 96,943 | `dec6c7e49dfb1a22` | code doors | `PROV_DOOR` | `build/manifest2/doors/` |
| `code-door-ruling.md` | 155,544 | `052c61336d35b2b6` | code doors | `PROV_DOOR` | `build/ruling/doors/` |
| `scripts-door-evidence2.md` | 48,769 | `0c9fabcbbdd26257` | scripts doors | `PROV_DOOR` | `build/evidence2/doors/` |
| `scripts-door-manifest2.md` | 153,403 | `04d5d23b82ac5d6f` | scripts doors | `PROV_DOOR` | `build/manifest2/doors/` |
| `scripts-door-phase2.md` | 187,190 | `c1a4a15349060710` | scripts doors | `PROV_DOOR` | `build/identity/doors/` |
| **total** | **681,790** | | 3 code + 3 scripts | | |

`code-door-ruling.md` and `scripts-door-phase2.md` were already staged here by B1's maker
and were **not re-copied**: `cmp` against `build/ruling/doors/` and
`build/identity/doors/` shows both byte-identical, so they are the same bytes B1 held
back.

**No basename collides with `main`.** `git ls-tree --name-only main evidence/doors/`
lists 50 reports plus the README; none of the ten carried basenames appears in it. Driven
per file, printed as a `COLLIDES`/`no` column — all ten `no`.

**Every name places under the shared generator's own rules.** The `RULES` list is
sed-extracted from `build/free-tree-window-ceremony.sh` and evaluated with
`ast.literal_eval` — never restated by hand. B1's scripts door recorded (N-i) that its
banner's claim of "placed by the shared generator's own prefix rules" was true only by
the agreement of four hand copies; extraction makes it true by construction.

---

## 3. PROVENANCE

Eight rows appended to `build/doors-provenance.py`, all `PROV_DOOR` — every one of these
reports was written by the door agent that was dispatched with its output path. **Nothing
was removed and no existing entry was changed**: the original 66 lines are a byte prefix
of the new file; the appended block opens by saying the room the previous comment left
is now filled, rather than editing that comment.

```
PROVENANCE entries: 54 -> 62
  code-door-evidence2.md     -> door        code-door-cure.md    -> door
  scripts-door-evidence2.md  -> door        scripts-door-cure.md -> door
  code-door-manifest2.md     -> door        banner-door-cure.md  -> door
  scripts-door-manifest2.md  -> door        records-door-147.md  -> door
top-level names: ['PROVENANCE', 'PROV_COORD', 'PROV_DOOR', 'PROV_UNSET']
```

`PYANCHOR`'s undeclared check passes with the package applied — driven standalone
(§7, P4c), control line:

```
-- anchors: fix_plan ## Now once; doors README's 6 kinds, 4 prose anchors and both
   counted sentences intact; all four provenance names present over 62 entries; the 56
   door file(s) the directory would then hold are all declared and all placeable
```

---

## 4. THE GUARDS, AND THE TWO IDS DOTTED

Run on a clone of `main` at `68f5d7a` with the package applied and committed,
`SPINE_TEST_WORKER=889`, from the repository root:

```sh
SPINE_TEST_WORKER=889 python3 -m unittest packages.spine.tests.test_pii packages.spine.tests.test_fictional_register
SPINE_TEST_WORKER=889 python3 -m unittest -k STALE_REFUSAL packages.spine.tests.test_corpus
```

| landing | guard | result |
|---|---|---|
| B2 | `test_pii` + `test_fictional_register` | `Ran 26 tests in 19.736s` … `OK` |
| B2 | `test_corpus -k STALE_REFUSAL` | `Ran 1 test in 0.235s` … `OK` |
| B3 | `test_pii` + `test_fictional_register` | `Ran 26 tests in 19.643s` … `OK` |
| B3 | `test_corpus -k STALE_REFUSAL` | `Ran 1 test in 0.280s` … `OK` |

### The first run RED, and what I changed

The very first run of `test_fictional_register` on B2 failed:

```
AssertionError: Lists differ: ['evidence/doors/code-door-evidence2.md',
 'evidence/doors/code-door-manifest2.md'] != []
 : these files carry a TELEPHONE NUMBER outside 555-01xx, which is the range reserved
 for fiction. The value is deliberately not printed
```

Both are bare ten-digit runs the guard's `PHONE` pattern
(`(?<![0-9A-Fa-f])[2-9]\d{9}(?![0-9A-Fa-f])`) reads as a telephone number. Both were
dotted after their fifth digit with U+00B7 MIDDLE DOT — the codepoint read out of B1's
own fill (`DOTTED, WHOLE = "51663·07677", "51663·07677"`), not typed from memory — and
**nothing else in either file was touched.** Exactly one span in each, verified by
`t.count(old) == 1` before the replacement:

| file | line | before | after | what it is |
|---|---|---|---|---|
| `code-door-evidence2.md` | 71 | ``2. `51663·07677` → `51663·07677` — **the one declared redaction, one span.**`` | ``2. `51663·07677` → `51663·07677` — **the one declared redaction, one span.**`` | a review id — the very id B1's probe addendum dotted, quoted by the door that checked that redaction |
| `code-door-manifest2.md` | 1460 | ``198b94252b  §4.7=2087      21658·03894  §4.7=1110      2a2ce8dd5e  §4.7=1110`` | ``198b94252b  §4.7=2087      21658·03894  §4.7=1110      2a2ce8dd5e  §4.7=1110`` | a ten-hex-digit git blob sha prefix that happens to be all decimal digits; the eight others in the same block contain letters and do not match |

Both are declared in the banner draft under **THE ONE CLASS OF EDIT MADE TO A COPY,
DECLARED** as `ids dotted in copy: __DOTTEDIDS__ — __DOTTEDNOTE__`, and both markers are
measured from the staged bytes by the fill, which also **refuses if the undotted form
survives**. The edit was made with `python3` (`encoding="utf-8"` on both sides), never
`perl -pi` or `sed`; the mojibake check (`grep -c 'Â\|â'`) returns 0 for both files.

**Effect on the digests, disclosed:** dotting changed two sha256s. `code-door-evidence2`
was `3cb728241738506d` at source and is `cc2142a66b7a162b` staged; `code-door-manifest2`
was `dc71711d153b6c1a` and is `dec6c7e49dfb1a22`. Each file grew 2 bytes. Every other
carried file's staged digest equals its source digest.

**The alternative I did not take.** `test_fictional_register` has a named exemption,
`_VERBATIM_RECORD = {(rel, sha256(hit).hexdigest())}`, which exists precisely for a
verbatim record that must not be rewritten. Using it means editing
`packages/spine/tests/test_fictional_register.py`, which is outside what this hand may
edit. It is the cleaner cure and the next landing that meets this should be given the
option.

### The retired claim strings

Read from `packages/spine/tests/test_corpus.py`'s own `stale` tuple on `main` rather than
typed — typing one would itself be the violation. **0 occurrences in all ten carried
reports**, driven per file per string.

### The never-open wall names

`NEVER_OPEN` read from `main`'s `tools/session.py` (4 walls). Occurrences **inside** the
reports, which is content rather than a reference:

| landing | occurrences | files | what they are |
|---|---|---|---|
| B2 | 9 | 2 of 6 | 3 quotations of the `NEVER_OPEN` tuple itself; 6 wall names inside those quotations |
| B3 | 54 | 4 of 4 | quotations of the tuple, plus decoy paths under scratch directories (`walls/sheets/…`, `<W>/sheets/…`, `<x>/sheets/…`) that the cure landing's code door built to attack the wall |

Every occurrence was read line by line and classified. **Zero are references to a real
walled file**, and **no staged PATH is behind a wall** — `PYSEAL` proves that separately
and refuses on it. `code-door-cure.md` alone carries 44 of the 54, because it is the
report of the door that attacked the wall hardest.

### The placeholder token shape

3 of B2's 6 reports quote `__[A-Z][A-Z0-9_]*__` (15 token names between them):
`code-door-ruling`, `scripts-door-evidence2`, `scripts-door-manifest2`. Every one is a
verbatim record whose subject is that shape. They are **counted and named, never filled**
— a fill here would be the forgery the records door's §4.7 byte-comparison exists to
catch.

---

## 5. THE TOOLING

| file | bytes | sha256 (first 16) |
|---|---|---|
| `build/fill-banner-evidence3.py` | 22,517 | `9c21acf42b444597` |
| `build/free-tree-window-evidence3.sh` | 38,654 | `fda4868d4493632c` |
| `build/banner-evidence3-draft.md` | 5,034 | `b1a98f69d220b465` |
| `build/land-msg-evidence3-draft.txt` | 4,321 | `379402c1bbb81813` |
| `build/doors-provenance.py` (appended) | 5,366 | `b3953b8461d3d4a1` |

Modelled on B1's, with the parts B1 needed and this landing does not **removed** rather
than left inert: the two byte-prefix append proofs, the whole `evidence/verify/` block and
its README-counts-itself check, the probe-addendum redaction check, the `evidence/captures/`
capture reader, and `PYCAPS`. What is kept is the doors-README regeneration. B1's window
wrote four generated files; this one writes three, so `EXPECTED_DIRTY = n + 3`.

### Every marker, with the command that produces it

Measured against a clone of `main` at `68f5d7a`, 2026-09-11:

| marker | value | how |
|---|---|---|
| `ADDS` | 6 | staged files, every one absent from `git ls-tree -r --name-only main` |
| `TOTALPATHS` | 9 | the package plus `fix_plan.md`, `session/HANDOFF_LOG.md`, `evidence/doors/README.md` |
| `PKGBYTES` | 681,790 | `os.path.getsize` over the staged package, summed |
| `PKGDIGESTS` | 6 pairs | `sha256(open(f,"rb").read()).hexdigest()[:16]` per staged file |
| `MAINSHA` | `68f5d7a` | `git rev-parse --short main` |
| `MSGDIGEST` | `75e9af91ca54e2b6` | `sha256` of the rendered land message, first 16 — taken **before** the banner is filled |
| `DOORSBEFORE` | 50 | `git ls-tree -r --name-only main evidence/doors/` minus `README.md` |
| `DOORSAFTER` | 56 | the same plus the package |
| `KINDSPLIT` | `3 code doors and 3 scripts doors` | per-kind counts under `RULES` sed-extracted from the ceremony script |
| `DOORSADDEDNAMES` | 6 names + kinds | the same, per file |
| `PROVDOOR` / `PROVCOORD` / `PROVUNSET` | 29 / 10 / 17 | the provenance split over the after-set; **sums to 56 = `DOORSAFTER`**, asserted |
| `PHONEHITS` | 0 | `main`'s own `PHONE` pattern minus `ALLOWED_PHONE`, driven |
| `PINNEDTRAILER` | 0 | occurrences of the address `_COMMIT_TRAILER` pins under `evidence/` |
| `STALEHITS` | 0 | either retired claim string, read from `test_corpus.py`'s `stale` tuple |
| `WALLQUOTES` / `WALLFILES` | 9 / 2 | `NEVER_OPEN` names, read from `tools/session.py`'s own tuple |
| `DOTTEDIDS` / `DOTTEDNOTE` | 2 / two file-and-line strings | located in the staged bytes; refuses if an undotted form survives |
| `TOKENFILES` / `TOKENFILENAMES` | 3 / 3 names | `__[A-Z][A-Z0-9_]*__` over the package |
| `SPLITCOUNT` / `SPLITNAMES` / `SPLITBYTES` | 4 / 4 names / 594,760 | `build/evidence4/pkg/`, minus anything already on `main` |
| `PENDING` / `PENDINGNAMES` | 1 / `banner-door-manifest2` | `ls build/manifest2/doors/` minus both packages, minus the tree |
| `LANDDATE` | 2026-09-11 | `datetime.date.today()`; the window refuses unless it equals `date +%F` |

Zero markers were measured and left unused in the two drafts.

### The land message is rendered first

The fill renders and re-wraps the land message, takes its `sha256`, notes it as
`MSGDIGEST`, and only then fills the banner — because the banner states the message's
digest and the message therefore cannot state the banner's. `__MSGDIGEST__` appearing in
the land-message draft is a **named refusal**, not a missing marker.

The re-wrap is `textwrap.wrap(width=80, break_on_hyphens=False, break_long_words=False)`
per paragraph, with two paragraphs emitted verbatim: **the subject line** (a commit
subject broken over two lines stops being a subject) and **the trailer block** (a
`Claude-Session:` URL broken mid-path stops being a trailer). Measured after the re-wrap:
widest line **80 characters**, subject 60 characters, 75 lines. The fill then asserts the
last two lines are the trailers byte-for-byte and refuses otherwise.

**The trailers were copied, never retyped.** The last two lines of
`build/land-msg-evidence-draft.txt` were read programmatically and appended to both new
drafts; `diff <(tail -2 land-msg-evidence-draft.txt) <(tail -2 land-msg-evidence3-draft.txt)`
is empty. The coordinator's brief contained a typo in that line
(`…HAZnyTs1` for `…HAZnwTs1`); the correct bytes are B1's, and the window's own trailer
check refuses the typo — driven, §7 P9.

### What B1's doors found, and where each cure sits here

| finding | cure in this tooling |
|---|---|
| **F-A** — the ceremony script is the one input PHASE 1 never proves; its absence killed a run after 42 paths were written | `$CEREMONY` is in the readable-inputs loop, and the extraction is proven non-empty and `ast.parse`d, all in PHASE 1. Driven, P8 |
| **F-B** — the extracted generator leaked outside the trap on every failing PHASE-2 path | it is an `mktemp` under the one `trap … EXIT`, and the comment says three, not "both" |
| **F-C** — `PYANCHOR` pre-proved `PROVENANCE`; `PYDOORS` needs four names | all four names are proven present in `PYANCHOR`. Driven, P4c |
| **N-a** — `PYANCHOR` and `PYCAPS` parsed `manifest.tsv` differently | `PYCAPS` is gone; nothing here reads `manifest.tsv` |
| **N-d** — `cmp -s … && REFUSE` reads a `cmp` **error** as "different, therefore fine" | there is no `cmp`-as-predicate in this window; the read-back uses `cmp -s … \|\| REFUSE`, where a tool error refuses |
| **N-e** — a guard's verdict wearing a count's description | `DOTTEDIDS` is a real count of located spans, not a `1`/`−1` |
| **N-f** — "nothing here is typed" while `DOTTED`/`WHOLE` were typed literals | the docstring says every number is derived; the `DOTTED` pin block says in its own comment that the pair is typed **and that typing it is the point** |
| **N-i** — four hand copies of `RULES` agreeing by inspection | the fill and `PYPKG` sed-extract `RULES` from the shared generator |
| **N-j** — `-- wrote … (40 pins)` when the file had 41 lines | `-- wrote … (6 file pins + main)` |
| **FLOOR guessed** (7b) | measured; see below |

### Checks this window has that B1's does not

- **canonical `D`** via `cd "$D" && pwd -P` before any comparison
- **repository-root check** — `git rev-parse --show-toplevel` must equal `D`, so a window
  pointed at `<clone>/evidence` refuses instead of writing relative to the wrong root.
  Driven, P6
- **the dry-run founder guard** — a dry run is not a read-only run; it is refused against
  the founder's checkout **by device and inode**, so a symlink or a `../` cannot walk
  around it. Driven, P5
- **symlink, `.DS_Store` and bytecode are refusals, not silent skips** — B1's walk filtered
  them out of the list it measured, and a filtered file still sits in the package for the
  next `cp -R` to carry in
- **the banner's own bindings, checked against the DOORED snapshot** — `PYPIN` proves the
  doored text carries every staged file's `sha256[:16]`, `main`'s short sha, and the land
  message's digest, searched over the banner with **all whitespace removed** so a span
  that wrapped is still found. Driven, P2
- **both trailers**, byte-for-byte, on the land message's last two lines. Driven, P9
- **writability** of all three files the window writes, before it writes any of them
- **`cmp` read-back of every copied file** against the staged bytes
- **the doors README's own count read back** against the directory it describes

### The word floor, measured

`PY2` was sed-extracted into a standalone file and run against a clean clone of `main` at
`68f5d7a`:

```
-- log entry generated and checked (404 words), type `landing`; not yet written
independent count: 404 words
```

`FLOOR = 398` — 404 minus six, the headroom B1's window used and its scripts door
accepted. **An earlier draft of that line in this file carried 366 with a comment claiming
a 372 nobody had run** — the exact defect B1's door named at 7b. It was corrected before
any dry run was reported.

---

## 6. THE DRY RUNS

Three fresh clones of `main` at `68f5d7a` per landing, `LIBRATION_DRYRUN=1`,
`SHA=68f5d7a`, the window run from a scratch copy whose default `LIBRATION_REPO` was
`sed`-replaced with `/nonexistent` so it cannot fall back to the founder's checkout.

| | clone | dirty | doors README | banner sentinel | verdict |
|---|---|---|---|---|---|
| B2 run 1 | `r1` | 9 = 6 + 3 | 56 files, 29/10/17 | 1 (wrap-safe) | READY |
| B2 run 2 | `r2` | 9 | 56 files, 29/10/17 | 1 | READY |
| B2 run 3 | `r3` | 9 | 56 files, 29/10/17 | 1 | READY |
| B3 run 1 | `s1` | 7 = 4 + 3 | 54 files, 27/10/17 | 1 | READY |
| B3 run 2 | `s2` | 7 | 54 files, 27/10/17 | 1 | READY |
| B3 run 3 | `s3` | 7 | 54 files, 27/10/17 | 1 | READY |

Every run: `fix_plan: +85 -0` (B2) / `+79 -0` (B3); all copied files byte-identical to the
staged package; `doors README says N; the directory holds N`.

**`session.py verify` during the window reads `62 of 64 checks hold; 2 FAILED`, and this
landing causes neither failure.** Driven rather than assumed:

- a clean clone with nothing applied already reads `63 of 64 … 1 FAILED` — the failing
  check is `campaign.repo names <the founder's checkout> … and is NOT the repository being
  verified`, an artifact of running in a scratch clone
- with the tree dirty mid-window the second failure is
  `declared in-flight state matches the measured world — DISAGREE: the state file declares
  in_flight.status = "none" but the world says: the tree is dirty: 8 paths` — which is
  what a landing looks like before its gate
- with the window's output committed, the count returns to `63 of 64 … 1 FAILED`, the same
  single failure as the untouched clone

---

## 7. THE PERTURBATIONS DRIVEN

Each on a fresh clone, one at a time, against an **isolated copy of the campaign
directory** (`$T/camp/build/`) so no perturbation ever touched the real `build/`. `dirty`
is `git status --porcelain --untracked-files=all | wc -l` after the run.

| # | perturbation | rc | dirty | the refusal |
|---|---|---|---|---|
| control | nothing perturbed | 0 | 9 | READY |
| **P1** | a placeholder left in the banner | 1 | **0** | `REFUSE: a placeholder survives in the banner or the land message:` |
| **P2** | one staged byte moved **and the pins hand-regenerated to match** | 1 | **0** | `REFUSE: the doored banner does not carry the sha256 prefix of ['evidence/doors/code-door-ruling.md'] — it describes some other package` |
| P2c | P2 restored | 0 | 9 | READY |
| **P3a** | the package carries an EDIT to `records-door-145.md` (on `main`) — the **fill** | 1 | — | `REFUSE: this landing EDITS NOTHING; these staged paths already exist on main: ['evidence/doors/records-door-145.md']` |
| **P3b** | the same, the **window**, banner binding lifted so the layer beneath is reached | 1 | **0** | `REFUSE: this landing EDITS NOTHING; these staged paths already exist on main: [...]` |
| **P4a** | an undeclared report in the package — the **fill** | 1 | — | `REFUSE: undeclared in doors-provenance.py: ['code-door-model.md']` |
| **P4b** | the same, the **window**, binding lifted | 1 | **0** | `REFUSE: undeclared in doors-provenance.py: ['code-door-model.md']` |
| **P4c** | an undeclared report **already in the tree** — `PYANCHOR` run standalone | 1 | — | `REFUSE: after the copy evidence/doors would hold undeclared file(s): ['code-door-model.md']` |
| P4c′ | a report **declared but unplaceable** by any rule | 1 | — | `REFUSE: after the copy evidence/doors would hold unclassifiable file(s): ['mystery-report.md']` |
| P4c″ | a provenance file missing `PROV_DOOR` (B1's F-C) | 1 | — | `REFUSE: … does not define PROV_DOOR, which the shared doors generator reads` |
| **P5** | a DRY RUN pointed at the founder's checkout, by **device+inode** | 1 | **0** | `REFUSE: a DRY RUN STILL WRITES, and this one is pointed at the founder's own checkout (same device and inode as …). Point LIBRATION_REPO at a clone.` |
| **P6** | `LIBRATION_REPO=<clone>/evidence` | 1 | — | `REFUSE: …/evidence is not a repository ROOT (its root is …)` |
| **P7** | the banner dated yesterday | 1 | **0** | `REFUSE: the banner is dated 2026-09-10 but today is 2026-09-11 — re-fill so the banner and the log entry share a day` |
| **P8** | the ceremony script moved aside (B1's F-A) | 1 | **0** | `REFUSE: …/free-tree-window-ceremony.sh is missing` |
| **P9** | the `Claude-Session` trailer mangled to the brief's typo | 1 | **0** | `REFUSE: the land message does not end with its Claude-Session trailer (grep rc=1)` |
| P9c | P9 restored | 0 | 9 | READY |

**Every refusal left the tree byte-identical to the clone it started from.** Two drives
(P3b, P4b) used a scratch window with `PYPIN`'s three banner bindings lifted, disclosed
here because that is a scratch-only edit: the shipped window keeps all three, and P2 and
P3/P4's own first drives show the binding fires first. This layering is defence in depth
rather than duplication — P3 and P4 refuse at the fill, at the pins, at the banner
binding, and at `PYPKG`, in that order.

---

## 8. WHAT I COULD NOT DO, AND WHAT I FOUND

### 8a. `banner-door-manifest2.md` rides a later landing — two measured reasons

The manifest2 landing's banner door was still writing when I began (3,446 bytes at 03:08)
and finished at 48,544 bytes with the verdict **`BANNER REFUSED`**.

1. **A refused banner door is not a finished report.** B1's own doors each gained a DELTA
   round after their first verdict; this one will gain one when C's banner is cured and
   re-doored. Carrying the bytes on disk now means carrying a copy that is already known
   to be superseded.
2. **It does not fit.** Measured, not estimated — added to a clone with B2's window
   output and committed: **759,310 bytes**, 690 bytes under the 760,000 ceiling and
   leaving only 40,690 of headroom to the cap.

It is named in both banners by the derived marker `PENDINGNAMES`, so the claim tracks the
directory rather than my memory. **The manifest2 landing's records door does not exist
yet** — it comes after C's pull request — and is stated in the banner prose as such.

### 8b. B1's banner will under-count what is held back

`build/fill-banner-evidence.py` (B1's fill, which I may not edit) measures its
`SPLITCOUNT` / `SPLITNAMES` / `SPLITBYTES` from `build/evidence3/pkg/` alone. B3's four
reports are staged under `build/evidence4/pkg/`, which that fill does not look at. When B1
is filled it will report **6 held back, 681,790 bytes** where the true remainder is **10,
1,276,550 bytes**.

B1's banner is not made false by this — its own last sentence already names the cure
landing's and the manifest landing's reports as arriving later — but the sentence
"**N more are deliberately held back**" reads as a total and would not be one. **The fix
is one line in a file that is not mine**: point that fill's `SPLIT` at a glob of
`build/evidence[3-9]/pkg`, or reword the sentence to "staged for the next evidence
landing". B1's draft also says those reports are "still being written"; all ten are
written now. **Flagging, not editing.**

### 8c. `code-door-model.md` is an eleventh report nobody has placed

`build/model/doors/code-door-model.md` exists on disk, is **not on `main`**, is **not
declared** in `build/doors-provenance.py`, and is in neither package — my brief did not
name it. I used it as the undeclared-report perturbation (P4). It is a real backlog item
and someone should decide whether it lands.

### 8d. A stale `.pyc` I did not make and did not remove

`build/__pycache__/doors-provenance.cpython-314.pyc` is dated 2026-09-10 22:54 — B1's code
door's `importlib` import. It is now stale against my appended provenance file. Nothing in
either tooling set imports that module (both use `exec(open(...).read())`, which writes no
bytecode), and CPython will not use a `.pyc` whose source mtime moved. **I created no
`__pycache__` and no `.pyc`**: `find build/__pycache__ -newermt "2026-09-11 03:00"` is
empty. It is not my file to delete.

### 8e. The `_VERBATIM_RECORD` route

See §4. The cleaner cure for a verbatim record that reds the telephone guard is the
guard's own named exemption rather than dotting the record. It requires editing
`packages/spine/tests/test_fictional_register.py`, which this hand may not do.

---

## 9. HYGIENE AND CUSTODY

- **The founder's checkout was never written to.** `git status --porcelain | wc -l` = **0**
  and `git rev-parse --short HEAD` = **`68f5d7a`** at the start and at the close; `main` is
  the same commit. No `free-tree-window-*.sh` was ever run against it — every scratch copy
  had its default `LIBRATION_REPO` `sed`-replaced with `/nonexistent`, and every run passed
  `LIBRATION_REPO=<clone>` explicitly. The dry-run founder guard was driven (P5) with
  `FOUNDER` repointed at a scratch clone reached through a symlink, so the guard's exact
  code path ran **without aiming anything at the founder's tree**.
- **No render file sits in `build/` ahead of a banner door.** `banner-evidence3.txt`,
  `banner-evidence3-as-doored.txt`, `land-msg-evidence3.txt`,
  `evidence3-package-pins.txt` and their `evidence4` counterparts were written for the
  rehearsals and **removed**. The fill regenerates all four in one command, and the
  window's banner-date check forces a re-fill on the day it opens in any case.
- **No `__pycache__` or `.pyc` created anywhere under `build/`** (§8d).
- **Neither package holds a symlink, a `.DS_Store` or a `.pyc`** — driven, count 0; both
  fills refuse each of the three by name.
- **B1's files were not touched**: `build/evidence2/`, `build/fill-banner-evidence.py`,
  `build/free-tree-window-evidence2.sh`, `build/banner-evidence-draft.md` and
  `build/land-msg-evidence-draft.txt` are unchanged; the last was read only, to copy its
  trailers.
- **`build/doors-provenance.py` was appended to and nothing was removed** — the original
  66 lines are a byte prefix of the new file.
- Worker id **889** on every guard run; no other worker's container touched. No model
  called, no GitHub post, no `git stash`, no `pkill`. No wall opened: no `sheets/`,
  `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`, `crucible/ANSWERS*` or
  `.env` was read, and `~/Work/Libration Docs` was never touched.
- **Scratch removed** at the close: `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bmaker2/`.

---

## 10. WHAT THIS LANDING DOES NOT CLAIM

It re-adjudicates nothing. Each of these six reports is a record of what its door measured
on the day it was written, against the commit it names; carrying it into the repository
makes it retrievable, not correct. Two of them disagree with each other in places, and the
disagreement is left standing rather than reconciled — that is what makes them a record.
**The door reports of this landing are written after it and ride a later one.**

---

# SUPERSEDED INDEX

Nothing above this line is edited. Where a figure below the line disagrees with one above
it, **the later one is the measurement.**

| stated above | in | superseded by |
|---|---|---|
| whole-window diff **709,871** | §1 | **710,321** (DELTA), then **746,654** (DELTA 2) |
| package **681,790 B**, `code-door-evidence2` `cc2142a66b7a162b`, `code-door-manifest2` `dec6c7e49dfb1a22`, `scripts-door-evidence2` `0c9fabcbbdd26257`, `scripts-door-manifest2` `04d5d23b82ac5d6f` | §2 | **716,727 B** and four new digests — DELTA 2 §E1/§E2 |
| *"Every file is a byte-for-byte copy … with the ONE declared exception in §4"* | §2 | **four of six** are byte-identical; two differ by a note and a dot, and the fill now drives it — DELTA 2 §E2 |
| `PROVENANCE entries: 54 -> 62` | §3 | **64** — DELTA 2 §E4 |
| `WALLQUOTES` / `WALLFILES` **9 / 2** | §4 | **35 / 5**, over the whole wall — DELTA 2 §E3 |
| tooling digests | §5 | every one moved — DELTA 2 §E5 |
| `SPLITCOUNT` 4 / `SPLITBYTES` 594,760; `PENDING` 1 / `banner-door-manifest2` | §5 | **8 / 911,022** and **0 / none** — B3's report D3, restated in DELTA 2 §E4 |
| *"`build/evidence2/` … unchanged"* | §9 | true of my hand; that directory moved by its own door's — DELTA 2 §E1 |

---

# DELTA — 2026-09-11, the round B3's report logged and this one did not

`build/evidence4/MAKER-REPORT.md`'s `## DELTA` records a B2 regression run that this
report never carried; B2's code door raised it as MINOR 5. The round, restated here:

B2's fill and drafts changed when B3 gained a fifth report — the `PENDING` and `SPLITCOUNT`
markers were re-derived over globs rather than over one named neighbour, and the split
sentence was reworded order-neutral. B2 was re-driven on a fresh clone of `main` at
`68f5d7a`: **READY, dirty 9 = 6 + 3, doors README 56 files / 29 door / 10 coordinator / 17
unestablished, log entry 404 words, whole-window diff 710,321 bytes** (+450 on §1's 709,871,
the banner having grown by the corrected sentence). `PENDING` re-derived to **0** and
`SPLITCOUNT` to **8**. That round is itself superseded by DELTA 2 below.

---

# DELTA 2 — 2026-09-11, B2's code door: three SERIOUS closed, and a fourth defect it did not see

`build/evidence3/doors/code-door-evidence3.md` returned **CODE SAFE with findings**. All
five are closed below. Driving the first cure surfaced a defect the door could not have
seen — the same one, an hour later — and that is closed too, at the root.

## E1. SERIOUS 1 — the two prefix copies, re-copied, and the cut measured

Both carried copies were strict byte prefixes of sources that kept growing.

| file | copy was | source now | delta | new sha256[:16] |
|---|---|---|---|---|
| `scripts-door-evidence2.md` | 48,769 | **75,492** | **+26,723** | `b7bf87e9d39289aa` |
| `scripts-door-manifest2.md` | 153,403 | **160,892** | **+7,489** | `0ef1be098a692a53` |

Each re-copy was proven a superset of what it replaced (`new.startswith(old)`) and each
source closes on its own `SCRIPTS SAFE`.

**The door's warning was right, and it recurred inside this delta.**
`scripts-door-evidence2.md` was re-copied at **71,228 B**, and the check in §E2 then found
it had grown again to **75,492**. Measured stable for 45 s at that size, ending on
`SCRIPTS SAFE`, before the final copy. The door's own figure — *"64,185 B at 03:59, 68,781
at 04:03 and 71,228 at 04:15 while I worked"* — extends to **75,492 at 04:25**.

**Root cure, because re-copying once does not hold.** The fills now drive, per carried
report, that the staged bytes still equal the door's own file under `build/*/doors/`, and
name the prefix case:

```
REFUSE: scripts-door-evidence2.md is not the bytes of its source
  …/build/evidence2/doors/scripts-door-evidence2.md; the copy is a strict PREFIX of a
  source that grew after the copy was taken — re-copy it
```

Driven (a 40,000-byte truncation of the staged copy). The pins bind the staged bytes to the
banner and never the staged bytes to their source; nothing before this noticed.

**The cap.** Package now **716,727 B**; whole window **746,654 B**, against the door's
estimate of ≈740,761 — the difference is the further growth above. Headroom to the
800,000 cap: **53,346**. Under my own 760,000 ceiling by **13,346**, which is the tightest
this landing has been: **another ~13 KB of growth in any carried source and B2 must split
again.** Stated so the next hand does not discover it at gate time.

## E2. SERIOUS 2 — the landed disclosure convention, carried and enforced

`origin/main` puts a `> *Landed copy, marked redaction: …*` line at **line 3** of four
landed door reports and of `evidence/identity/harness/research/probe-best-after-ci.md`.
Both dotted copies were rebuilt from source with that line inserted at line 3, verbatim in
that form:

> `> *Landed copy, marked redaction: the one GitHub review id quoted in this report is written with a middle dot after its fifth digit (51663·07677, 1 span) because the tree's fictional-register guard reads a ten-digit run as a telephone number. The original under `build/evidence2/doors/` in the campaign directory carries it whole; nothing else differs.*`

> `> *Landed copy, marked redaction: the one ten-digit git blob sha prefix quoted in this report is written with a middle dot after its fifth digit (21658·03894, 1 span) because the tree's fictional-register guard reads a ten-digit run as a telephone number. The original under `build/manifest2/doors/` in the campaign directory carries it whole; nothing else differs.*`

The second does **not** say "GitHub review id": that span is a ten-hex-digit git blob sha
prefix that happens to be all decimal digits, and the note says so. Copying the landed
wording unexamined would have put a false claim in the landed file.

| file | was | now | +bytes |
|---|---|---|---|
| `code-door-evidence2.md` | 39,939 | **40,297** | +358 |
| `code-door-manifest2.md` | 96,941 | **97,312** | +371 |

**The claim is now driven, not asserted.** At fill time, for each of the two: strip the two
inserted lines and what remains must equal the source with exactly one substitution — the
bare span dotted. Both pass. And a dotted copy arriving without its note refuses:

```
REFUSE: code-door-evidence2.md carries a dotted id but not the landed disclosure note at
  line 3 — the convention four landed door reports already carry
```

**The banner and land message no longer say "byte-for-byte".** They now say
`__BYTEFORBYTE__ of the __ADDS__ carried reports are byte-identical to the door's own file
under build/*/doors/, driven per file at fill time rather than asserted` — filling as
**4 of 6** — followed by the two files, the two edits, and the round-trip claim. The new
`BYTEFORBYTE` marker is a count of files proven equal, not a sentence.

## E3. SERIOUS 3 — the whole wall, in all six tooling files

`tools/session.py:591` enforces `NEVER_OPEN + NEVER_OPEN_SUBSTR`. All three fills and all
three windows now parse both, refuse if either regex fails or yields an empty list, and the
windows print the shape:

```
-- no sealed path (12 checked) and no never-open path in the package (4 walls, 2 name
   substrings); 35 wall NAME(s) quoted inside the reports, …
```

**Re-derived, and the door's own figure is already superseded** — it measured **27 in 4**
on the package as it then stood; over the re-copied package it is **35 in 5**, the extra
eight arriving with `scripts-door-evidence2.md`'s growth. B3: **219 in 5**. B4: **2 in 1**.

**NIT 6 closed too.** All 35 of B2's were read line by line and fall in four kinds, not the
two the old sentence named: a quotation of the two tuples, a list of what a door declares
it did not open, a decoy path under a scratch directory built to test the wall, or a row of
a probe table. The banner now names all four. B3's 219 were bucketed by predicate with the
residual sampled rather than read one by one — **that is a weaker read than B2's and is
said so here.** In both, **zero point at a real walled file**, and the machine-checked
claim is the one the window makes: no staged PATH is behind a wall, over all six walls,
refusing if one is.

## E4. MINOR 4 — the stale figures

`PROVENANCE` holds **64** entries (`d33498d81f4aa951`), not 62; `PENDING` re-derives to
**0** and `SPLITCOUNT`/`SPLITBYTES` to **8 / 911,022**. §5's table above is one round
behind on all four and the SUPERSEDED INDEX now says so rather than leaving §5 reading as
current.

## E5. THE ARTIFACTS AFTER THIS ROUND

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence3.py` | 27,481 | `983fd5904c20b494` |
| `build/free-tree-window-evidence3.sh` | 39,287 | `e73001f697690b00` |
| `build/banner-evidence3-draft.md` | 6,197 | `10f36df76b4dcd10` |
| `build/land-msg-evidence3-draft.txt` | 5,551 | `cf5fc41508756e0e` |
| `build/doors-provenance.py` | 5,950 | `d33498d81f4aa951` |

Package, all six, after the re-copies and the two notes:

| file | bytes | sha256[:16] |
|---|---|---|
| `code-door-evidence2.md` | 40,297 | `5347bef3ff357f34` |
| `code-door-manifest2.md` | 97,312 | `f4a41b2bb481bdb4` |
| `code-door-ruling.md` | 155,544 | `052c61336d35b2b6` |
| `scripts-door-evidence2.md` | 75,492 | `b7bf87e9d39289aa` |
| `scripts-door-manifest2.md` | 160,892 | `0ef1be098a692a53` |
| `scripts-door-phase2.md` | 187,190 | `c1a4a15349060710` |
| **total** | **716,727** | |

## E6. GUARDS AND DRY RUNS, RE-DRIVEN ON THE CHANGED PACKAGES

Clones of `main` at `68f5d7a`, packages applied and committed, `SPINE_TEST_WORKER=889`:

| landing | `test_pii` + `test_fictional_register` | `test_corpus -k STALE_REFUSAL` |
|---|---|---|
| B2 | `Ran 26 tests in 20.443s` … `OK` | `Ran 1 test in 0.267s` … `OK` |
| B3 | `Ran 26 tests in 20.959s` … `OK` | `Ran 1 test in 0.313s` … `OK` |
| B4 | `Ran 26 tests in 20.593s` … `OK` | `Ran 1 test in 0.300s` … `OK` |

Fresh clones, `LIBRATION_DRYRUN=1`, the window run from a scratch copy whose default
`LIBRATION_REPO` was `sed`-replaced with `/nonexistent`:

| | dirty | doors README | log entry | **diff bytes** | verdict |
|---|---|---|---|---|---|
| B2 | **9** = 6 + 3 | 56 files, 29/10/17 | 404 words | **746,654** | **READY** |
| B3 | **8** = 5 + 3 | 55 files, 28/10/17 | 477 words | **709,337** | **READY** |
| B4 | **4** = 1 + 3 | 51 files, 24/10/17 | 422 words | **75,783** | **READY** |

Three new refusals driven, each leaving the tree untouched: the stale/prefix copy (§E1), a
dotted copy without its note (§E2), and — from the earlier round — a report declared but
not carried. Controls restored and pass.

## E7. CUSTODY

Founder's checkout **never written to**: branch
`door-the-door-no-longer-inlines-what-its-manifest-says-it-ex`, `HEAD b47aa3b`,
`main`/`origin/main` **`68f5d7a`**, which is the base every figure here is measured
against. Every clone was re-pointed at `origin/main` with `git checkout -B main
origin/main`. No `free-tree-window-*.sh` was ever run against that checkout. All render
files removed; no `__pycache__` or `.pyc` created; no symlink, `.DS_Store` or bytecode in
any package. **B1's files untouched** — the coordinator is porting the substring check
there. Worker **889** throughout; no model called, no GitHub post, no wall opened.

---

# DELTA 4 — 2026-09-11: the anchor-order hole closed at the root, eleven further door findings closed, and everything re-measured on `main` at `4133a2b`

A second maker took this over. **Nothing above this line is edited.** Where a figure below
disagrees with one above it, the later one is the measurement, and the SUPERSEDED INDEX at
the end of this section names every figure that moved.

**`main` HAS MOVED.** Pull request 148 merged: `main` is now **`4133a2b`**, not `68f5d7a`.
Every number in every section above was measured against `68f5d7a` and **none of them
describes this landing any more.** Everything in this section was re-driven on fresh
clones of `4133a2b`. Scratch: `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bmaker3/`,
worker id **919** throughout. The founder's checkout was cloned from and never written to.

**A ROUND THIS REPORT NEVER RECORDED.** Between DELTA 2 and this section the previous
maker ran one more round — it closed the typed ordinal and fraction with the derived
markers `BACKLOGCOUNT`, `BACKLOGBYTES`, `SHARE`, `PKGSWITHDOORS`, `ORDINAL` and
`WALLENVIRONNOTE` — and wrote its `## DELTA 3` **only into `build/evidence4/MAKER-REPORT.md`**.
This report has no DELTA 3, and the fill and drafts it describes in §5 and DELTA 2 are two
rounds behind on disk. That round's artifacts are the baseline this section starts from:
fill `acc38a127dfb58ea`, banner draft `da97ca0d47d0d375`, message draft `bd21a9fc9aba7880`,
window `e73001f697690b00`. I verified by `grep` that the typed ordinal, the typed fraction
and the typed "four" are gone from all six drafts and that the six markers exist in all
three fills before building on those bytes.

## G1. F-1 (SERIOUS) — THE ANCHOR-ORDER HOLE, CLOSED AT THE ROOT

B3's scripts door proved that `PYANCHOR` proves the doors README's anchors' COUNTS and
never their ORDER, while the shared generator splices the text and then looks its later
anchors up in the **mutated** string. Two cures, both in all three windows:

**(a) A PHASE-1 PRE-PROOF.** Before anything is written, the window builds a temporary
mirror of exactly what PHASE 2 will see — the tree's `evidence/doors/*.md` copied in and
committed, this package's staged reports copied on top as untracked, the tree's own
README — and runs **the extracted generator itself** (`python3 "$PYDOORS_SRC" "$PRE"
"$PROV"`) against it. A non-zero rc refuses. Its output is then checked to be non-empty
(≥ 1000 bytes) and to carry each of the four anchors **exactly once and in order**, and
its `sha256` is kept as `$PREDIGEST`. PHASE 3 compares the README the real run produced
with `$PREDIGEST` byte for byte and refuses on a difference. This is B1's own shape —
`build/free-tree-window-evidence2.sh` at `73351d86a33acbeb` — so all four windows now
share it.

**(b) ORDER IN `PYANCHOR`.** `ANCHORS` is now a named tuple and
`pos = [d.index(a) for a in ANCHORS]; if pos != sorted(pos): REFUSE`.

**Driven — the door's own three arms, each committed to the clone so the tree stayed
clean, then re-filled, re-doored and run:**

| arm | before | now |
|---|---|---|
| **a** — the counted section moved INSIDE the `head…tail` span | `ValueError` at PYDOORS L91, rc 1, **dirty 7**, zero `REFUSE:` lines | `REFUSE: the doors README's anchors are out of order …` — rc 1, **dirty 0** |
| **b** — the two prose anchors transposed, both still once | **`READY`, rc 0, dirty 8, a silently corrupted landed README** | `REFUSE: … anchors are out of order …` — rc 1, **dirty 0** |
| **c** — the line-count sentence moved inside `[head, tail)` | `REFUSE … matched 0 times` **after the copy, dirty 7** | `REFUSE: the doors README generator fails on a mirror of what PHASE 2 will see: REFUSE: the doors README line-count sentence matched 0 times, not once.` — rc 1, **dirty 0** |

Arm **c** is the pre-proof's own refusal; arms **a** and **b** are the order check's. All
three now fire pre-write.

## G2. THE OTHER ELEVEN FINDINGS OF B2's OWN SCRIPTS DOOR

`build/evidence3/doors/scripts-door-evidence3.md` returned **SCRIPTS REFUSED** with F-1
BLOCKING and F-2…F-14. Every one is closed or answered below. Each cure went into **all
three windows** unless stated.

| finding | cure | driven |
|---|---|---|
| **F-2** `PYANCHOR` restates the generator's `RULES` and `KINDS` by hand | both are now `ast.literal_eval`-extracted from `free-tree-window-ceremony.sh`, as `PYPKG` already did, and `len(RULES)` must have a word in the generator's own `WORDS` map | one kind removed → `REFUSE: after the copy evidence/doors would hold unclassifiable file(s): ['arch-door-cures.md', …]` rc 1 **dirty 0** (was: 8 paths written, then the refusal). Three kinds added → `REFUSE: the generator now has 9 kinds and its own WORDS map has no word for that count` rc 1 **dirty 0** (was: a bare `KeyError: 9`) |
| **F-3** the read-back prints a universal it did not check, and `$copied` is never compared to `$n` | PHASE 2 asserts `[ "$copied" = "$n" ]`; the PHASE-3 `cmp` loop counts **its own iterations** and refuses unless that equals `$n` | a watcher cut the validated `$LIST` from 6 lines to 2 after PHASE 1's last line → `REFUSE: the read-back compared 2 file(s), not the 6 validated in PHASE 1` (was: `all 6 copied file(s) are byte-identical` printed while two were compared). A second drive with a **disclosed scratch-only** `head -2 "$LIST"` between the phases → `REFUSE: PHASE 2 copied 2 file(s) but PHASE 1 validated 6 …`, dirty 2 |
| **F-4** writability checked for three of the nine written paths | the `-w` test is now **inside the loop that runs over exactly the paths PHASE 2 copies**, so it is universal by construction | `chmod 555` on `evidence/doors` → `REFUSE: …/evidence/doors is not writable; this window creates evidence/doors/scripts-door-manifest2.md in it` rc 1 **dirty 0** (was: a raw `cp: Permission denied` after every PHASE-1 pass line) |
| **F-5** a typed citation of `main` that `main` contradicts | two new derived markers. `NOTEPRECEDENT` is every file on `main` whose **line 3 begins** with the landed note; `NOTEQUOTED` counts landed files carrying the phrase anywhere else. Both counting rules are stated in the banner | measured on `4133a2b`: **`records-door-143` and `evidence/identity/harness/research/probe-best-after-ci.md`**, and **3** quoting files (`records-door-144` line 155, `code-door-manifest` line 91, `records-door-145` line 63). The note stripped from both precedents in a clone → `REFUSE: no file on main carries the landed disclosure note at line 3; the banner cites a precedent that is not there` |
| **F-6** a duplicate pins line silently disarms a binding | `if right in pinned: sys.exit(...)`, and a second `main` line refuses too | the second pins line duplicated → `REFUSE: the pins name 'evidence/doors/code-door-evidence2.md' twice — a malformed pins file` rc 1 **dirty 0** (was: `READY`) |
| **F-7** the typed "first of the two" | closed by the previous maker's unrecorded round (`ORDINAL`, `SHARE`); **verified by grep** that no typed ordinal or fraction survives in any of the six drafts | — |
| **F-8** no splice guard on the land message | `PY4` now loops over `$BANNER` **and** `$MSG` and names the file it refuses | `the the` planted in the message **draft**, so the fill rendered it and the banner bound it → `REFUSE: land-msg-evidence3.txt says ['the'] twice in a row` rc 1 **dirty 0** (was: `READY`, and the `the the` in the landed commit body) |
| **F-9** the `⟢`-dates are counted only on line 1 | `ndates` counts every `⟢ YYYY-MM-DD` occurrence and refuses unless it is exactly 1 | a second `⟢ 2026-01-01` inserted, banner and snapshot together → `REFUSE: the banner carries 2 ⟢-dates; exactly one, on line 1, is the head's` rc 1 **dirty 0** (was: `READY`, the contradictory date landed) |
| **F-10** `$TMPDIR` never validated; a relative one lands inside the repository | `$T` is proved absolute, a directory and writable **before the first `mktemp`**, each with its own `REFUSE:` | four shapes driven, all rc 1 **dirty 0**, each with a named refusal: `.` → *not an absolute path*; an unwritable dir → *not writable*; a missing path and a plain file → *not a directory*. (Was: three raw `mktemp: mkstemp failed` lines with no `REFUSE:`, and with `TMPDIR=.` a refusal that blamed the tree for two files the window had created itself) |
| **F-11** `land-msg-*-as-doored.txt` is read by nothing | `$MSGDOORED` is now a window input: proved readable and non-empty by name, and `cmp`'d against `$MSG` before the banner's own `cmp`. The `MSGDIGEST` binding is kept as well — two bindings, not one | the snapshot removed → `REFUSE: …/land-msg-evidence3-as-doored.txt is missing`; a line appended to the message after the door → `REFUSE: the land message has changed since it was doored.` Both rc 1 **dirty 0** |
| **F-12** the dry-run founder guard fails OPEN on a `stat` error | the `except OSError` branch now prints `yes`, the refusing verdict | `FOUNDER` repointed at `/nonexistent/no/such/checkout` in a scratch copy → `REFUSE: a DRY RUN STILL WRITES, and this one is pointed at the founder's own checkout …` rc 1 **dirty 0**. (Was: `no`, the admitting verdict) |
| **F-13** the trailers are checked but not their order | one ordered test on the last two lines, which prints them when it refuses | the two trailers transposed → `REFUSE: the land message's last two lines are not its two trailers in order (Co-Authored-By, then Claude-Session); they are: …` rc 1 **dirty 0** (was: both `grep -qx` tests passed) |
| **F-14** 21 unhandled reads; the `PENDING` justification clause | **not closed.** The bare reads remain, all pre-write and all failing closed; the dangling clause behind a zero is unchanged. Recorded, not cured |
| **N-a…N-g** | N-a is closed by F-10's `$TMPDIR` block; N-b by F-2's extraction; N-c by this section; N-d (the typed `800,000` cap), N-e (unformatted large numbers), N-f (the doubled article in one refusal) and N-g (the fill reads `tools/session.py` from the working tree) are **carried, not cured** |

**And the trap.** B3's scripts door F-5: the `EXIT` trap was installed after both `mktemp`s,
so a failure of the second leaked the first. All four temporaries are now pre-declared,
the trap is installed, and only then are the `mktemp`s run. **Driven with an isolating
control** — the same file with only the trap moved back after the `mktemp`s — the second
template pointed at an unwritable path in both:

```
cured:   rc=1 dirty=0 temporaries left in TMPDIR: 0
control: rc=1 dirty=0 temporaries left in TMPDIR: 1   evidence3-list.27GGuX
```

## G3. THE PINS BINDINGS ARE NOW ANCHORED ON THEIR OWN SENTENCES

B1's scripts door's **N-p** showed the bare-substring form let a whole landing through: a
banner that had stopped binding `main` still carried a seven-hex run elsewhere. This
window searched the whole flattened banner for each bare digest. Now:

- each staged file's digest is anchored on **its own name** — `` `<name>` `<sha256[:16]>` ``
  — so one file's digest cannot satisfy another's;
- `main` on `` on `main` at `<sha>` ``;
- the land message on `` land message is `<digest>` ``;
- **new**, a fourth binding: `` pins digest is `<digest>` ``, one `sha256` over the pins
  file's own non-`main` lines, from a new derived marker `PKGDIGEST`. Both drafts of all
  three landings gained the sentence.

Driven: one staged byte moved **and the pins hand-regenerated to match** →
`REFUSE: the doored banner does not carry `<name>` `<sha256[:16]>` for
['evidence/doors/code-door-ruling.md'] — it describes some other package`, rc 1, **dirty 0**.

## G4. THE SPLIT RULE THE DRAFTS ASSERTED IS NOT THE RULE IN FORCE

Both B2's scripts door (F-7) and B3's code door (SERIOUS 2b) recorded that *"the backlog is
split by the landing whose work each report doored"* is false: `banner-door-ruling` rides
B1 while `code-door-ruling` rides B2, and the manifest2 landing's four are split between B2
and B4. **All six drafts now say what the split actually is** — by what was final when each
package was staged and by what fits under the cap, and that it does **not** keep one
landing's reports together, naming the two landings whose reports are split. No marker can
fix a rule that was never true; the sentence had to change.

## G5. EVERY MARKER, RE-DERIVED ON `4133a2b`

| marker | B2 |
|---|---|
| `ADDS` / `TOTALPATHS` | 6 / 9 |
| `PKGBYTES` | **726,921** |
| `PKGDIGEST` | `89918a5740191428` |
| `MSGDIGEST` | `d30cdf7bee484289` |
| `MAINSHA` | **`4133a2b`** |
| `DOORSBEFORE` / `DOORSAFTER` | 50 / 56 |
| `KINDSPLIT` | 3 code doors and 3 scripts doors |
| `PROVDOOR` / `PROVCOORD` / `PROVUNSET` | 29 / 10 / 17 — sums to 56 |
| `BYTEFORBYTE` | 4 of 6 |
| `DOTTEDIDS` / `DOTTEDNOTE` | 2 / `code-door-evidence2.md` line 73, `code-door-manifest2.md` line 1462 |
| `NOTEPRECEDENT` / `NOTEQUOTED` | `records-door-143` and `…/probe-best-after-ci.md` / 3 |
| `PHONEHITS` / `PINNEDTRAILER` / `STALEHITS` | 0 / 0 / 0 |
| `WALLQUOTES` / `WALLFILES` | 35 / 5 |
| `TOKENFILES` | 3 |
| `BACKLOGCOUNT` / `BACKLOGBYTES` / `SHARE` / `PKGSWITHDOORS` / `ORDINAL` | 15 / 1,688,986 / 43.0 % / 4 / second |
| `SPLITCOUNT` / `SPLITBYTES` | 9 / 962,065 |
| `PENDING` | **5** — `banner-door-evidence2` has since been written, and the four door reports of B2's and B3's own rounds |
| `LANDDATE` | 2026-09-11 |

**Zero markers measured and unused** in either draft.

## G6. THE RE-COPY CHECK, AND A SOURCE THAT WILL NOT HOLD STILL

Every carried report was compared with its live source. Twelve of the thirteen across the
three packages are final. **`scripts-door-evidence2.md` grew twice while I worked** — its
own door is still appending delta rounds:

| time | source bytes | what |
|---|---|---|
| 04:25 (DELTA 2's copy) | 75,492 | round 8 |
| 04:44 | **81,985** (+6,493) | round 9 — re-copied |
| 05:04 | **85,686** (+3,701) | round 10 — **re-copied again; this is the byte size B2 carries** |

`sha256[:16]` of the carried copy: **`9a4a92b3891a7016`**. Each re-copy was proven a
superset of the copy it replaced (`new.startswith(old)`), and each source closes on
`SCRIPTS SAFE`. The fill's own refusal was driven again on a 40,000-byte truncation:
`REFUSE: scripts-door-evidence2.md is not the bytes of its source …; the copy is a strict
PREFIX of a source that grew after the copy was taken — re-copy it`.

The other two carried copies that are not byte-identical are the two declared dottings,
each with its `> *Landed copy, marked redaction: …*` note at line 3, and the fill drives
the round trip.

## G7. **THE CAP: B2 IS 1,690 BYTES UNDER MY OWN CEILING, AND THE SOURCE IS STILL GROWING**

Measured by the door's own expression on a clone of `4133a2b` with the whole window output
committed — `git diff 4133a2b..HEAD -- . ':(exclude)evidence/captures/' | wc -c`:

| | diff bytes | vs 760,000 ceiling | vs 800,000 cap |
|---|---|---|---|
| **B2** | **758,310** | **−1,690** | headroom **41,690** |
| B3 | 710,230 | −49,770 | headroom 89,770 |
| B4 | 132,153 | −627,847 | headroom 667,847 |

`git diff --name-status` yields only `A` and `M` for all three — **no rename** — so landing
C's new second-diff branch is a no-op and these are the figures the cured door reads.

**I did not split, and I am saying why it may have to be.** `scripts-door-evidence2.md`
gained 6,493 bytes in one round and 3,701 in the next, forty minutes apart, and its door is
still open. **One more round of that size takes B2 over the 760,000 ceiling**; six more take
it to the cap. Both split options are **measured, not estimated**, on clones of `4133a2b`
with the fill and window re-run:

| proposal | B2's diff after | headroom to the cap |
|---|---|---|
| move **`scripts-door-phase2.md`** (187,190 B) to a fifth evidence landing | **567,313** | 232,687 |
| move **`code-door-ruling.md`** (155,544 B) instead | **599,886** | 200,114 |

**I recommend the first.** `scripts-door-phase2.md` is the identity landing's only report in
the backlog, so moving it splits no landing's block that is not already split, and it buys
the most slack against a source that grows by the round. Its cost is stated rather than
hidden: the sentinel `THE DOOR REPORTS OF FOUR LANDINGS ENTER THE RECORD` becomes false and
must change in the banner draft and in both of the window's greps, the log entry's naming
paragraph must change with it, and the word floor must be re-measured for the new literal.

**A second reason to expect a re-fill.** The founder's checkout went dirty at 05:0x with
**44 staged paths** — `evidence/verify/**`, `banner-door-ruling.md`, `records-door-146.md`,
the two appends and the captures README — which is **B1's own window output**, not mine.
When B1 merges, `evidence/doors/` gains two files on `main`, `DOORSBEFORE` becomes 52, the
doors README this landing re-derives grows, and every split marker moves. All of it is
derived, so a re-fill is one command — and it is forced rather than remembered, because the
pins carry `main  <sha40>` and the window refuses unless `git rev-parse main` equals it.

## G8. THE GUARDS, AND THE HAPPY PATH

Clone of `main` at `4133a2b`, the package applied and the window's output committed,
`SPINE_TEST_WORKER=919`, from the repository root:

```
python3 -m unittest packages.spine.tests.test_pii packages.spine.tests.test_fictional_register
   Ran 26 tests in 21.756s
   OK
python3 -m unittest -k STALE_REFUSAL packages.spine.tests.test_corpus
   Ran 1 test in 0.457s
   OK
```

Fresh clones, `LIBRATION_DRYRUN=1 SHA=4133a2b`, the window run from a scratch copy whose
default `LIBRATION_REPO` was `sed`-replaced with `/nonexistent` (reverting that line and the
`W=` line reproduces the shipped file byte for byte, proven by comparison):

| | dirty | doors README | log entry | `fix_plan` | diff bytes | verdict |
|---|---|---|---|---|---|---|
| **B2** | **9** = 6 + 3 | 56 files, 29/10/17 | **416 words**, floor 410 | +117 −0 | **758,310** | **READY** |
| B3 | 8 = 5 + 3 | 55 files, 28/10/17 | 471 words, floor 465 | +110 −0 | 710,230 | READY |
| B4 | 5 = 2 + 3 | 52 files, 25/10/17 | 493 words, floor 487 | +110 −0 | 132,153 | READY |

**Every floor was re-measured, not carried.** The `PY2` blocks were sed-extracted into
standalone files and run against a clean clone of `4133a2b` with each landing's own
validated count; the floors are those figures minus six. B2's entry moved 404 → 416 words
because its sibling paragraph was reworded; **B3's moved 477 → 471, which its old floor of
471 would have passed with zero headroom** — the 7b defect, met again and cured the same way.

## G9. THE ARTIFACTS AFTER THIS ROUND

| file | bytes | sha256[:16] | change |
|---|---|---|---|
| `build/free-tree-window-evidence3.sh` | 49,411 | **`d11decc56bf29399`** | +204 −59 over 20 hunks, 660 → 806 lines |
| `build/fill-banner-evidence3.py` | 34,458 | **`10663cacec15f28d`** | +57 −4 over 3 hunks, 537 → 590 lines |
| `build/banner-evidence3-draft.md` | 7,208 | **`3262dd1ec9342615`** | +16 −7, 86 → 95 lines |
| `build/land-msg-evidence3-draft.txt` | 6,073 | **`c8a0258366376668`** | +5 −2, 69 → 72 lines |
| `build/doors-provenance.py` | 6,415 | **`daae31763eef0e41`** | +6 −0, appended only |

Package, all six, `sha256[:16]` of the staged bytes:

| file | bytes | sha256[:16] |
|---|---|---|
| `code-door-evidence2.md` | 40,297 | `5347bef3ff357f34` |
| `code-door-manifest2.md` | 97,312 | `f4a41b2bb481bdb4` |
| `code-door-ruling.md` | 155,544 | `052c61336d35b2b6` |
| `scripts-door-evidence2.md` | **85,686** | **`9a4a92b3891a7016`** |
| `scripts-door-manifest2.md` | 160,892 | `0ef1be098a692a53` |
| `scripts-door-phase2.md` | 187,190 | `c1a4a15349060710` |
| **total** | **726,921** | |

## G10. CUSTODY

The founder's checkout `/Users/deepankerseth/Work/Libration AI Platform` was **cloned from
and never written to**: `HEAD` and `main` both `4133a2b`, branch `main`, at my start
(`git status --porcelain | wc -l` = 0) and at my close (44 staged paths, **all of them B1's
window output** — `evidence/verify/**`, two door reports, two appends, the two READMEs,
`fix_plan.md`, `session/HANDOFF_LOG.md`; none is my hand's). **No window was ever run
against it**: every scratch copy had its default `LIBRATION_REPO` `sed`-replaced with
`/nonexistent` and every run passed `LIBRATION_REPO=<clone>` explicitly; the dry-run founder
guard was driven only with its `FOUNDER=` line repointed at a path of my own.
**No render file was left in `build/`** — every fill wrote into
`…/tmp/bmaker3/camp/build/`, and `build/banner-evidence{3,4,5}*.txt`,
`build/land-msg-evidence{3,4,5}*.txt` and `build/evidence{3,4,5}-package-pins.txt` do not
exist there. No `__pycache__` and no `.pyc` created. **B1's files were not touched** —
`build/evidence2/`, `build/fill-banner-evidence.py`, `build/free-tree-window-evidence2.sh`,
`build/banner-evidence-draft.md` and `build/land-msg-evidence-draft.txt` are unchanged;
B1's window was read only, to copy its pre-proof shape. `build/doors-provenance.py` was
**appended to only** — the original 5,950 bytes up to its closing brace are a byte prefix
of the new file, proven. Worker **919** throughout; no model called, no GitHub post, no
`git stash`, no `pkill`, no wall opened.

---

# SUPERSEDED INDEX — DELTA 4

| stated earlier | in | superseded by |
|---|---|---|
| every figure measured against `main` **`68f5d7a`** | all sections above | **`4133a2b`** — pull request 148 merged |
| whole-window diff 709,871 → 710,321 → **746,654** | §1, DELTA, DELTA 2 | **758,310** |
| package **716,727 B**, `scripts-door-evidence2` `b7bf87e9d39289aa` at 75,492 B | DELTA 2 §E1/§E5 | **726,921 B**, **`9a4a92b3891a7016`** at **85,686 B** |
| tooling digests `983fd5904c20b494` / `e73001f697690b00` / `10f36df76b4dcd10` / `cf5fc41508756e0e` / `d33498d81f4aa951` | DELTA 2 §E5 | **`10663cacec15f28d`** / **`d11decc56bf29399`** / **`3262dd1ec9342615`** / **`c8a0258366376668`** / **`daae31763eef0e41`** |
| `PROVENANCE` 64 entries | DELTA 2 §E4 | **65** — `records-door-148.md` declared for B4 |
| `FLOOR = 398`, log entry 404 words | §5 | **410**, entry **416 words** |
| dry run `dirty 9`, README 56, `fix_plan +85` | §6, DELTA 2 §E6 | dirty 9, README 56, **`fix_plan +117`** |
| `SPLITCOUNT` 8 / 909,109 | DELTA 2 §E4 | **9 / 962,065** |
| `PENDING` **0** | DELTA, DELTA 2 | **5** — this landing's own doors and B1's banner door have since been written |
| *"the backlog is split by the landing whose work each report doored"* | §1 and the drafts | **not the rule in force** — G4 |
| *"`origin/main` … at line 3 of four landed door reports"* | DELTA 2 §E2 and the banner | **one** landed door report and `probe-best-after-ci.md`; 3 more quote it — G2 F-5 |
| the guard runs at worker **889** | §4, DELTA 2 §E6 | re-driven at worker **919** on `4133a2b` — G8 |

---

# DELTA 6 — 2026-09-11: a sentence that outlived its fact, a singular over three packages, a comment that counted three temporaries, and a binding that does not bind what it said

`build/evidence3/doors/scripts-door-evidence3.md`'s delta round returned **SCRIPTS REFUSED on
D-1 alone**, with three smaller findings. All four are closed. The three landings' drafts,
fills and windows all took the cures where they applied; **B2 is the landing D-1 was about**.

## K1. D-1 (SERIOUS) — THE BANNER SAID A REPORT "DOES NOT EXIST YET" WHILE NAMING IT

The closing paragraph ended *"The manifest2 landing's records door is written after that
landing's pull request merges and does not exist yet; the landing that carries it holds room
for it by a refusal."* That was true when it was written. It stopped being true in DELTA 4's
J1: pull request 148 merged, `records-door-148.md` (52,956 B) was written against it and is
**staged in `build/evidence5/pkg`** — and `__SPLITNAMES__`, derived four sentences earlier in
the same paragraph, **names it**. A banner contradicting its own derived marker is the defect
this family exists to stop.

**The clause is removed rather than reworded.** Nothing replaces it: `SPLITCOUNT`,
`SPLITNAMES` and `PENDING` already say where every unlanded report is, from the directory
rather than from a sentence. A sentence that restates a marker is a second copy that can go
stale, and this one did. Removed from **B2's and B3's banner and land message**; B4's drafts
never carried it — DELTA 4 rewrote them to say the room is filled.

## K2. D-2 — "ANOTHER EVIDENCE LANDING'S PACKAGE", SINGULAR, OVER THREE

All six drafts said *"staged under **another evidence landing's package**"* beside a
`SPLITCOUNT` of 9, 10 and 13 spread over **three** other packages. B1's scripts door named the
same shape on B1's own draft. A new derived marker closes it:

```
SPLITLANDINGS    3    OTHER build/evidence*/pkg packages the held-back reports are staged
                      under — derived, because the sentence that names them read "another …
                      package" in the singular while there were three
```

All six drafts now read *"staged under `__SPLITLANDINGS__` other evidence landings' packages"*.
It fills **3** for every landing, which is what a four-package split looks like from inside any
one of them.

## K3. D-3 — THE TRAP COMMENT COUNTED THREE TEMPORARIES; THERE ARE FOUR

DELTA 4 added `$PRE`, the pre-proof directory, to the trap and did not update the comment above
it. All three windows now say **FOUR** and name them: `$LIST`, `$ENTRY`, `$PYDOORS_SRC` and
`$PRE`. The trap itself was already right — DELTA 4 drove it with an isolating control — so
this is the comment catching up with the code, which is the direction that matters least and
is still wrong until it is fixed.

## K4. D-4 — `PKGDIGEST` DOES NOT BIND THE PINS' LINE ORDER, AND NOW SAYS SO

The marker's own description claimed it was a digest over the pins file's lines *"in the order
the fill writes them"*. It is not. `PYPIN` rebuilds the string from the pins it **parsed**,
over `staged` — which is sorted — so the file's line order never enters the digest.

**Driven rather than reasoned.** The pins' six non-`main` lines reversed after the fill, banner
and snapshot untouched: **`READY`, rc 0, dirty 9.** The door was right.

The description now states what it does bind and what it does not:

> *sha256 (first 16) over the pins' {path: digest} SET, each line rendered `<sha>  <path>` and
> joined in sorted-path order. THE LINE ORDER OF THE FILE IS NOT BOUND: the window rebuilds
> this string from the pins it PARSED, sorted, so a pins file whose lines are reversed yields
> the same digest and reaches READY — a scripts door drove it. What it binds is the set: a path
> added, dropped or re-hashed after the banner was doored changes it…*

Nothing about the **set** is weakened: a duplicated path still refuses (DELTA 4's F-6 cure), a
pinned set that is not the staged set still refuses, and every per-file digest is still anchored
on its own name in the doored banner. **The claim was too strong; the guard is unchanged.**

## K5. RE-DRIVEN

Fresh clones of `main` at `4133a2b`, `LIBRATION_DRYRUN=1`, the window run from a scratch copy
whose default `LIBRATION_REPO` was `sed`-replaced with `/nonexistent`. **Zero markers measured
and unused** in any of the six drafts.

| | dirty | log entry | diff bytes | verdict |
|---|---|---|---|---|
| **B2** | **9** = 6 + 3 | 416 words, floor 410 | **758,129** (−181) | **READY** |
| B3 | 8 = 5 + 3 | 499 words, floor 493 | 710,246 (−181) | READY |
| B4 | 5 = 2 + 3 | 493 words, floor 487 | 132,157 (+4) | READY |

No entry literal changed, so **no floor was re-measured this round** — the three word counts
are unchanged from DELTA 4 and DELTA 5. B2's headroom to the 800,000 cap is **41,871**, and to
my own 760,000 ceiling **1,871**; DELTA 4 §G7's split proposal stands unchanged.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence3.py` | 35,024 | **`eaca87b09c53620c`** |
| `build/free-tree-window-evidence3.sh` | 49,493 | **`5d223097e49fe7c4`** |
| `build/banner-evidence3-draft.md` | 7,048 | **`eb8a54bb3785f0b3`** |
| `build/land-msg-evidence3-draft.txt` | 5,917 | **`2c7a998cdcf49e35`** |
| `build/fill-banner-evidence4.py` | 33,422 | `52ceafd99e64be4a` |
| `build/free-tree-window-evidence4.sh` | 50,992 | `ecab206652560e1b` |
| `build/banner-evidence4-draft.md` | 6,690 | `5ffacfd7d88ed668` |
| `build/land-msg-evidence4-draft.txt` | 5,921 | `6986122df676f618` |
| `build/fill-banner-evidence5.py` | 35,882 | `e0fcc01bd1b6b420` |
| `build/free-tree-window-evidence5.sh` | 50,790 | `f7aa1a4722f53b84` |
| `build/banner-evidence5-draft.md` | 7,097 | `a9c89028cc5a910a` |
| `build/land-msg-evidence5-draft.txt` | 6,385 | `522e272a92e77ef3` |

`build/doors-provenance.py` `daae31763eef0e41` and all thirteen staged reports are unchanged.
Founder's checkout cloned from and never written to; **B1's files untouched** (its records door
is running); no render file left in `build/`; worker **919**; scratch removed.

| stated earlier | superseded by |
|---|---|
| diff **758,310** / **710,427** / **132,153** | **758,129** / **710,246** / **132,157** |
| tooling digests of DELTA 4 §G9 and DELTA 5 | the table above |
| *"the manifest2 landing's records door … does not exist yet"* | **retired** — it exists, it is staged in B4, and `SPLITNAMES` names it — K1 |
| *"another evidence landing's package"* | **`__SPLITLANDINGS__` other evidence landings' packages**, filling 3 — K2 |
| *"THREE of them"* (the trap comment) | **FOUR**, named — K3 |
| `PKGDIGEST` *"in the order the fill writes them"* | the **set**, not the order; a reversal reaches READY, driven — K4 |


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

## THE RECIPE — B2, END TO END

**The window refuses without all five inputs**, and two of them are `cp`s that nothing else
produces: `build/banner-evidence3.txt`, `build/land-msg-evidence3.txt`,
`build/evidence3-package-pins.txt` (all three written by the fill) and
`build/banner-evidence3-as-doored.txt`, `build/land-msg-evidence3-as-doored.txt` (the two snapshots,
taken by hand after the banner door signs). It also proves `build/doors-provenance.py` and
`build/free-tree-window-ceremony.sh` readable, which are landed campaign tooling already in
place.

```sh
# 1. FILL — writes the banner, the land message and the pins. Re-run it on the day the
#    window opens: the banner is dated today and the pins carry main's 40-hex sha, and the
#    window refuses on either being stale.
python3 build/fill-banner-evidence3.py            # measure only, writes nothing
python3 build/fill-banner-evidence3.py --write

# 2. BANNER DOOR — an independent agent reads build/banner-evidence3.txt and
#    build/land-msg-evidence3.txt and signs or refuses. Nothing below runs until it signs.

# 3. THE TWO SNAPSHOTS — taken AFTER the door signs, from the doored bytes. These are the
#    two inputs no other step produces, and the window refuses by name without them.
cp build/banner-evidence3.txt   build/banner-evidence3-as-doored.txt
cp build/land-msg-evidence3.txt build/land-msg-evidence3-as-doored.txt

# 4. WINDOW — validates everything, then writes 6 reports, the banner into fix_plan.md,
#    one HANDOFF_LOG entry and the re-derived doors README. SHA is main's short sha.
SHA=$(git -C "$LIBRATION_REPO" rev-parse --short main) \
  bash build/free-tree-window-evidence3.sh        # expect READY, dirty 9

# 5. GATE — the wrapper the READY line prints, verbatim.
nohup env SPINE_SHARDS=2 scripts/land.sh <campaign>/build/land-msg-evidence3.txt \
  > <campaign>/captures/land-capture-evidence3.txt 2>&1

# 6. CI green, then the RECORDS DOOR on the pull request, then merge.
```

**Every re-run is forced, not remembered.** If `main` moves between steps 1 and 4 the window
refuses (`main is X but the banner was filled against Y`); if the day rolls over it refuses
on the banner's date; if the message or the banner changes after step 3 it refuses on the
`cmp` and on the digest inside the doored banner. Re-running step 1 re-derives every marker.

## M6. RE-DRIVEN ON `main` AT `3e16142`

| | dirty | doors README | log entry | diff bytes | verdict |
|---|---|---|---|---|---|
| **B2** | **9** = 6 + 3 | 58 files, 31 door / 10 coordinator / 17 unestablished | **416 words**, floor 410 | **758,228** | **READY** |

**Zero markers measured and unused.** B1's landing moved `evidence/doors/` from 50 reports to
**52** on `main`, and every count above follows it by derivation.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence3.py` | 36,057 | **`40aff20e0c82bdb8`** |
| `build/free-tree-window-evidence3.sh` | 49,939 | **`5e3ffc7228fdddc9`** |
| `build/banner-evidence3-draft.md` | 7,095 | **`8a3d8db3b6f317cc`** |
| `build/land-msg-evidence3-draft.txt` | 5,962 | **`cf1697de400a3051`** |

`build/doors-provenance.py` `daae31763eef0e41` and the staged package are unchanged.
Founder's checkout cloned from and never written to; **B1's files untouched** (B1 is landed);
no render file left in `build/`; worker **919**; scratch removed.

| stated in DELTA 6 | superseded by |
|---|---|
| measured against `main` **`4133a2b`** | **`3e16142`** — B1 landed; `evidence/doors/` holds 52, not 50 |
| diff **758,129** | **758,228** |
| fill `eaca87b09c53620c`, window `5d223097e49fe7c4`, banner draft `eb8a54bb3785f0b3`, message draft `2c7a998cdcf49e35` | **`40aff20e0c82bdb8`** / **`5e3ffc7228fdddc9`** / **`8a3d8db3b6f317cc`** / **`cf1697de400a3051`** |

---

# DELTA 9 — 2026-09-11: a banner door's three grounds, and the count this family cannot hold still

`build/evidence3/doors/banner-door-evidence3.md` returned **BANNER REFUSED** on three grounds
with advisories. All are closed. **`main` is `3e16142`** (B1 landed) and everything below was
re-driven on fresh clones of it.

## N1. GROUND 1 — THE CURE REACHED THE BANNER AND NOT THE MESSAGE

DELTA 4's F-5 replaced the typed *"at line 3 of four landed door reports"* with the derived
`NOTEPRECEDENT` / `NOTEQUOTED` — **in the banner draft only**. The land message still typed
`four`. It now renders the same two markers, in the same two counting rules: `main` carries
the note at line 3 of **`records-door-143` and `…/probe-best-after-ci.md`**, and **3** further
landed files quote the phrase elsewhere.

**This is the fourth time a cure has reached three of the four files the prose lives in**
(DELTA 5, DELTA 8's F-1, DELTA 8's own D-2, and now this). The four are the banner draft, the
land-message draft, and the two literals inside the window — `PY2`'s entry and the sentinel.
It is recorded here as the pattern it is: **a prose cure is not done until all four are
grepped.**

## N2. GROUND 2 — A COUNT THAT CANNOT BE HELD STILL, REMOVED FROM THE COUNTING

The door measured `PENDING` at **7** when the fill ran and **8** forty seconds later, because
`scripts-door-evidence5.md` was written in between. That is not a defect in the marker: **the
doors that judge these evidence landings write into `build/evidence*/doors/` while the
landings run**, so a live count of them is stale before the banner it sits in can be doored,
and no re-fill can fix a set that grows during the ceremony.

**Cured by scope, in all three fills.** `PENDING` and `PENDINGNAMES` now exclude
`build/evidence*/doors/` and count everything else the campaign has written. Measured on
`3e16142`: **`PENDING 0` for all three landings** — every other door report is on a package or
on `main`.

All six drafts now state the rule instead of a number: *"The doors of these evidence landings
themselves are not in that count and are not counted anywhere: they are written while the
ceremony runs — one appeared forty seconds after a fill — so any number for them is stale
before it is doored. **By rule they ride the first landing of the buildout that follows**,
each needing a row in the shared provenance first, which is the same rule every report carried
here met."*

## N3. GROUND 3 — THE ENTRY'S HELD-BACK CLAUSE, DERIVED

`PY2` still said *"staged under **another evidence landing's package**"* — singular, over two
— and named five of the seven. DELTA 6's D-2 cured that sentence in the drafts and missed this
template. The window now measures the held-back set itself, before `PY2` runs, and passes the
whole clause in. As it lands:

> *"**7** door reports are staged under **2** other evidence landings' packages and absent
> from `main` — `banner-door-cure`, `banner-door-manifest2`, `code-door-cure`,
> `code-door-model`, `records-door-147`, `records-door-148`, `scripts-door-cure`, **791,667
> bytes** between them"*

Seven of seven, both packages, and the byte total — all read from disk against `main`'s own
tree list.

## N4. THE ADVISORIES

- **The universals were true of 6 paths and false over 9.** *"Not one landed line moves"*,
  *"no append here and no edit"*, *"no landed file is appended to"* — the landing writes three
  more paths than it stages, and two of them are exactly an append and a rewrite. All six
  drafts now scope the claim to the staged paths and **name what happens to the other three**:
  the banner is inserted at the top of `fix_plan.md`'s `## Now` (append-only, and the window
  refuses if a line is removed), one entry is **appended** to `session/HANDOFF_LOG.md`, and
  `evidence/doors/README.md` is **rewritten in place** by the shared generator.
- **"Carried unedited" excepted.** The entry said every report *"is the bytes its door wrote,
  carried unedited"* while two copies carry a dotted id and an inserted note. It now reads
  *"carried unedited except where this entry says otherwise — two copies carry one dotted id
  and, at line 3, the landed disclosure note that declares it"*.
- **`sixteen` versus `16`.** The banner said *"first sixteen"* and the message *"first 16"* of
  the same digests. Both say **16** now, in all three landings.

## N5. RE-DRIVEN ON `3e16142`

| | dirty | log entry | diff bytes | verdict |
|---|---|---|---|---|
| **B2** | **9** = 6 + 3 | **441 words**, floor **435** | **759,142** | **READY** |
| B3 | 8 = 5 + 3 | 499 words, floor 493 | 711,053 | READY |
| B4 | 5 = 2 + 3 | 518 words, floor 512 | 133,412 | READY |

`PENDING 0` on all three; **zero markers measured and unused**. B2's floor was re-measured
(416 → 441 words as the derived clause and the exception entered the entry).

**The splice guard caught my own hand, and I say so.** My first draft of the scoped universal
put *"and"* against *"and"* across a line break; the fill refused:
`REFUSE: banner-evidence3.txt says ['and'] twice in a row`, on all three landings, before any
window ran. That is the guard doing exactly what B2's own scripts door added it for.

## N6. **B2 IS NOW 858 BYTES UNDER MY OWN CEILING**

| | diff | vs 760,000 ceiling | vs 800,000 cap |
|---|---|---|---|
| **B2** | **759,142** | **−858** | headroom **40,858** |

DELTA 4 §G7 reported 1,690 under and DELTA 6 1,871; the prose this round added took it to
**858**. The cap is not in danger — 40,858 bytes of headroom — but **the ceiling I set for
this landing is now effectively reached**, and one more paragraph of banner or one more door
round in a carried source crosses it. The measured split proposals stand and are unchanged:
moving `scripts-door-phase2.md` (187,190 B) takes B2 to ~567,000; moving `code-door-ruling.md`
(155,544 B) takes it to ~600,000. **I have not split, and this is the third round in which I
am saying it may have to be.**

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence3.py` | 36,920 | **`32aaf39310fff581`** |
| `build/free-tree-window-evidence3.sh` | 51,530 | **`f5762bbee55b9055`** |
| `build/banner-evidence3-draft.md` | 7,957 | **`2837c617363635d4`** |
| `build/land-msg-evidence3-draft.txt` | 6,985 | **`26499e655018f441`** |

`build/doors-provenance.py` `daae31763eef0e41` and the six staged reports are unchanged.
Founder's checkout cloned from and never written to; **B1's files untouched**; **B2's real
renders in `build/` were not touched** — every fill wrote into scratch; worker **919**;
scratch removed.

| stated earlier | superseded by |
|---|---|
| diff **758,228** (DELTA 8) | **759,142** — 858 under the ceiling |
| `FLOOR = 410`, entry **416 words** | **435**, entry **441 words** |
| fill `40aff20e0c82bdb8`, window `5e3ffc7228fdddc9`, banner draft `8a3d8db3b6f317cc`, message draft `cf1697de400a3051` | **`32aaf39310fff581`** / **`f5762bbee55b9055`** / **`2837c617363635d4`** / **`26499e655018f441`** |
| `PENDING` **5** and its names, counted over every `build/*/doors/` | **0** — this family's own doors are excluded by scope and ride the buildout's first landing by rule — N2 |
| *"at line 3 of four landed door reports"* in the LAND MESSAGE | the derived `NOTEPRECEDENT` / `NOTEQUOTED` — N1 |
| *"staged under another evidence landing's package"* in the ENTRY | **7 reports, 2 packages, 791,667 bytes**, measured — N3 |
| *"not one landed line moves" / "no append here and no edit"* | scoped to the staged paths, with the README rewrite and the log append named — N4 |


---

# DELTA 10 — 2026-09-11: a head clause the body already contradicted, an exclusion wider than the rule it states, and two corrections to my own DELTA 9

`build/evidence4/doors/scripts-door-evidence4.md`'s DELTA ROUND 5 refused on F-8 and logged
F-9; `build/evidence3/doors/banner-door-evidence3.md` (`40fc7c1d7b8033d5`) refused this landing
on a `PY2` bullet with two limbs. All are closed. **Nothing above this line is edited.**
**`main` is `3e16142`.**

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

**READY — rc 0, dirty 9 = 6 + 3**, log entry **539 words** against a floor of
**533**, **`PENDING 0`**, zero markers measured and unused, **diff 759,804 bytes**
(headroom **40,196** to the 800,000 cap).

The floor was **re-measured, not typed**: the entry moved 441 → 539 words as the
paperwork paths entered it, and a floor left at 435 would have described the entry it
replaced.

## P5. B2's OWN BANNER-DOOR REFUSAL — THE FOURTH PLACE, IN TWO LIMBS

`build/evidence3/doors/banner-door-evidence3.md` (`40fc7c1d7b8033d5`, `## DELTA ROUND`)
refused on one `PY2` bullet with two limbs. Both are closed **in the entry**, which is the
fourth place and the one the last three rounds kept missing.

**(a) The entry said *"no landed line is edited"* over a landing that replaces six landed
lines.** The door measured `6 6` on `evidence/doors/README.md`, and this landing's own banner
already called that file *"rewritten in place"*. The entry contained `rewritten in place` 0
times, `appended to` 0, `README.md` 0. **Main's own landed formula was read rather than
invented** — B1's entry on `main` says *"both rewritten files are `main`'s own copies with
these hunks applied"* — and the entry now carries the same shape:

> *"Nothing landed before this is reverted; the one rewritten file,
> `evidence/doors/README.md`, is `main`'s own copy with the shared generator's re-derivation
> applied, and no other landed line is edited."*

and, in the bullet above it, the three paperwork paths named **by write mode**: the banner
inserted at the top of `fix_plan.md`'s `## Now` with nothing removed, one entry **appended**
to the log, the doors README **rewritten in place**.

**(b) *"…and no other byte of any report was changed"* is false by the two inserted notes**
(+358 B and +371 B, declared two bullets earlier in the same entry). It now excepts them the
way the banner's own byte-for-byte universal does: *"Apart from that dot and, at line 3 of
each of those two, the landed disclosure note that declares it, no byte of any carried report
was changed."*

## P6. NIT C — THE PLURAL, DERIVED (IT WAS ONE LINE)

`PYH` hardcoded *"other evidence landings' packages"*. It is one line, so it is derived:
`"landing's package" if len(packs) == 1 else "landings' packages"`. The clause lands as
**"7 door reports are staged under 2 other evidence landings' packages … 791,667 bytes"**
today, and will read the singular by itself when one package remains.

## P7. THE VESTIGIAL CLAUSE BEHIND A ZERO

*"…which is the count that found a report two landings had missed"* trailed a `PENDING` that
is now **0** by rule. Both drafts now read *"the walk that once found a report two landings
had missed, and that now finds none"* — the history kept, the tense corrected.

| file | bytes | sha256[:16] |
|---|---|---|
| `build/fill-banner-evidence3.py` | 37,429 | **`2affb534ba203990`** |
| `build/free-tree-window-evidence3.sh` | 52,286 | **`01496646ed69d5c5`** |
| `build/banner-evidence3-draft.md` | 7,997 | **`8c9897cdbf1a6786`** |
| `build/land-msg-evidence3-draft.txt` | 7,014 | **`e4d2bb37c9c7c736`** |

`build/doors-provenance.py` `daae31763eef0e41` and the staged package are unchanged. Founder's
checkout cloned from and never written to, never run against; **B1's files untouched**; **no
render file in `build/` was written or removed by me**; no `__pycache__` left behind; worker
**919**; scratch removed.

---

# SUPERSEDED INDEX — DELTA 10

| stated earlier | superseded by |
|---|---|
| diff **759,142** (DELTA 9) | **759,804** |
| `FLOOR = 435`, entry **441 words** | **533**, entry **539 words** |
| fill `32aaf39310fff581`, window `f5762bbee55b9055`, banner draft `2837c617363635d4`, message draft `26499e655018f441` | **`2affb534ba203990`** / **`01496646ed69d5c5`** / **`8c9897cdbf1a6786`** / **`e4d2bb37c9c7c736`** |
| the banner head *"AND NOTHING LANDED IS EDITED"* | **"AND NO LANDED LINE IS EDITED BY ANY OF THEM"** — P1 |
| `PENDING`'s exclusion `startswith("evidence")` | **`evidence[0-9]+`** — it also excluded the 2026-09-05 migration's own directory — P2 |
| DELTA 9: *"'carried unedited' excepted … in all three"* | **B2 only**; B3 and B4 carry no edited copy to except — P3(a) |
| DELTA 9: *"the fill's splice guard refused it"* | **the window's `PY4` doubled-word check**; the fills have no splice guard — P3(b) |
| the entry's *"no landed line is edited"* over 6 replaced README lines | main's own landed formula: *"the one rewritten file … is `main`'s own copy with … applied"* — P5(a) |
| the entry's *"no other byte of any report was changed"* | excepts the dot and the two line-3 notes — P5(b) |
| `PYH`'s hardcoded *"landings' packages"* | derived from `len(packs)` — P6 |
| *"the count that found a report two landings had missed"*, behind a 0 | *"the walk that once found … and that now finds none"* — P7 |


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

The land message is not the log entry, and no `PY2` literal moved. Re-driven: **539
words**, the same count as before this round, against the same floor of **533**.

## R4. RE-DRIVEN ON `main` AT `3e16142`

**READY — rc 0, dirty 9 = 6 + 3**, log entry **539 words** / floor 533,
**`PENDING 0`**, zero markers measured and unused, **diff 759,804 bytes** (headroom 40,196).

| file | bytes | sha256[:16] |
|---|---|---|
| `build/land-msg-evidence3-draft.txt` | 7,036 | **`a40565743647716e`** |

Nothing else moved: fill `2affb534ba203990`, window `01496646ed69d5c5`, banner draft `8c9897cdbf1a6786`,
`build/doors-provenance.py` `daae31763eef0e41`, package unchanged. Founder's checkout cloned from
and never written to, never run against; B1's files untouched; no render file in `build/` written
or removed by me; no `__pycache__` left; worker **919**; scratch removed.

| stated earlier | superseded by |
|---|---|
| diff **759,804** | **759,804** |
| message draft `26499e655018f441` | **`a40565743647716e`** |
| the message opener's bare *"and nothing edited"* | **"and no landed line edited by any of them"** — R1 |

## R5. A CORRECTION TO THIS REPORT'S OWN DELTA 10 — APPENDED, NOT REWRITTEN

The banner door's **NIT E**: DELTA 10 §P5(a) says the *"rewritten files are `main`'s own copies
with these hunks applied"* formula came from **B1's entry**. Measured over
`git show main:session/HANDOFF_LOG.md`, twelve entries:

- the plural formula is at **entry 11** (2026-09-11T03:35, landing C's), and a singular *"own
  copy with"* at **entry 10**;
- **entry 12** — **B1's**, the one that put `main` at `3e16142` — says *"Nothing landed before
  this is reverted and no landed line is edited"* **over its own identical 6/6
  `evidence/doors/README.md` rewrite**.

So the formula this landing borrowed is real and landed, but it is **not B1's**; and B1's own
entry carries the very clause three doors have now refused in this family. The cure here stands
on entries 10 and 11, not on entry 12, and §P5(a)'s attribution is wrong in that one word.

| stated in DELTA 10 | superseded by |
|---|---|
| §P5(a): *"main's own landed formula … B1's entry on `main` says …"* | the formula is at **entries 10 and 11**; **entry 12 is B1's** and says *"no landed line is edited"* over its own 6/6 README rewrite — R5 |
