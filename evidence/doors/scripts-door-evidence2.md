# SCRIPTS DOOR — the EVIDENCE landing (B1), ceremony tooling

**Door:** independent scripts door. **Model:** Claude Opus 5 (1M context) —
`claude-opus-5[1m]`. **Effort:** maximum. **Worker id:** `SPINE_TEST_WORKER=803`.
**Driven:** 2026-09-10, against four fresh clones of `main` at `2961a1f` under
`/tmp/sd803/`, with a scratch copy of every input.

**I did not make this and I did not judge the package; I judged the tooling.**

## THE OBJECTS, IDENTIFIED

| object | lines | sha256 (first 8) |
|---|---|---|
| `build/fill-banner-evidence.py` | 317 | `9c0829b8` |
| `build/free-tree-window-evidence2.sh` | 722 | `552496ca` |
| `build/free-tree-window-ceremony.sh` (the shared `PYDOORS` source) | 329 | `8d18b770` |
| `build/free-tree-window-proof.sh` (the `PYCAPS` the maker did **not** copy clean) | 295 | `65e9784d` |

Draft filenames confirmed from the fill's own constants, lines 28 and 30:
`build/banner-evidence-draft.md` and `build/land-msg-evidence-draft.txt`.
Outputs: `build/banner-evidence2.txt`, `build/land-msg-evidence2.txt`,
`build/evidence2-package-pins.txt`, doored snapshot
`build/banner-evidence2-as-doored.txt`.

**None of the four output files existed in the real `build/` when I opened, and none
exists there now.** Every run of mine was against `/tmp/sd803/campaign/`, a copy of
the tooling whose only difference from the originals is the `W` line (verified: a
`diff` after substituting the path back is empty for both scripts). The founder's
checkout is clean at `2961a1f`; I re-checked at the close.

---

## VERDICT IN ONE PARAGRAPH

The happy path is right, three times over, and every number the brief named
reproduces: **rc = 0, 44 dirty, `fix_plan +98 −0`, 451 words against a floor of 445,
doors README 52, captures README 37.** Both captures-generator claims reproduce
exactly, including the `numstat 4 38` and the two restored captures. Every one of the
25 markers re-derives; **no marker is wrong.** Both appends are byte-prefix appends of
`main`'s bytes, proven on the staged copy and again in the landed tree. Thirty
refusals driven, every PHASE-1 one leaving the tree byte-identical. **But three
things do not hold, all in the same four-line region of PHASE 2, and all of the one
class this restructure exists to eliminate: an input PHASE 1 never proves, a
temporary the trap never removes, and a provenance name PHASE 1 never reads. Each
produces a tree with 42 paths written and no `REFUSE:` line.** Two are one-line
fixes. **SCRIPTS REFUSED**, with the cure list in §9.

---

## §1 — THE EXIT-SITE CENSUS I MEASURED

**69 termination sites** in `free-tree-window-evidence2.sh` — the maker's **68
`REFUSE:` sites plus the `: "${SHA:?…}"` at line 45**, which aborts the script and
which I count. The phase split is the maker's, exactly:

| phase | sites | mine | maker |
|---|---|---|---|
| before PHASE 1 (`${SHA:?}`) | line 45 | 1 | not counted |
| PHASE 1 (lines 57–547) | 43 shell/py + 18 in the validation loop, PYANCHOR and PY2 | **61** | 61 |
| PHASE 2 (lines 549–688) | lines 628, 647 — both inside `PYCAPS` | **2** | 2 |
| PHASE 3 (lines 690–723) | lines 694, 705, 710, 714, 717 | **5** | 5 |

The shared `PYDOORS` block, sed-extracted at run time from another file, carries
**seven** more `sys.exit` sites plus two `str.index` calls that raise rather than
refuse. **Nine write-phase refusals in all** — the maker's count.

**Every one of the nine is genuinely pre-proven by `PYANCHOR` against the untouched
tree.** The brief asked for three; I drove **eight**, each by breaking the
pre-condition on the tree, committing it so the tree stayed clean, re-filling and
re-dooring against that clone so the pins were legitimate, and running the window.
Tree hash taken before and after each:

| # | pre-condition broken | window refuses at | tree |
|---|---|---|---|
| W1 | `## Counted here, with the definitions` reworded | PHASE 1, line 433 | **byte-identical** |
| W2 | captures README whole-directory sentence reworded | PHASE 1, line 463 | **byte-identical** |
| W3 | `captures/land-capture-` rows stripped from `manifest.tsv` | PHASE 1, line 468 | **byte-identical** |
| W4 | an undeclared door file already landed | PHASE 1, line 448 | **byte-identical** |
| W4b | a **declared** but unplaceable door name | PHASE 1, line 458 | **byte-identical** |
| W5 | `**50** lines, one per door file` reworded | PHASE 1, line 428 | **byte-identical** |
| W6 | the `- **cold exams**` kind bullet renamed | PHASE 1, line 436 | **byte-identical** |
| W7 | `called a *door*.` duplicated | PHASE 1, line 433 | **byte-identical** |
| W8 | `## Now` duplicated in `fix_plan.md` | PHASE 1, line 418 | **byte-identical** |

W8 covers the banner insertion's own `s.index(anchor)` at line 582, a tenth
write-phase raise the maker's table names in prose. The control — the same clone
unmutated, re-filled and re-doored — lands cleanly.

**Where the pre-proof does not reach: `PROV_DOOR` (finding F-C, §8).**

---

## §2 — THE CAPTURES-README GENERATOR: BOTH CLAIMS REPRODUCED

Both generators sed-extracted from their own scripts and run on my own clones of
`main` at `2961a1f` with the package copied in, exactly as the window would.

### 2a. The proof window's `PYCAPS`, run unmodified — **it refuses, and its own output is why**

```
REFUSE: the captures README's whole-directory sentence matched 0 times, not once
```
rc = 1, README untouched. Its anchor is `…and \d+ others\.\*\*` — with the period —
and `main` today carries `…and 90 others** — 51 when the migration landed, …`
**without** it, because that generator's own replacement wrote it that way on the
landing before this one. It has already written itself out of its own reach.

### 2b. The same block, with the one character restored so it can run — **34 rows deleted**

I restored the single `.` its regex needs and re-ran it. Snapshots taken either side
of the run:

| | measured |
|---|---|
| landed table rows before | **34** |
| landed table rows after | **1** |
| rows lost | **34** |
| numstat (before → after) | **`4 38`** — the maker's exact figure |
| the sentence it then wrote | `…and 91 others**` — **again without the period** |

The 34 lost rows are the whole landed table: `land-capture-arch*` (16),
`land-capture-evidence*` (9), `land-capture-vault*` (3), `ceremony` (2), and
`cursor`, `door`, `manifest`, `model`. Its own prose says the section is over the
files *"NOT among the 43 the migration moved"*; its code subtracts everything
tracked at `HEAD`. Those agree only on a landing that carries the whole backlog at
once.

### 2c. The maker's `PYCAPS` — **37 rows, nothing lost, and idempotent**

```
-- captures README: 3 replay record(s) named
-- captures README: whole-directory sentence re-derived (92 files);
   section over 37 added captures (25 GREEN, 7 RED, 5 no RESULT)
```

