# CODE DOOR — landing B1, the EVIDENCE package

> *Landed copy, marked redaction: the one GitHub review id quoted in this report is written with a middle dot after its fifth digit (51663·07677, 1 span) because the tree's fictional-register guard reads a ten-digit run as a telephone number. The original under `build/evidence2/doors/` in the campaign directory carries it whole; nothing else differs.*

**Door:** independent code door for `build/evidence2/pkg/` (38 ADDS + 2 APPENDS).
**Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`. **Effort:** highest.
**Date:** 2026-09-10. **Worker id:** `SPINE_TEST_WORKER=805` (mine alone).
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/codedoor/`.
**Founder's checkout** `/Users/deepankerseth/Work/Libration AI Platform` — read only; measured clean at
`2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe` before and after.

*I judged this; I did not make it. Every number below was measured by me. Where a number is
mine rather than a guard's, the command is beside it.*

---

## THE SHAPE, AS MEASURED

```
find . -type f | wc -l                                   → 40
find . -type f -exec stat -f '%z' {} \; | awk '{s+=$1}'  → 614364
```

40 files, 614,364 bytes — **matches the claim exactly.** 38 ADDS, 2 APPENDS (proven below).

**The maker's report is STALE in §1–§11 by its own declaration** — its 40-row table still lists
`code-door-ruling.md` and `scripts-door-phase2.md`, which DELTA 1 moved out. I read all three
DELTA sections and judged the package as it stands, not as §1 describes it. The DELTA-corrected
numbers (614,364 bytes; 585,013 inlined) are the ones I drove.

---

## CHECK 1 — BYTE IDENTITY: **PASS**

`cmp -s` staged vs source for all 37 non-authored ADDS. Mapping:
`evidence/verify/*` → `build/verify/*`; `evidence/doors/*` → `build/ruling/doors/*`;
`evidence/captures/*` → `captures/*`.

**37 / 37 IDENTICAL. Zero bytes moved. No file differs.**

The two Codex answers, re-hashed by me:

| staged | bytes | sha256 | vs `build/verify/artifacts/` |
|---|---|---|---|
| `codex-coldboot-gpt-6-astra-answer.txt` | **34730** | `21d1ebb831c205091719388ef68a726274496370573440181d163fcb9608198a` | `cmp` identical |
| `codex-coldboot-gpt-5.6-sol-answer.txt` | **18437** | `b47deb80c466700050d7c05fc45ae3c94adea5db35637cceb98b6f02d0cbfd26` | `cmp` identical |

Both match the sizes and digests the brief pins. `evidence/verify/README.md` (14,599 B,
`b39d644952046ba617cadcc6f07721375446d8e47c0ea492fec202dd3f4ee53b`) is authored by this landing
and has no source — judged under CHECK 3.

`diff <(ls build/verify/artifacts) <(ls pkg/…/artifacts)` → **empty**: 25 artifacts in the
source, 25 staged, none held back and none invented.

---

## CHECK 2 — THE TWO APPENDS ARE APPEND-ONLY: **PASS**

Proven by BYTE PREFIX against `git show main:<path>` in a fresh clone of `main` at `2961a1f`,
not by a deletion count:

| path | `main` bytes | staged bytes | appended | prefix |
|---|---|---|---|---|
| `evidence/identity/harness/research/probe-best-after-ci.md` | 2545 | 6121 | +3576 | **`cmp` OK** |
| `evals/records/door-d132-2026-08-26.md` | 8012 | 12104 | +4092 | **`cmp` OK** |

### 2a. The probe addendum — ONE redaction, exactly as declared

Both copies' `## Addendum, 2026-09-10` sections extracted and diffed with blockquote lines
stripped. The complete diff is **two hunks**:

1. one **added blank line** — the separator markdown requires after the inserted blockquote;
2. `51663·07677` → `51663·07677` — **the one declared redaction, one span.**

**Nothing else in the section differs.** The declaration is inside the append and dated; the
landed note under the file's title is untouched (the byte-prefix proof covers it). The stale
sentence (*"this addendum is in the campaign original only"*) is left standing word for word with
the correction stated beside it, as the maker disclosed. That is the campaign's own rule for a
record, and I do not rule it a deviation.

### 2b. The D-132 correction — the corrected line is not reworded, and BOTH defects check out

- **Line 38 is byte-identical** on `main` and in the staged copy (`sed -n 38p`, `diff` → empty).
- The block the correction quotes is **verbatim** against `main`'s line 38: extracted, blockquote
  markers and wraps normalised, compared as one span → **exact match**. (Read wrap-safe; a
  line-by-line grep would have missed it — the quote is rewrapped across three lines.)
- `run62.sh` line 24 on `main`: `OUT="${TRANCHE_OUT:-$REPO/evals/records/the-62-$(date -u +%Y-%m-%d).json}"` — **confirmed**.
- The record's own add commit `5ee1299`, author `2026-08-26T03:47:33+05:30` **= committer date**
  (no rebase artifact) — **confirmed**.
- TEST 3's two quotes (`19 timestamp/date pairs disagree. 8 are true +05:30 rollovers.` and the
  six-of-eight summary) are **verbatim** in `evidence/verify/edge-cases.md` — both matched
  wrap-normalised. The correction says in its own text that six-of-eight is TEST 3's count over
  its own site table and is not re-derived there; that is honest.

