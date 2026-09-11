# BANNER DOOR — landing C: the door's manifest fix

**Door:** independent banner door. **Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`.
**Effort:** maximum. **Date:** 2026-09-11. **Worker id:** `SPINE_TEST_WORKER=883` (mine alone; no
container started — nothing here needed Postgres).

**I am a checker, never a maker.** I made none of the object and I edited nothing but this report.

**Scope.** The three texts that must not contradict one another:
`build/banner-manifest2.txt`, `build/land-msg-manifest2.txt`, and the `PYENTRY` log-entry literal
inside `build/free-tree-window-manifest2.sh`. Plus the seven items of my brief's charge.

**Repository.** `/Users/deepankerseth/Work/Libration AI Platform` — READ-ONLY. Only
`git rev-parse`, `git log`, `git show`, `git status` and one `git clone` were ever run against it.
Everything that executes ran inside `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorC/` — one
clone of the founder's checkout, five fixture repositories built from it, and **copies** of both
door programs in my own scratch (the staged `tools/door.py` was never executed from
`build/manifest2/pkg/`). No sealed path, founder lane, sealed lane, `DOSSIER`, `crucible/ANSWERS`,
`.env` or `~/Work/Libration Docs` was opened. No model called, nothing posted, no key, token or
person-datum printed.

---

## 0. THE OBJECTS, MEASURED FIRST

| artefact | sha256 (first 16) | expected | bytes | verdict |
|---|---|---|---|---|
| `build/banner-manifest2.txt` | `380cb72cd8619671` | `380cb72cd8619671` | **4,626** | **MATCH** |
| `build/land-msg-manifest2.txt` | `b137d67d1d64eeb8` | `b137d67d1d64eeb8` | **3,216** | **MATCH** |
| `build/manifest2-package-pins.txt` | `f0de4b6c073dcfd9` | `f0de4b6c073dcfd9` | 235 | **MATCH** |
| `pkg/tools/door.py` | `c2182b2e9e0adf45…268f9f` | as dispatched | **635 lines** | **MATCH** |
| `pkg/…/test_door_verdict.py` | `4675266aea6da70d…59ee` | as dispatched | **58 tests** | **MATCH** |

Full digests: banner
`380cb72cd861967112ad9be196863a5641bcc43706c2df08454e4bc58ee6bb91`; land message
`b137d67d1d64eeb885893e82b30a7a8b3d509bef985476287ff6b0fab7c57c8a`; pins
`f0de4b6c073dcfd953c45db6a74c0acb81884783c2e56bf58736217eaf70c4d9`.

**The tooling is the bytes the scripts door signed.** `build/free-tree-window-manifest2.sh`
`8e06472e5e1e16fb`, `build/fill-banner-manifest2.py` `56a3a4b94bee5a22`,
`build/banner-manifest2-draft.md` `1cefe976bd780e1c`, `build/land-msg-manifest2-draft.txt`
`fd39e1260ab024d5` — all four identical to the digests its DELTA ROUND 9 (`FINAL, ON FROZEN BYTES`)
records. The package is the bytes the code door signed in its DELTA ROUND 3 (`CODE SAFE`).

**Neither doored snapshot exists yet** — `build/banner-manifest2-as-doored.txt` and
`build/land-msg-manifest2-as-doored.txt` are absent, which is correct: they are taken after this
door returns.

**`main` is `68f5d7a`** (`68f5d7af034d66243ddca47cc7a22ca1deb3f6db`), verified in my clone; the
founder's checkout was clean at it. **Landing A (`68f5d7a`, PR #147) merged after both the code
door and the scripts door closed** — every round of both is dated against `2961a1f`. It rewrote
`tools/session.py` (+267), which the banner cites for its `SEALED` count, so I re-measured
everything main-side against `68f5d7a` rather than carrying a figure forward. It touched neither
`tools/door.py` nor `packages/spine/tests/test_door_verdict.py`, which I confirmed by
`git show --stat`.

---

## 1. WHAT I DROVE, AND HOW

Five fixture repositories built from scratch in my own clone (synthetic rename, awkward names,
forged-line, collision, over-cap, re-pairing, copy, enormous add, mode change), **both door
programs run from copies in my scratch**, and **every size and digest computed by me from the bytes
BEFORE the door that reports it was run**. No figure below is quoted from the fill, from the maker
or from another door except where it is named as theirs and being tested.

**One correction to my own hand, recorded.** My first cross-interpreter loop used `set -- $rng`
inside a `for` loop; zsh does not word-split, so `--base` received `"27454de 2961a1f"` and all four
doors exited 2. I caught it from the `rc=2` and re-ran with explicit variables. *My own script is a
claim.* A second one — a `sed 's/^\(FAIL\|ERROR\): //'` using GNU alternation that BSD `sed` ignores
— made a `comm` report all twelve new tests as green; I caught that one by reading the raw failure
list rather than the derived set. Both are corrected below and neither figure I report comes from
the broken pass.

---

## 2. EVERY NUMBER IN THE BANNER, RE-DERIVED

| the banner says | I measure, against `main` = `68f5d7a` | ✓ |
|---|---|---|
| "**2** tracked files are rewritten" | `git ls-tree -r --name-only main` carries both paths; the package is exactly those two files | ✅ |
| "`packages/spine/tests/test_door_verdict.py`, `tools/door.py`" | the package's whole content, `find` → 2 files | ✅ |
| staged bytes `4675266aea6da70d` / `c2182b2e9e0adf45` | `shasum -a 256` on the two staged files | ✅ |
| "on `main` at `68f5d7a`" | `git rev-parse --short main` = `68f5d7a` | ✅ |
| "land message `b137d67d1d64eeb8`" | `shasum -a 256 build/land-msg-manifest2.txt` | ✅ |
| "**4 paths in all**" | 2 staged + `fix_plan.md` + `session/HANDOFF_LOG.md` | ✅ |
| "**8** hunks" | two methods agreeing: `git diff -U3 \| grep -c '^@@'` and `diff -u` against `git show main:<path>` both give door.py **5**, witness **3** | ✅ |
| "**535** lines added, **27** removed" | `git diff --numstat`: `158 22 tools/door.py`, `377 5 …test_door_verdict.py` → 535 / 27 | ✅ |
| "goes from **46** to **58** witnesses, **12** of them new" | `def test_` on `main`'s copy = 46, on the staged copy = 58; name-set `comm -13` = **12 added, 0 removed** | ✅ |
| "all **12** entries of `tools/session.py`'s own `SEALED`" | `SEALED` at `68f5d7a` has **12** entries; neither staged path is among them | ✅ |
| "the fill checks the package … and the window checks again" | fill line 49 `if any(f in sealed for f in pkg)`; window `PYSEAL` re-reads `SEALED` from the tree and re-checks the staged set | ✅ |
| "The cap stays **800,000** bytes" | `MAX_DIFF_BYTES = 800_000` on both sides, byte-identical | ✅ |
| "the manifested prefixes stay `("evidence/captures/",)`" | `MANIFEST_PREFIXES` byte-identical on both sides | ✅ |
| "one synthetic rename of a **189,531**-byte tracked file" | `git cat-file -s` on the moved blob = **189531**, sha256 `19d15c26…` — computed by me before either door ran | ✅ |
| "the previous program's brief carried the moved file's marker line **1** time(s) and exited **0**" | `main`'s brief: `class SmsAdapter:` ×**1**, rc=**0**, 197,885 bytes | ✅ |
| "this landing's brief carries it **0** times, exits **0**" | staged brief: ×**0**, rc=**0**, 4,927 bytes | ✅ |
| "its manifest names the rename on **1** line, status `R`, both paths, the new path's bytes and sha256" | exactly one line matches `R\t…\tsha256 …\tfrom <old>`; **0** such lines in `main`'s brief | ✅ |

**The `SEALED` count needed re-measuring and I did not carry it.** Landing A (`68f5d7a`) rewrote
`tools/session.py` by 267 lines after both doors closed. `SEALED` is **12** entries at `2961a1f`
**and** at `68f5d7a` — landing A did not touch the list — so the banner's 12 is right against the
`main` it will land on, not merely against the `main` the earlier doors saw.

**The synthetic rename's manifest line, read field by field with tabs shown** (staged):

```
R⇥evidence/captures/land-capture-synthetic-rename.txt⇥189531 bytes⇥sha256 19d15c26…76eb⇥from packages/spine/tests/test_confession.py
```

`main`'s is the same line **without** the fifth field. `main`'s brief additionally carries
`diff --git a/packages/spine/tests/test_confession.py b/…` and `deleted file mode 100644` — the
whole 192,958-byte body, inlined **under the old name**. The staged brief carries **no**
`diff --git` header at all.

---

## 3. THE DEFECT SENTENCE — DRIVEN AGAINST `main`'s PROGRAM AND A BRIEF IT BUILDS

> "…the pathspec that excludes the prefix did not reach it and the whole body was inlined below
> under the old name — **beneath a manifest block saying those bytes were not in the brief**."

Both halves measured in one document. `main`'s brief for the synthetic rename carries, at line 53:

```
MANIFESTED EVIDENCE (1 path(s); their bytes are not in this brief — judge their names, count and
digests against the banner, the README and the commit message):
R⇥evidence/captures/land-capture-synthetic-rename.txt⇥189531 bytes⇥sha256 19d15c26…
```

and 192,958 bytes lower in the **same file**, those bytes. The sentence is exact, including its
choice of the word **block** rather than *line*: the sentence that asserts absence is the
`MANIFESTED EVIDENCE (…)` **header**, not the `R⇥…` line. (The scripts door's M-10 asked for
precisely this word and the draft carries it.)

---

## 4. THE NAMES SENTENCE — EVERY SHAPE DRIVEN, NOT TRUSTED

Six capture names in one commit, **every size and digest computed by me before either door ran**:

| name | my bytes | my sha256 (first 8) | `main` manifests | staged manifests |
|---|---|---|---|---|
| `plain-883.txt` | 140 | `3f0e0714` | yes | yes ✅ |
| `quote"883.txt` | 140 | `bc79afd0` | **NO** | yes ✅ |
| `back\883.txt` | 133 | `3ddfac51` | **NO** | yes ✅ |
| `tab⇥883.txt` | 126 | `a61687bd` | **NO** | yes ✅ |
| `inject⏎883.txt` | 154 | `88fb1e49` | **NO** | yes ✅ |
| `cr␍883.txt` | 119 | `e540057b` | **NO** | yes ✅ |