| | measured |
|---|---|
| rows before → after | **34 → 37** |
| rows **lost** | **0** (`comm -23` of the two row sets is empty) |
| rows gained | 3: `land-capture-ruling.txt` (this landing's) and the two restored |
| numstat | **`7 3`** — the maker's exact figure |
| second run, byte-for-byte | **identical — idempotent** (the proof version is not) |

**The two restored captures are real files on `main`,** and the arithmetic closes:

| file | on `main` | bytes | in `manifest.tsv` | in the landed table |
|---|---|---|---|---|
| `land-capture-evidence-5.KILLED-LOW-MEMORY.txt` | **tracked** | 57,445 | **no** | **no** |
| `land-capture-evidence-6.txt` | **tracked** | 71,690 | **no** | **no** |

79 `land-capture-*.txt` on `main` − 43 `captures/land-capture-` rows in
`manifest.tsv` = 36, + 1 staged = **37.** Both had fallen between the migration's
manifest and the section's own table; the manifest-derived population picks them up.

**Both of the maker's claims are true as stated,** with the one clarification that
2a and 2b cannot be the same run: the generator refuses before it writes, so the
34→1 deletion is only reachable once the period is restored. The maker's report
presents them as two separate failures of the same block, which is what they are.

---

## §3 — THE DOORS README GENERATOR

Driven on a landed tree (clone3, window rc = 0):

- `-- doors README re-derived: 52 files, 25 door / 10 coordinator / 17 unestablished`
- kind table: `18 + 20 + 6 + 1 + 4 + 3 = **52**`; headline `**52 files, measured
  2026-09-10.**`; line-count sentence `**52** lines … the same 52`; `Six kinds are
  here:`; and `ls evidence/doors/*.md | grep -vc README` = **52**. Every one agrees.
- **It refuses nothing.** All four backlog reports place under the shared prefix
  rules and are declared: `banner-door-ruling.md` → banner doors,
  `records-door-146.md` → records doors, `code-door-ruling.md` → code doors,
  `scripts-door-phase2.md` → scripts doors.
- **The two the maker moved out to `build/evidence3/` appear nowhere in the derived
  README** — `grep -c code-door-ruling` = 0, `grep -c scripts-door-phase2` = 0 — and
  neither file is in the tree. The two that land appear once each.
- numstat on the doors README: `6 6`. Re-running `PYDOORS` on the landed tree
  reproduces it byte-for-byte: **idempotent.**

---

## §4 — THE TWO APPENDS, PROVEN BY BYTE PREFIX

Not by a deletion count. `head -c <main bytes>` of the staged copy compared with
`git show main:<path>`:

| path | main | staged | appended | prefix |
|---|---|---|---|---|
| `evidence/identity/harness/research/probe-best-after-ci.md` | 2,545 B | 6,121 B | **+3,576 B / 46 lines** | **identical ✓** |
| `evals/records/door-d132-2026-08-26.md` | 8,012 B | 12,104 B | **+4,092 B / 68 lines** | **identical ✓** |

Driven again on the landed tree after the happy path: both still `main`'s bytes plus
an append.

### The probe addendum's marked redaction — the maker's claim, re-driven

Claim: the landed and campaign copies are equal after removing every blockquote line
and dotting both ten-digit ids, **and nothing else differs**.

```
strip_blockquotes(landed) == strip_blockquotes(campaign with both ids dotted)  ->  True
```

| | measured |
|---|---|
| blockquote lines: landed / campaign | **13 / 0** |
| distinct undotted ten-digit ids in the campaign copy | **2** |
| undotted ten-digit ids in the landed copy | **0** |
| dotted spans in the landed copy | 4 (2 ids × use + declaration) |
| dotted ids already on `main` from pull request #145 | 1 |
| **in the appended section alone** | **1 distinct dotted id, 2 occurrences** |

So the banner's typed prose — *"one marked redaction"* — is true of the appended
section, which is what it says. The section declares the dot in its own text, and
the landed note under the file's title is byte-identical before and after.

My own `[2-9]\d{9}` sweep flags six other package files; **the repository's own
`PHONE`/`ALLOWED_PHONE` oracle, exec'd from `main:packages/spine/pii.py`, reds none
of them.** The guard is the oracle; my regex is not, and I record the disagreement
rather than the regex.

---

## §5 — THE ADDS/EDITS SPLIT AND THE PLACEHOLDER EXEMPTION

**38 ADDS / 2 APPENDS / 40 staged / 44 dirty**, re-derived by per-file
`git cat-file -e main:<path>` rather than from the fill.

The exemption is **`VERBATIM = ("evidence/doors/", "evidence/verify/")`** — scoped by
path prefix, both ending in `/`. Driven:

- **G2 — it does not reach the appends.** A brand-new `__UNFILLED_MARKER__` appended
  to `evals/records/door-d132-2026-08-26.md`:
  `REFUSE: placeholder token(s) survive in the package (absent from the same file on
  main): evals/records/door-d132-2026-08-26.md: __UNFILLED_MARKER__`. PHASE 1, tree
  untouched. **The sweep over the two appends is not weakened.**
- **G3 — inside the exemption nothing refuses.** `__A_BRAND_NEW_BLANK__` appended to
  `evidence/verify/MATRIX.md` lands: rc = 0, 44 dirty.

**Measured, rather than the brief's figure:** the exemption covers **3 files carrying
17 distinct token names** — `evidence/doors/banner-door-ruling.md` (2),
`evidence/verify/edge-cases.md` (14), `evidence/verify/artifacts/edge-t4-repo-guard-inventory.txt`
(1) — and **0 files outside it carry a token at all**. The last of those three is the
executed test whose subject *is* the token regex. The exemption's reach, however, is
37 of the 40 staged files: only the capture and the two appends are actually swept.

The window's comment (lines 189–190) says *"Neither exemption is a file-shaped hole:
every token found is counted and named."* That is **true about reporting and false
about refusing.** The real backstop is the banner: the fill's `TOKENFILES` /
`TOKENFILENAMES` would have named `MATRIX.md`, and the banner is doored before the
window runs. I record it as a **named soft spot, not a finding** — the exemption
exists because these directories must be able to quote the shape, and the maker
disclosed it.

---

## §6 — EVERY MARKER, RE-DERIVED. NO MARKER IS WRONG.

Each measured with my own command, never the fill's:

| marker | claimed | mine | my command |
|---|---|---|---|
| ADDS | 38 | **38** | per-file `git cat-file -e main:<path>` miss |
| EDITS | 2 | **2** | 40 staged minus the adds |
| TOTALPATHS | 44 | **44** | 40 + fix_plan + HANDOFF_LOG + 2 READMEs |
| PKGBYTES | 614,364 | **614,364** | `stat -f %z` summed |
| PROBEMAIN / PROBENEW / PROBEADDLINES | 2,545 / 6,121 / 46 | **all three** | `git cat-file -s`, `wc -c`, newlines past the prefix |
| D132MAIN / D132NEW / D132ADDLINES | 8,012 / 12,104 / 68 | **all three** | same |
| PROBEREDACTIONS | 1 | **1 distinct dotted id in the section** | see §4 |
| PHONEHITS | 0 | **0** | `main`'s own `PHONE` minus `ALLOWED_PHONE` |
| PINNEDTRAILER | 3 | **3** | the guard's own `_COMMIT_TRAILER` pin |
| STALEHITS | 0 | **0** | the `stale` tuple read from `test_corpus.py` |
| VERIFYFILES / DOCS / ARTIFACTS | 35 / 9 / 25 | **35 / 9 / 25** | `find`, `ls … grep -vc README`, `ls artifacts` |
| DOORSADDED / DOORSNOW | 2 / 52 | **2 / 52** | `ls`; `ls-tree main` minus README plus 2 |
| SPLITCOUNT / SPLITBYTES | 2 / 342,734 | **2 / 342,734** | `find`, `stat -f %z` |
| CAPTURESADDED / VERDICT / PR / BIND | 1 / GREEN / #146 / 2 | **all four** | `ls`, `grep '== RESULT: GREEN'`, `grep -oE 'pull/[0-9]+'`, `grep -c` |
| TOKENFILES | 3 | **3** | `grep -rlE '__[A-Z][A-Z0-9_]*__'` |
| MAINSHA / LANDDATE | 2961a1f / 2026-09-10 | **both** | `git rev-parse --short main`, `date +%F` |

**The maker's README numbers, re-driven with the README's own commands.** The two it
caught itself are now right, and the number it caught is **ten, not eight** — the
shipped `evidence/verify/README.md` says ten and my run of its own loop returns ten:

```sh
cd evidence/verify && for a in artifacts/*; do
  grep -qF "$(basename "$a")" $(ls *.md | grep -v '^README.md$') \
    || echo "not named by exact filename: $a"
done          #  -> 10
```
and the README's own split sums: **3 + 6 + 1 = 10.** Including `README.md` returns 3,
which is the trap it names. *(The MAKER-REPORT's §7c still says "both return 8" — that
figure predates D1, which added the two answer files. The shipped README is right; the
report's §7c is stale. Not a package defect.)*

### The inlined byte total

The door's own expression, on a clone with **the whole 44-path landing** committed:

```
git diff 2961a1f..HEAD -- . ':(exclude)evidence/captures/' | wc -c   ->  585013
```

**585,013 exactly**, with headroom 214,987 against the 800,000 cap. Over the package
alone it is 567,553 — my first measurement, and my error, corrected. The whole diff is
643,696; the excluded side is 58,683 and holds **two** paths:
`evidence/captures/land-capture-ruling.txt` **and `evidence/captures/README.md`.**
The README is therefore on the manifested (excluded) side, and
`git diff --name-only … ':(exclude)evidence/captures/' | grep -c captures` = **0**.

---

## §7 — THE DRAFTS

**The strip rule holds.** Every non-empty line of `banner-evidence-draft.md` starts
with `>`; the written banner has **8 paragraphs to the draft's 8**; **every literal
span of every paragraph survives verbatim and in order**; **0 `> ` prefixes** and
**0 markers** survive; it opens `**⟢`.

| claim | driven |
|---|---|
| `codex-*sol*` matches one file | **1** — `codex-coldboot-gpt-5.6-sol-answer.txt` |
| `codex-*out5*` matches nothing | **0** |
| the command the maker replaced (`ls \| grep -E 'out5\|sol'`) | **2** — it also catches `edge-t1-i`**`sol`**`ate.py`, which is the fix's whole reason |
| "Both are whole … to its own `COLD BOOT COMPLETE`" | **true** — both answer files' last line is `COLD BOOT COMPLETE.`, both open with the "FINAL ANSWER only, whole" header |
| "One artifact is named by no document" | **true as the README qualifies it** — the loop returns ten, nine are named under another form or by a collective line, and `instrument-fresh-clone-normal-env.txt` is the one genuinely uncited |
| both are stated in `evidence/verify/README.md` | **true** — the glob section and `### One artifact no document names` |
| the two retired claim strings | **0 occurrences** in the banner, in the land message, and over the whole package — read from `test_corpus.py`'s own `stale` tuple, never typed |
| no undotted ten-digit id | **0** in the banner, **0** in the land message; and `PHONE` minus `ALLOWED_PHONE` reds neither |
| `evidence/verify/README.md`'s own counts | `**34 files besides this README**` and `**9 + 25 = 34.**` — actual 9 docs, 25 artifacts |

**F-1's cure holds both ways.** The duplication guard is silent on `we ran it. It
refused` and on `a record. Record it`, and fires on `the the` and `and and`. The real
banner and the real land message both pass (`1005 words, 0 repeated`). No false
positive.

**F-9 is carried, as the cure door ruled.** The land message is not re-wrapped: 4
lines over 92 characters, longest 146; two of them (lines 26 and 62) are
marker-expansion artifacts, which is F-9's exact shape. The subject is 96 characters;
`scripts/land.sh` cuts it to 60 for the branch, deriving
`evidence-the-verification-campaign-s-own-records-land-and-tw` — 60 chars, not `main`,
and no such branch exists. It lands.

---

## §8 — WHAT DRIVING FOUND

### F-A (SERIOUS) — the shared generator's source file is the one input PHASE 1 never proves, and its absence is a refusal after 42 paths are written

Line 591 sed-extracts `PYDOORS` from `build/free-tree-window-ceremony.sh`. The
readable-inputs block at lines 74–78 proves `$BANNER`, `$MSG`, `$PINS` and `$DOORED`
present, readable and non-empty; line 70 proves `$PROV`. **The ceremony script is in
neither list, and nothing else touches it before PHASE 2.**

Driven — the file moved aside, everything else legitimate:

```
-- package: 40 file(s) copied, the 40 validated in PHASE 1 and no other
-- HANDOFF_LOG: one entry appended
-- banner inserted at the top of ## Now
sed: /tmp/sd803/campaign/build/free-tree-window-ceremony.sh: No such file or directory
```
**rc = 1, dirty = 42, tree changed, and no `REFUSE:` line anywhere in the run.** A
hand reading that output sees a broken script, not a refused landing, with the whole
package and the banner already in the tree.

This is the class the restructure exists to eliminate, and the script's own header
(lines 23–28) states the universal my drive falsifies: *"Every refusal that can be
decided from the staged bytes, the banner, the pins and the untouched tree fires in
PHASE 1."* This one can be, and does not.

### F-B (SERIOUS) — `build/.pydoors-shared.py` is not under the trap and leaks on every failing PHASE-2 path

Lines 48–50 say both temporaries are removed on **every** exit path *"by one trap
rather than by a `rm` at each exit site, which is the shape that gets forgotten."*
There is a **third** temporary: written at line 591, removed at line 593 by exactly
that forgotten shape — a bare `rm -f` that `set -e` skips whenever line 592 fails.

Driven: leaked in **both** F-A's run and F-C's, into the campaign's own `build/`. The
two `mktemp` temporaries are clean on every path I drove (§9 table), so the trap works
— it just does not cover the file the comment's own reasoning most applies to.

### F-C (SERIOUS) — `PYANCHOR` pre-proves `PROVENANCE`, but `PYDOORS` needs four names

`PYANCHOR` (line 440–441) execs the provenance file and reads `ns["PROVENANCE"]`.
`PYDOORS` (its line 19) reads **`PROVENANCE`, `PROV_DOOR`, `PROV_COORD` and
`PROV_UNSET`.** The provenance file is a shared artifact its own header says is
*"extended by each later landing"* and was *"sed-extracted, not retyped"*.

Driven — a provenance file that builds `PROVENANCE` completely (54 entries, verified)
with the three constants inlined as literals rather than exported:

```
Traceback (most recent call last):
KeyError: 'PROV_DOOR'
```
PHASE 1 passes. **rc = 1, dirty = 42, tree changed**, `.pydoors-shared.py` leaked.

### Nits

- **N-a.** `PYANCHOR`'s manifest count uses `line.split("\t")[2:3]` (≥3 columns);
  `PYCAPS` requires `len(cols) == 3`. Both yield 43 today — all 156 manifest rows have
  exactly 3 columns, measured — so the pre-proof is exact on this tree. A fourth
  column would let PHASE 1 pass and `PYCAPS` refuse after the copy.
- **N-b.** W5's refusal reads *"the doors README's **the** line-count sentence matches
  0 times"* — a doubled article from the `checks` tuple's own label.
- **N-c.** `PYPKG`'s "neither a document, an artifact, nor the README" refusal always
  names `evidence/verify/README.md` in its own list, because the README is in neither
  set by construction. Driven: it appeared beside the real offender.
- **N-d.** Line 394's `cmp -s "$f" "$D/$rel" && REFUSE` reads a `cmp` **error** (rc 2)
  as "different, therefore fine" — the F-15/F-18 shape. Backstopped by line 393's
  `-f` test and by `PYPKG` having already read every staged byte, so not live.
- **N-e.** `PROBEREDACTIONS` is a constant (`1` or `−1`), not a count; it is a guard's
  verdict wearing a count's description. It is also one of **four** markers measured
  and used in neither draft (`D132MAIN`, `D132NEW`, `PROBENEW`, `PROBEREDACTIONS`);
  the fill prints them and does not refuse. **F-8, carried.**
- **N-f.** The fill's docstring says *"Nothing here is typed."* `DOTTED` and `WHOLE`
  (line 95) are typed literals. They act as pins — a different id refuses at line 96 —
  but the universal is false.
- **N-g.** The fill's tracked set is built with `.split()` on `git ls-tree
  --name-only main`; a tracked path containing whitespace would split into two names.
  Measured: **0** such paths on `main` today.
- **N-h.** The fill measures the capture markers from `cnew[0]` only; a second staged
  capture would be counted by `CAPTURESADDED` and never read. Today it is 1, and both
  drafts say *"gate capture"* in the singular.
- **N-i.** The `RULES` in the fill and the **two** copies in the window are hand
  restatements of the shared `PYDOORS` rules, not sed-extracted. Measured: **all four
  copies carry identical patterns today.** The banner's claim that each report is
  *"placed by the shared generator's own prefix rules"* is therefore true by the
  agreement of four copies rather than by construction.
- **N-j.** `-- wrote … (40 pins)` — the pins file has 41 lines; `main` is the 41st.

### Not findings

- `nadds -ge 30` against an actual 38 is a **backstop, not the binding**: the pins bind
  the staged **set** exactly, driven in P2. `nedits = 2` is exact.
- `FLOOR = 445` against a re-measured **451** is not vacuous — 6 words of headroom on a
  static literal, with the comment naming the earlier guessed floor and telling the
  next hand to re-measure.
- The placeholder exemption — §5, a named soft spot.

---

## §9 — THE GUARDS I DROVE, AND WHAT FIRED

Thirty perturbations, one at a time. Every PHASE-1 refusal left the tree
**byte-identical** (tree hash before and after) and left **0 `mktemp` temporaries**.

| # | perturbation | result |
|---|---|---|
| W1–W8, W4b | the nine write-phase pre-conditions (§1) | **9 refuse in PHASE 1**, tree byte-identical |
| P1 | a staged byte moved after the fill | refuses — `staged file(s) moved since the banner was filled` |
| P2 | a new file dropped into the package after the fill | refuses — `the pinned set is not the staged set` |
| P3 | `main` moves between the fill and the window | refuses — `main is 2ab22bc but the banner was filled against 2961a1f` (**F-17's cure, live**) |
| P4 | a malformed pins line (one space, not two) | refuses — a `REFUSE:` line, **not a `ValueError` traceback** (**N-6 cured**) |
| P5 | the pins carry no `main` line | refuses — `nothing binds it` |
| I1 | the banner unreadable | `is unreadable` — **not** "changed since it was doored" (**F-21 cured**) |
| I2 | the banner empty | `is empty` |
| I3 | the doored snapshot missing | `is missing` |
| I4 | the banner changed since dooring | `has changed since it was doored`, with both byte counts |
| I5 | a placeholder survives in the banner | refuses and prints the token with `grep -on` |
| I6 | the banner dated yesterday | refuses — `re-fill so the banner and the log entry share a day` (**N-1 cured**) |
| I7 | the sentinel removed from the banner | refuses **pre-write** — `PHASE 3 would have nothing to find` |
| I8 | a duplication splice in the banner | refuses — `says ['the'] twice in a row` |
| G1 | a staged `.py` that does not parse | refuses via `ast.parse`; **0 `.pyc`, 0 `__pycache__` anywhere** (**F-2 / F-14 / F-19 cured**) |
| G2 | a new token in an **append** | refuses by file and token name |
| G3 | a new token in `evidence/verify/` | **lands (rc = 0)** — the exemption, §5 |
| G4 | a synthetic ten-digit run in a staged file | the fill refuses via `main`'s own `PHONE`; the message names the **file only**, never the datum |
| G5 | the append's byte prefix broken | the fill refuses — `NOT an append` |
| G6 | a third landed file in the package | the fill refuses and names all three |
| S3 | `NEVER_OPEN` parses to an empty set | refuses — `the wall check would run on nothing` (**F-10 cured**) |
| S4 | `SEALED` unreadable by the window's regex | refuses — `could not read SEALED` |
| S6 | the window's own `PYPKG` copies, standalone: prefix broken, README headline wrong, a stray file under `evidence/verify/`, an unplaceable door name, an undeclared door name | **all five refuse** |
| T1 | a staged path outside what the landing may touch | refuses **from inside the PHASE-1 validation loop**; 0 temporaries left |
| T2 | the pins file missing | refuses; 0 temporaries left |
| — | success | 0 temporaries left |
| — | `SIGINT` mid-run | 0 temporaries left — the `EXIT` trap fires |
| **S1** | the `PYDOORS` source script missing | **42 paths written, no `REFUSE:` line — F-A** |
| **W9** | provenance without `PROV_DOOR` | **42 paths written, `KeyError` — F-C** |

**Failed to fire: two — S1 and W9.** Both leaked `build/.pydoors-shared.py` — F-B.

---

## §10 — THE HAPPY PATH, THREE FRESH CLONES

`fill --write` against each clone, doored snapshot taken, window run with
`LIBRATION_DRYRUN=1 SHA=2961a1f`:

| | clone2 | clone3 | clone4 | brief |
|---|---|---|---|---|
| window rc | **0** | **0** | **0** | 0 |
| dirty paths | **44** | **44** | **44** | 44 |
| `fix_plan` | **+98 −0** | **+98 −0** | **+98 −0** | +98 −0 |
| log entry | **451 words**, floor 445 | 451 | 451 | 451 / 445 |
| doors README | **52** | 52 | 52 | 52 |
| captures README | **37** rows, 25 GREEN / 7 RED / 5 no-`RESULT` | 37 | 37 | 37 |
| PHASE 1 | 40 validated — 38 adds, 2 appends; 3 `.py` parse | same | same | — |
| PHASE 2 | `40 file(s) copied, the 40 validated in PHASE 1 and no other` | same | same | — |
| append-only in the tree | both, +3,576 B and +4,092 B | same | same | — |
| sentinel, wrap-safe | 1 | 1 | 1 | — |

**The three landed trees differ in exactly one place: the two-second timestamp in
`session/HANDOFF_LOG.md`.** `git ls-files -s` is otherwise identical across them. The
run is deterministic.

`tools/session.py verify` reports `62 of 64 checks hold; 2 FAILED` after the landing.
**Both are clone artifacts, not this landing's:** `campaign.repo` names the founder's
real checkout rather than the clone (pristine `clone1` already fails this one —
baseline `63 of 64`), and the second is the expected mid-flight dirty tree. It is
printed `|| true`, informationally, as the script says.

---

## §11 — WHAT MUST CHANGE BEFORE THE WINDOW OPENS

1. **F-A.** Add `"$W/build/free-tree-window-ceremony.sh"` to the readable-inputs loop
   at line 74, and assert the extraction is non-empty
   (`[ -s "$W/build/.pydoors-shared.py" ]`) before line 592. One line and one test.
2. **F-B.** `trap 'rm -f "$LIST" "$ENTRY" "$W/build/.pydoors-shared.py"' EXIT` — or
   `mktemp` it like the other two. One word.
3. **F-C.** In `PYANCHOR`, read all four names the shared generator needs:
   `for k in ("PROVENANCE","PROV_DOOR","PROV_COORD","PROV_UNSET"): if k not in ns:
   sys.exit(...)`. One line.
4. **N-a** (optional, one character): make `PYANCHOR`'s manifest parse
   `len(cols) == 3`, the same test `PYCAPS` uses.
5. **N-b, N-c, N-e, N-f, N-g, N-h, N-i, N-j, F-8, F-9** — cosmetic or carried; none
   blocks the window.

Nothing in §11 touches the package, the banner, the land message or the pins. The
happy path's numbers are unchanged by all five.

---

## ACCOUNTING

- **Objects driven:** 2 (the fill and the window), plus the shared `PYDOORS` block and
  the proof window's `PYCAPS`, each sed-extracted and run standalone.
- **Exit sites censused:** **69** (68 `REFUSE:` + `${SHA:?}`); phase split **61 / 2 / 5**,
  matching the maker's.
- **Write-phase exits:** 9 (2 in `PYCAPS`, 7 in `PYDOORS`) + the banner-insertion
  `index`. **Nine pre-proofs driven, all refuse in PHASE 1 with the tree
  byte-identical.**
- **Perturbations driven:** 30. **Fired: 28. Failed to fire: 2** (F-A, F-C), both
  leaving 42 paths written and both leaking a temporary (F-B).
- **Markers re-derived:** 25 of 25. **Wrong markers: 0.**
- **Reproductions:** both captures-generator claims, exactly, including `numstat 4 38`
  / `7 3` and the two restored captures.
- **Happy paths:** 3 fresh clones, rc = 0, identical but for a timestamp.
- **Findings:** **3 SERIOUS** (F-A, F-B, F-C), **10 nits**, 1 named soft spot,
  2 carried from the cure landing (F-8, F-9).
- **Left behind by me:** nothing. The founder's checkout is clean at `2961a1f`; the
  real `build/` holds no `banner-evidence2*`, no `land-msg-evidence2*`, no
  `evidence2-package-pins.txt`, no `.pydoors-shared.py`, and no new `__pycache__`.
  My scratch is `/tmp/sd803/` alone; worker id 803 throughout.

The tooling is close, and its restructure is real: eight of nine write-phase refusals
are genuinely pre-proven, the pins now bind `main`, `ast.parse` writes no bytecode, the
grep exits are read, the floor is measured, the trap holds on four different paths, and
the captures generator no longer eats the record it exists to keep. **It is refused for
three defects of one shape — a PHASE-2 input that PHASE 1 never proves, a temporary the
trap never removes, and a name the pre-proof never reads — each of which leaves 42 paths
in the tree and prints no refusal. Three lines fix all three.**

SCRIPTS REFUSED

---

# DELTA ROUND — 2026-09-10 23:25 IST

**Door:** the same independent scripts door. **Model:** Claude Opus 5 (1M context),
`claude-opus-5[1m]`, maximum effort. **Worker id:** `SPINE_TEST_WORKER=803`.
**Driven:** four fresh clones of `main` at `2961a1f` under `/tmp/sd803/`, against a
scratch copy of the cured tooling whose only difference from the real file is the `W`
line (`diff` after substituting the path back: empty). Checker only. No wall opened,
no model called, no render written.

## D0 — WHAT I MEASURED THE OBJECTS TO BE

| file | measured sha256 | vs round 1 |
|---|---|---|
| `build/free-tree-window-evidence2.sh` | `fef288cad2e74f182c3cac1f…` | **changed** (was `552496ca…`), 722 → **732 lines** |
| `build/evidence2/pkg/evidence/verify/README.md` | `6cac9fd7bda45923cac79201…` | **changed** |
| `build/fill-banner-evidence.py` | `9c0829b8a8e0e1f65e86…` | unchanged |
| `build/free-tree-window-ceremony.sh` | `8d18b770fbf7c31c44c9…` | unchanged |
| `build/free-tree-window-proof.sh` | `65e9784d5fef640e7c1c…` | unchanged |
| `build/doors-provenance.py`, both drafts | unchanged | — |

**`diff -rq` over the whole package: exactly one file differs from my round-1 snapshot
— `evidence/verify/README.md` — and it differs in exactly two spans**, the code door's
3-A and 3-B wording. Nothing else in the package moved. The window's diff against my
round-1 copy is **+12 / −2 and nothing else**: the four regions the coordinator named,
and no fifth.

**One transcription nit (N-k).** The delta brief gave two 13-character prefixes; both
agree with the files in front of me for **12** characters and differ at the 13th
(claimed `fef288cad2e79` vs measured `fef288cad2e74`; claimed `6cac9fd7bda47` vs
measured `6cac9fd7bda45`). I cannot retrieve the object that was hashed, so this
convicts nothing — I record the digest of what I actually judged, and it is the file
at that path now.

## D1 — F-A: **CONFIRMED**

The readable-inputs loop now carries `"$PROV"` and
`"$W/build/free-tree-window-ceremony.sh"`; immediately after it, in PHASE 1, the
shared generator is extracted into a trap-covered `mktemp`, refused if empty and
refused if it does not `ast.parse`. PHASE 2 is one line:
`python3 "$PYDOORS_SRC" "$D" "$PROV"`.

**Driven five ways — my round-1 reproduction is the first row, run exactly as I first
ran it:**

| perturbation | round 1 | now |
|---|---|---|
| `free-tree-window-ceremony.sh` **moved aside** | **42 paths written, a bare `sed: No such file or directory`, no `REFUSE:` line** | `REFUSE: …/free-tree-window-ceremony.sh is missing` — **rc 1, 0 dirty, 0 temps** |
| `chmod 000` on it | not reachable before | `REFUSE: … is unreadable` — 0 dirty, 0 temps |
| truncated to 0 bytes | not reachable before | `REFUSE: … is empty` — 0 dirty, 0 temps |
| the `PYDOORS` heredoc tag renamed inside it | would have run an empty file, then failed the dirty count | `REFUSE: the shared doors generator could not be extracted from build/free-tree-window-ceremony.sh` — 0 dirty, 0 temps |
| an unclosed paren inside the `PYDOORS` block | would have died in PHASE 2 | `REFUSE: the extracted doors generator does not parse` — 0 dirty, 0 temps |

**All five refuse in PHASE 1 with the tree at 0 dirty.** The last two are reachable
states the round-1 window had no answer for at all.

**An unasked-for improvement, recorded:** because the extraction now happens in
PHASE 1 and PHASE 2 runs the extracted temporary, an edit to
`free-tree-window-ceremony.sh` between the two phases can no longer change what
PHASE 2 executes. The round-1 shape re-read the source at write time. That
time-of-check/time-of-use gap is gone as a side effect.

## D2 — F-B: **CONFIRMED**

`PYDOORS_SRC=""` is pre-declared at line 53 and the trap at line 54 is
`trap 'rm -f "$LIST" "$ENTRY" "$PYDOORS_SRC"' EXIT`. **`build/.pydoors-shared.py` is
never created:** `find` over the whole scratch campaign after every run in this round
returns **0**.

| exit path | temps left in `$TMPDIR` | dirty |
|---|---|---|
| success (two clones) | **0** | 44 |
| refusal **before** the extraction (pins file missing) | **0** | 0 |
| refusal **after** the extraction (banner dated yesterday) | **0** | 0 |
| refusal **late in PHASE 1**, from inside the validation loop (a staged path outside the landing) | **0** | 0 |
| **SIGTERM** at a proven mid-run point — killed only once the `evidence2-pydoors.*` temp existed | **0** | **0** |
| **SIGHUP**, same point | **0** | **0** |
| SIGKILL, same point | 1 — no trap can run, true of any script | 2 |

`rm -f "$PYDOORS_SRC"` with the variable still empty emits **no** `rm:` noise on any
early-exit path — grepped for on every run in this round: 0 lines.

**The isolating control.** I took the cured window, reverted **only** the trap line to
its round-1 form, left everything else including the new extraction in place, and sent
SIGTERM at the same point: **1 temporary left behind.** Cured trap: **0**. The trap
line is the thing that changed the outcome, and nothing else is doing the work.

**A CORRECTION TO MY OWN ROUND-1 EVIDENCE.** Round 1 §9 records "SIGINT mid-run → 0
temporaries left". **That test was unsound and I withdraw it as evidence.** Measured
properly here: a non-interactive `bash` blocked on a foreground child defers SIGINT
until that child returns, and this window ran **to completion** under SIGINT — dirty
44, so nothing was interrupted and the trap simply fired on a normal exit. SIGTERM and
SIGHUP do interrupt it mid-run, and those are the tests that carry the claim above. My
round-1 conclusion — that the trap holds — survives; the SIGINT row that supported it
did not test what I said it tested.

## D3 — F-C: **CONFIRMED**

`PYANCHOR` now checks all four names the shared generator reads, before
`pv = ns["PROVENANCE"]`. Driven with my round-1 reproduction unchanged — a provenance
file that builds `PROVENANCE` **completely** (54 entries, verified by exec) with the
three constants inlined as literals rather than exported:

| | round 1 | now |
|---|---|---|
| result | **42 paths written, `KeyError: 'PROV_DOOR'`, `.pydoors-shared.py` leaked** | `REFUSE: …/doors-provenance.py does not define PROV_DOOR, which the shared doors generator reads` |
| dirty | 42 | **0** |
| temps | 1 leaked | **0** |

**PARTIAL in one direction the cure does not reach — and it is not new.** If
`PROVENANCE` **itself** is absent, the run still dies on a bare
`KeyError: 'PROVENANCE'` traceback rather than a `REFUSE:` line — but it dies in
`PYPKG`, **earlier in PHASE 1**, at 0 dirty and 0 temps, and the fill refuses on the
same shape before the window ever runs. This was equally true in round 1, is
pre-write, and I count it as a **carried nit (N-l)**, not a defect of this cure: the
cure was asked to close the write-phase gap, and it closes it.

## D4 — N-a (`len(cols) == 3`): CARRIED. My position, now that you ask.

**Recommended, not blocking.** `PYANCHOR` counts manifest rows with `[2:3]` (three or
more columns); `PYCAPS` requires exactly three. Measured again: **all 156 rows of
`evidence/manifest.tsv` have exactly three columns**, so the pre-proof is exact on
this tree and W3 refuses correctly. The only writer of that file in the repository is
`evidence/briefs/free-tree-window-arch.sh`, a landed brief this landing does not
touch, so a fourth column cannot appear during this landing. But the *consequence* of
the divergence is a PHASE-2 refusal after the copy — the exact class F-A and F-C were
just cured for — and the fix is one character. **I would apply it; I do not refuse
over it.**

## D5 — NOTHING ELSE MOVED

**Exit-site census, cured window:** **72 termination sites** — 71 `REFUSE:` sites plus
the `${SHA:?…}` parameter expansion. Phase split **PRE 1 / PHASE 1 64 / PHASE 2 2 /
PHASE 3 5**.

Against round 1 (69; 1 / 61 / 2 / 5): **+3, all three in PHASE 1** — lines 85
(extraction empty), 87 (extraction does not parse), 452 (a provenance name missing).
**PHASE 2 is still 2 and PHASE 3 is still 5.** The nine write-phase exits — two in
`PYCAPS`, seven in the shared `PYDOORS` — are unchanged in number and in kind.

**Happy path, two fresh clones — identical to round 1 in every figure:**

| | clone2 | clone3 |
|---|---|---|
| rc | **0** | **0** |
| dirty paths | **44** | **44** |
| `fix_plan` | **+98 −0** | **+98 −0** |
| log entry | **451 words**, floor 445 | same |
| doors README | **52** (25 door / 10 coordinator / 17 unestablished) | same |
| captures README | **37 rows**, 25 GREEN / 7 RED / 5 no-`RESULT` | same |
| PHASE 1 / PHASE 2 | 40 validated — 38 adds, 2 appends; `40 file(s) copied, the 40 validated in PHASE 1 and no other` | same |
| placeholder guard | 17 tokens quoted by 3 verbatim records | same |
| temps left / `.pydoors-shared.py` | **0 / never created** | **0 / never created** |

**Regression sweep — thirteen of round 1's refusals re-driven on the cured window, all
unchanged:** the write-phase pre-proofs W1–W8, each refusing in PHASE 1 with the
**tree byte-identical** (hash taken before and after); the pins (a moved byte, no
`main` line, a malformed line — still a `REFUSE:` line and not a traceback); the
unreadable banner, which still says *unreadable* rather than "changed since it was
doored"; and an unparseable staged `.py`, which still refuses via `ast.parse`.
**`.pyc` or `__pycache__` created anywhere across this entire round: 0.**

## D6 — THE README'S TWO CURED SENTENCES

Driven with the README's **own** recipe, verbatim, from the repository root on a
landed tree — not a pattern of mine:

```sh
grep -ohE '\*\*[A-Z][A-Z ,-]{2,}\*\*' evidence/verify/*.md \
  | LC_ALL=C sort | uniq -c | sort -rn
```

- **3-A — TRUE.** `REFUTED` appears **0** times in that output. It occurs **8** times
  across `DOOR-enforcement.md` (5), `edge-cases.md` (2) and `DOOR-continuity.md` (1),
  and **never in the bolded standalone form** — a `grep -rl` for the bolded form over
  `evidence/verify/`, README excluded, returns **0 files**. The cured sentence — *"is
  written inside sentences in these files rather than alone, so it appears zero times
  in that output"* — is exactly what the files do. The round-1 wording ("appears eight
  times in these files and zero times in its output") was true but read as a
  contradiction; the new one states the mechanism.
- **3-B — TRUE.** The bolded `OVERSTATED` appears **3** times in that output, and
  `OVERSTATED` occurs in **exactly one** file: `DOOR-enforcement.md` — 6 mentions, 3
  of them bolded verdicts. `DOOR-continuity.md`, `ENFORCEMENT-AUDIT.md` and
  `MATRIX.md` carry **0** each. So `DOOR-enforcement.md` **alone** carries the three,
  and the round-1 wording — *"the two `DOOR-*` files disagree"* — was false. The cure
  is correct.

## D7 — NEW FINDINGS

**None of SERIOUS or above.** Two cosmetic:

- **N-k** (cosmetic) — the two 13-character digest prefixes in the delta brief each
  disagree with the measured file at their thirteenth character (§D0). A claim that
  quotes a digest should quote enough of it, and quote it from the file.
- **N-m** (cosmetic) — the comment at lines 48–50 still opens *"**Both** temporaries
  are made now and removed on EVERY exit path"*. There are now **three**, and the
  comment's own reasoning — *"rather than by a `rm` at each exit site, which is the
  shape that gets forgotten"* — is precisely the reasoning that produced F-B. One
  word.

Carried from round 1, none blocking: **N-a** (§D4), **N-b** (the doubled article in
`PYANCHOR`'s line-count refusal, still present — driven again in W5), **N-c**,
**N-d**, **N-e**, **N-f**, **N-g**, **N-h**, **N-i**, **N-j**, **N-l** (§D3), **F-8**,
**F-9**, and the named placeholder-exemption soft spot of §5.

## ACCOUNTING — DELTA ROUND

- **Findings judged:** F-A **CONFIRMED**, F-B **CONFIRMED**, F-C **CONFIRMED** — with
  one carried nit, N-l, that predates the cure and is pre-write.
- **Perturbations driven this round: 26** — five for F-A, seven for F-B (three
  refusal paths, three signals, one isolating control), two for F-C, eight write-phase
  pre-proofs, five pins and input regressions, two happy paths.
- **Refusals that fired: all of them. Failed to fire: 0.** No path in this round wrote
  a byte to a tree it then refused on.
- **Census delta:** 69 → **72**; **+3 in PHASE 1, 0 in PHASE 2 and PHASE 3.**
- **Happy path:** unchanged in every figure, on two fresh clones.
- **Corrections to my own round-1 evidence: one** — the SIGINT row (§D2), withdrawn
  and replaced with SIGTERM and SIGHUP.
- **Accounting:** founder's checkout **clean at `2961a1f`**, re-verified at the close.
  **No real render files created** — `build/banner-evidence2.txt`,
  `build/banner-evidence2-as-doored.txt`, `build/land-msg-evidence2.txt`,
  `build/evidence2-package-pins.txt` and `build/.pydoors-shared.py` are all **absent**
  from the real `build/`. **No new `__pycache__` or `.pyc` anywhere.** No `evidence2-*`
  temporary left in `$TMPDIR`. Wall never opened, no model called, worker 803
  throughout, no other worker's container touched. **Scratch removed.**

The three findings are cured, each closes the failure the way it was asked to, and the
cures cost the happy path nothing. The one thing I got wrong in round 1 was my own
signal test; I have said so and re-driven it.

SCRIPTS SAFE

---

# DELTA ROUND 2 — 2026-09-10 23:31 IST

Same door, same model (`claude-opus-5[1m]`, maximum effort), worker 803, fresh clones
of `main` at `2961a1f` under `/tmp/sd803/`, scratch copy of the tooling differing only
in its `W` line. Checker only; no wall opened, no model called, no render written.

**Identity.** `build/free-tree-window-evidence2.sh` measures
`586d49ae174cd2455632116676f29a80423f8ff4ca824273bdbdf7bafa9e2465` — the sixteen
characters given, exactly. 732 → **733 lines**. `free-tree-window-ceremony.sh`,
`fill-banner-evidence.py`, `doors-provenance.py` and the package: unchanged.

**"Nothing else moved" — proven, not accepted.** I reverted precisely the two claimed
hunks and hashed the result: `fef288cad2e74f182c3cac1f…`, **the digest I measured and
doored myself in Delta Round 1**. So exactly those two hunks moved and no third.

## N-a — **CONFIRMED, and it was live rather than latent**

`PYANCHOR`'s migration count now uses `len(cols) == 3 and
cols[2].startswith("captures/land-capture-")` — **byte-identical to the predicate
`PYCAPS` uses**; the string occurs twice in the file, once in each block.

Driven, with the round-2 window kept as an isolating control (the same file with only
the two hunks reverted):

| case | cured window | round-2 control |
|---|---|---|
| one 4-column `land-capture` row committed to the clone's `manifest.tsv` | rc 0, **43 counted by both**, run completes, 44 dirty | same |
| **every** `land-capture` row given a fourth column (113 rows at 3, 43 at 4) | **`REFUSE: no land-capture rows parse out of evidence/manifest.tsv`** in PHASE 1 — **rc 1, 0 dirty, tree byte-identical, 0 temps** | PHASE 1 **passes** (`43 migration rows`), then `PYCAPS` refuses in PHASE 2 — **43 paths already written, tree changed** |

The first case is the one the coordinator drove and it agrees. **The second is the
case N-a actually named, and it separates the two versions**: the old `[2:3]`
predicate accepts a four-column row, so PHASE 1 saw 43 and PHASE 2 saw 0. I recorded
N-a as "recommended, not blocking" because a fourth column could not appear during
*this* landing; the control shows the failure mode was real, and the cure closes it in
the one place it had to be closed.

## N-m — **CONFIRMED**

The comment now reads *"All three temporaries are removed on EVERY exit path"*, and
three is the number: `LIST`, `ENTRY`, `PYDOORS_SRC`. The trap line is unchanged.

## Happy path, one fresh clone — unchanged in every figure

rc **0**; **44 dirty**; `fix_plan` **+98 −0**; log entry **451 words** against floor
445; doors README **52** (25 door / 10 coordinator / 17 unestablished); captures
README **37 rows**, 25 GREEN / 7 RED / 5 no-`RESULT`; PHASE 1 validated 40 — 38 adds,
2 appends; `PYANCHOR` still reports **43 migration rows in manifest.tsv**. Temporaries
left: **0**. `build/.pydoors-shared.py`: never created. `.pyc` / `__pycache__`
anywhere: **0**.

**One figure in the brief to correct (cosmetic, N-n).** The delta brief gives the
happy path as "44 dirty, +98 −0, **43 rows**". The captures README's table is **37
rows**; **43** is `PYANCHOR`'s migration count, printed on the neighbouring line. The
two numbers sit one line apart in the output and were transposed. Nothing in the run
is wrong — 37 is what it has been in every one of the eight happy paths I have driven
across three rounds.

## Accounting

Two cures judged, both **CONFIRMED**; one new cosmetic nit (**N-n**, above); no
finding of any severity. Census unchanged at **72** sites (PRE 1 / PHASE 1 64 /
PHASE 2 2 / PHASE 3 5) — neither hunk adds or removes an exit. Founder's checkout
**clean at `2961a1f`**, re-verified at the close. No real render files created:
`banner-evidence2.txt`, `banner-evidence2-as-doored.txt`, `land-msg-evidence2.txt`,
`evidence2-package-pins.txt` and `.pydoors-shared.py` all **absent** from the real
`build/`. Package digest unmoved. No `__pycache__`, no `evidence2-*` temporary left,
no other worker's container touched. **Scratch removed.**

SCRIPTS SAFE

---

# DELTA ROUND 3 — 2026-09-11 03:47 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker 803. Scratch under `/tmp/sd803/`
with the tooling's default `D=` / `LIBRATION_REPO` sed to `/nonexistent`, so no run of
mine could reach the founder's checkout — which is dirty by design (landing C's gate)
and which I only ever cloned from. Checker only; no wall, no model call, no render in
the real `build/`.

**Identity.** `fill-banner-evidence.py` = `f07aa7f0a92baae1…`, drafts
`22fadb8e914b3ea6…` / `99b95d003cc2a28b…`, window `586d49ae174cd245…` — all four as
given. Fill 317 → **321 lines**. **Diff DRIVEN, not skipped:** I reverted the new
`SPLITS`/`split_pairs` block to the single-`SPLIT` block I read in round 1 and hashed
the result — `9c0829b8a8e0e1f65e86d7df…`, **the fill digest I doored in rounds 1 and
2**. Exactly that one block moved.

**The held-back set, by my own walk.** The maker's delta landed while I worked, as
warned: **11 files, 1,361,667 bytes** (evidence3 6, evidence4 5 — `code-door-model.md`
is the eleventh, 85,117 B; 1,276,550 + 85,117 = 1,361,667). The fill derives
`SPLITCOUNT 11` and `SPLITBYTES 1361667` — **identical to my walk.** Package digest
`bcf3bc21906e04dd`, unmoved since Delta Round 2.

**Guards driven — all three fire, all in the fill, before any write:**

| perturbation | result |
|---|---|
| the same basename staged under **both** held-back landings | `REFUSE: a file is staged in more than one held-back landing: ['evidence/doors/code-door-ruling.md']` |
| a file staged in **this** landing and a held-back one | `REFUSE: a file is staged in BOTH this landing and the split` |
| a held-back door report undeclared in the provenance | `REFUSE: held back but undeclared in doors-provenance.py: ['records-door-999.md']` |

**Fill without `--write`:** rc 0, every marker measured. **Rendered banner and land
message:** **0 placeholders**, duplication splice **clean** (1015 words), 0 retired
claim strings, 0 bare ten-digit runs, 0 telephone hits under `main`'s own pattern.
Both carry the new clause *"staged for the next two evidence landings"*.

**Happy path, one clone of CURRENT main (`68f5d7a`), `SHA` = that clone's short HEAD:**
**rc 0**, **44 dirty**, 40 validated (38 adds, 2 appends), 451-word entry, doors README
52, captures README 37 rows, 0 temporaries, no `.pydoors-shared.py`, no `.pyc`.
`fix_plan` is **+101 −0**, not +98 — correctly, because `SPLITNAMES` now renders eleven
names instead of two and the banner is three lines longer. Derived, not typed.

## F-D (SERIOUS) — NEW. The banner now asserts a commit that appears nowhere in the evidence it carries.

Both drafts carry, once each, the sentence

> *"one campaign's measurements on 2026-09-10 against `__MAINSHA__`"*

The date is **typed** — correct, the campaign measured that day. `MAINSHA` is
`git rev-parse --short main` **at fill time**. Main has moved from `2961a1f` to
`68f5d7a`, so the rendered banner and the rendered commit message now read
**"measurements on 2026-09-10 against `68f5d7a`"**, while:

- **all ten** `evidence/verify/*.md` documents state, **36 times**, that they were
  measured against `main` at **`2961a1f`**; and
- **`68f5d7a` occurs zero times anywhere in the 40-file package.**

A typed past date paired with a live digest makes the sentence false the moment main
moves, and nothing refuses: the window never mentions `MAINSHA`, and the pins bind main
*to the fill*, which is right for every marker that is genuinely about live main (the
adds/edits split, the doors count, the PII patterns) and wrong for this one, which is
about the past. This could not be seen in rounds 1 and 2 — main was still `2961a1f`,
so the marker rendered the true value by coincidence. It is live now.

This is the species of the cure landing's **F-13** (*"the banner's numbers are not
bound to the package, and I watched them go stale"*), which that door treated as
BLOCKING. F-13's cure — pin main — cannot reach it, because the digest is not stale;
the sentence is.

**Cure: one token in each draft.** In that sentence only, replace `__MAINSHA__` with
the literal `2961a1f`, beside the typed date it belongs to — or add a marker read from
the evidence's own text. `MAINSHA` is used nowhere else in either draft, so nothing
else is affected, and the happy path is unchanged.

## Accounting

Fill diff **DRIVEN** and proven to be that one block. Split guards **3 of 3 fire**.
`SPLITCOUNT` / `SPLITBYTES` **re-derived independently and agree**. Fill and happy path
clean on current main. **One new finding, F-D, SERIOUS**, with a one-token cure in each
draft. Founder's checkout **never run against, never written** — cloned only, and left
at `68f5d7a` with its own four gate paths untouched. No render files in the real
`build/`; package digest unmoved; no `__pycache__`; no `evidence2-*` temporary left;
scratch removed.

SCRIPTS REFUSED

---

# DELTA ROUND 4 — 2026-09-11 03:54 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker 803. Scratch under `/tmp/sd803/`
with `D=` / `LIBRATION_REPO` defaults sed to `/nonexistent`; the founder's checkout was
cloned from and never run against. Doored copies of all four objects kept in
`/tmp/sd803/doored-r4/` this round, as suggested.

**Identity, and the diff DRIVEN both ways.** Fill `e2fd1b32c3cff7e6…`, window
`620eae4be58d2563…`, drafts `eceaa0ddd535f596…` / `5ed81edf5a1ec069…` — all four as
given. I reverted the claimed spans in each and hashed: fill → **`f07aa7f0a92baae1`**,
window → **`586d49ae174cd245`**, the two digests I doored in Delta Round 3. **Exactly
the claimed spans moved in both files; nothing else.** Fill 321 → 331, window 733 → 753.

**F-D — CURED.** Both drafts now carry the literal `2961a1f` beside the typed date.
`__MAINSHA__` survives in exactly one place, the new binding sentence, where a live
digest is the correct thing to name.

**The digest order — CONFIRMED, and identically.** The fill's `pkg` walk and `PYPIN`'s
`staged` walk are the same expression to the character (`sorted(os.path.relpath(...))`
over `os.walk`, same three exclusions), verified by normalising both and comparing.
The fill joins `"%s  %s\n"` over `pkg`; `PYPIN` joins the same format over `staged`
using `pinned[p]` — and `PYPIN` has already proved `sha256(file) == pinned[p]` for
every path, so the inputs are identical too. **Recomputed independently by me:**
`PKGDIGEST df4f7af92ca64f63`, `MSGDIGEST f5175a7f68e69478` — both exactly what the
banner carries, and the package digest also equals a plain sha256 of the pins file's
own non-`main` lines.

**The three bindings — all three refuse, all in PHASE 1, tree untouched:**

| perturbation | result |
|---|---|
| a staged byte moved, **pins regenerated by hand to match**, banner untouched | `REFUSE: the doored banner does not carry the pins' digest 2b8b9d998c6d4715` — rc 1, **0 dirty**, 0 temps |
| land message **and its snapshot swapped together**, banner untouched | `REFUSE: the doored banner does not carry the land message's digest 3b4d6b2732fa6420` — rc 1, **0 dirty**, 0 temps |
| main moved by an empty commit, **pins' `main` line hand-rewritten**, banner untouched | `REFUSE: the doored banner does not carry the pinned main e857e87` — rc 1, **0 dirty**, 0 temps |

Each is a state that reached `READY` before this round. The old guards alone pass all
three: the pins match the bytes, the message matches its snapshot, live main matches
the pinned main. Only the doored banner catches them.

**Happy path, clone of main `68f5d7a`, `SHA` = that clone's short HEAD:** rc **0**,
**44 dirty**, 40 validated (38 adds, 2 appends), 451-word entry, doors README 52,
captures README 37, 0 temporaries, no `.pydoors-shared.py`, no `.pyc`.

**Census: 76** (round 3: 72) — **PRE 1 / PHASE 1 68 / PHASE 2 2 / PHASE 3 5**. All four
new sites are in PHASE 1: the land-message `cmp`, and `PYPIN`'s three binding checks.
PHASE 2 and PHASE 3 unmoved.

## F-E (SERIOUS, but it fails safe) — NOT CONFIRMED: the ceremony recipe does **not** have two snapshot copies

The brief states *"The ceremony recipe now has TWO snapshot copies after the fill."*
Driven over the whole campaign directory:

- **exactly one file carries the recipe** — `build/evidence2/MAKER-REPORT.md` §D8;
- it carries **exactly one** `cp … -as-doored` line, and it copies **only the banner**:
  `cp build/banner-evidence2.txt build/banner-evidence2-as-doored.txt`;
- `grep -rn 'cp build/land-msg-evidence2.txt'` over the campaign returns **nothing**;
- **`land-msg-evidence2-as-doored` occurs in exactly one file in the entire campaign —
  `build/free-tree-window-evidence2.sh` itself.** No recipe, no prose, no brief names
  the fifth input anywhere a hand would look for it.

A hand following the shipped recipe therefore produces four of the five required
inputs and the window stops at
`REFUSE: …/land-msg-evidence2-as-doored.txt is missing` — **PHASE 1, 0 dirty, nothing
written**, so the failure is safe. But the landing cannot be executed from its own
written instruction, and the recipe's neighbouring sentence, *"The window refuses
without all four"*, is now wrong twice over: there are five doored inputs plus the
ceremony script.

**Cure: one line and one word.** Add
`cp build/land-msg-evidence2.txt build/land-msg-evidence2-as-doored.txt` beside the
banner's `cp`, and change "all four" to name the set. Nothing in the scripts changes.

## Accounting

Diffs **DRIVEN** for both files and proven to be exactly the claimed spans. F-D
**CURED**. Digest order **CONFIRMED**; both digests **independently recomputed and
agreeing**. Three bindings **3 of 3 refuse**, each pre-write at 0 dirty. Happy path
clean; census +4, all in PHASE 1. **One claim NOT CONFIRMED (F-E)** with a one-line
cure, and two cosmetic nits: **N-o** — the brief gives the happy path as `fix_plan
+101 −0`; measured **+103 −0**, because the new binding sentence lengthens the banner
(1015 → 1031 words), so +101 is Delta Round 3's figure carried forward; **N-p** —
`PYPIN`'s three binding checks are whole-banner substring searches, and the banner now
carries three seven-character hex-shaped runs (`68f5d7a`, the F-D literal `2961a1f`,
and `1361667`, which is `SPLITBYTES`), so the `main` check could in principle be
satisfied by the wrong occurrence; anchoring it on the binding sentence costs one
regex. Founder's checkout never run against and never written. No render files in the
real `build/`; no `__pycache__`; no `evidence2-*` temporary left; scratch removed.

SCRIPTS REFUSED

---

# DELTA ROUND 5 — 2026-09-11 03:59 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker 803. Scratch under `/tmp/sd803/`,
`D=` / `LIBRATION_REPO` defaults sed to `/nonexistent` (verified: zero occurrences of the
founder's path survive in either script). The founder's checkout is on C's landing branch
`door-the-door-no-longer-inlines-…` — I cloned from it and checked my clone out on `main`;
I never ran against it and never wrote to it.

**Identity, diff DRIVEN.** Window `796beabe34959e62…`; fill `e2fd1b32c3cff7e6…` and both
drafts unchanged, as claimed. I reverted exactly the three anchor lines and hashed:
**`620eae4be58d2563`**, the window digest I doored in Delta Round 4. **Exactly those
three lines moved** — the file is still 753 lines, so nothing was added or removed.

## N-p — CONFIRMED, and the weakness was live

`PYPIN` now searches for the binding *sentence*, not the bare run:
`"on \`main\` at \`%s\`"`, `"pins digest is \`%s\`"`, `"land message is \`%s\`"`.

Driven with the round-4 window kept as an isolating control — the same file with only
those three lines reverted. In each case the banner and its snapshot were mutated
together so `cmp` still passes, the digest left present as a **raw run**, and only the
anchor phrase removed:

| banner mutation | cured window | round-4 control |
|---|---|---|
| `` on `main` at `68f5d7a` `` → `built from 68f5d7a` (raw run still present, 1 occurrence) | **`REFUSE: … does not carry the pinned main 68f5d7a`** — rc 1, **0 dirty** | **`READY — gate with:`** — rc 0, **44 dirty** |
| `` pins digest is `df4f…` `` → `digest df4f…` (raw run still present) | **`REFUSE: … does not carry the pins' digest df4f7af92ca64f63`** — rc 1, **0 dirty** | **`READY — gate with:`** — rc 0, **44 dirty** |
| restored banner (control) | `READY`, 44 dirty | — |

So the round-4 substring check really could be satisfied by an occurrence outside the
binding — it wrote the whole landing on a banner that no longer bound main — and the
anchored check refuses it before a byte moves. N-p was not merely theoretical.

## The three bindings — re-driven, all still fire

| perturbation | result |
|---|---|
| a staged byte moved, pins **regenerated by hand** to match | `REFUSE: … does not carry the pins' digest 2b8b9d998c6d4715` — PHASE 1, **0 dirty**, 0 temps |
| land message **and its snapshot swapped together** | `REFUSE: … does not carry the land message's digest 4f6da97e243c7773` — PHASE 1, **0 dirty**, 0 temps |
| main moved by an empty commit, pins' `main` line **hand-rewritten** | `REFUSE: … does not carry the pinned main 75e21b8` — PHASE 1, **0 dirty**, 0 temps |

**Happy path, clone of `68f5d7a` checked out on `main`:** rc **0**, **44 dirty**,
`fix_plan` **+103 −0** (N-o's figure, as accepted), pins digest `df4f7af92ca64f63` and
message `f5175a7f68e69478` both found in the doored banner, 0 temporaries.

## F-E — CURED, and the recipe matches the window

`build/evidence2/MAKER-REPORT.md` (`5b376e6eaae4097d…`) gained `## DELTA 4 — the recipe,
corrected by the coordinator (2026-09-11)` at the end. It carries **two** `cp` lines —
banner and land message — and says the window *"refuses without all FIVE inputs (banner,
land message, pins, and the two doored snapshots)"*. **That set is exactly the window's:**
its readable-inputs loop covers `$BANNER $MSG $PINS $DOORED $MSGDOORED $PROV
free-tree-window-ceremony.sh` — seven paths, of which the five the recipe names are the
five an accountable hand produces; `doors-provenance.py` and the ceremony script are
landed campaign tooling that is already there. The recipe's description of `PYPIN` is
accurate to the code.

**"Earlier bytes untouched" — partially driven.** I did not hold the round-4 report bytes,
so I cannot prove this by byte prefix as I do for the appends. What I can show: §D8's
original one-`cp` recipe survives verbatim at its old line 627, and the new section is
appended after everything else. A byte-prefix proof would need the prior digest recorded;
I have kept this round's.

## Accounting

Window diff **DRIVEN** and proven to be exactly the three anchor lines. **N-p CONFIRMED**
with an isolating control showing the old check let a whole landing through. Three
bindings **3 of 3 refuse**, each pre-write at 0 dirty. **F-E CURED**; the corrected recipe
matches the window's inputs and its description of `PYPIN` is accurate. Happy path clean.
**No new findings.** Carried, none blocking: N-a's sibling nits from round 1 (N-b…N-l),
N-k, N-m, and the placeholder-exemption soft spot of §5. Founder's checkout on C's branch,
cloned only, never run against, never written. No render files in the real `build/`; no
`__pycache__`; no `evidence2-*` temporary left; scratch removed.

SCRIPTS SAFE

---

# DELTA ROUND 6 — 2026-09-11 04:02 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker 803. Scratch under `/tmp/sd803/`,
`D=` / `LIBRATION_REPO` defaults sed to `/nonexistent`. The founder's checkout is on C's
landing branch; I cloned from it, checked my clone out on `main`, and never ran against it.

**Identity, diff DRIVEN.** Fill `c0004517cdeab6e6…`, drafts `4727b3581ea17f65…` /
`5f4ee77a2b264f35…`, window `796beabe34959e62…` unchanged — all four as given. I reverted
the `SPLITS` block, the `SPLITLANDINGS` note and the `SPLITCOUNT` description and hashed:
**`e2fd1b32c3cff7e6`**, the fill digest I doored in Delta Rounds 4 and 5. **Exactly those
three spans moved.** Fill 331 → 333 lines.

**The three split markers, by my own glob and walk** — `glob("build/evidence*/pkg")` minus
`realpath(A)`, then `os.walk` skipping `.DS_Store`:

| marker | fill | mine |
|---|---|---|
| `SPLITLANDINGS` | **3** | **3** — `evidence3`, `evidence4`, `evidence5` |
| `SPLITCOUNT` | **12** | **12** |
| `SPLITBYTES` | **1,420,501** | **1,420,501** |

All twelve held-back files end `.md`, so `SPLITNAMES`' `[:-3]` strips a real extension
rather than mangling a name.

**The glob genuinely reaches a package added later — driven both ways:**

| perturbation | result |
|---|---|
| `build/evidence9/pkg/evidence/doors/records-door-115.md` (a **declared** name) | **counted**: `SPLITLANDINGS 4`, `SPLITCOUNT 13`, `SPLITBYTES 1,576,045` — exactly +155,544, the file's own size. rc 0 |
| the same file renamed `x.md` (**undeclared**) | `REFUSE: held back but undeclared in doors-provenance.py: ['x.md']` — rc 1 |

So a later package cannot hide, and cannot ride undeclared.

**Fill without `--write`:** rc 0, **0 placeholders survive**; rendered clause reads
*"staged for the next 3 evidence landings"*. **Happy path, clone of `68f5d7a` on `main`:**
rc **0**, **44 dirty**, `fix_plan` **+103 −0**, 451-word entry, doors README 52, captures
README 37, pins digest and message digest both found in the doored banner, **0 temporaries**.

## Measured-but-unused markers — asked, and answered

The fill reports four: `D132MAIN`, `D132NEW`, `PROBENEW`, `PROBEREDACTIONS`. **Two of
them have a case, and I say so rather than passing them over:**

- **`D132MAIN` — yes, it should appear.** The banner sizes one append and not the other.
  The probe paragraph reads *"`__PROBEADDLINES__` lines appended to the file's
  `__PROBEMAIN__` bytes"*; the D-132 paragraph reads only *"`__D132ADDLINES__` lines"*.
  A reader is told what the first append landed on and not the second, from the same
  measurement set. One marker closes the asymmetry.
- **`PROBEREDACTIONS` — yes, but not as it stands.** The banner types the numeral in
  prose — *"carries **one marked redaction**"* — beside a measured marker that exists for
  exactly that fact. That is the F-13 species this campaign treats seriously: a typed
  numeral standing next to the measurement of itself. But the marker is a guard's verdict
  encoded `1`/`−1`, not a count (my round-1 **N-e**), so substituting it renders "1 marked
  redaction" from a value that would read `1` even if there were two. **Either make it a
  real count of distinct dotted ids in the appended section and use it, or drop it as a
  marker and keep it as the guard it already is** — but do not leave a typed numeral
  beside an unused measurement of the same thing.
- **`D132NEW` and `PROBENEW` — no.** Base plus added is the new size; both components are
  already named or nameable. Genuinely redundant.

None of these is a wrong number: everything the banner states today is true. They are
markers the drafts could bind and do not.

## Accounting

Fill diff **DRIVEN** and proven to be exactly the three claimed spans. Three split markers
**re-derived independently and agreeing**. Glob reach **driven both ways** — a later
package is counted, an undeclared name refuses. Fill and happy path clean; 0 placeholders;
0 temporaries. **No new findings.** One cosmetic observation: `import glob as _glob` sits
at line 216 rather than with the module's other imports at line 23 — it works, and the
inline comment explains why it is there, but it is the only import in the file that is not
at the top. Carried nits unchanged (N-b…N-m, the placeholder-exemption soft spot of §5),
and the two draft-binding recommendations above. Founder's checkout on C's branch, cloned
only, never run against, never written. No render files in the real `build/`; no
`__pycache__`; no `evidence2-*` temporary left; scratch removed.

SCRIPTS SAFE

---

# DELTA ROUND 7 — 2026-09-11 04:04 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker 803, scratch under `/tmp/sd803/`
with `D=` / `LIBRATION_REPO` sed to `/nonexistent`; the founder's checkout (on C's landing
branch) was cloned from and never run against, my clone checked out on `main`.

**Identity, diff DRIVEN.** Banner draft `c35f4846aeb9b1c9…`, land draft `677f9d55d54f31fe…`,
fill `c0004517cdeab6e6…` and window `796beabe34959e62…` unchanged — all four as given. I
reverted the one new span in each draft and hashed: **`4727b3581ea17f65`** and
**`5f4ee77a2b264f35`**, the two draft digests I doored in Delta Round 6. **Exactly that one
sentence moved in each.**

**`D132MAIN` is now bound.** The fill's unused list drops from four to **three** —
`D132NEW`, `PROBENEW`, `PROBEREDACTIONS` — which is the set left unused by design, and
matches my Delta Round 6 recommendation exactly: the two genuinely redundant sizes, plus
the guard verdict that stays a guard.

**Fill without `--write`:** rc **0**. `D132MAIN 8012` and `D132ADDLINES 68` both measured.
**Rendered:** **0 placeholders** in either file; `8012` occurs **exactly once** in each —
banner *"68 lines appended to the file's 8012 bytes"*, message *"68 lines onto 8012
bytes"* — so the second append is now sized the way the first always was, and the
asymmetry I named is closed. **Duplication guard clean on both**: banner 1038 words,
0 repeated; message 893 words, 0 repeated.

**Happy path, clone of `68f5d7a` on `main`:** window rc **0**, **44 dirty**, 451-word entry,
doors README 52, captures README 37, pins digest and message digest both found in the
doored banner, **0 temporaries**, no `.pydoors-shared.py`, no `.pyc`. `fix_plan` is
**+104 −0** — one line more than Delta Round 6's +103, because the banner gained a wrapped
line (1031 → 1038 words). Derived, not typed; the +103 figure is now superseded.

## Accounting

Both draft diffs **DRIVEN** and proven to be exactly the one claimed sentence each. The
`D132MAIN` binding **CONFIRMED** and rendering correctly in both files. **No new
findings.** Carried nits unchanged (N-b…N-m, the `import glob` placement of Delta Round 6,
the placeholder-exemption soft spot of §5) — none blocking. Founder's checkout cloned only,
never run against, never written. No render files in the real `build/`; no `__pycache__`;
no `evidence2-*` temporary left; scratch removed.

SCRIPTS SAFE

---

# DELTA ROUND 8 — 2026-09-11 04:25 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker 803, scratch under `/tmp/sd803/`
with `D=` / `LIBRATION_REPO` sed to `/nonexistent`. The founder's checkout (on C's landing
branch) was cloned from and never run against; my clone was checked out on `main`. **No
real sealed file was opened at any point** — the two decoys below are files I created in my
own scratch package copy, carrying my own dummy bytes, named so as to match the wall.

