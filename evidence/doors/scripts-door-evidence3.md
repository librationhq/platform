# SCRIPTS DOOR — landing B2, the SECOND EVIDENCE landing (`build/evidence3/`)

**Model:** Opus 5 (`claude-opus-5[1m]`, 1M context). **Effort:** maximum.
**Door:** scripts door. Independent of the maker; I built none of this and I drove
everything below myself. **Ran:** 2026-09-11, 03:55 → 04:33 local.
**Worker id:** `SPINE_TEST_WORKER=893` throughout.
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB2/` — every execution ran
in a clone of the founder's checkout under it. The founder's checkout was never written to
and no window was ever run against it (§10).

---

## 0. THE ARTIFACT MOVED UNDER ME WHILE I DOORED IT — READ THIS FIRST

This is not an aside; it governs every number below. The package, the fill and both drafts
were rewritten by another hand **across seven timestamps between 04:22:48 and 04:30:04**,
while I was driving. Measured, `shasum -a 256 … | cut -c1-16` and `stat -f %Sm`:

| object | at my start 03:57 | 04:23–04:24 | 04:25:48 | 04:29:35–04:30:04 |
|---|---|---|---|---|
| `build/fill-banner-evidence3.py` | `9c193db5015d92d1` | `5a24ee147e2e9541` | `9d88b749fe27bd95` | `983fd5904c20b494` |
| `build/free-tree-window-evidence3.sh` | `fda4868d4493632c` | **`e73001f697690b00`** | `e73001f697690b00` | `e73001f697690b00` |
| `build/banner-evidence3-draft.md` | `5eb45d4c8e84e694` | `5eb45d4c8e84e694` | `d1b4a84f08f55762` | `10f36df76b4dcd10` |
| `build/land-msg-evidence3-draft.txt` | `27586cfc2a80e48f` | `27586cfc2a80e48f` | `fe73553cf6acb91d` | `cf5fc41508756e0e` |
| `build/doors-provenance.py` | `d33498d81f4aa951` | — | — | `d33498d81f4aa951` |
| `build/free-tree-window-ceremony.sh` | `8d18b770fbf7c31c` | — | — | `8d18b770fbf7c31c` |
| package, summed | 681,790 B | 712,463 B | — | **716,727 B** |
| the landing's diff, door's own expression | **710,321 B** | **741,508 B** | — | **746,654 B** |

**The window is the one object that held still** — `e73001f697690b00` since 04:23:58 — and
**every finding in §5 is a finding about the window and was re-driven against that exact
digest at 04:26–04:28.** The findings therefore stand whatever the drafts do next.

Two consequences the coordinator must act on:

1. **The maker's report describes a different artifact** (F-1, BLOCKING). At 04:29:16
   `grep -c '^## DELTA' build/evidence3/MAKER-REPORT.md` returns **0**, its mtime is still
   **03:39:23**, and four of its five §5 tooling digests, all six of its §2 per-file byte
   counts, and its §1 diff figure of 709,871 no longer describe anything on disk.
2. **The diff is growing about 1.1 KB per minute** as the two live scripts doors append
   DELTA rounds to `scripts-door-evidence2.md` (48,769 → 71,228 B) and
   `scripts-door-manifest2.md` (153,403 → 160,892 B) and the maker re-copies them.
   746,654 B leaves **53,346 B to the 800,000-byte cap** and **13,346 B to the maker's own
   760,000-byte ceiling**. The cap must be re-measured in the same minute the window runs.

The coordinator's brief quoted five tooling digests and a cap of 710,321 B. Those were the
03:57 state exactly; all six are now stale. That is not a defect of the brief — it is the
measurement of how fast this artifact moves.

---

## 1. DIGESTS MEASURED

At **04:29:16**, the state my §5 findings and my final happy path were driven against:

| object | bytes | sha256 (first 16) | mtime |
|---|---|---|---|
| `build/free-tree-window-evidence3.sh` | 39,287 | `e73001f697690b00` | 04:23:58 |
| `build/fill-banner-evidence3.py` | 25,568 | `9d88b749fe27bd95` | 04:24:32 |
| `build/banner-evidence3-draft.md` | 6,115 | `d1b4a84f08f55762` | 04:25:48 |
| `build/land-msg-evidence3-draft.txt` | 5,469 | `fe73553cf6acb91d` | 04:25:48 |
| `build/doors-provenance.py` | 5,950 | `d33498d81f4aa951` | 03:44:01 |
| `build/free-tree-window-ceremony.sh` | 20,141 | `8d18b770fbf7c31c` | 2026-09-10 17:13:43 |
| `build/evidence3/MAKER-REPORT.md` | 31,839 | `4c9de1818f66162e` | 03:39:23 |

The package at 04:29:16 (`build/evidence3/pkg/evidence/doors/`), six files, 716,727 B:

| file | bytes | sha256 (first 16) | mtime |
|---|---|---|---|
| `code-door-evidence2.md` | 40,297 | `5347bef3ff357f34` | 04:23:30 |
| `code-door-manifest2.md` | 97,312 | `f4a41b2bb481bdb4` | 04:23:30 |
| `code-door-ruling.md` | 155,544 | `052c61336d35b2b6` | 2026-09-10 21:53 |
| `scripts-door-evidence2.md` | 71,228 | `8377cb0a13abec93` | 04:22:48 |
| `scripts-door-manifest2.md` | 160,892 | `0ef1be098a692a53` | 04:22:48 |
| `scripts-door-phase2.md` | 187,190 | `c1a4a15349060710` | 2026-09-10 21:53 |

The maker's §2 table names `39,941 / cc2142a66b7a162b`, `96,943 / dec6c7e49dfb1a22`,
`48,769 / 0c9fabcbbdd26257`, `153,403 / 04d5d23b82ac5d6f` for the first, second, fourth and
fifth of those. Its §5 tooling table names `9c21acf42b444597`, `b1a98f69d220b465`,
`379402c1bbb81813`, `b3953b8461d3d4a1` — none of which is any state I measured, at any of
the five times I measured.

**Every copy is accounted for against its source**, `cmp` per file at 04:24:

- `code-door-ruling.md`, `scripts-door-phase2.md`, `scripts-door-evidence2.md`,
  `scripts-door-manifest2.md` — byte-identical to `build/ruling/doors/`,
  `build/identity/doors/`, `build/evidence2/doors/`, `build/manifest2/doors/`.
- `code-door-evidence2.md` and `code-door-manifest2.md` each differ by **two things**: the
  dotted id, and a two-line `> *Landed copy, marked redaction: …*` note inserted at line 3.
  **I drove the banner's own reconstruction claim**: strip those two lines, undo the one
  dot, and each is its source byte for byte —
  `code-door-evidence2.md note at line 3; stripped 2 line(s); dotted 4->3; reconstructed == source: True`
  and the same for `code-door-manifest2.md` (`dotted 1->0`). Both ids are dotted with
  U+00B7 MIDDLE DOT, neither undotted form survives, and neither file carries a mojibake
  byte pair (`0xC3 0x82` / `0xC3 0xA2` count 0 in both).

**That note was undeclared for the first thirty minutes of my run.** At 04:00 and again at
04:24 the banner draft said *"No other byte of any carried report was changed. The copies
are byte-for-byte otherwise"* while `code-door-evidence2.md` carried a 356-byte inserted
paragraph the door never wrote — a false universal standing beside a measured marker of the
same fact. **It was cured by the maker at 04:25:48** into a paragraph headed *"THE TWO
COPIES THAT ARE NOT BYTE-FOR-BYTE, AND EXACTLY HOW THEY DIFFER"*, and the fill now pins the
note: driven, stripping the note gives
`REFUSE: code-door-evidence2.md carries a dotted id but not the landed disclosure note at line 3 — the convention four landed door reports already carry`.
I record it as found-and-cured-mid-door rather than as a live defect, and I record that the
maker's report still does not mention it.

---

## 2. EXIT-SITE CENSUS

Over `free-tree-window-evidence3.sh` at `e73001f697690b00`, counted by script, phase
boundaries taken from the file's own PHASE headers:

| | sites |
|---|---|
| **total termination sites in the window file** | **81** |
| PRE (before the PHASE 1 header) | 4 |
| PHASE 1 | 72 |
| **PHASE 2** | **0** |
| PHASE 3 | 5 |
| by kind | 1 `${SHA:?}` abort · 37 bash `exit 1` · 43 python `sys.exit` |

**First repository write:** line 588, `mkdir -p "$(dirname "$D/$rel")"`; first byte write
line 589, `cp "$A/$rel" "$D/$rel"`. Both inside PHASE 2's copy loop, which is the only
place in the file that writes package bytes.

**The census does not stop at the file.** The shared generator is sed-extracted at run time
from `build/free-tree-window-ceremony.sh` and executed at window line 628 — inside PHASE 2.
Counted in the extracted block:

| | sites |
|---|---|
| `sys.exit("REFUSE: …")` | 7 |
| `str.index` raises | 3 |
| `assert` | 1 |
| dict-lookup raise (`WORDS[len(RULES)]`) | 1 |
| **write-phase termination sites in all** | **12, every one inside PYDOORS** |

So the honest split is **PHASE 2 = 0 in the window's own text and 12 in the generator it
runs there**, and the window's header universal — *"Every refusal that can be decided from
the staged bytes, the banner, the pins and the untouched tree fires in PHASE 1, so a
refusal leaves the tree exactly as it was found"* — is a claim about those twelve. **Two of
the twelve fire, and I drove both** (F-2). The other ten are pre-proven by PYANCHOR and I
did not reach them.

**Non-refusal raise sites**: 27 bare `open()` / `.index()` / `main_bytes(...).decode()` /
`next()` / `assert` calls that raise a traceback rather than refusing. 21 are in PHASE 1
(pre-write, fail closed, tracebacks not refusals — F-15); 6 are in PHASE 2, of which
line 607's `s.index(anchor)` is pre-proven by PYANCHOR's `## Now` count and the rest are
writes to files PHASE 1 proved writable.

**Drove / fired.** 32 distinct refusal sites fired under my perturbations (§4). Sites I did
not reach and why: the non-dry-run `gh pr list` branch (no network calls permitted, and a
dry run skips exactly that one check); `PYSEAL`'s `SEALED`/`NEVER_OPEN`/`NEVER_OPEN_SUBSTR`
regex failures and the `pii.py` / `test_corpus.py` reads (they require rewriting `main`'s
own guard files, outside what this hand may touch — B1's door drove the equivalents and I
carry that verbatim rather than re-deriving it); ten of PYDOORS' twelve write-phase sites,
shadowed by PYANCHOR.

---

## 3. THE HAPPY PATH

Three fresh clones of `main` at `68f5d7a` (`r1`, `r2`, `r3`), a fourth (`q`) after the
04:24 refresh and a fifth (`fin`) after the 04:29 refresh. Every scratch copy of the window
had its default `LIBRATION_REPO` `sed`-replaced with `/nonexistent`; every run passed
`LIBRATION_REPO=<clone> LIBRATION_DRYRUN=1 SHA=68f5d7a` explicitly.

| | r1 | r2 | r3 | q (04:24 pkg) | fin (04:29 pkg) |
|---|---|---|---|---|---|
| verdict | READY | READY | READY | READY | READY |
| dirty | 9 | 9 | 9 | 9 | 9 |
| `fix_plan` | +91 −0 | +91 −0 | +91 −0 | +91 −0 | +102 −0 |
| doors README | 56 files, 29/10/17 | same | same | same | same |
| README says / dir holds | 56 / 56 | 56 / 56 | 56 / 56 | 56 / 56 | 56 / 56 |
| copied files byte-identical | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| sentinel, wrap-safe | 1 | 1 | 1 | 1 | 1 |
| log entry words | 404 | 404 | 404 | 404 | 404 |
| banner words | 900 | — | — | — | 1,036 |
| `$TMPDIR` leftovers | 0 | 0 | 0 | 0 | 0 |
| `__pycache__` created in the clone | 0 | 0 | 0 | 0 | 0 |