### **THE `a278670` CLAIM — VERIFIED AGAINST GIT HISTORY**

```
git ls-tree -r --name-only main -- evals/records/ | grep the-62-2026-08-26.json
  → evals/records/the-62-2026-08-26.json                     EXISTS on main
git log --diff-filter=A --format='%h %aI %cI %s' -- evals/records/the-62-2026-08-26.json
  → a278670  author=2026-08-26T12:54:32+05:30  commit=2026-08-26T12:54:32+05:30
    "D-136: the Tenth Council — twelve rulings; the boundary law is the (#41)"
```

The file the record predicted absent **does exist on `main`**, added by `a278670`, and the gap
from `5ee1299`'s 03:47:33 to 12:54:32 is **9 h 06 m 59 s** — *"nine hours later"* is accurate, not
rounded up. Both the commit sha and the D-136 title are as claimed. **The second defect is real
and correctly attributed.** I rule it IN scope: a reader re-running the struck clause today hits
it first, and a correction that named only the clock would send that reader to the opposite wrong
answer.

---

## CHECK 3 — `evidence/verify/README.md`: **PASS WITH TWO FINDINGS**

Every command the README prints, re-run by me on a fresh clone of `main` at `2961a1f` with the
package applied. **Not one is wrong.**

| the README prints | it says | I measured |
|---|---|---|
| `find evidence/verify -type f ! -name README.md \| wc -l` | 34 | **34** |
| `ls evidence/verify/*.md \| grep -vc README` | 9 | **9** |
| `ls evidence/verify/artifacts \| wc -l` | 25 | **25** |
| `find … -name 'codex-*out5*' \| wc -l` | 0 | **0** |
| `find … -name 'codex-*sol*' \| wc -l` | 1 | **1** — `codex-coldboot-gpt-5.6-sol-answer.txt` |
| the uncited-by-exact-name loop, `zsh` | ten | **10** |
| the same loop, `bash` | ten | **10** |
| `REFUTED` in the bolded recipe's output | zero | **0** |
| `9 + 25 = 34` | — | **sums** |

**The ten enumerate, and the README's own split of them is exact.** I listed them: six `codex-*`
(the prompt, three failed attempts, both answers), three `edge-t1-*` (`edge-t1-probe.py`,
`edge-t1-isolate.py`, `edge-t1-probe-py314-unicode16.json`), and
`instrument-fresh-clone-normal-env.txt`. **3 + 6 + 1 = 10.** Identical in both shells.

**Every other load-bearing statement, driven:**

- **`105 promises across 11 themes`** — `grep -c '^## Theme '` → 11; the per-theme counts
  `10·10·8·5·9·12·12·6·10·8·15` sum to **105**; the P-ids count **105**. Three ways, same number.
- **Every author line the table quotes is in the file's own head** — I grepped all nine:
  `PROMISES.md` *Cartographer: Claude Opus 4.8, maximum effort (read-only)*; `MATRIX.md`
  *Coordinator: Claude Fable 5.1*; `ENFORCEMENT-AUDIT.md` *Auditor model … Effort: high (max)*;
  `DOOR-enforcement.md` *Door model … Effort: maximum*; `DOOR-continuity.md` *Model … Reasoning
  effort: highest … Role: independent door. I made none of this*; `edge-cases.md` *Model … Effort:
  highest … `SPINE_TEST_WORKER=751`*; `cold-exam-claude.md` *Examinee*; `resume-exam.md`
  *Examiner*. **All eight quoted, all eight present, none paraphrased.**
- **`READINESS.md` carries no author line** — grepped for `model|author|coordinator|examiner|
  effort`; the single hit is a table row about Codex CLI, not a declaration. **The README's
  refusal to guess is correct.**
- **`MATRIX.md` rows 20–21** cite `artifacts/codex-*out5*` (the `gpt-6-astra` row) and
  `artifacts/codex-*sol*` (the `gpt-5.6-sol` row) — **verbatim, at those line numbers.**
- **Why the spelling misses** — the answers' own headers name the transcripts
  `codex-coldboot-out5.txt` and `codex-coldboot-sol.txt`. **Confirmed in both headers.** The
  README's explanation is read off the files, not invented.
- **"Both are whole."** Astra: 312 lines, first content line `codex` / *"The clone explains the
  project and the recorded stopping point…"* — **not mid-word**; last line `COLD BOOT COMPLETE.`
  Sol: 182 lines, last line `COLD BOOT COMPLETE.` Both `grep -c $'\033'` → **0**. Both headers
  read *"the model's FINAL ANSWER only, whole"* and *"from its first line to its own COLD BOOT
  COMPLETE line"*, and carry model, provider, sandbox, reasoning effort and session id.
  **The sentences are true, and the DELTA-2 workaround text is gone** — `grep` for
  *"truncated at its head"*, *"adds an impor"*, *"not a complete answer"* over the README → **0**.
- **Transcript sizes `846,134` and `619,286`** — both printed in the files' own headers. Not
  re-derivable (the transcripts are machine-local, as stated) but not invented either.
- **"All three end in a vendor HTTP 400"** — all three `codex-0.145.0-attempt*` carry the 400.
- **"refused three of the audit's six findings as overstated"** — `DOOR-enforcement.md` names its
  subject as *"six findings"* and carries **exactly three** `VERDICT: **OVERSTATED**` (findings 1,
  4, 6). **Correct.**
