# BANNER DOOR — landing B4, the FOURTH (and LAST) EVIDENCE package

**Door:** independent banner door. **Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`.
**Effort:** maximum. **Date:** 2026-09-11. **Worker id:** `SPINE_TEST_WORKER=971` (mine alone;
no container started — nothing here needed Postgres).

**I am a checker, never a maker.** I made none of the object. The only file I wrote anywhere is
this one, plus scratch under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB4/`, removed
at my close. I edited nothing under `build/` and nothing in the founder's checkout.

**Repository.** `/Users/deepankerseth/Work/Libration AI Platform` — READ-ONLY. `git clone` (three
clones into scratch), `git log`, `git rev-parse`, `git status`, `git show`, `git ls-tree`,
`git cat-file`, `git merge-base` only. No branch changed, no pull, no stash, nothing written.

**Scope.** The three texts that must not contradict one another —
`build/banner-evidence5.txt`, `build/land-msg-evidence5.txt`, and the `PY2` log-entry literal
inside `build/free-tree-window-evidence5.sh` — plus the sentinel in
`build/fill-banner-evidence5.py`, and the eight items of my charge.

**I never ran `build/free-tree-window-evidence5.sh`.** Its `PY2` and the shared `PYDOORS` were
`sed`-extracted into scratch and run there, against my own clones.

---

## §0 — THE OBJECTS, MEASURED FIRST

| file | bytes | `sha256[:16]` | charge says | |
|---|---|---|---|---|
| `build/banner-evidence5.txt` | 7,891 | `5660c67e0dee0404` | `5660c67e0dee0404` | ✓ |
| `build/land-msg-evidence5.txt` | 7,336 | `a4ca469ef292791f` | `a4ca469ef292791f` | ✓ |
| `build/evidence5-package-pins.txt` | 254 | `3b8d6dc05455ba9e` | `3b8d6dc05455ba9e` | ✓ |
| `build/banner-evidence5-draft.md` | 8,190 | `2dd54b8472b1b431` | `2dd54b8472b1b431` | ✓ |
| `build/land-msg-evidence5-draft.txt` | 7,432 | `a1914de783a7c769` | `a1914de783a7c769` | ✓ |
| `build/fill-banner-evidence5.py` | 39,455 | `333711380bf953b7` | `333711380bf953b7` | ✓ |
| `build/free-tree-window-evidence5.sh` | 52,897 | `674e2b25b5f84a6e` | `674e2b25b5f84a6e` | ✓ |
| `build/free-tree-window-ceremony.sh` | 20,141 | `8d18b770fbf7c31c` | — | (shared generator) |
| `build/doors-provenance.py` | 6,415 | `daae31763eef0e41` | 65 entries | ✓ 65 |

**Every digest my charge pinned is the digest on disk.** Nothing moved under me.

`main` is `1ee4b42` and the founder's checkout is clean — confirmed at open and at close.
`evidence/doors/` on `main` holds **63** reports (`git ls-tree -r --name-only main
evidence/doors/` gives 64 paths, minus `README.md`).

---

## §1 — THE BINDINGS, RE-MEASURED FROM THE BYTES

The banner's first paragraph: *"Measured on `main` at `1ee4b42`; the land message is
`a4ca469ef292791f` and the pins digest is `84722e2d296d8fc3`."*

| binding | banner says | my measurement | |
|---|---|---|---|
| `main` short sha | `1ee4b42` | `git rev-parse --short main` → `1ee4b42` | ✓ |
| land message digest | `a4ca469ef292791f` | `shasum -a 256 build/land-msg-evidence5.txt` | ✓ |
| pins `{path: digest}` SET digest | `84722e2d296d8fc3` | re-derived below | ✓ |

**The SET digest, derived by my own hand, not the fill's.** I parsed
`build/evidence5-package-pins.txt`, dropped the `main` line, sorted the remainder by path,
re-rendered each as `<sha256>  <path>` **each terminated by a newline**, joined, and hashed:

```
27e051b130a4ee09d6478696265ec119b2ec772ad5f587d298fb2fa3db41862b  evidence/doors/banner-door-manifest2.md
b3a93dec485a522967f3c12f1764c7009815065fe6f106adfa5c805fec52b4ce  evidence/doors/records-door-148.md
                                              -> sha256[:16] = 84722e2d296d8fc3
```

The trailing newline on the **last** line is load-bearing: joined without it the digest is
`aca8701a3bea65cc`. The fill's expression is `"".join("%s  %s\n" % …)`, so the newline-terminated
form is the right one, and it reproduces the banner's value exactly.

**The line-order sentence is accurate.** The marker's own note claims *"THE LINE ORDER OF THE
FILE IS NOT BOUND … a pins file whose lines are reversed yields the same digest"*. Driven: I
reversed the parsed mapping and re-sorted; the joined string is byte-identical, so the digest is.
**What is bound is the set** — a path added, dropped or re-hashed changes it. ✓

The pins' `main` line carries the full 40-hex `1ee4b425174fe3f590525ebed94962983bc9bb65`, whose
first 7 are the banner's `1ee4b42`. ✓

---

## §2 — EVERY MARKER, RE-DERIVED BY MY OWN WALK

I ran the fill **without `--write`** (`LIBRATION_REPO=<my clone> python3
build/fill-banner-evidence5.py`) twice. Both runs are **`diff`-identical to the coordinator's own
marker table** (`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/fill-evidence5-r1.out`) except
for that file's one extra `-- wrote …` line, which only a `--write` run emits. Then I re-derived
each marker independently:

| marker | fill | **my own command** | |
|---|---|---|---|
| `ADDS` | 2 | 2 files under `build/evidence5/pkg`; both absent from `git ls-tree -r --name-only main` | ✓ |
| `TOTALPATHS` | 5 | 2 package + `fix_plan.md` + `session/HANDOFF_LOG.md` + `evidence/doors/README.md`; my dry landing left **dirty 5** | ✓ |
| `PKGBYTES` | 111790 | 58,834 + 52,956 = **111,790** | ✓ |
| `PKGDIGESTS` | `27e051b130a4ee09`, `b3a93dec485a5229` | `shasum -a 256` per file — both match the pins | ✓ |
| `BYTEFORBYTE` | 2 | `cmp` against `build/manifest2/doors/` — **both byte-identical** | ✓ |
| `DOTTEDIDS` / `DOTTEDNOTE` | 0 / none | 0 dots inserted; `cmp` identity proves it | ✓ |
| `DOORSBEFORE` / `DOORSAFTER` | 63 / 65 | 63 on `main`; 65 after the copy in my clone | ✓ |
| `KINDSPLIT` | 1 records door and 1 banner door | README kind table 19→**20** records, 21→**22** banner | ✓ |
| `PROVDOOR`/`PROVCOORD`/`PROVUNSET` | 38 / 10 / 17 | `doors-provenance.py` over the 65 post-landing files; **sums to 65**; 0 undeclared | ✓ |
| `SPLITCOUNT`/`SPLITLANDINGS`/`SPLITNAMES`/`SPLITBYTES` | 0 / 0 / none / 0 | I walked `evidence2`, `evidence3`, `evidence4`: **all 13** of their `evidence/doors/*.md` are already on `main` | ✓ |
| `BACKLOGCOUNT` / `BACKLOGBYTES` | 2 / 111790 | 2 + 0; 111,790 + 0 | ✓ |
| `SHARE` | 100.0 % | 111,790 ÷ 111,790 | ✓ |
| `PKGSWITHDOORS` / `ORDINAL` | 1 / first | `evidence5` alone holds an unlanded door report; index 1 | ✓ |
| `PENDING` / `PENDINGNAMES` | 0 / none | my own walk, below | ✓ |
| `PHONEHITS` | 0 | `main`'s own `PHONE` minus `ALLOWED_PHONE`, driven over both files | ✓ |
| `PINNEDTRAILER` | 2 | 2 × `noreply@anthropic.com`, both in `records-door-148.md` | ✓ |
| `STALEHITS` | 0 | both retired strings, read from `test_corpus.py:2919-2920`, over the package | ✓ |
| `NWALLS`/`NSUBSTR`/`NWALLTOTAL` | 4 / 2 / 6 | `tools/session.py:116-117` on `main` | ✓ |
| `WALLLINE` | 591 | `tools/session.py:591` is `walls = NEVER_OPEN + NEVER_OPEN_SUBSTR`, and it is the **only** such line | ✓ |
| `WALLQUOTES` / `WALLFILES` | 6 / 2 | `DOSSIER` ×1 + `.env` ×1 in `banner-door-manifest2`; `DOSSIER` ×2 + `.env` ×2 in `records-door-148` = **6** across **2** files | ✓ |
| `WALLENVIRONNOTE` | *"none … falls inside a longer word such as `os.environ`"* | `os.environ` occurs **0** times in the package — the correct branch | ✓ |
| `TOKENFILES` / `TOKENFILENAMES` | 0 / none | `__[A-Z][A-Z0-9_]*__` matches in neither file | ✓ |
| `VERDICTS` | `BANNER SAFE`, `RECORDS SAFE` | my own last-non-blank-line read of each staged copy | ✓ |
| `MSGDIGEST` / `PKGDIGEST` / `MAINSHA` | §1 | §1 | ✓ |
| `LANDDATE` | 2026-09-11 | today | ✓ |

**Zero markers wrong. Zero measured-but-unused** (the fill prints none).

### `PENDING 0`, and the rule it is counted under

The banner states the rule in the sentence after the number: *"**The doors of these evidence
landings themselves are not in that count and are not counted anywhere**"*. The code excludes
`build/evidence[0-9]+/doors/` — **for a NUMBERED N**. I enumerated all 14 `build/*/doors`
directories:

- **Excluded (4 dirs, 14 files)** — `evidence2` (`banner-door-evidence2`, `code-door-evidence2`,
  `records-door-149`, `scripts-door-evidence2`), `evidence3` (the same four with `records-door-150`),
  `evidence4` (the same four with `records-door-151`), `evidence5` (`code-door-evidence5`,
  `scripts-door-evidence5`). **That set is exactly B1–B4's own doors and nothing else.**
- **Included (10 dirs, 44 files)** — `ceremony`, `cure`, **`evidence`** (the 2026-09-05
  migration, 14 files, *not* one of these landings), `identity`, `manifest`, `manifest2`,
  `model`, `proof`, `ruling`, `vault`.

Of those 44, **0** are absent from both `main` and every `build/evidence*/pkg`. **`PENDING` is 0
under exactly the rule the banner states**, and the rule and the code now name the same set —
the un-numbered `build/evidence/doors/` is counted, as the banner's wording requires.

### What remains held back after this landing

`SPLITCOUNT 0` + `PENDING 0` + `PKGSWITHDOORS 1` ⇒ **nothing of the backlog is held back after
this landing except the 14 files above** — evidence2–5's own code/scripts/banner/records reports.
The banner says exactly that and **nothing stronger**: they *"are not counted anywhere"*, they
*"ride the first landing of the buildout that follows"*, **with no number attached**, and *"each
needing a row in the shared provenance first"*. No claim that they are already placed, and no
claim about when. ✓

---

## §3 — EVERY SENTENCE OF THE BANNER, DRIVEN

**¶1 — the head and the paths.** *"2 files are added under `evidence/doors/` and **no landed line
is edited by any of them** — **5 paths in all** … 111790 bytes of records."* **TRUE.** 2 additions,
5 dirty paths in my dry landing, 111,790 bytes.

*"**Of the 2 staged paths there is no append and no edit**: every one is an addition, and a staged
path that already exists on `main` refuses the window before a byte is copied."* **TRUE and
DRIVEN** — `numstat` gives `827 0` and `750 0`, pure additions; the fill's `edited = [f for f in
pkg if f in tracked]` refuses (fill lines 94–97).

*"the banner is inserted at the top of `fix_plan.md`'s `## Now` (append-only, and the window
refuses if a line is removed), one entry is **appended** to `session/HANDOFF_LOG.md`, and
`evidence/doors/README.md` is **rewritten in place** by the shared generator from the directory as
it then stands."* **TRUE on all three.** My dry landing gives `fix_plan.md +119 −0`,
`HANDOFF_LOG.md +49 −0`, `README.md +6 −6`; the window asserts `del = 0` on `fix_plan.md`.
**The README is `main`'s own copy with the shared generator's re-derivation applied** — I ran the
extracted `PYDOORS` on my clone and it rewrote it, `6 6`, in place. ✓

**¶2 — why the file is here, and the split rule.** *"The backlog was split across evidence landings
by what was final when each package was staged and by what fits under that cap — **not** by a rule
that keeps one landing's own door reports together, which this split does not honour and does not
claim to: the ruling landing's reports and the manifest2 landing's each ride two different evidence
landings, and two of the manifest2 landing's are the ones carried here."* **TRUE, and I mapped
every file:**

| landing's doors | ride |
|---|---|
| `build/ruling/doors/` — `banner-door-ruling`, `records-door-146` → `evidence2`; `code-door-ruling` → `evidence3` | **two** packages |
| `build/manifest2/doors/` — `code-door-manifest2`, `scripts-door-manifest2` → `evidence3`; `banner-door-manifest2`, `records-door-148` → **`evidence5`** | **two** packages |

*"2 reports, 111790 bytes, staged across 1 packages and not yet landed. This is the first of them
and carries 100.0 % of those bytes."* **TRUE at one.** "the first of them" over a single holder is
idiomatic and the division is exact. **"staged across 1 packages" is a bare plural at one** — the
scripts door's **N-l**; I concur, cosmetic, not a wrong number. ADVISORY 1.

*"they are final now, and the last of that split's reports lands with them."* **TRUE** — all four
of the manifest2 landing's reports are landed or landing after this; `records-door-148` is the last.

**¶3 — the reports.** *"`banner-door-manifest2` (banner doors), `records-door-148` (records doors) —
1 records door and 1 banner door, each placed by the shared generator's own prefix rules rather than
by hand."* **TRUE and DRIVEN** — §6 below. Both digests match the pins and the package bytes. ✓

**¶4 — the room.** *"This landing was staged holding room for a report that did not exist yet …
**The room was held by a refusal and not by a comment**: the fill carries a declared set and checks
it **both ways** … No number was ever invented: the name entered the fill only when the merge that
produced it existed."* **TRUE on the mechanism** — `EXPECTED = ["banner-door-manifest2.md"]` plus
`AWAITED`, checked in both directions at fill lines 179–180, and `AWAITED` is commented as named
from a merge that existed. **One clause in this paragraph is false — REFUSAL 1, below.**

**¶5 — the directory counts itself.** *"`evidence/doors/` holds 63 reports before this landing and
65 after. Its README re-derives its own count, its kind table and its per-file provenance split —
**38** … **10** … **17** — from the directory as it stands after the copy, rather than being told
what it holds. Every report carried here is declared `PROV_DOOR`."* **TRUE, all of it.** The
extracted generator printed `65 files, 38 door / 10 coordinator / 17 unestablished`; both carried
files are declared `door`. ✓

**¶6 — the guards.** *"0 telephone hits over the package, and 2 occurrences of the one address the
guard already pins under `evidence/`."* **TRUE** — I drove `main`'s own `PHONE`, `ALLOWED_PHONE`,
`EMAIL`, `registered_email` and `FICTIONAL_LOCAL_PHONE` over both files: 0 phone, and the only
address found is `noreply@anthropic.com` ×2, which is precisely `_COMMIT_TRAILER = {("evidence/",
b"noreply@anthropic.com")}` in `packages/spine/tests/test_fictional_register.py:174`. ✓

*"0 occurrences of either retired claim string, read from the guard's own tuple rather than typed
here."* **TRUE** — both strings from `test_corpus.py:2919-2920` occur 0 times in the package, the
banner, the message and the rendered entry. ✓

*"6 occurrences of the 6 spellings … appear inside 2 of these reports … **None is a reference to a
real walled file, and no staged path is behind a wall** … The count is of the 6 wall spellings as
strings; none of these falls inside a longer word such as `os.environ`."* **TRUE** — 6 hits across
2 files (`DOSSIER` ×3, `.env` ×3); `os.environ` occurs 0 times, so the fill picked the correct
branch; neither staged path contains a wall name. ✓

*"0 staged files quote the fill-marker token shape — none — and each is a verbatim record whose
subject is that shape."* **TRUE**; the trailing `each` quantifies over an empty set — the scripts
door's **N-n**; vacuous, not false. ADVISORY 2.

**¶7 — the copy.** *"**NOTHING IN THE COPY WAS EDITED.** 2 of the 2 carried reports are
byte-identical to the door's own file under `build/*/doors/`, driven at fill time rather than
asserted; ids dotted in copy: 0 — none. The person-data guard of the repository itself was driven
over every one of them and reds nothing, so no ten-digit run needed a middle dot and no other
redaction was made."* **TRUE**, and `cmp` is the proof: both copies are byte-identical to
`build/manifest2/doors/`, so **no note and no dot was inserted**. Line 3 of each copy is its own
`**Door:**` line, **not** the `> *Landed copy, marked redaction: …*` note that
`main`'s `evidence/doors/records-door-143.md:3` uses for a redacted carry (6 files on `main` carry
or quote that convention). **No redaction is carried here, and none is needed.**

*One reading to record, since it is easy to mis-take:* `records-door-148.md` already contains **17**
middle-dotted ids, put there **by its own door at write time** under the convention its header
declares. The banner's claim is scoped by *"in copy"* and by *"[the guard] reds nothing"*, and both
are true of the copy as it stands — but a reader could take *"no ten-digit run needed a middle dot"*
as "this report contains none". It contains 17, already dotted upstream. Accurate as written,
narrow. ADVISORY 3.

**¶8 — what is not claimed.** *"It re-adjudicates nothing. Each report is a record of what its door
measured on the day it was written, against the commit it names; carrying it into the repository
makes it retrievable, not correct."* **TRUE**, and it is the right disclaimer for this package.

*"`banner-door-manifest2` closes `BANNER SAFE`, `records-door-148` closes `RECORDS SAFE` — the last
line of each staged copy."* **TRUE** — I read the last non-blank line of each staged copy myself.
(This is the sentence the code door's BLOCKING 1 refused two rounds ago when it was typed; it is
now derived from `VERDICTS` and it is exact.)

*"**0 door reports are staged under 0 other evidence landings' packages and absent from `main`** —
none, 0 bytes between them … each stays declared in the shared provenance meanwhile."* **TRUE at
zero.** The trailing `each` is again vacuous — N-n. ADVISORY 2.

*"**And Of** every OTHER door report the campaign has written, **0** are on no landing's package at
all (none), counted over `build/*/doors/` against every evidence package."* **TRUE** (§2). The
capital `Of` mid-sentence is a grammar break that lands in `fix_plan.md` — the scripts door's
**N-m**; I concur. ADVISORY 4.

**Which landing the carried reports doored** — read from each report's own header, not remembered:

- `banner-door-manifest2.md` line 1: *"# BANNER DOOR — landing C: the door's manifest fix"*, scope
  *"`build/banner-manifest2.txt`, `build/land-msg-manifest2.txt`, and the `PYENTRY` … inside
  `build/free-tree-window-manifest2.sh`"*.
- `records-door-148.md` line 1: *"# Records door — pull request #148, "the door's manifest fix"
  (landing C)"*, head `b47aa3b7…`, base `main` at `68f5d7af…`.

**Both door the manifest2 landing, which is PR #148.** The banner's head clause — *"THE MANIFEST2
LANDING'S REMAINING DOOR REPORTS"* — is exact. ✓

---

