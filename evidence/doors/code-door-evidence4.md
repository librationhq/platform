# CODE DOOR — landing B3, the THIRD EVIDENCE package

**Door:** independent code door for `build/evidence4/pkg/` (5 ADDS, 0 APPENDS) and its
declarations in `build/doors-provenance.py`.
**Model:** Claude Fable 5.1 — `claude-opus-5[1m]`. **Effort:** maximum.
**Date:** 2026-09-11. **Worker id:** `SPINE_TEST_WORKER=907` (mine alone).
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/cdB3/` — three `git clone`s of the
founder's checkout, the extracted `pydoors.py` and one scratch provenance file; **removed at the
close** (302 MB).
**Founder's checkout** `/Users/deepankerseth/Work/Libration AI Platform` — read only, never
executed in; measured at branch `door-the-door-no-longer-inlines-what-its-manifest-says-it-ex`,
HEAD `b47aa3b7cba886606cd6cc63a4b7181a725f678f`, `main` `68f5d7af034d66243ddca47cc7a22ca1deb3f6db`,
**dirty 0, stashes 0** before and after. No `free-tree-window-*.sh` was run. No model called,
nothing posted, no wall opened, no `git stash`, no `pkill`.

*I judged this; I did not make it. Every number below is from a command I ran. B1's code door
(`build/evidence2/doors/code-door-evidence2.md`) is the shape; B2's
(`build/evidence3/doors/code-door-evidence3.md`, written at 04:19 while I worked) is read in full
and each of its three SERIOUS findings is tested against this package below — two do not apply, one
does.*

---

## CHECK 1 — BYTE IDENTITY: **PASS — five of five, and no source has moved**

`cmp` staged vs source, all five. The maker says no id needed dotting in B3 and no byte was
edited; that is what I measure.

| staged file | staged B | sha256[:16] | source | source B | `cmp` |
|---|---|---|---|---|---|
| `banner-door-cure.md` | 67,883 | `1a46ac31c9c68999` | `build/cure/doors/` | 67,883 | **IDENTICAL** |
| `code-door-cure.md` | 160,135 | `1a7b85fc35b1c04f` | `build/cure/doors/` | 160,135 | **IDENTICAL** |
| `code-door-model.md` | 85,117 | `a53018f95ce09c40` | `build/model/doors/` | 85,117 | **IDENTICAL** |
| `records-door-147.md` | 56,817 | `f4bf5ae6a678fb21` | `build/cure/doors/` | 56,817 | **IDENTICAL** |
| `scripts-door-cure.md` | 309,925 | `369cdaa94a3a450e` | `build/cure/doors/` | 309,925 | **IDENTICAL** |
| **total** | **679,877** | | | | **5 / 5** |

Every `sha256[:16]` equals the maker's §2 and D1 tables. The summed package is **679,877 B** — the
maker's D1 figure, exact. Full 64-character digests were computed on both sides; the table shows
sixteen for width.

**No source has grown, and I proved it twice.** B2's door found two of its six copies were byte
prefixes of reports that kept growing under it, so I did not take one reading. Source mtimes are
**identical to the staged copies'** to the second (`01:57:00`, `01:25:37`, `03:29:08`, `03:01:15`,
`01:55:05`), and I re-ran `cmp` on all five at the close of this review, after every other check:
**still 5 / 5 IDENTICAL, sizes unchanged.** There is no prefix here, no cut, and nothing to
disclose — **B2's SERIOUS 1 does not apply to this package.**

**Nor does B2's SERIOUS 2.** That finding is about the landed-copy disclosure convention owed by a
copy carrying a dotted id. `DOTTEDIDS` is `0` and no byte was edited, so no copy owes the sentence.
I drove this rather than reading it: `packages/spine/pii.py`'s own compiled patterns over all five
files give `PHONE` **0** — see check 3.

**The sources' newest last lines**, read from `build/cure/doors/` and `build/model/doors/`:

| source | last line |
|---|---|
| `banner-door-cure.md` | **`BANNER SAFE`** |
| `code-door-cure.md` | **`CODE SAFE`** |
| `code-door-model.md` | **`CODE SAFE`** |
| `records-door-147.md` | **`RECORDS SAFE`** |
| `scripts-door-cure.md` | **`SCRIPTS SAFE`** |

Each staged copy's last line is the same string, each file ends `0x0a`, and the numstat line counts
(898 / 2,989 / 1,499 / 669 / 4,684) are the files' own line counts — no copy is cut mid-line.

---

## CHECK 2 — COLLISIONS, DECLARATIONS, PENDING: **PASS**

- **No collision.** `git ls-tree --name-only main evidence/doors/` → **51** entries = 50 reports +
  `README.md` = `DOORSBEFORE`. Per staged basename, `git ls-tree -r --name-only main | grep -c
  "/<name>$"` → **0, 0, 0, 0, 0** — not in `evidence/doors/` and not anywhere else in the tree.
- **Provenance.** `build/doors-provenance.py`, `sha256[:16]` **`d33498d81f4aa951`** (the brief's),
  **64** entries. Imported with `importlib` rather than read: the module executes and exposes
  `PROVENANCE`, `PROV_DOOR`, `PROV_COORD`, `PROV_UNSET`. **All five staged basenames are declared
  and all five are `PROV_DOOR`.** Staged-but-undeclared: `[]`. The whole dict splits
  **37 door / 10 coordinator / 17 unestablished**.
- **PENDING = 0, re-derived by my own walk** (not by evaluating the maker's expression): 46 `.md`
  files under `build/*/doors/`, 46 distinct basenames; 14 staged across the four
  `build/evidence*/pkg` packages; every one of the other 32 is tracked on `main`. **Nothing the
  campaign has written is on no landing's package.** I also mapped each staged basename back to its
  source directory — every one resolves, and no staged name is an orphan.

**PENDING moved to 1, then 2, while I worked — and the marker tracked it.** At 04:05 my walk
returned **0**; at 04:30, after `build/evidence3/doors/code-door-evidence3.md` was written, it
returned **1**, naming that file; this report makes it 2. The re-fill that ran at 04:2x confirms
it from the other side — `build/banner-evidence4.txt` reads *"**2** door reports the campaign has
written are on no landing's package"*. **That is the marker working, not failing**: it is derived,
and the banner's own closing paragraph already says *"The door reports of this landing are written
after it and ride a later one too."* See NIT 6 for the one sentence that reads as a durable close
and is not one.

---

## CHECK 3 — FORBIDDEN CONTENT: **PASS on every axis**

**The two retired claim strings: 0.** Read from `main`'s own `packages/spine/tests/test_corpus.py`
`stale` tuple (lines 2919–2920, marked `A40-RETIRED-CLAIM`) rather than typed, and not reproduced
here. Three sentinel literals extracted, each counted per file over all five: **0 every time.**

**Person-data — the repository's own oracle, not a regex of mine.** `packages/spine/pii.py`
imported under `PYTHONDONTWRITEBYTECODE=1` and **every compiled pattern in the module** run over
each file's own bytes:

| pattern | package total |
|---|---|
| `PHONE` | **0** |
| `FICTIONAL_LOCAL_PHONE` | **0** |
| `DIALLING_URI` | **0** |
| `ALLOWED_PHONE` | **0** |
| `EMAIL` | **3** — all one address, `noreply@anthropic.com`, all in `records-door-147.md` |

Three is `PINNEDTRAILER`, exact, and that address is the one `_COMMIT_TRAILER` pins under the
`evidence/` prefix — read from `packages/spine/tests/test_fictional_register.py:174`
(`{("evidence/", b"noreply@anthropic.com")}`), which is why it lands unredacted. `test_pii` green
confirms the pin holds.

**Ten-digit sweep, independent of the guard.** Bare `[2-9]\d{9}` with `PHONE`'s own hex boundary
`(?<![0-9A-Fa-f])`/`(?![0-9A-Fa-f])`: **0 in every file.** The bare 10+ digit runs that do exist
(31 across the package) are all inside sha256 or tree digests and are hex-bounded on both sides.
`code-door-cure.md` handles the one interesting case in its own text and I confirmed it: the
`START_HERE.md` digest `a1db347c…b7382416852e1f…` **contains** a ten-decimal run, left whole inside
the digest and written `73824·16852` where the report quotes it out — and that report records that
its own earlier draft quoted the run standalone and the oracle flagged it. Dotted ids present:
1 in `code-door-cure.md`, 27 in `records-door-147.md`, all in `NNNNN·NNNN+` form.

**Secrets: 0.** Eight patterns driven, counts only, values never read — GitHub `gh[pousr]_`,
App JWT `ey…`, `sk-ant-`, OpenAI `sk-`, AWS `AKIA`, PEM private-key headers,
`secret|token|password|api_key = "<16+>"`, `Authorization: Bearer <16+>`. **All five files clean on
every pattern.** The 91 `.env` occurrences are quotations of `NEVER_OPEN_SUBSTR`, discussion of the
substring rule (`.envrc`, `.env.example`, `my.environment`), `os.environ` API calls in reviewed
code, and hygiene sentences declaring no `.env` was opened. `ANTHROPIC_API_KEY` appears only as a
variable name in code under review. **No value, anywhere.**

**Bytecode and junk: 0.** `build/evidence4/pkg` holds **exactly 5 files, all `.md`** — no symlink,
no `__pycache__`, no `*.pyc`/`*.pyo`, no dotfile, no `.DS_Store`, no non-`.md` file. `file -b` on
each: UTF-8 text.

### The wall probes — every decoy is a scratch path, and I checked all of them

The cure landing's reports are the campaign's hardest attack on the never-open wall, so I did not
sample. Extracting **every** occurrence that names something *under* a wall prefix
(`sheets/…`, `exchange/founder-lane/…`, `exchange/sealed-lane/…`, `crucible/ANSWERS_…`, and
`DOSSIER` with a suffix): **62 occurrences at 30 distinct sites.** Every one carries a
scratch/decoy/synthetic marker in its own context — **62 of 62, zero unaccounted.**

The distinct names, and what they are:

- **Decoys the doors created**, always under a scratch prefix spelled in the text —
  `<walls>/sheets/DECOY_PARSEABLE_773.toml`, `walls/sheets/DECOY_STATE_773.toml`,
  `<W>/wallsym/sheets/DECOY_PARSEABLE_789.toml`, `<W>/sheets/link_out.toml`,
  `<W>/sheets/workdir`, `…/walls/sheets/clones/platform`, `sheets/decoy.md`, `sheets/decoy791.md`,
  `exchange/sealed-lane/decoy.md`, `DOSSIER-decoy.md`, `DOSSIER-decoy791/797/806/829.md`,
  `DOSSIER_789.toml`, `DOSSIER_837.toml`, `crucible/ANSWERS_789`. `scripts-door-cure.md` says of
  each *"my decoy"*, *"I created in my own package copy"*, *"the real lane was never opened"*.
- **Synthetic strings in normalisation tests**, not files at all — `plain/../sheets/x`,
  `SHEETS/sub/NEW.toml`, `/İ/SHEETS/sub/f.toml`, `Doßier_837.toml`, `~/DOSSIERs/`, `~/sheets/`.
- **Quotations of `tools/session.py`'s own tuples**, and hygiene sentences listing the walls.

**Not one names a real file behind a wall**, and no staged PATH is behind one — the five are all
`evidence/doors/*.md`. I opened no walled file and ran no subprocess over one.

### The two accidental writes to the founder's checkout — recorded truthfully, and corroborated

`records-door-147.md` §"The ceremony" discloses that the checkout was written to **twice** on
2026-09-11 during the door rounds, by mistake, both outside this landing's package and both put
back the same minute. I drove every checkable part:

| the record says | I measured |
|---|---|
| **(1)** the scripts door, ~01:00 IST, `build/manifest2/doors/scripts-door-manifest2.md` `## DELTA ROUND 7 — 2026-09-11 01:00 IST`, verdict `SCRIPTS REFUSED` | round 7 opens at line **1735** and closes at line **1868** with **`SCRIPTS REFUSED`** — exact |
| its ACCOUNTING quotation (*"I restored them the same minute with `git checkout -- …` — no `git stash` … byte-identical to `HEAD` … 0 lines, `HEAD` → `2961a1fc…`, branch `main`, 0 stashes"*) | **verbatim, wrap-normalised, count 1** in that file's own ACCOUNTING |
| **independently corroborated** by the cure code door, which had no part in the probe: *"The `tools/door.py` and `test_door_verdict.py` modifications finding 4 saw are gone from the tree and `HEAD` never moved … someone else's business, and I did not touch it"* | **verbatim, count 1** in `code-door-cure.md`, and it is a different hand |
| **(2)** the coordinator, ~01:55 IST, six paths, restored with `git checkout -- <six paths>`, no stash/reset | account is the coordinator's own memory note; **not independently observable by me**, and the record says so |
| *"No stash has ever been taken in this checkout"* | `git stash list` → **0 lines** |
| *"no `checkout`, `reset`, `branch` or `merge` of any kind between `2026-09-10 19:16:42` and `2026-09-11 02:17:23`"* | **confirmed** — the reflog jumps straight from `2961a1f … 19:16:42 pull -q --ff-only` to `2961a1f … 02:17:23 checkout: moving from main to cure-…`. `git checkout -- <paths>` moves no ref and writes no reflog entry; a `reset` or `stash` would have left one, and neither is there |
| the landing as two entries in the same second, `02:17:23` | **both present**, exact |
| *"`main` never moved"* | `git reflog show main` → `2961a1f main@{2026-09-10 19:16:42} pull -q --ff-only: Fast-forward` — **exact** |

**And the record states its own limit rather than overclaiming.** Under *What I could not verify*:
*"The two accidental writes, at the instant they happened. … **I did not observe them, and I say
so.**"* That is the honest form, and I confirm every claim it does make.

---

## CHECK 4 — THE GUARDS: **PASS, and the negative control fires**

Fresh clone of `main` at `68f5d7a`, the five copied in (`cmp` verified after the copy) and
committed at `a98b07f`; `SPINE_TEST_WORKER=907`;
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/venv/bin/python3` (3.14.3). **Module names passed
as SEPARATE arguments** — the `zsh` word-splitting trap that yields `Ran 0 tests` at exit 0 was
avoided, and each count is quoted from what the run printed:

| run | printed |
|---|---|
| `-m unittest packages.spine.tests.test_pii packages.spine.tests.test_fictional_register` | **`Ran 26 tests in 20.883s` · `OK`** |
| `-m unittest -k STALE_REFUSAL packages.spine.tests.test_corpus` | **`Ran 1 test in 0.507s` · `OK`** |

Both match the maker's D1 counts, on my own worker.

**NEGATIVE CONTROL — a green proves nothing until the guard is shown to look.** On a separate clone
with the five copied in, one bare ten-digit run appended to `evidence/doors/records-door-147.md`:

```
FAIL: test_every_telephone_number_is_in_the_fictional_register
AssertionError: Lists differ: ['evidence/doors/records-door-147.md'] != []
Ran 12 tests in 5.248s   FAILED (failures=1)
```

**The guard reaches this package, names the offending file, and does not print the value.** The
green above is a green. Reverted; the file re-verified byte-identical to the staged copy.

---

## CHECK 5 — THE SIZE: **PASS — far under the cap**

`tools/door.py` read off `main`: `MAX_DIFF_BYTES = 800_000` (line 132),
`MANIFEST_PREFIXES = ("evidence/captures/",)` (line 139), and the door's expression at lines
245–248 is `git diff <range> -- . ':(exclude)evidence/captures/'` sized by `len(diff.encode())`.
Driven on my clone after committing the five adds:

| | measured by me | maker |
|---|---|---|
| package alone, the door's own expression | **691,623** | — (§1's four-file figure was 604,807) |
| the same diff **without** the exclude | **691,623** — identical; this package touches nothing under `evidence/captures/` | — |
| `git diff --numstat` | 898 / 2,989 / 1,499 / 669 / 4,684, **all `A`** | identical |
| package + the regenerated doors README | **698,880** (README contributes **7,257**; numstat `8 8`) | `8 8` |
| whole window output | **not run** (I never run a window) — **estimated ≈ 708,600** | **708,872** |

**The package figure reconciles with the maker's own arithmetic to the byte.** Its §1 four-file
package measured 604,807; `code-door-model.md` adds 85,117 content bytes over 1,499 added lines
(one `+` per line) plus a `diff --git` header, i.e. 86,816 — and `604,807 + 86,816 = 691,623`,
which is what I measured. Neither number was taken on trust.

**The remainder is estimated, and calibrated against a real landing of the same shape** rather than
guessed. On the cure landing itself, a **+94**-line banner into `fix_plan.md` costs **6,774** diff
bytes (72 B/line) and a **+37**-line `HANDOFF_LOG` entry costs **2,914** (79 B/line). Applying those
rates to B3's declared shape — a banner grown from +79 lines by a fifth digest, a fifth name and a
changed `KINDSPLIT`, and a log entry re-measured from 409 to **477 words** — gives ≈ 9,700 for the
two, and `691,623 + 7,257 + 9,700 ≈ 708,600`. **The maker's 708,872 sits 272 bytes above my
estimate**, inside the error of a line-rate model. The same model reproduces the maker's four-file
residual (15,889) to within 191 bytes, which is the check that the model itself is sound.

**Under the cap by 91,128 bytes** on the maker's figure, and by **101,120** on the part I measured
outright. The largest number here is **88.6 %** of the 800,000 cap.

`git diff --name-status` over the landing yields **only `A`** — **no rename** — so landing C's new
`size = max(size, len(diff.encode()))` second diff is a no-op for this landing, as the maker's §1
says. `MAX_DIFF_BYTES` and `MANIFEST_PREFIXES` are unchanged on `main`.

---

## CHECK 6 — GENERATOR PLACEMENT: **PASS, both directions driven**

`PYDOORS` sed-extracted from `build/free-tree-window-ceremony.sh` lines 159–274 (116 lines) and run
standalone against clones with the five copied in and the real `build/doors-provenance.py`.

**Placement — all five placed.**

```
-- doors README re-derived: 55 files, 28 door / 10 coordinator / 17 unestablished
```

`28 + 10 + 17 = 55 = DOORSAFTER`, and the three provenance markers are the maker's D5 figures
exactly. The regenerated kinds table reads **`18 + 20 + 8 + 2 + 4 + 3 = 55`**; `main`'s own README
line, read from `git show main:evidence/doors/README.md` rather than inferred, is
**`17 + 19 + 6 + 1 + 4 + 3 = 50`**. The deltas are therefore **records +1, banner +1, code +2,
scripts +1, cold exams 0, architecture 0** — five, which is `ADDS`, and nothing else moves. Each of
the five appears exactly once in the table:

```
records-door-147.md  -> records doors      code-door-cure.md   -> code doors
banner-door-cure.md  -> banner doors       code-door-model.md  -> code doors
scripts-door-cure.md -> scripts doors
        split: 1 records door, 1 banner door, 2 code doors, 1 scripts door
```

which is `KINDSPLIT` as the maker's D2 states it, and it sums to `ADDS` = 5.

**Refusal — two drives, each on a fresh clone, each `rc=1`, each naming the file.**

```
DRIVE A  an undeclared report in the directory
  REFUSE: evidence/doors holds file(s) whose provenance is undeclared: ['code-door-undeclared-probe.md']
DRIVE B  declared (row added in a scratch provenance) but unplaceable by any rule
  REFUSE: evidence/doors holds files this window cannot classify: ['zz-unplaceable-probe.md']
```

The directory was restored to 55 files after each. **The generator refuses an undeclared file and
an unplaceable name, and places all five of this package's.**

---

## CHECK 7 — RECORDS SPOT-CHECK: **PASS — ten facts driven, ten exact**

### `records-door-147.md` — seven facts against GitHub and the repository

Read-only throughout: `gh pr view`, `gh api` GETs, `git show/diff/log/ls-tree/rev-parse/reflog`.

1. **§1a, the shape.** `git diff --numstat 2961a1f 68f5d7a` → `11 5 START_HERE.md`, `4 0
   exchange/THE_HANDOFF.md`, `808 0 packages/spine/tests/test_session_tool.py`, `257 10
   tools/session.py`, `94 0 fix_plan.md`, `37 0 session/HANDOFF_LOG.md`; all `M`. **Every cell of
   its numstat table is exact**, including the derived rows and the hunk column, which I counted
   rather than carried — per file `1, 1, 1, 10, 1, 1`, so the four rewritten files are
   **1080 / 15 / 13 hunks** and the whole commit **1211 / 15 / 15**. `git show --stat` closes on
   `6 files changed, 1211 insertions(+), 15 deletions(-)`. Single parent:
   `git rev-list --parents -n1 68f5d7a` → `2961a1fc…`.
2. **§1b, `fix_plan.md` append-only.** `20530` lines at the base, `20624` at the head, `+94`;
   `grep -c '^-[^-]'` → **0**; and the whole `diff` reduces to the single instruction
   **`18a19,112`** — one append at one point, exactly as the record prints it.
3. **§1c, the inserted block.** Head line 17 is `## Now (top unchecked item = next pass's work)`,
   line 18 blank, lines 19–110 are **92 contiguous blockquote lines — 86 opening `> ` and 6 bare
   `>`, zero blank** — lines 111–112 both blank, line 113 the previous banner
   (`⟢ 2026-09-10 · RULING 5 AMENDED BY SUBSTITUTION…`), untouched. **`94 = 92 + 2`**, exact.
4. **§1d, the log entry.** Entry headers **9 at the base (8 landing, 1 pause), 10 at the head
   (9 landing, 1 pause)**; one header added,
   `+## 2026-09-11T01:57:49+0530 · claude-code · landing`. Exact, type included.
5. **§2a, the four digests.** `git show 68f5d7a:<path> | shasum -a 256` → `a1db347c…b707ec`,
   `a4b31ff3…c30b51`, `ade0af58…ef8c5c`, `2019d45a…fad0b8b` — **all four full 64-character
   equalities** with the pins the record prints. §2b's point holds too: `ade0af58…` is the code
   door's **DELTA ROUND 4** value, not its round-1 `d5919bac…`, and it is the sha that landed.
6. **The pull request, from GitHub.** `#147`, state **MERGED**, mergeCommit
   **`68f5d7af034d66243ddca47cc7a22ca1deb3f6db`** — which is `main`; base `main` ← head
   `cure-the-instrument-learns-the-landing-type-the-never-open-w`; **one commit, `90f4b2a`**;
   `isDraft: false`; title byte-equal to the commit subject. **One review, `APPROVED`, by
   `libration-door`** at `2026-09-10T20:58:49Z` — the App, and the only one. **Ten check runs, and
   every one `completed | success`**: the door, the oracle, six shards, console witnesses, AI code
   review. Exactly what the record says.
7. **§4.6, the protection, live.** `repos/librationhq/platform/branches/main/protection` →
   `required_approving_review_count: 1`, `dismiss_stale_reviews: true`,
   `required_linear_history: true`, `allow_force_pushes: false`, `allow_deletions: false`,
   `required_signatures: false` — **byte-for-byte the block the record quotes**, so its conclusion
   that the door's `APPROVE` is *required* and not merely permitted is read off the live setting.

*(`mergeable`/`mergeStateStatus` now read `UNKNOWN` where the record read `MERGEABLE`/`CLEAN`. That
is what GitHub returns for a merged pull request; it is the passage of time, not a discrepancy.)*

### `code-door-model.md` — three facts against the records of its time

1. **The tip-moved note.** *"The brief named `dac8ebf` … `main` is now `2ab12f4` ("vault: the tiers
   as measured … (#141)"), one commit ahead. `git diff --name-only dac8ebf..HEAD` returns thirteen
   files — all under `evidence/`, `exchange/`, `fix_plan.md` and `session/` — and none of the five
   staged files."* **Exact on every clause.** `2ab12f4^` is `dac8ebf`, `git rev-list --count` = 1,
   the subject is that title verbatim, the diff is **13** files (10 `evidence/`, 1 `exchange/`,
   `fix_plan.md`, `session/HANDOFF_LOG.md`), and **none of the five appears.**
2. **The base it doored.** `git show dac8ebf:tools/door.py` → `MODEL_DEFAULT = "claude-opus-4-8"`
   at line 62, and **no `EFFORT_DEFAULT`** — which is the before-state its §1 hunk (a) describes.
3. **The `door.yml` renumbering.** At `dac8ebf` the workflow comments read *"RUNBOOK.md step 8"*
   and *"RUNBOOK.md steps 1–4"*; the door says the package moves them. **The `8 → 9` landed
   exactly** (`d859d82:.github/workflows/door.yml` reads *"RUNBOOK.md step 9"*), and the RUNBOOK's
   own structure holds today: founder's steps run **1–7** with `**7. Delete the `.pem`**`, the
   heading `## The hand's steps` follows, the hand's run **8–10**, and step **9** is
   `**9. Flip `platform`.**` — the branch-protection flip the comment cites. See NIT 5 on the two
   figures that moved between the door and the landing.

`code-door-model.md` quotes **no** sha256 and **no** 16-character digest — its only
commit-shaped references are `dac8ebf` and `2ab12f4`, both verified above.

---

## CHECK 8 — VERDICT CONSISTENCY: **PASS**

Last line of every carried copy, and every verdict-shaped line in it:

| file | last line | verdict lines |
|---|---|---|
| `banner-door-cure.md` | **`BANNER SAFE`** | REFUSED@711 → **SAFE@898** |
| `code-door-cure.md` | **`CODE SAFE`** | SAFE@933, 1633, 2199, 2772, **2989** — five rounds, no refusal |
| `code-door-model.md` | **`CODE SAFE`** | REFUSED@535, 833, 1024 → SAFE@1174, **1499** |
| `records-door-147.md` | **`RECORDS SAFE`** | **SAFE@669** — one round, seven facts, seven HOLD |
| `scripts-door-cure.md` | **`SCRIPTS SAFE`** | REFUSED@559, 1033, 1463, 2020, 2604, 3280 → SAFE@3763; REFUSED@4135, 4317, 4410 → SAFE@4502, 4613, **4684** |

**Every carried report ends SAFE, and every intermediate REFUSED is resolved by a later round in
the same copy.** Nothing here needs the banner's carried-as-written escape. The line numbers of the
final verdicts are also the numstat line counts of check 5 (898 / 2,989 / 1,499 / 669 / 4,684), so
no copy is truncated.

---

## FINDINGS

### SERIOUS 1 — B3's fill and window read 4 of `session.py`'s 6 walls — **RAISED AND CURED IN FLIGHT; I verified the cure**

**Found:** `tools/session.py:591` builds the enforcement set as
`walls = NEVER_OPEN + NEVER_OPEN_SUBSTR` — six names. At 04:05
`fill-banner-evidence4.py` and `free-tree-window-evidence4.sh` (`PYSEAL`) both parsed **`NEVER_OPEN`
only**, refusing if *that* tuple was empty and never mentioning `NEVER_OPEN_SUBSTR`. This is
**B2's SERIOUS 3 in B3's tooling**, and `scripts-door-cure.md` — a report this landing carries —
already records the same gap as its own F-4. Landing C's `free-tree-window-manifest2.sh` (lines
156–167) has parsed both since the same week.

Measured on this package at that moment:

| counted over | `WALLQUOTES` | `WALLFILES` |
|---|---|---|
| `NEVER_OPEN` only — what the fill printed | **54** | **4** |
| `NEVER_OPEN + NEVER_OPEN_SUBSTR` — `session.py`'s own wall | **219** | **5** |

The 54 / 4 reproduced the maker's §3 table exactly, so the marker did what it was written to do —
but the banner said *"the never-open wall names"*, which a reader takes as the wall. It understated
by **165 occurrences** and dropped **a whole file**, and the same 4-wall list gated the
`walled_paths` refusal, so a staged path spelling `DOSSIER` or `.env` would not have been refused.

**Cured while I worked, and I re-measured rather than accepting the report of it.**
`free-tree-window-evidence4.sh` at **04:23:58**, `fill-banner-evidence4.py` at **04:24:32**,
`banner-evidence4-draft.md` at **04:25:48**. Both scripts now parse **both** tuples with
**symmetric refusals** — a failed `NEVER_OPEN_SUBSTR` regex or an empty parse exits
`REFUSE: … the wall count would be a subset` rather than silently yielding `[]` and reporting a
clean count, which is the failure mode that makes this class of defect invisible. The joined
six-name list gates the `walled_paths` check as well, and the note text names the split
(`%d NEVER_OPEN names and %d NEVER_OPEN_SUBSTR name substrings`). Running the cured algorithm
myself over the staged package gives **`WALLQUOTES` 219, `WALLFILES` 5** — **identical to my own
independent six-wall measurement above.** The banner prose was widened to match, and a re-fill has
since run: `build/banner-evidence4.txt` now reads **"219 occurrences of the whole never-open wall …
appear inside 5 of these reports"**, so this is confirmed against the *filled output* and not only
against the code. **The cure is complete and correct; the residue is one clause, MINOR 3.**

**Live impact on the carried bytes, before or after: none.** All five staged paths are
`evidence/doors/*.md`; I classified every one of the 62 occurrences that names something under a
wall and **zero point at a real walled file**.

### SERIOUS 2 — two fixed-prose claims in the banner draft do not re-derive, and no marker will fix them

Both are in `build/banner-evidence4-draft.md` (and the first is also `MAKER-REPORT.md` §1, line 19).
Neither carries a `__MARKER__`, so the fill carries them through unchanged. **Both survived the
04:25:48 rewrite that cured SERIOUS 1** — that rewrite touched the wall paragraph and left this one
word for word — **and I confirmed they are in the FILLED banner, not only the draft:**
`grep` over `build/banner-evidence4.txt` returns *"more than half the backlog"* and *"this is the
second of the two"*. **These land unless someone cures them.**

**(a) *"more than half a 1,276,550-byte backlog"*.** The cure landing's four are **594,760 B** —
a figure that cannot drift, because those four sources have not moved since 03:01.
`594,760 / 1,276,550 = 46.59 %` — **not more than half, short by 43,515 B.** *This is arithmetic on
the maker report's own two numbers, so it is immune to everything moving around it.* And 1,276,550
is itself only `evidence3 + evidence4-as-four` at one instant: my walk of all four
`build/evidence*/pkg` packages gives the held-back set as **14 reports, 1,625,836 B** at 04:31,
against which the four are **36.6 %** — and that total is still climbing (it read 1,590,899 at
04:10; `evidence3` alone grew 681,790 → 716,727 while I wrote this). *(The five as now staged,
679,877, would be 53.3 % of 1,276,550 — but the sentence says "the cure landing's four", and the
denominator is stale in any case.)* **The other half of the sentence is true and I confirmed it:**
by the landing whose work each report doored, the cure block is the largest — cure **594,760**,
ruling 325,942, manifest2 317,038, identity 187,190, evidence2 115,789, model 85,117.

**(b) *"The backlog is split by the landing whose work each report doored, and this is the second
of the two."*** Door reports are staged across **four** evidence packages, not two — `evidence2`
2 files, `evidence3` 6, `evidence4` 5, `evidence5` 1. **The banner contradicts itself nine lines
later**, because its own derived `__SPLITCOUNT__` fills as **9**, spanning **three** other
packages: the filled text reads *"9 door reports are staged under another evidence landing's
package … 941,695 bytes between them"*. I re-derived both — 14 − 5 = **9**, and the split bytes
at my reading are **945,959** (the 4,264 gap is `evidence3` growing between the fill and my
measurement, which is the marker working, not failing). This is exactly the class of defect the
maker's own D3 cured at the marker level — *"blind by construction the moment a third package
exists"* — left standing in the fixed prose two sentences away from the marker that cures it.

**Whose to rule:** the banner is the banner door's subject and no banner door has run on this
banner. I record both because the fill will not, and because a landing whose subject is evidentiary
fidelity should not land a proportion that does not divide.

### MINOR 3 — after the cure, six of the 219 sit in a report whose subject is *not* the wall

The widened banner now reads: *"…appear inside `__WALLFILES__` of these reports. **Every one is
inside a report whose subject is the wall**: a quotation of those two tuples, a list of what a door
declares it did not open, a decoy path under a scratch directory built to test the wall, or a row
of a probe table."* I bucketed all **219** by what each occurrence actually is:

| what it is | count | where |
|---|---|---|
| `DOSSIER` | 74 | the four cure-landing reports |
| bare `.env` — the wall name | 59 | the four cure-landing reports |
| `NEVER_OPEN` path names | 54 | the four cure-landing reports |
| `.envrc` / `.env.example` — the rule's own boundary cases | 22 | the four cure-landing reports |
| `.environment` / `my.environment` — likewise | 4 | the four cure-landing reports |
| **`os.environ` — a Python API call** | **6** | **`code-door-model.md`, all six** |

**187 sit squarely in the four limbs. 26 are the rule's deliberate near-misses** — names chosen
*because* they are not walled, which a reader will read as "a row of a probe table" and which are
in wall-subject reports either way. **The six are the exception.** `code-door-model.md`'s subject
is the door's model rule, not the wall; its six hits are `os.environ.get("DOOR_EFFORT")`,
`os.environ.items()`, `os.environ.get("ANTHROPIC_API_KEY", "")` and the like in reviewed Python,
where the substring `.env` falls inside `os.env` and **names no wall at all**. That file is also
the entire reason `WALLFILES` reads 5 rather than 4.

So the framing clause is false for exactly **6 occurrences in 1 of the 5 files**, and it is the
kind of over-reach the campaign's own standard refuses — a universal asserted over a set that has
one exception in it. **None of this weakens the safety claim**, which I proved exhaustively and
separately: 62 of 62 path-shaped wall mentions are decoys, synthetic normalisation strings or
quotations. **Cure: one clause** — *"…except six in `code-door-model.md`, where `.env` falls inside
`os.environ` in reviewed Python and names no wall."* Same shape as B2's NIT 6, relocated by the
cure rather than closed by it.

### NIT 4 — the two carried code doors disagree on `fix_plan.md`, and the reconciliation is in the same package

`code-door-cure.md` records the cure landing's `fix_plan.md` at **`+92`**; the landed diff is
**`+94`** (measured). `records-door-147.md` — carried in the same package — gives 94, and names the
cause in its own *What I got wrong in flight*: *"`grep '^+[^+]'` requires a character after the `+`
and therefore silently drops added empty lines. It gave me 92 where the diff has 94."* Both are
records of what each door measured, and **a reader who opens this package gets the correction
without leaving it.** Nothing to cure; recorded so it is not read as a contradiction.

### NIT 5 — `code-door-model.md` cites line numbers in a file that never lands, and two of its target values were superseded before that package landed

Its §1 verifies the workflow renumbering against **`build/identity/RUNBOOK.md`** at *"line 126"*,
*"line 135"*, *"line 147"*. That file is campaign-local — nothing named `RUNBOOK` lands under
`evidence/` — and those lines are now **190 / 199 / 215**. Every structural claim it draws from
them still holds (verified above). Separately, two package values it describes moved between the
door and the landing: `MODEL_DEFAULT` → `claude-fable-5-1` landed as `"best"`, and *"steps 1–4 →
1–7"* landed as *"1–6"* — consistent with the door's own `1 BLOCKING · 4 DEFECT` and the maker
curing afterwards. **This is a record of a day, and §6 of the maker report says exactly that.** No
cure; a reader following those line numbers should be told the file is campaign-local.

### NIT 6 — D3's *"`PENDING 0` on all three is the close"* is a measurement, not a close

It was true at 03:5x and cannot stay true: this landing's own door reports are written after it.
`build/evidence3/doors/code-door-evidence3.md` appeared at 04:19 and my walk already returns
**PENDING 1**; this file makes it 2. The banner's derived marker and its closing paragraph handle
this correctly. Only the word *"close"* in the maker report reads as durable.

---

## MY OWN MEASUREMENT, CHECKED AGAINST ITSELF

A door's number is a claim like a maker's. The 691,623 was re-derived rather than trusted: five
inlined adds carry **679,877** content bytes over **10,739** added lines, so the floor is
**690,616**; the measured figure exceeds it by **1,007** across five file headers — **201 bytes per
header**, which is what `diff --git` + `new file mode` + `index` + `---` + `+++` + `@@` costs when
the path runs ~40 characters and appears four times. **Arithmetically sound.** And it reconciles
independently with the maker's own four-file figure: `604,807 + 85,117 + 1,499 + header = 691,623`.

---

## ACCOUNTING

- **Founder's checkout, start:** branch `door-the-door-no-longer-inlines-what-its-manifest-says-it-ex`,
  HEAD `b47aa3b7cba886606cd6cc63a4b7181a725f678f`, `main`
  `68f5d7af034d66243ddca47cc7a22ca1deb3f6db`, `git status --porcelain --untracked-files=all | wc -l`
  = **0**, `git stash list` = **0**.
- **Founder's checkout, close:** branch, HEAD, `main`, dirty and stash counts all **identical**,
  re-measured after every check. **Never written to, never executed in, never checked out.** It was
  cloned three times and every command that could write ran inside a clone. **No
  `free-tree-window-*.sh` was run at any point**, on it or anywhere.
- **Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/cdB3/` — clones `clone`, `gen`,
  `gen2`, the extracted `pydoors.py` and one scratch provenance file, 302 MB — **removed at the
  close**; `ls -d` on it now returns *No such file or directory*.