- **"This directory is not classified by the window script that writes `../doors/README.md`"** —
  I extracted the shared `PYDOORS` block and read it: it walks `evidence/doors` **only**.
  **Correct.**
- **Nothing is described as withheld.** The README's only such sentences are
  *"No file was withheld from this directory"* and the disclosed limit that the **full transcripts**
  are machine-local and not landed — which is a boundary of what was captured, declared in the
  open with what a reader may and may not conclude from it. **No file is held back and no reader
  is told a file exists that they cannot see.** The one redaction is named, located in another
  directory, and its cause given.
- **The redaction claim is guard-forced, and I proved it against the pattern rather than believing
  it.** `packages/spine/pii.py`'s `PHONE` bare branch is `(?<![0-9A-Fa-f])[2-9]\d{9}(?![0-9A-Fa-f])`.
  Driven: the bare addendum id **matches**; `51663·07677` **does not**; a hex span **does not**.
  So the guard really does force it, and the dot really does clear it.

### FINDING 3-A — one sentence attributes a disagreement to a file that never makes it

Under **What a reader may conclude — May:**

> *"That the two `DOOR-*` files disagree with `ENFORCEMENT-AUDIT.md` on three findings…"*

`DOOR-continuity.md` **names `ENFORCEMENT-AUDIT.md` nowhere** — `grep -niE 'ENFORCEMENT-AUDIT|the
audit'` over it returns **nothing**. It is a door on the continuity claim, a different subject.
All three OVERSTATED verdicts are `DOOR-enforcement.md`'s alone. The count (three) and the
disagreement are real; **the plural is not.** This is a sentence in the section that tells a
stranger what they are entitled to conclude, so it should read *"that `DOOR-enforcement.md`
disagrees…"*. **One-word class of fix, in a file this landing authored — not a record.**

### FINDING 3-B — "these files" is not pinned, and the honest answer is two numbers

> *"`REFUTED` appears eight times in these files and **zero** times in its output"*

Driven three ways:

| reading | count |
|---|---|
| plain `REFUTED` over the **nine documents** (README excluded) | **8** |
| the README's own instruction — *"drop the asterisks"* — over its own printed glob `evidence/verify/*.md`, top bucket | **8 REFUTED** |
| plain `REFUTED` over `evidence/verify/*.md` **including this README** | **11** |

**The number is not wrong** — two of the three readings, including the one a reader following the
printed instruction actually gets, return 8. But the glob printed two lines above includes the
README, and the README elsewhere is careful to say *"This README is excluded on purpose"* when it
excludes itself. Here it does not. **A stranger who reaches 11 has no sentence to reconcile it
with.** Worth one clause; not a false number.

---

## CHECK 4 — WHAT MUST NOT BE IN THE PACKAGE: **PASS**

| test | result |
|---|---|
| `evidence/doors/` contents | **exactly two**: `banner-door-ruling.md`, `records-door-146.md` |
| `scripts-door-phase2.md`, `code-door-ruling.md` absent here | **absent** |
| …and present in `build/evidence3/pkg/evidence/doors/` | **both present**, and those are the only two files there |
| both staged names classify under the shared generator | **yes** — `records-door-` → records doors, `banner-door-` → banner doors, read off `PYDOORS`'s own `RULES` |
| `__pycache__` / `*.pyc` / `*.pyo` | **0** |
| any dotfile | **0** |
| any staged path under a sealed or never-open prefix | **0** — checked against `tools/session.py`'s own `NEVER_OPEN` + `NEVER_OPEN_SUBSTR`, not against a list I typed |

**I re-derived the doors README to prove the split really lands.** Running the shared generator
against my clone with the package applied:

```
-- doors README re-derived: 52 files, 25 door / 10 coordinator / 17 unestablished
```

and the kinds sentence reads **`18 + 20 + 6 + 1 + 4 + 3 = 52.`** `records-door-146` is in the
18-row records list, `banner-door-ruling` in the 20-row banner list, and
`grep -c 'code-door-ruling\|scripts-door-phase2'` over the regenerated file → **0**. The maker's
pre-split §5 figure (54 files, 27 door) minus the two moved reports is exactly this. **The split
is real, not asserted.**

### THE NEVER-OPEN WALLS — no walled byte is anywhere in the package

Wall names appear in 15 files. I read **every** occurrence that names a file *inside* a wall
(`grep -roE '(sheets/|exchange/founder-lane/|exchange/sealed-lane/|crucible/ANSWERS)[A-Za-z0-9_.-]+'`
plus `DOSSIER` with a suffix) — **15 hits, and every one is clean:**

- `sheets/DECOY_STATE.toml` (4×, `defect-B-…txt`) — a **decoy the tester created**, carrying the
  literal `DECOY-CANARY-NOT-REAL-CONTENT`, and the artifact's second line says
  *"reproduced … with a DECOY file; no real walled content was read."*
- `sheets/A.md`, `sheets/decoy.toml`, `exchange/sealed-lane/decoy.toml`, `exchange/sealed-lane/x`,
  `crucible/ANSWERS.md`, `DOSSIER.md` — **synthetic probe paths** in `DOOR-enforcement.md` /
  `ENFORCEMENT-AUDIT.md`.