**Identity, diff DRIVEN.** Window `d1ed1979a5687358…`; fill `c0004517cdeab6e6…` and both
drafts unchanged, as claimed. I reverted the `NEVER_OPEN_SUBSTR` parse block, the `walled`
line and the print line, and hashed: **`796beabe34959e62`**, the window digest I doored in
Delta Rounds 5–7. **Exactly those three spans moved.** Window 753 → 759 lines.

**The oracle, read rather than restated.** `tools/session.py` on `main` carries
`NEVER_OPEN` with **4** entries and `NEVER_OPEN_SUBSTR = ("DOSSIER", ".env")` with **2**.
The happy path prints exactly `-- no sealed path (12 checked) and no never-open path
(4 walls, 2 name substrings) in the package` — both counts derived from the file, neither
typed.

## Package side — the wall now catches what it names

Two decoys added to my scratch package copy, then the banner **re-filled and
re-snapshotted** so the pins and the doored-banner bindings all pass and the refusal has to
come from `PYSEAL` itself:

| window | result |
|---|---|
| **cured** | **`REFUSE: the package touches never-open path(s): ['evidence/captures/DOSSIER-notes.md', 'evidence/captures/settings.env']`** — rc 1, **0 dirty**, both named, refusal raised by `PYSEAL` in PHASE 1 |
| **round-7 control** (same file, only the three spans reverted) | **no wall refusal at all** — it ran past `PYSEAL`, copied the package, and was stopped only in PHASE 3 by the dirty count: `REFUSE: dirty paths 45 != expected 46`, with **45 paths already written** |