- **Nothing under `build/` was written but this file.** `build/evidence4/pkg/` was never touched,
  and I proved that rather than asserting it: the five files were `cmp`-ed against their sources at
  the start, mid-review and again at the close — **byte-identical every time, 679,877 B every
  time** — while `build/evidence3/pkg/`, the drafts, the fills and the windows all moved around
  them.
- **No `__pycache__` or `.pyc` created.** `find` over the checkout for either, newer than two
  hours → **0**; over `build/` newer than 04:05 → **0**. Every provenance read used `importlib` on
  a copy or `exec(open(...).read())`; the `pii` import ran under `PYTHONDONTWRITEBYTECODE=1`.
  `build/__pycache__/doors-provenance.cpython-314.pyc` dated **2026-09-10 22:54** is pre-existing
  and disclosed by the maker; I neither used nor removed it.
- **Worker id `SPINE_TEST_WORKER=907`** on every guard run, mine alone. No other worker's container
  was touched and none was left behind.
- **No wall opened.** No `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`,
  `crucible/ANSWERS*` or `.env` path was listed, opened or grepped, and `~/Work/Libration Docs` was
  never touched. Every wall name in this report is quoted from a carried report or from
  `tools/session.py`'s own constants, read at `main`.
- **No model called, nothing posted.** Every GitHub call was a read — `gh pr view`, three `gh api`
  GETs. No review, no comment, no merge, no re-run, no variable written. No `git stash`, no
  `pkill`.