Every staged size and digest equals my own computation exactly.

**"which git always C-quotes, whatever `core.quotePath` says" — DRIVEN.** Under
`git -c core.quotePath=false diff --name-status`, the `"`, `\`, tab, newline and CR names all come
back **quoted**; only `plain-883.txt` does not. That is the flag the door itself passes.

**"it reached the judge as nothing" — DRIVEN, both halves.** `main`'s brief manifests **1 of 6**
and its `THE DIFF` carries **0** `diff --git` headers and **0** body lines: those five files —
672 bytes of content — entered the tree with the door exiting **0** having judged them by neither
half.

**"is shown with that character escaped, so it occupies one manifest line and can forge no second
line" — DRIVEN.** The staged block's header reads `6 path(s)` and renders **exactly 6** payload
lines, **every one of four tab-separated fields**:

```
A⇥evidence/captures/back\\883.txt⇥133 bytes⇥sha256 3ddfac51…
A⇥evidence/captures/cr\r883.txt⇥119 bytes⇥sha256 e540057b…
A⇥evidence/captures/inject\n883.txt⇥154 bytes⇥sha256 88fb1e49…
A⇥evidence/captures/quote"883.txt⇥140 bytes⇥sha256 bc79afd0…
A⇥evidence/captures/tab\t883.txt⇥126 bytes⇥sha256 a61687bd…
```

**And I built the forge rather than reasoning about it.** One capture whose single name component
carries a real newline, a complete four-field manifest line for a path that does not exist, and a
chosen all-zero digest. The staged door renders the **whole** injected text inside **one field of
one line**, escaped, beside the name's true 15 bytes and its true digest; `grep -c` for the forged
line as a whole line is **0**. `main` manifests it not at all and inlines it not at all.

**"the door now unquotes what git wrote before it classifies a path" — DRIVEN by outcome:** the
five quoted names are classified as captures (manifested, bytes withheld) rather than falling out
of both halves, which is only possible if the prefix test runs on the unquoted name.

---

## 5. WHAT HOLDS — EACH DRIVEN

**"A rename over the cap still exits 2 and posts a COMMENT, never an approval."** A 980,000-byte
file `git mv`'d into the prefix:

| door | rc | artifact | reason string |
|---|---|---|---|
| `main` | **2** | 306 bytes | `the diff is 1,000,151 bytes, over the 800,000-byte cap this door can read whole` |
| staged | **2** | 306 bytes | character-identical |

`cmp` reports the two artifacts **byte-identical**. Neither contains `RECORDS SAFE`; both carry
*"this is not a verdict and the workflow posts it as a COMMENT, never an APPROVE or a
REQUEST_CHANGES"*. The COMMENT half is `.github/workflows/door.yml:216–218` on `main`:
`0) EVENT=APPROVE ;; 1) EVENT=REQUEST_CHANGES ;; *) EVENT=COMMENT`. **Both halves true.**

**"the size the cap is measured against is the larger of the diff BEFORE the exclusion and the diff
after it, never less than the previous program's figure."** Read in the source: staged `door.py`
line 346 `size = len(diff.encode())` (pre-exclusion), line 355 `size = max(size, len(diff.encode()))`
(post-exclusion); `main`'s door has only line 247's pre-exclusion figure. So `size ≥ main's figure`
unconditionally. **Driven in both directions:**

| shape | pre-exclusion (mine) | post-exclusion (mine) | `main` | staged |
|---|---|---|---|---|
| over-cap `git mv` into the prefix | **1,000,151** | **0** | rc 2 | rc 2, measures 1,000,151 |
| exact copy into the prefix + a near copy elsewhere (re-pairing) | **381** | **1,139,035** | rc **0**, 5,183-byte brief | rc **2**, `the diff is 1,139,035 bytes` |

Without `max()` the first row would exit 0 on a 1 MB move; without it the second would emit a
1.1 MB brief past an 800,000-byte cap. The sentence is true and the guard is load-bearing.

**"When the old side of a rename into the prefix is also the parent of another path the same
landing changes, the exclusion is not applied … and the manifest header then says so, naming that
old name."** Built: `evidence/pending` (a FILE, 200 marker lines) moved to
`evidence/captures/gate-run.txt`; `evidence/pending/` becomes a directory holding `notes.py`
carrying `BACKDOOR-883 = os.system(untrusted)`; `some/app883.py` edited ordinarily.

| door | rc | `BACKDOOR-883` | moved body lines | `diff --git` headers |
|---|---|---|---|---|
| `main` | 0 | **1** | 200 | 3 (all three paths) |
| **staged** | 0 | **1** | 200 | 3 (all three paths) |

and the staged header carries, appended to the same sentence:

> "…**EXCEPT evidence/pending, whose bytes ARE in this brief, inlined under that old name — this
> range also put a path under it, so excluding the old name would have taken that path out of the
> brief too**"

It names **`evidence/pending`** — the rename's **old name**, which is what the banner says it names
(the scripts door's M-21 asked for exactly this wording and the draft carries it). The moved body
does stay inlined under the old name; the descendant is judged. **Every clause true.**

**"rebuilt for the two most recent real landings, each is byte-identical to the previous program's,
manifest lines included."** `--dry-run`, `--repo` my clone, **no `--pr-body-file`** (grep for
`PULL REQUEST BODY` in every brief: **0**):

| range | interpreter | `main` | staged | `cmp` | brief sha256 |
|---|---|---|---|---|---|
| `27454de…2961a1f` | 3.14.3 | rc 0 / 282,784 | rc 0 / 282,784 | **IDENTICAL** | `e5fecb5e941f14ef838540930aa31e3b342275356f2d78c4eeac12bf4245d282` |
| `27454de…2961a1f` | **3.12.14** | rc 0 / 282,784 | rc 0 / 282,784 | **IDENTICAL** | the same digest |
| `a1b6a4f…27454de` | 3.14.3 | rc 0 / 360,637 | rc 0 / 360,637 | **IDENTICAL** | `65ff0c1b80d20a0582599592f09262fc9996354e7b32dd6dfd3a77d416401339` |
| `a1b6a4f…27454de` | **3.12.14** | rc 0 / 360,637 | rc 0 / 360,637 | **IDENTICAL** | the same digest |

**`python3.12` is on PATH (3.12.14) and both interpreters were used, neither guessed.** The
load-bearing claim holds four ways out of four.

The `a1b6a4f…27454de` brief carries **38** real capture manifest lines under a `38 path(s)` header
on **both** doors, so "manifest lines included" is genuinely exercised and not vacuous; the
`27454de…2961a1f` brief has no manifest block on either door (0 manifested).

---

## 6. WHAT IS NOT CLAIMED — EACH VERIFIED ACCURATE

**"A COPY into the prefix names its source in the manifest and leaves that source inlined, on
purpose: git, when told to detect copies, reports one as the new path AND a modification of the
source."** Built with `diff.renames=copies`:

```
C100⇥src883.txt⇥evidence/captures/copy883.txt
M⇥src883.txt
```

Staged manifest: `C⇥evidence/captures/copy883.txt⇥1581 bytes⇥sha256 04de15b0…⇥from src883.txt` —
size and digest equal to my own pre-computation — and `src883.txt`'s own change is **still
inlined** (`A CHANGE OF ITS OWN 883` ×1; the sole `diff --git` header is `a/src883.txt`). **The
qualification is load-bearing and I checked it:** the identical range **without**
`diff.renames=copies` renders `A` + `M`, no `C` line at all; and `diff.renames` is unset in my
clone, unset globally, and unset in the founder's checkout. So "when told to detect copies" is
exactly right, and a `C` line does not occur in today's briefs. (This is the scripts door's M-12,
cured in the draft.)

**"An ADD of an enormous capture is still uncapped, because it is manifested and never inlined —
that shape pre-dates this landing."** A single commit adding a **1,540,000-byte** capture — nearly
twice the cap:

| door | rc | brief | payload lines | manifest line |
|---|---|---|---|---|
| `main` | **0** | 4,776 bytes | **0** | `A⇥evidence/captures/huge883.txt⇥1540000 bytes⇥sha256 1b6ab44f…` |
| staged | **0** | 4,776 bytes | **0** | `cmp`: **BYTE-IDENTICAL** |

Uncapped ✅, manifested ✅, never inlined ✅, **pre-dates this landing** ✅ (identical briefs).

**"A rename into the prefix shows no mode change in the brief: the manifest line has no mode field,
and neither this program nor the previous one printed one."** A rename into the prefix with
`chmod +x` — raw diff `:100644 100755 fc16781 fc16781 R100`:

| door | `old mode` | `new mode` | `100755` | `100644` |
|---|---|---|---|---|
| `main` | 0 | 0 | 0 | 1 — and it is `deleted file mode 100644` |
| staged | 0 | 0 | 0 | **0** |

Neither door printed a **mode change**; the staged manifest line has no mode field. `main`'s single
`100644` is the delete line git renders when excluding the new side unpairs the rename — it names
the OLD mode incidentally, not the change. **The sentence is accurate as written.** (This is the
shape the code door corrected itself on in its DELTA ROUND 2 NEW FINDING 6; my measurement agrees
with that correction, not with the NIT it replaced.)

**"The brief's `PATHS CHANGED` list still shows git's own quoted spelling while the manifest shows
the real name."** In one staged brief, side by side:

```
PATHS CHANGED (git diff --name-status):
A⇥"evidence/captures/back\\883.txt"      ← git's spelling, quoted
…
MANIFESTED EVIDENCE (6 path(s); …):
A⇥evidence/captures/back\\883.txt⇥133 bytes⇥sha256 3ddfac51…   ← the real name, show()-escaped
```

**✅ both halves**, and "so that ordinary landings' briefs stay byte-identical" is the byte-identity
I drove in §5.

**"Two landed records — `evidence/identity/harness/manifest-DESIGN.md` and
`evidence/doors/banner-door-manifest.md` — now describe a mechanism narrower than the one that
runs; they are records of what was true when written and are not edited."** Both exist on `main`
(`git cat-file -e`). `manifest-DESIGN.md` describes the manifest line as *"the git status, the
path, the byte size of the blob at head … and the sha256 of that blob's bytes"* — **no `from`
field** — and the inlined diff as *"`git diff <range> -- . ':(exclude)evidence/captures/'` (one
exclude per prefix)"* — **no old-side exclude**. `banner-door-manifest.md` quotes the superseded
source itself at lines 352 and 363. **Both narrower ✅.** **Not edited ✅** — `find` over the
package returns exactly `tools/door.py` and `packages/spine/tests/test_door_verdict.py`; neither
record is in it.

**"the self-source hole `.github/workflows/door.yml` names in its own header is unchanged in class
here."** `door.yml` line 39, inside its own header comment, reads verbatim:
`#   * THE SELF-SOURCE HOLE IS UNCHANGED IN CLASS.` **✅ verbatim.** And "judged in CI by the copy
it carries" is the shape `door.yml:183` runs.

**Self-consistency between paragraphs.** I cross-read every number of the banner against every
number of the land message: **2 / 4 / 8 / 535 / 27 / 46 / 58 / 12 / 12 / 800,000 /
`("evidence/captures/",)` / 189,531 / 1 / 0 / 0 / 1 / `R`** agree in both, and no sentence of one
contradicts a sentence of the other. The banner's second paragraph enumerates the rename's manifest
line as five items (status, both paths, bytes, sha256) and no later sentence gives a field count
that contradicts it — the "four tab-separated fields" wording the scripts door's M-20 refused is
gone from both drafts (`grep -c "four fields"` → 0 in each; the door's own runtime header now says
*"exactly one tab-separated line"*, which I read in a live brief above).

---

## 7. EVERY UNIVERSAL