**And the count is 45, not 46, for a reason that sharpens the finding.** `git check-ignore`
on this repository matches `evidence/captures/settings.env` — a `.env`-named path is
**ignored**, so it does not appear in `git status --untracked-files=all` at all. Under the
round-7 window that file lands in the working tree and is **invisible to the read-back that
was the only thing left to catch it**; the discrepancy the dirty count reported was the
*absence* of the file it could not see. The substring check is therefore not a tidier
message — it is the only guard in the window that sees a `.env`-named path.

## Tree side — the parse is symmetric

`NEVER_OPEN_SUBSTR` removed from a scratch clone's `tools/session.py`, committed, re-filled,
re-snapshotted, run; then the same with an empty tuple:

| tree | result |
|---|---|
| constant **absent** | `REFUSE: could not read NEVER_OPEN_SUBSTR from tools/session.py` — rc 1, **0 dirty** |
| constant **empty** | `REFUSE: NEVER_OPEN_SUBSTR parsed to an empty set` — rc 1, **0 dirty** |

Symmetric with `SEALED` and `NEVER_OPEN`: a regex that fails refuses rather than yielding an
empty set and printing that the check passed. This is the F-10 shape, now closed on all
three constants.

**Happy path, clone of `68f5d7a` on `main`:** rc **0**, **44 dirty**, `fix_plan` **+104 −0**,
451-word entry, doors README 52, captures README 37, pins and message digests both found in
the doored banner, **0 temporaries**, no `.pydoors-shared.py`, no `.pyc`. A final control
run after restoring every mutation returns `READY`, 44 dirty.