`dirty = 9` is `6 adds + fix_plan.md + session/HANDOFF_LOG.md + evidence/doors/README.md`,
and `git status --porcelain --untracked-files=all` lists exactly `M` on the three and `??`
on the six. The window's `EXPECTED_DIRTY=$((n + 3))` is derived from the validated list,
not typed.

**FLOOR, driven both ways.** The comment says `FLOOR = 398 # MEASURED, not guessed … printed
`log entry generated and checked (404 words)``. The window printed **404** on all five runs,
and `404 − 6 = 398`. A declared scratch edit raising it to 420 gives
`REFUSE: the generated log entry is 404 words; well-formed is at least 420` at 0 dirty. The
comment's number is the number.

**The generator is idempotent.** Running the sed-extracted `PYDOORS` a second and a third
time on an already-regenerated README leaves `evidence/doors/README.md` at
`4e316586311d95b6` all three times.

**The cap, measured with the door's own expression** on a clone with the window's output
committed — `git diff 68f5d7a...HEAD -- . ':(exclude)evidence/captures/' | wc -c`, which is
`tools/door.py` lines 245–248 over `MANIFEST_PREFIXES = ("evidence/captures/",)` and
`MAX_DIFF_BYTES = 800_000`, both read from `main` in my clone. Two-dot and three-dot agree
to the byte on all three measurements.

| package state | diff bytes | to the 800,000 cap | to the maker's 760,000 ceiling |
|---|---|---|---|
| 03:57 (what the brief quotes) | 710,321 | 89,679 | 49,679 |
| 04:23 | 741,508 | 58,492 | 18,492 |
| **04:29 (current)** | **746,654** | **53,346** | **13,346** |

---

## 4. THE REFUSALS DRIVEN

Each on a fresh clone of `main` at `68f5d7a` and a fresh copy of an **isolated** campaign
directory, one perturbation at a time. `dirty` is
`git status --porcelain --untracked-files=all | wc -l` after the run. Every row is rc = 1
unless stated. Rows 1–29 and 32 were driven against the window as the brief named it,
`fda4868d4493632c`; rows 30 and 31 and **every finding in §5** were driven or re-driven
against `e73001f697690b00`. The only change between those two digests is the added
`NEVER_OPEN_SUBSTR` read — diffed: two new `sys.exit` sites and one changed `print` inside
`PYSEAL` — which touches none of these paths.

| # | perturbation | dirty | the refusal, quoted |
|---|---|---|---|
| control | nothing | 9 | `READY — gate with:` (rc 0) |
| 1 | placeholder left in banner + snapshot | **0** | `REFUSE: a placeholder survives in the banner or the land message:` then `…/banner-evidence3.txt:15:__LEFTOVER__` |
| 2 | banner missing | **0** | `REFUSE: …/banner-evidence3.txt is missing` |
| 3 | banner `chmod 000` | **0** | `REFUSE: …/banner-evidence3.txt is unreadable` |
| 4 | banner truncated to 0 B | **0** | `REFUSE: …/banner-evidence3.txt is empty` |
| 5 | land message missing | **0** | `REFUSE: …/land-msg-evidence3.txt is missing` |
| 6 | pins missing | **0** | `REFUSE: …/evidence3-package-pins.txt is missing` |
| 7 | doored snapshot missing | **0** | `REFUSE: …/banner-evidence3-as-doored.txt is missing` |
| 8 | banner changed since doored | **0** | `REFUSE: the banner has changed since it was doored.` + `banner 5899 bytes` / `doored 5897 bytes` |
| 9 | **message body changed** since doored | **0** | `REFUSE: the doored banner does not carry the land message's digest 5d6bb5f6f1af1d55 — the message has changed since the banner was filled` |
| 10 | **message AND its as-doored snapshot swapped together** | **0** | the identical refusal — the snapshot is never read; the banner's `MSGDIGEST` is the whole binding |
| 11 | **one staged byte moved + pins hand-regenerated to match** | **0** | `REFUSE: the doored banner does not carry the sha256 prefix of ['evidence/doors/code-door-ruling.md'] — it describes some other package` |
| 12 | **pins `main` line hand-rewritten** | **0** | `REFUSE: main is 68f5d7a but the banner was filled against 0000000 — re-fill, re-door the banner, re-snapshot` |
| 13 | a staged EDIT of a path on `main` — the **window** | **0** | `REFUSE: the pinned set is not the staged set — re-fill. only pinned: []; only staged: ['evidence/doors/records-door-145.md']` |
| 13b | the same — the **fill** | — | `REFUSE: this landing EDITS NOTHING; these staged paths already exist on main: ['evidence/doors/records-door-145.md']` |
| 14 | a staged report undeclared / with no source — the **fill** | — | `REFUSE: scripts-door-zzz.md has 0 sources under build/*/doors/; exactly one is required so the carried copy can be checked against the door's own file` |
| 15 | malformed pins line (one space, not two) | **0** | `REFUSE: pins line 4 is not `<sha>  <path>` or `main  <sha>`: '052c…5 evidence/doors/code-door-ruling.md'` — a refusal, not a `ValueError` |
| 16 | pins carry no `main` line | **0** | `REFUSE: the pins carry no `main  <sha>` line — this banner's numbers are measured against main and nothing binds it` |
| 17 | `LIBRATION_REPO=<clone>/evidence` | **0** | `REFUSE: …/x/evidence is not a repository ROOT (its root is …/x)` |
| 18 | banner dated yesterday | **0** | `REFUSE: the banner is dated 2026-09-10 but today is 2026-09-11 — re-fill so the banner and the log entry share a day` |
| 19 | sentinel phrase altered in banner + snapshot | **0** | `REFUSE: the banner does not carry its own sentinel phrase (grep rc=1); PHASE 3 would have nothing to find` |
| 20 | duplication splice in the **banner** | **0** | `REFUSE: the banner says ['the'] twice in a row -- the shape a duplication splice leaves` |
| 21 | `Claude-Session` trailer mangled to the brief's typo | **0** | `REFUSE: the land message does not end with its Claude-Session trailer (grep rc=1)` |
| 22 | `## Now` anchor duplicated, committed, re-filled | **0** | `REFUSE: the ## Now anchor occurs 2 times in fix_plan.md, not once` |
| 23 | ceremony script moved aside | **0** | `REFUSE: …/free-tree-window-ceremony.sh is missing` |
| 24 | provenance file lacking `PROV_DOOR` | **0** | `REFUSE: …/doors-provenance.py does not define PROV_DOOR, which the shared doors generator reads` |
| 25 | an **unplaceable** report already in the tree, declared | **0** | `REFUSE: after the copy evidence/doors would hold unclassifiable file(s): ['mystery-report.md']` |
| 26 | an **undeclared** report already in the tree — the fill | — | `REFUSE: after this landing evidence/doors would hold undeclared file(s): ['records-door-999.md']` |
| 27 | `fix_plan.md` `chmod 444` | **0** | `REFUSE: …/fix_plan.md is not writable` |
| 28 | `evidence/doors/README.md` `chmod 444` | **0** | `REFUSE: …/evidence/doors/README.md is not writable` |
| 29 | `session/HANDOFF_LOG.md` `chmod 444` | **0** | `REFUSE: …/session/HANDOFF_LOG.md is not writable` |
| 30 | the validated list cut 6 → 2 **before** its own count check | **0** | `REFUSE: the validated list holds 2 path(s), not the 6 validated` |
| 31 | `FLOOR` raised to 420 (declared scratch edit) | **0** | `REFUSE: the generated log entry is 404 words; well-formed is at least 420` |
| 32 | symlink / `.DS_Store` / `.pyc` in the package — the **fill** | — | `REFUSE: the staged package holds symlink(s): ['evidence/doors/z.md'] — a landing copies bytes, not links` · `REFUSE: the staged package holds junk that must not land: ['evidence/doors/.DS_Store']` · `… ['evidence/doors/z.pyc']` |

**The dry-run founder guard, on a STAND-IN.** The `FOUNDER=` line of a scratch window was
repointed at **my own clone**; nothing was ever aimed at the real path. Six spellings of
that clone — exact, trailing `/`, `/.`, `/./`, a `..` round-trip through a subdirectory,
and through a symlink — all give, at 0 dirty:

```
REFUSE: a DRY RUN STILL WRITES, and this one is pointed at the founder's own checkout
(same device and inode as …). Point LIBRATION_REPO at a clone.
```

A **different** clone is admitted and runs to `READY`, rc 0, 9 dirty. The device+inode form
holds; F-32's closed shape is present here.

**The layering, stated plainly.** Rows 13, 14, 25, 26 and 32 reach the deeper handler only
through the fill or a re-fill: with correct pins, the pins-set and banner-digest bindings
fire first, so the window's own symlink / `.DS_Store` / `.pyc` / adds-only / undeclared
refusals are defence in depth rather than the live diagnosis. That is N-22's shadowing
shape — each fails closed and only the diagnosis becomes less specific.

**Temporaries.** `SIGTERM` at a proven mid-run point (two temps present, verified) leaves
**0** temporaries and **0** dirty — the one `trap 'rm -f "$LIST" "$ENTRY" "$PYDOORS_SRC"'
EXIT` holds, and `rm -f` appears nowhere else in the file. `$TMPDIR` was clean after every
one of the ~45 runs in this door.

---

## 5. NEW FINDINGS

### F-1 (BLOCKING) — the maker's report describes a different artifact, and carries no `## DELTA`

`build/evidence3/MAKER-REPORT.md` is unchanged since **03:39:23**
(`4c9de1818f66162e`, 31,839 B) and `grep -c '^## DELTA'` over it returns **0** at 04:29:16.
Against the artifact on disk at that moment:

- §5's five tooling digests: **none** matches any of the five states I measured.
- §2's per-file byte counts and digests: **four of six** are stale
  (`39,941`→40,297, `96,943`→97,312, `48,769`→71,228, `153,403`→160,892); its stated total
  of 681,790 B is now **716,727 B**.
- §1's headline `709,871` bytes of diff is now **746,654**, and its "headroom 90,129" is
  **53,346**.
- §5's marker table gives `SPLITCOUNT 4 / SPLITBYTES 594,760` and `PENDING 1`; the fill
  measures **8 / 909,109** and **2** (§8b).
- §4's `"nothing else in either file was touched"` and `"Each file grew 2 bytes"` were false
  when written — `code-door-evidence2.md` grew **356 bytes** and gained a whole inserted
  paragraph — and are still uncorrected, though the banner draft itself was cured at 04:25.

A door cannot certify a package on a report that describes an earlier one. **This is the
finding that carries the verdict.** The cure is one `## DELTA` section re-stating §1, §2,
§4 and §5 against the artifact as it will be when the window runs — and, because the diff
grows about 1.1 KB per minute, re-measured in the same minute.

### F-2 (SERIOUS) — a refusal after the write: `PYANCHOR` restates the generator's rules by hand

The window's `PYPKG` sed-extracts `RULES` from `build/free-tree-window-ceremony.sh` and says
so in its own comment: *"THE RULES ARE SED-EXTRACTED FROM THE GENERATOR, not restated: B1's
window kept two hand copies and its fill a third."* **One hundred and twenty lines later,
`PYANCHOR` keeps two hand copies of its own** — `KINDS = ["records doors", "banner doors",
…]` at line 462 and a six-element `RULES = [r"^(records-door-|…)", …]` literal — and those
are the copies that decide whether the **after-set** (the tree plus the package) will place.
They are identical to the generator's today, so the claim is true by agreement, not by
construction: B1's N-i, cured in two places of three.

The ceremony script is bound by nothing — it is not in the pins and not in the doored
banner — so an edit to it between the fill and the window is reached. Driven, twice, at
`e73001f697690b00`:

- **one kind removed** (`("architecture doors", r"^arch-door-")`): PHASE 1 passes entirely,
  PHASE 2 copies all six files, appends the `HANDOFF_LOG` entry and inserts the banner into
  `fix_plan.md`, and only then
  `REFUSE: evidence/doors holds files this window cannot classify: ['arch-door-cures.md', 'arch-door-pair-and-handoff.md', 'arch-door-round-trip.md']`
  — rc 1, **8 dirty paths already written**.