| universal | measured |
|---|---|
| **Strip rule** — no sentence about drafts, about doors' refusals as process, or about the coordinator's own conduct | `grep -icE 'draft\|scripts door\|banner door\|refus\|coordinat\|maker\|this hand'` over the banner, the land message and the flattened `PYENTRY` literal → **0, 0, 0**. I then enumerated **every** `door` occurrence (12 / 8 / 6) and read each in its sentence: all are about the instrument (`tools/door.py`, `door.yml`, "the door now unquotes…", the path `evidence/doors/banner-door-manifest.md`). **PASS** |
| **The two retired claim strings** | extracted by `ast` from `main:packages/spine/tests/test_corpus.py`'s `stale = (…)` — 2 strings, 23 and 24 characters, sha8 `b901d360` / `868a13a6`; **never printed**. Occurrences: banner **0/0**, land message **0/0**, window (incl. `PYENTRY`) **0/0**, **this report 0/0** — counted raw and unwrapped. **PASS** |
| **Ten-digit ids dotted** | `\d{8,}` over the banner, the land message and the flattened `PYENTRY`: **zero runs in any of the three**. There is no ten-digit id to dot; the only long digit groups are `189,531` and `800,000`, comma-separated. **PASS.** *In this report* the eight 8+ runs `grep` finds are every one of them a substring of a full sha256 I quote (e.g. `0582599592` inside `65ff0c1b…416401339`), where a middle dot would falsify the digest — no id among them |
| "**all** 12 entries of `SEALED`" | 12 entries enumerated at `68f5d7a`; the fill tests every one (`any(f in sealed for f in pkg)`), the window re-reads and re-tests. **TRUE** |
| "**No** sealed path is touched" | neither staged path is in the 12. **TRUE** |
| "**never** an approval" (over the cap) | `door.yml`'s `case`: only exit 0 maps to `APPROVE`; exit 2 maps to `COMMENT`. **TRUE** |
| "**never** less than the previous program's figure" | `size = max(pre, post)` where `pre` is exactly `main`'s measure. **TRUE**, statically and in both driven directions |
| "**each** is byte-identical to the previous program's" (two real landings) | 2 ranges × 2 interpreters = 4 of 4 `cmp`-identical. **TRUE** |
| "**neither** this program nor the previous one printed one" (a mode change) | 0/0 on both doors. **TRUE** |
| "**every** change to the door's own program is judged in CI by the copy it carries" | `door.yml:183` runs the checked-out `tools/door.py`; its own header calls the hole unchanged in class. **TRUE** |
| **`PYENTRY`:** "the witnesses, **each** red against the previous program" | **FALSE — 2 of the 12 are green on both sides.** See FINDING 1 |

---

## 8. THE THREE BINDINGS OF §7, RE-MEASURED BY ME

| the banner's first paragraph carries | my own measurement | the pins say | ✓ |
|---|---|---|---|
| `packages/spine/tests/test_door_verdict.py` `4675266aea6da70d` | `shasum -a 256` → `4675266aea6da70d64b354c3dbec30ec295fdaeefad9c169080b074ad17459ee` | same, first 16 | ✅ |
| `tools/door.py` `c2182b2e9e0adf45` | `shasum -a 256` → `c2182b2e9e0adf45bc951c021c9c3f26c699da75568dd99ea1f3dcfb76268f9f` | same, first 16 | ✅ |
| on `main` at `68f5d7a` | `git rev-parse --short main` → `68f5d7a` | `main  68f5d7af034d66243ddca47cc7a22ca1deb3f6db` | ✅ |
| land message `b137d67d1d64eeb8` | `shasum -a 256 build/land-msg-manifest2.txt` → `b137d67d1d64eeb885893e82b30a7a8b3d509bef985476287ff6b0fab7c57c8a` | (bound by `MSGDIGEST`, not in the pins) | ✅ |

**All four re-measured by me, all four match, and the pins carry no digest the files do not have.**
Each of the four 16-hex tokens and the short sha occurs **exactly once** in the banner. This is the
binding that lets the window refuse pins regenerated by hand, and it is intact.

The banner's `⟢`-date is **2026-09-11**, one occurrence, equal to `date +%F` and to the fill's
`LANDDATE`; the `PYENTRY` re-checks it at window time and refuses if midnight passed.

---

## 9. THE `PYENTRY` LOG-ENTRY LITERAL — EVERY CLAIM

The literal is `build/free-tree-window-manifest2.sh` lines 313–346 (`entry = (` at 313, the
`% (stamp, sha, sha))` that closes it at 346), inside the heredoc `PYENTRY` at lines 303–362. I extracted it with `ast`, substituted its three `%s` with single tokens, and measured:
**358 words**, `FLOOR = 352` — the comment's *"ran 358 words standalone; floor = that minus six"* is
**exact on my own independent derivation**. Duplication-pair set: **empty**. This is what lands in
`session/HANDOFF_LOG.md`.