## Accounting

Window diff **DRIVEN** and proven to be exactly the three claimed spans. **Package side
CONFIRMED**, with an isolating control showing the round-7 window wrote 45 paths — one of
them a `.env`-named file git itself hides — where the cured window refuses at 0 dirty.
**Tree side CONFIRMED** both ways. Happy path clean. **No new findings.** Carried nits
unchanged (N-b…N-m, the `import glob` placement, the placeholder-exemption soft spot of §5)
— none blocking. Founder's checkout cloned only, never run against, never written; no real
sealed path opened. No render files in the real `build/`; no `__pycache__`; no `evidence2-*`
temporary left; scratch removed.

SCRIPTS SAFE

---

# DELTA ROUND 9 — 2026-09-11 04:44 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker 803, scratch under `/tmp/sd803/`
with `D=` / `LIBRATION_REPO` sed to `/nonexistent`. The founder's checkout is back on `main`
at `4133a2b`; I cloned from it and never ran against it. **B1's real renders in `build/`
were never touched** — `banner-evidence2.txt`, `land-msg-evidence2.txt` and
`evidence2-package-pins.txt` hash the same at the close of this round as at its open
(`89b30f3c13ba` / `af4576ef4b5a` / `da658e038680`); every run of mine used scratch copies.

**Identity, diff DRIVEN.** Window `73351d86a33acbeb…`; fill and both drafts unchanged. I
reverted the trap line, the `PYANCHOR` order block, the pre-proof block and the post-run
compare — **and one span the brief folded into the order block, the extraction of the four
anchors into a named `ANCHORS` tuple**, which my first revert missed and the digest caught.
With all five reverted: **`d1ed1979a5687358`**, the window digest I doored in Delta Round 8.
**Exactly those spans moved.** Window 759 → 783 lines.