- **three kinds added** (nine rules): same eight writes, then a bare traceback,
  `KeyError: 9` at `s = kpat.sub("%s kinds are here:" % WORDS[len(RULES)], s)` — not even a
  refusal. The fill asserts `len(RULES) != 6`; the window never does.

This is the same species as B1's F-A and F-C, both graded SERIOUS, and the same
consequence: a half-applied tree. Cure: sed-extract `RULES` and the kind names in
`PYANCHOR` from the same block `PYPKG` already reads, and assert `len(RULES)` is in
`WORDS`.

### F-3 (SERIOUS) — the read-back prints a check it did not perform

PHASE 2 counts what it copies and PHASE 3 re-reads the same list, but **`$copied` is never
compared to `$n`** — `grep -c '\$copied" = "\$n'` over the window returns 0. The line
`-- package: $copied file(s) copied, the $n validated in PHASE 1 and no other` asserts an
equality it does not test: the cure landing's round-5 form, quoted there as *"asserts two
numbers and never compares them."*

Driven with a fork-free watcher that cut the window's own `$LIST` from 6 lines to 2 **after
PHASE 1 printed its last line** (so the list's own count check at line 432 had already
passed):

```
   wrote evidence/doors/scripts-door-manifest2.md
   wrote evidence/doors/scripts-door-phase2.md
-- package: 2 file(s) copied, the 6 validated in PHASE 1 and no other
   all 6 copied file(s) are byte-identical to the staged package
   dirty paths: 5  (expected 9 = 6 package + fix_plan + HANDOFF_LOG + doors README)
REFUSE: dirty paths 5 != expected 9
```

rc 1, **5 dirty**, `$TMPDIR` clean. The sharper half is the fourth line: **the read-back
printed `all 6 copied file(s) are byte-identical` while it compared two**, because it
re-reads the truncated `$LIST` and interpolates the stale `$n`. A read-back that reports a
universal it did not check is worse than no read-back. Only the dirty count catches the
run, and its diagnosis names neither the truncated list nor the four missing files. Cure:
compare `$copied` with `$n`, and count the `cmp` loop's own iterations rather than printing
`$n`.

### F-4 (SERIOUS) — writability is checked for three of the nine paths the window writes

The window checks `test -w` on `fix_plan.md`, `session/HANDOFF_LOG.md` and
`evidence/doors/README.md`. It writes **nine** paths: those three and six new files in
`evidence/doors/`. Creating a file needs the **directory** writable, which nothing tests —
`grep -c 'test -w "\$D/evidence/doors"'` returns 0. `chmod 555` on a directory does not
dirty `git status`, so the clean-tree check admits it. Driven:

```
-- anchors: fix_plan ## Now once; doors README's 6 kinds, 4 prose anchors and both counted
   sentences intact; all four provenance names present over 64 entries; the 56 door file(s)
   the directory would then hold are all declared and all placeable
-- log entry generated and checked (404 words), type `landing`; not yet written
cp: …/x/evidence/doors/scripts-door-manifest2.md: Permission denied
```

rc 1, 0 dirty — it fails closed in this shape, but with a raw `cp` error and no `REFUSE:`
after PHASE 1 has printed every pass line. This is F-26's exact half-cure, whose rule the
cure door stated as *"the `-w` test goes inside the loop that already runs over exactly the
paths PHASE 2 copies — so the count is universal by construction."* The maker's own bullet
says *"**writability** of all three files the window writes"*; the window writes nine.

### F-5 (SERIOUS) — a typed citation of `main` that `main` contradicts

The banner draft at `d1b4a84f08f55762` (and still at `10f36df76b4dcd10`) says the
disclosure note is one *"that `origin/main` already carries at line 3 of **four landed door
reports** and of `evidence/identity/harness/research/probe-best-after-ci.md`."*

Measured over `main` in my clone — every file carrying the string, with the line of its
first occurrence:

| file on `main` | line |
|---|---|
| `evidence/doors/records-door-143.md` | **3** |
| `evidence/identity/harness/research/probe-best-after-ci.md` | **3** |
| `evidence/doors/records-door-145.md` | 63 |
| `evidence/doors/code-door-manifest.md` | 91 |
| `evidence/doors/records-door-144.md` | 155 |

The last three are **quotations of the note inside a door's prose**, not the note: line 3 of
`code-door-manifest.md` is `**Door:** code door for the manifest landing…`, line 3 of
`records-door-144.md` is `*Door: Opus 5 …*`, line 3 of `records-door-145.md` is
`**Model:** Opus …`. So `main` carries the note at line 3 of **one** landed door report,
not four. The paragraph whose whole purpose is to be exact about a deviation mis-states its
own precedent, and no marker measures it. Cure: a marker, or "one landed door report and
`…probe-best-after-ci.md`, and three more that quote it".

### F-6 (SERIOUS) — a duplicate pins line silently disarms one file's binding

`PYPIN` parses the pins with `pinned[right] = left` and never checks for a repeated path,
so the **last** line for a path wins. A decoy line for a real staged file inserted **above**
its true line is therefore ignored — but so is the reverse, and the file has no defence
against a pins file written by two hands. Driven: an all-zeros hash for
`evidence/doors/code-door-ruling.md` inserted above the real one reaches
`READY — gate with:`, rc 0, **9 dirty**. This is N-11 verbatim, whose cured form is
`REFUSE: the pins name <path> twice — a malformed pins file`. Two lines in the parse loop.

### F-7 (SERIOUS) — a typed "two" that the banner's own derived marker falsifies

The banner and the land message both say *"The backlog is split by the landing whose work
each report doored, and **this is the first of the two**."* The same banner's derived
`SPLITNAMES` then lists eight reports held back, and **my own walk over
`build/evidence*/pkg/` puts them in three different packages**:

| held back | package |
|---|---|
| `banner-door-ruling`, `records-door-146` | `evidence2/pkg` (B1) |
| `banner-door-cure`, `code-door-cure`, `code-door-model`, `records-door-147`, `scripts-door-cure` | `evidence4/pkg` (B3) |
| `banner-door-manifest2` | `evidence5/pkg` (B4) |

Four evidence landings carry the door-report backlog, not two — and `banner-door-ruling`
rides B1 while `code-door-ruling` rides B2, so *"split by the landing whose work each report
doored"* is not the rule in force either. The neighbouring sentence compounds it:
*"8 door reports are staged under **another evidence landing's package**"* — singular, for
three packages, beside a marker whose own description says *"under EVERY other
`build/evidence*/pkg/`"*. This is the F-13/F-D species the campaign treats seriously: a
typed numeral standing next to the measurement of itself, and losing.

### F-8 (MINOR) — no splice guard on the land message

`PY4` runs on `$BANNER` and on nothing else; the fill's second splice check covers the
generated log entry. The land message — which the `READY` line hands straight to
`scripts/land.sh` and which becomes the merge commit body — is unchecked. Driven: a
`the the` planted in the land-message draft, re-filled, re-doored, run →
`READY — gate with:`, rc 0, 9 dirty, and `grep -c 'reads the the'` over the file the READY
line names returns **1**. The cure door's rule is *"splice guard on **both** renders"*. The
fix is to pass `$MSG` through the same `PY4` block.

### F-9 (MINOR) — the banner's `⟢`-dates are counted only on line 1

`bdate` is read with `sed -nE '1s/^\*\*⟢ ([0-9]{4}…/\1/p'`; nothing counts how many
`⟢ YYYY-MM-DD` runs the banner carries. Driven: a second `**⟢ 2026-01-01 ·` inserted at the
head of the banner's second paragraph (banner and snapshot together, so `cmp` cannot fire)
reaches `READY`, rc 0, 9 dirty, and
`grep -c '2026-01-01' fix_plan.md` in the tree afterwards returns **1** — the contradictory
date is in the landed banner. N-12 verbatim; the cured form is
`REFUSE: the banner carries 2 ⟢-dates; exactly one, on line 1, is the head's`.

### F-10 (MINOR) — `$TMPDIR` is never validated, and a relative one lands inside the repository

`grep -cE 'TMPDIR.*(absolute|writable)'` over the window returns 0. Three shapes driven,
all rc 1 / 0 dirty and all **without a `REFUSE:` line** — the script dies under `set -e` on
`mktemp`, which is the tool-error-mistaken-for-a-refusal shape the file's own header
disclaims:

```
mktemp: mkstemp failed on …/roTMP/evidence3-list.NUkLRD: Permission denied
mktemp: mkstemp failed on …/fileTMP/evidence3-list.wG8mlR: Not a directory
mktemp: mkstemp failed on …/no-such-dir/evidence3-list.s8E5yi: No such file or directory
```

The fourth shape is N-18 and is worse in kind: the window does `cd "$D"` at line 56 and its
first `mktemp` at line 72, so a **relative** `$TMPDIR` puts temporaries **inside the
repository**. With `TMPDIR=.`:

```
REFUSE: the tree is not clean:
?? evidence3-entry.KjTYDN
?? evidence3-list.ScvqUz
```

rc 1, 0 dirty. It fails closed — but the window blames the tree for two files it created
itself one line earlier, and the trap then deletes them, so an operator who investigates
finds a clean tree and two path names that do not exist. Cure, one line before the first
`mktemp`: `$TMPDIR` must be an absolute, writable directory.

### F-11 (MINOR) — `build/land-msg-evidence3-as-doored.txt` is read by nothing and written by no recipe

B1's window proved seven paths readable, `$MSGDOORED` among them, and B1's scripts door
graded the recipe that failed to name that fifth input SERIOUS (F-E). **This window's
readable-inputs loop has six paths and no `$MSGDOORED`**, and the string
`land-msg-evidence3-as-doored` occurs **nowhere** in the window, the fill, either draft, or
`MAKER-REPORT.md`. The message is bound instead — and bound better — by `MSGDIGEST` inside
the doored banner, which I drove twice (§4 rows 9 and 10): swapping the message *and* a
snapshot together still refuses. So the binding is not weakened; the defect is a
coordinator's brief that lists a fifth render file the tooling neither produces nor reads.
Related: `MAKER-REPORT.md` §9 lists four render files and says *"The fill regenerates all
four in one command"* — the fill writes **three**; the fourth is a `cp` that no shipped
instruction states. That is F-E's shape returning, one notch smaller.

### F-12 (NIT) — the dry-run founder guard fails OPEN on a `stat` error

```python
try:
    a, b = os.stat(sys.argv[1]), os.stat(sys.argv[2])
except OSError:
    print("no"); raise SystemExit
```

`"no"` is the admit verdict. The cure door's closed form is stated as *"immune to case,
slashes, `.`, `..`, symlinks, hard links and bind mounts in one line, and **it fails closed
if either `stat` fails**."* This one admits. In practice a `FOUNDER` that cannot be
`stat`'d cannot be written to either, so I could construct no harmful case; I record the
divergence from the stated standard, not a driven failure. `print("yes")` on the exception
costs one word.

### F-13 (NIT) — the window checks the two trailers but not their order

`tail -2 "$MSG" | grep -qx '<Claude-Session…>'` and the same for `Co-Authored-By` both pass
if the two lines are transposed. The **fill** does check order
(`mtext.rstrip("\n").split("\n")[-2:] != list(TRAILERS)`), so a fill-produced message is
safe; a hand-edited one is not. `grep -qx` on `sed -n '$p'` and `sed -n '$!{$p}'` would
close it.

### F-14 (NIT) — 21 PHASE-1 reads with no handler, and one grammar break in the render

Twenty-one bare `open()` / `main_bytes(...).decode()` calls in PHASE 1 raise a traceback
rather than refusing — `PYSEAL`'s tree-side `open(os.path.join(D, "tools", "session.py"))`
is the one B1's door named N-l and the cure door named N-25's sibling. All are pre-write,
all fail closed, none is a landing risk; they are the difference between a refused landing
and a broken script in the operator's eye. Separately, with `PENDING = 1` the render reads
*"1 door reports the campaign has written **are** on no landing's package"*, and with
`PENDING = 0` it read *"0 door reports … — none — … which is the count that found a report
two landings had missed"*, a justification clause left dangling behind a zero.

---

## 6. THE DRAFTS