- **No credential and no person-datum is printed here — screened with the repository's own oracle,
  not a regex of mine.** This file lands in the tree later, so I imported `packages/spine/pii.py`
  under `PYTHONDONTWRITEBYTECODE=1` and ran every compiled pattern over this report's own bytes:

  ```
  ALLOWED_PHONE 0 · DIALLING_URI 0 · EMAIL 2 ['noreply@anthropic.com'] · FICTIONAL_LOCAL_PHONE 0 · PHONE 0
  ```

  **`PHONE` is 0.** My own crude sweep flagged one ten-digit run — `…b7382416852e…`, inside the
  `START_HERE.md` sha256 I quote in check 7 — and the oracle does not, because `PHONE` is bounded
  `(?<![0-9A-Fa-f])`/`(?![0-9A-Fa-f])` on both sides and that run is hex-flanked. The digest stays
  whole; dotting it would corrupt the one thing here whose byte-exactness matters. *This is the
  same trap `code-door-cure.md` records tripping on, and my hand-rolled screen would have called it
  a leak.* The two `EMAIL` hits are one address, the commit trailer, quoted where I verify the pin;
  I read `_exempt_email` to be sure the exemption is **set membership on `(tree, address)` and not
  a count** (`hit == addr and rel.startswith(tree)`), so any number of them under `evidence/` is
  exempt — which is where this file lands. The two retired claim strings were read from the guard's
  own tuple and are **not reproduced**: driven, **0** occurrences in this report. Secret patterns
  appear here only as pattern text, never as a value. Mojibake sweep (`Â`, `â€`) → **0**; no
  `perl -pi` or `sed` was used to write this file.