**Census: 78 → 81.** `PRE 1 / PHASE 1 72 / PHASE 2 3 / PHASE 3 5` (was `1 / 70 / 2 / 5`).
**+2 in PHASE 1** — the anchor-order refusal and the pre-proof's generator failure — and
**+1 in PHASE 2**, the post-run digest compare. That third one is the only exit this
campaign has added to the write phase since Delta Round 1, and it is inherently post-write:
it compares the README that was just written. Its message says so in as many words
(*"the package and the tree are written — inspect before re-running"*), which is the right
shape for a read-back.

## The mirror is faithful — measured, not assumed

Built by hand the way the window builds it, then compared against the tree it stands for:

| | mirror | tree |
|---|---|---|
| `git ls-tree --name-only HEAD evidence/doors/` | **51 paths** | **51 paths** — `diff` empty, byte for byte |
| untracked under `evidence/doors/` | **2** | the 2 staged door files |
| `.md` files present | 53 | 51, + the 2 staged = 53 |

So the tracked/untracked partition `PYDOORS` keys `NEW` on is the same partition PHASE 2
sees. The mirror is not an approximation of the write phase; it is the same question.

## B3's three arms — all three refuse in PHASE 1, 0 dirty, 0 temporaries

| arm | result |
|---|---|
| **1 — two anchors swapped**, every count still 1 | **`REFUSE: the doors README's anchors are out of order: [...]`** — rc 1, **0 dirty**, no pre-proof directory left. This is B3's F-1 exactly, and it is closed by the count-independent check. |
| **2 — an anchor doubled** | `REFUSE: doors README anchor '**A split that sums is not a check.**' occurs 2 times, not once` — rc 1, **0 dirty** |
| **3 — counts AND order both hold, generator still refuses** | **`REFUSE: the doors README generator fails on a mirror of what PHASE 2 will see:`** followed by the generator's own words, `REFUSE: the doors README line-count sentence matched 0 times, not once.` — rc 1, **0 dirty** |