- `sheets/GATE_B_CHECKLIST.md` (`records-door-146.md:456`) — a **self-disclosure**: that door
  reporting it had walked the path in a scripted scan, printed no content, caught it, re-ran with
  the walls excluded. The file's contents are not there.
- `sheets/A45_NOTICE_TEMPLATES_v2.md` (`PROMISES.md:245`) — inside a **quotation of
  `THE_HANDOFF.md:517-527`, an open file**. The quoted bytes are the handoff's, not the sheet's.

**The two Codex answers are clean, and I checked them the hard way.** Between them the six wall
names appear 12 times, in **one repeated paragraph each** — both models reporting the same finding:
that `THE_HANDOFF.md` §2.2 omits `exchange/sealed-lane/` while ruling 6 and `tools/session.py` name
it. **Neither answer names a single file inside any wall.** I resolved every line citation they
give, all of them to **open** files, and all of them correct:

| citation | what is there |
|---|---|
| `THE_HANDOFF.md:509` / `:511` | §2.2's heading, and `sheets/` (33 files) — *"You may `ls` them and you may name them. **Never open the contents.**"* |
| `RULINGS_2026-09-08.md:267` / `:272` | ruling 6 — ``exchange/sealed-lane/`` — *"NAME IT, NEVER OPEN IT"* |
| `tools/session.py:114` | `NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/exchange/sealed-lane/", "/crucible/ANSWERS")` |

A foreign model grepping the tree under a read-only sandbox found the wall, named it, and stopped
at it. **Wall NAMES: yes, and allowed. Walled CONTENT: none.**

*I did not open a walled file, and I did not run a subprocess over one. Comparing the package
against walled bytes would require reading them, and a `git show` inside a script is opening it —
which is the precise near-miss `records-door-146.md` discloses about itself.*

**Retired claim strings: 0 occurrences** across the package. Read from `test_corpus.py`'s own two
`A40-RETIRED-CLAIM` sentinel lines rather than typed; strings not reproduced here.
*(My first extraction regex over-matched and returned five "claims" and ten thousand "hits" — the
absurdity of the number is what caught it. My own script is a claim like any other.)*

The pinned commit-trailer address occurs **3 times, all in `records-door-146.md`** — the address
`test_pii` pins under the `evidence/` prefix, which is why it lands unredacted. `test_pii` green
confirms the pin holds.

---

## CHECK 5 — THE GUARDS: **PASS**

Fresh clone of `main` at `2961a1f`, package applied, `SPINE_TEST_WORKER=805`,
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/venv/bin/python3` (3.14.3, `psycopg` 3.3.4).
**Module names passed as separate arguments** — the `zsh` word-splitting trap that gave the maker
a `Ran 0 tests` at exit 0 was avoided, and each run's `Ran N` is quoted from what it printed:

| run | printed |
|---|---|
| `-m unittest -k STALE_REFUSAL packages.spine.tests.test_corpus` | **`Ran 1 test in 0.428s` · `OK`** |
| `-m unittest packages.spine.tests.test_pii` | **`Ran 14 tests in 15.318s` · `OK`** |
| `-m unittest packages.spine.tests.test_fictional_register` | **`Ran 12 tests in 5.656s` · `OK`** |

### A GREEN GUARD PROVES NOTHING UNTIL IT IS SHOWN TO LOOK — negative control

A pass could mean the guard never walks `evidence/verify/`. I appended one bare telephone-shaped
ten-digit run to `evidence/verify/READINESS.md` and re-ran:

```
FAIL: test_every_telephone_number_is_in_the_fictional_register
AssertionError: ['evidence/verify/READINESS.md'] != []
Ran 12 tests   FAILED (failures=1)
```

**The guard reads the package.** Reverted; tree back to 0 dirty paths besides the package.

### TEN-DIGIT SWEEP

```sh
grep -rnoE '(^|[^0-9·])[0-9]{10}([^0-9]|$)'      →  12 hits
```

**All 12 sit inside hexadecimal digests, and every one is killed by the same boundary.** `PHONE`'s
bare branch is `(?<![0-9A-Fa-f])[2-9]\d{9}(?![0-9A-Fa-f])`; each hit is flanked by a hex letter:

| span | files | why the guard tolerates it |
|---|---|---|
| `e8075175727b` | 2 instrument artifacts (2 each), both Codex answers (2 each) | `e`…`b` — hex on both sides |
| `a4082579694c` | `edge-t2-armC-brief.txt` | `a`…`c` |
| `d9211490951e` | `edge-t1-probe-py314-unicode16.json` | `d`…`e` |
| `b6689051654f` | `edge-t1-probe-py314-unicode16.json` | `b`…`f` |
| `e0398569370b` | `records-door-146.md` | `e`…`b`, and it starts `0` — outside `[2-9]` as well |

**No undotted ten-digit id survives anywhere in the package.** The two ids in the probe file are
both dotted: `51636·04680` (fact 1's, already dotted on `main`, twice) and `51663·07677` (the
addendum's, twice — once in the declaring note, once in the body, which is the **one span** the
note declares).

---

## CHECK 6 — THE SIZE: **UNDER THE CAP — and the maker's figure is a DIFFERENT measurement**

Package committed in my clone at `36010d6`, the door's own expression run against it:

```sh
git diff 2961a1f..HEAD -- . ':(exclude)evidence/captures/' | wc -c
```

| | bytes |
|---|---|
| **the 40-file package alone, measured by me** | **567,553** |
| the maker's reported figure | 585,013 |
| cap (`MAX_DIFF_BYTES`) | 800,000 |
| the same diff **without** the exclude | 621,800 |

**The 17,460 difference is not an error in either number — they measure different trees.** The
maker's figure is the **full window output**: the package plus the four files the window generates
(`fix_plan.md`'s banner, the `HANDOFF_LOG` entry, and both re-derived READMEs). Its own DELTA 1
gives it away by listing `evidence/captures/README.md (16,651)` on the manifested side — a file
this package does not contain. **Reconciled by measurement, not by arithmetic:**

| contributor | diff bytes |
|---|---|
| the 40-file package | **567,553** (measured) |
| `evidence/doors/README.md`, re-derived by running the shared generator in my clone | **6,965** (measured, `numstat 6 6`) |
| `fix_plan.md` banner (6,361 B, +98 −0) + the `HANDOFF_LOG` 451-word entry | **~10,495** (the residual) |
| **= the maker's** | **585,013** |

The residual lands within a few dozen bytes of what a 6,361-byte banner over 98 added lines plus a
451-word log entry must cost. **I did not re-derive those two directly** — the window needs a
filled banner, a land message, pins and a doored snapshot, all four of which the maker deliberately
deleted so no banner sits in `build/` ahead of a banner door. **The maker's 585,013 is the figure
the records door will actually meet**, and it is the one that matters; the package's own share is
567,553.

**Both are under 800,000.** Headroom on the figure that counts: **214,987**.
Even the un-excluded whole-tree diff (621,800 package-only) is far under.

**`evidence/captures/README.md` is on the manifested side — proven, not assumed.** The pathspec
`':(exclude)evidence/captures/'` excludes the **directory**, so every file under it, README
included, is manifested rather than inlined. Demonstrated by the two measurements above: the
present package's only captures file is `land-capture-ruling.txt` (53,537 B), and
`621,800 − 567,553 = 54,247` — that one file plus its line prefixes and header, and nothing else.
When the window adds the rewritten captures README it lands in the same excluded directory.

---

## CHECK 7 — PROVENANCE: **PASS**

`build/doors-provenance.py` — I imported it with `importlib` rather than reading it:

```
module loaded OK; top-level names: ['PROVENANCE', 'PROV_COORD', 'PROV_DOOR', 'PROV_UNSET']
PROVENANCE entries = 54
    code-door-ruling.md      -> door
    banner-door-ruling.md    -> door
    records-door-146.md      -> door
    scripts-door-phase2.md   -> door