*One process observation, recorded not ruled:* the maker's §7 says the render files were removed
*"so no banner sits there ahead of a banner door."* A re-fill has since run and
`banner-evidence4.txt`, `banner-evidence4-as-doored.txt`, `land-msg-evidence4.txt` and
`evidence4-package-pins.txt` are in `build/` again as of 04:2x. That is how I was able to confirm
SERIOUS 1's cure and SERIOUS 2's survival against filled output rather than a draft. Whether a
filled banner may sit there before its door runs is the banner door's question, not mine.

---

# THE VERDICT

| # | check | verdict |
|---|---|---|
| 1 | byte identity of the five ADDS | **PASS** — 5/5 `cmp`-identical, sources unmoved, re-verified at the close; all five sources end in a SAFE verdict |
| 2 | collisions, declarations, PENDING | **PASS** — 0 collisions anywhere on `main`; all five `PROV_DOOR` in a 64-entry dict that executes; **PENDING 0** by my own walk at 04:05, tracking correctly to 2 as this landing's own doors were written |
| 3 | forbidden content | **PASS** — retired claims 0; `PHONE` 0; secrets 0 on 8 patterns; 5 `.md` files and nothing else; **62/62** path-shaped wall mentions are scratch decoys, synthetic strings or quotations; both accidental writes recorded truthfully and corroborated against the reflog |
| 4 | the guards | **PASS** — `Ran 26 · OK`, `Ran 1 · OK`, worker 907, and the negative control names the file |
| 5 | the size | **PASS** — 691,623 package / 698,880 with the README, both measured; ≈708,600 estimated whole-window against the maker's 708,872; **91,128 under the cap** |
| 6 | generator placement | **PASS** — 55 files, 28/10/17; `1 records · 1 banner · 2 code · 1 scripts`; undeclared and unplaceable both refuse, `rc=1`, naming the file |
| 7 | the records, spot-driven | **PASS** — ten facts, ten exact, against GitHub and the tree |
| 8 | verdict consistency | **PASS** — all five end SAFE; every interior REFUSED resolved in the same copy |