Arm 3 is the one that earns the pre-proof. I built it by moving the line-count sentence
*inside* the span `PYDOORS` splices (between `## Counted here` and `**A split that sums**`),
leaving its match count at 1 and all four anchors in strictly increasing order. **`PYANCHOR`
passes it** — it asserts the four anchors' positions but only the line-count sentence's
*count*, never its position, so the residual gap is of exactly the species B3 named. The
pre-proof catches it anyway, by running the real generator on the real shape. A check that
runs the thing beats a check that describes it.

## Determinism, and the midnight question — asked, and answered honestly

`PYDOORS` stamps `datetime.date.today()` into its headline. Driven:

- **Within a day: deterministic.** Two independently built mirrors, same date, produce
  byte-identical READMEs — digest `fe3a51104c85fd1a`, which is also the digest the happy
  path's own pre-proof printed. My hand-built mirror reproduces the window's exactly.
- **Across a calendar day: the digest changes**, and the **only** differing bytes are the
  one line `**52 files, measured 2026-09-11.**` → `2026-09-10`. Everything else is identical.

**So if the run crosses midnight between the pre-proof and PHASE 2, the post-run compare
refuses — after the whole landing is written.** The gap is sub-second in practice (the two
run about a hundred lines apart in the same script), and the failure is a false alarm on a
correct landing rather than a missed defect, so I record it as a **nit (N-q)**, not a
finding. The one-line mitigations, either of which closes it: capture `date +%F` once in
PHASE 1 and pass it to both runs, or compare the two READMEs with the `measured` line
normalised. The window already carries a sibling of this hazard — the banner-date guard at
PHASE 1 and the log entry's own stamp — so a single "the day is fixed at PHASE 1" decision
would settle all three.

