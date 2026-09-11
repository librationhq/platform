# BANNER DOOR — landing B2, the SECOND EVIDENCE landing (`build/evidence3/`)

**Model:** Claude Fable 5.1 — `claude-opus-5[1m]`. **Effort:** maximum.
**Door:** banner door for `build/banner-evidence3.txt`, `build/land-msg-evidence3.txt`,
`build/evidence3-package-pins.txt` and the log entry the window generates. A checker, never a
maker: I edited nothing but this file.
**Ran:** 2026-09-11, 06:0x → 06:3x local. **Worker id:** `SPINE_TEST_WORKER=941` (mine alone).
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB2/` — two clones of the
founder's checkout (`clone`, `mirror`), the extracted `pydoors.py` and `py2.py`, and one
generated log entry. Removed at the close.
**Founder's checkout** `/Users/deepankerseth/Work/Libration AI Platform` — read only, never
written to, never executed in. **No `free-tree-window-*.sh` was run at any point**, per my
charge; §7's diff figure is reconstructed from the window's own code and says so.

*Every number below is from a command I ran. Where a figure is the maker's or a door's, it says
so and is measured beside it.*

---

## 0. WHAT I READ, MEASURED FIRST

`shasum -a 256 … | cut -c1-16`, and `wc -c`:

| object | bytes | sha256[:16] | charge says | |
|---|---|---|---|---|
| `build/banner-evidence3.txt` | **7,703** | **`4ef9f9ae7185239a`** | `4ef9f9ae7185239a`, 7,703 | ✓ |
| `build/land-msg-evidence3.txt` | **6,696** | **`71b6b23fa1f456ec`** | `71b6b23fa1f456ec`, 6,696 | ✓ |
| `build/evidence3-package-pins.txt` | 674 | **`8056f33a808d9587`** | `8056f33a808d9587` | ✓ |
| `build/banner-evidence3-draft.md` | 7,048 | `eb8a54bb3785f0b3` | `eb8a54bb3785f0b3` | ✓ |
| `build/land-msg-evidence3-draft.txt` | 5,917 | `2c7a998cdcf49e35` | `2c7a998cdcf49e35` | ✓ |
| `build/fill-banner-evidence3.py` | 35,024 | `eaca87b09c53620c` | `eaca87b09c53620c` | ✓ |
| `build/free-tree-window-evidence3.sh` | 49,493 | `5d223097e49fe7c4` | `5d223097e49fe7c4` | ✓ |
| `build/doors-provenance.py` | 6,415 | `daae31763eef0e41` | 65 entries | ✓ **65** |
| `build/free-tree-window-ceremony.sh` | 20,141 | `8d18b770fbf7c31c` | — | |

**No digest differs from the charge.** The pins' first line is
`main  3e16142e209bf23a42a4dadbb040941188046640`, then exactly 6 `<sha256>  <path>` lines. The
founder's checkout is on `main` at `3e16142`, `git status --porcelain` = **0**, at my start and
at my close.

The fill was run **without `--write`**, from `/Users/deepankerseth/Work/libration-campaign` with
`LIBRATION_REPO=` my clone: rc 0, 38 markers derived, **zero markers measured and unused**. It
wrote nothing. Two of its markers no longer agree with the filled artifacts — §2.7 and §9 R2.

---

## 1. THE THREE BINDINGS — RE-MEASURED FROM THE BYTES

The banner's first paragraph: *"Measured on `main` at `3e16142`; the land message is
`71b6b23fa1f456ec` and the pins digest is `89918a5740191428`. The window re-derives all three
and refuses unless this text carries each one in its own binding sentence."*

| binding | what I measured | banner says | |
|---|---|---|---|
| `main` | `git rev-parse --short main` in the founder's checkout = **`3e16142`**; the pins' `main` line is the 40-hex of the same commit | `3e16142` | ✓ |
| the land message | `sha256` of `build/land-msg-evidence3.txt` as it stands = **`71b6b23fa1f456ec`** | `71b6b23fa1f456ec` | ✓ |
| the pins' set digest | `sha256` over `"%s  %s\n" % (digest[p], p)` for the six paths **sorted**, first 16 = **`89918a5740191428`** | `89918a5740191428` | ✓ |

Each is anchored on its own sentence in `PYPIN`, searched whitespace-squashed: `on \`main\` at
\`<sha>\``, `land message is \`<digest>\``, `pins digest is \`<digest>\``. All three anchors are
present in the banner text. The six per-file `` `name` `digest` `` pairs are present too, and the
six pin digests equal the six file digests I hashed myself. **The bindings hold.**

**The line-order sentence is accurate.** It is not in the banner — `grep -c order
build/banner-evidence3.txt` → **0** — it is the `PKGDIGEST` marker description in
`build/fill-banner-evidence3.py`: *"THE LINE ORDER OF THE FILE IS NOT BOUND: the window rebuilds
this string from the pins it PARSED, sorted, so a pins file whose lines are reversed yields the
same digest and reaches READY."* Read from the code: `PYPIN` builds `pkgdigest` over `staged`,
which is `sorted(...)`, and the fill builds it over `pkg`, also sorted. **The file's line order
never enters either digest, and the sentence says exactly that.** What it does bind — the set —
is enforced: a repeated path and a second `main` line each refuse by name, and each per-file
digest is anchored on its own file name so one cannot satisfy another. B2's scripts door drove
the reversal to `READY` (DELTA ROUND D-4); the description was corrected in DELTA 6 §K4 and is
now true as written.

---

## 2. THE BANNER, CLAIM BY CLAIM

Quotations are from `build/banner-evidence3.txt` at `4ef9f9ae7185239a`.

### 2.1 The head

> *"6 files are added under `evidence/doors/` and **not one landed line moves** — **9 paths in
> all**, counting this banner, `session/HANDOFF_LOG.md`, and the doors README the shared
> generator re-derives. 726921 bytes of records."*

- **6 files** — `find build/evidence3/pkg -type f` → **6**, all `.md`, all under
  `evidence/doors/`. Every one absent from `git ls-tree -r --name-only main`: **0 collisions**.
  `ADDS` = 6. ✓
- **9 paths** — driven, not reasoned. I applied the package to a clone of `3e16142`, re-derived
  the README with the generator sed-extracted from the ceremony script, appended the entry the
  window's own `PY2` block generates and inserted the banner with the window's own insertion
  code. `git status --porcelain --untracked-files=all | wc -l` → **9**: `M` on
  `evidence/doors/README.md`, `fix_plan.md`, `session/HANDOFF_LOG.md` and `??` on the six. ✓
  `TOTALPATHS` = 9.
- **726921 bytes** — `find … -exec stat -f %z` summed: 40,297 + 97,312 + 155,544 + 85,686 +
  160,892 + 187,190 = **726,921**. ✓
- **"not one landed line moves"** — **ADV 1.** True of the six staged paths; over the nine the
  same sentence counts it is not. `git diff --numstat` on my reconstruction:
  `evidence/doors/README.md` is **`6 6`** — six landed lines replaced — and
  `session/HANDOFF_LOG.md` is **`37 0`**, an append to a landed file. See §8.1.

> *"There is no append here and no edit: every staged path is an addition, and a staged path
> that already exists on `main` refuses the window before a byte is copied, which is a stronger
> law than the byte-prefix proof an append needs because it has nothing to prove."*

- **"every staged path is an addition"** — ✓, driven above.
- **The refusal exists and fires before a copy.** `PYPKG` in PHASE 1: `edited = [f for f in pkg
  if f in tracked]` → `REFUSE: this landing EDITS NOTHING; these staged paths already exist on
  main`. The fill carries the same check. B2's scripts door drove both (§4 rows 13, 13b), each
  at **0 dirty**. ✓
- **"There is no append here and no edit"** — **ADV 1**, as above.

### 2.2 Why these files are here, and the split rule

> *"The founder's ruling 3 of 2026-09-05 put the campaign's evidence in the repository… The
> backlog is split across evidence landings by what was final when each package was staged and
> by what fits under that cap — **not** by a rule that keeps one landing's own door reports
> together, which this split does not honour and does not claim to: the ruling landing's reports
> and the manifest2 landing's each ride two different evidence landings."*

**TRUE, and it is the cured sentence.** The maker's §1 asserted the opposite rule (*"a landing's
reports are never split apart from one another"*); B2's scripts door F-7 and B3's code door
found it false and DELTA 4 §G4 retired it in all six drafts. Driven by my own walk over
`build/*/doors/` and `build/evidence*/pkg/` against `main`:

| landing | its door reports | where they ride |
|---|---|---|
| the ruling landing | `banner-door-ruling` | **on `main`** (B1, #149) |
| | `code-door-ruling` | **B2** |
| the manifest2 landing (C, #148) | `code-door-manifest2`, `scripts-door-manifest2` | **B2** |
| | `banner-door-manifest2` | `build/evidence5/pkg` |

Two landings' reports are split. ✓ **No typed ordinal or fraction survives**: `ORDINAL`,
`SHARE`, `BACKLOGCOUNT`, `BACKLOGBYTES` and `PKGSWITHDOORS` are all derived.

> *"13 reports, 1518588 bytes, staged across 3 packages and not yet landed. This is the first of
> them and carries 47.9 % of those bytes."*

- **13** = 6 staged here + 7 held back. ✓ (§2.7)
- **1518588** = 726,921 + 791,667. ✓ summed from disk.
- **3 packages** — `build/evidence3/pkg`, `build/evidence4/pkg`, `build/evidence5/pkg` hold at
  least one door report absent from `main`. `build/evidence2/pkg` holds two door reports and
  **both are now on `main`** (`banner-door-ruling.md`, `records-door-146.md` — B1 merged), so it
  contributes none. ✓
- **first** — sorted by directory name, `evidence3` precedes `evidence4` and `evidence5`. ✓
- **47.9 %** — 726,921 / 1,518,588 = **47.8682 %** → one decimal, 47.9. ✓ A division, not a word.

### 2.3 The reports, and what they are

> *"`code-door-evidence2` (code doors), `code-door-manifest2` (code doors), `code-door-ruling`
> (code doors), `scripts-door-evidence2` (scripts doors), `scripts-door-manifest2` (scripts
> doors), `scripts-door-phase2` (scripts doors) — 3 code doors and 3 scripts doors, each placed
> by the shared generator's own prefix rules rather than by hand."*

**✓ DRIVEN, by running the generator** — see §6. Not read from the marker: I sed-extracted
`PYDOORS` (116 lines) from `build/free-tree-window-ceremony.sh`, copied the six into a clone's
`evidence/doors/` and ran it. The regenerated table reads `code doors 9` (was 6) and
`scripts doors 4` (was 1): **+3 and +3, nothing else moves.**

> *"They are the ruling landing's code door, the identity landing's phase-2 scripts door, the
> evidence landing's own two, and the manifest2 landing's own two."*

**✓** Each staged file has exactly one source under `build/*/doors/`, and the directory names the
landing: `build/ruling/doors/code-door-ruling.md`,
`build/identity/doors/scripts-door-phase2.md`, `build/evidence2/doors/{code,scripts}-door-evidence2.md`
(B1, #149), `build/manifest2/doors/{code,scripts}-door-manifest2.md` (C, #148). The fill refuses
unless exactly one source exists per basename. ✓

> *"the first two were staged and held back once already, by the same cap that splits this one."*

**CORROBORATED, not fully retrievable.** `build/ruling/doors/code-door-ruling.md` was written
2026-09-10 18:14 — **after** `build/banner-ruling.txt` (17:41) — so it cannot have been held back
from the ruling landing; it was first available for B1. B1's own landed banner
(`build/banner-evidence2-as-doored.txt`) says *"**More door reports are deliberately held back** —
the ones staged for the later evidence landings… because the records door reads the whole diff
inlined and refuses above its own cap"*. That is one hold-back, from B1, by the same cap, for
both files. I can corroborate **once**; I cannot retrieve a second, and the sentence claims only
one. **Driven as far as the record goes; nothing contradicts it.**

> *"Each file's `sha256`, first sixteen: …"* (six pairs)

**✓** Every one equals my own hash and the pins line for that path:
`5347bef3ff357f34`, `f4a41b2bb481bdb4`, `052c61336d35b2b6`, `9a4a92b3891a7016`,
`0ef1be098a692a53`, `c1a4a15349060710`.

> *"The window re-hashes every one against its pins **and** against this banner's own text, so a
> byte that moved between the fill and the window refuses twice."*

**✓** `PYPIN` does both: `moved = [p for p in staged if digest[p] != pinned[p]]`, and
`absent = [p for p in staged if squash("\`%s\` \`%s\`" % (name, digest[p][:16])) not in flat]`
over the **doored** banner. Two independent refusals. B2's scripts door drove the second with
the pins hand-regenerated to match a moved byte: it still refused (D3 regression sweep).

### 2.4 The directory counts itself

> *"`evidence/doors/` holds 52 reports before this landing and 58 after."*

**✓** `ls evidence/doors/*.md | grep -vc README` on my clone of `3e16142` → **52**. After the
copy the mirror holds **58**, and the generator's own line prints `58 files`.

> *"Its README re-derives its own count, its kind table and its per-file provenance split —
> **31** written by the door itself, **10** the coordinator's record of a door that reported by
> message, **17** whose typing this landing does not claim to know — from the directory as it
> stands after the copy, rather than being told what it holds."*

**✓ DRIVEN.** The generator printed
`-- doors README re-derived: 58 files, 31 door / 10 coordinator / 17 unestablished`, and
31 + 10 + 17 = 58. The rewritten README says `**58 files, measured 2026-09-11.**` and
`**18 + 20 + 9 + 4 + 4 + 3 = 58.**` Its prose paragraph updates itself from *52 / 25* to
*58 / 31* in the same hunk. The whole diff for that file is **`6 6`** — no other line moves.

> *"Every report carried here is declared `PROV_DOOR`… The generator refuses any file in that
> directory whose provenance is undeclared, so a carried report cannot arrive anonymously."*

**✓** `build/doors-provenance.py` holds **65** entries (38 `door` / 10 `coordinator` /
17 `unestablished`); all six staged basenames are present and all six are `PROV_DOOR`. The 38
minus the 31 in the after-set are exactly the 7 held back. The refusal is real and was driven by
B2's code door on three fresh clones (`REFUSE: evidence/doors holds file(s) whose provenance is
undeclared: [...]`).

### 2.5 The guards

> *"0 telephone hits over the package, and 0 occurrences of the one address the guard already
> pins under `evidence/`."*

**✓** The fill execs `main`'s own `packages/spine/pii.py` and reads `_COMMIT_TRAILER` out of
`main`'s own `test_fictional_register.py`: `PHONEHITS 0`, `PINNEDTRAILER 0`. The window's
`PYPKG` repeats it before a byte is copied. B2's code door drove the negative control — a bare
ten-digit run appended to a carried report makes the guard fail and name the file without
printing the value.

> *"0 occurrences of either retired claim string, read from the guard's own tuple rather than
> typed here."*

**✓** I read both strings programmatically from `main`'s `packages/spine/tests/test_corpus.py`
`stale` tuple (two strings, 23 and 24 characters; never typed and never printed here) and counted
them over the package: **0 / 0**. Over the banner: **0 / 0**. Over the land message: **0 / 0**.
Over **this report**: **0 / 0**.

> *"35 occurrences of the six spellings of the never-open wall — `tools/session.py`'s four
> `NEVER_OPEN` names and its two `NEVER_OPEN_SUBSTR` name substrings, the set that file's own
> line 591 enforces — appear inside 5 of these reports."*

**✓ RE-COUNTED, by my own fixed-string pass under the stated rule.** From
`main:tools/session.py`: `NEVER_OPEN` parses to **4** names, `NEVER_OPEN_SUBSTR` to **2** — six
spellings. **Line 591 reads exactly `    walls = NEVER_OPEN + NEVER_OPEN_SUBSTR`.** Counting all
six as strings over the package:

| file | occurrences |
|---|---|
| `code-door-evidence2.md` | 6 |
| `code-door-manifest2.md` | 2 |
| `code-door-ruling.md` | 7 |
| `scripts-door-evidence2.md` | 8 |
| `scripts-door-manifest2.md` | 12 |
| `scripts-door-phase2.md` | 0 |
| **total** | **35 in 5 files** |

Exactly `WALLQUOTES` / `WALLFILES`. ✓ I did not print the names.

> *"**None is a reference to a real walled file, and no staged path is behind a wall** — which
> the window proves separately, over the same six walls, and refuses on."*

**✓ on the second half, CARRIED on the first.** The window's `PYSEAL` parses both tuples and
refuses on `walled = [p for p in staged if any(w.strip("/") in p for w in walls)]`; all six
staged paths are `evidence/doors/*.md`, so none can be. The classification of all 35 is a
reading, and two independent doors did it line by line: B2's code door (D3, *"I read all 35 line
by line"*) and B2's scripts door (§7). Both concluded zero point at a real walled file. **I did
not re-read all 35 — I am relaying two doors' concurring readings, and the banner claims no
more than they verified.**

> *"The count is of the six wall spellings as strings; none of these falls inside a longer word
> such as `os.environ`."*

**✓ DRIVEN.** `os.environ` occurs **0** times in the package, so the `.env` substring has no
in-word occurrence here. The marker renders the "none" branch correctly.

> *"3 staged files quote the fill-marker token shape — `code-door-ruling`,
> `scripts-door-evidence2`, `scripts-door-manifest2` — and each is a verbatim record whose
> subject is that shape, counted and reported, never filled."*

**✓ DRIVEN independently.** `__[A-Z][A-Z0-9_]*__` over each staged file: `code-door-ruling` **8**
distinct tokens, `scripts-door-evidence2` **10**, `scripts-door-manifest2` **5**; the other three
**0**. Exactly the three named. The window's `PYTOK` counts and names them rather than filling
them, and refuses any token outside `evidence/doors/`.

### 2.6 The two copies that are not byte-for-byte

> *"4 of the 6 carried reports are byte-identical to the door's own file under `build/*/doors/`
> — driven per file at fill time, not asserted."*

**✓ DRIVEN by me, per file.** `cmp` staged vs source: `code-door-ruling`,
`scripts-door-evidence2`, `scripts-door-manifest2`, `scripts-door-phase2` are **identical**;
the other two differ. `BYTEFORBYTE` = 4. The fill's check is real and binds staged bytes to the
live source — including the strict-prefix case that closed B2's code door SERIOUS 1.

> *"ids dotted in copy: 2 — `code-door-evidence2.md` line 73 (a review id, quoted by the door
> that checked B1's own redaction); `code-door-manifest2.md` line 1462 (a ten-hex-digit blob sha
> that happens to be all decimal digits) — and, at line 3 of each, the `> *Landed copy, marked
> redaction: …*` note."*

**✓ EXACT.** `diff` source vs staged, both files, whole output:

```
code-door-evidence2.md
  2a3,4
  > > *Landed copy, marked redaction: the one GitHub review id quoted in this report …*
  >
  71c73
  < 2. `51663·07677` → `51663·07677` — **the one declared redaction, one span.**   [source side dotted by me; it is bare in the file]
  ---
  > 2. `51663·07677` → `51663·07677` — **the one declared redaction, one span.**

code-door-manifest2.md
  2a3,4
  > > *Landed copy, marked redaction: the one ten-digit git blob sha prefix quoted …*
  >
  1460c1462
  < 198b94252b  §4.7=2087      21658·03894  §4.7=1110      2a2ce8dd5e  §4.7=1110   [source side dotted by me; it is bare in the file]
  ---
  > 198b94252b  §4.7=2087      21658·03894  §4.7=1110      2a2ce8dd5e  §4.7=1110
```

*(In the two `<` lines above I have written the source's bare ten-digit run in its dotted
form, because this report is itself a door report that a later landing carries and the tree's
person-data guard reads a bare ten-digit run as a telephone number. The files themselves carry
the bare run on the source side and the dotted run on the staged side, which is the whole of
what the diff shows.)*

Two hunks each: a 2-line insertion at line 3, and **one substituted span** — one U+00B7 inserted
after the fifth digit. The copy's line numbers **73** and **1462** are the source's 71 and 1460
shifted by the note's two lines. Both are the banner's figures to the line. Neither bare form
survives anywhere in the package.

> *"the `> *Landed copy, marked redaction: …*` note that `origin/main` already carries at line 3
> of `records-door-143` and `evidence/identity/harness/research/probe-best-after-ci.md` —
> measured over `main`, and that is the whole precedent. 3 further landed files carry the phrase
> `Landed copy, marked redaction` somewhere else in their prose… because a banner that counted
> them as precedent would be citing four where `main` has one."*

**✓ TRUE, and I drove it over every `.md` on `main`:**

| file on `main` `3e16142` | note at line 3? | first hit |
|---|---|---|
| `evidence/doors/records-door-143.md` | **YES** | 3 |
| `evidence/identity/harness/research/probe-best-after-ci.md` | **YES** | 3 |
| `evidence/doors/records-door-145.md` | no — prose | 63 |
| `evidence/doors/code-door-manifest.md` | no — prose | 91 |
| `evidence/doors/records-door-144.md` | no — prose | 155 |

`NOTEPRECEDENT` and `NOTEQUOTED` = 3. Line 3 of `records-door-143.md` begins
`> *Landed copy, marked redaction:` and the two new notes match its skeleton. **The banner is
right, and its warning is the exact defect its own land message commits — §3.3, R1.**

> *"**Strip those two inserted lines and undo the one dot and each copy is its source, byte for
> byte** — driven, not asserted, and the fill refuses if a dotted copy arrives without its
> note."*

**✓** The round trip is in the fill as executable code
(`"\n".join(ol[:2] + ol[4:]) != src.decode().replace(bare, dot)` → refuse), and both this
landing's doors drove it in Python independently. The missing-note refusal was driven by B2's
code door (D4) and its message names the true precedent: *"the convention records-door-143.md
and probe-best-after-ci.md carry at line 3"*.

**NIT A** — carried from B2's scripts door §6 and confirmed: `DOTTEDNOTE`'s line number is
`next(i for i, l in … if dot in l)` — the **first** line carrying the dotted form, not
necessarily the edited one. `code-door-evidence2.md` carries it on lines 73, 179 and 332; 73 is
the edited line, so the banner is right **here by ordering, not by construction**. Nothing
landed turns on it.

**NIT B** — a cosmetic consequence of the blanket substitution: line 73 of the landed copy now
reads `` 2. `51663·07677` → `51663·07677` `` — a redaction record whose before and after are the
same string. The line-3 note explains why, which is what the convention is for, and the round
trip is unaffected. Recorded, not charged.

### 2.7 What is disclaimed, and what is held back

> *"It re-adjudicates nothing. Every report here is a record of what its door measured on the
> day it was written, against the commit it names; carrying it into the repository makes it
> retrievable, not correct. Where two of these reports disagree, the disagreement is the record
> and is left standing."*

**✓ ACCURATE, and it is the right disclaimer.** Verified in kind: every carried copy ends on its
own `CODE SAFE` / `SCRIPTS SAFE` and carries its own superseding rounds inside the bytes being
landed (B2's code door CHECK 8 enumerated the verdict lines per file). The landing asserts
nothing about their content. ✓

> *"**7 door reports are staged under 2 other evidence landings' packages and absent from
> `main`** — `banner-door-cure`, `banner-door-manifest2`, `code-door-cure`, `code-door-model`,
> `records-door-147`, `records-door-148`, `scripts-door-cure`, 791667 bytes between them."*

**✓ RE-DERIVED by my own walk**, per file:

| package | reports | bytes |
|---|---|---|
| `build/evidence4/pkg` | `banner-door-cure`, `code-door-cure`, `code-door-model`, `records-door-147`, `scripts-door-cure` | 630,887 |
| `build/evidence5/pkg` | `banner-door-manifest2`, `records-door-148` | 111,790 |
| **total** | **7** across **2** packages | **791,667** |

`SPLITCOUNT` 7, `SPLITLANDINGS` 2, `SPLITBYTES` 791,667 — all three exact. ✓

> *"7 door reports the campaign has written are on no landing's package —
> `banner-door-evidence2`, `code-door-evidence3`, `code-door-evidence4`, `code-door-evidence5`,
> `records-door-149`, `scripts-door-evidence3`, `scripts-door-evidence4` — counted over
> `build/*/doors/` against every evidence package rather than against this landing's
> neighbours."*

**✗ REFUSED — it is 8. See §9 R2.** My walk of the fill's own expression returns **8**; the
missing name is **`scripts-door-evidence5`** (`build/evidence5/doors/`, 44,680 B, written
**05:56:06** — forty seconds after the fill wrote this banner at 05:55:26). Re-running the
shipped fill now prints `PENDING 8`.

> *"The door reports of this landing are written after it and ride a later one too, and each
> needs a row in the shared provenance before the landing that carries it will run."*

**✓ TRUE, and it is the honest disclosure.** `code-door-evidence3`, `scripts-door-evidence3` and
this report are in `build/evidence3/doors/`, on no package, undeclared in
`build/doors-provenance.py` (checked: none of the three is a key). The first two are named in the
`PENDING` list; **this report cannot be — it did not exist when the fill ran**, which is the
structural reason the marker can never be current in its own banner. That does not excuse R2:
`scripts-door-evidence5` is a *sibling landing's* door, not this one's, and it existed 40 seconds
after the fill and has existed for every minute since.

---

## 3. THE LAND MESSAGE, CLAIM BY CLAIM

`build/land-msg-evidence3.txt` at `71b6b23fa1f456ec`. It repeats the banner's numbers; every one
I re-measured for the banner is identical in the message and carries the same verdict. What
follows is only what is **different**.

### 3.1 Subject and trailers

> *"evidence: the door reports of four landings enter the record"*

**✓** One line, not re-wrapped by the fill's `rewrap` (paragraph 0 is emitted verbatim). Four
landings: ruling, identity/phase-2, B1 (#149), C (#148). ✓

The last two lines, byte for byte and in order:
`Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>` then
`Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1`. **✓** The fill asserts
the order; the window asserts the order (`tail -2 | head -1` then `tail -1`); B2's scripts door
drove the transposition to a refusal (F-13 cure). No line exceeds 80 columns.

### 3.2 The numbers

Every integer in the message matches the banner **except one**: the message carries a standalone
**`16`** the banner does not. It is *"Each file's sha256, first 16:"* against the banner's *"Each
file's `sha256`, first sixteen:"*. Same fact, spelled rather than numeric. **Not a contradiction
— ADV 2.** All other standalone integers are set-identical:
`0`, `2`, `3`, `4`, `5`, `6`, `7`, `9`, `10`, `13`, `17`, `31`, `35`, `52`, `58`, `73`, `591`, `800`, `1462`, `726921`, `791667`, `1518588`.

### 3.3 The precedent sentence — **REFUSED**

> *"…and, at line 3 of each, the "Landed copy, marked redaction: ..." note that origin/main
> already carries at line 3 of **four landed door reports** and of
> evidence/identity/harness/research/probe-best-after-ci.md, the precedent this message cites."*

**FALSE against `main`.** `main` at `3e16142` carries that note at line 3 of **one** landed door
report — `evidence/doors/records-door-143.md` — and of `probe-best-after-ci.md`. Three further
landed files carry the phrase elsewhere in prose, at lines 63, 91 and 155. Driven over every
`.md` on `main` (table in §2.6). **See §9 R1.**

### 3.4 Everything else in the message

- *"NO LANDED LINE IS EDITED and no landed file is appended to"* — **ADV 1**, as §2.1: the README
  is `6 6` and `session/HANDOFF_LOG.md` is `37 0`, an append to a landed file named two clauses
  earlier in the same sentence.
- *"Everything above is measured on main at 3e16142."* — ✓ for the package, the doors counts, the
  provenance split, the guards and the digests; the split/backlog/pending markers are measured
  over the campaign directory, not over `main`, and one of them is now wrong (R2).
- The splice check: `PY4` runs over **both** renders in PHASE 1 (F-8's cure). I re-ran its logic:
  **0 repeated words** in either. ✓
- No placeholder survives in either render: `grep -qE '__[A-Z][A-Z0-9_]*__'` → clean. ✓

---

## 4. THE LOG ENTRY, CLAIM BY CLAIM

Extracted the `PY2` heredoc from `build/free-tree-window-evidence3.sh` (`5d223097e49fe7c4`) into a
standalone file and ran it against my clone. It printed
`-- log entry generated and checked (416 words), type \`landing\``; an independent
`tr -s ' \n' ' ' | wc -w` on the written entry gives **416**. `FLOOR = 410`. **416 ≥ 410 ✓**, and
the comment's stated headroom of six is the headroom. The splice check inside `PY2` passes.
B2's scripts door drove the floor both ways (raised to 420 → refusal).

| claim in the entry | verdict |
|---|---|
| *"**commit** `<sha>` — `git rev-parse --short HEAD` … on `main`"* and *"**tree** `clean at <sha> when this landing opened`"* | ✓ both derived at generation time; the window has already asserted `HEAD = $SHA`, branch `main`, and a clean tree |
| *"The door reports of four landings enter `evidence/doors/` under the founder's ruling 3 of 2026-09-05"* | ✓ four landings, §2.3 |
| *"The ruling landing's code door and the identity landing's phase-2 scripts door had been staged and held back once already"* | ✓ corroborated, §2.3 |
| *"they are joined here by the evidence landing's own code and scripts doors and by the manifest2 landing's"* | ✓ |
| *"Each report is the bytes its door wrote, carried unedited"* | **ADV 3** — true of four; two carry a declared note and one dotted span each. The entry's *"what this entry corrects"* bullet discloses the dottings by count and reason, but not the inserted note; the banner and message both disclose both. Under-states the deviation the other two artifacts state in full |
| *"each is declared in the shared provenance… that generator refuses any file in the directory whose provenance is undeclared"* | ✓ driven, §2.4 |
| *"The README re-derives its own counts, its kind table and its door/coordinator/unestablished split from the directory as it stands after the copy"* | ✓ driven, §6 |
| *"Nothing landed is edited: every path in this package is an addition, and a staged path that already existed on `main` refuses the window before a byte is copied."* | ✓ — and note this one is **correctly scoped to the package**, which is the wording §8.1 wants in the banner and message |
| *"Two carried reports each have one bare ten-digit run dotted after its fifth digit in the copy… both are declared in the banner by file and by line, and no other byte of any report was changed."* | **ADV 3** — the dottings are exact; *"no other byte of any report was changed"* is false for the two inserted note lines (+358 B and +371 B) |
| *"This landing re-adjudicates nothing… where two reports disagree the disagreement is the record."* | ✓ matches the banner |
| *"The cure landing's own door reports, and one the campaign had never staged for any landing, are staged under **another evidence landing's package** and absent from `main`"* | **✗ REFUSED — §9 R3.** Singular, for **two** packages; and the description covers 5 of the 7 held back, omitting `banner-door-manifest2` and `records-door-148` |
| *"The door reports of this landing are written after it and ride a later one; each needs a row in the shared provenance before its own window will run."* | ✓ |

---

## 5. WHAT THE CARRIED REPORTS ARE — THE SENTENCES, CHECKED

The banner's characterisation of the six is accurate in every limb I could drive:

- **Which landings they doored** — ✓ §2.3, from the one-source-per-basename rule the fill
  enforces and from the source directory names.
- **"a record of what its door measured on the day it was written, against the commit it
  names"** — ✓. Each carried copy names its own base commit in its own header; B2's code door
  spot-checked six facts across two of them (CHECK 7) and found 6 of 6 true as records of their
  time.
- **"carrying it into the repository makes it retrievable, not correct"** — ✓ the landing asserts
  nothing about their content, and the window does nothing to the bytes but copy them.
- **"Where two of these reports disagree, the disagreement is the record and is left
  standing."** — ✓ consistent with what the copies carry: intermediate `REFUSED` verdicts and
  superseded figures ride along with their later rounds inside the same file.
- **The split rule as stated** — ✓ §2.2, and it is the cured statement, not the retired one.
- **The redaction convention and the note's wording** — ✓ §2.6. Line 3 of
  `main:evidence/doors/records-door-143.md` is
  `> *Landed copy, marked redaction: the two GitHub review ids in this report are written with a
  middle dot after their fifth digit (51632·79647 and 51636·04680, 7 spans in all) because the
  tree's fictional-register guard reads a ten-digit run as a telephone number. The original under
  \`build/model/doors/\` in the campaign directory carries them whole; nothing else differs.*`
  Both new notes follow that skeleton exactly, name the id they disclose, name the source
  directory (`build/evidence2/doors/` and `build/manifest2/doors/` — both verified to be where
  the source actually is), and end *"nothing else differs."* ✓

**What is disclaimed and what is held back** — §2.7: the disclaimer is accurate and complete; the
held-back set (7 / 2 packages / 791,667 B) is exact; **the pending set is short by one (R2)**;
this family's own doors riding later is stated ✓.

---

## 6. GENERATOR PLACEMENT — RUN, NOT READ

`sed -n "/<<'PYDOORS'\$/,/^PYDOORS\$/p" build/free-tree-window-ceremony.sh | sed '1d;$d'` → 116
lines, `ast.parse` clean. Run against a fresh clone of `3e16142` with the six copied in and the
real `build/doors-provenance.py`:

```
files in mirror doors (non-README): 58
-- doors README re-derived: 58 files, 31 door / 10 coordinator / 17 unestablished
```

| | before (`main`) | after | Δ |
|---|---|---|---|
| records doors | 18 | 18 | — |
| banner doors | 20 | 20 | — |
| **code doors** | **6** | **9** | **+3** |
| **scripts doors** | **1** | **4** | **+3** |
| cold exams | 4 | 4 | — |
| architecture doors | 3 | 3 | — |
| **total** | **52** | **58** | **+6** |

The regenerated table names `code-door-evidence2`, `code-door-manifest2`, `code-door-ruling`
under **code doors** and `scripts-door-evidence2`, `scripts-door-manifest2`,
`scripts-door-phase2` under **scripts doors** — **3 + 3, placed by the generator's own rules,
nothing else moves.** The README's own count line reads `**58 files, measured 2026-09-11.**` and
its split sums `18 + 20 + 9 + 4 + 4 + 3 = 58`. **Every count the banner states about the README
is what the generator produced.**

---

## 7. THE CAP — MEASURED ON THE PINNED `main`, NOT REASONED

The maker's DELTA 6 reports **758,129** bytes against `MAX_DIFF_BYTES = 800_000`. That figure was
measured on `main` at **`4133a2b`**. `main` is now **`3e16142`** — B1 merged, and the maker's own
§G7 predicted *"`DOORSBEFORE` becomes 52, the doors README this landing re-derives grows, and
every split marker moves."* It did: 50 → 52, 56 → 58, `SPLITCOUNT` 9 → 7, `BACKLOGCOUNT` 15 → 13.
So the cap needed re-measuring.

**I did not run the window.** I reconstructed its output from the window's own code: the six files
copied, the README re-derived by the sed-extracted `PYDOORS`, the entry generated by the
sed-extracted `PY2` and appended by the window's `PYAPPEND` logic, and the banner inserted by the
window's own insertion block (76-column re-wrap inside a blockquote at the `## Now` anchor).
Committed to a clone of `3e16142`, then the door's own expression:

```
git diff 3e16142..HEAD -- . ':(exclude)evidence/captures/' | wc -c
   758213
git diff --name-status 3e16142..HEAD -- . ':(exclude)evidence/captures/'
   M evidence/doors/README.md   A x6   M fix_plan.md   M session/HANDOFF_LOG.md
```

| | bytes | headroom |
|---|---|---|
| **the landing's diff on `3e16142`** | **758,213** | **41,787** under the 800,000 cap |
| | | **1,787** under the maker's own 760,000 ceiling |

**Under the cap. ✓** `+84` on the maker's `4133a2b` figure — the README hunk grew with the
larger counts, the banner shrank with the smaller split numbers, and `fix_plan.md` is now
**+115 −0** where DELTA 4 measured +117. `6 A` and `3 M`, **no rename**, so landing C's
`moved_from` second-diff branch is a no-op and this is the number the cured door reads. My
reconstruction is not a window run; it is the window's own writers applied in the window's own
order, and it reproduces the window's own `EXPECTED_DIRTY` of **9**.

**The standing condition stands.** 1,787 bytes of the maker's ceiling is one comment line of
margin. Both carried sources that were still growing (`scripts-door-evidence2.md`,
`scripts-door-manifest2.md`) have been final since 05:04 and 03:34 respectively, and the fill now
refuses on a copy that is a strict prefix of a grown source — so the trigger is a source
reopening, which the fill catches. The maker's measured split proposal (move
`scripts-door-phase2.md`) remains available and unused.

---

## 8. UNIVERSALS, THE STRIP RULE, THE RETIRED STRINGS

### 8.1 ADV 1 — three universals stated over nine paths and true over six

| where | sentence | measurement over the 9 paths |
|---|---|---|
| banner | *"**not one landed line moves**"* | `evidence/doors/README.md` **`6 6`** — six landed lines replaced |
| banner | *"There is no append here and no edit"* | `session/HANDOFF_LOG.md` **`37 0`** — an append to a landed file |
| message | *"NO LANDED LINE IS EDITED and no landed file is appended to"* | both of the above |

Each is immediately glossed by *"every staged path is an addition"*, which is **true**, and each
sits in a sentence that has just named the three paperwork paths. So the reader who reads to the
colon is not misled. But the campaign's own standard — printed in
`main:evidence/doors/README.md` — is *"**A universal is a count over the whole population**"*, and
over the population these sentences count (**9 paths in all**) all three are false. The log
entry gets the scope right (*"every path in **this package** is an addition"*), which is the
wording that would fix it. **This shape is new to B2**: no earlier as-doored banner in
`build/banner-*-as-doored.txt` carries any of the three strings. Recorded as an advisory, not a
refusal: the exception is named in the same sentence, and the gloss is exact.

### 8.2 The strip rule — **PASS**

Over both renders, raw: **0** hits for `draft`, `maker`, `this hand`, and `I found/drove/ran/wrote`.
Every remaining hit accounted:

- `door` / `doors` — 48 + 13 in the banner, 47 + 13 in the message. In every one it is the
  **subject matter**: the files being carried are door reports. Legitimate.
- `refuses` — 8 banner, 6 message. Each names the mechanism that makes a claim in the same
  sentence true (*"a staged path that already exists on `main` refuses the window before a byte
  is copied"*). These are **the landing's own guards**, not doors-as-process. Legitimate.
- `coordinator` — **1** in each, inside *"10 the coordinator's record of a door that reported by
  message"*, which is the definition of the measured `PROVCOORD` category and is the wording
  `main:evidence/doors/README.md` already carries. Legitimate.

**Zero sentences about the drafts, zero about doors' refusals as process, zero about the
coordinator's conduct.** ✓

### 8.3 The two retired claim strings — **ABSENT, three places**

Read programmatically from `main`'s own `packages/spine/tests/test_corpus.py` `stale` tuple,
never typed and never printed: **0** in `build/banner-evidence3.txt`, **0** in
`build/land-msg-evidence3.txt`, **0** in this report, **0** in the package. Note the tooling
screens only the **package** for them; the render count is a door's check, not a guard.

### 8.4 The trailers — **PASS**, §3.1.

### 8.5 The integer sets — **ADV 2**, §3.2: identical but for `16`, a spelling difference.

---

## 9. FINDINGS

### R1 (REFUSAL) — the land message states a precedent `main` contradicts, and the banner contradicts it in the same landing

**`build/land-msg-evidence3.txt`:** *"the "Landed copy, marked redaction: ..." note that
origin/main already carries at line 3 of **four landed door reports** and of
evidence/identity/harness/research/probe-best-after-ci.md, the precedent this message cites."*

**What is true instead:** `main` at `3e16142` carries that note at line 3 of **one** landed door
report, `evidence/doors/records-door-143.md`, and of `probe-best-after-ci.md`. Three further
landed files quote the phrase in their prose at lines 63, 91 and 155 and are not the precedent.
Driven over every `.md` on `main`.

**Why this is a refusal and not a nit.** It is not a stale number that a re-fill corrects — it is
**typed prose in `build/land-msg-evidence3-draft.txt`**, with no marker behind it, while the same
fact in the banner **is** a marker (`NOTEPRECEDENT`, `NOTEQUOTED`). Four independent artifacts
say ONE and one says FOUR:

- the fill's own source comment: *"`origin/main` carries `> *Landed copy, marked redaction: …*`
  at line 3 of ONE landed door report… where three further door reports quote the note in their
  prose at lines 63, 91 and 155 and are not the precedent";*
- the fill's refusal message, which names `records-door-143.md` and `probe-best-after-ci.md`;
- the **banner**, which says *"that is the whole precedent"* and then, in the next sentence,
  warns in so many words: *"**a banner that counted them as precedent would be citing four where
  `main` has one**"*;
- B2's scripts door **F-5 (SERIOUS)** and B2's code door **D2** (*"MY SERIOUS 2 OVERSTATED ITS
  PRECEDENT… `main` has ONE landed door report carrying the convention, not four"*).

The maker's DELTA-4 SUPERSEDED INDEX records the cure as applied to *"DELTA 2 §E2 **and the
banner**"* — the banner only. **The land-message draft was never touched**, and no door re-checked
it: the scripts door's DELTA ROUND 2 verified D-1 and D-2 over *"both freshly filled renders"*
and F-5 over the banner alone. So the retired sentence survives into the **merge commit body**,
where it is permanent and where nothing re-derives it. The banner and the message contradict each
other on a fact about `main` that both claim to have measured.

**Cure:** one sentence in `build/land-msg-evidence3-draft.txt`, and it should be the banner's
derived pair (`__NOTEPRECEDENT__` / `__NOTEQUOTED__`), not a retyped correction — a typed fact
beside a derived one is what produced this.

### R2 (REFUSAL) — `PENDING` is 8; the banner and the message say 7 and enumerate 7 names

**`build/banner-evidence3.txt`:** *"**7 door reports the campaign has written are on no landing's
package** — `banner-door-evidence2`, `code-door-evidence3`, `code-door-evidence4`,
`code-door-evidence5`, `records-door-149`, `scripts-door-evidence3`, `scripts-door-evidence4` —
counted over `build/*/doors/` against every evidence package rather than against this landing's
neighbours, which is the count that found a report two landings had missed."* The land message
carries the same seven.

**What is true instead: 8.** Evaluating the shipped fill's own expression myself — every `.md`
under `build/*/doors/`, minus `README.md`, that is on no `build/evidence*/pkg` and not tracked on
`main`:

| report | bytes | written |
|---|---|---|
| `banner-door-evidence2.md` | 70,650 | 05:04:30 |
| `code-door-evidence3.md` | 41,913 | 05:36:13 |
| `code-door-evidence4.md` | 58,890 | 05:48:09 |
| `code-door-evidence5.md` | 40,335 | 05:56:22 |
| `records-door-149.md` | 43,569 | 05:53:36 |
| `scripts-door-evidence3.md` | 68,035 | 05:46:53 |
| `scripts-door-evidence4.md` | 69,080 | 05:48:58 |
| **`scripts-door-evidence5.md`** | **44,680** | **05:56:06** | ← **not in the banner's list**

The banner was written at **05:55:26**; `scripts-door-evidence5.md` was written **40 seconds
later**. Re-running the shipped fill now prints `PENDING 8` and re-renders the land message to
**`7398d3994e41e3eb`** against the banner's bound **`71b6b23fa1f456ec`**.

**The window does not catch this.** `PYPIN` re-derives `main`, the pins set and the message's
digest **from the file on disk** — not from a re-render — so the banner would reach `READY` and
land a count that is short by one, with a name missing from its own enumeration. Both doors flagged
the volatility (*"the number in any filled banner is true only for the minute it was filled"*), and
one name — **this report** — can never be in it. But `scripts-door-evidence5` is a **sibling
landing's** door, not this landing's; it has existed for every minute since 40 seconds after the
fill, and the banner both states the count and enumerates it.

**Cure:** re-fill, re-door, re-snapshot. The re-fill moves `MSGDIGEST`, so the banner must be
re-doored against the new message, and a fresh fill must be taken in the same minute the window
runs.

### R3 (REFUSAL) — the log entry contradicts the banner on the split, and under-names the held-back set

**`build/free-tree-window-evidence3.sh`, the `PY2` heredoc:** *"The cure landing's own door
reports, and one the campaign had never staged for any landing, are staged under **another
evidence landing's package** and absent from `main`, for the same cap that split this backlog in
the first place."*

**What is true instead:** the 7 held-back reports are staged under **two** packages —
`build/evidence4/pkg` (5) and `build/evidence5/pkg` (2) — which is exactly what the banner and
the land message say four paragraphs away: *"staged under **2** other evidence landings'
packages"*. And the entry's description covers **5 of the 7**: the cure landing's four plus
`code-door-model`. It omits **`banner-door-manifest2`** and **`records-door-148`**, the two in
`build/evidence5/pkg`.

This is the maker's own **D-2** (DELTA 6 §K2), raised by B2's scripts door: *"All six drafts said
'staged under another evidence landing's package' beside a `SPLITCOUNT` of 9, 10 and 13 spread
over three other packages… **All six drafts now read** 'staged under `__SPLITLANDINGS__` other
evidence landings' packages'."* The cure went to the six drafts and **not to the log-entry
template**, which is a fourth render nobody swept. `grep -c "another evidence landing's package"`
over the generated entry → **1**; over the banner and the message → **0** and **0**.

The entry lands in `session/HANDOFF_LOG.md` and is as permanent as the banner. A landed record
that contradicts the landed banner it accompanies is the defect this family exists to stop.

**Cure:** the entry has no fill; the sentence must either be derived or reduced to what does not
go stale — the banner's `SPLITCOUNT` / `SPLITNAMES` already say it, and a sentence that restates
a marker is the second copy DELTA 6 §K1 removed for exactly this reason. **Note the floor must be
re-measured if the literal changes** — the window's own comment says so, and 416 words against a
floor of 410 leaves six words of headroom.

### Advisories

- **ADV 1** — three universals over nine paths, true over six. §8.1.
- **ADV 2** — banner and message integer sets differ by `16` (*"first sixteen"* vs *"first 16"*).
  Same fact. §3.2.
- **ADV 3** — the log entry's *"carried unedited"* and *"no other byte of any report was
  changed"* under-state the two inserted note lines (+358 B, +371 B) that the banner and message
  both disclose in full. §4.
- **NIT A** — `DOTTEDNOTE`'s line number is the first dotted line, not necessarily the edited
  one; correct here by ordering. §2.6.
- **NIT B** — the landed `code-door-evidence2.md` line 73 now reads `X → X`; the line-3 note
  explains it. §2.6.

### What I could not drive

- The classification of all 35 wall occurrences as content rather than reference — I **counted**
  all 35 and verified no staged path is behind a wall; the reading of each is carried from B2's
  code door (D3, all 35 line by line) and scripts door (§7), which concur. The banner claims no
  more than they verified.
- The window itself: never run, per my charge. §7's figure is the window's own writers applied in
  the window's own order and is labelled a reconstruction.
- Whether `scripts-door-phase2.md` was held back from a landing **before** B1 — not retrievable;
  the sentence claims one hold-back and B1's landed banner corroborates one. §2.3.

---

## 10. ACCOUNTING

- **Founder's checkout** `/Users/deepankerseth/Work/Libration AI Platform`: branch `main`, `HEAD`
  = `main` = **`3e16142`**, `git status --porcelain | wc -l` = **0** at my start and at my close.
  Read only (`git rev-parse`, `git status`, `git clone`); **never written to, never executed
  in.**
- **No `free-tree-window-*.sh` was run at any point.** Every executing command ran inside
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB2/clone` or `…/mirror`, both clones of
  the founder's checkout. `build/fill-banner-evidence3.py` was run **once, without `--write`**,
  with `LIBRATION_REPO` pointed at my clone; it wrote nothing.
- **Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB2/` — `clone`, `mirror`,
  `pydoors.py`, `py2.py`, `entry.txt`. **Removed at the close.**
- **Nothing under `build/` was written but this file.** The five render files
  (`banner-evidence3.txt`, `land-msg-evidence3.txt`, `evidence3-package-pins.txt` and the two
  `-as-doored` snapshots) were not created, not modified and not removed by me; the two `-as-doored`
  files were absent at my start and at my close, which is correct — they are written after a
  banner door passes.
- **No `__pycache__` and no `.pyc` created.** `build/__pycache__/` holds exactly one file,
  `doors-provenance.cpython-314.pyc`, dated **2026-09-10 22:54** — the pre-existing file the
  maker discloses at §8d and B2's code door records as not its own. I neither used nor removed
  it. Both fill and window read provenance with `exec(open(...).read())`, which writes no
  bytecode.
- **Worker id `SPINE_TEST_WORKER=941`** throughout, mine alone. No other worker's container
  touched. **No model called, nothing posted**, no `git stash`, no `pkill`.
- **No wall opened.** No `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`,
  `crucible/ANSWERS*` or `.env` path was listed, opened or grepped, and `~/Work/Libration Docs`
  was never touched. The wall names were parsed out of `tools/session.py`'s own constants and
  **counted without being printed**.
- **No credential and no person-datum is printed here.** The two ten-digit ids appear only in
  their dotted form, `51663·07677` and `21658·03894`. Both retired claim strings are **0** in
  this report, counted programmatically and never typed.
- **This report was screened with `main`'s own guards, not a regex of mine.** Exec'ing
  `main:packages/spine/pii.py` under worker 941: **0** `PHONE` hits outside `ALLOWED_PHONE`,
  no `FICTIONAL_LOCAL_PHONE` hit, **0** standalone bare ten-digit runs, and one `EMAIL` hit —
  `noreply@anthropic.com`, the address `_COMMIT_TRAILER` pins under `evidence/`, quoted here
  as the land message's trailer and already quoted by landed door reports on `main`. The two
  ids appear only dotted, **including on the source side of the two diffs in §2.6, which I
  dotted and said so**: the files carry them bare there. Both retired claim strings: **0**.
- **I wrote exactly one file: this one.**

---

BANNER REFUSED

---

# DELTA ROUND — 2026-09-11, against the maker's `## DELTA 9`

**Model:** Claude Fable 5.1 — `claude-opus-5[1m]`. **Effort:** maximum. **Worker id:** 941.
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB2d/` — two clones of the
founder's checkout (`clone`, `mirror`), the sed-extracted `pydoors.py`, `pyh.py` and `py2.py`,
one generated log entry, one marker table. Removed at the close. **No window was run**; §D7 is a
reconstruction from the window's own writers and says so. The founder's checkout is on `main` at
**`3e16142`**, `git status --porcelain | wc -l` = **0** at my start and at my close; cloned from,
never written to, never executed in. **I edited nothing under `build/` but this file.**

## D0. WHAT MOVED, MEASURED

| object | bytes | sha256[:16] | was |
|---|---|---|---|
| `build/banner-evidence3.txt` | **8,367** | **`b35453ee69f04cdc`** | `4ef9f9ae7185239a` |
| `build/land-msg-evidence3.txt` | **7,593** | **`d070c5ea8fb16a90`** | `71b6b23fa1f456ec` |
| `build/evidence3-package-pins.txt` | 674 | **`8056f33a808d9587`** | unchanged |
| `build/free-tree-window-evidence3.sh` | 51,530 | **`f5762bbee55b9055`** | `5d223097e49fe7c4` |
| `build/fill-banner-evidence3.py` | 36,920 | **`32aaf39310fff581`** | `eaca87b09c53620c` |
| `build/banner-evidence3-draft.md` | 7,957 | **`2837c617363635d4`** | `eb8a54bb3785f0b3` |
| `build/land-msg-evidence3-draft.txt` | 6,985 | **`26499e655018f441`** | `2c7a998cdcf49e35` |
| `build/evidence3/MAKER-REPORT.md` | — | **`b633d261bd8da373`** | |
| `build/doors-provenance.py` | 6,415 | `daae31763eef0e41` | unchanged, **65** entries |

Every digest equals the coordinator's. The pins are byte-unchanged and still carry
`main  3e16142e209bf23a42a4dadbb040941188046640` and the same six lines — **the package did not
move**, and its digest `89918a5740191428` is unchanged, which is why the pins file is.

**THE RENDERS ARE THIS FILL'S OWN OUTPUT, DRIVEN.** I ran `build/fill-banner-evidence3.py`
without `--write`, `LIBRATION_REPO=` my clone. rc 0, **43 marker lines**, and `diff` against the
coordinator's `fill-evidence3-delta9.out` is **empty but for the `-- wrote …` line** their
`--write` run printed. So every number in both renders is what this fill derives from the current
drafts against `main` at `3e16142` **right now**, not when it was filled. **Zero markers measured
and unused.** The run also re-drove the fill's own source-binding check, so **all six carried
copies still equal their live sources** (four `cmp`-identical, two differing by the note and the
dot alone) — measured at door time, not at fill time.

**Four new derived markers** close a class I had not charged: `NWALLS` 4, `NSUBSTR` 2,
`NWALLTOTAL` 6 and `WALLLINE` **591** — the wall counts and the `tools/session.py` line number are
no longer typed. The banner and message now render `6 spellings`, `4 NEVER_OPEN`,
`2 NEVER_OPEN_SUBSTR` and `line 591` from the file itself. I re-derived all four from
`main:tools/session.py` and they are right; line 591 is exactly
`    walls = NEVER_OPEN + NEVER_OPEN_SUBSTR`.

## D1. GROUND 1 — **CLOSED, and I checked all four places**

The maker's own N1 states the rule this round turns on: *"a prose cure is not done until all four
are grepped"*, the four being the banner draft, the land-message draft, and the two literals inside
the window — `PY2`'s entry and the sentinel. I applied it.

`grep -n 'four landed door reports'` over the banner render, the message render, the window and
the fill returns **one hit**, and it is not a claim:

- **banner render** — *"the note that `origin/main` already carries at line 3 of `records-door-143`
  and `evidence/identity/harness/research/probe-best-after-ci.md` — measured over `main`, and that
  is the whole precedent. 3 further landed files carry the phrase … somewhere else in their
  prose"*. Derived. ✓
- **message render** — the same two sentences, from the same two markers
  (`build/land-msg-evidence3-draft.txt:59` now reads `__NOTEPRECEDENT__` … `__NOTEQUOTED__`, where
  it typed `four`). ✓ **This is the ground I refused on, and it is closed at the root: the message
  no longer types the fact, it renders the banner's marker.**
- **`PY2` entry** — makes no precedent claim at all; it says only *"both are declared in the banner
  by file and by line"*. Nothing to be wrong. ✓
- **the fill**, line 475 — the one hit, a comment: *"A typed "four landed door reports" was measured
  by a scripts door and found to be ONE"*. A true statement about the history. ✓

**Re-driven over `main` at `3e16142` myself**, every `.md` in the tree: the note begins line 3 of
**`evidence/doors/records-door-143.md`** and of
**`evidence/identity/harness/research/probe-best-after-ci.md`** — two files, one of them a door
report. Three others carry the phrase in prose at lines **63, 91 and 155**. `NOTEPRECEDENT` and
`NOTEQUOTED` = **3**. **The renders say exactly this.**

## D2. GROUND 2 — **CLOSED, and the exclusion hides nothing**

`PENDING` / `PENDINGNAMES` now exclude `build/evidence*/doors/` by rule, and the drafts state the
rule with no number:

> *"Of every OTHER door report the campaign has written, **0** are on no landing's package — none
> … **The doors of these evidence landings themselves are not in that count and are not counted
> anywhere**: they are written while the ceremony runs — one appeared forty seconds after a fill —
> so any number for them is stale before it is doored. **By rule they ride the first landing of the
> buildout that follows**, each needing a row in the shared provenance first."*

**The exclusion is a scope rule, so the question is what it hides. I walked every
`build/*/doors/` directory myself** against `main`'s tree list and every
`build/evidence*/pkg`:

| family | counted? | `.md` | unlanded **and** unstaged |
|---|---|---|---|
| `ceremony` `cure` `identity` `manifest` `manifest2` `model` `proof` `ruling` `vault` | **counted** | 30 between them | **0** |
| **`evidence`** (the 2026-09-05 migration — *not* a landing of this family) | **EXCLUDED** | 14 | **0** |
| `evidence2` | EXCLUDED | 4 | 2 |
| `evidence3` | EXCLUDED | 3 | 3 |
| `evidence4` | EXCLUDED | 2 | 2 |
| `evidence5` | EXCLUDED | 2 | 2 |

**`PENDING = 0` is true over the counted population**, and the nine the rule excludes are exactly
the four evidence landings' own doors. The one directory the prefix rule sweeps up that is *not* an
evidence landing's — `build/evidence/doors/`, the migration's — holds **14 reports and 0 that are
unlanded and unstaged**, so the rule's reach beyond its stated subject is currently **empty**. That
is the check the rule needed and it passes. None of the nine has a provenance row yet, which is what
*"each needing a row in the shared provenance first"* says.

**And the volatility is real, not an excuse — I measured it against my own last round.** Of the
nine, five have grown in the ninety minutes since I refused: `code-door-evidence3` 41,913 →
**47,209**; `scripts-door-evidence3` 68,035 → **74,259**; `code-door-evidence4` 58,890 →
**65,109**; `scripts-door-evidence4` 69,080 → **79,026**; `scripts-door-evidence5` 44,680 →
**61,002**. **A ninth is this report**, which did not exist when the fill ran and grew while I
wrote it. A count over that set cannot be bound to a doored banner, and the drafts now say so
instead of printing a number. ✓

**Carried, not cured (the scripts door's F-14, unchanged):** the clause *"which is the count that
found a report two landings had missed"* now trails a **0**, where it reads as a justification
rather than as a finding. True of the method — it is how `code-door-model` was found — but it is
the vestigial clause behind a zero that B2's own scripts door named. Cosmetic.

## D3. GROUND 3 — **CLOSED AT THE ROOT**

`PY2` no longer types the clause; the window **measures it** in a new `PYH` block and passes it in
as `$HELDBACK`, refusing if it reads empty. I sed-extracted `PYH` and ran it against my clone:

```
7 door reports are staged under 2 other evidence landings' packages and absent from `main` —
`banner-door-cure`, `banner-door-manifest2`, `code-door-cure`, `code-door-model`,
`records-door-147`, `records-door-148`, `scripts-door-cure`, 791,667 bytes between them
```

**Seven of seven, both packages, and the byte total** — and it matches my own per-file walk
(`build/evidence4/pkg` 5 / 630,887 B, `build/evidence5/pkg` 2 / 111,790 B) and the banner's and
message's `SPLITCOUNT` 7 / `SPLITLANDINGS` 2 / `SPLITBYTES` 791,667 exactly. The singular is gone
and the five-of-seven description is gone. ✓

**NIT C** — `PYH`'s format string hardcodes the plural *"%d other evidence landings' packages"*. At
`packs == 1` it would render *"1 other evidence landings' packages"*. Ungrammatical, never false,
and not reachable today (it is 2). One word.

## D4. THE ADVISORIES

- **ADV 1 (the universals) — CLOSED in the banner and the message, NOT in `PY2`. See D6.**
  Both renders now scope the claim and name what happens to the other three paths:
  *"6 files are added under `evidence/doors/` and **no landed line is edited by any of them**"*,
  then *"**Of the 6 staged paths there is no append and no edit**"*, then *"The other three paths
  are the landing's own paperwork and are not additions: the banner is inserted at the top of
  `fix_plan.md`'s `## Now` (append-only, and the window refuses if a line is removed), one entry is
  **appended** to `session/HANDOFF_LOG.md`, and `evidence/doors/README.md` is **rewritten in
  place**."* Every limb of that is what I measured: `fix_plan.md` **+125 −0**,
  `session/HANDOFF_LOG.md` **+37 −0**, `evidence/doors/README.md` **6 6**. ✓
- **ADV 2 (`sixteen` vs `16`) — CLOSED.** Both renders now say *"first 16"*; `first sixteen` is 0
  in both. The two standalone-integer sets are now **identical**:
  `0`, `2`, `3`, `4`, `5`, `6`, `7`, `9`, `10`, `13`, `16`, `17`, `31`, `35`, `52`, `58`, `73`,
  `591`, `800`, `1462`, `726921`, `791667`, `1518588`. ✓
- **ADV 3 (`carried unedited`) — HALF CLOSED.** The entry's *"what was done"* now reads *"carried
  unedited **except where this entry says otherwise** — two copies carry one dotted id and, at line
  3, the landed disclosure note that declares it"*. ✓ The second half is open — D6, E2.

## D5. THE THINGS THAT GO STALE BETWEEN A FILL AND A CEREMONY

| | measured | |
|---|---|---|
| banner date | **2026-09-11**, and `date +%F` is **2026-09-11** | ✓ |
| `⟢`-dates in the banner | **1**, on line 1 | ✓ |
| the sentinel | `THE DOOR REPORTS OF FOUR LANDINGS ENTER THE RECORD` — present in the banner head, and the window's two literals (PHASE 1 line 178, PHASE 3 line 832) are byte-identical to it | ✓ |
| the trailers | last two lines of the message, byte-exact and in order | ✓ |
| land-message wrap | **0** lines over 80 **characters**, max width exactly 80 (a `wc`/`awk` byte count reports 7, which is the em-dashes; the fill measures characters, and so did I) | ✓ |
| placeholders | **0** in both renders | ✓ |
| `DOORSBEFORE` / `DOORSAFTER` | `git ls-tree -r --name-only main evidence/doors/` minus README = **52**; the regenerated README on my mirror says **58 files** and the directory holds 58 | ✓ |
| the three bindings | `main` `3e16142`; land message **`d070c5ea8fb16a90`** = the file's own sha; pins set digest **`89918a5740191428`** rebuilt from the parsed pins sorted — all three present in their anchored sentences | ✓ |
| a typed cap figure in either render | **none** — `grep` finds no `759`/`758` run; the only cap number is the door's own `800,000`, which is `tools/door.py`'s constant | ✓ |
| the strip rule | **0** hits for `draft`, `maker`, `this hand`, `I found/drove/ran/wrote`; `coordinat` **1** each (the `PROVCOORD` definition, the wording `main`'s own README carries); `refus` 9 / 7, every one a guard of this landing | ✓ |
| the two retired claim strings | **0 / 0** in the banner, **0 / 0** in the message, **0 / 0** in the generated entry, **0 / 0** in this report — read from `main`'s own `stale` tuple, never typed | ✓ |

**Volatile figures still in the renders, and what binds them — the honest answer.** The staged
package is pinned and re-hashed twice, and the fill binds each copy to its live source; I re-drove
that at door time and all six hold. `DOORSBEFORE`/`DOORSAFTER` and the provenance split are
measured against `main`, which the pins' first line binds. `PENDING` is now scoped out of the
volatile set. **What remains unbound is the sibling-package family** — `SPLITCOUNT`, `SPLITNAMES`,
`SPLITBYTES`, `BACKLOGCOUNT`, `BACKLOGBYTES`, `SHARE`, `PKGSWITHDOORS`, `ORDINAL` — all measured
over `build/evidence4/pkg` and `build/evidence5/pkg`, which **no pin covers**: another maker
staging one report there moves seven numbers in a doored banner and nothing refuses. Today it is
quiet — the newest byte in either sibling package is **04:51:58**, well before the fill — so every
one of those figures is true as I measure it. **Recorded as the one remaining class of the kind,
not as a defect of this landing.**

## D6. THE ONE GROUND THIS ROUND — `PY2` IS THE FOURTH PLACE, AND THE CURE DID NOT REACH IT

I generated the entry the way the window does: `PYH` for `$HELDBACK`, then the sed-extracted `PY2`
against my clone. It printed `-- log entry generated and checked (441 words)`; an independent
`tr -s ' \n' ' ' | wc -w` gives **441**, against `FLOOR = 435`. **441 ≥ 435 ✓**, the floor was
re-measured for this text (416/410 → 441/435), and the splice check inside `PY2` passes. Read
**wrap-safe**, on the flattened entry, because every one of these spans wraps across a line.

### E1 (REFUSAL) — the entry says *"no landed line is edited"*; this landing edits six

> *"- **what this entry corrects** Nothing landed before this is reverted and **no landed line is
> edited**."*

**What is true instead:** `evidence/doors/README.md` is a landed file, and this landing replaces
six of its lines. `git diff --numstat` on my reconstruction: **`6 6  evidence/doors/README.md`** —
six deleted, six added, the count line going `**52 files…**` → `**58 files…**`, the provenance
sentence `52`/`25` → `58`/`31`, and the kind table's code-doors and scripts-doors rows and the sum.
Eleven landed commits have rewritten that file before this one.

**It contradicts this landing's own banner, which this round made precise.** The banner now says
`evidence/doors/README.md` *"is **rewritten in place** by the shared generator"* and the message says
`REWRITTEN IN PLACE`. The entry says no landed line is edited. **One landing, two landed records,
opposite claims** — the species I refused Ground 3 on, and the species the maker's own K1 calls
*"the defect this family exists to stop."*

**And the campaign already has the right words.** `main`'s own `session/HANDOFF_LOG.md` carries the
formula in the opposite direction: *"Nothing landed before this is reverted; **every rewritten file
is `main`'s own copy with these hunks applied**"* — twice in the last two entries. B2's entry
substitutes a universal for that disclosure. `grep` over the generated entry: *"rewritten in
place"* **0**, *"appended to"* **0**, `README.md` **0**. The entry never tells its reader that it
rewrites a landed file or appends to one.

**I did not charge this last round, and I say why I charge it now.** Last round the banner also
carried the claim unscoped (*"not one landed line moves"*), so banner and entry agreed and I
graded the pair an advisory. **DELTA 9 scoped the banner and the message and left `PY2` alone, and
the contradiction is what that created.** N4's own wording gives the gap exactly: *"All six
**drafts** now scope the claim"* — the entry is not a draft, and nothing swept it.

### E2 (REFUSAL, second limb) — *"no other byte of any report was changed"*, two bullets after the entry declares the note

> *"…both are declared in the banner by file and by line, and **no other byte of any report was
> changed**."*

**What is true instead:** other bytes were changed — the two-line `> *Landed copy, marked
redaction: …*` note inserted at line 3 of each dotted copy, **+358 bytes** in
`code-door-evidence2.md` (39,939 → 40,297) and **+371 bytes** in `code-door-manifest2.md`
(96,941 → 97,312), driven by me per file. The entry's **own previous bullet** now declares that
note. So the entry states the note and then says nothing but the dot changed. This is the weaker
limb — a reader may take *"other"* to span the whole entry's declarations — but it is the half of
my ADV 3 that DELTA 9's N4 did not claim and did not cure, and it sits two bullets from its own
contradiction.

**Both limbs are one cure:** `PY2`'s *"what this entry corrects"* bullet must say what the other
three files now say — the six staged paths are additions, the README is rewritten in place, the log
is appended to, and the two copies carry a dot **and** a note. **The floor must be re-measured with
it**; the window's own comment says so, and 441 words against 435 leaves six.

**This is the fifth time a cure has reached three of the four**, by the maker's own count in N1 —
and N1 was written this round, about this pattern, in the same report that let it happen again.

## D7. THE CAP — **759,142, the maker's figure to the byte**

Reconstructed as before, never by running a window: the six copied into a clone of `3e16142`, the
README re-derived by the sed-extracted `PYDOORS` (`58 files, 31 door / 10 coordinator / 17
unestablished`), the entry generated by `PYH` + `PY2` and appended, the banner inserted by the
window's own block at the `## Now` anchor. Committed, then the door's own expression:

```
git diff 3e16142..HEAD -- . ':(exclude)evidence/captures/' | wc -c   ->  759142
git diff --name-status …                                            ->  6 A, 3 M, no rename
dirty before the commit                                             ->  9
```

| | bytes | |
|---|---|---|
| **the landing's diff on `3e16142`** | **759,142** | **40,858** under the 800,000 cap |
| | | **858** under the maker's own 760,000 ceiling |

**Under the cap. ✓** The maker's DELTA 9 §N5/§N6 figure to the byte. `fix_plan.md` is **+125 −0**
(was +115 with the shorter banner). **The ceiling is effectively reached** — 858 bytes is under one
paragraph — and the maker says so itself, for the third round running, with two measured split
proposals standing. **That is disclosure, not a defect, and the cap is what the door reads.**

## D8. WHAT IS CLOSED

| | |
|---|---|
| **Ground 1** — the message typed a precedent `main` contradicts | **CLOSED** — both renders carry the derived `NOTEPRECEDENT` / `NOTEQUOTED`; re-driven over every `.md` on `main`; all four places grepped |
| **Ground 2** — `PENDING` 7 in the fill, 8 forty seconds later | **CLOSED by scope** — `PENDING 0` over the counted population, driven by my own walk of all fourteen `build/*/doors/` families; the rule's reach beyond its subject is empty; the volatility re-measured and real |
| **Ground 3** — the entry's singular held-back clause | **CLOSED at the root** — `PYH` measures it; 7 reports, 2 packages, 791,667 B, matching my own walk |
| **ADV 1** — universals over 9 paths | **CLOSED in the banner and message**, with each of the three other paths named by write mode — **open in `PY2`, E1** |
| **ADV 2** — `sixteen` vs `16` | **CLOSED** — integer sets now identical |
| **ADV 3** — *"carried unedited"* | **HALF CLOSED** — the *"what was done"* half; **open in `PY2`, E2** |
| **NIT A / NIT B** (round 1) | unchanged and unchallenged; neither is a landed claim |
| **NIT C** (new) | `PYH`'s hardcoded plural; unreachable today |
| new this round | four derived wall markers (`NWALLS`, `NSUBSTR`, `NWALLTOTAL`, `WALLLINE` 591) retire four typed numbers I had accepted as typed |

## D9. ACCOUNTING

- **Founder's checkout:** branch `main`, `HEAD` = `main` = **`3e16142`**, `git status --porcelain
  | wc -l` = **0** at my start and at my close. Read only; **never written to, never executed
  in.**
- **No `free-tree-window-*.sh` was run at any point.** §D7 is the window's own writers applied in
  the window's own order, in a clone, and is labelled a reconstruction. `PYH`, `PY2` and `PYDOORS`
  were sed-extracted and run against clones only.
- **`build/fill-banner-evidence3.py` was run once, WITHOUT `--write`**, with `LIBRATION_REPO`
  pointed at my clone. It wrote nothing. **I did not edit or re-render any file under `build/`**;
  the only file I wrote is this one.
- **Scratch** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB2d/` — removed at the close.
- **No `__pycache__` and no `.pyc` created.** `build/__pycache__/` holds exactly one file,
  `doors-provenance.cpython-314.pyc`, dated **2026-09-10 22:54**, the pre-existing one the maker
  discloses; I neither used nor removed it.
- **Worker id `SPINE_TEST_WORKER=941`** throughout, mine alone. **No model called, nothing
  posted**, no `git stash`, no `pkill`.
- **No wall opened.** No `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`,
  `crucible/ANSWERS*` or `.env` path was listed, opened or grepped; `~/Work/Libration Docs` was
  never touched. The wall names were parsed out of `tools/session.py`'s own constants and
  **counted without being printed**.
- **No credential and no person-datum is printed.** The two ids appear only dotted. Both retired
  claim strings: **0**. This report was screened with `main`'s own `packages/spine/pii.py`.

---

**The renders are clean.** Three grounds and two and a half advisories closed, the two that
mattered closed at the root rather than by retyping: the message renders the banner's marker
instead of a typed fact, and the entry's held-back clause is measured by the window. Four typed
wall numbers became derived ones. `PENDING 0` is true over a population I walked myself, and the
scope rule hides nothing. Every binding holds, the cap is the maker's figure to the byte, and the
fill re-derives every marker in both renders with nothing measured and unused.

**It does not pass, on one bullet of the log entry.** `PY2`'s *"what this entry corrects"* says
**no landed line is edited** while this landing replaces six lines of `evidence/doors/README.md`,
and says **no other byte of any report was changed** two bullets after declaring the 729 bytes of
note it inserted. Both are shapes the maker scoped out of the banner and the message this round,
in the same report whose N1 records that **a prose cure is not done until all four are grepped.**
The entry is the fourth place. It lands in `session/HANDOFF_LOG.md`, it contradicts its own
landing's banner, and `main`'s own entries already carry the words that would fix it.

BANNER REFUSED

---

# DELTA ROUND 2 — 2026-09-11, against the maker's `## DELTA 10`

**Model:** Claude Fable 5.1 — `claude-opus-5[1m]`. **Effort:** maximum. **Worker id:** 941.
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB2e/` — two clones (`clone`,
`mirror`), the sed-extracted `pydoors.py`, `pyh.py`, `py2.py`, one generated entry, one marker
table. Removed at the close. **No window was run**; §Q7 is a reconstruction. Founder's checkout on
`main` at **`3e16142`**, dirty **0** at both ends; cloned from, never written to, never executed
in. **I edited nothing under `build/`** — the render, draft, fill and window digests are unchanged
by my hand and are quoted below from my own `shasum`.

## Q0. MEASURED

| object | bytes | sha256[:16] | was |
|---|---|---|---|
| `build/banner-evidence3.txt` | **8,405** | **`7e3e636baa0dbf33`** | `b35453ee69f04cdc` |
| `build/land-msg-evidence3.txt` | **7,622** | **`eb441b46d76d6c11`** | `d070c5ea8fb16a90` |
| `build/evidence3-package-pins.txt` | 674 | **`8056f33a808d9587`** | unchanged, 7 lines |
| `build/free-tree-window-evidence3.sh` | 52,286 | **`01496646ed69d5c5`** | `f5762bbee55b9055` |
| `build/fill-banner-evidence3.py` | — | **`2affb534ba203990`** | `32aaf39310fff581` |
| `build/banner-evidence3-draft.md` | — | **`8c9897cdbf1a6786`** | `2837c617363635d4` |
| `build/land-msg-evidence3-draft.txt` | — | **`e4d2bb37c9c7c736`** | `26499e655018f441` |
| `build/evidence3/MAKER-REPORT.md` | — | **`cd0d8f840c572379`** | |
| `build/doors-provenance.py` | — | `daae31763eef0e41` | unchanged, 65 entries |

Every digest equals the coordinator's. The pins are byte-unchanged, still
`main  3e16142e209bf23a42a4dadbb040941188046640` plus six lines; the package is unmoved and its
digest is still **`89918a5740191428`**.

**The renders are this fill's own output.** I ran the fill without `--write`,
`LIBRATION_REPO=` my clone: **rc 0, 43 marker lines**, `diff` against
`fill-evidence3-delta10.out` empty but for their `--write` line. Zero markers measured and unused.
The run re-drove the fill's source-binding check, so **all six carried copies still equal their
live sources** — four `cmp`-identical, `code-door-evidence2` 39,939 → 40,297 and
`code-door-manifest2` 96,941 → 97,312, the note and the dot alone. Sources last moved 18:14, 12:58,
05:04, 03:34, 23:21 and 00:57 — none since.

## Q1. LIMB (a) — **CLOSED**, and the entry now exceeds `main`'s own tip

The bullet I refused now reads, in the generated entry:

> *"**what this entry corrects** Nothing landed before this is reverted; **the one rewritten file,
> `evidence/doors/README.md`, is `main`'s own copy with the shared generator's re-derivation
> applied, and no other landed line is edited.**"*

and the bullet above it names all three paperwork paths by write mode: *"The three paths the window
writes besides the package are the landing's own paperwork rather than additions — the banner is
inserted at the top of `fix_plan.md`'s `## Now` and nothing there is removed, one entry is
**appended to this file**, and `evidence/doors/README.md` is **rewritten in place** by the shared
generator."* Driven against my reconstruction: README **`6 6`**, `fix_plan.md` **+125 −0**,
`session/HANDOFF_LOG.md` **+45 −0**. Each limb is what I measure. ✓

### Q1a. **MY OWN GROUND WAS WEAKER THAN I STATED IT, AND I SAY SO**

I wrote, in `## DELTA ROUND`: *"`main`'s own `session/HANDOFF_LOG.md` carries the formula in the
opposite direction … **twice in the last two entries**."* **That is wrong.** I split `main`'s log
into its twelve entries and read the last four:

| entry | stamp | its *"what this entry corrects"* opens |
|---|---|---|
| 9 | 2026-09-10T18:15:43 | *"…Every rewritten file…"* |
| 10 | 2026-09-11T01:57:49 | *"…**every rewritten file is `main`'s own copy with these hunks applied**."* |
| 11 | 2026-09-11T03:35:17 | *"…**both rewritten files are `main`'s own copies with these hunks applied**."* |
| **12 — B1 (#149), which IS `main` at `3e16142`** | 2026-09-11T05:05:05 | *"**Nothing landed before this is reverted and no landed line is edited.**"* |

The better formula is at entries **10 and 11 — the second- and third-from-last**. The **last**
entry, B1's own, carries the exact words I refused B2 for — and B1's commit rewrote
`evidence/doors/README.md` with the identical **`6 6`** (`git show --numstat 3e16142 --
evidence/doors/README.md`). **So the phrasing I called a defect is the campaign's standing formula
and is already landed at `main`'s tip.** I quoted the two entries that supported my ground and did
not check the one that is `main`. That is the species this family exists to catch, committed by its
door.

**The refusal is not withdrawn and the cure is not pointless.** The claim was false either way —
six landed lines are edited — and the entry B2 now generates is more exact than `main`'s tip. But
the ground was *"main's own entries already carry the words that would fix it"*, and the honest
form of that is: **two of twelve do; the twelfth, which is `main`, does not.** Recorded as mine.

### Q1b. NIT E — DELTA 10 attributes that formula to B1's entry; it is entry 11's

`## DELTA 10` P5(a) says *"**Main's own landed formula was read rather than invented** — B1's entry
on `main` says 'both rewritten files are `main`'s own copies with these hunks applied'."* That
sentence is entry **11** (03:35:17), not B1's. **B1's entry is entry 12 and says the opposite.**
The formula is `main`'s — the maker read it correctly — but it is not B1's. A citation of `main`
that `main` does not support, in the same round and about the same file as mine. It lives in
`MAKER-REPORT.md`, which does not land, so **no rendered claim turns on it**; recorded because the
report is the account of how the cure was chosen.

## Q2. LIMB (b) — **CLOSED**

> *"Two carried reports each have one bare ten-digit run dotted after its fifth digit in the copy…
> both are declared in the banner by file and by line. **Apart from that dot and, at line 3 of each
> of those two, the landed disclosure note that declares it, no byte of any carried report was
> changed.**"*

Wrap-safe over the flattened entry: *"no other byte of any report was changed"* → **0**;
*"Apart from that dot and, at line 3 of each of those two, the landed disclosure note that declares
it, no byte of any carried report was changed"* → **1**. Both exceptions are named, and they are
the 358 and 371 bytes I measured. ✓

## Q3. THE HEAD CLAUSE AND THE EXCLUSION — B3's TWO, DRIVEN BY ME

**The head.** *"AND NOTHING LANDED IS EDITED."* → **"AND NO LANDED LINE IS EDITED BY ANY OF
THEM."** The sentinel the window greps is the prefix `THE DOOR REPORTS OF FOUR LANDINGS ENTER THE
RECORD`, unchanged and **byte-identical in the banner head and in both window literals** (PHASE 1
and PHASE 3), so the change is outside what is pinned and the greps still match. I did not charge
this clause in either round and the maker found it through B3's door; it was the same shape as my
E1, one file over. **The sweep, wrap-safe, over all four places:**

| phrase | banner | message | `PY2` entry |
|---|---|---|---|
| `nothing landed is edited` | **0** | **0** | **0** |
| `not one landed line moves` | **0** | **0** | **0** |
| `there is no append here and no edit` | **0** | **0** | **0** |
| `no landed file is appended to` | **0** | **0** | **0** |
| `no other byte of any report was changed` | **0** | **0** | **0** |
| `no landed line is edited by any of …` | 2 | 1 | 1 |
| `rewritten in place` | **1** | **1** | **1** |
| the log append, named | **1** | **1** | **1** |

**All four retired universals are gone from all three rendered places, and all three now name the
README rewrite and the log append.** ✓

**The exclusion.** `PENDING`'s filter is now `re.fullmatch(r"evidence[0-9]+", …)`, so
`build/evidence/doors/` — the 2026-09-05 migration's, which the old `startswith` swept up and which
I recorded as reach beyond the stated rule — **is counted again**. I re-walked all fourteen
`build/*/doors/` families myself:

| | counted | unlanded **and** unstaged |
|---|---|---|
| `ceremony` `cure` **`evidence`** `identity` `manifest` `manifest2` `model` `proof` `ruling` `vault` | **yes** (44 `.md`, of which `evidence` is 14) | **0** |
| `evidence2` `evidence3` `evidence4` `evidence5` | excluded | 2 + 3 + 2 + 2 = **9** |

**`PENDING = 0` over the counted population, which now includes the migration's directory.** The
tightening changes no figure and closes the gap — which is what a latent fix should look like. The
nine excluded are exactly the four numbered landings' own doors, and their volatility is measured
again: since my last round `scripts-door-evidence3` 74,259 → **82,392**, `scripts-door-evidence4`
79,026 → **88,454**, and **this report** 51,244 → **74,095**. ✓

## Q4. THE REST OF DELTA 10

- **NIT C — closed.** `PYH` derives the plural: `"landing's package" if len(packs) == 1 else
  "landings' packages"`. Extracted and run against my clone, it yields **"7 door reports are staged
  under 2 other evidence landings' packages and absent from `main` — … 791,667 bytes between
  them"** — seven of seven, both packages, the byte total, matching my own per-file walk
  (`evidence4` 5 / 630,887 B, `evidence5` 2 / 111,790 B). ✓
- **The vestigial clause — closed.** Both renders now read *"the walk that once found a report two
  landings had missed, and that now finds none"* — the history kept, the tense corrected behind a
  0. ✓
- **The floor — re-measured, not typed.** `FLOOR = 533`; I generated the entry with the extracted
  `PYH` + `PY2` against my clone: it printed **539 words** and an independent `wc -w` gives
  **539**. **539 ≥ 533**, six words of headroom, and the comment says why it moved (441 → 539 as
  the paperwork paths entered). ✓
- **DELTA 10's two self-corrections to DELTA 9** — that the *"carried unedited"* exception is B2's
  alone, and that the splice refusal came from the **window's** `PY4`, not from a fill. I confirmed
  the second from the code: `PY4` runs on `$BANNER` and `$MSG` in PHASE 1, and there is no splice
  check in `build/fill-banner-evidence3.py`. Appended rather than rewritten, which is the right
  shape. ✓

## Q5. THE SET THAT GOES STALE

| | measured |
|---|---|
| banner date | **2026-09-11**, `date +%F` **2026-09-11** ✓ |
| `⟢`-dates | **1**, on line 1 ✓ |
| sentinel | 1 in the banner head, 2 in the window, byte-identical ✓ |
| trailers | last two lines of the message, byte-exact and in order ✓ |
| land-message wrap | **0** lines over 80 **characters**, max exactly 80 ✓ |
| placeholders | **0** in banner, message and entry ✓ |
| standalone integer sets | **identical** between banner and message ✓ |
| retired claim strings | **0 / 0** in banner, message, entry and this report — read from `main`'s own `stale` tuple, never typed ✓ |
| strip rule | **0** for `draft`, `maker`, `this hand`, `I found/drove/ran/wrote`; `coordinat` **1** each, the `PROVCOORD` definition ✓ |
| `DOORSBEFORE` / `DOORSAFTER` | `git ls-tree -r --name-only main evidence/doors/` minus README = **52**; the regenerated README says **58 files** and the directory holds 58 ✓ |
| bindings | `main` `3e16142`; land message **`eb441b46d76d6c11`** = the file's own sha; pins set digest **`89918a5740191428`** rebuilt from the parsed pins sorted — all three in their anchored sentences ✓ |
| a typed cap figure in either render | **none** — no `75xxxx`/`76xxxx` run in either; the only cap number is the door's own `800,000` ✓ |

**Volatile figures, and what binds them.** The package is pinned, re-hashed twice, and bound to its
live sources by a fill check I re-drove at door time. `DOORSBEFORE`/`DOORSAFTER` and the provenance
split are measured against `main`, which the pins' first line binds. `PENDING` is now 0 over a
population whose volatile part is excluded by a rule that requires a digit. **The one class that
remains unbound is the sibling-package family** — `SPLITCOUNT`, `SPLITNAMES`, `SPLITBYTES`,
`BACKLOGCOUNT`, `BACKLOGBYTES`, `SHARE`, `PKGSWITHDOORS`, `ORDINAL`, all measured over
`build/evidence4/pkg` and `build/evidence5/pkg`, which **no pin covers**. It is quiet: the newest
byte in either is **04:51:58**, hours before the fill, and every one of those figures is true as I
measure it. Unchanged from my last round, recorded not charged.

## Q6. NIT D (new) — the message's opener keeps a bare universal the banner's parallel clause lost

> **banner:** *"6 files are added under `evidence/doors/` and **no landed line is edited by any of
> them** — **9 paths in all**, …"*
> **message:** *"6 files added under evidence/doors/ and **nothing edited**, plus the banner in
> fix_plan.md, …"*

`nothing edited` — banner **0**, message **1**. The two renders are no longer parallel in that
clause. **It is a nit and not the ground I refused on, and the difference is worth stating so the
grading is not read as inconsistent:** the phrase attaches to the six-file clause before *"plus"*
introduces the other three; the **same paragraph** then says *"NO LANDED LINE IS EDITED by any of
them"*, *"Of the 6 staged paths there is no append and no edit"*, and — two sentences on, in the
strongest typography the render has — *"evidence/doors/README.md is **REWRITTEN IN PLACE**"*. E1
was a bullet that disclosed none of that and contradicted the banner. This discloses all of it, in
the same breath. **Three words, and it would make the four places read the same.**

## Q7. THE CAP — **759,804, and 196 BYTES UNDER THE MAKER'S OWN CEILING**

Reconstructed as in every round, never by running a window: the six copied into a clone of
`3e16142`, the README re-derived by the sed-extracted `PYDOORS` (**58 files, 31 door / 10
coordinator / 17 unestablished**), the entry generated by `PYH` + `PY2` and appended, the banner
inserted by the window's own block at the `## Now` anchor. Committed, then the door's own
expression:

```
git diff 3e16142..HEAD -- . ':(exclude)evidence/captures/' | wc -c   ->  759804
git diff --name-status                                              ->  6 A, 3 M, no rename
dirty before the commit                                             ->  9
```

| | bytes | |
|---|---|---|
| **the landing's diff on `3e16142`** | **759,804** | **40,196** under the 800,000 cap |
| | | **196** under the maker's own 760,000 ceiling |

**The maker's DELTA 10 §P4 figure to the byte, and under the cap the door actually enforces.**
`fix_plan.md` +125 −0, `session/HANDOFF_LOG.md` +45 −0 (the entry grew 441 → 539 words),
`evidence/doors/README.md` `6 6`.

**THE CEILING IS GONE — 196 BYTES.** The maker has flagged it for four rounds; it is now smaller
than this paragraph. It is **not a refusal ground**: `tools/door.py` refuses above `MAX_DIFF_BYTES
= 800_000` and there is 40,196 of headroom against that, which is the only number the door reads.
But **every further sentence in any of the four places crosses the maker's own margin**, and the
two measured split proposals — moving `scripts-door-phase2.md` (187,190 B) or `code-door-ruling.md`
(155,544 B) — have stood unchanged since DELTA 4. **If this landing takes one more prose round, the
split is the answer and not another sentence.** Said here as loudly as I can say it, because it is
the one thing left that can turn a safe landing into a refused one.

## Q8. WHAT IS CLOSED, ACROSS ALL THREE ROUNDS

| | |
|---|---|
| **R1** — the message typed a precedent `main` contradicts | **CLOSED** (DELTA 9); re-verified this round |
| **R2** — `PENDING` 7 in the fill, 8 forty seconds later | **CLOSED by scope** (DELTA 9), and the scope **tightened to `evidence[0-9]+`** this round so the migration's own directory is counted again; `PENDING 0` driven by my own walk of all fourteen families |
| **R3** — the entry's singular held-back clause | **CLOSED at the root** (DELTA 9); `PYH`'s plural now derived too |
| **E1** — the entry's *"no landed line is edited"* | **CLOSED** — the one rewritten file named, `main`'s own copy with the re-derivation applied. **My ground was overstated: `main`'s tip uses the words I refused — Q1a** |
| **E2** — *"no other byte of any report was changed"* | **CLOSED** — excepts the dot and both notes |
| **ADV 1 / 2 / 3** | **CLOSED**, and the head clause too (B3's F-8), which I never charged |
| **NIT A** (`DOTTEDNOTE`'s first-dotted-line) · **NIT B** (`X → X` on line 73) | unchanged; neither is a landed claim, both disclosed by the line-3 note |
| **NIT C** (PYH plural) | **CLOSED**, derived |
| **NIT D** (message's bare *"nothing edited"*) | **NEW, open.** Three words; the paragraph discloses everything it might hide |
| **NIT E** (DELTA 10 attributes entry 11's formula to B1's) | **NEW, open.** In the maker report only; nothing rendered turns on it |
| the cap | **759,804 — 40,196 under the door's cap, 196 under the maker's own ceiling.** Disclosed by the maker for four rounds, with two measured splits standing |

## Q9. ACCOUNTING

- **Founder's checkout:** branch `main`, `HEAD` = `main` = **`3e16142`**, `git status --porcelain |
  wc -l` = **0** at my start and at my close. Read only; **never written to, never executed in.**
- **No `free-tree-window-*.sh` was run at any point.** §Q7 is the window's own writers applied in
  the window's own order, inside a clone, and is labelled a reconstruction. `PYH`, `PY2` and
  `PYDOORS` were sed-extracted and run against clones only.
- **`build/fill-banner-evidence3.py` was run once, WITHOUT `--write`**, `LIBRATION_REPO` pointed at
  my clone. It wrote nothing. **I did not edit or re-render anything under `build/`**; every render,
  draft, fill and window digest above is unchanged by my hand. The only file I wrote is this one.
- **Scratch** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB2e/` — removed at the close.
- **No `__pycache__` and no `.pyc` created.** `build/__pycache__/` holds exactly one file,
  `doors-provenance.cpython-314.pyc`, dated **2026-09-10 22:54**, the pre-existing one the maker
  discloses; I neither used nor removed it.
- **Worker id `SPINE_TEST_WORKER=941`** throughout, mine alone. **No model called, nothing
  posted**, no `git stash`, no `pkill`.
- **No wall opened.** No `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`,
  `crucible/ANSWERS*` or `.env` path was listed, opened or grepped; `~/Work/Libration Docs` was
  never touched. Wall names were parsed from `tools/session.py`'s own constants and **counted
  without being printed**.
- **No credential and no person-datum is printed.** The two ids appear only dotted, including on
  the source side of §2.6's diffs. Both retired claim strings: **0**. Screened with `main`'s own
  `packages/spine/pii.py`.

---

**The four places agree.** Every universal I charged, and the head clause I did not, is gone from
the banner, the message and the `PY2` entry; all three now name the README rewrite and the log
append by write mode. The two limbs of my refusal are closed in the entry — the one rewritten file
named as `main`'s own copy with the generator's re-derivation applied, and the byte universal
excepting the dot and both notes. `PENDING 0` holds over a population I walked myself, and the
exclusion no longer reaches past the rule it states. The bindings hold, the fill re-derives every
figure in both renders with nothing measured and unused, the floor was re-measured with the text it
describes, and the diff is the maker's figure to the byte and **40,196 under the cap the door
enforces**.

Two nits stand and neither is a landed falsehood: three words of parallelism in the message's
opener, and one misattributed quotation inside the maker's report. **And one correction is mine**:
I refused E1 partly on the claim that `main`'s own entries carry the better words, when `main`'s
tip — B1's entry, over the identical `6 6` README rewrite — carries the words I refused. The claim
was false either way, and what B2 now lands is more exact than what preceded it; but the ground was
narrower than I wrote it, and Q1a says so.

**The one thing left to watch is not prose. It is 196 bytes.**

BANNER SAFE

---

# DELTA ROUND 3 — 2026-09-11, against the maker's `## DELTA 12`

**Model:** Claude Fable 5.1 — `claude-opus-5[1m]`. **Effort:** maximum. **Worker id:** 941.
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB2f/` — two clones (`clone`,
`mirror`), the sed-extracted `rewrap`, `pyh.py`, `py2.py`, `pydoors.py`, one generated entry, one
marker table. Removed at the close. **No window was run.** Founder's checkout on `main` at
**`3e16142`**, dirty **0** at both ends; cloned from, never written to, never executed in.
**I edited nothing under `build/`.**

## S0. MEASURED

| object | bytes | sha256[:16] | was |
|---|---|---|---|
| `build/banner-evidence3.txt` | **8,405** | **`ea8b65165e78964e`** | `7e3e636baa0dbf33`, also 8,405 |
| `build/land-msg-evidence3.txt` | **7,644** | **`a818d2ee19dc41e7`** | `eb441b46d76d6c11`, 7,622 |
| `build/land-msg-evidence3-draft.txt` | 7,036 | **`a40565743647716e`** | `e4d2bb37c9c7c736` |
| `build/evidence3-package-pins.txt` | 674 | `8056f33a808d9587` | unchanged |
| `build/banner-evidence3-draft.md` | — | `8c9897cdbf1a6786` | **unchanged** |
| `build/fill-banner-evidence3.py` | — | `2affb534ba203990` | **unchanged** |
| `build/free-tree-window-evidence3.sh` | — | `01496646ed69d5c5` | **unchanged** |
| `build/doors-provenance.py` | — | `daae31763eef0e41` | unchanged, 65 entries |
| `build/evidence3/MAKER-REPORT.md` | — | **`d1a8211f3da762f6`** | |

Every digest equals the coordinator's. **One tooling file moved: the message draft.**

Fill run without `--write`, `LIBRATION_REPO=` my clone: **rc 0, 43 marker lines**, `diff` against
`fill-evidence3-delta12.out` empty but for their `--write` line, zero markers measured and unused.
**Exactly one marker moved** — `MSGDIGEST` `eb441b46d76d6c11` → **`a818d2ee19dc41e7`**. `ADDS` 6,
`TOTALPATHS` 9, `PKGBYTES` 726921, `PKGDIGEST` `89918a5740191428`, `MAINSHA` `3e16142`,
`DOORSBEFORE` 52 / `DOORSAFTER` 58, `SPLITCOUNT` 7 / `SPLITLANDINGS` 2 / `SPLITBYTES` 791667,
`BACKLOGCOUNT` 13, `SHARE` 47.9 %, `ORDINAL` first, `BYTEFORBYTE` 4, `NOTEQUOTED` 3, `WALLQUOTES`
35 / `WALLFILES` 5 / `WALLLINE` 591, `TOKENFILES` 3, **`PENDING` 0** — every one identical to what
I doored last round.

## S1. "NOTHING ELSE MOVED" — PROVEN BY RECONSTRUCTION, NOT BY A DIGEST

A digest tells me two files differ; it does not tell me *where*. I no longer hold last round's
bytes, so I rebuilt them from this round's and checked the result against the digests I doored.

**The banner — one span.** It carries the new `MSGDIGEST` **once** and the old one **zero** times.
Substituting the one occurrence back:

```
sha256(banner with a818d2ee19dc41e7 -> eb441b46d76d6c11)[:16]  =  7e3e636baa0dbf33
```

— **the banner I doored in `## DELTA ROUND 2`, to the digest.** So this banner differs from that
one by **exactly one 16-hex span, the land-message binding, and by nothing else.** Length is
8,405 both times, which a 16-for-16 substitution requires.

**The message — one clause and its re-wrap.** It carries *"and no landed line edited by any of
them"* **once** and *"and nothing edited"* **zero** times. Unwrapping every paragraph the way the
fill's own `rewrap` defines them, substituting that one clause back, and re-wrapping with
`rewrap` **sed-extracted from the fill** rather than a hand copy:

```
sha256(rewrap(message with the clause reverted))[:16]  =  eb441b46d76d6c11
```

— **the message I doored last round, to the digest.** 7,644 − 7,622 = **22 bytes**, and the
clause's own character delta is **22**: nothing else changed and the re-wrap moved no byte, only
line breaks.

**The control that makes both of those measurements rather than artefacts.** The same
unwrap-and-re-wrap round trip applied with **no substitution** reproduces the current message
**byte for byte** (`rewrap(joined) == M` → `True`). So the transform is lossless, and the two
reconstructions above are evidence about the files rather than about my unwrapping.

## S2. NIT D — **CLOSED, in the one place it lived**

> **was:** *"6 files added under evidence/doors/ **and nothing edited**, plus the banner in
> fix_plan.md…"*
> **is:** *"6 files added under evidence/doors/ **and no landed line edited by any of them**, plus
> the banner in fix_plan.md…"*

`nothing edited`, **wrap-safe over flattened text**, in every place the prose lives and in the
fill:

| banner render | message render | banner draft | message draft | whole window (`PY2` + both sentinel literals) | fill |
|---|---|---|---|---|---|
| **0** | **0** | **0** | **0** | **0** | **0** |

**The banner draft never carried it** (`8c9897cdbf1a6786`, unchanged), which is why nothing else
was touched. The message's clause now quantifies over the same six paths the banner's parallel
clause does, and the same paragraph still names `evidence/doors/README.md` as **REWRITTEN IN
PLACE** and the log as **APPENDED** to. ✓

## S3. THE ENTRY AND THE FLOOR — UNCHANGED, MEASURED

The window is byte-unchanged, so no `PY2` literal moved; the land message is the commit body, not
the log entry. Driven anyway: `PYH` + `PY2` extracted and run against my clone →
`-- log entry generated and checked (539 words)`, independent `wc -w` **539**, `FLOOR = 533`.
**539 ≥ 533**, unchanged both sides. `HELDBACK` still derives *"7 door reports are staged under 2
other evidence landings' packages … 791,667 bytes between them"*. ✓

## S4. THE STANDARD SET

| | |
|---|---|
| banner date **2026-09-11**, `date +%F` **2026-09-11** | ✓ |
| `⟢`-dates **1**, on line 1 | ✓ |
| sentinel `THE DOOR REPORTS OF FOUR LANDINGS ENTER THE RECORD` — **1** in the banner head, **2** in the window, byte-identical | ✓ |
| trailers — last two lines of the message, byte-exact and in order | ✓ |
| land-message wrap — **0** lines over 80 **characters**, max exactly **80** | ✓ |
| placeholders — **0** in banner and message | ✓ |
| standalone integer sets — **identical** between banner and message | ✓ |
| retired claim strings — **0 / 0** in banner, message and this report, read from `main`'s own `stale` tuple | ✓ |
| strip rule — **0** for `draft`, `maker`, `this hand`, `I found/drove/ran/wrote`; `coordinat` **1** each, the `PROVCOORD` definition | ✓ |
| **the three bindings** — `on \`main\` at \`3e16142\``; `land message is \`a818d2ee19dc41e7\`` = the message file's own sha, **re-hashed by me**; `pins digest is \`89918a5740191428\`` = the set digest rebuilt from the parsed pins sorted | ✓ |

## S5. THE CAP — **759,804, UNCHANGED**

Reconstructed as in every round, never by running a window. Committed on a clone of `3e16142`,
then the door's own expression:

```
git diff 3e16142..HEAD -- . ':(exclude)evidence/captures/' | wc -c   ->  759804
evidence/doors/README.md 6 6 · fix_plan.md 125 0 · session/HANDOFF_LOG.md 45 0
6 A, 3 M, no rename · dirty 9 · doors README 58 files, 31/10/17
```

**Identical to last round**, and I measured rather than reasoned it because the margin does not
allow reasoning: the message is the commit body and never enters the diff, and the banner's
16-for-16 substitution left the 76-column insertion at the same `+125 −0`.

| | bytes | |
|---|---|---|
| the landing's diff on `3e16142` | **759,804** | **40,196** under the 800,000 cap |
| | | **196** under the maker's own 760,000 ceiling |

**Under the cap the door enforces.** The ceiling is still 196 bytes and this round spent none of
it — the only growth was in the commit body, which `tools/door.py` never reads. **That is luck of
where the clause lived, not headroom regained.** The next round that touches the banner, the log
entry or the package crosses the maker's margin, and the two measured splits — moving
`scripts-door-phase2.md` (187,190 B) or `code-door-ruling.md` (155,544 B) — have stood since
DELTA 4.

## S6. NIT E — **CLOSED, and the correction is right**

DELTA 12 §R5 appends rather than rewrites, and its measurement is mine: the formula is at
**entries 10 and 11** (the singular *"own copy with"* at 10, the plural at 11, landing C's), and
**entry 12 is B1's** — the entry that put `main` at `3e16142` — saying *"Nothing landed before
this is reverted and no landed line is edited"* **over its own identical `6 6`
`evidence/doors/README.md` rewrite**. *"the cure here stands on entries 10 and 11, not on entry
12, and §P5(a)'s attribution is wrong in that one word."* I re-split `main`'s twelve entries this
round and confirm every part of that. It also records, as `Q1a` does, that `main`'s tip carries
the clause three doors in this family have refused — **the record now says the same thing from
both sides.** ✓

## S7. OPEN

**Nothing.** Every ground and every nit I raised across four rounds is closed and driven:

| | |
|---|---|
| R1 the typed precedent · R2 the volatile `PENDING` · R3 the singular held-back clause | closed, DELTA 9 |
| E1 / E2 the `PY2` bullet, both limbs | closed, DELTA 10 |
| ADV 1 / 2 / 3, the head clause (B3's F-8), the over-wide `PENDING` exclusion (B3's F-9), NIT C | closed, DELTA 10 |
| **NIT D** the message opener's bare universal | **closed, DELTA 12 — this round** |
| **NIT E** the misattributed formula | **closed, DELTA 12 §R5 — this round** |
| NIT A `DOTTEDNOTE`'s first-dotted-line · NIT B the `X → X` on line 73 | carried; neither is a landed claim, both covered by the line-3 note |
| **Q1a — my own overstated ground** | recorded, standing, and now recorded by the maker too |
| the cap | **759,804: 40,196 under the door's cap, 196 under the maker's own ceiling** — disclosed for five rounds, two measured splits standing |

## S8. ACCOUNTING

- **Founder's checkout:** branch `main`, `HEAD` = `main` = **`3e16142`**, `git status --porcelain |
  wc -l` = **0** at my start and at my close. Read only; **never written to, never executed in.**
- **No `free-tree-window-*.sh` was run at any point.** §S5 is the window's own writers applied in
  the window's own order inside a clone, and is labelled a reconstruction. `rewrap`, `PYH`, `PY2`
  and `PYDOORS` were sed-extracted from the shipped files and run against clones only — **no hand
  copy of any of them was used.**
- **`build/fill-banner-evidence3.py` was run once, WITHOUT `--write`.** It wrote nothing.
  **I did not edit or re-render anything under `build/`**; every digest in §S0 is my own `shasum`.
  The only file I wrote is this one.
- **Scratch** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB2f/` — removed at the close.
- **No `__pycache__` and no `.pyc` created.** `build/__pycache__/` holds exactly one file,
  `doors-provenance.cpython-314.pyc`, dated **2026-09-10 22:54**, the pre-existing one the maker
  discloses.
- **Worker id `SPINE_TEST_WORKER=941`** throughout, mine alone. **No model called, nothing
  posted**, no `git stash`, no `pkill`.
- **No wall opened.** No `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`,
  `crucible/ANSWERS*` or `.env` path was listed, opened or grepped; `~/Work/Libration Docs` was
  never touched.
- **No credential and no person-datum is printed.** The two ids appear only dotted. Both retired
  claim strings: **0**. Screened with `main`'s own `packages/spine/pii.py`.

---

**One clause moved, and I proved it was one clause.** The banner reverts to
`7e3e636baa0dbf33` under a single 16-hex substitution and the message to `eb441b46d76d6c11` under
a single clause plus the fill's own re-wrap, with a no-substitution control showing the round trip
loses nothing — so the renders differ from the pair I doored last round in exactly the two places
the maker says and in no other. `nothing edited` is **0** in the banner, the message, both drafts,
the whole window including `PY2` and both sentinel literals, and the fill. The three bindings hold
with the new message digest re-hashed from the file. The entry and its floor are untouched at
539/533, `PENDING` is still 0, and the diff is unmoved at **759,804 — 40,196 under the cap**.

Every ground and nit from four rounds is closed, including the one that was mine to own and which
the maker's record now states from its side as well.

**The margin is still 196 bytes. Nothing else is open.**

BANNER SAFE