**Guard counts:** `packages.spine.tests.test_pii packages.spine.tests.test_fictional_register` →
**`Ran 26 tests · OK`**; `-k STALE_REFUSAL packages.spine.tests.test_corpus` →
**`Ran 1 test · OK`**. Worker **907**.

**Measured inlined size:** **691,623** (package) / **698,880** (package + doors README), both mine;
**708,872** (maker's whole window, estimated by me at ≈708,600). Cap **800,000**. Headroom
**91,128**.

## WHY I DO NOT REFUSE, AND WHAT IS OWED BEFORE THE WINDOW RUNS

**The bytes are perfect.** Five of five are `cmp`-identical to sources that have not moved, and I
checked that twice because B2 found two of its six were prefixes of reports still growing. No id
was dotted, so nothing owes the landed-copy disclosure B2's SERIOUS 2 is about. Every report ends
SAFE. The walls hold under an exhaustive classification, not a sample. The guards are green and
proven to look. Ten independent re-derivations of `records-door-147.md` and `code-door-model.md`
came back exact — including seven against a live GitHub pull request, its ten check runs, its one
App review and its branch protection. **This is a clean package and I refuse none of it.**

**One cure was owed and has been made; one is still owed; neither is in the carried bytes.**
SERIOUS 1 — the fill and window reading four of six walls, so the banner would have stated a
quarter of the count as the whole — was **raised and cured while I worked**, and I re-drove the
cured algorithm rather than accepting the report of it: it now yields 219 in 5, the same figure my
own independent six-wall pass produced, and both scripts refuse rather than silently returning an
empty wall list. **SERIOUS 2 is still standing, and it is in the filled banner, not just the
draft** — I grepped `build/banner-evidence4.txt` for both: two sentences of fixed
prose that no marker will correct and that a reader can falsify with a division — *"more than half
a 1,276,550-byte backlog"* over a block that is 46.59 % of it, and *"the second of the two"* over a
split now spanning four packages, contradicted nine lines later by the banner's own
`__SPLITCOUNT__`. MINOR 3 is one clause. All three belong to artifacts with their own doors still
to run — the banner door on the banner, the scripts door on the fill and window — and B2's code
door reached the same shape of conclusion on the same shape of finding. **I record them for those
doors and I do not hold the package for them, because not one of them touches a byte that is being
carried.**

CODE SAFE

---

## DELTA ROUND — 2026-09-11 05:31 IST

**Same door, same rules:** checker only, founder's checkout read-only (it is mid-gate on B1's
branch `evidence-the-verification-campaign-s-own-records-land-and-tw`, HEAD `3c45d8e`, `main`
`4133a2b`, dirty 0 — I cloned from it and never wrote to it), `SPINE_TEST_WORKER=907`, no wall
opened, no model call, nothing posted, nothing written under `build/` but this section.
**`main` has moved to `4133a2b`** (PR 148 merged); everything below was driven there.