**One concern of mine that measurement dismissed.** The trap's last command is
`[ -n "$PRE" ] && rm -rf "$PRE"`, which returns 1 whenever the window exits before the
pre-proof is built. I expected that to poison the exit status under `set -e`. Driven on a
minimal reproduction: **it does not** — the shell exits 0. No finding; I record it because I
suspected one.

**Happy path, clone of `4133a2b` on `main`:** rc **0**, **44 dirty**, `fix_plan` **+104 −0**,
451-word entry, doors README 52, captures README 37, pre-proof digest `fe3a51104c85fd1a`
printed and matched by the real run, **0 temporaries and 0 pre-proof directories left**.

## Accounting

Window diff **DRIVEN** and proven to be exactly the claimed spans plus the `ANCHORS`
refactor. Mirror fidelity **measured** — `ls-tree` identical, partition identical. **B3's
three arms all refuse in PHASE 1 at 0 dirty**, including one that passes every `PYANCHOR`
check and is caught only by running the generator. Determinism **confirmed within a day**;
the midnight crossing **named as N-q** with its cure. Census **78 → 81**, the one new
write-phase exit being a read-back that names what it wrote. **No new findings.** Carried
nits unchanged (N-b…N-m, the `import glob` placement, the placeholder-exemption soft spot of
§5). Founder's checkout cloned only, never run against, never written; **B1's real renders
byte-identical at open and close**. No `__pycache__`; no `evidence2-*` temporary or
pre-proof directory left; scratch removed.

SCRIPTS SAFE

---

# DELTA ROUND 10 — 2026-09-11 05:04 IST

Same door, `claude-opus-5[1m]`, maximum effort, worker 803, scratch under `/tmp/sd803/`
with `D=` / `LIBRATION_REPO` sed to `/nonexistent`. Founder's checkout on `main` at
`4133a2b`, cloned from and never run against. **B1's real renders were not touched**: they
had already moved under the ceremony between rounds (`banner` `89b30f3c13ba` →
`45f6e5a42292`, `land message` `af4576ef4b5a` → `20aac60c8e84`, pins unchanged at
`da658e038680`), and they hash the same at my close as at my open. Every run of mine used
scratch copies.

**Identity.** Drafts `f570d9bde34252ba…` / `912b9e6b453d9209…`; fill `c0004517cdeab6e6…`
and window `73351d86a33acbeb…` unchanged — all four as given.

**The three markers are gone from both drafts and still measured.** `__SPLITCOUNT__`,
`__SPLITBYTES__` and `__SPLITNAMES__` occur **zero** times in each draft; `__SPLITLANDINGS__`
occurs **once** in each and renders *"staged for the next 3 evidence landings"*. The fill
still measures all four and now reports six markers measured-but-unused —
`D132NEW, PROBENEW, PROBEREDACTIONS, SPLITBYTES, SPLITCOUNT, SPLITNAMES` — exactly the
previous three plus these three.

**The banner door's reason is corroborated by my own measurement.** I measured the
held-back set at **12 files / 1,420,501 bytes** in Delta Round 6 and at **13 /
1,514,887** now. The numbers moved twice between my own rounds, on sources that grow as
their doors append. Dropping them from a banner that is doored and then landed is the right
call; the replacement prose carries no numeral and says the later landings count and size
them.

**Fill without `--write`:** rc **0**. **Rendered:** **0 placeholders** in either file;
**duplication guard clean on both** — banner 1051 words, land message 900 words, 0 repeated
in each.

**The width claim, stated precisely.** There is **no 80-column guard in either script**; the
only width mechanism is `textwrap.wrap(…, 76)` in the banner insertion. Measured where that
applies: the banner **as inserted into `fix_plan.md`** is **100 lines, longest 78, zero over
80** — the wrap plus its `"> "` prefix, exactly. So the check that exists holds. The **land
message is not width-constrained and does not hold to 80**: 42 body lines over 80, longest
146, subject 96 — which is **F-9**, carried and ruled cosmetic since round 1, and which sits
inside the repository's own habit (the last 40 landed subjects run to 325 characters, median
118). I record it as "no such check exists" rather than "the check holds".

**Trailer holds.** The land message ends with its two attribution lines intact and a blank
line after the subject.

**Happy path, clone of `main` at `4133a2b`:** rc **0**, **44 dirty**, `fix_plan` **+102 −0**
(two lines shorter than Delta Round 9's +104, because the banner no longer carries the
held-back names), 451-word entry, doors README 52, captures README 37, pre-proof digest
`fe3a51104c85fd1a` printed and matched, **0 temporaries and 0 pre-proof directories left**.

## Accounting

Three markers **confirmed removed from both drafts and still measured**; `SPLITLANDINGS`
renders. Fill and both renders clean; splice guard clean on both. Width claim **answered
precisely** — held where a check exists, absent where it does not. Trailer intact. Happy
path clean. **No new findings.** Carried nits unchanged (N-b…N-m, N-q's midnight window, the
`import glob` placement, the placeholder-exemption soft spot of §5). Founder's checkout
cloned only; **B1's real renders byte-identical at my open and my close**; no
`__pycache__`; no `evidence2-*` temporary or pre-proof directory left; scratch removed.

SCRIPTS SAFE