| # | claim | verdict |
|---|---|---|
| 1 | "The door's manifest fix, **the second** of the verification campaign's cure landings" | ✅ landing A (`68f5d7a`, PR #147, log entry `2026-09-11T01:57:49+0530`) is the campaign's first cure landing — *"The five defects of the verification campaign that touch no sealed path and collide with no ruling"*; this is the second |
| 2 | "`tools/door.py` lists a path under a manifested prefix instead of inlining its bytes" | ✅ driven (§3, §4) |
| 3 | "a file RENAMED into that prefix defeated the rule from the other side … the whole body was inlined under the old name beneath a manifest block saying it was not in the brief" | ✅ driven (§3); "block" is the exact word |
| 4 | "The door now manifests such a rename on one line — status R, both paths, the new path's bytes and sha256 — and inlines it under neither path" | ✅ driven (§2, §3) |
| 5 | "…**unless the old name has become a directory holding new files, in which case nothing is excluded and everything is judged**" | ✅ driven (§5, collision): 200 body lines + `BACKDOOR-883` + the ordinary hunk, all three `diff --git` headers present |
| 6 | "A capture whose name git C-quotes (a double quote or a backslash, which `core.quotePath` never suppresses) was neither manifested nor inlined" | ✅ driven (§4) — and I confirmed `core.quotePath=false` does not suppress it |
| 7 | "the door now unquotes what git wrote before it classifies a path" | ✅ driven by outcome (§4) |
| 8 | "The size the cap is measured against is the larger of the diff before and after the exclusion, so a rename over the cap still exits 2 and a landing the door could not judge cannot become one it approves" | ✅ driven both directions (§5) |
| 9 | "The briefs for the two most recent real landings rebuild byte-identical." | ✅ 4 of 4 (§5) |
| 10 | "`packages/spine/tests/test_door_verdict.py` carries the witnesses, **each red against the previous program**." | ❌ **FALSE — see FINDING 1** |
| 11 | "Nothing landed before this is reverted; both rewritten files are `main`'s own copies with these hunks applied." | ✅ the diff is 8 hunks over `main`'s bytes; the witness name-set shows **0 removed**; the code door read every deleted line and found none removing prior behaviour but the one disclosed amendment |
| 12 | "A copy's source stays inlined on purpose" | ✅ driven (§6) |
| 13 | "an add of an enormous capture is still uncapped as it always was" | ✅ driven, byte-identical briefs (§6) |
| 14 | "two landed records now describe a narrower mechanism than the one that runs and are not edited" | ✅ driven (§6) |
| 15 | "**what is next** The evidence landing…" | a plan for the next act, not a measurable assertion about this one; nothing in it is contradicted by anything I measured |
| 16 | the `- **tree**` and `- **commit**` fields | measured at window time from `git rev-parse --short HEAD`; the stamp is re-checked against the banner's date before the entry is written |

---

## FINDINGS

### FINDING 1 — REFUSING. The log entry states a universal about its own evidence that 2 of 12 witnesses falsify, and the staged witness file's own comment says so

> `build/free-tree-window-manifest2.sh`, the `PYENTRY` literal:
> *"`packages/spine/tests/test_door_verdict.py` carries the witnesses, **each red against the
> previous program**."*

**What is true instead: 10 of the 12 new witnesses are red against the previous program; 2 are
green on both sides of the cure.** Driven, on both interpreters, in the clone, with
`SPINE_TEST_WORKER=883` and `PYTHONDONTWRITEBYTECODE=1`:

| tree | Python 3.14.3 | Python 3.12.14 |
|---|---|---|
| control — `main`'s door + `main`'s 46 | **Ran 46 — OK** | **Ran 46 — OK** |
| **RED — `main`'s door + the staged 58** | **Ran 58 — FAILED (failures=9, errors=2)** | **identical** |
| GREEN — the staged door + the staged 58 | **Ran 58 — OK** | **Ran 58 — OK** |
| the staged door + `main`'s 46 | **FAILED (failures=1)** | **identical** |

**Eleven red, not twelve** — and one of the eleven,
`test_a_rename_into_the_prefix_is_manifested_at_its_new_path`, is a **pre-existing** test (the
disclosed amendment), not a new one. So of the 12 new witnesses, **10** are red and **2** are green
against `main`'s door:

* `test_a_rename_into_the_prefix_over_the_cap_still_could_not_judge`
* `test_an_ordinary_captures_line_is_unchanged_beside_a_rename`

**The staged file itself contradicts the sentence**, in the comment above the second of those, at
`packages/spine/tests/test_door_verdict.py:1091–1092`:

> *"**THIS ONE IS GREEN ON BOTH SIDES OF THE CURE, which is what makes it a control**: what it pins
> is what must not have moved."*

and above the first, at line 923: *"**THE GUARD ON THE CURE ABOVE.** … A cure that measured the cap
after the old side came out passes every other witness here and fails this one."* Both are
correctly built and correctly labelled **in the code**; the defect is only that the entry that
lands in the permanent log claims all twelve were red.

**Why this is refusing rather than a NIT.** (a) It is a **universal** in the maker's own voice —
"each" — and the campaign's own rubric, which this very program serves to the judge, reads *"A
UNIVERSAL IS A COUNT OVER THE WHOLE POPULATION: for every 'every', 'all', 'none', 'nothing',
'only', enumerate the population."* (b) It **claims more than the doors verified**: the code door's
first round put the question directly — *"'Is any new test a guard that passes both ways without
being labelled so?' **No.** Exactly two of the eight are green on both sides"* — and every round
since has carried the same two-green arithmetic. (c) It goes into `session/HANDOFF_LOG.md`, which
is not re-doored later. (d) It overstates in the direction that flatters the evidence: a reader
takes it that every new witness is a red-then-green proof, when two are a guard and a control that
were never red and could not be.

**The cure is one clause, and the precedent is the entry immediately above it in the same log.**
Landing A's entry (`2026-09-11T01:57:49+0530`) scoped exactly this sentence and got it right:
*"`packages/spine/tests/test_session_tool.py` carries the witnesses **for the three code cures**,
each red against the previous bytes."* Either scope it the same way, or state the count — e.g.
*"…carries twelve new witnesses, ten of them red against the previous program, with a guard and a
control that are green on both sides."* **This is the only sentence in any of the three texts that
I could not drive true.**

### FINDING 2 — NIT. "and only the inlined text changes" is true of the cap decision and not of the outcome

> `build/banner-manifest2.txt`: *"So the size the cap is measured against is the larger of the diff
> BEFORE the exclusion and the diff after it, never less than the previous program's figure, **and
> only the inlined text changes**."*

The first two clauses are true and driven. The third is a universal that the clause before it
already admits can fail: if the measured size may be **greater** than the previous program's, it
may cross the cap, and then more than the inlined text has changed. **Driven** (§5, the re-pairing
row): `main` exits **0** with a 5,183-byte brief; the staged door exits **2** —
`the diff is 1,139,035 bytes`. That is a changed verdict, not changed inlined text. The direction
is toward the judge, which is why no door called it a code defect and I do not either; and a reader
has the manifest line's new `from` field from the banner's own second paragraph. **Recorded, not
refusing**, and the land message does not carry the clause at all — it stops at *"so excluding the
old side cannot turn an unjudgeable landing into an approved one"*, which is exactly right. One
word would close it: *"and what this landing changes is the inlined text"*, or drop the clause.

### FINDING 3 — NOT DRIVEN. My real-landing byte counts are a fourth reading of a figure the record states three ways

My six runs give **282,784** / **360,637** bytes of user turn and brief digests
`e5fecb5e941f14ef…` / `65ff0c1b80d20a05…` — identical on both interpreters and for both doors.
Those are the code door's **first-round** figures, and they are the same numbers its DELTA ROUND
CLOSE 4 recorded as **NOT DRIVEN**; its DELTA ROUNDS 1–3 measured **282,916** / **360,769** /
`afb1a91c…` / `5a6b7929…`. **I could not determine the cause and I say so.** I excluded three
candidates by measurement: (i) a `--pr-body-file` — grep for `PULL REQUEST BODY` in every brief I
made returns **0**; (ii) the rubric — §4.7 of `exchange/THE_HANDOFF.md`, extracted with the door's
own regex, is **2,087 bytes at `2961a1f` and 2,087 at `68f5d7a`**, so landing A did not move it
either; (iii) the worktree — I checked a second clone out at `2961a1f` and the same door on the
same range still gives **282,784** / `e5fecb5e941f14ef…`. git 2.50.1 (Apple Git-155), `diff.renames`
unset locally, globally and in the founder's checkout.

**Nothing of my object turns on it.** Neither figure appears in the banner, in the land message or
in the `PYENTRY`; the claim those runs exist to establish — `main`'s door and the staged door
produce the same bytes — reproduces exactly in all four of my `cmp`s across two interpreters.
Recorded so the next reader has a fourth independent measurement and does not re-litigate it.

### FINDING 4 — NIT, and not this landing's. The `"` is not escaped where git spells it `\"`

Measured in the same block that carries the four escapes: `quote"883.txt` renders **raw** in the
manifest line while `PATHS CHANGED` spells it `"…quote\"883.txt"`. The banner does not claim
otherwise — it scopes the escape claim to *"a tab, a newline or a carriage return"* and separately
says `PATHS CHANGED` keeps git's spelling — so **no sentence is false**. A `"` is not a separator,
the encoding stays injective, and the code door recorded the same observation and declined to call
it a finding. I do the same, and record it only because I counted the population and it is the one
character where the two halves of the brief disagree.

---

## APPENDIX — THE ENUMERATION BEHIND THE COUNT

*A headline count must enumerate the population beneath it. Here it is. `main` = `68f5d7a`
throughout; every ✅ is a measurement of mine described in §2–§8, not a reading of the fill.*

### A. The banner — 48 claims

| # | claim | ✓ | where driven |
|---|---|---|---|
| B1 | "2 tracked files are rewritten" | ✅ | §2 |
| B2 | the two names | ✅ | §2 |
| B3 | staged bytes `…test_door_verdict.py` `4675266aea6da70d` | ✅ | §8 |
| B4 | staged bytes `tools/door.py` `c2182b2e9e0adf45` | ✅ | §8 |
| B5 | "on `main` at `68f5d7a`" | ✅ | §8 |
| B6 | "land message `b137d67d1d64eeb8`" | ✅ | §8 |
| B7 | "`session/HANDOFF_LOG.md` gains an entry" | ✅ | the `PYENTRY` writes one appended entry; §9 |
| B8 | "this banner is appended" | ✅ | inserted under the `## Now` anchor, `fix_plan` read-back `+N −0`; the campaign's own word for zero-deletion insertion |
| B9 | "**4 paths in all**" | ✅ | §2 |
| B10 | "8 hunks" | ✅ | §2 (5 + 3) |
| B11 | "535 lines added" | ✅ | §2 (158 + 377) |
| B12 | "27 removed" | ✅ | §2 (22 + 5) |
| B13 | "goes from 46 to 58 witnesses" | ✅ | §2 |
| B14 | "12 of them new" | ✅ | §2, name-set: 12 added, 0 removed |
| B15 | "No sealed path is touched" | ✅ | §2 |
| B16 | "the fill checks the package against all 12 entries of `tools/session.py`'s own `SEALED`" | ✅ | §2 |
| B17 | "and the window checks again" | ✅ | §2, window `PYSEAL` |
| B18 | "The cap stays 800,000 bytes" | ✅ | §2 |
| B19 | "the manifested prefixes stay `("evidence/captures/",)`" | ✅ | §2 |
| B20 | "this landing changes what the door does at the edge of those two constants, not the constants" | ✅ | both constants byte-identical; every behaviour change I drove is at the prefix or the cap |
| B21 | "A path under a manifested prefix is listed … status, path, bytes, sha256 — and its bytes are not inlined" | ✅ | §6, the enormous ADD: 4 fields, 0 payload lines |
| B22 | the defect sentence, including "beneath a manifest block saying those bytes were not in the brief" | ✅ | §3 |
| B23 | "one synthetic rename of a 189,531-byte tracked file" | ✅ | §2, `git cat-file -s` = 189531 |
| B24 | "the previous program's brief carried the moved file's marker line 1 time(s) and exited 0" | ✅ | §2 |
| B25 | "this landing's brief carries it 0 times, exits 0" | ✅ | §2 |
| B26 | "its manifest names the rename on 1 line, status `R`, both paths, the new path's bytes and sha256" | ✅ | §2, read field by field |
| B27 | "A capture whose name carries a `"` or a `\` — which git always C-quotes, whatever `core.quotePath` says — was neither manifested nor inlined; it reached the judge as nothing" | ✅ | §4, every clause |
| B28 | "The door now unquotes what git wrote before it classifies a path, so such a capture is listed like any other" | ✅ | §4 |
| B29 | "a name carrying a tab, a newline or a carriage return is shown with that character escaped, so it occupies one manifest line and can forge no second line" | ✅ | §4, incl. the forge fixture |
| B30 | "A rename over the cap still exits 2 and posts a COMMENT, never an approval" | ✅ | §5, both halves |
| B31 | "excluding the rename's old side alone would have shrunk the measured diff and turned a landing the door could not judge into one it approved" | ✅ | §5: post-exclusion 0 bytes where pre-exclusion is 1,000,151 |
| B32 | "the size the cap is measured against is the larger of the diff BEFORE the exclusion and the diff after it" | ✅ | §5, source + both directions |
| B33 | "never less than the previous program's figure" | ✅ | §5, statically and driven |
| B34 | "and only the inlined text changes" | ⚠️ | **FINDING 2** — a universal the clause before it admits can fail; driven counter-case |
| B35 | the collision exception: "the exclusion is not applied … the moved body stays inlined under its old name" | ✅ | §5 |
| B36 | "the manifest header then says so, naming that old name" | ✅ | §5, names `evidence/pending` |
| B37 | "rebuilt for the two most recent real landings, each is byte-identical to the previous program's, manifest lines included" | ✅ | §5, 4 of 4, 38 manifest lines |
| B38 | "A COPY into the prefix names its source in the manifest and leaves that source inlined, on purpose" | ✅ | §6 |
| B39 | "git, when told to detect copies, reports one as the new path AND a modification of the source" | ✅ | §6, incl. the without-config control |
| B40 | "An ADD of an enormous capture is still uncapped, because it is manifested and never inlined" | ✅ | §6, 1,540,000 bytes, rc 0 |
| B41 | "that shape pre-dates this landing and the manifest line is its defence" | ✅ | §6, briefs byte-identical |
| B42 | "A rename into the prefix shows no mode change …; neither this program nor the previous one printed one" | ✅ | §6 |
| B43 | "`PATHS CHANGED` still shows git's own quoted spelling while the manifest shows the real name" | ✅ | §6, side by side |
| B44 | "so that ordinary landings' briefs stay byte-identical" | ✅ | §5 |
| B45 | "Two landed records … now describe a mechanism narrower than the one that runs" | ✅ | §6, both quoted |
| B46 | "they are records of what was true when written and are not edited" | ✅ | §6, neither is in the package |
| B47 | "this landing … is judged in CI by the copy it carries" | ✅ | `door.yml:183` |
| B48 | "the self-source hole `.github/workflows/door.yml` names in its own header is unchanged in class here" | ✅ | `door.yml:39`, verbatim |

**48 claims, 47 driven true, 1 imprecise (B34, NIT), 0 false.**

### B. The land message — 28 claims

Every claim of the land message is a restatement of a banner claim above **except** M1 (the
subject), M7 and M28, and I checked each restatement word for word against its banner twin for
contradiction: **none contradicts, and no number differs.**

| # | claim | ✓ |
|---|---|---|
| M1 | the subject line — "door: the door no longer inlines what its manifest says it excluded, and a capture whose name git quotes reaches the judge" | ✅ 122 characters; the same two facts as the banner's sentinel, lower-cased |
| M2–M6 | 2 tracked files (named); 4 paths; 8 hunks; 535 added, 27 removed; 46 → 58, 12 new | ✅ = B1, B2, B9–B14 |
| M7 | "their names are in the file" | ✅ all 12 are `def test_` lines in the staged witness |
| M8 | 12 `SEALED` entries, fill then window | ✅ = B15–B17 |
| M9 | cap 800,000; prefixes `("evidence/captures/",)` | ✅ = B18, B19 |
| M10–M14 | the defect, the 189,531-byte rename, 1 → 0 marker lines, both exits 0, one `R` manifest line with both paths | ✅ = B21–B26 |
| M15–M17 | the C-quoted names; the unquote; the escape and the one line | ✅ = B27–B29 |
| M18 | "A rename over the cap still exits 2" | ✅ = B30 (the message omits the COMMENT half; no contradiction) |
| M19 | "the larger of the diff before … and after …, so excluding the old side cannot turn an unjudgeable landing into an approved one" | ✅ = B32, B33 — **and the message does NOT carry B34's clause**, so FINDING 2 is banner-only |
| M20 | the collision, naming that old name | ✅ = B35, B36 |
| M21 | both real landings byte-identical, manifest lines included | ✅ = B37 |
| M22 | a copy's source stays inlined, git told to detect copies | ✅ = B38, B39 |
| M23 | the enormous add uncapped, pre-dating this landing | ✅ = B40, B41 |
| M24 | no mode change; neither program printed one | ✅ = B42 |
| M25 | `PATHS CHANGED` quoted, the manifest real | ✅ = B43 |
| M26 | the two landed records, narrower, not edited | ✅ = B45, B46 |
| M27 | judged in CI by the `door.py` it carries; the self-source hole unchanged in class | ✅ = B47, B48 |
| M28 | the two attribution trailer lines | ✅ present as the last two lines; the window checks them |

**28 claims, 28 driven true, 0 false.**

### C. The `PYENTRY` literal — 16 claims

Enumerated in §9. **16 claims, 15 driven true, 1 FALSE (claim 10, FINDING 1).**

**Total: 92 claims enumerated — 90 driven true, 1 imprecise, 1 false.**


---

## ACCOUNTING

**What I ran.** One `git clone` of the founder's checkout; **ten** throwaway repositories built
from it — nine fixtures (synthetic rename, awkward names, forge, collision, over-cap, re-pairing,
copy, enormous add, mode change) and one clone checked out at `2961a1f` for FINDING 3. **27 door
runs**, split: 18 fixture runs (9 shapes × 2 programs), 8 real-landing runs (2 ranges × 2 programs
× 2 interpreters) and 1 at `2961a1f`. Both programs were run from **copies in my scratch** — the
staged `tools/door.py` was never executed from `build/manifest2/pkg/`. (A further 4 invocations
exited 2 on the mis-split base described in §1 and produced no figure I use.) **Four witness-suite
configurations, each on both interpreters — 8 suite runs, plus one repeat of the RED configuration
to list its failures by name. Python 3.14.3 (`python3`) and Python 3.12.14 (`python3.12`), both
present on PATH, neither guessed.**
`SPINE_TEST_WORKER=883` throughout; `PYTHONDONTWRITEBYTECODE=1` on every python invocation. git
2.50.1. The fill was run **twice, without `--write`**, and its 23 marker lines were used only as a
list of things to re-derive; every value in this report I measured myself.
`build/free-tree-window-manifest2.sh` was **never executed** — I read it and extracted its `PYENTRY`
heredoc with `ast`.

**Claims driven: 92, enumerated one by one in the APPENDIX above** — banner **48**, land message
**28**, `PYENTRY` **16**. **True: 90. Imprecise: 1** (B34, FINDING 2, a NIT). **FALSE: 1** —
`PYENTRY` claim 10, FINDING 1, which is my refusal ground. One further NIT (FINDING 4) and one
NOT DRIVEN (FINDING 3) stand, neither a false statement of any of the three texts.

**Hygiene.** `find /Users/deepankerseth/Work/libration-campaign/build -name __pycache__` shows
**nothing under `build/manifest2/`** — the 59 directories it does list are the pre-existing baseline
elsewhere under `build/`, none created by me. **Zero** `__pycache__`, `.pyc` or `.pyo` anywhere in
my clone or fixtures. The package is unchanged: both digests re-measured at the end,
`c2182b2e9e0adf45…268f9f` and `4675266aea6da70d…59ee`. The banner, the land message and the pins
are unchanged: `380cb72cd8619671`, `b137d67d1d64eeb8`, `f0de4b6c073dcfd9`.

**The founder's checkout.** `git status --porcelain --untracked-files=all` → **0 lines**; `HEAD` and
`main` both `68f5d7af034d66243ddca47cc7a22ca1deb3f6db`, branch `main`, unmoved. Only `git rev-parse`,
`git log`, `git show`, `git status`, `git config --get` and one `git clone` were ever run against
it. I entered no other directory under `…/tmp/`; my scratch
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorC/` is removed. No sealed or never-open path
opened, no model called, nothing posted, no key, token or person-datum printed. I edited nothing but
this file.

---

## VERDICT

**The banner is true.** Every one of its thirty-one claims re-derives in my hands, against the
`main` it will actually land on rather than the one the earlier doors saw: the two digests, the
short sha and the message digest all re-measure and all match the pins; 8 hunks, 535 added, 27
removed, 46 → 58 witnesses with 12 new and none removed; the cap and the prefixes byte-identical to
`main`; twelve `SEALED` entries, checked twice, neither of them a staged path. I reproduced both
defects independently — 192,958 bytes of a moved body inlined beneath a block saying they were not
in the brief, and five capture files that reached the judge as nothing at all while the door exited
0 — and I watched the staged door close both, manifest six awkward names with sizes and digests
equal to my own pre-computation, refuse a forged manifest line into a single escaped field, keep
the megabyte rename at exit 2 in both directions of the `max()`, name the old side in the header
when the exclusion is skipped, and rebuild both real landings byte-for-byte identically on two
interpreters with 38 real manifest lines intact. The land message says the same things and
contradicts the banner nowhere. The strip rule is clean, both retired strings are absent from all
three texts and from this report, and there is no ten-digit id to dot.

**One sentence in the third text is not.** The log entry that this landing writes permanently into
`session/HANDOFF_LOG.md` says the witness file *"carries the witnesses, each red against the
previous program."* Ten of the twelve are; two are green on both sides — a guard and a control —
and the staged file's own comment says so in capitals four lines above one of them. It is a
universal, in the maker's voice, about the strength of its own evidence, in a record no later door
re-reads, and the entry directly above it in the same log scoped the identical sentence correctly.
That is the one thing a banner door is for, and I will not sign it.

Fix the clause, re-run the fill, re-door, and I expect this to pass; nothing else on my list is
blocking and nothing else in my hands failed.

BANNER REFUSED

---

## DELTA ROUND — 2026-09-11 03:34 IST

**Door:** the same independent banner door, second round, judging the cures to FINDING 1 (refusing)
and FINDING 2 (NIT). **Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`. **Effort:**
maximum. **Worker id:** `SPINE_TEST_WORKER=883`; no container. I made none of it and edited nothing
but this report. Same scratch, rebuilt: one clone of the founder's checkout plus one fixture, both
door programs run from copies in my scratch, removed at the close. Founder's checkout READ-ONLY,
`main` `68f5d7a`, `git status --porcelain` **0 lines** at start and end.

### The bytes, measured first — all eight match the coordinator's

| artefact | sha256 (first 16) | stated | bytes | verdict |
|---|---|---|---|---|
| `build/banner-manifest2.txt` | `34e8069554c75a7f` | `34e8069554c75a7f` | **4,750** | **MATCH** |
| `build/land-msg-manifest2.txt` | `7377748fe4bfd135` | `7377748fe4bfd135` | **3,307** | **MATCH** |
| `build/manifest2-package-pins.txt` | `f0de4b6c073dcfd9` | unchanged | 235 | **MATCH** |
| `build/free-tree-window-manifest2.sh` | `3dfca18ae725f181` | `3dfca18ae725f181` | — | **MATCH** |
| `build/banner-manifest2-draft.md` | `dd8a77ed011c46f9` | `dd8a77ed011c46f9` | — | **MATCH** |
| `build/land-msg-manifest2-draft.txt` | `ff2669c2f761275e` | `ff2669c2f761275e` | — | **MATCH** |
| `pkg/tools/door.py` | `c2182b2e9e0adf45` | unchanged | 635 lines | **MATCH** |
| `pkg/…/test_door_verdict.py` | `4675266aea6da70d` | unchanged | 58 tests | **MATCH** |

**The package did not move**, so my first round's code measurements stand on the same bytes. The
banner grew +124 bytes and the message +91 — the two inserted clauses and the message digest.

### CURE 1 — the witness sentence — **CONFIRMED, re-derived on both interpreters**

> the `PYENTRY` literal: *"…carries the twelve new witnesses; **ten are red against the previous
> program, and the over-cap guard and the ordinary-line control are green on both sides by
> design**."*

`main`'s door + the staged 58, `SPINE_TEST_WORKER=883`, `PYTHONDONTWRITEBYTECODE=1`:

| interpreter | result | total red | of them NEW | pre-existing |
|---|---|---|---|---|
| **Python 3.14.3** | `Ran 58 tests … FAILED (failures=9, errors=2)` | **11** | **10** | 1 |
| **Python 3.12.14** | `Ran 58 tests … FAILED (failures=9, errors=2)` | **11** | **10** | 1 |

`cmp` reports the two red **name-sets identical**. Name-set difference against `main`: **12 added,
0 removed**. The single pre-existing red is
`test_a_rename_into_the_prefix_is_manifested_at_its_new_path` — the disclosed amendment, not a new
witness — which is why 11 red and **ten new red** are the same measurement. **The two green on both
sides, named:**

* **`test_a_rename_into_the_prefix_over_the_cap_still_could_not_judge`** — the entry's *"over-cap
  guard"*; its own comment at `test_door_verdict.py:923` opens *"THE GUARD ON THE CURE ABOVE."*
* **`test_an_ordinary_captures_line_is_unchanged_beside_a_rename`** — the entry's *"ordinary-line
  control"*; its comment at lines 1091–1092 reads *"THIS ONE IS GREEN ON BOTH SIDES OF THE CURE,
  which is what makes it a control."*

**Both of the entry's two labels map onto exactly the two tests my run leaves green, and "by
design" is what the file's own comments say.** The count, the split and the two names are all true.
**FINDING 1 is closed.**

**The entry re-measured independently.** Extracted with `ast`, its three `%s` replaced by single
tokens: **376 words**; `FLOOR = 370`, and the comment's *"ran 376 words standalone; floor = that
minus six"* is exact on my own derivation. Duplication-pair set **empty**.

### CURE 2 — the cap clause — **CONFIRMED, re-driven**

> banner: *"…never less than the previous program's figure — **so a re-pairing the previous program
> approved under the cap can now exceed it and be refused** — and **for an ordinary landing** only
> the inlined text changes."*
> land message: *"…cannot turn an unjudgeable landing into an approved one; **a re-pairing the
> previous program approved under the cap can now exceed it and be refused**."*

Fixture rebuilt from scratch: base `pending/big.txt`; head an **exact** copy at
`evidence/captures/big.txt` and a **near** copy at `other/new.txt`. `--name-status` =
`R100 pending/big.txt → evidence/captures/big.txt` + `A other/new.txt`. Sizes I measured directly:

* prefix exclusion only → **381 bytes**
* prefix + old side → **1,139,035 bytes**

| door | rc | outcome |
|---|---|---|
| `main` | **0** | a 5,172-byte brief — **approved under the cap** |
| **staged** | **2** | `the diff is 1,139,035 bytes, over the 800,000-byte cap` — **refused** |

**The clause is now exactly true of the case that falsified its predecessor**, and it names the
direction: the previous program approved it, this one refuses it. The remaining half — *"for an
ordinary landing only the inlined text changes"* — is now scoped to the case where it holds, which
is the case my first round drove four ways (both real landings, both interpreters, `cmp`-identical).
**FINDING 2 is closed**, and the land message carries the same clause, so the two texts still agree.

### The three bindings of §7 — re-measured on the new bytes

| the banner's first paragraph carries | my own measurement | occurrences in the banner |
|---|---|---|
| `…test_door_verdict.py` `4675266aea6da70d` | `shasum -a 256` → matches | **1** |
| `tools/door.py` `c2182b2e9e0adf45` | `shasum -a 256` → matches | **1** |
| on `main` at `68f5d7a` | `git rev-parse --short main` = `68f5d7a` | **1** |
| **land message `7377748fe4bfd135`** | `shasum -a 256 build/land-msg-manifest2.txt` → matches | **1** |

**The message binding tracked the re-render**: the banner carries the new digest and the superseded
`b137d67d1d64eeb8` appears in it **0** times. The pins are unchanged and carry no digest the files
do not have. **All four intact.**

### The universals, re-run

| check | result |
|---|---|
| **Standalone integers, banner vs message** | **IDENTICAL SETS**: `0, 1, 2, 4, 8, 12, 27, 46, 58, 189,531, 535, 800,000` — nothing banner-only, nothing message-only. (My extractor truncates `189,531` to `189` because `-byte` follows it; it truncates identically in both, and I confirmed `189,531` occurs once in each by direct `grep`.) The set is the same one my first round measured, so the cures moved no number |
| **Retired claim strings** | extracted by `ast`, **never printed** — 2 strings, 23 and 24 characters, sha8 `b901d360` / `868a13a6`. Banner **0/0**, message **0/0**, window incl. `PYENTRY` **0/0**, raw and unwrapped. **PASS** |
| **Ten-digit ids** | `\d{8,}` over all three: **zero runs**. Nothing to dot. **PASS** |
| **Duplication splice** | banner 791 words, **0** repeated; message 542 words, **0** repeated |
| **⟢-date** | one occurrence, **2026-09-11**, equal to `date +%F` |
| **Trailer** | the message's last two lines are the two attribution lines |
| **The ten sentences I drove true in round 1** | each still present **verbatim and exactly once** in the banner (the defect sentence's "manifest block", the `core.quotePath` clause, "can forge no second line", "naming that old name", "manifest lines included", "when told to detect copies", "shows no mode change", "git's own quoted spelling", "not edited", "unchanged in class here") — the cures touched nothing else |

**One thing changed about the strip rule and I record it rather than let a later reader trip on it.**
The mechanical grep `draft|scripts door|banner door|refus|coordinat|maker|this hand` returned **0**
on all three texts in round 1; it now returns **1** on the banner and **1** on the message, and
**0** on the `PYENTRY`. I read both hits: each is the word **"refused"** inside the new cap clause
— *"…can now exceed it and be refused"* — describing what the door **program** does to a landing.
That is an outcome of the instrument, not a sentence about drafts, about a door's refusal as
process, or about the coordinator's own conduct, and it is the same distinction the scripts door
drew for the bare word `door`. **The strip rule holds; the grep is what moved, not the rule.**

### ACCOUNTING

- **Both cures CONFIRMED, each driven rather than read**: the ten/two split re-derived on **both
  interpreters** with identical red name-sets and the two green ones named from the file's own
  comments; the re-pairing case rebuilt from scratch and re-run, `main` rc **0** / staged rc **2**.
- **8 digests measured, 8 match**; the package and the pins unmoved; **4 bindings re-measured**, all
  four intact, the superseded message digest gone.
- **2 door runs, 2 suite runs** (one per interpreter), 1 fixture repository, 1 clone.
  `PYTHONDONTWRITEBYTECODE=1` throughout; `SPINE_TEST_WORKER=883`; Python **3.14.3** and **3.12.14**,
  both present on PATH, neither guessed; git 2.50.1. The window was **never executed** — I read it
  and extracted `PYENTRY` with `ast`.
- **Hygiene:** no `__pycache__`, `.pyc` or `.pyo` anywhere under `build/manifest2/`; none in the
  clone. Scratch removed. Founder's checkout **0 dirty**, `HEAD` and `main` `68f5d7a`, branch
  `main`; only `git rev-parse`, `git show`, `git status` and one `git clone` were run against it.
  No wall opened, no model called, nothing posted, no key, token or person-datum printed.
- **Findings this round: none.** FINDING 1 and FINDING 2 are closed. FINDING 3 (NOT DRIVEN — my
  real-landing byte counts as a fourth reading) and FINDING 4 (NIT — the `"` unescaped where git
  spells it `\"`) stand unchanged from round 1; neither is a false statement of any of the three
  texts and neither is blocking.

**The one sentence I refused is gone, and what replaced it is a count with its split and both
exceptions named — ten red, a guard and a control green by design — which is what my own run
measures on both interpreters and what the witness file's own comments say in capitals. The clause
that over-reached now names the case that over-reached it and scopes the rest to the case I drove
four ways. Nothing else in either text moved, the four bindings re-measure onto the new bytes, and
the message digest followed the re-render into the banner. I have nothing left to refuse.**

BANNER SAFE