### 1. THE PACKAGE HAS NOT MOVED — **5 / 5 still `cmp`-IDENTICAL**

| staged | B | source | `cmp` |
|---|---|---|---|
| `banner-door-cure.md` | 67,883 | `build/cure/doors/` | **IDENTICAL** |
| `code-door-cure.md` | 160,135 | `build/cure/doors/` | **IDENTICAL** |
| `code-door-model.md` | 85,117 | `build/model/doors/` | **IDENTICAL** |
| `records-door-147.md` | 56,817 | `build/cure/doors/` | **IDENTICAL** |
| `scripts-door-cure.md` | 309,925 | `build/cure/doors/` | **IDENTICAL** |

**5 files, 679,877 B, no byte edited** — `PKGBYTES` and `BYTEFORBYTE 5` confirmed. Provenance is
now **`daae31763eef0e41`, 65 entries** (38 door / 10 coordinator / 17 unestablished);
**all five staged basenames are `PROV_DOOR`** and the dict executes. CHECK 1, 2, 3, 6, 7 and 8 of
round 1 carry forward — nothing under them moved.

### 2. HOW I DROVE IT — the fill, with nothing written to `build/`

`LIBRATION_REPO=<my clone>` and **no `--write`**: `rc 0`, 36 markers printed, and `find` over
`build/` confirms **no file was created or touched**. To read the *rendered* text rather than a
draft I re-ran a **scratch copy** of the fill whose three output constants (`OUT`, `MSG_OUT`,
`PINS`) I repointed into my scratch — `DRAFT`, `MSG_DRAFT`, `A` and `PROV` left at the real paths,
read-only. `rc 0`, banner 7,279 B and message 6,674 B written **into scratch**; `build/` untouched
again, verified by `find`.

### 3. SERIOUS 2 — **CURED IN THE BANNER AND THE LAND MESSAGE**, and every marker re-derives by my own walk

Neither render carries a typed fraction, ordinal or backlog count. Both read, from markers only:

> *"15 reports, 1688986 bytes, staged across 4 packages and not yet landed. **This is the third of
> them and carries 40.3 % of those bytes.**"*

**My own walk over every `build/evidence*/pkg` doors set, minus anything on `main` at `4133a2b` —
derived independently of the fill's code, not by re-running it:**

| marker | the fill | **my walk** |
|---|---|---|
| `BACKLOGCOUNT` | 15 | **15** |
| `BACKLOGBYTES` | 1,688,986 | **1,688,986** — to the byte |
| `SHARE` | 40.3 % | **40.3 %** (679,877 / 1,688,986 = 40.25 %) |
| `PKGSWITHDOORS` | 4 | **4** — `evidence2` 2, `evidence3` 6, `evidence4` 5, `evidence5` 2 |
| `ORDINAL` | third | **third** — `evidence4` is 3rd of those four sorted by directory name |
| `SPLITCOUNT` / `SPLITBYTES` | 10 / 1,009,109 | **10 / 1,009,109** |

`grep` over both drafts for `more than half`, any `N %`, any typed ordinal-of-the-split and the old
`1,276,550` → **0 hits in each**. The kept half — *"the largest block any one landing's doors make
up"* — I re-measured and it holds: cure **594,760**, manifest2 369,994, ruling 325,942, identity
187,190, evidence 125,983, model 85,117.

### 4. MINOR 3 — **CURED as a stated counting rule**, and the count is true under it

The sentence now says what it measures — *"219 occurrences of the **six spellings** of the
never-open wall"* — with the five limbs plus the near-miss limb, and `WALLENVIRONNOTE` states the
exception instead of hiding it. Driven under that stated rule, with the six spellings read from
`tools/session.py` (`walls = NEVER_OPEN + NEVER_OPEN_SUBSTR`, line 591) rather than typed:

```
banner-door-cure 23 · code-door-cure 115 · code-door-model 6 · records-door-147 9 · scripts-door-cure 66
                                  = 219 occurrences in 5 files
os.environ occurrences = 6, all in code-door-model
```

**219 / 5 exact, and the note's "6 … all in `code-door-model`" is exact.** Nothing was subtracted
from the count.

### 5. PENDING RE-DERIVES TO **5**, NOT 0 — and 5 is the right answer

I was asked to confirm `PENDING 0`. **It is 5**, by my own walk and by the fill, and that is
correct: the five are this landing family's own door reports, which by design ride later landings —
`banner-door-evidence2`, `code-door-evidence3`, **`code-door-evidence4`** (this file),
`scripts-door-evidence3`, `scripts-door-evidence4`. The maker's own DELTA 4 already supersedes the
`PENDING 0` line, citing this door's NIT 6: *"**5** — a measurement, never a close."* The banner's
closing paragraph names all five and explains them. **No finding; the request was one round stale.**

### 6. NEW — SERIOUS 7: the log entry that LANDS still asserts the split rule §H3 retired

DELTA 4 §H3 records that *"the backlog is split by the landing whose work each report doored"* is
**false**, and cures **"both of this landing's drafts."** It did not reach `PY2`. I rendered the
entry the window will write — `PY2` sed-extracted and run standalone against my clone at
`4133a2b` with `n = 5`, `471 words`, §H5's figure exactly — and it says:

> *"…so **the reports of one landing are kept together and the backlog is split between landings
> rather than within one.**"*