## §4 — THE LAND MESSAGE

The message is the banner's prose re-wrapped, and I drove it sentence by sentence against the same
measurements. **Every claim above holds in the message too, in the same words**, with these
mechanical properties measured:

- **0 lines over 80 columns** (109 lines; the fill refuses otherwise).
- **The last two lines are the two trailers, in order, byte for byte**: `Co-Authored-By: Claude
  Fable 5.1 <noreply@anthropic.com>` then `Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1`. ✓
- **No placeholder survives** (`__[A-Z][A-Z0-9_]*__` → none).
- **The standalone-integer sets of banner and message are identical**:
  `{0, 1, 2, 3, 4, 5, 6, 10, 16, 17, 38, 63, 65, 591, 800, 111790}` — same set both ways, no
  banner-only and no message-only integer. ✓
- One claim the banner does not make, driven here: *"The generator refuses any file in that
  directory whose provenance is undeclared, so a carried report cannot arrive anonymously."*
  **DRIVEN** — I dropped an undeclared `.md` into a clone's `evidence/doors/` and ran the extracted
  generator: `REFUSE: evidence/doors holds files this window cannot classify: ['zz-undeclared-door.md']`,
  exit 1. Declared-but-unplaceable refuses the same way. ✓
- **It carries the same false clause as the banner — REFUSAL 1.**

**The date.** The banner's line 1 carries `⟢ 2026-09-11`, which is today, and there is **exactly
one** `⟢`-date in the whole banner. The only other date anywhere in the three texts is
`2026-09-05`, the founder's ruling 3. ✓

**Line length of what lands.** `build/banner-evidence5.txt` is paragraph-per-line (max 1,365
columns) **by design**: the window re-wraps it at 76 columns inside a `> ` blockquote when it
inserts it. I replayed that wrap — **118 lines, max 78 columns, 0 lines over 80.** ✓

---

## §5 — EVERY UNIVERSAL, WRAP-SAFE, IN ALL FOUR PLACES

Counted with adjacent string literals joined and all whitespace flattened, so a clause split
across a wrap or across two Python literals cannot hide (the defect that produced F-10).

| | banner render | message render | `PY2` entry | fill sentinel |
|---|---|---|---|---|
| `nothing landed is edited` | **0** | **0** | **0** | **0** |
| `nothing edited` | **0** | **0** | **0** | **0** |
| `no landed line is edited` total | 2 | 1 | 2 | 0 |
| …**unqualified** (`(?! by any of)`) | **0** | **0** | **0** | **0** |

**Every occurrence, printed in full rather than counted:**

1. banner, head — *"…REPORTS ENTER THE RECORD, **AND NO LANDED LINE IS EDITED BY ANY OF THEM.**"*
   — the head clause reads exactly as my charge requires.
2. banner, ¶1 — *"2 files are added under `evidence/doors/` and **no landed line is edited by any
   of them** — **5 paths in all**…"*
3. message — *"…the doors README the shared generator re-derives — 5 paths, 111790 bytes of
   records. **NO LANDED LINE IS EDITED by any of them.**"*
4. `PY2` — *"…rather than being told what it holds. **No landed line is edited by any of this**:
   every path in the package is an addition…"*
5. `PY2` — *"…**what this entry corrects** Nothing landed before this is reverted, **no landed line
   is edited by any of them**, and no byte of either carried report was changed."*

The message also carries the participle form *"2 files added under evidence/doors/ and **no landed
line edited by any of them**"* — which the `is`-form discriminator would miss; it is **qualified**
and I record it explicitly so the count is not taken as complete.

**The strip rule holds.** No sentence in the banner, the message or the entry mentions a draft, a
door's refusal as process, or the coordinator's conduct. The banner's one reference to a door
refusing — *"Where a door refused in one round and cured and re-signed in a later one, both rounds
are in the file and the later line is the verdict"* — is about the **carried reports' own** rounds,
which is the record it is carrying, not this landing's process. ✓

**The fill's sentinel is the one place that reads wider than the landing.**
`build/fill-banner-evidence5.py`'s module docstring: *"It adds files under `evidence/doors/` and
**edits nothing: no landed line moves, no landed file is appended to**, and this script refuses if
the staged package ever holds a path that already exists on `main`."* Taken as a claim about **the
landing**, *"no landed file is appended to"* is false — one entry is appended to
`session/HANDOFF_LOG.md`, and the banner and message both say so. Taken in its own context — three
clauses about **the staged package**, the thing this script gates — it is true. It carries neither
forbidden universal, and it is in a script that never lands. **ADVISORY 5**, not a refusal: the
banner itself carves the paperwork out precisely, and the docstring does not.

---

## §6 — GENERATOR PLACEMENT

I `sed`-extracted `PYDOORS` from `build/free-tree-window-ceremony.sh` (116 lines), copied both
package files into a clone of `main`, and ran it:

```
-- doors README re-derived: 65 files, 38 door / 10 coordinator / 17 unestablished
```

**Placement, by the generator's own prefix rules and not by hand:**

| kind row | before (`git show main:…README.md`) | after | delta |
|---|---|---|---|
| records doors | 19 | **20** — `records-door-148` placed | +1 |
| banner doors | 21 | **22** — `banner-door-manifest2` placed | +1 |
| code doors | 11 | 11 | — |
| scripts doors | 5 | 5 | — |
| **files** | **63** | **65** | +2 |

**1 records door and 1 banner door — exactly the banner's `KINDSPLIT`**, and the README's
`38 / 10 / 17` is exactly what the banner states. Both refusal paths driven (§4). ✓

---

## §7 — THE CAP

`tools/door.py:147` on `main` is `MAX_DIFF_BYTES = 800_000`. The banner's justification for the
split — *"the records door reads the whole diff inlined and refuses above its own 800,000-byte
cap"* — cites the right constant. ✓

I applied the whole landing to a clone of `1ee4b42` — both files copied, the README re-derived by
the extracted generator, the entry appended by the extracted `PYAPPEND`, the banner inserted by the
extracted insertion block — and measured:

```
git diff --cached HEAD | wc -c   ->  133873          (16.7 % of the cap; headroom 666,127)
numstat: 6 6 README | 827 0 banner-door-manifest2 | 750 0 records-door-148 | 119 0 fix_plan | 49 0 HANDOFF_LOG
```

**It moved +47 from the maker's 133,826 on `3e16142`, and I can account for the whole of it.**
Per-path, at the two bases:

| path | @ `3e16142` | @ `1ee4b42` | Δ |
|---|---|---|---|
| `evidence/doors/README.md` | 7,052 | 7,334 | **+282** |
| `fix_plan.md` | 8,708 | 8,717 | +9 |
| `session/HANDOFF_LOG.md` | 4,031 | 4,036 | +5 |
| the two carried reports | 59,878 / 53,908 | 59,878 / 53,908 | **0** — base-independent |

The README grew because its six changed lines now name **65** files with `PROVDOOR` **38**, where
at `3e16142` they named 54 with 27. Against that, the banner **lost three wrapped lines**
(`+122 −0` → `+119 −0`) when the split sentences collapsed from thirteen named reports to `0`/`none`
— worth about −249 bytes. `+296 − 249 = +47`. (My own replay at `3e16142` gives **133,577**, which
is *today's* banner on *yesterday's* base — a hybrid nobody measured; it differs from the maker's
133,826 by exactly those three banner lines, which closes the arithmetic.) **The landing is nowhere
near the cap**, and the figure appears in no render, so nothing landed depends on it.

---

## §8 — VOLATILITY

**No figure in either render counts a file that is still being written.** The only files still
moving are this family's own door reports under `build/evidence[0-9]+/doors/` — and:

- `PENDING` **excludes that directory by the digit rule** (§2), which is why it is stable;
- `SPLITCOUNT`, `SPLITBYTES`, `BACKLOGCOUNT`, `BACKLOGBYTES`, `SHARE`, `PKGSWITHDOORS` and
  `ORDINAL` count `build/evidence*/**pkg**` only — no doors directory is in their walk;
- `DOORSBEFORE`/`DOORSAFTER` count `main`, and `PKGBYTES`/`PKGDIGEST`/`BYTEFORBYTE` count the
  staged bytes; all four are properties of things that are not moving.

**Driven, not reasoned:** I re-ran the fill at the end of my round, after the scripts door had
appended its live-`main` round, and `diff`ed against my first run — **identical, marker for
marker**. Writing *this* report into `build/evidence5/doors/` also moves no marker, for the same
reason. **Nothing here is a refusal ground on volatility.**

---

## §9 — WHAT THE OTHER DOORS VERIFIED, AND WHETHER THE BANNER CLAIMS MORE

I read `build/evidence5/doors/code-door-evidence5.md` (46,680 B, `2bc6b70470fc12fe`) and
`build/evidence5/doors/scripts-door-evidence5.md` (91,540 B, `68542a4d90b66456`) in full, including
every advisory, nit and hedge.

- **Code door — `CODE SAFE`** on all three rounds. Its BLOCKING 1 (the banner and message both
  saying a carried report closed `BANNER REFUSED`) is **cured in the bytes I hold**: the sentence
  now derives from `VERDICTS` and I verified it against the staged copies myself. Its NIT 3
  (`PENDING`) and MINOR 2 / NIT 4 are closed.
- **Scripts door — `SCRIPTS SAFE`** on its latest round (09:26 IST, on live `main` `1ee4b42`). Its
  independent walk agrees with mine on **every** marker, and its cap figure is **133,873**, byte for
  byte mine. It leaves **four cosmetic nits, none blocking** — N-l, N-m, N-n, N-o — all of which I
  reproduced and carry above as ADVISORY 1, 4, 2 and 6.

**The banner does not claim more than these two doors verified.** Every quantitative claim it makes
is one of the markers both doors re-derived, and its disclaimers (*"re-adjudicates nothing"*,
*"retrievable, not correct"*, *"this landing does not settle, re-open or re-adjudicate either"*) are
weaker than what the doors established, not stronger.