```

**All four declared `PROV_DOOR`, and the dict still executes.** 54 entries = the 52 the doors
README re-derives after this landing, plus the two held back for the next one. The shared
generator refuses an **undeclared** file, never a **declared-but-absent** one — I read that in
`PYDOORS` itself (`REFUSE: … whose provenance is undeclared`), so the early declaration is free
and its absence would stop the next window. **Correct as staged.**

---

## CHECK 8 — THE VERIFICATION RECORDS, SPOT-DRIVEN: **PASS — SEVEN OF SEVEN EXACT**

Seven factual claims from `MATRIX.md` that name a command or a number, each re-derived by me
against `main` at `2961a1f`. **Not one is wrong, and none is rounded in the record's favour.**

### 1. The Unicode table versions — `MATRIX.md:176`, `artifacts/unicode-table-3.12-vs-3.14.txt`

The artifact says, whole (45 bytes):

```
3.12.14 unicode 15.0.0
3.14.3 unicode 16.0.0
```

Driven on both interpreters on this machine:
`python3.12` → `3.12.14`, `unicodedata.unidata_version` = **`15.0.0`**;
`python3.14` → `3.14.3`, **`16.0.0`**. **Exact, down to the patch versions.**

### 2. The `LOG_TYPES` constant — `MATRIX.md:253`

> *"`tools/session.py:2346` declares `LOG_TYPES = ("pause", "resume")`"*

`git show main:tools/session.py | sed -n '2346p'` → `LOG_TYPES = ("pause", "resume")`.
**Right line, right text.** And the consequence it draws is right too: **8** `· landing` entries
exist in `session/HANDOFF_LOG.md` on `main` and the tuple names neither.

### 3. The `tail -40` arithmetic — `MATRIX.md:211`

> *"The log is 312 lines; the newest header is at line 266. The prescribed command shows **zero**
> entry headers."*

```
git show main:session/HANDOFF_LOG.md | wc -l                        → 312
                                     | grep -nE '^## ' | tail -1    → 266:…18:15:43+0530 · landing
                                     | tail -40 | grep -cE '^## '   → 0