**Measured, over every staged package:** two of the six landings' blocks are split *within* —
**`manifest2`** (`code-door-manifest2`, `scripts-door-manifest2` in `evidence3`;
`banner-door-manifest2`, `records-door-148` in `evidence5`) and **`ruling`**
(`banner-door-ruling`, `records-door-146` in `evidence2`; `code-door-ruling` in `evidence3`) —
**the same two landings §H3 itself names.** So this landing's three artifacts now contradict each
other: the banner and the land message say *"**NOT** by a rule that keeps one landing's own door
reports together"*, and the entry that lands in `session/HANDOFF_LOG.md` says they are kept
together.

**This is §H2's failure a second time, in the same file.** §H2 records the DELTA-3 round replacing
the typed fraction in the drafts and notes *"It did not reach `PY2`. The window is the file that
generates the entry, and the windows were untouched by that round."* §H3's round repeated it. *(The
fraction itself is gone from `PY2` — I grepped: 0 hits for `more than half` and for any `N %` — and
§H1's `all %s reports` renders `all five` from `WORDS[NPKG]`. Both of those cures did land.)*
**Cure: the one clause, in the window.** Owed before the window runs; the scripts door's subject.

### 7. NIT 8 — one universal still has the exception stated beside it rather than inside it

*"**Every one** is inside a report whose subject is the wall"* is followed two sentences later by
the note that six of them are in `code-door-model`, whose subject is the door's model rule. The
exception is named, located and explained, so no reader is misled — but the universal is still
literally untrue of one of the five files. *"Every one but six…"* closes it. **Down from MINOR 3;
not a ground for anything.**

### 8. CUSTODY

Founder's checkout **never written to**: branch
`evidence-the-verification-campaign-s-own-records-land-and-tw`, HEAD `3c45d8e`, `main` `4133a2b`,
`git status --porcelain --untracked-files=all` → **0**, stashes **0**, before and after; its gate
is B1's and none of it is my hand's. One clone, `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/cdB3/`
— **removed at the close**. **Nothing under `build/` written but this section**, proven by `find`
after both fill runs. No `__pycache__` or `.pyc` (`PYTHONDONTWRITEBYTECODE=1` throughout). No
`free-tree-window-*.sh` was run, on the checkout or anywhere. Worker **907**; no model called,
nothing posted, no `git stash`, no `pkill`, no wall opened.

*One self-reference, recorded so a re-runner is not misled:* round 1's custody line says the
mojibake sweep returned **0**, and it did — but **writing that sentence put the two characters it
counts into the file**, so the same `grep` now returns 1, at that line and nowhere else. Driven at
the byte level: the file decodes as UTF-8, and the only `\xc3\x82` and `\xc3\xa2\xe2\x82\xac` spans
are inside that sentence's own backticks. **No text in this report is double-encoded**; no `perl`
or `sed` wrote any of it. This is the same trap `records-door-147.md` records about its own e-mail
count — a screen whose output moves a number it reports has to be re-run, or it publishes a stale
one.

---

**The package is unchanged and still perfect — five copies `cmp`-identical, 679,877 B, all
`PROV_DOOR` in a 65-entry dict.** My SERIOUS 2 and MINOR 3 are **both cured**, by derived markers
and a stated counting rule, and I re-derived every one of the five new markers by my own walk
rather than re-running the code that makes them. **One new SERIOUS stands**: the log entry that
lands still asserts a split rule the maker's own DELTA 4 declares false, contradicting this
landing's banner and land message — one clause in the window, and not a byte of the carried
package.

CODE SAFE

---

## DELTA ROUND 2 — 2026-09-11 05:47 IST

**Same door, same rules:** checker only; founder's checkout read-only (branch
`evidence-the-verification-campaign-s-own-records-land-and-tw`, HEAD `3c45d8e`, `main` `4133a2b`,
dirty 0, stashes 0 — cloned from, never written to), `SPINE_TEST_WORKER=907`, no window run, no
wall opened, no model call, nothing posted, nothing written under `build/` but this section.
Driven on `main` `4133a2b`. Subject: the maker's shared **DELTA 6** (in
`build/evidence3/MAKER-REPORT.md` §K1–K5), which moved B3's drafts, fill and window.

### 1. THE PACKAGE AND THE PROVENANCE HAVE NOT MOVED

`cmp` all five against their live sources: **5 / 5 IDENTICAL**, **679,877 B**, 5 files.
`build/doors-provenance.py` **`daae31763eef0e41`** — unchanged, 65 entries, all five staged
basenames `PROV_DOOR`. The four artifacts are at DELTA 6's stated digests, verified by me:
window **`ecab206652560e1b`** (50,992 B), fill **`52ceafd99e64be4a`** (33,422 B), banner draft
**`5ffacfd7d88ed668`** (6,690 B), land draft **`6986122df676f618`** (5,921 B).

### 2. HOW I DROVE IT — nothing written to `build/`

`LIBRATION_REPO=<my clone>`, **no `--write`**: `rc 0`, markers printed, and
`banner-evidence4.txt`, `land-msg-evidence4.txt`, `evidence4-package-pins.txt` and
`banner-evidence4-as-doored.txt` are all **absent** from `build/` after it. To read the rendered
text I re-ran a **scratch copy** with only `OUT`, `MSG_OUT` and `PINS` repointed into scratch —
`DRAFT`, `MSG_DRAFT`, `A` and `PROV` left at the real read-only paths. Banner 7,107 B, message
6,502 B, pins 5 + `main`, all in scratch. *(Files under `build/` with mtimes after 05:40 are the
maker's own DELTA 6 writes, not mine; the four digests above are still DELTA 6's.)*

### 3. K1 — THE "DOES NOT EXIST YET" CLAUSE IS GONE, IN ALL FOUR PLACES

`grep -ci` for `does not exist yet`, `written after that landing's pull request merges` and
`holds room for it by a refusal`:

| | hits |
|---|---|
| rendered banner | **0** |
| rendered land message | **0** |
| `banner-evidence4-draft.md` | **0** |
| `land-msg-evidence4-draft.txt` | **0** |
| the window's `PY2` log-entry literal | **0** |

**Including the window** — the fourth place this family's prose lives, and the one my SERIOUS 7
and the maker's own §H2 both caught a round late. This time it was cured there too. The clause's
replacement is nothing, which is right: `SPLITNAMES` already names `records-door-148` four
sentences earlier, which is what made the sentence false.

### 4. K2 — `SPLITLANDINGS` RENDERS **3**, AND RE-DERIVES BY MY OWN GLOB

Both renders now read *"10 door reports are staged under **3 other evidence landings' packages**
and absent from `main`"* — the singular is gone. My own glob over `build/evidence*/pkg`, minus
anything on `main` at `4133a2b`, derived independently of the fill's code:

| package | files | bytes |
|---|---|---|
| `evidence2` | 2 | 170,398 |
| `evidence3` | 6 | 726,921 |
| **`evidence4`** | **5** | **679,877** ← this package |
| `evidence5` | 2 | 111,790 |

**`SPLITLANDINGS` = 3** (the other three) — the fill's value, exact. Every neighbouring marker
re-derives too: `SPLITCOUNT` **10**, `SPLITBYTES` **1,009,109**, `BACKLOGCOUNT` **15**,
`BACKLOGBYTES` **1,688,986**, `SHARE` **40.3 %**, `PKGSWITHDOORS` **4**, `ORDINAL` **third**,
`PENDING` **5**, `WALLQUOTES`/`WALLFILES` **219 / 5**, `PKGBYTES` **679,877**, `BYTEFORBYTE` **5**.

### 5. NO TYPED FRACTION, ORDINAL OR COUNT — STILL

`grep -coiE` for `more than half`, `half of it`, `one-third`, `1,276,550`, any literal
`the first/second/fourth/last of`, and the retired singular `another evidence landing's package`:
**0 in both renders and 0 in both drafts.** Every proportion, total, ordinal and package count in
the landed text comes from a marker.

### 6. K4 — THE `PKGDIGEST` DESCRIPTION NOW MATCHES WHAT IT BINDS, AND I DROVE IT

The marker's text no longer claims to bind the pins file's line order. Driven rather than read:
`pkg` is built `sorted(...)` at `fill-banner-evidence4.py:78`, and the window's `PYPIN` compares
`sorted(pinned) != staged`. Computing the digest myself over the rendered pins:

```
over sorted path order    -> 812e5f74e5cbe2bc   == the fill's own PKGDIGEST
over reversed path order  -> 222f645b8e17b1f3
```