**One hedge I carry forward verbatim rather than paraphrase.** The scripts door grades N-o as
*"Not false (it under-states rather than mis-states)"*. I concur with that grading and do not
upgrade it.

---

## FINDINGS

### REFUSAL 1 (BLOCKING) — *"`main` is that merge"* is false, and the same banner states the sha that falsifies it

**Where.** All three prose places, typed and uncorrected by any marker:
`build/banner-evidence5-draft.md:43`, `build/land-msg-evidence5-draft.txt:33`, and the `PY2`
literal at `build/free-tree-window-evidence5.sh:738`.

**The sentence, from the banner:**

> *"This landing was staged holding room for a report that did not exist yet — the records door of
> the manifest2 landing, which is written only after that landing's pull request merges. **That
> pull request has merged, `main` is that merge, the door has written, and the room is filled by
> `records-door-148`, carried here.**"*

The land message and the log entry carry the same clause (*"The pull request has merged, `main` is
that merge, the door has written, and the file is carried here."*).

**What is true instead.** `main` is **`1ee4b42`**, the squash merge of **#151**. The #148 merge is
**`4133a2b`** — *"door: the door no longer inlines what its manifest says it excluded … (#148)"* —
and it is **three merges back**: `4133a2b` (#148) → `3e16142` (#149) → `6d87a05` (#150) →
`1ee4b42` (#151). `git merge-base --is-ancestor 4133a2b main` succeeds, so `main` **carries** that
merge; `main` **is not** that merge.

**Why this is blocking and not a nit.**

1. It is **false against the commit this very banner binds**. Four paragraphs earlier the same text
   says *"Measured on `main` at `1ee4b42`"*, and the pins carry
   `1ee4b425174fe3f590525ebed94962983bc9bb65`. A reader who runs `git log -1 main` gets #151. **The
   banner contradicts itself inside one document.** The log entry does the same within forty lines:
   its first bullet renders `**commit** `1ee4b42`` from `git rev-parse --short HEAD`.
2. It **lands, three times and permanently** — into `fix_plan.md`, into `session/HANDOFF_LOG.md`,
   and into the merge commit body on `main`.
3. It is **the exact species this family's doors have refused four times already**: a typed sentence
   sitting beside a derived measurement, true when written and stale since. The maker's own
   `MAKER-REPORT.md:321` shows the origin — *"`main` is **`4133a2b`**, which *is* that merge"* — so
   the literal identity claim is what was meant. The maker's later DELTAs record that `main` moved
   to `3e16142` (DELTA 9 §superseded index, DELTA 11, DELTA 12) and re-measured every **marker**
   against it; **this clause is prose and no marker reaches it**, so re-running the fill does not
   correct it and has not.
4. **No door has adjudicated it.** I grepped both evidence5 doors for the clause; neither names it.
   It is not a re-report of a closed finding.

**What survives.** The rest of the paragraph is true and is the part that matters: PR #148 **has**
merged, the records door **has** written, and the room **is** filled by `records-door-148`. The
defect is the identity clause alone.

**The cure is one clause in three files** (drafts at `banner-evidence5-draft.md:43` and
`land-msg-evidence5-draft.txt:33`, plus the `PY2` literal at line 738) — e.g. *"That pull request
has merged and `main` carries that merge"*, or better, a sentence that does not pin `main` to a
commit the fill already renders. **A cure that reaches two of the three is not a cure** — the
maker's own DELTA 8 §M1 names that pattern, and §M1 is itself an instance of it (see ADVISORY 6).
I also note, for the hand that cures it, that the same stale sentence sits in the fill's `AWAITED`
comment (`build/fill-banner-evidence5.py`, *"`main` is that merge (4133a2b)"*), which does not land
but will mislead the next reader.

### ADVISORY 1 — *"staged across 1 packages"*
Bare plural at one; `111790` also unseparated where the same texts write `800,000`. True numbers,
poor reading. The scripts door's **N-l**; cosmetic.

### ADVISORY 2 — three clauses quantify over an empty set
*"0 bytes between them"*, *"each stays declared in the shared provenance meanwhile"*, *"each is a
verbatim record whose subject is that shape"*. Vacuously true at zero; dead prose, not a wrong
number. The scripts door's **N-n**.

### ADVISORY 3 — *"no ten-digit run needed a middle dot"* is narrower than it reads
True of the copy as it stands, because `records-door-148.md` already carries **17** middle-dotted
ids applied by its own door at write time under the convention its own header declares. The
landing inserted none — `cmp` proves it — and `DOTTEDIDS 0` is exact. Recorded so the sentence is
not later read as "this report contains no ten-digit id".

### ADVISORY 4 — *"And Of every OTHER door report…"*
Capital `Of` mid-sentence, in both renders and therefore in `fix_plan.md`. Invisible to the
duplication guard. The scripts door's **N-m**.

### ADVISORY 5 — the fill's sentinel reads wider than the landing
*"edits nothing: no landed line moves, no landed file is appended to"* — true of the staged package,
false of the landing, which appends to `session/HANDOFF_LOG.md`. Scoped correctly by context, and
in a script that never lands. §5.

### ADVISORY 6 — `MAKER-REPORT.md` DELTA 8 §M1 claims a cure it did not apply
§M1 says the `PY2` literal *"now reads: …**each of them** concluded what its own last line says…"*.
Driven wrap-safe over the current window (`674e2b25b5f84a6e`): `each of them concluded` occurs **0**
times and `One of them concluded` occurs **1**. The rendered entry therefore reads *"**One of them**
concluded what its own last line says … : `banner-door-manifest2` closes `BANNER SAFE`,
`records-door-148` closes `RECORDS SAFE`"* — a singular subject introducing two verdicts. The
scripts door found the same thing independently and graded it **N-o**, *"Not false (it under-states
rather than mis-states)"*; **I concur with that grading and do not upgrade it**. What I add is that
§M1's cure claim stands **unsuperseded** in the maker report (the superseded indexes are at DELTA 4,
7 and 10; DELTA 8 has none), so the report asserts a cure the artefact does not carry. Worth curing
in the same pass as REFUSAL 1, since both are in the same `PY2` literal.

---

## ACCOUNTING

**Three clones of the founder's checkout**, all in scratch; the checkout itself **cloned from and
never written to** — branch `main`, `main` `1ee4b42`, `dirty 0` at my open and at my close, no
stash, no branch change, no `pkill`.

**The fill run twice without `--write`**, rc 0 both times, marker tables `diff`-identical to each
other and to the coordinator's run. **`build/free-tree-window-evidence5.sh` was never executed** —
`PY2`, `PYDOORS`, `PYAPPEND` and the banner-insertion block were `sed`-extracted into scratch and
run there. **The three real renders did not move**: `banner-evidence5.txt` `5660c67e0dee0404`,
`land-msg-evidence5.txt` `a4ca469ef292791f`, `evidence5-package-pins.txt` `3b8d6dc05455ba9e` at my
open and at my close, as did both drafts, the fill and both windows. **The package did not move** —
`27e051b130a4ee09` / `b3a93dec485a5229`, 111,790 bytes, at both ends.

**Log entry generated and checked: 585 words against `FLOOR = 579`** — six words of headroom, and
the floor's own comment records the same 585. Generated on `1ee4b42`; the base does not change the
count (the short sha is 7 characters either way).

**`__pycache__` under `build/`: 59 directories and 528 `.pyc` at my close** — the identical figure
this landing's scripts door measured at both its open and its close, which is the evidence that I
created none; every script I executed ran from scratch or on a clone. **No wall opened**: I read no `sheets/`, no
`exchange/founder-lane/`, no `exchange/sealed-lane/`, nothing named `DOSSIER`, no `crucible/ANSWERS*`,
no `.env`, nothing under `~/Work/Libration Docs`. **No key, token or person-datum printed.** **No
model called, nothing posted to GitHub.** Worker **971**, mine alone. **Scratch removed.**

**This report screened before signing** with `main`'s own `packages/spine/pii.py`, driven rather
than eyeballed: **`PHONE` minus `ALLOWED_PHONE` — 0 hits**; `FICTIONAL_LOCAL_PHONE` — **0**; both
retired claim strings — **0**. **`EMAIL` returns 4**, and I record them rather than round them to
zero: all four are `noreply@anthropic.com`, quoted where I verify the land message's trailers and
where I cite `_COMMIT_TRAILER` itself. That is the one address `main`'s guard pins — under
`evidence/` — so it is exempt in the tree this report will eventually be carried into, and it will
count toward that landing's `PINNEDTRAILER` exactly as the two in `records-door-148.md` do here.

**Convention.** sha256 and tree digests in this report are written **whole**. `PHONE` is bounded on
both sides by a hex guard and does not match a digest substring — driven above, 0 hits — and a
middle dot inside a digest would corrupt the one thing here whose byte-exactness matters most. This
report quotes no ten-digit id of any other kind.

---

# THE VERDICT

**The numbers are right — every one of them.** I re-derived all thirty-odd markers by my own walk
and the fill is wrong about none. The pins' set digest reproduces from the bytes, including the
newline the join depends on; `main`'s sha and the message's digest bind; the split markers all
reach zero **by derivation** and the prose they feed still says something true at zero. The
package is two files, 111,790 bytes, `cmp`-identical to their sources with **no note and no dot
inserted**, carrying no redaction and needing none. The generator places them 1 banner / 1 records
and refuses both ways when asked. `PENDING` is 0 under exactly the rule the banner states, and
after this landing nothing of the backlog is held back but this family's own doors — which the
banner says, with no number, and says nothing stronger. The universals are clean in all four
places, wrap-safe. The cap has 666,127 bytes of headroom. No figure is volatile.

**One sentence does not survive being driven, and a banner door refuses sentences.**
*"`main` is that merge"* is false: `main` is `1ee4b42`, the #151 merge, three merges past the #148
merge it names — and the same banner, four paragraphs earlier, states the sha that proves it. It is
typed, no marker reaches it, it is in all three texts, and it lands in `fix_plan.md`, in
`session/HANDOFF_LOG.md` and in the merge commit body. No door has ruled on it. The cure is one
clause in three files, and it must reach all three.

BANNER REFUSED


---

# DELTA ROUND — 2026-09-11, judging DELTA 13's cures

**Door:** the same independent banner door, second round. **Model:** Claude Opus 5 (1M context) —
`claude-opus-5[1m]`. **Effort:** maximum. **Worker id:** `SPINE_TEST_WORKER=971`.
**Nothing above this line is edited** — including my own round-one accounting, one line of which
was wrong; the correction is appended at the end of this section rather than written over it.

**Custody, unchanged.** Read-only everywhere. `build/free-tree-window-evidence5.sh` was **never
run**; `PY2`, `PYTOK` and the shared `PYDOORS` were `sed`-extracted into scratch and run there.
The fill ran **only without `--write`**. I edited nothing under `build/` but this file.

## D0 — THE BYTES, MEASURED BEFORE ANYTHING ELSE

| file | bytes | `sha256[:16]` | coordinator said | |
|---|---|---|---|---|
| `build/banner-evidence5.txt` | 8,073 | `c6176322a2b94a24` | `c6176322a2b94a24` | ✓ |
| `build/land-msg-evidence5.txt` | 7,519 | `b85477f78ed7181d` | `b85477f78ed7181d` | ✓ |
| `build/evidence5-package-pins.txt` | 254 | `3b8d6dc05455ba9e` | unchanged | ✓ |
| `build/banner-evidence5-draft.md` | 7,577 | `2d1cb22238bc4ce4` | `2d1cb22238bc4ce4` | ✓ |
| `build/land-msg-evidence5-draft.txt` | 6,832 | `2e3284b4d817b5c8` | `2e3284b4d817b5c8` | ✓ |
| `build/fill-banner-evidence5.py` | 43,091 | `05a5bcfa1e8782b9` | `05a5bcfa1e8782b9` | ✓ |
| `build/free-tree-window-evidence5.sh` | 52,916 | `de01c9e5870ed7cd` | `de01c9e5870ed7cd` | ✓ |
| `build/evidence5/MAKER-REPORT.md` | 71,192 | `2437d1e1b9e34a92` | `2437d1e1b9e34a92` | ✓ |
| `build/doors-provenance.py` | 6,415 | `daae31763eef0e41` | — | unmoved |
| `build/free-tree-window-ceremony.sh` | 20,141 | `8d18b770fbf7c31c` | — | unmoved |

**The package did not move**: `banner-door-manifest2` `27e051b130a4ee09` (58,834 B),
`records-door-148` `b3a93dec485a5229` (52,956 B), 111,790 B, and the pins with them. **Both of
this landing's other doors are unmoved** — `code-door-evidence5.md` `2bc6b70470fc12fe`,
`scripts-door-evidence5.md` `68542a4d90b66456` — so neither has seen the clauses this round
introduced. `main` is `1ee4b42`, the founder's checkout clean.

**My fill run is `diff`-identical to the coordinator's `fill-evidence5-r2.out`**, save that
file's one `-- wrote …` line, which only a `--write` run emits.

## D1 — MY REFUSAL: **CURED, AND CURED BY MEASUREMENT**

The new marker, and I drove both of its legs myself rather than reading the note:

```sh
git log --grep '(#148)' --format=%h main   ->  4133a2b        (exactly one commit)
git merge-base --is-ancestor 4133a2b main  ->  rc 0           (ancestor of 1ee4b42)
git log --oneline -1 4133a2b -> "door: the door no longer inlines what its manifest says
                                 it excluded … (#148)"
```

**`4133a2b` is the #148 merge, it is the only commit on `main` whose subject carries `(#148)`,
and it is an ancestor of `1ee4b42`.** The fill refuses on either leg — `len(am) != 1` and the
`merge-base` non-zero return — and both refusals are in the code, not in a comment.

The three texts now read:

- **banner** — *"That pull request has merged as `4133a2b`, which `main` at `1ee4b42` carries,
  the door has written, and the room is filled by `records-door-148`, carried here."* **TRUE.**
- **message** — the same sentence, unbackticked to its own convention. **TRUE.**
- **`PY2` entry** — *"The pull request has merged and `main` carries that merge, the door has
  written, and the file is carried here."* **TRUE, and it names no sha**, so nothing there can go
  stale as `main` moves. This is the better of the two forms and I record it as such.

**Wrap-safe `is that merge`, my own joined-and-flattened count**: banner render **0**, message
render **0**, joined `PY2` literals **0**, fill docstring **0**, banner draft **0**, message draft
**0**. The whole fill source carries **1** — the comment that quotes the defect it cures, which
reaches no render. **The maker's T3 table is exactly what I measure.** **REFUSAL 1 is closed.**

## D2 — A NEW REFUSAL: `TOKENCLAUSE`'s EMPTY BRANCH ASSERTS A REFUSAL THAT CANNOT FIRE

**The clause**, in the banner and the message (the `PY2` entry carries no token sentence):

> *"**No staged file quotes the fill-marker token shape at all**; **the guard that counts them
> refuses a token new to any staged file either way**, which is the check a zero here does not
> make unnecessary."*

The first half is **TRUE** — I drove `__[A-Z][A-Z0-9_]*__` over both staged files: 0 matches.
**The second half is false, and it is the half that carries the sentence's whole point.**

**The guard that counts them is `PYTOK`** (`build/free-tree-window-evidence5.sh`, *"the
placeholder guard over EVERY staged file"*). I `sed`-extracted it and drove it three ways on
copies of the staged package in scratch:

| input | result |
|---|---|
| the package exactly as staged | `0 token name(s) quoted by 0 of them (none)` — **exit 0** |
| **a token appended to a staged report under `evidence/doors/`** | `1 token name(s) quoted by 1 of them (records-door-148.md)` — **exit 0, NOT refused** |
| a token in a staged file outside `evidence/doors/` | `REFUSE: placeholder token(s) survive in evidence/verify/stray.md` — exit 1 |

`PYTOK` refuses a token **only** in a staged file outside `evidence/doors/` — and
`build/fill-banner-evidence5.py` already refuses any such path before the window ever opens:

```
REFUSE: this landing may only ADD under evidence/doors/; the package carries [...]
```

**So the set of staged files for which that refusal can fire is empty, by construction, for every
package this landing can ever stage.** The clause claims a refusal that is unreachable in exactly
the case it describes.

**The tooling's own comment, eighteen lines above `PYTOK`, says the opposite in plain words:**

> *"`evidence/doors/` **IS A VERBATIM RECORD and is counted rather than filled** — a carried door
> report's bytes are compared to the door's own original by the records door's §4.7 check 2, so a
> fill here would be the forgery that check exists to catch. **The exemption is not a file-shaped
> hole: every token found is counted and named.**"*

That is the honest design and it is correct: safety here comes from the **byte comparison to the
source**, not from a refusal in the counting guard.

**The strongest charitable reading does not save it.** A token *injected into a copy* would indeed
be refused — by the fill's byte-identity check (*"REFUSE: %s is not the bytes of its source"*),
which fires on **any** byte difference and is not "the guard that counts them". And the case the
non-empty branch of this very marker describes — a report whose **source** genuinely quotes a
token shape, counted and reported, never filled — is refused by **nothing at all**, which is the
whole point of the exemption. Under every reading the clause overstates.

**Severity.** I grade this BLOCKING on the same standard I applied to my first refusal: it is a
checkable mechanism claim, it fails when driven, it contradicts its own tooling twenty lines away,
and it lands in `fix_plan.md` and in the merge commit body. It is a **regression**: the clause it
replaced — *"0 staged files quote the fill-marker token shape — none — and each is a verbatim
record whose subject is that shape, counted and reported, never filled"* — was **true**, and its
only fault was a vacuous trailing `each`. A cure for dead prose must not cost a true sentence.

**The cure is one branch in one place**, and DELTA 13's own refactor is what makes that so: the
clause is now generated from `TOKENCLAUSE`'s empty branch in `build/fill-banner-evidence5.py`, so
a single edit reaches both renders at once. Something like *"…at all; every token any staged file
quotes is counted and named rather than filled, and a token in a staged file outside
`evidence/doors/` refuses the window"* states what the guard does. **`DELTA 13` presents this
clause in its T2 table and never drives it**, which is how it got past the round that introduced it.

## D3 — THE OTHER FIVE ADVISORIES

**ADVISORY 1 — *"staged across 1 packages"*: CURED.** `PKGSWITHDOORS` renders **"1 package"**,
its plural derived. Wrap-safe `1 packages`: **0** in both drafts and both renders; the one hit in
the fill source is the marker's own `how`, quoting the defect.

*The unseparated byte figure: the defence is TRUE and I verified it against `main` rather than
accepting it.* Reading `main`'s own `fix_plan.md` with the blockquote unwrapped, the landed
banners carry `726921 bytes`, `1518588 bytes`, `791667 bytes`, `679877 bytes`, `614344 bytes` —
all unseparated. `111790` is this family's convention on `main`, and changing one figure and not
the others would make the banner inconsistent with what has already landed. **Advisory withdrawn.**

**ADVISORY 2 — vacuous clauses: TWO OF THREE CURED, THE THIRD REGRESSED (D2).**
- `SPLITCLAUSE` now reads *"**No door report is staged under any other evidence landing's
  package**: this is the last of the split, and every report the earlier packages held is on
  `main`. … and each stayed declared in the shared provenance until its own landing ran."*
  **TRUE, and no longer vacuous** — the trailing `each` now quantifies over a **non-empty set of
  13**. I drove it: all 13 `evidence/doors/*.md` staged by `evidence2`, `evidence3` and
  `evidence4` are on `main`, and **all 13 are declared** in `doors-provenance.py`. 0 undeclared.
- `PENDINGCLAUSE` now reads *"Every OTHER door report the campaign has written is already on a
  landing's package or on `main`: counted over `build/*/doors/` against every evidence package,
  **none is unplaced**."* **TRUE** — my own walk gives `PENDING 0`, and *"none is unplaced"* is a
  rule-shaped sentence rather than a count over nothing. The *"0 bytes between them"* clause is gone.
- `TOKENCLAUSE` — **D2.**

**ADVISORY 3 — the dot claim: CURED IN THE BANNER, NOT IN THE MESSAGE.** Measured, all four files:

| | `no run in either copy was dotted by this landing` | `nothing needed dotting` |
|---|---|---|
| banner draft / banner render | **1 / 1** | 0 / 0 |
| message draft / message render | **0 / 0** | **1 / 1** |

The banner is now exact. The **message still reads *"…and reds nothing, so nothing needed
dotting"***. That sentence is not false — it was the wording I graded *"accurate as written,
narrow"* in round one, and it remains true of the copy as it stands — so this is an **advisory,
not a refusal**. But it is the family's own recurring shape: *"the prose lives in four files per
landing … and a cure that reaches three of them is not a cure"* (DELTA 8 §M1). This cure reached
one of two. **ADVISORY A (carried).**

**ADVISORY 4 — *"And Of"*: CURED.** Case-sensitive `And Of`: **0** in both drafts, both renders,
the joined `PY2` and the whole fill. The joint is gone because the sentence is now one marker.

**ADVISORY 5 — the fill docstring: CURED.** It now reads *"It adds files under `evidence/doors/`
and edits nothing: every staged path is an addition and this script refuses if one of them already
exists on `main`. **The WINDOW writes three more paths that are not additions and are not this
package's** — the banner into `fix_plan.md`'s `## Now`, one appended entry in
`session/HANDOFF_LOG.md`, and `evidence/doors/README.md` rewritten in place…"*. The universal is
scoped to the package and the three paperwork paths are named by write mode. **TRUE.**

**ADVISORY 6 — DELTA 8 §M1's unapplied cure: CORRECTED AND APPLIED.** The maker measured the same
thing I did (`One of them concluded` 1, `Each of them concluded` 0 at the time §M1 was written),
appended the correction to its SUPERSEDED INDEX rather than writing over §M1, and applied the cure.
**I confirm both halves independently**: the rendered entry now reads *"**Each of them** concluded
what its own last line says, read from the staged bytes rather than remembered: `banner-door-manifest2`
closes `BANNER SAFE`, `records-door-148` closes `RECORDS SAFE`."* Wrap-safe `One of them concluded`:
**0** everywhere. **Closed.**

## D4 — ADVISORY B (NEW): THE BANNER'S MARKDOWN NOW LANDS IN THE COMMIT BODY

The three whole-clause markers are rendered **once** and injected into **both** drafts, so the
banner's markdown travels into the land message, which becomes a plain-text commit body on `main`.
Measured — `**bold**` spans in `build/land-msg-evidence5.txt`: **3**.

```
**No staged file quotes the fill-marker token shape at all**
**No door report is staged under any other evidence landing's package**   (wrapped mid-span)
**none is unplaced**
```

The message's own convention for emphasis is CAPITALS — `NO LANDED LINE IS EDITED`, `APPENDED`,
`REWRITTEN IN PLACE`, `IDS DOTTED IN COPY`, `NOT CLAIMED`, `BY RULE THEY RIDE…` — and the previous
render (`a4ca469ef292791f`) carried **0** `**` spans. The same leak brings backticks the message
elsewhere does not use (*"is on `main`"* beside its own *"measured on main at 1ee4b42"*).

**Cosmetic, not false**, and a consequence of the refactor rather than a defect in it. If it is
worth fixing, the lazy fix is one branch per marker rendering the message's form, not two markers.

## D5 — EVERYTHING MECHANICAL, RE-DRIVEN

**Universals, wrap-safe, all four places** (literals joined, whitespace flattened):

| | banner | message | `PY2` entry | fill docstring |
|---|---|---|---|---|
| `nothing landed is edited` | **0** | **0** | **0** | **0** |
| `nothing edited` | **0** | **0** | **0** | **0** |
| `no landed line is edited` total | 2 | 2 | 2 | 0 |
| **unqualified** `(?! by any of)` | **0** | **0** | **0** | **0** |

Every occurrence printed in full and each one qualified: the banner's head clause reads exactly
**"AND NO LANDED LINE IS EDITED BY ANY OF THEM."**; its ¶1 *"no landed line is edited by any of
them"*; the message's *"no landed line edited by any of them"* (participle form, which the `is`
discriminator would miss — recorded so the count is not read as complete) and its *"NO LANDED LINE
IS EDITED by any of them"*; the entry's *"by any of this"* and *"by any of them"*.

| check | result |
|---|---|
| land message lines over 80 columns | **0** (111 lines) |
| landed banner after the window's 76-col blockquote wrap | **120 lines, max 78 columns, 0 over 80** |
| placeholders surviving | **none**, in all three |
| `⟢`-dates in the banner | **exactly 1**, `2026-09-11` = today |
| trailers, last two lines in order, byte for byte | ✓ |
| standalone-integer sets, banner vs message | **identical** — `{0,1,2,3,4,5,6,10,16,17,38,63,65,591,800,111790}`, none either-only |
| retired claim strings | **0** in banner, message, entry and package |
| log entry | **586 words** against `FLOOR = 580` — six words of headroom; the floor's comment records the same 586, re-measured on `1ee4b42` |

**Markers, my own walk again** (`main` has not moved, and neither has the package): `ADDS` 2,
`TOTALPATHS` 5 (dirty **5** in my dry landing), `PKGBYTES` 111,790, `BYTEFORBYTE` **2 of 2** by
`cmp` against `build/manifest2/doors/` with **no note and no dot inserted** and **no redaction**
(`Landed copy, marked redaction` absent from both copies), `DOORSBEFORE` 63 / `DOORSAFTER` 65,
`PROVDOOR`/`PROVCOORD`/`PROVUNSET` **38/10/17 = 65**, `SPLITCOUNT`/`SPLITBYTES` **0/0**,
`PENDING` **0**, `PKGSWITHDOORS` 1, `ORDINAL` first, `SHARE` 100.0 %, `PHONEHITS` **0**,
`PINNEDTRAILER` **2**, `STALEHITS` **0**, `NWALLS`/`NSUBSTR`/`NWALLTOTAL` **4/2/6**,
`WALLQUOTES`/`WALLFILES` **6/2**, `os.environ` **0** (correct branch), `WALLLINE` **591** (the sole
such line), `VERDICTS` read from each copy's own last line. **The pins' SET digest re-derives to
`84722e2d296d8fc3`** and the message digest to **`b85477f78ed7181d`**, both as the banner states.

**The excluded set is now 15 files, not 14** — `banner-door-evidence5.md`, this report, has
appeared under `build/evidence5/doors/` since my last round. It is excluded by the same digit rule
and moves no marker; the fill's table is unchanged. **That is the exclusion working, driven on a
file that did not exist when the rule was written.**

**Generator placement**, extracted `PYDOORS` on a clone with both files present:
`65 files, 38 door / 10 coordinator / 17 unestablished`; records doors 19 → **20**, banner doors
21 → **22**. **1 records door and 1 banner door**, exactly `KINDSPLIT`.

**The cap: 134,070** on `1ee4b42` — the maker's figure exactly, and **16.8 %** of
`MAX_DIFF_BYTES = 800_000` (`tools/door.py:147`), headroom 665,930. It moved **+197** from my last
round's 133,873 because the banner gained one wrapped line (`119 0` → `120 0`) and the entry one
(`49 0` → `50 0`); the two carried reports are byte-identical in both runs.

**Volatility: none.** No figure in either render counts a file still being written — `PENDING`
excludes `build/evidence[0-9]+/doors/`, and every other walk is over `pkg` directories, `main`, or
the staged bytes. Driven, not reasoned: my own report appearing in that directory mid-round moved
no marker.

## CORRECTION TO MY OWN ROUND-ONE ACCOUNTING

**`build/__pycache__/doors-provenance.cpython-314.pyc` is mine.** The maker's appended correction
names it — *"written 2026-09-11 08:04:01 … It is a door's `importlib` import"* — and the door is
me. In round one I read `build/doors-provenance.py` with
`importlib.util.spec_from_file_location` + `exec_module`, twice, inside that window. **Driven,
because I will not assert my own hand either**: I copied the file to scratch, cleared the cache
and re-ran the same call — it wrote `__pycache__/dp-probe.cpython-314.pyc`. That call writes
bytecode; `exec(open(...).read())`, which the fill and the window both use, does not, and
`importlib` appears **0** times in either.

**My round-one sentence was wrong in its reasoning, not only its conclusion.** It said the
59-directory / 528-`.pyc` figure was *"the evidence that I created none"*. It is not: the scripts
door measured that figure at **09:26**, after **08:04**, so its open already contained my file.
A count that is stable across another door's window says nothing about what happened before that
window opened. **The accurate claim is: I created one `.pyc` under `build/` in round one, in
breach of my own charge, and none in this round** (the count is still 59/528 and the mtime is
still 08:04:01 — the cached file was valid, so my `importlib` call this round rewrote nothing).

**I did not delete it**, and the reason is not convenience: the scripts door is reading this
tooling in parallel and reports that exact set at its open and its close, so removing a file from
it mid-round would move a number under another door. **I flag it for the coordinator to remove**,
and I have used `exec(open(...).read())` for the rest of this round.

## ACCOUNTING — DELTA ROUND

**One fresh clone** of the founder's checkout, in scratch; the checkout **cloned from and never
written to** — branch `main`, `main` `1ee4b42`, **dirty 0, stashes 0** at my open and my close.
**The window was never run.** The fill ran **without `--write`**, rc 0, its table `diff`-identical
to the coordinator's `r2`. `PY2`, `PYTOK`, `PYDOORS` and the two write blocks were `sed`-extracted
into scratch and run against clones only.

**Nothing in `build/` moved under me**: all ten tooling and render digests in §D0 are identical at
my open and my close, and the package is `27e051b130a4ee09` / `b3a93dec485a5229` at both ends.
**`__pycache__` under `build/`: 59 directories, 528 `.pyc`, the single file in
`build/__pycache__/` still dated 08:04:01** — I added none this round, and the correction above
says plainly that I added that one in round one.

**No wall opened** — no `sheets/`, no `exchange/founder-lane/`, no `exchange/sealed-lane/`, nothing
named `DOSSIER`, no `crucible/ANSWERS*`, no `.env`, nothing under `~/Work/Libration Docs`. **No
key, token or person-datum printed. No model called, nothing posted to GitHub.** Worker **971**.
**Scratch removed.**

**This section screened before signing**, driven with `main`'s own `packages/spine/pii.py`:
`PHONE` minus `ALLOWED_PHONE` — **0**; `FICTIONAL_LOCAL_PHONE` — **0**; both retired claim strings
— **0**. `EMAIL` returns only `noreply@anthropic.com`, the address `_COMMIT_TRAILER` pins under
`evidence/`, quoted where I verify the message's trailers. sha256 digests are written **whole**,
for the reason given in my round-one convention note. This report quotes no ten-digit id.

## THE VERDICT — DELTA ROUND

**My refusal is cured, and cured the right way: by measurement.** `AWAITEDMERGE` locates the #148
merge by its pull-request number, proves it an ancestor of `main`, and refuses on either leg;
`4133a2b` is the sole `(#148)` commit and is an ancestor of `1ee4b42`; the entry states the
ancestry with no sha at all, so it cannot go stale again. Five of my six advisories are closed —
four cured, one withdrawn after I checked the convention against `main` itself — and the sixth,
DELTA 8 §M1, was corrected in the open rather than written over. Every marker re-derives to my own
walk, every universal is clean wrap-safe in all four places, the entry clears its re-measured
floor by six words, the generator places both reports, and the cap has 665,930 bytes of headroom.
**This is a better banner than the one I refused, in every part but one.**

**The exception is a sentence that did not exist last round.** `TOKENCLAUSE`'s empty branch says
*"the guard that counts them refuses a token new to any staged file either way"*. I extracted that
guard and drove it: a token appended to a staged report under `evidence/doors/` returns **exit 0
and a count of one**, not a refusal — and every path this landing can stage is under
`evidence/doors/`, because the fill refuses any other. The refusal it names cannot fire, its own
tooling's comment says so in plain words eighteen lines above it, and it replaced a clause that
was true. It lands in `fix_plan.md` and in the merge commit body.

**The cure is one branch in one file**, and it reaches both renders at once — which is the one
good thing about having found it after the refactor rather than before.

BANNER REFUSED


---

# DELTA ROUND 2 — 2026-09-11, judging DELTA 14's cures

**Door:** the same independent banner door, third round. **Model:** Claude Opus 5 (1M context) —
`claude-opus-5[1m]`. **Effort:** maximum. **Worker id:** `SPINE_TEST_WORKER=971`.
**Nothing above this line is edited.** Read-only everywhere; the window was **never run**;
the fill ran **only without `--write`**; `PY2`, `PYTOK` and the shared `PYDOORS` were
`sed`-extracted into scratch and run against my own clone. **This round I read
`build/doors-provenance.py` with `exec(open(...).read())`, never `importlib`** — the change my
round-one correction promised, and the reason this round adds no `.pyc`.

## E0 — THE BYTES

| file | bytes | `sha256[:16]` | coordinator said | |
|---|---|---|---|---|
| `build/banner-evidence5.txt` | 8,354 | `f4c15e6737363141` | `f4c15e6737363141` | ✓ |
| `build/land-msg-evidence5.txt` | 7,814 | `634af01c5b94d33a` | `634af01c5b94d33a` | ✓ |
| `build/evidence5-package-pins.txt` | 254 | `3b8d6dc05455ba9e` | unchanged | ✓ |
| `build/fill-banner-evidence5.py` | 44,247 | `fc40f4a62f8f8a3c` | `fc40f4a62f8f8a3c` | ✓ |
| `build/land-msg-evidence5-draft.txt` | 6,858 | `8cb57f251226a61e` | `8cb57f251226a61e` | ✓ |
| `build/banner-evidence5-draft.md` | 7,577 | `2d1cb22238bc4ce4` | unchanged | ✓ |
| `build/free-tree-window-evidence5.sh` | 52,916 | `de01c9e5870ed7cd` | unchanged | ✓ |
| `build/evidence5/MAKER-REPORT.md` | 79,663 | `ae5f83ad78127672` | `ae5f83ad78127672` | ✓ |
| `build/doors-provenance.py` / `build/free-tree-window-ceremony.sh` | 6,415 / 20,141 | `daae31763eef0e41` / `8d18b770fbf7c31c` | — | unmoved |

**The package did not move**: `27e051b130a4ee09` (58,834 B) and `b3a93dec485a5229` (52,956 B),
111,790 B, pins with them. The **window did not move**, so the `PY2` entry is the one I already
judged; I re-rendered it anyway. `main` `1ee4b42`, founder's checkout **dirty 0**.
**My fill run is `diff`-identical to the coordinator's `fill-evidence5-r3.out`**, save that file's
one `-- wrote …` line.

*The scripts door has grown to 104,008 B (`7b76854645e27403`) and signs `SCRIPTS SAFE` at
09:52 IST against the **previous** fill `05a5bcfa1e8782b9` — so its one remaining nit, N-p, was
raised against bytes that have since moved. I judge the bytes in front of me.*

## E1 — MY REFUSAL: **CURED, AND CURED BY STATING WHAT THE GUARD ACTUALLY DOES**

The clause now reads, in banner and message alike:

> *"**No staged file quotes the fill-marker token shape at all.** A token in a staged report under
> `evidence/doors/` is COUNTED AND REPORTED, never filled and never refused — that directory is a
> verbatim record and the window says so in its own comment; the guard refuses a token only in a
> staged path OUTSIDE `evidence/doors/`, which this fill refuses before the guard is reached. So
> the zero is a count of what these two reports quote, and not a guarantee produced by a refusal."*

**I re-extracted `PYTOK` and drove every leg of it myself rather than accept the maker's re-drive**
(and I used a different file from the maker's, to make it my own measurement):

| input | result | the clause says |
|---|---|---|
| the package exactly as staged | `0 token name(s) quoted by 0 of them (none)` — **exit 0** | *"No staged file quotes … at all"* ✓ |
| a token appended to **`banner-door-manifest2.md`**, under `evidence/doors/` | `1 token name(s) quoted by 1 of them (banner-door-manifest2.md)` — **exit 0** | *"COUNTED AND REPORTED, never filled and never refused"* ✓ |
| the same token in a staged path outside `evidence/doors/` | `REFUSE: placeholder token(s) survive in evidence/verify/stray.md` — exit 1 | *"refuses a token only in a staged path OUTSIDE"* ✓ |
| `build/fill-banner-evidence5.py`, the `outside` guard | `REFUSE: this landing may only ADD under evidence/doors/; the package carries […]` | *"which this fill refuses before the guard is reached"* ✓ |

**`only` is exact**: `PYTOK`'s sole other refusal is for a non-UTF-8 staged file, which is not a
token refusal. **The window's comment is where the clause says it is** — *"`evidence/doors/` IS A
VERBATIM RECORD and is counted rather than filled"*. And the closing sentence — *"the zero is a
count of what these two reports quote, and not a guarantee produced by a refusal"* — is the honest
framing my refusal asked for: it declines to convert a measurement into a promise.

**Wrap-safe, all eight places** (two renders, the entry, the docstring, both drafts, the joined
`PY2` literals, the whole fill source): `refuses a token new to any staged file` = **0**.
**The ground I refused on is gone.**

**On the brief's `refuses a token` grep — the maker was right to report it as 1 and not reword to
zero, and I record that I never asked for it.** My ground was a false mechanism claim, not a
string. The phrase now survives only inside the sentence that states the boundary correctly:
`refuses a token only in a staged path OUTSIDE` = **1 in the banner, 1 in the message**, and that
is the sentence doing the work. **Zeroing a search by rewriting a true sentence would have been the
defect, not the cure.**

## E2 — MY TWO ADVISORIES: BOTH CURED

**ADVISORY A — the dot cure reached one of two: CURED.** Measured in all four files:

| | `no run in either copy was dotted by this landing` | `nothing needed dotting` |
|---|---|---|
| banner draft / render | 1 / **1** | 0 / **0** |
| message draft / render | 1 / **1** | 0 / **0** |

Banner and message now carry the **same** claim, and it is the exact one.

**ADVISORY B — markdown leaking into the commit body: CURED, and cured at substitution.**
`fill()` gained `plain=True` for the message and strips `**` from **every substituted value**, so
the next marker someone bolds is covered without a second edit. Measured:

| | `**` spans | raw `**` | backtick chars / spans |
|---|---|---|---|
| `build/land-msg-evidence5.txt` (this round) | **0** | **0** | 34 / 17 |
| the same render last round (`b85477f78ed7181d`) | 3 | — | — |
| `build/land-msg-evidence5-draft.txt` | — | **0** | — |
| `build/banner-evidence5.txt` (markdown, correctly) | 28 | — | — |

**The convention was measured, not asserted, and I re-measured it**: `git log --format=%B -3 main`
carries **0 `**` spans and 122 backtick characters (61 spans)**. So the bold is foreign to a commit
body on `main` and the backticks are not — keeping them is right.

*One unit reconciliation, so two true numbers do not look like a disagreement:* the maker reports
**34** backticks in the message and **122** on `main`; I measure **17** and **61** *spans*. The
maker counted **characters**, I counted **pairs** — 17 × 2 = 34 and 61 × 2 = 122. Both correct;
I state my unit because the numbers otherwise read as a conflict.

## E3 — N-p, THE SCRIPTS DOOR'S LAST NIT: CURED IN THE BYTES I HOLD

Raised against `05a5bcfa1e8782b9`; the fill is now `fc40f4a62f8f8a3c`. **I rendered the format
strings myself at every arity** rather than reading the swap:

| arity | `SPLITCLAUSE` non-zero branch renders |
|---|---|
| 1 report, 1 landing | *"**1 door report is staged under 1 other evidence landing's package and absent from `main`** — `a`, 100 bytes — because…"* |
| 2 reports, 1 landing | *"**2 door reports are staged under 1 other evidence landing's package…** — `a`, `b`, 200 bytes **between them**…"* |
| 3 reports, 2 landings | *"**3 door reports are staged under 2 other evidence landings' packages…** — 300 bytes between them…"* |

**The possessive is on the landing and the plural on the package, at every arity**, and the third
facet the scripts door named is cured with it: *"between them"* is **dropped at exactly one**
(`"" if len(sp) == 1 else " between them"`), where there is no *them* to be between.
`PENDINGCLAUSE` at 1 gives *"**1** is on no landing's package at all"* and at 2 *"**2** are"*;
`TOKENCLAUSE` at 1 gives *"**1** staged file quotes"* and at 2 *"**2** staged files quote"*.
**Every branch this family will print on a future split landing now reads correctly, driven.**

## E4 — THE BINDINGS, RE-MEASURED FROM THE BYTES

| binding | banner states | my measurement | |
|---|---|---|---|
| land message digest | `634af01c5b94d33a` | `sha256` of `build/land-msg-evidence5.txt` → **`634af01c5b94d33a`** | ✓ |
| pins `{path: digest}` SET digest | `84722e2d296d8fc3` | re-derived from the pins' own bytes, sorted by path, newline-terminated join | ✓ |
| `main` | `1ee4b42` | `git rev-parse --short main`, and the pins' 40-hex line agrees | ✓ |

## E5 — EVERYTHING ELSE, RE-DRIVEN

**Universals, wrap-safe, all four landing places** (literals joined, whitespace flattened):

| | banner | message | `PY2` entry | fill docstring |
|---|---|---|---|---|
| `nothing landed is edited` | **0** | **0** | **0** | **0** |
| `nothing edited` | **0** | **0** | **0** | **0** |
| `no landed line is edited` total | 2 | 2 | 2 | 0 |
| **unqualified** `(?! by any of)` | **0** | **0** | **0** | **0** |

Every previously-refused phrase, wrap-safe and case-sensitive, in both renders, both drafts, the
entry, the docstring and the joined `PY2`: `is that merge` **0**, `And Of` **0**, `1 packages`
**0**, `One of them concluded` **0**, `nothing needed dotting` **0**,
`refuses a token new to any staged file` **0**. The only survivors anywhere are two in the fill
**source** — the comment quoting the `is that merge` defect, and the `1 packages` inside a
marker's own `how` — neither of which reaches a render. The head clause still reads exactly
**"AND NO LANDED LINE IS EDITED BY ANY OF THEM."**, and the entry still reads
**"Each of them concluded"** (1 occurrence).

| check | result |
|---|---|
| land message lines over 80 columns | **0** (116 lines) |
| landed banner after the window's 76-col blockquote wrap | **124 lines, max 78 columns, 0 over 80** |
| placeholders surviving | **none**, in all three |
| `⟢`-dates in the banner | **exactly 1**, `2026-09-11` = today |
| trailers, last two lines, in order, byte for byte | ✓ |
| integer sets, banner vs message | **identical** — `{0,1,2,3,4,5,6,10,16,17,38,63,65,591,800,111790}`, none either-only |
| retired claim strings | **0** in banner, message, entry and package |
| log entry | **586 words** against `FLOOR = 580` — unchanged, as the window did not move |

**Markers, my own walk**: `ADDS` 2 (both absent from `main`), `TOTALPATHS` 5 (**dirty 5** in my dry
landing), `PKGBYTES` 111,790, `BYTEFORBYTE` **2 of 2** by `cmp` against `build/manifest2/doors/`
with **no note, no dot and no redaction** inserted, `DOORSBEFORE` 63 / `DOORSAFTER` 65,
`PROVDOOR`/`PROVCOORD`/`PROVUNSET` **38/10/17 = 65**, 0 undeclared, `SPLITCOUNT`/`SPLITBYTES`
**0/0** (all 13 earlier-package doors on `main` **and** all 13 declared, so `SPLITCLAUSE`'s
trailing *each* quantifies over 13 and not over nothing), `PENDING` **0**, `PKGSWITHDOORS`
"1 package", `ORDINAL` first, `SHARE` 100.0 %, `PHONEHITS` **0**, `PINNEDTRAILER` **2**,
`STALEHITS` **0**, `NWALLS`/`NSUBSTR`/`NWALLTOTAL` **4/2/6**, `WALLQUOTES`/`WALLFILES` **6/2**,
`os.environ` **0** (correct branch), `WALLLINE` **591** (sole such line), `VERDICTS` read from each
copy's own last line — `BANNER SAFE`, `RECORDS SAFE`.

**Generator placement**, extracted `PYDOORS` on a clone with both files present:
`65 files, 38 door / 10 coordinator / 17 unestablished`; records doors 19 → **20**, banner doors
21 → **22**. **1 records door and 1 banner door**, exactly `KINDSPLIT`. (`PYDOORS` loads the
provenance with `exec(open(PROVFILE).read(), ns)` — it writes no bytecode either.)

**The cap: 134,363** on `1ee4b42` — the maker's figure exactly — **16.8 %** of
`MAX_DIFF_BYTES = 800_000`, headroom **665,637**. It moved **+293** from my last round's 134,070
because the banner gained four wrapped lines (`120 0` → `124 0`) as the token clause grew; the two
carried reports are byte-identical in both runs and contribute the same bytes at either base.

**Nothing reads falsely or vacuously at zero.** The three whole-clause markers each render a
rule-shaped sentence rather than a count over nothing; the token clause now states a mechanism I
drove; `SPLITCLAUSE`'s *each* has 13 referents; `PENDINGCLAUSE` says *"none is unplaced"* rather
than counting an empty set; and the one-valued markers (`PKGSWITHDOORS` "1 package", `ORDINAL`
"first", `SHARE` 100.0 %) read correctly at one. **Volatility: none** — `PENDING` excludes
`build/evidence[0-9]+/doors/`, whose membership is now **15** because this report is in it, and
every other walk is over `pkg` directories, `main`, or the staged bytes.

## ACCOUNTING — DELTA ROUND 2

**One fresh clone** of the founder's checkout, in scratch; the checkout **cloned from and never
written to** — branch `main`, `main` `1ee4b42`, **dirty 0, stashes 0** at my open and my close.
**The window was never run.** The fill ran **without `--write`**, rc 0, table `diff`-identical to
the coordinator's `r3`.

**Nothing in `build/` moved under me** — all nine digests in §E0 identical at my open and my close,
package included. **`__pycache__` under `build/`: 59 directories and 528 `.pyc` at both ends, the
single file in `build/__pycache__/` still stamped 08:04:01** — I added none this round, having
replaced `importlib` with `exec(open(...).read())` as my round-one correction said I would. That
one file remains mine, from round one, and remains flagged for the coordinator rather than deleted,
because the scripts door reports that exact set in parallel.

**No wall opened** — no `sheets/`, no `exchange/founder-lane/`, no `exchange/sealed-lane/`, nothing
named `DOSSIER`, no `crucible/ANSWERS*`, no `.env`, nothing under `~/Work/Libration Docs`. **No
key, token or person-datum printed. No model called, nothing posted to GitHub.** Worker **971**.
**Scratch removed.**

**This section screened before signing**, driven with `main`'s own `packages/spine/pii.py`:
`PHONE` minus `ALLOWED_PHONE` — **0**; `FICTIONAL_LOCAL_PHONE` — **0**; both retired claim strings
— **0**. `EMAIL` returns only `noreply@anthropic.com`, the address `_COMMIT_TRAILER` pins under
`evidence/`. sha256 digests are written **whole**, per my round-one convention note; this report
quotes no ten-digit id.

## THE VERDICT — DELTA ROUND 2

**The ground I refused on is gone, and it was cured by measurement rather than by wording.** The
token clause now says what `PYTOK` does — counted and reported under `evidence/doors/`, refused
only outside it, on a path the fill rejects first — and I drove all four of its legs myself, on a
different file from the maker's, and every one returns what the sentence claims. It ends by saying
plainly that the zero is a count and not a guarantee, which is the sentence I was asking for. Both
my advisories are closed: the dot claim is now identical in banner and message, and the markdown
strip was placed at substitution against a convention the maker measured on `main` and I
re-measured. The scripts door's last open nit is cured in the bytes I hold, at every arity I could
render, including the *between them* facet.

**And nothing was traded for it.** Every binding re-measures — the message digest
`634af01c5b94d33a`, the pins' set digest `84722e2d296d8fc3`, `main` at `1ee4b42`. Every marker
re-derives to my own walk. The universals are clean wrap-safe in all four places, with every
previously-refused phrase at zero everywhere it could land. The entry clears its floor by six
words, the generator places both reports as 1 banner and 1 records, the landed banner wraps to 78
columns with nothing over 80, the integer sets match, there is one ⟢-date and it is today, and the
cap has 665,637 bytes of headroom. No clause reads falsely or vacuously at zero.

**I have nothing left to refuse.**

BANNER SAFE