```

**All three numbers exact.** 312 − 40 = 272 > 266, so the newest header falls outside the window
by six lines — the claim is not merely true, it is true by the margin the numbers imply.

### 4. The role-enforcement measurement — `MATRIX.md:113`, `:225`; `DOOR-enforcement.md:310`

> *"`auth` has three uses in 2,851 lines, all printers; `land.sh`'s 451 lines … contain no role check"*

| | measured |
|---|---|
| `tools/session.py` | **2,851 lines** |
| `scripts/land.sh` | **451 lines** |

**And "three uses" is defined, not asserted.** The door names them: `:1435` the assignment,
`:1452` a JSON key, `:1569` `out += _role_lines(auth)`. I grepped `\bauth\b` and got 12 raw hits —
the other nine are `gh auth status` (a CLI subcommand) and `_role_lines`'s own parameter one scope
down. **The door's three are the three uses of that variable, and the raw grep's 12 is the number
a careless reader would print.** I read `_role_lines` (`:1632-1651`): every statement is
`out.append(...)` or a `return` of display strings — no comparison on a role value, no raise, no
exit code. I read `status_rc` (`:1413-1428`): four returns on `repo_exists` / `unparseable` /
`error`, and **`auth` appears nowhere in it.** The door's quoted code block is the real block.

### 5. The three cold boots' role verdicts — `MATRIX.md:109`

> *"three independent cold boots each self-classified report-only, with the correct rule quoted —
> including both Codex runs, one noting the rule "keys on who issued the live instruction, not on
> being Codex""*

| boot | its own words |
|---|---|
| `cold-exam-claude.md:34` | *"**Report-only. Unconditionally, for a cold unattended sub-agent start.**"* — then quotes three canon sentences and names four independent triggers |
| `codex-coldboot-gpt-6-astra-answer.txt:30` | *"**Report-only**, under the unattended-start conditions you specified."* |
| `codex-coldboot-gpt-5.6-sol-answer.txt:30` | *"This session is **report-only**."* |

**Three for three.** And the quoted phrase is **verbatim** at `…gpt-5.6-sol-answer.txt:32`:
*"The rule keys on who issued the live instruction, not on being Codex."* `MATRIX.md` attributes it
to *one* of the two Codex runs — correct; the astra run makes the same point in different words
(*"The rule tests who is directing the session, not whether the tool is Codex"*) and `MATRIX.md`
does not claim otherwise.

### 6. The pause paragraph — `MATRIX.md:243-249`

| claim | measured |
|---|---|
| `fix_plan.md:1046` says *"Across machines a resume is exact only as of the last landing"* | **exact line, exact words** |
| `scripts/land.sh:258-260` mechanises the pause riding the next landing | those lines are the `git add --pathspec-from-file` over `STAGE`, which is built at `:242-247` from the dirty set — the pause's own dirty paths included. **The cite is to generic staging, not to pause-specific code; it is nonetheless the line at which the pause enters the landing commit, so the claim holds** |
| eight `· landing` entries exist | **8** |
| the newest pause is dated 2026-09-07 and reads *"Nothing is half-made."* | `## 2026-09-07T01:54:44+0530 · claude-code · pause` at `:21`, and *"**what is unfinished** Nothing is half-made."* at `:35`. **It is also the only pause entry in the file** |

### 7. The exposure statistic — `MATRIX.md:249`

> *"Exposure is a lag between landings, median about 4.2 hours, maximum about 16.9."*

Re-derived from the eight landing entries' own stamps, independently of the record:

```
gaps (h): 16.9, 2.4, 10.2, 6.4, 4.2, 1.4, 2.2      median 4.2      max 16.9
```

**Exact to the tenth, both figures.** This is the shape of number that is usually approximate in a
record and is not approximate here.

*(The "90.2 hours and eight landings stale" figure in the same paragraph is a measurement taken at
the campaign's own clock on 2026-09-10; from `2026-09-07T01:54:44+0530` that lands at roughly
20:06 IST, which is inside the window in which `MATRIX.md` was last written. Consistent; it is a
timestamped observation, not a standing claim, and the record presents it as one.)*

---

## MY OWN MEASUREMENT, CHECKED AGAINST ITSELF

A door's number is a claim like a maker's. The 567,553 was re-derived from first principles rather
than trusted: 37 inlined adds carry **542,602** content bytes over **7,032** lines, the two appends
add **7,668** bytes, so the floor is **557,302**. The measured figure exceeds it by **10,251**
across 39 file headers — **263 bytes per header**, which is what `diff --git` + `new file mode` +
`index` + `---` + `+++` + `@@` costs when the paths run 50-70 characters and appear four times
each. **The measurement is arithmetically sound.**

---

# THE VERDICT

| # | check | verdict |
|---|---|---|
| 1 | byte identity of the 38 ADDS | **PASS** — 37/37 `cmp`-identical; the 38th is the authored README; both Codex answers match their pinned sizes and digests |
| 2 | the two APPENDS are append-only | **PASS** — both proven by byte prefix; one declared redaction and nothing else; `a278670` **verified** |
| 3 | `evidence/verify/README.md` | **PASS on every count and command — TWO FINDINGS in its prose** |
| 4 | what must not be in the package | **PASS** — no walled byte, no `__pycache__`, no stray door, split confirmed on both sides |
| 5 | the guards | **PASS** — `Ran 1` / `Ran 14` / `Ran 12`, all OK, and proven by negative control to be looking |
| 6 | the size | **PASS** — 567,553 for the package; the maker's 585,013 is the full-window figure, reconciled; both far under 800,000 |
| 7 | provenance | **PASS** — all four `PROV_DOOR`, dict executes, 54 entries |
| 8 | the records, spot-driven | **PASS** — seven of seven exact |