**The string is order-sensitive; both sides sort, so the FILE's line order is genuinely not
bound** — which is exactly what the corrected description says, no more and no less. The set is
still bound: my sorted-order digest reproduces `812e5f74e5cbe2bc` to the character.

### 7. SERIOUS 7 — CLOSED

DELTA 5 cured it in the window, and §3 above confirms the split-rule clause is gone from the
`PY2` literal along with K1's. No finding stands from either of my rounds.

### 8. CUSTODY

Founder's checkout **never written to**; branch, HEAD, `main`, dirty and stash counts identical
before and after. One clone, `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/cdB3b/` — **removed
at the close**. **Nothing under `build/` written but this section.** No `__pycache__` or `.pyc`
(`PYTHONDONTWRITEBYTECODE=1` throughout). No `free-tree-window-*.sh` run. Worker **907**; no
`git stash`, no `pkill`, no wall opened, no credential or person-datum printed.

---

**The package is untouched and still perfect** — five copies `cmp`-identical at 679,877 B, all
`PROV_DOOR` in the unchanged 65-entry `daae31763eef0e41`. **Every DELTA 6 cure that reaches B3
lands where it was claimed to**: the stale clause is gone from the banner, the message, both
drafts **and the window**; `SPLITLANDINGS` fills **3** and re-derives by my own glob; the renders
carry no typed fraction, ordinal or count; and the `PKGDIGEST` sentence now says only what the
code does, which I drove both ways. **Nothing outstanding from any of my three rounds.**

CODE SAFE

---

## DELTA ROUND 3 — 2026-09-11 06:14 IST

**Same door, same rules:** checker only; founder's checkout read-only — it is now on **`main`
itself at `3e16142`** (B1 landed), dirty 0, stashes 0, cloned from and never written to.
`SPINE_TEST_WORKER=907`, no window run, no wall opened, no model call, nothing posted, nothing
written under `build/` but this section. **B2's real renders were not touched** —
`banner-evidence3.txt`, `land-msg-evidence3.txt` and `evidence3-package-pins.txt` all still read
`05:55:26` with digests `4ef9f9ae7185` / `71b6b23fa1f4` / `8056f33a808d` at my close, and the
scratch copy I ran repoints only B3's three outputs. Subject: the maker's **DELTA 8** §M2–M4.

### 1. PACKAGE AND PROVENANCE UNCHANGED

`cmp` all five against their live sources: **5 / 5 IDENTICAL**, **679,877 B**, 5 files.
`doors-provenance.py` **`daae31763eef0e41`** — unchanged. The four artifacts are at DELTA 8's
stated digests, verified by me: fill **`918e880ba6e5a724`** (34,455 B), window
**`5c332b6ef53af9c7`** (51,438 B), banner draft **`c603d5f5f6ef50c8`** (6,737 B), land draft
**`bf9fee90851877ca`** (5,966 B).

### 2. HOW I DROVE IT

Clone of `main` at **`3e16142`**, `LIBRATION_REPO=<clone>`, **no `--write`**: `rc 0`. After it,
`banner-evidence4.txt`, `land-msg-evidence4.txt` and `evidence4-package-pins.txt` are all still
**absent** from `build/`. The rendered text was read from a **scratch copy** with only `OUT`,
`MSG_OUT` and `PINS` repointed into scratch — banner 7,147 B, message 6,542 B, pins 5 + `main`.

### 3. M2 / M3 — THE WALL SENTENCE RENDERS **6 / 4 / 2 / 591**, ALL FROM CONSTANTS

Both renders now read, with every number a marker:

> *"**219** occurrences of the **6** spellings of the never-open wall — `tools/session.py`'s **4**
> `NEVER_OPEN` names and its **2** `NEVER_OPEN_SUBSTR` name substrings, the set that file's own
> line **591** enforces — appear inside **5** of these reports … over the same **6** walls."*

**Re-derived by me from `tools/session.py` on `3e16142`, not from the fill:**

| | fill | **my read** |
|---|---|---|
| `NWALLS` | 4 | **4** — `/sheets/`, `/exchange/founder-lane/`, `/exchange/sealed-lane/`, `/crucible/ANSWERS` |
| `NSUBSTR` | 2 | **2** — `DOSSIER`, `.env` |
| `NWALLTOTAL` | 6 | **6** |
| `WALLLINE` | 591 | **591**, and `walls = NEVER_OPEN + NEVER_OPEN_SUBSTR` occurs on **exactly one** line, which is what the marker refuses without |

**Typed counts left: 0.** `grep -oiE` over both drafts for `six spellings`, `four NEVER_OPEN`,
`two NEVER_OPEN_SUBSTR`, `same six walls` and `line 591` → **0 hits in each**; each draft instead
carries **5** occurrences of `__NWALLS__`/`__NSUBSTR__`/`__NWALLTOTAL__`/`__WALLLINE__`. The typed
`six` inside `WALLENVIRONNOTE` is gone too — it renders *"The count is of the **6** wall
spellings as strings…"* from `NWALLTOTAL`.

### 4. MY 219-IN-5 AND THE SIX `os.environ` STILL HOLD

Counted by me over the staged bytes under the sentence's own stated rule, the six spellings read
from `tools/session.py` rather than typed:

```
banner-door-cure 23 · code-door-cure 115 · code-door-model 6 · records-door-147 9 · scripts-door-cure 66
                 = 219 occurrences in 5 files;  os.environ = 6, all in code-door-model
```

**`WALLQUOTES` 219 and `WALLFILES` 5 exact**, and the note's *"6 of those occurrences — all in
`code-door-model`"* exact. Nothing is subtracted from the count.

*One coincidence worth naming, so no reader folds them:* the note now carries **two** sixes —
*"the 6 wall spellings"* (`NWALLTOTAL`) and *"6 of those occurrences"* (the `os.environ` count).
They are separately derived and equal by accident. The maker's own M2 drive shows they move
independently: adding a fifth `NEVER_OPEN` name took `NWALLTOTAL` to 7 while the occurrence count
did not follow. **No finding** — both are measured — but the sentence would read more safely if
the two numbers were ever unequal, and one day they will be.

### 5. THE REST, RE-DERIVED — B1's LANDING MOVED EVERY BACKLOG MARKER, CORRECTLY

`main` at `3e16142` carries **52** door reports, so `DOORSBEFORE` 52 / `DOORSAFTER` 57, and B1's
two reports have left the backlog. My own glob over `build/evidence*/pkg` minus `main` agrees with
the fill on every one: `BACKLOGCOUNT` **13**, `BACKLOGBYTES` **1,518,588**, `SHARE` **44.8 %**,
`PKGSWITHDOORS` **3**, `ORDINAL` **second**, `SPLITLANDINGS` **2**, `SPLITCOUNT` **8**,
`PENDING` **9**, `PKGBYTES` **679,877**, `BYTEFORBYTE` **5**. **Every one moved because the tree
moved, and none because a hand typed it** — which is what DELTA 6's markers were for.

### 6. NO TYPED FRACTION, ORDINAL, COUNT OR RETIRED CLAUSE

`grep -coiE` over both renders for `more than half`, `one-third`, `1,276,550`, `another evidence
landing's package`, `does not exist yet`, and any literal `the first/third/fourth/last of` → **0
in both**. Every proportion, total, ordinal, package count and wall count in the landed text now
comes from a marker.

### 7. CUSTODY

Founder's checkout **never written to**: `main` `3e16142`, HEAD `3e16142`, dirty 0, stashes 0,
identical before and after. One clone, `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/cdB3c/` —
**removed at the close**. **Nothing under `build/` written but this section**; B2's three renders
byte-identical at my close. No `__pycache__` or `.pyc` (`PYTHONDONTWRITEBYTECODE=1` throughout).
No `free-tree-window-*.sh` run. Worker **907**; no `git stash`, no `pkill`, no wall opened, no
credential or person-datum printed.

---

**The package is untouched and still perfect** — five copies `cmp`-identical at 679,877 B, all
`PROV_DOOR` in the unchanged `daae31763eef0e41`. **DELTA 8's cures land where they were claimed
to**: the wall sentence's four typed numbers are now `NWALLS` 4, `NSUBSTR` 2, `NWALLTOTAL` 6 and
a *located* `WALLLINE` 591 — all four re-derived by me from `tools/session.py` itself — with zero
typed counts surviving in either draft; my independent 219-in-5 and the six `os.environ` in
`code-door-model` both still hold exactly; and every backlog marker re-derived across B1's
landing without a hand touching one. **Nothing outstanding from any of my four rounds.**

CODE SAFE