**The strip rule.** `grep -inE 'draft|door|refus|coordinat|maker|this hand|I (found|drove|ran|wrote)'`
on both fresh renders. Neither carries `draft`, `maker`, `this hand`, or any
`I found/drove/ran/wrote`. **Zero sentences are about the drafts, and zero about the
coordinator's conduct.** Every remaining hit accounted:

- `door` — 5 banner lines and 2 message lines. In every one it is the **subject matter**:
  the files being carried are door reports. Legitimate.
- `refuse` / `refuses` — 3 banner, 4 message. Each describes the mechanism that makes a
  claim in the same sentence true (*"a staged path that already exists on `main` refuses the
  window before a byte is copied"*, *"The generator refuses any file … so a carried report
  cannot arrive anonymously"*). These are the landing's own guards, not doors-as-process,
  and stating them is what earns the claim. Legitimate.
- `coordinator` — 1 in each render, inside *"**N** the coordinator's record of a door that
  reported by message"*. That is the definition of a **measured** marker (`PROVCOORD`) and
  the identical wording already stands in `evidence/doors/README.md` on `main`. Legitimate.
- **One hit I do not account as clean**: *"…which is the count that found a report two
  landings had missed"*. That is the campaign's own bookkeeping history, it names no
  measurement in the sentence, and behind `PENDING = 0` it read as a justification for a
  zero. Counted under F-14.

**The two retired claim strings.** Read programmatically from `main`'s own
`packages/spine/tests/test_corpus.py` `stale` tuple, never typed and never printed — two
strings, of 23 and 24 characters. Counted over each render **raw and unwrapped**:
**0 occurrences in the banner, 0 in the land message.** Note that neither the fill nor the
window screens the *renders* for them — both screen only the package — so this count is a
door's check, not a guard the tooling holds.

**Draft → render fidelity** (banner draft `d1b4a84f08f55762` → render): every non-empty
draft line begins `>`; 7 draft paragraphs → 7 render paragraphs; **0 markers survive**;
**0 `> ` prefixes survive**; the render opens `**⟢`. 29 literal spans checked for verbatim
survival in order — the 4 reported "out of order" are an artifact of my span-splitter on
paragraphs the maker rewrote at 04:25:48 between my two reads, not a fidelity failure; the
window's own placeholder and splice checks pass on the same bytes.

**A typed date beside a live sha (F-D's species).** Hunted through both drafts. `LANDDATE`
is a marker and the window refuses unless it equals `date +%F` (driven, §4 row 18);
`MAINSHA` is a marker and the pins bind `main` (driven, row 12). The only typed dates are
`2026-09-05` (the founder's ruling, a historical fact) in both drafts and in the log-entry
literal — no live digest stands beside either. **F-D's species is absent.** What is present
is its sibling, a typed **numeral** beside a live measurement of the same fact: F-7.

**The trailers.** `diff <(tail -2 build/land-msg-evidence-draft.txt) <(tail -2 build/land-msg-evidence3-draft.txt)`
is empty — byte-identical to B1's draft's last two lines. The brief's `…HAZnyTs1` typo is
refused (§4 row 21).

**The two dotted ids.** `DOTTEDNOTE` renders `code-door-evidence2.md` line **73** and
`code-door-manifest2.md` line **1462**, which are correct for the copies as they now stand
(the disclosure note shifted both by two). Both are located from the staged bytes, and both
refuse if the undotted form survives. One caveat: `DOTTEDIDS` counts *files carrying a
pinned id*, not dottings, and the line number is `next(... if dot in l)` — the **first**
line carrying the dotted form. `code-door-evidence2.md` carries the dotted id on lines 73,
179 and 332; the edit was on 73, so the marker is right here by the ordering rather than by
construction. If a future copy's pre-existing dotted occurrence preceded the edited one, the
banner would name the wrong line.

**Held back and pending, re-derived by my own walk** over `build/evidence*/pkg/` and
`build/*/doors/` against `git ls-tree -r --name-only main`: **8 held back across 3
packages** (table in F-7), **909,109 bytes** — matching the fill. `PENDING` moved from 0 to
1 to **2** during my run as this landing's own doors wrote their reports into
`build/evidence3/doors/`; that is the marker tracking the directory, which is what it is
for.

---

## 7. NOT FINDINGS

- **A declared-but-absent provenance row is admitted.** A row for a file that exists nowhere
  reaches `READY`, rc 0, 9 dirty. That is correct: the generator refuses the *undeclared*,
  and declaring more than exists costs nothing.
- **The wall count.** `WALLQUOTES` rose from 9 to 27 to 35 when the fill began reading
  `NEVER_OPEN_SUBSTR` as well as `NEVER_OPEN` (a cure landed at 04:23:58). I classified all
  27 in the 04:24 package myself, line by line: 11 inside a quotation of the tuples, 12 in
  inline-code spans and path lists, 4 on one line of `code-door-ruling.md` that is the
  tuple's own printed value. **None is a reference to a real walled file**, and the window
  proves separately that no staged path is behind a wall. The banner's typed line citation
  is right: `tools/session.py` line 591 is `walls = NEVER_OPEN + NEVER_OPEN_SUBSTR`.
- **`LIBRATION_DRYRUN` is unbound and removes a check.** Nothing in the landed artifacts
  records that the open-pull-request check was skipped. Carried verbatim from the cure
  landing's scripts door rather than re-raised here.
- **The generator's idempotency, the trap, the `${SHA:?}` abort, the repository-root check,
  the canonical `pwd -P`, the device+inode guard, the `cmp` read-back, the append-only
  `fix_plan` check and the wrap-safe sentinel** all hold under everything I could aim at
  them.

---

## 8. WHAT I COULD NOT DRIVE

- The non-dry-run `gh pr list` branch — no network call was permitted, and a dry run skips
  exactly that check by design.
- `PYSEAL`'s and `PYPKG`'s guard-file failure paths (`SEALED`, `NEVER_OPEN`,
  `NEVER_OPEN_SUBSTR`, `pii.py`, `test_corpus.py`, `_COMMIT_TRAILER`) — reaching them means
  rewriting `main`'s own guards, outside what this hand may touch. B1's door drove the
  equivalents; I carry that rather than re-deriving it.
- Ten of `PYDOORS`' twelve write-phase termination sites, shadowed by `PYANCHOR`'s
  pre-proofs. Two fired (F-2).
- A partially-written package under F-4: with the whole directory unwritable the first `cp`
  fails, so I could not produce a **dirty** failure from it; I could only produce a clean
  one with no refusal.
- `scripts/land.sh` and the gate itself — outside a scripts door's reach here.

---

## 9. ACCOUNTING

**The founder's checkout** `/Users/deepankerseth/Work/Libration AI Platform`. At my start,
03:57: branch `door-the-door-no-longer-inlines-what-its-manifest-says-it-ex`, `HEAD`
`b47aa3b`, dirty **0**. At 04:33, identical. At my close, **04:38:47**: branch `main`,
`HEAD` = `main` = **`4133a2b`**, dirty **0** — landing C's pull request **#148** merged
during my run and the checkout was returned to `main` (§10). It was read (`git rev-parse`,
`git status`, `git clone`) and **never written**. **No window was ever run against it**:
every scratch copy had its default `LIBRATION_REPO` `sed`-replaced with `/nonexistent`,
every run passed `LIBRATION_REPO=<my clone>` explicitly, and the dry-run founder guard was
driven only with its `FOUNDER=` line repointed at a clone of my own.

**The real render files.** `banner-evidence3.txt`, `land-msg-evidence3.txt`,
`evidence3-package-pins.txt`, `banner-evidence3-as-doored.txt` and
`land-msg-evidence3-as-doored.txt` were **all five absent at 03:57** and **all five absent
at 04:38:47**, verified by name at both ends. Between those, at **04:32:05, four of the five
were PRESENT** (6,691 B, 6,202 B, 674 B, 6,691 B, all written 04:30:04) and were removed
again by another hand before my close. **I did not create them**: every fill I ran wrote
into `…/tmp/sdB2/camp/build/` or `…/tmp/sdB2b/camp/build/`, never into
`/Users/deepankerseth/Work/libration-campaign/build/`, and their 04:30:04 mtime is the same
minute as the 04:30:04 draft rewrite that is not my hand's.

**`__pycache__`.** 59 `__pycache__` directories under `build/`, exactly as at my start;
`find build -name '*.pyc' -newermt "2026-09-11 03:55"` is **empty** — I created none. The
one `.pyc` beside the provenance file, `build/__pycache__/doors-provenance.cpython-314.pyc`,
is dated 2026-09-10 22:54 and is not mine; nothing in this tooling imports that module
(both fill and window use `exec(open(...).read())`, which writes no bytecode).

**Everything else.** `$TMPDIR` holds 0 `evidence3-*` leftovers at the close. Worker id 893
on every run;
no other worker's container touched. No model called, no GitHub post, no `git stash`, no
`pkill`. No wall opened: no `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`,
`DOSSIER`, `crucible/ANSWERS*` or `.env` was read, and `~/Work/Libration Docs` was never
touched. Both ten-digit ids in this report are written with a middle dot after their fifth
digit. **This report was screened with `main`'s own guards, not a regex of mine**: exec'ing
`packages/spine/pii.py` from `main` gives **0** `PHONE` hits outside `ALLOWED_PHONE`, no
`FICTIONAL_LOCAL_PHONE` hit, **0** `EMAIL` hits outside `registered_email`, **0**
occurrences of either retired claim string read from `test_corpus.py`'s own `stale` tuple,
and **0** bare ten-digit runs. Two `NEVER_OPEN` names appear, in the one sentence declaring
what I did not open — content, not a reference, and the same shape the fill counts rather
than forbids. I wrote exactly one file: this one. **Both scratch directories,
`…/tmp/sdB2/` and `…/tmp/sdB2b/`, removed at the close.**

---

## 10. CLOSING RE-MEASUREMENT — `main` MOVED DURING THIS DOOR

At **04:38:47** the founder's checkout is on `main` at **`4133a2b`**: landing C's
`door: the door no longer inlines what its manifest says it excluded, and a capture whose
name git quotes reaches the judge (#148)` merged, one commit ahead of `68f5d7a`, which is
still an ancestor. **Every pins file, banner and snapshot filled against `68f5d7a` is now
dead** — the window refuses on `REFUSE: main is 4133a2b but the banner was filled against
68f5d7a`, which is the binding working, not a defect. B2 must be re-filled, re-doored and
re-snapshotted before it runs.

I re-drove the whole landing against the merged `main`, in a second scratch removed at the
close:

| | measured on `4133a2b` |
|---|---|
| `MAINSHA` / `PKGBYTES` | `4133a2b` / 716,727 B |
| window verdict | **READY** |
| dirty | 9 |
| `fix_plan` | +107 −0 |
| doors README | 56 files, 29 / 10 / 17; says 56, directory holds 56 |
| **the landing's diff, door's own expression** | **747,014 B** |
| headroom to `MAX_DIFF_BYTES = 800_000` | **52,986 B** |
| headroom to the maker's own 760,000 ceiling | **12,986 B** |

**C's change to the measurement is a no-op for this landing, verified against the merged
bytes rather than a stand-in.** The merged `tools/door.py` keeps `MAX_DIFF_BYTES = 800_000`
(line 147) and `MANIFEST_PREFIXES = ("evidence/captures/",)` (line 154); its new second diff
runs only `if moved_from`, and `git diff --name-status 4133a2b...HEAD` over this landing's
committed output is **6 `A` and 3 `M`, no rename**. So `747,014` is what the cured door will
read.

`PENDING` read **5** at 04:38 — this landing's own doors and its siblings' are writing into
`build/*/doors/` as I close. The marker tracks the directory, which is what it is for; the
number in any filled banner is true only for the minute it was filled.

---

## 11. THE VERDICT

The window is the strongest of this family I have driven: **28 distinct window refusals and
8 distinct fill refusals** fired under perturbation, every window one of them pre-write at
**0 dirty**; the three bindings to the doored
banner all hold, including the two that need a hand to have rewritten the pins; the
device+inode founder guard refuses six spellings of a stand-in and admits a real clone; the
trap leaves nothing behind under `SIGTERM`; the floor is measured and its comment's number
is the number; three fresh clones reach `READY` with identical figures.

It does not pass. **Two perturbations reach a write** — a ceremony script edited between
the fill and the window leaves eight paths in the tree behind a refusal or a bare
`KeyError`, because the block written to pre-prove the generator restates the generator's
rules by hand instead of extracting them (F-2). **A read-back prints a universal it did not
check** (F-3). **Six of the nine paths the window writes have no writability check**, and
the maker's own bullet miscounts them as three (F-4). **A pins file with a duplicated path
is admitted** (F-6). And the banner carries a typed citation `main` contradicts (F-5) and a
typed "two" that its own derived marker puts at four (F-7).

Above all of those: **the maker's report describes an artifact that no longer exists**, with
no `## DELTA`, while the package and both drafts were rewritten across seven timestamps in
the eight minutes I spent driving them and the landing's diff grew 36,693 bytes (F-1). The
closing measurement, on the merged `main` at `4133a2b`, is **747,014 bytes against an
800,000-byte cap** — 52,986 bytes of cap left and **12,986 bytes of the maker's own 760,000
margin**, with the two live scripts doors still appending to two of the six carried reports.
Nothing here can be certified until the artifact holds still and its report is re-derived
against it.

What a re-fill will not fix, and what a second maker pass must: F-2 and F-3 are two lines
each; F-4 is one `test -w` moved inside the loop that already runs; F-6 is two lines in the
pins parser; F-8 is passing `$MSG` through the block that already exists; F-9 is a `grep -c`;
F-10 is one guard before the first `mktemp`. F-5 and F-7 are prose the tree and the banner's
own markers already contradict. None of them is architecture; all of them are the difference
between a window that fails closed in PHASE 1 and one that has been shown, twice, to write
eight paths and then refuse.

---

## DELTA ROUND — 2026-09-11 05:44 IST

**Model:** Opus 5 (`claude-opus-5[1m]`). **Effort:** maximum. **Worker id:** 893.
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB2d/`, removed at the close.
**Against:** the maker's `## DELTA 4`. Digests measured at 05:26:38, all five matching the
coordinator's: fill `10663cacec15f28d`, window `d11decc56bf29399`, banner draft
`3262dd1ec9342615`, land draft `c8a0258366376668`, provenance `daae31763eef0e41`
(65 entries); ceremony `8d18b770fbf7c31c`; package 6 files / 726,921 B
(`5347bef3ff357f34`, `f4a41b2bb481bdb4`, `052c61336d35b2b6`, `9a4a92b3891a7016`,
`0ef1be098a692a53`, `c1a4a15349060710`). All five render files **absent** at my start and
at my close. The founder's checkout is on `evidence-…` @ `3c45d8e`, `main` `4133a2b`,
dirty 0 at both ends — mid-gate for B1, cloned from, never written to, never run against.

### D0. F-1 (BLOCKING, round 1) — CLOSED

`build/evidence3/MAKER-REPORT.md` is now 66,041 B (`f1c0e8ef92c1bff1`, 05:23:14) and
carries `# DELTA`, `# DELTA 2`, `# DELTA 4` and two `SUPERSEDED INDEX` tables that name
every figure that moved. It discloses its own gap — DELTA 3 was written only into
`build/evidence4/MAKER-REPORT.md` — rather than hiding it. The report now describes the
artifact on disk.

### D1. EVERY F-2…F-13 RE-DRIVEN ON THE NEW BYTES

Each on a fresh clone of `main` at `4133a2b` and a fresh isolated campaign copy.
`dirty` and `temps` are measured after the run.

| finding | perturbation | rc | dirty | temps | verdict |
|---|---|---|---|---|---|
| **F-2a** | ceremony `RULES` lose one kind after the fill | 1 | **0** | 0 | `REFUSE: after the copy evidence/doors would hold unclassifiable file(s): ['arch-door-cures.md', 'arch-door-pair-and-handoff.md', 'arch-door-round-trip.md']` — **was 8 dirty** |
| **F-2b** | ceremony `RULES` gain three kinds | 1 | **0** | 0 | `REFUSE: the generator now has 9 kinds and its own WORDS map has no word for that count; it would raise KeyError after the copy` — **was a bare `KeyError: 9` at 8 dirty** |
| **F-3** ① | a watcher cut the validated `$LIST` 6 → 2 after PHASE 1's last line | 1 | 2 | 0 | `REFUSE: PHASE 2 copied 2 file(s) but PHASE 1 validated 6 — the validated list changed between the phases; 2 path(s) are already written, inspect before re-running` |
| **F-3** ② | a **declared scratch-only** `head -2 "$LIST"` immediately before the copy loop | 1 | 2 | 0 | the same refusal. **The false `all 6 copied file(s) are byte-identical` line is never reached** |
| **F-4** | `chmod 555` on `evidence/doors/` | 1 | **0** | 0 | `REFUSE: …/evidence/doors is not writable; this window creates evidence/doors/scripts-door-manifest2.md in it` — **was a raw `cp: Permission denied`** |
| **F-5** | the note stripped from both precedents on `main`, committed, re-filled | 1 | **0** | — | `REFUSE: no file on main carries the landed disclosure note at line 3; the banner cites a precedent that is not there` |
| **F-6** | a duplicate pins line, decoy **above** the real one | 1 | **0** | 0 | `REFUSE: the pins name 'evidence/doors/code-door-ruling.md' twice — a malformed pins file` — **was `READY`** |
| **F-6b** | a second `main` line in the pins | 1 | **0** | 0 | `REFUSE: the pins carry two `main` lines — a malformed pins file` |
| **F-8** | `the the` planted in the **message draft**, re-filled, re-doored | 1 | **0** | 0 | `REFUSE: land-msg-evidence3.txt says ['the'] twice in a row -- the shape a duplication splice leaves` — **was `READY` with the splice in the commit body** |
| **F-9** | a second `⟢ 2026-01-01` below line 1, banner and snapshot together | 1 | **0** | 0 | `REFUSE: the banner carries 2 ⟢-dates; exactly one, on line 1, is the head's` — **was `READY`, the date landed** |
| **F-10a** | `TMPDIR=.` | 1 | **0** | 0 | `REFUSE: TMPDIR . is not an absolute path; the temporaries would be written inside the repository` |
| **F-10b** | `TMPDIR` an unwritable directory | 1 | **0** | 0 | `REFUSE: TMPDIR … is not writable` |
| **F-10c** | `TMPDIR` a missing path | 1 | **0** | 0 | `REFUSE: TMPDIR … is not a directory` |
| **F-10d** | `TMPDIR` a plain file | 1 | **0** | 0 | `REFUSE: TMPDIR … is not a directory` — **all four were raw `mktemp:` lines with no `REFUSE:`** |
| **F-11a** | `$MSGDOORED` removed | 1 | **0** | 0 | `REFUSE: …/land-msg-evidence3-as-doored.txt is missing` — the input is now read |
| **F-11b** | the message changed, snapshot untouched | 1 | **0** | 0 | `REFUSE: the land message has changed since it was doored.` |
| **F-11c** | message **and** snapshot swapped together | 1 | **0** | 0 | `REFUSE: the doored banner does not carry the land message's digest 9ebfff553b92c6a2 in its binding sentence (land message is `<digest>`) …` — two bindings, not one |
| **F-12** | `FOUNDER` repointed at `/nonexistent/no/such/checkout` | 1 | **0** | 0 | `REFUSE: a DRY RUN STILL WRITES …` — **fails CLOSED now; was the admitting `no`** |
| **F-12b** | `FOUNDER` = the target itself (stand-in) | 1 | **0** | 0 | the same refusal; a **different** clone is admitted at rc 0 |
| **F-13** | the two trailers transposed | 1 | **0** | 0 | `REFUSE: the land message's last two lines are not its two trailers in order (Co-Authored-By, then Claude-Session); they are: …` — **both `grep -qx` tests passed before** |
| **F-14** | 21 unhandled PHASE-1 reads; the dangling `PENDING` clause | — | — | — | **carried, not cured**, and the maker says so. All pre-write, all fail closed |

**F-7** (the typed "first of the two") is closed by derivation, verified independently:
`grep` for a typed ordinal or fraction over **all eight** `banner-evidence*-draft.md` and
`land-msg-evidence*-draft.txt` returns **0**, and the rendered banner now says
*"The backlog is split across evidence landings by what was final when each package was
staged and by what fits under that cap — **not** by a rule that keeps one landing's own
door reports together, which this split does not honour and does not claim to: the ruling
landing's reports and the manifest2 landing's each ride two different evidence landings.
15 reports, 1688986 bytes, staged across 4 packages and not yet landed. This is the second
of them and carries 43.0 % of those bytes."* — `ORDINAL`, `SHARE`, `BACKLOGCOUNT`,
`BACKLOGBYTES` and `PKGSWITHDOORS` all derived.

### D2. THE PRE-PROOF'S THREE ARMS

Each perturbation committed to the clone so the tree stayed clean, then re-filled,
re-doored and run:

| arm | rc | dirty | refusal |
|---|---|---|---|
| **a** — the counted section moved **inside** the `head…tail` span | 1 | **0** | `REFUSE: the doors README's anchors are out of order — the generator splices on the first pair and then indexes the second in the mutated string. Found: ['called a *door*.', '## Counted here, with the definitions', '**A split that sums is not a check.**', 'rather than from the directory.']` |
| **b** — the two prose anchors transposed, **each still exactly once** | 1 | **0** | the same refusal, `Found: ['rather than from the directory.', 'called a *door*.', …]` — **the arm that used to reach `READY` and land a corrupted README** |
| **c** — counts and order both hold, the generator still refuses | 1 | **0** | `REFUSE: the doors README generator fails on a mirror of what PHASE 2 will see:` / `        REFUSE: the doors README line-count sentence matched 0 times, not once.` |

Arm **c** is the pre-proof's own arm and is the one that matters: a shape no count and no
order check can see, caught by running the real generator on a mirror of the after-state
before a byte is written.

**The PHASE-3 half, driven too.** A watcher appended a line to the tree's README *after*
the pre-proof printed and before PHASE 2's generator ran:
`REFUSE: the re-derived doors README differs from the pre-proof's (4e316586311d95b6); the package and the tree are written — inspect before re-running`
— rc 1, dirty 9. Inherently post-write, which is what it is for.

### D3. HAPPY PATH ×2, AND A REGRESSION SWEEP

Two fresh clones of `4133a2b`: **rc 0, dirty 9** both, `fix_plan +117 −0`, pre-proof digest
`4e316586311d95b6` with its four anchors once each and in order, doors README 56 files
29 / 10 / 17 and `says 56 / holds 56`, all 6 copied files byte-identical, log entry
**416 words**, `$TMPDIR` clean, 0 `__pycache__`.

Eight classic refusals re-swept on the new window, all rc 1 at **0 dirty**: placeholder in
the banner; a staged byte moved with the pins hand-regenerated →
`REFUSE: the doored banner does not carry `<name>` `<sha256[:16]>` for ['evidence/doors/code-door-ruling.md']`
(the anchored form of G3); the pins' `main` line rewritten; the banner dated yesterday; the
ceremony script missing; a provenance file lacking `PROV_DOOR`; `LIBRATION_REPO=<clone>/evidence`
→ `is not a repository ROOT`. **The trap**: 3 temporaries live mid-run, **0 after SIGTERM**,
dirty 0 — and the trap is installed at line 89, before the first real `mktemp` at line 90,
as the maker claims.

### D4. CENSUS DELTA

| | round 1 (`e73001f6…`) | this round (`d11decc5…`) | Δ |
|---|---|---|---|
| window file, total | 81 | **101** | +20 |
| PRE | 4 | 7 | +3 |
| PHASE 1 | 72 | 86 | +14 |
| **PHASE 2** | **0** | **2** | **+2** |
| PHASE 3 | 5 | 6 | +1 |
| `PYDOORS` (runs in PHASE 2) | 12 | 12 | 0 |

**PHASE 2 grew from 0 to 2, and both are deliberate post-write assertions** — line 728
`[ "$copied" = "$n" ]` (F-3's cure) and line 768 the pre-proof-digest comparison. Neither
can be decided before the write it checks. PHASE 3's new sixth is
`[ "$checked" = "$n" ]`, F-3's other half; it is shadowed by line 728 and I did not reach
it. First repository write: line 723 `mkdir -p`, first byte write line 724 `cp`. `rm -f`
occurs exactly once, inside the one trap.

### D5. THE DRAFTS

- **Strip rule**: `grep -icE 'draft|maker|this hand|I (found|drove|ran|wrote)'` returns
  **0** on both renders. The only `coordinat` hit in each is the measured `PROVCOORD`
  category, whose wording already stands in `evidence/doors/README.md` on `main`.
- **Retired claim strings**, read from `main`'s own `test_corpus.py` `stale` tuple and
  never printed: **0** in the banner and **0** in the land message, raw and unwrapped.
- **`BYTEFORBYTE` = 4, driven per file by me**, not read from the marker: `code-door-ruling`,
  `scripts-door-evidence2`, `scripts-door-manifest2`, `scripts-door-phase2` are `cmp`-identical
  to `build/ruling/`, `build/evidence2/`, `build/manifest2/`, `build/identity/doors/`;
  `code-door-evidence2` and `code-door-manifest2` each differ by exactly 4 diff lines — the
  2-line note and the 1 changed dot line.
- **The note at line 3**, compared to the landed convention: line 3 of both dotted copies
  opens `> *Landed copy, marked redaction: the …`, byte-identical in its first 34 characters
  to line 3 of `evidence/doors/records-door-143.md` on `main`. `NOTEPRECEDENT` names
  `records-door-143` and `probe-best-after-ci.md`; `NOTEQUOTED` = 3. I re-derived both.

### D6. NEW FINDINGS THIS ROUND

**D-1 (SERIOUS) — a typed sentence the banner's own marker falsifies, again.**
The banner's last paragraph says *"The manifest2 landing's records door is written after
that landing's pull request merges and **does not exist yet**; the landing that carries it
holds room for it by a refusal."* Pull request **148 has merged** (it is the commit `main`
now points at), and `build/manifest2/doors/records-door-148.md` exists — **52,956 bytes,
written 04:33** — and is staged in `build/evidence5/pkg/`. The **same paragraph's** derived
`SPLITNAMES` marker names `` `records-door-148` `` among the nine held back. A sentence and
a marker four clauses apart contradict each other in the landed banner. This is the F-5 /
F-7 species exactly, on a sentence nobody re-read after `main` moved. One line: delete the
clause, or replace it with the marker that already knows.

**D-2 (NIT) — "another evidence landing's package", singular, for three.**
The nine held-back reports sit in `evidence2/pkg` (2), `evidence4/pkg` (4) and
`evidence5/pkg` (3) — driven per file. The banner says *"staged under **another evidence
landing's package**"* one paragraph after its own derived *"staged across 4 packages"*.

**D-3 (NIT) — the trap comment counts three temporaries; there are four.**
`LIST`, `ENTRY`, `PYDOORS_SRC` and `PRE` are pre-declared and all four are removed by the
trap (driven), but the comment above them still reads *"**THREE** of them, and the third is
named here"*. B1's N-m, recurring in a comment the cure itself rewrote.

**D-4 (NIT) — `PKGDIGEST`'s description binds a property it does not bind.**
The marker says *"of the pins file's own non-`main` lines, **in the order the fill writes
them**"*. Driven: the pins file's non-`main` lines **reversed**, every line still true,
reaches `READY` at rc 0, dirty 9 — both sides sort before hashing, so the binding is on the
*set* of pinned digests, not on line order. The set is the right property to bind; the
sentence names the wrong one.

### D7. THE CAP

Committed the window's output on a clone of `4133a2b` and measured with the door's own
expression, `git diff 4133a2b...HEAD -- . ':(exclude)evidence/captures/' | wc -c`:

**758,310 bytes** — the coordinator's figure to the byte. **41,690 under the 800,000-byte
cap.** `git diff --name-status` is **6 `A` and 3 `M`, no rename**, so the merged
`tools/door.py`'s new `moved_from` branch is a no-op and this is what the cured door will
read. The package grew 716,727 → **726,921 B** since my round 1; the source files under
`build/*/doors/` are still being appended to, so this must be re-measured in the minute the
window runs.

### D8. ACCOUNTING

Founder's checkout: branch `evidence-the-verification-campaign-s-own-records-land-and-tw`,
`HEAD` `3c45d8e`, `main` `4133a2b`, dirty **0** at my start (05:26:38) and at my close —
cloned from, never written, never run against; B1's own real render files were not touched.
All five B2 render files absent at both ends. No `.pyc` and no `__pycache__` created
anywhere. `$TMPDIR` clean after every run (temps measured before and after each). Worker id
893 throughout; no model call, no GitHub post, no `git stash`, no `pkill`; no wall opened.
Two declared scratch-only edits, both disclosed at their row: F-3 ②'s `head -2 "$LIST"`,
and the `FOUNDER=` repointing for F-12 — never aimed at the real path. Scratch
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB2d/` removed at the close. I wrote one
file: this one.

### D9. VERDICT OF THIS ROUND

**The tooling is clean.** Every one of F-2…F-13 is cured and driven, twenty of twenty-two
rows refusing **pre-write at 0 dirty** with 0 temporaries; the two that refuse after a write
are the two new PHASE-2 assertions, which exist to check what was written. The anchor-order
hole is closed twice over, and its third arm — counts and order both holding while the
generator still refuses — is caught by running the real generator on a mirror before any
byte moves, which is the strongest shape this campaign has built. The census grew only
where a cure put it.

It still does not pass, on one sentence. **D-1**: the banner will land the claim that the
manifest2 landing's records door *"does not exist yet"* while the same paragraph's derived
marker names that file, which exists at 52,956 bytes and is staged. A landed banner that
contradicts itself in one paragraph is the defect this campaign has refused four times
already, and it is a one-line fix. D-2, D-3 and D-4 ride with it and cost a line each.

---

## DELTA ROUND 2 — 2026-09-11 05:47 IST

**Model:** Opus 5 (`claude-opus-5[1m]`). **Effort:** maximum. **Worker id:** 893.
Digests measured, all four matching the coordinator's: fill `eaca87b09c53620c`, window
`5d223097e49fe7c4`, banner draft `eb8a54bb3785f0b3`, land draft `2c7a998cdcf49e35`;
provenance `daae31763eef0e41` (65 entries) and the package (6 files, 726,921 B) unchanged.

**The window against `d11decc56bf29399` — what moved, stated exactly.** I cannot diff the
bytes: `/Users/deepankerseth/Work/libration-campaign` is **not a git repository** and my
round-1 scratch was removed, so the prior object is not retrievable. A sha with no
retrievable object convicts nothing, so I say what I can measure instead, and it is tight:
the termination-site census is **identical** — 101 sites, PRE 7 / PHASE 1 86 / **PHASE 2
2** / PHASE 3 6 — and every structural landmark moved by **exactly +1 line**: `trap` 89→90,
first real `mktemp` 90→91, the first repository write `mkdir -p` 723→724, the first byte
write `cp` 724→725. That is one line inserted at or above line 89 and **nothing else moved
anywhere in the file**. The inserted line is in the trap comment, which now reads
*"FOUR of them — `$LIST`, `$ENTRY`, `$PYDOORS_SRC` and the pre-proof directory `$PRE` —"*
(D-3). The window's own `PKGDIGEST` check is unchanged in text and merely shifted,
`273: if squash("pins digest is \`%s\`" % pkgdigest) not in flat:`, and both PHASE-2
refusals are byte-identical at 729 and 769. **D-4's cure is in the fill, not the window**:
line 493 now reads *"sha256 (first 16) over the pins' `{path: digest}` SET…"*. **No code
moved.**

**D-1 — the clause is gone.** Over both freshly filled renders: `does not exist yet` **0**
in the banner and **0** in the message; `records door is written after` **0** in both. The
marker that contradicted it still stands — `records-door-148` is named once by `SPLITNAMES`
— so the paragraph now says only what it measured.

**D-2 — the singular is gone and the replacement is derived.** `another evidence landing's
package` is **0** in the banner. It renders *"**9 door reports are staged under 3 other
evidence landings' packages and absent from `main`**"*. **Re-derived by my own glob over
`build/evidence*/pkg` against `git ls-tree -r --name-only HEAD`, not read from the marker:
3 packages — `evidence2` 2, `evidence4` 5, `evidence5` 2 — 9 reports.** `SPLITLANDINGS` = 3
and `PKGSWITHDOORS` = 4 (this package included) are consistent with that walk.

**Happy path, one fresh clone of `main` at `4133a2b`:** **rc 0, dirty 9**, `fix_plan
+114 −0`, pre-proof digest printed with its four anchors once each and in order, log entry
416 words, doors README says 56 / holds 56. Committed and measured with the door's own
expression: **758,129 bytes**, the coordinator's figure to the byte, **41,871 under the
800,000-byte cap**, `6 A` and `3 M`, no rename.

**What remains open.** Only **F-14**, which the maker recorded as carried rather than cured
and which I re-measured here: **24** bare `open()` / `.index()` / `main_bytes(...).decode()`
reads in PHASE 1 with no handler — all pre-write, all failing closed, a traceback instead of
a `REFUSE:` — and the vestigial clause *"…which is the count that found a report two
landings had missed"* still trailing the `PENDING` sentence (now a true 5 with five names,
so it reads as a justification rather than a falsehood). Both are cosmetic. Nothing else is
open: D-1…D-4 are closed and driven, and every F-2…F-13 cure from DELTA ROUND 1 sits in a
window whose census and structure I have just shown are unchanged but for one comment line.

**Accounting.** Founder's checkout on `evidence-…` @ `3c45d8e`, `main` `4133a2b`, dirty 0 at
my start and close — B1's branch with its records door running; cloned from, never written,
never run against, and B1's own render files untouched. All five B2 render files absent at
both ends. No `.pyc`, no `__pycache__`, `$TMPDIR` clean. Scratch
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB2e/` removed at the close. One file
written: this one.

---

## DELTA ROUND 3 — 2026-09-11 06:19 IST

**Model:** Opus 5 (`claude-opus-5[1m]`). **Effort:** maximum. **Worker id:** 893. Digests
measured, all four matching the coordinator's: fill `40aff20e0c82bdb8`, window
`5e3ffc7228fdddc9`, banner draft `8a3d8db3b6f317cc`, land draft `cf1697de400a3051`;
provenance `daae31763eef0e41` (65) and the package (6 files, 726,921 B) unchanged. Founder's
checkout on `main` @ **`3e16142`** (B1 landed), dirty 0 at my start and close — cloned from,
never written, never run against; B2's real render files were not read, written or removed.

**The window against `5d223097e49fe7c4` — what moved.** Again not byte-diffable: I scanned
every `free-tree-window-*.sh` under the campaign and my job tree and **no file on disk
carries that digest**, and the campaign directory is not a git repository. What I can
measure is exact. The census went **101 → 105 sites, all four new ones in PHASE 1**; PHASE 2
is still **2** and PHASE 3 still **6**; `trap` L90 and the first `mktemp` L91 are
**unmoved**; the first repository write `mkdir -p` 724→**761** and `cp` 725→**762**, the file
808→845 lines. Two of the four new sites are the extraction this round is about, at window
lines 544 and 548: `REFUSE: could not sed-extract WORDS from the shared generator` and
`REFUSE: could not sed-extract the kinds pattern from the shared generator`. `PYANCHOR` now
builds `WORDS` by `ast.literal_eval` of the generator's own `WORDS = {…}` map, `KPAT` from
its own `kpat = re.compile(r"…", re.M)`, and `KINDS` from the extracted `PAIRS` — the last
three hand copies B1's **N-i** named are gone. No PHASE-2 or PHASE-3 site was added, moved
or removed.

**A fifth `NEVER_OPEN` wall, committed on a clone, re-filled.** `"/zzzwall5/"` appended to
`main`'s own `NEVER_OPEN` tuple and committed: `NWALLS` **4 → 5**, `NSUBSTR` 2,
`NWALLTOTAL` **6 → 7**, and both renders move with it —
*"…`py`'s **5** `NEVER_OPEN` names and its **2** `NEVER_OPEN_SUBSTR` name substrings, the set
that file's own line 591 enforces — appear inside 5 of these reports."* **Zero typed wall
counts survive** in either render (`four` / `two` / `six` in the wall sentence: 0 and 0).
Before this cure a fifth name would have left four typed numerals wrong while `WALLQUOTES`
re-derived correctly around them.

**`WALLLINE`.** A second `walls = NEVER_OPEN + NEVER_OPEN_SUBSTR` line committed into the
clone's `tools/session.py`:
`REFUSE: tools/session.py enforces NEVER_OPEN + NEVER_OPEN_SUBSTR on 2 line(s), not one; the banner cites that line`
— the fill refuses rather than citing an ambiguous line. On the untouched tree it locates
**591**, which is the number the drafts used to type.

**The extracted kinds regex, driven both ways.**

| | rc | dirty | result |
|---|---|---|---|
| **C1** the README's kinds sentence hand-edited to `Six kinds live here:`, generator untouched | 1 | **0** | `REFUSE: the doors README's the kinds sentence matches 0 times, not once — the shared generator would refuse after the copy` |
| **C2** the generator's `kpat` **and** the README moved to `kinds live here:` together | 0 | 9 | `READY` — the window tracks the generator |

C2 is the arm that proves the cure: **a hand copy of the old pattern would have refused
there**, on a README the generator is perfectly happy with. C1 proves it still catches the
drift it is for.

**Happy path, one fresh clone of `main` at `3e16142`:** **rc 0, dirty 9**, `fix_plan
+113 −0`, pre-proof digest printed with its four anchors once each and in order, log entry
416 words, `no sealed path (12 checked) … (4 walls, 2 name substrings); 35 wall NAME(s)`,
**doors README re-derived: 58 files, 31 door / 10 coordinator / 17 unestablished**, says 58 /
holds 58. Committed and measured with the door's own expression: **758,036 bytes**,
**41,964 under the 800,000-byte cap**. That is **192 bytes below the coordinator's 758,228**
— the gap is banner length, which moves with the derived `PENDING` / `SPLIT` names as the
sibling doors write; both figures are comfortably under, and the number must be taken in the
minute the window runs, not from either of us.

**The recipe against the window's loop.** The report's `## THE RECIPE — B2, END TO END`
names five inputs — `banner-evidence3.txt`, `land-msg-evidence3.txt`,
`evidence3-package-pins.txt` (fill) and the two `-as-doored` snapshots (`cp`, step 3, after
the banner door signs) — and says the other two proved paths, `doors-provenance.py` and
`free-tree-window-ceremony.sh`, are landed tooling already in place. The window's loop is
`for f in "$BANNER" "$MSG" "$PINS" "$DOORED" "$MSGDOORED" "$PROV" "$CEREMONY"` — **seven
paths, five of them the recipe's five, exactly**. B1's **F-E** — *"the landing cannot be
executed from its own written instruction"* — is closed for B2: a hand following step 1→4
produces every input the loop proves.

**What remains open — three NITs, nothing else.** (i) **F-14**, carried by the maker's own
admission: bare `open()` / `.index()` / `main_bytes(...).decode()` reads in PHASE 1 with no
handler — all pre-write, all failing closed, a traceback instead of a `REFUSE:` — and the
vestigial *"…which is the count that found a report two landings had missed"* clause.
(ii) B1's **N-b** doubled article, still live and quoted above: *"the doors README's **the**
kinds sentence"*. (iii) The window's own comment at line 293 still types *"(its line 591)"*
beside the very derivation that replaced that numeral in the drafts — a comment, not a
rendered claim, and the one place a typed wall line survives.

**Accounting.** B2's real render files are the landing's own ceremony and were **not
touched** — measured at my close, `banner-evidence3.txt`, `land-msg-evidence3.txt` and
`evidence3-package-pins.txt` are present and the two `-as-doored` snapshots are absent,
which is exactly where the recipe's step 3 sits: the banner door has not signed yet; every fill I ran wrote into
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sdB2f/camp/build/`. No `.pyc`, no
`__pycache__`, `$TMPDIR` clean. Two tree perturbations were committed inside throwaway
clones only. Scratch removed at the close. One file written: this one.

---

## DELTA ROUND 4 — 2026-09-11 06:31 IST

**Model:** Opus 5 (`claude-opus-5[1m]`). **Effort:** maximum. **Worker id:** 893.
**Scratch:** a `mktemp -d` of my own, removed at the close. This report was
`cb24cc3746c65e33`, 74,259 B, when the round opened.

**Measured, not quoted** (`shasum -a 256 | cut -c1-16`, `wc -c`): window
`f5762bbee55b9055` 51,530 B · fill `32aaf39310fff581` 36,920 B · banner draft
`2837c617363635d4` 7,957 B · land draft `26499e655018f441` 6,985 B · MAKER-REPORT
`b633d261bd8da373` 88,802 B · the three real renders `b35453ee69f04cdc` 8,367 B,
`d070c5ea8fb16a90` 7,593 B, `8056f33a808d9587` 674 B · provenance `daae31763eef0e41`
6,415 B (65 entries) · ceremony `8d18b770fbf7c31c` · package 6 files, 726,921 B. **Every
one matches the coordinator's line.** Both `-as-doored` snapshots are absent, which is
where the recipe's step 3 sits while the banner door reads.

**I reproduced the coordinator's own render independently.** My fill, run from a scratch
copy against a clone of `main` at `3e16142`, wrote a banner of **`b35453ee69f04cdc`,
8,367 B — byte-identical to `build/banner-evidence3.txt` on disk.** The fill is
deterministic on a fixed tree and a fixed day, and the artifact the banner door is reading
is the artifact these bytes produce.

### The seven claims, driven

| # | claim | driven | result |
|---|---|---|---|
| **1** | `PY2` measures the held-back set itself before the entry renders | the window run on a fresh clone; then one report removed from `build/evidence4/pkg` and the window re-run | the appended `HANDOFF_LOG` entry reads **"7 door reports are staged under 2 other evidence landings' packages and absent from `main` — `banner-door-cure`, `banner-door-manifest2`, `code-door-cure`, `code-door-model`, `records-door-147`, `records-door-148`, `scripts-door-cure`, 791,667 bytes between them"**. The block is at window lines 662–683 with its own refusal, `REFUSE: could not measure what is held back for the log entry`. **Perturbed, the entry moved 441 → 440 words** — it measures, it does not recite. ✔ |
| **2** | `NOTEPRECEDENT` / `NOTEQUOTED` derived and rendered in the **message** as well as the banner | grep both fresh renders | both carry *"already carries at line 3 of `records-door-143` and `evidence/identity/harness/research/probe-best-after-ci.md`"* and *"**3** further landed files carry the phrase … somewhere else in their prose, which is a door quoting the convention and not the convention itself"*. ✔ |
| **3** | `PENDING` excludes `build/evidence*/doors/` **by rule** | a ghost `scripts-door-ghost.md` dropped into `build/evidence3/doors/`, then the same file into `build/model/doors/` | `PENDING 0 / none` for the first, `PENDING 1 / \`scripts-door-ghost\`` for the second. **A rule, not a hardcoded exception.** ✔ |
| **4** | the universals are scoped, and the three other written paths are named with their write mode | read the render | *"**Of the 6 staged paths there is no append and no edit**: every one is an addition…"* and *"The other three paths are the landing's own paperwork and are not additions: the banner is **inserted** at the top of `fix_plan.md`, … and the doors README the shared generator **re-derives**."* The head still totals *"**9 paths in all**"*. ✔ (the scope is 6 staged + 3 paperwork, not "9 staged" — the render is right and the shorthand in the brief is loose) |
| **5** | "carried unedited" excepts the two note lines and the dot | grep | the phrase *"carried unedited"* does not occur; what stands is *"**4 of the 6 carried reports are byte-identical to the door's own file under `build/*/doors/` — driven per file at fill time, not asserted. Two are not**, and each differs from its source by exactly two things: ids dotted in copy: 2 … and, at line 3 of each, the `> *Landed copy, marked redaction: …*` note"*. The exception is stated; the universal it used to break is gone. ✔ |
| **6** | "16" not "sixteen" | grep both renders | `sixteen` **0** in each; `first 16` **1** in each. ✔ |
| **7** | *"the fill's splice guard refused its own draft once"* | `the the` planted in the **banner draft**, fill run | **the fill has no splice guard** — `grep` for `twice in a row` / `duplication splice` / `dup = ` over `fill-banner-evidence3.py` returns nothing, the fill exits **rc 0**, and the splice survives into `build/banner-evidence3.txt`. The **window** catches it: `REFUSE: banner-evidence3.txt says ['the'] twice in a row -- the shape a duplication splice leaves`, rc 1, **dirty 0**. See D-5. |

### D-5 (NIT) — the splice guard is real, but it is in the window, not the fill

A splice cannot land: `PY4` loops over `$BANNER` and `$MSG` and refuses pre-write at 0
dirty, which I drove again here. But it cannot refuse *before the banner door reads*,
because the fill that writes `build/banner-evidence3.txt` carries no such check — driven,
rc 0 with `reads the the` in the render. So the maker's DELTA 9 sentence mislocates the
guard, and the ordering it implies (fill refuses → door never sees a splice) is not the
ordering on disk (door may see a splice → window refuses). Harmless to the tree, wasteful
of a door. One `PY4`-shaped block in the fill, or the claim reworded.

### The census, and the cap

| | DELTA ROUND 3 | now | Δ |
|---|---|---|---|
| termination sites | 105 | **105** | 0 |
| PRE / PHASE 1 / **PHASE 2** / PHASE 3 | 7 / 90 / **2** / 6 | 7 / 90 / **2** / 6 | 0 |
| `trap` / first `mktemp` / `mkdir -p` / `cp` | L90 / L91 / L761 / L762 | L90 / L91 / L761 / L762 | 0 |
| lines | 845 | 845 | 0 |

**My DELTA ROUND 3 census holds exactly on the new window** — and I flag the oddity rather
than smooth it: the file's digest and byte count both moved while its line count,
termination-site count, phase split and every structural landmark did not, even though
`PY2` demonstrably gained a held-back measurement whose entry grew 416 → 441 words. I
cannot diff the predecessor to explain that (`5e3ffc7228fdddc9` is on no file on disk and
the campaign directory is not a git repository), so I report the coincidence as measured
and rest the round on the behaviour I drove, not on the shape.

**The cap is measured, never typed.** `800,000` appears once in each draft — the *door's*
constant, which is `MAX_DIFF_BYTES = 800_000` on `main` — and **zero** times in the fill or
the window. The landing's own diff figure is typed **nowhere**: `759,142` and `759142` both
return 0 across both drafts, the fill and the window. I measured it myself on a committed
happy-path clone with the door's own expression,
`git diff 3e16142...HEAD -- . ':(exclude)evidence/captures/' | wc -c` → **759,142 bytes**,
the maker's figure to the byte, **40,858 under the cap**.

**Happy path**, one fresh clone of `main` at `3e16142`: **rc 0, dirty 9**, `fix_plan
+125 −0`, pre-proof digest printed with its four anchors once each and in order, log entry
**441 words**, doors README re-derived **58 files, 31 door / 10 coordinator / 17
unestablished**, says 58 / holds 58, all 6 copied files byte-identical.

**Still open — four NITs, unchanged in kind.** F-14 (bare PHASE-1 reads with no handler;
the vestigial "found a report two landings had missed" clause), N-b's doubled article in the
kinds refusal, the window comment at line 293 still typing "(its line 591)", and now **D-5**.
None touches the tree.

**Custody.** Founder's checkout `main` @ **`3e16142`**, dirty **0**, at my start (06:24) and
at my close — cloned from, never written, never run against. The three real renders carry
the same digests at my close as at my start and **I did not read, write, move or snapshot
them**; every fill I ran wrote into my own `mktemp -d`. `__pycache__` directories under
`build/`: **59** at both ends, and `find build -name '*.pyc' -newermt` my start is empty — I
created none and removed none. `$TMPDIR` clean. Every tree perturbation lived inside a
throwaway clone. Worker id 893; no model call, no GitHub post, no `git stash`, no `pkill`;
the never-open set was never opened and no key or token appears here. Scratch removed. One
file written: this one.

---

## DELTA ROUND 5 — 2026-09-11 06:47 IST

**Model:** Opus 5 (`claude-opus-5[1m]`). **Effort:** maximum. **Worker id:** 893.
**Scratch:** a `mktemp -d` of my own, removed at the close.

**Measured, not quoted.** Window `01496646ed69d5c5` 52,286 B · fill `2affb534ba203990`
37,429 B · banner draft `8c9897cdbf1a6786` 7,997 B · land draft `e4d2bb37c9c7c736` 7,014 B ·
MAKER-REPORT `cd0d8f840c572379` 97,898 B · renders `7e3e636baa0dbf33` 8,405 B and
`eb441b46d76d6c11` 7,622 B · pins `8056f33a808d9587` 674 B · provenance `daae31763eef0e41`
6,415 B (65) · ceremony `8d18b770fbf7c31c` · package 6 files, 726,921 B. **Every one matches
the coordinator's line.** Snapshots 0/2, which is where the recipe's step 3 sits.

**Both renders reproduced byte-identically, again.** My fill, from a scratch copy against a
clone of `main` at `3e16142`, wrote `7e3e636baa0dbf33` 8,405 B **and**
`eb441b46d76d6c11` 7,622 B — the banner *and* the message the banner door is reading.

### The claims, driven

**F-8 — the universal, in all four places.** `NOTHING LANDED IS EDITED` occurs **0** times in
the banner draft, the message draft, the window and both renders. The banner head now reads
`AND NO LANDED LINE IS EDITED BY ANY OF THEM.` (1 hit, banner). The `PY2` entry carries the
universal in its own words — read out of the `HANDOFF_LOG` the window actually appended:
*"**No landed line is edited by any of this**: every path in the package is an addition, and
a staged path that already existed on `main` refuses the window before a byte is copied."*
Zero occurrences of the old clause anywhere. ✔

**F-9 — the exclusion is a regex rule, driven three ways.** Fill line 457 is
`if not re.fullmatch(r"evidence[0-9]+", os.path.basename(os.path.dirname(d)))`. The same
ghost `scripts-door-ghost.md` dropped into three directories:

| ghost in | `PENDING` |
|---|---|
| `build/evidence/doors/` (the 2026-09-05 migration's — no digits, so **not** excluded) | **1** |
| `build/evidence4/doors/` (a buildout landing's — excluded by the rule) | **0** |
| `build/model/doors/` (control) | **1** |

Exactly the rule the maker states, and it is a rule rather than a list. ✔

**The banner door's three refusal items, all in the entry the window wrote.**
- The one rewritten file, by `main`'s landed formula: *"`evidence/doors/README.md`, is
  `main`'s own copy with the shared generator's re-derivation applied, and no other landed
  line is edited."* ✔
- The three paperwork paths by write mode: *"the banner is **inserted** at the top of
  `fix_plan.md`'s `## Now` and nothing there is removed, one entry is **appended** to this
  file, and `evidence/doors/README.md` … **re-derives** its own counts…"* ✔
- The exception to the byte universal: *"Apart from that dot and, at line 3 of each of those
  two, the landed disclosure note that declares it, **no byte of any carried report was
  changed**."* ✔

**FLOOR, re-measured and driven both ways.** Window line 750 is `FLOOR = 533 # MEASURED,
not guessed…`; the window prints **`log entry generated and checked (539 words)`** on the
happy path — 533 = 539 − 6, the headroom this campaign uses. A declared scratch edit to
`FLOOR = 560` gives `REFUSE: the generated log entry is 539 words; well-formed is at least
560`, rc 1, **dirty 0**. ✔

**`PYH`'s plural is derived.** The block is sed-extractable at window line 661
(`HELDBACK=$(python3 - "$A" "$W" "$D" <<'PYH'`, 22 lines) and I ran it standalone against
three shaped campaign copies:

| held-back set | `PYH` renders |
|---|---|
| as it stands | `7 door reports are staged under 2 other evidence landings' packages and absent from \`main\` — …, 791,667 bytes…` |
| emptied | `no door report is staged under any other evidence landing's package` |

Singular and plural both come out of the measurement. **One honest gap:** I could not reach
the *"1 … 1 other … package"* branch, because the single file I left behind is itself on
`main` and so is not held back — both shaped runs collapsed to the empty wording. The
grammar that matters (plural ↔ none) is driven; the one-report spelling is not.

**The vestigial clause is reworded, not deleted.** Both renders now read *"Of every OTHER
door report the campaign has written, **0** are on no landing's package — none — counted over
`build/*/doors/` … — **the walk that once found a report two landings had missed, and that
now finds none.**"* The old phrase survives only inside its own correction, which is the
honest form. ✔

**Did a typed number creep in?** I enumerated every integer in both renders — **28 distinct
in each** — and traced each to the fill's marker table. Two are not markers and both are
correct: `800,000`, the *door's* constant `MAX_DIFF_BYTES` on `main` (the carried NIT), and
`5.1` in the `Co-Authored-By` trailer. `1462` **is** derived — `21658·03894` sits on line
1462 of the staged `code-door-manifest2.md` and `DOTTEDNOTE` locates it, as it locates line
73 in the other. **No new typed number.** ✔

### Census, and the cap

| | DELTA ROUND 4 | now | Δ |
|---|---|---|---|
| termination sites | 105 | **105** | 0 |
| PRE / PHASE 1 / **PHASE 2** / PHASE 3 | 7 / 90 / **2** / 6 | 7 / 90 / **2** / 6 | 0 |
| `trap` / first `mktemp` | L90 / L91 | L90 / L91 | 0 |
| first write `mkdir -p` / `cp` | L761 / L762 | **L771 / L772** | +10 |
| lines | 845 | **855** | +10 |

**My census holds: 105 sites, same split, no new PHASE-2 or PHASE-3 site.** And this round
resolves the oddity I flagged last time in the right direction — the file grew by the ten
lines `PYH` gained while the termination-site count did not move, which is the shape a
census is supposed to show.

**The cap is measured, never typed.** `759,804` and `759804` return **0** across both
drafts, the fill and the window. I measured it on a committed happy-path clone with the
door's own expression, `git diff 3e16142...HEAD -- . ':(exclude)evidence/captures/' | wc -c`
→ **759,804 bytes**, the maker's figure to the byte, **40,196 under the 800,000-byte cap.**

**Happy path**, one fresh clone of `main` at `3e16142`: **rc 0, dirty 9**, `fix_plan
+125 −0`, pre-proof digest printed with its four anchors once each and in order, log entry
**539 words**, doors README re-derived **58 files, 31 / 10 / 17**, says 58 / holds 58.

**Still open — four NITs, all carried, none touching the tree.** F-14 (bare PHASE-1 reads
with no handler), N-b's doubled article in the kinds refusal, the window comment at line 293
still typing "(its line 591)", and **D-5** from my last round: the splice guard lives in the
window, so a spliced banner can still reach a banner door before anything refuses it. The
maker's DELTA 10 appends a correction of D-5 to its own account; the ordering on disk is
unchanged, and it remains a NIT.

**Custody.** Founder's checkout `main` @ **`3e16142`**, dirty **0**, at my start (06:40) and
at my close — cloned from, never written, never run against. The three real renders carry
the same digests at my close as at my start and **I did not read them into any tool, write
them, move them or snapshot them**; every fill I ran wrote into my own `mktemp -d`, and both
snapshots are still absent from `build/`. `__pycache__` under `build/`: **59** at both ends,
`find build -name '*.pyc' -newermt` my start empty — I created none. `$TMPDIR` clean. Every
perturbation lived inside a throwaway clone or a throwaway campaign copy. Worker id 893; no
model call, no GitHub post, no `git stash`, no `pkill`; the never-open set was never opened
and no key or token appears here. Scratch removed. One file written: this one.

---

## DELTA ROUND 6 — 2026-09-11 06:56 IST

**Model:** Opus 5 (`claude-opus-5[1m]`). **Effort:** maximum. **Worker id:** 893. Scratch: a
`mktemp -d` of my own, removed at the close. A short confirm, as asked.

**Measured, not quoted.** Message draft `a40565743647716e` **7,036 B** (I judged
`e4d2bb37c9c7c736` 7,014 B) · window `01496646ed69d5c5` 52,286 B, fill `2affb534ba203990`
37,429 B, banner draft `8c9897cdbf1a6786` 7,997 B — **all three byte-identical to the bytes
I judged in DELTA ROUND 5** · renders `ea8b65165e78964e` 8,405 B and `a818d2ee19dc41e7`
7,644 B · pins `8056f33a808d9587` 674 B · MAKER-REPORT `d1a8211f3da762f6` 101,846 B.
Snapshots for this landing still 0/2.

**One file moved, and only the message draft.** The window, the fill and the banner draft
carry the same digests as the bytes my last round drove, so nothing I certified there needs
re-driving.

**The change is that clause.** Reverse-substituting `and no landed line edited by any of
them` → `and nothing edited` in the current draft (1 occurrence) yields **exactly 7,014
bytes — the predecessor's size to the byte**, a +22 forward delta. Its digest is
`bb9bb92a61fd3222`, not `e4d2bb37c9c7c736`: **same length, different bytes**, which is the
signature of a re-wrap — the draft is hand-wrapped, so a longer clause pushes words across
line ends and trades spaces for newlines without changing the count. I state the limit
rather than paper it: I cannot close that last step by digest, because the predecessor bytes
are not retrievable (the campaign directory is not a git repository and my round-5 scratch
was removed). What I can close is the artifact that gates, and I closed it below.

**Both renders reproduced byte-identically.** My fill, from a scratch copy against a clone
of `main` at `3e16142`, wrote `ea8b65165e78964e` 8,405 B and `a818d2ee19dc41e7` 7,644 B —
the two files the banner door is reading, to the byte.

**The banner differs from `7e3e636baa0dbf33` in exactly one span, proven not inferred.** The
new message digest `a818d2ee19dc41e7` occurs **once** in the banner. Substituting the
previous one, `eb441b46d76d6c11`, back into my freshly filled banner gives **8,405 bytes,
`sha256` `7e3e636baa0dbf33`** — my DELTA ROUND 5 banner, exactly. So the whole of the
banner's delta is the sixteen characters of the `MSGDIGEST` binding doing their job, and the
chain is consistent end to end: the clause moves the draft +22 B, the render +22 B
(7,622 → 7,644), and the banner not at all except where it binds that render.

**`nothing edited`, wrap-safe, across the five places.** Raw and with every line unwrapped
and re-joined — so a phrase broken across a line end is still found — the count is **0** in
the banner draft, the message draft, the window, the rendered banner and the rendered
message.

**Nothing else moved.** Happy path on one fresh clone of `main` at `3e16142`: **rc 0,
dirty 9**, `fix_plan +125 −0`, log entry **539 words** against `FLOOR = 533`, doors README
says 58 / holds 58, all six copied files byte-identical. Cap measured with the door's own
expression: **759,804 bytes**, unchanged, **40,196 under the 800,000-byte cap**. The census
is unchanged **by identity, not by recount** — the window is the same 52,286 bytes I
censused last round at 105 sites, 7 / 90 / **2** / 6.

**Still open — the same four NITs**, none touching the tree: F-14, N-b's doubled article,
the window comment at line 293, and D-5 (the splice guard sits in the window, so a spliced
banner can still reach a banner door before anything refuses it).

**Custody.** Founder's checkout `main` @ **`3e16142`**, dirty **0**, at my start (06:53) and
at my close — cloned from, never written, never run against. The three real renders carry
the same digests at my close as at my start; I never wrote, moved or snapshotted them, and
`banner-evidence3-as-doored.txt` and `land-msg-evidence3-as-doored.txt` are still absent
(the fourteen `*-as-doored.txt` in `build/` are other landings'). `__pycache__` under
`build/`: **59** at both ends, 0 new `.pyc`. `$TMPDIR` clean; scratch removed. Worker id 893;
no model call, no GitHub post, no `git stash`, no `pkill`; the never-open set was never
opened and no key appears here. One file written: this one.

SCRIPTS SAFE