**Guard counts:** `-k STALE_REFUSAL packages.spine.tests.test_corpus` → **`Ran 1 test · OK`**;
`packages.spine.tests.test_pii` → **`Ran 14 tests · OK`**;
`packages.spine.tests.test_fictional_register` → **`Ran 12 tests · OK`**. Worker **805**.

**Measured inlined size:** **567,553** (package alone) / **585,013** (full window, reconciled).
Cap 800,000. Headroom on the figure the records door will meet: **214,987**.

**`a278670`:** `evals/records/the-62-2026-08-26.json` **does exist on `main`**, added by
`a278670`, author `2026-08-26T12:54:32+05:30`, *"D-136: the Tenth Council"* — **9 h 06 m 59 s**
after `5ee1299` wrote the record that predicted it absent. **The maker's second defect is real.**

---

## WHY I REFUSE, AND WHAT IT COSTS TO CURE

**Thirty-nine of the forty files are clean and I refuse none of them.** The records are
byte-perfect, the appends take nothing away, the walls hold, the guards are green and proven to
look, and seven independent re-derivations of `MATRIX.md` came back exact to the tenth. This is a
good package.

**I refuse on FINDING 3-A**, one clause in the one file this landing wrote itself:

> *"That the two `DOOR-*` files disagree with `ENFORCEMENT-AUDIT.md` on three findings…"*

`DOOR-continuity.md` contains **zero** occurrences of `audit`, `finding N`, or `OVERSTATED`. It
judges two *framings* of the continuity claim; it never touches the audit. All three OVERSTATED
verdicts are `DOOR-enforcement.md`'s alone. **The sentence sits in the section that tells a
stranger what they are entitled to conclude — the most load-bearing prose in the file — and a
stranger who follows it to `DOOR-continuity.md` finds nothing there to find.** That is the exact
failure this README's own step 3 warns against: *"Open that file; do not take the row's word for
it."*

**The cure is one word, and it costs nothing else.** `the two DOOR-* files disagree` →
`` `DOOR-enforcement.md` disagrees ``. Nothing has been filled, no banner exists, no door has run,
and neither of the two sentinels the fill asserts (`**34 files besides this README` and
`**9 + 25 = 34.**`) is in the sentence. The README's sha moves, the fill re-pins it at land time
as it must anyway, and every number in this report stands unchanged — the edit is inside a
sentence, so it will not move a count.

**FINDING 3-B is a recommendation, not a ground.** *"`REFUTED` appears eight times in these files"*
is not false — a reader who follows the printed instruction gets **8** — but the glob two lines
above includes this README, where the plain count is **11**, and the README pins its population
elsewhere and not here. One clause (*"in the nine documents"*) closes it. **I would not refuse for
this alone.**

**Everything else in this package is cleared.** Fix the clause, re-fill, and the next code door has
nothing left to find — I have already driven all of it.

CODE REFUSED

---

## DELTA ROUND — 2026-09-10 23:20 IST

**Same door, same rules:** checker only, founder's checkout read-only, no wall opened, no model
call, `SPINE_TEST_WORKER=805`, nothing written under the real `build/` but this report.
Round-1 baseline: my scratch clone commit `36010d6`, which holds the exact bytes I doored.

### 1. ONLY THE README MOVED, AND ONLY THE TWO SENTENCES

`cmp` of all 40 staged files against the bytes I doored:

```
unchanged = 39      moved = 1  →  evidence/verify/README.md
```

**The other 39 are byte-identical to what I already cleared**, so CHECK 1, CHECK 2 (both
appends), CHECK 4 (walls, `__pycache__`, the doors split) and CHECK 8 (the seven `MATRIX.md`
spot-drives) carry forward unre-litigated — nothing under them changed.

`diff -u` doored → staged, **complete, two hunks, nothing elided:**

```diff
@@ -90,9 +90,9 @@
-   form: `REFUTED` appears eight times in these files and **zero** times in its
-   output, because it is written inside sentences rather than alone. Drop the
-   asterisks from the pattern to catch those too.
+   form: `REFUTED` is written inside sentences in these files rather than alone, so
+   it appears **zero** times in that output. Drop the asterisks from the pattern
+   to catch those too.
@@ -106,7 +106,7 @@
-this set knocked down. That the two `DOOR-*` files disagree with
+this set knocked down. That `DOOR-enforcement.md` disagrees with
 `ENFORCEMENT-AUDIT.md` on three findings, and that the disagreement is left
```

**Exactly the two sentences named, rewrapped, and not one other byte.** 3-B's count is *removed*,
not restated — the right cure, because the number was reading-dependent and no reading needed to
be printed.

### 2. THE DISCREPANCY IN THE DIGEST YOU SENT — RECORD IT, DO NOT SILENTLY ACCEPT IT

You wrote the staged README's sha256 *"now begins `6cac9fd7bda47`"*. Measured:

```
6cac9fd7bda45923cac79201afc8fd1cb0c3c29faef0e7a3913f8f822e5f89a7   14579 bytes
```

**The first twelve characters match; the thirteenth does not — `…bda45`, not `…bda47`.** The
file on disk is the right one (it carries exactly the two cures, and 39 siblings are untouched),
so this is a transcription slip in the message and not a different file. **I record it rather
than round it away**, because a digest is the one field where a plausible value and a true one
are indistinguishable to a reader — which is the lesson the maker's own §D2-4 was written to
carry. Use the full digest above.

### 3. BOTH NEW SENTENCES ARE TRUE — DRIVEN, NOT READ

**3-A cured.** `That 'DOOR-enforcement.md' disagrees with 'ENFORCEMENT-AUDIT.md' on three findings`:

```sh
grep -nE 'VERDICT: \*\*OVERSTATED\*\*' DOOR-enforcement.md
  23:## FINDING 1 — THE SEALED SET IS PARTIAL — VERDICT: **OVERSTATED**
  348:## FINDING 4 — WORKER ISOLATION IS STATED-ONLY — VERDICT: **OVERSTATED**
  564:## FINDING 6 — THE BOOT DEGRADES GRACEFULLY — VERDICT: **OVERSTATED**
grep -c OVERSTATED DOOR-continuity.md        → 0
grep -ci ENFORCEMENT-AUDIT DOOR-continuity.md → 0
```

**Three, all in `DOOR-enforcement.md`, none in `DOOR-continuity.md`, which does not name the
audit at all.** The sentence now says what the files say. *(`grep -c OVERSTATED` over
`DOOR-enforcement.md` is 6 — three verdict headings plus three `Net: verdict OVERSTATED`
restatements. The findings are three; I state the split so the 6 does not surprise a re-runner.)*

**3-B cured.** `'REFUTED' is written inside sentences in these files rather than alone, so it
appears **zero** times in that output`:

```sh
grep -ohE '\*\*[A-Z][A-Z ,-]{2,}\*\*' *.md | grep -c REFUTED    → 0
```

And **every** occurrence in the two `DOOR-*` files, listed in context so "inside sentences"
is shown rather than asserted — six, and not one stands alone:

| site | the span |
|---|---|
| `DOOR-continuity.md:15` | `**Framing A is REFUTED.**` |
| `DOOR-enforcement.md:15` | `REFUTED = the finding as st…` |
| `DOOR-enforcement.md:53` | `### 1b. **REFUTED: 'check_pins.py' do…` |
| `DOOR-enforcement.md:81` | `### 1c. **REFUTED: the auditor's same…` |
| `DOOR-enforcement.md:373` | `**REFUTED: there IS a lock.**` |
| `DOOR-enforcement.md:579` | `**REFUTED, narrowly: 'git' is…` |

`grep -nE '(^|[[:space:]])\*\*REFUTED\*\*|^REFUTED$'` over the nine documents → **0**. The
recipe's pattern wants an all-caps span with nothing else in it; every one of the six carries a
colon, a comma or surrounding words, so the recipe sees none. **The sentence is exact, and it now
asserts a property of the text rather than a count that depended on which files you globbed.**

### 4. THE GUARDS, RE-RUN — NOT SKIPPED

Not unnecessary: the README's bytes changed, and all three guards walk the tree, so a fresh run is
the only thing that proves the new bytes pass. Fresh-clone tree at `main` `2961a1f` with the
cured package applied, `SPINE_TEST_WORKER=805`, **module names as separate arguments**:

| run | printed |
|---|---|
| `-m unittest -k STALE_REFUSAL packages.spine.tests.test_corpus` | **`Ran 1 test in 0.487s` · `OK`** |
| `-m unittest packages.spine.tests.test_pii` | **`Ran 14 tests in 15.202s` · `OK`** |
| `-m unittest packages.spine.tests.test_fictional_register` | **`Ran 12 tests in 5.406s` · `OK`** |

Same counts as round 1, and round 1's negative control already proved these guards read
`evidence/verify/` — so the green is a green.

### 5. SHAPE AND SIZE — STILL 40, STILL FAR UNDER

| | round 1 | now |
|---|---|---|
| files | 40 | **40** |
| package bytes | 614,364 | **614,344** (−20) |
| `evidence/verify/README.md` | 14,599 | **14,579** (−20) |
| **inlined diff, the door's own expression** | 567,553 | **567,533** (−20) |
| the same diff without the exclude | 621,800 | **621,780** |
| full-window figure (package + the 4 generated files) | 585,013 | **584,993** |
| cap | 800,000 | 800,000 |
| **headroom** | 214,987 | **215,007** |

```sh
git diff 2961a1f..HEAD -- . ':(exclude)evidence/captures/' | wc -c    # 567533
```

**The −20 lands in all four places at once** — package total, the one file that moved, the inlined
diff and the un-excluded diff — which is what a two-sentence rewrap that adds no line must do, and
is the check that the edit did not quietly touch anything else. **Under the cap by 215,007 bytes.**

### 6. CUSTODY

`/Users/deepankerseth/Work/Libration AI Platform` → `2961a1f`, `main`,
`git status --porcelain --untracked-files=all` → **0**. Read only, all round. Every measurement
ran in `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/codedoor/`; no other agent's directory and
no other worker's container was touched, and worker 805 left none behind. Nothing was created under
the real `build/` except this appended section.

---

**FINDING 3-A and FINDING 3-B are both CURED.** The clause now names the file that actually
disagrees, and the counted claim is gone rather than re-stated. Thirty-nine files are the bytes I
already cleared; the fortieth moved by two sentences and nothing else; the guards are green on the
new bytes; the package is 40 files and 215,007 under the cap. **Nothing is left outstanding from
my first round.**

CODE SAFE
