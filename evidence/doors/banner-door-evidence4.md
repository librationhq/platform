# BANNER DOOR — landing B3, the THIRD EVIDENCE landing

**Door:** independent banner door for `build/banner-evidence4.txt`,
`build/land-msg-evidence4.txt`, `build/evidence4-package-pins.txt` and the log entry the
window's `PY2` block generates. **Model:** Claude Fable 5.1 — `claude-opus-5[1m]`.
**Effort:** maximum. **Date:** 2026-09-11. **Worker id:** `SPINE_TEST_WORKER=961` (mine
alone).
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB3/` — two `git clone`s of
the founder's checkout (one at `6d87a05`, one at `3e16142`), the sed-extracted `pydoors.py`
and `py2.py`, and the rendered log entry; **removed at the close**.
**Founder's checkout** `/Users/deepankerseth/Work/Libration AI Platform` — read only,
cloned from, never written to, never executed in. `main` `6d87a05`, dirty 0, stashes 0 at
my start and at my close. **No `free-tree-window-*.sh` was run at any point.** The fill was
run only WITHOUT `--write`. No model called, nothing posted, no wall opened.

*I judged the banner, the land message and the log entry. I did not make them and I did not
re-judge the package's bytes, which are the code door's and the records door's subject —
though I `cmp`-ed all five myself, because the banner claims they are identical.*

---

## THE OBJECTS, AS I READ THEM

| object | sha256[:16] | bytes | vs the brief |
|---|---|---|---|
| `build/banner-evidence4.txt` | `cf84debc69a06373` | 7,638 | **exact** |
| `build/land-msg-evidence4.txt` | `b8e46e0675b45eff` | 7,015 | **exact** |
| `build/evidence4-package-pins.txt` | `3855dd46c6b368d3` | 550 | **exact** |
| `build/banner-evidence4-draft.md` | `bc6c5771473d5c40` | 7,610 | **exact** |
| `build/land-msg-evidence4-draft.txt` | `6c98cf31c210dda9` | 6,801 | **exact** |
| `build/fill-banner-evidence4.py` | `b13b9f78fa133a85` | 35,827 | **exact** |
| `build/free-tree-window-evidence4.sh` | `8b64524a76a982b7` | 51,872 | **exact** |
| `build/doors-provenance.py` | `daae31763eef0e41` | 6,415 | 65 entries — **exact** |
| `build/evidence4/MAKER-REPORT.md` | `985db890e19ba4a3` | 74,546 | base + DELTA 13 |

Nothing moved under me: every digest above was re-measured at my close and is unchanged.

**The fill reproduces the marker table exactly.** `LIBRATION_REPO=<my clone>` with **no
`--write`**: `rc 0`, 41 marker lines, and `diff` against the maker's run
(`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/fill-evidence4-r1.out`, first 41 lines) is
**EMPTY**. That establishes the renders came from these markers. It establishes nothing
about whether the markers are true — the fill is the maker's own script, so every number
below is re-derived by a command of mine.

---

## 1 — EVERY NUMBER, DRIVEN

### 1a. The package and the paths

| claim | quoted | my measurement |
|---|---|---|
| `ADDS` | *"**5** files are added under `evidence/doors/`"* | **5** — `find` over `build/evidence4/pkg`; each of the five absent from `git ls-tree -r --name-only main` |
| `TOTALPATHS` | *"**8 paths in all**, counting this banner, `session/HANDOFF_LOG.md`, and the doors README"* | **8** — 5 + 3, and my landed clone's `git diff --cached --numstat` lists exactly those 8 |
| `PKGBYTES` | *"679877 bytes of records"* | **679,877** — 67,883 + 160,135 + 85,117 + 56,817 + 309,925, summed by `find`/`wc -c` |

*"Of the 5 staged paths there is no append and no edit: every one is an addition"* —
**TRUE.** All five are `A` in my landed clone's numstat (898 / 2,989 / 1,499 / 669 / 4,684,
all with 0 deletions), and none exists anywhere on `main`, not only under
`evidence/doors/`.

### 1b. The directory counts

| claim | my measurement |
|---|---|
| *"`evidence/doors/` holds 58 reports before this landing"* | **58** — `ls evidence/doors/*.md \| grep -vc README` on `main` at `6d87a05` (59 files, one of them the README) |
| *"and 63 after"* | **63** — and the shared generator printed it: `-- doors README re-derived: 63 files` |
| *"**36** written by the door itself, **10** the coordinator's record …, **17** whose typing this landing does not claim to know"* | **36 / 10 / 17**, summing to **63** — my own `importlib` execution of `doors-provenance.py` over the 63 basenames, and the generator's own line: `36 door / 10 coordinator / 17 unestablished` |
| *"Every report carried here is declared `PROV_DOOR`"* | **TRUE** — all five basenames map to `door` |
| *"The generator refuses any file in that directory whose provenance is undeclared"* | **TRUE** — files-after with no provenance row: **0**; and `PYDOORS` line 31 is the refusal |
| *"each stays declared in the shared provenance meanwhile"* (of the two held back) | **TRUE** — the dict's 65 rows are the 63 plus exactly `banner-door-manifest2.md` and `records-door-148.md` |

### 1c. Byte identity, and that no edit or note was inserted

`cmp` staged vs the door's own file, driven per file:

| staged | source | `cmp` | line-3 disclosure note |
|---|---|---|---|
| `banner-door-cure.md` | `build/cure/doors/` | **IDENTICAL** | none |
| `code-door-cure.md` | `build/cure/doors/` | **IDENTICAL** | none |
| `code-door-model.md` | `build/model/doors/` | **IDENTICAL** | none |
| `records-door-147.md` | `build/cure/doors/` | **IDENTICAL** | none |
| `scripts-door-cure.md` | `build/cure/doors/` | **IDENTICAL** | none |

**`BYTEFORBYTE` 5 of 5.** `grep -c 'Landed copy, marked redaction'` over the package: **0
in every file.** Byte-identity already forecloses an inserted note or edit; the grep is the
independent confirmation the banner's *"5 of the 5 carried reports are byte-identical … ids
dotted in copy: 0 — none"* needs.

**`DOTTEDIDS` 0, and the dots that ARE there are the doors' own bytes.** Middle-dot spans
between digits, counted per file in the copy **and** in the source:

| file | copy | source |
|---|---|---|
| `code-door-cure.md` | **1** | **1** |
| `records-door-147.md` | **27** | **27** |
| the other three | 0 | 0 |

**28 spans, in two files, identical on both sides.** None is this landing's edit — which is
what byte-identity implies and what this confirms from the other direction. *(My first pass
read 25 for `records-door-147.md`; my regex required five digits after the dot and the file
carries forms like `32719·6124`. The code door's 27 is right and mine was wrong. Corrected
by measurement, and recorded because a door's count is a claim like a maker's.)*

**No redaction, and none is needed.** The convention a landed copy owes is on `main` at
`evidence/doors/records-door-143.md` line 3 — *"`> *Landed copy, marked redaction: the two
GitHub review ids in this report are written with a middle dot after their fifth digit …*`"*
— and six files on `main` carry it. **None of these five does, and none owes one:**
`main`'s own `PHONE` minus `ALLOWED_PHONE`, imported from `packages/spine/pii.py` and run
over each file's bytes, gives **0 in every file**. The banner's *"The person-data guard of
the repository itself was driven over every one of these reports and reds none of them, so
no ten-digit run needed a middle dot and no other redaction was made"* is **TRUE, driven**.

### 1d. The held back, the backlog, the share, the ordinal, the pending

My own walk over every `build/evidence*/pkg`, minus anything on `main` at `6d87a05` —
derived independently of the fill's code:

| package | paths | door reports | **unlanded** | bytes |
|---|---|---|---|---|
| `evidence2/pkg` | 40 | 2 | **0** | — |
| `evidence3/pkg` | 6 | 6 | **0** | — |
| **`evidence4/pkg`** | 5 | 5 | **5** | **679,877** |
| `evidence5/pkg` | 2 | 2 | **2** | **111,790** |

| claim | quoted | mine |
|---|---|---|
| `SPLITCOUNT` / `SPLITNAMES` | *"**2 door reports are staged under 1 other evidence landings' packages and absent from `main`** — `banner-door-manifest2`, `records-door-148`"* | **2**, those two |
| `SPLITBYTES` | *"111790 bytes between them"* | **111,790** = 58,834 + 52,956 |
| `SPLITLANDINGS` | *"1 other evidence landings' packages"* | **1** — `evidence5` alone |
| `BACKLOGCOUNT` / `BACKLOGBYTES` | *"7 reports, 791667 bytes, staged across 2 packages and not yet landed"* | **7** = 5 + 2; **791,667** = 679,877 + 111,790 |
| `PKGSWITHDOORS` | *"across 2 packages"* | **2** — `evidence4`, `evidence5` |
| `SHARE` | *"carries 85.9 % of those bytes"* | **85.9 %** — 679,877 / 791,667 = 85.8792 % |
| `ORDINAL` | *"This is the first of them"* | **first** — holders sorted by directory name are `evidence4`, `evidence5`; this is position 1. **Derived, not typed**: both drafts carry `__ORDINAL__` |

**`PENDING` 0, re-derived by my own walk over every `build/*/doors/`**, applying the rule
the banner states and nothing else:

| directory | `.md` (less README) | unstaged **and** unlanded | counted? |
|---|---|---|---|
| `ceremony`, `cure`, `identity`, `manifest`, `manifest2`, `model`, `proof`, `ruling`, `vault` | 2, 4, 5, 3, 4, 4, 3, 3, 2 | **0** each | yes |
| **`build/evidence/doors`** — the 2026-09-05 migration's | 14 | **0** | **yes** — no digit, so the rule does not exclude it |
| `evidence2/doors` | 4 | 2 | **no** — `evidence[0-9]+` |
| `evidence3/doors` | 4 | 4 | no |
| `evidence4/doors` | 2 | 2 | no |
| `evidence5/doors` | 2 | 2 | no |

**`PENDING` = 0 under the stated rule; 10 without it, and all ten are this family's own
in-flight doors.** The exclusion is `re.fullmatch(r"evidence[0-9]+", …)` at the fill's line
464 — it **requires a digit**, so `build/evidence/doors/` is counted, which is exactly what
the banner's rule says and what the scripts door's F-9 cure installed. The banner's *"Of
every OTHER door report the campaign has written, **0** are on no landing's package — none
— counted over `build/*/doors/` against every evidence package rather than against this
landing's neighbours"* is **TRUE under the rule it states**, and the rule it states is the
rule the code enforces. I checked that correspondence rather than assuming it.

### 1e. The walls

| claim | mine |
|---|---|
| `NWALLS` **4** | **4** — `main:tools/session.py:116`, `NEVER_OPEN` |
| `NSUBSTR` **2** | **2** — line 117, `NEVER_OPEN_SUBSTR` |
| `NWALLTOTAL` **6** | **6** |
| `WALLLINE` **591** | **591** — the line is `walls = NEVER_OPEN + NEVER_OPEN_SUBSTR`, and it is the **only** line naming both tuples together |
| `WALLQUOTES` **219** over `WALLFILES` **5** | **219 in 5** — my own count of the six spellings as strings, per file: 23 / 115 / 6 / 9 / 66 |
| *"6 of those occurrences — all in `code-door-model`"* | **6, all in `code-door-model`** — and its `os.environ` count is **6**, the whole of its wall count |

**Derived, not typed:** both drafts carry `__NWALLS__`, `__NSUBSTR__`, `__NWALLTOTAL__` and
`__WALLLINE__`; typed `591` in either draft: **0**.

*"the set that file's own line 591 enforces"* — line 591 assembles the set; line 592 applies
it. The banner cites the line the fill located by searching for the concatenation, and that
line is unique. **Accurate as written**; I record the one-line gloss because "enforces" and
"assembles" are a hair apart and the number is checkable either way.

### 1f. The guards

| claim | mine |
|---|---|
| *"0 telephone hits over the package"* | **0** — `PHONE` minus `ALLOWED_PHONE`, imported from `main`'s own `packages/spine/pii.py`, per file |
| `PINNEDTRAILER` *"3 occurrences of the one address the guard already pins under `evidence/`"* | **3** — all in `records-door-147.md`, and they are the **only** three e-mail matches in the whole package. The pin is `_COMMIT_TRAILER = {("evidence/", b"noreply@anthropic.com")}` |
| *"0 occurrences of either retired claim string, read from the guard's own tuple rather than typed here"* | **0** in the package, **0** in the banner, **0** in the land message, **0** in the log entry, **0** in this report. Read from `packages/spine/tests/test_corpus.py:2919–2920` and **not reproduced** |
| `TOKENFILES` **2** — *"`records-door-147`, `scripts-door-cure`"* | **2**, those two — `__[A-Z][A-Z0-9_]*__` over the package |

**One gloss, because a prior door forced it.** The sentence runs *"driven against `main`'s
own `packages/spine/pii.py` patterns … and 3 occurrences of the one address **the guard**
already pins under `evidence/`"*. The `PHONE`/`EMAIL` patterns are in `pii.py`; the
`_COMMIT_TRAILER` pin is **not** — it lives in
`packages/spine/tests/test_fictional_register.py:174`, which `scripts-door-proof.md:970`
recorded. The sentence does not place the pin in `pii.py`; it attributes the patterns to
`pii.py` and the pin to "the guard". **Correct as written**, and the careful separation is
the cure a prior round already made. No finding.

---

## 2 — THE BINDINGS

Re-measured from the bytes, three ways for the first:

| binding | the banner says | mine |
|---|---|---|
| the pins' `{path: digest}` SET digest | *"the pins digest is `812e5f74e5cbe2bc`"* | **`812e5f74e5cbe2bc`** — from the package bytes; **and** from the pins parsed and sorted by path; **and** from the pins **reversed** then parsed and sorted |
| `main`'s short sha | *"Measured on `main` at `6d87a05`"* | **`6d87a05`** — `git rev-parse --short main`, full `6d87a05070de63789001a7a8acd51c1a9d06afa1`, which is the pins' own first line |
| the land message's digest | *"the land message is `b8e46e0675b45eff`"* | **`b8e46e0675b45eff`** — `sha256` of `build/land-msg-evidence4.txt` |

**Note the banner states the SET digest, not the pins FILE's digest** (`3855dd46c6b368d3`).
That is correct and deliberate, and it is what makes the next claim checkable.

**The line-order sentence is accurate, and I drove it both ways.** The fill's own note reads
*"THE LINE ORDER OF THE FILE IS NOT BOUND: the window rebuilds this string from the pins it
PARSED, sorted, so a pins file whose lines are reversed yields the same digest."*

```
over the package bytes          -> 812e5f74e5cbe2bc
pins parsed + sorted            -> 812e5f74e5cbe2bc
pins REVERSED, parsed + sorted  -> 812e5f74e5cbe2bc     <- the claim
pins reversed, NOT sorted       -> 222f645b8e17b1f3     <- so the string IS order-sensitive
```

**The string is order-sensitive and both sides sort, so the file's line order is genuinely
not bound.** The sentence claims exactly that, no more. The set is bound: it is built over
`sorted(pkg)` at the fill's line 78.

*"The window re-derives all three and refuses unless this text carries each one in its own
binding sentence"* — the three binding sentences are present and each carries its value. I
did not run the window and do not certify its refusals; the scripts door drove them through
eight rounds and I read its table.

---

## 3 — WHAT THE CARRIED REPORTS ARE

Every sentence of the banner's third paragraph, against each report's **own first line**:

| the banner says | the report's own header |
|---|---|
| `banner-door-cure` (banner doors) | *"# BANNER DOOR — the cure landing's banner, land message and log entry"* |
| `code-door-cure` (code doors) | *"# INDEPENDENT CODE DOOR — the cure package for five of the seven defects"* |
| `scripts-door-cure` (scripts doors) | *"# INDEPENDENT SCRIPTS DOOR — the cure landing's ceremony tooling"* |
| `records-door-147` (records doors) | *"# Records door — pull request #147, \"the cure\""* |
| `code-door-model` (code doors) | *"# CODE DOOR — \"the door's model rule\" (L4m)"* |

*"They are the four doors of the landing that merged as pull request 147 — its code door,
its scripts door, its banner door, and the records door of the pull request itself"* —
**EXACT on all four.**

*"and **a fifth that had never been staged for any landing**: the model-rule landing's code
door, which carried no row in the shared provenance"* — **EXACT.** `code-door-model.md` is
the model-rule landing's code door; its three siblings (`banner-door-model`,
`code-door-harness`, `records-door-143`) are already on `main` and in no package, so it
alone was orphaned. The clause is in the **past** tense and is right to be: it carries a row
now, which the same paragraph's `PROV_DOOR` claim asserts and I verified.

*"each placed by the shared generator's own prefix rules rather than by hand"* — **TRUE.**
`KINDSPLIT` re-derived by applying `PYDOORS`'s own `RULES` to the five names:
`records-door-147` → records doors, `banner-door-cure` → banner doors, `code-door-cure` and
`code-door-model` → code doors, `scripts-door-cure` → scripts doors. **1 records, 1 banner,
2 code, 1 scripts**, summing to `ADDS`.

*"It re-adjudicates nothing. Every report here is a record of what its door measured on the
day it was written, against the commit it names; carrying it into the repository makes it
retrievable, not correct. Where two of these reports disagree, the disagreement is the
record and is left standing."* — **TRUE, and not vacuous.** The five are byte-identical to
their sources, so nothing was re-decided in the copy; and there is a real disagreement
inside this very package for the sentence to cover — `code-door-cure.md` records the cure
landing's `fix_plan.md` at `+92` where the landed diff is `+94`, and `records-door-147.md`,
carried beside it, gives 94 and names the cause. The banner does not resolve it and does not
claim to.

**The split rule, walked rather than read.** The banner: *"The backlog is split across
evidence landings by what was final when each package was staged and by what fits under that
cap — **not** by a rule that keeps one landing's own door reports together, which this split
does not honour and does not claim to: the ruling landing's reports and the manifest2
landing's each ride two different evidence landings."*

| landing's block | rides |
|---|---|
| ruling | `banner-door-ruling` + `records-door-146` in **`evidence2`**; `code-door-ruling` in **`evidence3`** — **two** |
| manifest2 | `code-door-manifest2` + `scripts-door-manifest2` in **`evidence3`**; `banner-door-manifest2` + `records-door-148` in **`evidence5`** — **two** |

**Both are two. The sentence is typed and true**, and the typed `two` is about which
landings carried them, which no later merge can stale.

*"The cure landing's four are the largest block any one landing's doors make up"* —
**TRUE.** Bytes per landing's `build/<landing>/doors/`: cure **594,760**, identity 464,044,
manifest2 369,623, model 343,978, ruling 325,942, and every other below. *(The 2026-09-05
migration's `build/evidence/doors/` holds 487,625 over 14 files from many landings; it is
not one landing's block, and it is smaller than cure either way.)*

---

## 4 — WHAT IS DISCLAIMED AND HELD BACK

| claim | verdict |
|---|---|
| B4's two, named with a count and bytes | **TRUE** — `banner-door-manifest2`, `records-door-148`, 111,790 B, staged under `evidence5/pkg`, absent from `main`, both declared in the provenance. A frozen staged set, so a number is safe |
| *"The doors of these evidence landings themselves are not in that count and are not counted anywhere"* | **TRUE** — no marker in either render counts them; §6 below is the proof |
| *"**By rule they ride the first landing of the buildout that follows**, each needing a row in the shared provenance first"* | **stated by rule, with NO NUMBER** — as charged |
| *"The door reports of this landing are written after it and ride a later one too"* | **TRUE and no number** — and self-referentially so: this report is one of them |
| *"which is the same rule every report carried here met"* | **TRUE** — all five carried are declared |

---

## 5 — THE UNIVERSALS, WRAP-SAFE, IN EVERY PLACE THE PROSE LIVES

Counted over text with the blockquote prefix stripped, adjacent Python literals joined
(`ast`), escapes flattened and all whitespace collapsed — because a line-by-line grep misses
any span that wrapped, and one of these clauses is split across two `PY2` literals.
Discriminator: `no landed line (?:is )?edited(?! by any of)`, case-insensitive.

| place | occurrences | **unqualified** | `nothing landed is edited` | `nothing edited` |
|---|---|---|---|---|
| banner draft | 2 | **0** | **0** | **0** |
| message draft | 2 | **0** | **0** | **0** |
| **banner render** | 2 | **0** | **0** | **0** |
| **message render** | 2 | **0** | **0** | **0** |
| **`PY2` entry, rendered** | 2 | **0** | **0** | **0** |
| `PY2` template, literals joined | 2 | **0** | **0** | **0** |
| whole window incl. the sentinel | 2 | **0** | **0** | **0** |
| **the fill** | 0 | **0** | **0** | **0** |

**Every occurrence, printed in full rather than counted:**

- banner, head clause: *"**⟢ 2026-09-11 · THE CURE LANDING'S DOOR REPORTS AND A FIFTH NOBODY
  HAD PLACED ENTER THE RECORD, AND NO LANDED LINE IS EDITED BY ANY OF THEM.**"*
- banner, body: *"5 files are added under `evidence/doors/` and **no landed line is edited
  by any of them** — **8 paths in all** …"*
- message, opener: *"5 files added under evidence/doors/ and **no landed line edited by any
  of them**, plus the banner in fix_plan.md …"*
- message, second paragraph: *"**NO LANDED LINE IS EDITED** by any of them. Of the 5 staged
  paths there is no append and no edit …"*
- entry, `what was done`: *"**No landed line is edited by any of this**: every path in the
  package is an addition …"*
- entry, `what this entry corrects`: *"Nothing landed before this is reverted, **no landed
  line is edited by any of them**, and no byte of any carried report was changed."*

**The head clause is the charged wording, byte for byte.** This is the clause the scripts
door refused the banner for at DELTA ROUND 5 (F-8), when it read *"AND NOTHING LANDED IS
EDITED"*; the cure it proposed is the wording now present.

### The three written paths, named with their write mode

*"the banner is inserted at the top of `fix_plan.md`'s `## Now` (append-only, and the window
refuses if a line is removed), one entry is **appended** to `session/HANDOFF_LOG.md`, and
`evidence/doors/README.md` is **rewritten in place** by the shared generator from the
directory as it then stands."*

**All three TRUE, and I measured the third rather than reading it.** On my landed clone:
`fix_plan.md` **+114 −0** (append-only holds); `session/HANDOFF_LOG.md` **+47 −0**;
`evidence/doors/README.md` **`8 8`** with git status ` M`, **not `??`** — it is `main`'s own
tracked copy with the shared generator's re-derivation applied, which is what "rewritten in
place" means and what the numstat proves. The eight changed lines are the count sentence
(58→63), the four kind-table rows (records 18→19, banner 20→21, code 9→11, scripts 4→5), the
sum line (`19 + 21 + 11 + 5 + 4 + 3 = 63`), the provenance split sentence (31→36 written by
the door itself) and the line-count sentence — **exactly the count, kind table and
provenance split the banner says it re-derives, and nothing else.**

### The strip rule

`draft`, `round`, `DELTA`, `maker`, `my own`, `REFUSED`: **0 in the banner, 0 in the
message, 0 in the entry.** The eight `refuse`s in the banner and six in the message are all
statements of the law the landing runs under — the window's refusal on a colliding path, on
a removed `fix_plan` line, on a missing binding sentence, on a moved byte, on a walled path;
the generator's refusal on undeclared provenance; the records door's cap. Not one is a
door's refusal narrated as process. `the coordinator` occurs once in each, and both times it
is the README's definition of a provenance class (*"10 the coordinator's record of a door
that reported by message"*), never a sentence about the coordinator's conduct. **The strip
rule holds.**

### The rest of the render checks

| check | banner | message | entry |
|---|---|---|---|
| the two retired claim strings | **0** | **0** | **0** |
| surviving `__MARKER__` placeholders | **0** | **0** | **0** |
| lines over 80 characters | 7 (one per paragraph, unwrapped **by design** — the window wraps it to 76 with a `> ` prefix on insert) | **0** | 27, max 86 — `main`'s own `session/HANDOFF_LOG.md` already carries 78 such lines, max 341, so the entry is well inside the file's convention |
| the trailers, byte-exact and in order | — | **`Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`** then **`Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1`**, the last two lines | — |
| ⟢-dates | **exactly 1**, `⟢ 2026-09-11` = **today** | n/a | n/a |
| other dates | `2026-09-05` only — the founder's ruling, beside no digest | `2026-09-05` only | `2026-09-05` only |

**Standalone integers, banner vs message — identical as a SET and identical in
MULTIPLICITY:**
`{0:4, 1:4, 2:5, 3:2, 4:1, 5:5, 6:4, 7:1, 8:1, 10:1, 16:1, 17:1, 36:1, 58:1, 63:1, 147:1,
219:1, 591:1, 800:1, 111790:1, 679877:1, 791667:1}` — the same dict for both. Only in
banner: none. Only in message: none.

### The log entry

`PY2` sed-extracted into a standalone file and run against my clone of `main` at `6d87a05`
with `n = 5`:

```
-- log entry generated and checked (566 words), type `landing`; not yet written
independent word count: 566          FLOOR = 560
```

**566 against 560 — six words of headroom, measured on this `main`, not carried.** The
`FLOOR` comment says it was measured on `3e16142`; I get the same 566 on `6d87a05`, so the
floor is honest at both bases. The duplicate-word guard passes. Every claim in the entry
that this report drives elsewhere — the five reports, the fifth that had never been staged,
the provenance requirement, the README re-derivation, the three write modes, `all five
reports` rendered from the validated count, the scoped universal — is **TRUE**, and the
entry names no number the banner does not.

---

## 6 — VOLATILITY

**No figure in either render counts a file that is still being written.** Taken marker by
marker:

| figure | what it counts | volatile? |
|---|---|---|
| `ADDS`, `PKGBYTES`, `BYTEFORBYTE`, `DOTTEDIDS`, `WALLQUOTES`/`WALLFILES`, `PHONEHITS`, `PINNEDTRAILER`, `STALEHITS`, `TOKENFILES`, `PKGDIGEST` | the staged package | **no** — five files, `cmp`-identical to their sources at every reading since 01:57, and unmoved across eight door rounds |
| `DOORSBEFORE`/`DOORSAFTER`, `PROVDOOR`/`PROVCOORD`/`PROVUNSET`, `KINDSPLIT` | `main` + the package + a 65-row dict | **no** — and a provenance row added for a file not in `evidence/doors/` after the landing cannot move the split, because the count is taken over the 63 |
| `NWALLS`, `NSUBSTR`, `NWALLTOTAL`, `WALLLINE`, the 800,000 cap | `main`'s own source | **no** — bound to `MAINSHA` |
| `SPLITCOUNT`/`SPLITBYTES`/`SPLITLANDINGS`, `BACKLOG*`, `SHARE`, `ORDINAL`, `PKGSWITHDOORS` | `evidence5/pkg` | **no** — `evidence5/pkg` holds two finished reports of the *manifest2* landing. B4's own doors write into `build/evidence5/**doors**/`, not its `pkg`. Nothing this ceremony produces lands in a package |
| **`PENDING`** | `build/*/doors/` **minus `evidence[0-9]+`** | **no — and this is the one that would have been.** The excluded set is exactly the ten in-flight reports of this family, this report among them |

**Driven, not reasoned:** I wrote this file into `build/evidence4/doors/` and re-ran the
fill against my clone. `PENDING` is still **0** and all 41 markers are byte-identical to the
run I made before writing it. *(The census of `build/evidence*/pkg` is a standing exposure
of a different kind — a hand staging a new report into a sibling package before the window
opens would move six markers — but that is a staging act, not a file being written, and the
pins' `main <sha40>` line forces a re-fill on the day the window opens regardless.)*

---

## 7 — THE CAP

`MAX_DIFF_BYTES = 800_000` at `main:tools/door.py:147` — read, not typed from the banner.
The landing assembled in full on my clone of `6d87a05` (five adds, the re-derived README,
the banner into `fix_plan.md`'s `## Now`, the entry appended):

| path | diff bytes |
|---|---|
| the five reports | 691,623 |
| `fix_plan.md` | 8,444 |
| `evidence/doors/README.md` | 7,625 |
| `session/HANDOFF_LOG.md` | 3,886 |
| **total** | **711,578** |

**711,578 against 800,000 — headroom 88,422.** The maker measured **711,470** on `3e16142`;
**it moved +108, and the package contributes not one byte of the change.** My own
reconstruction on a second clone at `3e16142` isolates it to the three paperwork paths:
`evidence/doors/README.md` 7,341 → **7,625** (+284, because the counts and kind-table rows
it rewrites are now six-report-larger and the digits are longer), `session/HANDOFF_LOG.md`
3,915 → **3,886** (−29), `fix_plan.md` 8,441 → **8,444** (+3). The five reports are 691,623
at both bases. *(My `3e16142` reconstruction totals 711,320 against the maker's 711,470 —
a 150-byte gap I attribute to the entry's timestamp and the exact render state of that run
and cannot close, since I rebuilt the landing rather than replaying it. It is immaterial:
neither render states a diff-byte figure at all. `grep` for any `71x,xxx` over the banner
and the message: **0**. The only cap figure either carries is `800,000`, which is correct on
`main` today.)*

---

## 8 — GENERATOR PLACEMENT

`PYDOORS` sed-extracted from `build/free-tree-window-ceremony.sh` (116 lines, `ast.parse`
clean) and run standalone against my clone of `6d87a05` with the five copied in and the real
`build/doors-provenance.py`:

```
-- doors README re-derived: 63 files, 36 door / 10 coordinator / 17 unestablished
```

**`36 + 10 + 17 = 63 = DOORSAFTER`, and the three are the banner's own three numbers.** All
five placed, none unclassifiable, none undeclared; the README kind-table deltas are
**records +1, banner +1, code +2, scripts +1, cold exams 0, architecture 0** — which is
`KINDSPLIT`, and it sums to `ADDS`.

---

## FINDINGS

### MINOR 1 — a FOURTH spelling of the universal survives, in the one file no round grepped: the fill's own docstring — **build-only, does not land**

`build/fill-banner-evidence4.py` line 6, in the module docstring:

> *"This landing (B3) carries DOOR REPORTS ONLY … **It adds files under `evidence/doors/`
> and edits nothing: no landed line moves, no landed file is appended to**, and this script
> refuses if the staged package ever holds a path that already exists on `main`."*

The subject is *"This landing (B3)"*. **The landing appends to `session/HANDOFF_LOG.md`**
— the banner, the message and the entry all say so in bold — **and rewrites
`evidence/doors/README.md` in place, 8 lines out and 8 in, which I measured.** So *"no
landed file is appended to"* is false of the landing and true only of the package.

**This is the same species the campaign has now refused four times** — the scripts door's
F-8 (the banner head clause), B4's F-10, the maker's DELTA 12 (the message opener) and
DELTA 13 (the entry bullet, split across two `PY2` literals). Every one of those rounds
counted `no landed line is edited` and `nothing edited`. **The fill spells it neither way**,
so every grep in every round returned 0 for it — including the code door's DELTA 13 table
and my own first pass. The cure's wording being a prefix of the defect's was one trap; a
**synonym** is the other.

It is **MINOR, not a refusal ground for this banner**, on the campaign's own standard set by
the scripts door's F-7 in this same file: *"Both are build-only text that does not land,
which is why this is MINOR and F-3 is not."* The docstring is read by a hand, never copied
into `fix_plan.md` or the commit, and no window check reads it. **Cure: one clause** —
*"It adds files under `evidence/doors/` and no landed line is edited by any of them"*, the
body's own doored wording. *(The same phrasing appears as the refusal message at the fill's
line 95 and the window's line 381 — `REFUSE: this landing EDITS NOTHING; these staged paths
already exist on main: %s`. There the rest of the sentence scopes it to the staged paths and
it only ever prints on a refusal, so I raise it only as the place the wording came from.)*

### NIT 2 — `SPLITLANDINGS` fell to 1 and the sentence around it is still plural

Both renders, verbatim:

> *"**2 door reports are staged under 1 other evidence landings' packages and absent from
> `main`**"*

**The number is derived and correct — I walked it and `evidence5` is the one other package.
The morphology is not:** *"1 … landings' packages"* is a singular count against a plural
possessive and a plural noun.

**This is new at this base commit and no door has seen it.** The scripts door (D3) and the
code door (DELTA ROUND 2 §4) both examined this sentence when `SPLITLANDINGS` read **3** and
both signed off on it — correctly, because it was plural then. The marker was introduced
*because* an earlier draft's hard-coded singular *"another evidence landing's package"*
undercounted a three-package campaign. B1 and B2 landing drove it 3 → 1 and flipped the
defect over. **Cure: render the nouns from the count** (`landing's package` at 1,
`landings' packages` above 1), which is one `if` beside a marker that already exists, or
re-word to *"under 1 other evidence landing's package"* and accept the fill refusing when it
next reads 2. **No number is wrong and no reader is misled about the count**, so this is a
nit and not a ground.

### NIT 3 — `MAKER-REPORT.md` DELTA 13 §S2 says "four" where the measurement is two

> *"The middle dots inside **four** of these files are their own doors' bytes, present
> identically in the sources."*

**Measured: two.** `code-door-cure.md` carries 1 dotted span and `records-door-147.md` 27;
the other three carry none. Counting the middle-dot **character** in any context instead
gives **five** files, not four. Neither reading is four. The scripts door's DELTA ROUND 7
reports it correctly (*"code-door-cure 1 and 1, records-door-147 27 and 27"*).

**It does not reach the banner, the message or the entry**, none of which claims a number of
files with dots — they claim `DOTTEDIDS 0` and no redaction, both of which I drove true.
Recorded against the maker report only, and because my charge carried the same "four"
forward and it is worth correcting where the next hand will read it.

### ADVISORY 4 — the code door's NIT 8 still stands, and I reach the same verdict it did

> *"**Every one is inside a report whose subject is the wall**: a quotation of those two
> tuples, a list of what a door declares it did not open, a decoy path under a scratch
> directory built to test the wall, a row of a probe table, or one of the substring rule's
> own deliberate near-misses."*

`code-door-model.md`'s subject is the door's model rule, not the wall, and its six
occurrences are `.env` falling inside `os.environ` in reviewed Python — not a quotation, not
a decoy, not a probe row, and not a deliberate near-miss. So the universal is literally
untrue of **6 of the 219, in 1 of the 5 files**.

**The very next sentence states the exception by count, by file and by cause** — *"The count
is of the 6 wall spellings as strings, so 6 of those occurrences — all in `code-door-model`
— are the `.env` inside `os.environ` in reviewed Python, which names no wall"* — which I
verified is exactly right: `code-door-model`'s wall count is 6 and its `os.environ` count is
6, the same six. **No reader is misled**, the safety claim beside it (*"None is a reference
to a real walled file, and no staged path is behind a wall"*) is proven exhaustively by the
code door over all 62 path-shaped mentions and is untouched by this, and the code door —
having bucketed all 219 itself — downgraded this from MINOR to *"not a ground for
anything."* **I concur and do not refuse.** The one-clause cure it offered still closes it:
*"Every one but six…"*.

### Not findings

- **`ORDINAL` renders *"the first of them"*, which matches a typed-ordinal grep.** It is a
  marker: both drafts carry `__ORDINAL__` and no typed ordinal. Derived.
- **The banner's *"one appeared forty seconds after a fill"*** is a historical observation
  the fill's own comment records (a banner door measuring `PENDING` 7 and then 8 while
  `scripts-door-evidence5.md` was written). **I cannot re-derive a past forty seconds** and
  say so rather than implying I checked it; no door has contradicted it, and it carries no
  number the landing depends on.
- **The cap `800,000` and the `two` in *"each ride two different evidence landings"* are
  typed** rather than derived — the scripts door's N-d and N-i, carried. **Both verified
  correct against `6d87a05` by me**: `MAX_DIFF_BYTES = 800_000`, and the two splits walked
  in §3.
- **Three things of my own went wrong and I corrected each by measurement, not by
  rewording.** (i) My dotted-span regex read 25 where the answer is 27, because it required
  five digits after the dot and the file carries `32719·6124`. (ii) My first wrap-safe
  flatten joined lines without stripping the `> ` prefix, which made a phrase that is
  present in the banner draft read as absent — the very trap my §5 method exists to avoid,
  and I hit it on my first pass. (iii) **I wrote an accounting sentence claiming I had
  created no `.pyc` before I had measured it, and it was false** — see the ACCOUNTING, where
  it is corrected with what actually moved. Each is recorded where it occurred. A door's
  count, and a door's sentence about its own conduct, are claims like a maker's.

---

## ACCOUNTING

- **Founder's checkout** `/Users/deepankerseth/Work/Libration AI Platform`: **at start**
  `main` `6d87a05070de63789001a7a8acd51c1a9d06afa1`, HEAD the same,
  `git status --porcelain --untracked-files=all | wc -l` = **0**, `git stash list` = **0**;
  **at close identical**. **Cloned from twice, never written to, never executed in, never
  checked out.** **No `free-tree-window-*.sh` was run** — not on it, not on a clone, not
  anywhere. The fill was run **only without `--write`**, twice, both times with
  `LIBRATION_REPO` pointed at a clone.
- **Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB3/` — `clone`
  (at `6d87a05`), `old` (at `3e16142`), `pydoors.py`, `py2.py`, two rendered entries and two
  fill outputs — **removed at the close**.
- **Nothing under `build/` was written but this file.** The three renders, the two drafts,
  the fill, the window and the provenance were re-measured at my close and every digest is
  the one in my table. `build/evidence4/pkg/` was never touched; its five files `cmp`
  identical to their sources at my start and again at my close, 679,877 B both times.
- **`__pycache__` under `build/`: 59 directories and 528 `.pyc` — the scripts door's own
  08:00 baseline, unchanged. I created neither a directory nor a file. But I did rewrite
  one existing `.pyc`, and I correct my own claim rather than leave it standing.** My
  `importlib` load of `build/doors-provenance.py` ran **without**
  `PYTHONDONTWRITEBYTECODE=1`, so
  `build/__pycache__/doors-provenance.cpython-314.pyc` — pre-existing, dated 2026-09-10
  22:54 and disclosed by the maker and by the code door's round 1, which *"neither used nor
  removed it"* — was rewritten at **08:04**. **Its bytes did not change:** I re-compiled the
  same source to a scratch path with `py_compile` in `TIMESTAMP` mode and the result is
  **byte-identical to what is on disk**, `sha256[:16]` `9995968aeccb0098`, 3,049 B, because
  the source it caches (`daae31763eef0e41`, mtime 04:51:58) has not moved. **What is mine is
  the file's mtime and, through the atomic rename, its directory's — nothing else.** I left
  it where the code door left it rather than deleting a pre-existing artifact I do not own.
  Every later read of the provenance, the `pii` import and the unittest run were under
  `PYTHONDONTWRITEBYTECODE=1`. Both clones were scratch and are removed.
- **Worker id `SPINE_TEST_WORKER=961`**, mine alone. No other worker's container touched,
  none left behind. No `git stash`, no `pkill`.
- **No wall opened.** No `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`,
  `DOSSIER`, `crucible/ANSWERS*` or `.env` path was listed, opened or grepped, and
  `~/Work/Libration Docs` was never touched. Every wall name in this report is quoted from
  `main`'s own `tools/session.py` constants or counted as a string inside a carried report.
- **No model called, nothing posted.** No GitHub call of any kind, read or write.
- **No credential and no person-datum is printed here, screened with the repository's own
  oracle rather than a regex of mine.** This file lands in the tree later, so I imported
  `packages/spine/pii.py` from `main` under `PYTHONDONTWRITEBYTECODE=1` and ran its compiled
  `PHONE` (minus `ALLOWED_PHONE`), `FICTIONAL_LOCAL_PHONE`, `DIALLING_URI` and `EMAIL` over
  this report's own bytes before signing: **`PHONE` 0**, `FICTIONAL_LOCAL_PHONE` 0,
  `DIALLING_URI` 0, `EMAIL` — the commit trailer only, which `_COMMIT_TRAILER` exempts under
  `evidence/`, where this file lands. **And then the repo's own test rather than my reading
  of the pattern**, because `non_fictional_pii()` does not apply the trailer pin and a hand
  screen would have called those two hits a leak: this file copied into the clone's
  `evidence/doors/` and `python3 -m unittest packages.spine.tests.test_pii
  packages.spine.tests.test_fictional_register` under `SPINE_TEST_WORKER=961` →
  **`Ran 26 tests` · `OK`**, re-run against this file's final text after every correction
  recorded here, so the green is this file's and not a superseded draft's. **No ten-digit
  run needs a middle dot here** — bare
  `[2-9]\d{9}` under `PHONE`'s own hex boundary: **0**. The two
  retired claim strings were read from the guard's own tuple and are **not reproduced**:
  driven, **0** occurrences in this report. Mojibake sweep → **0**; no `perl -pi` or `sed`
  wrote any of this file.

---

# THE VERDICT

| # | check | verdict |
|---|---|---|
| 1 | every number in both renders | **PASS** — 41 markers, **every one re-derived by a command of mine**, 0 wrong, 0 measured-and-unused |
| 2 | the three bindings | **PASS** — set digest re-derived three ways, `main` sha, message digest; the line-order sentence driven in both directions and accurate |
| 3 | what the carried reports are | **PASS** — each landing read off the report's own header; the split rule walked; "largest block" measured; no re-adjudication claimed and a real disagreement left standing |
| 4 | disclaimed and held back | **PASS** — B4's two named and bounded; this family's own by rule, **with no number** |
| 5 | the universals, wrap-safe, 8 places | **PASS** — **0 unqualified everywhere**; `nothing landed is edited` 0; `nothing edited` 0; the head clause is the charged wording byte for byte |
| 6 | the strip rule, trailers, date, integers, placeholders, the entry | **PASS** — 0 draft/round/process sentences; trailers exact and in order; one ⟢-date, today; integer sets **and multiplicities** identical; 0 placeholders; entry 566 words against 560 |
| 7 | generator placement | **PASS** — 63 files, 36/10/17; 1 records, 1 banner, 2 code, 1 scripts; README `8 8`, modified in place |
| 8 | the cap | **PASS** — **711,578** of 800,000, headroom **88,422**; the +108 isolated to the three paperwork paths, the package unmoved |
| 9 | volatility | **PASS** — **no figure counts a file still being written**, proven by writing this report and re-running the fill |

## WHY I DO NOT REFUSE

**Every claim the banner, the land message and the log entry make about this landing is
true, and I drove all of them rather than reading any.** The five carried reports are
`cmp`-identical to the files their doors wrote, they carry no inserted note and no dotted id
and need none — `main`'s own `PHONE` reds nothing in the package — and the banner says
exactly that and no more. The three bindings re-measure to the character. The split, the
backlog, the share and the ordinal come out of my own walk of every package at the same
values, and the ordinal is a marker. The wall count re-derives to 219 in 5 from the tuples
`tools/session.py` defines, at the line it defines them. `PENDING 0` is true **under the
rule the banner states**, and the rule the banner states is the rule the code enforces — I
checked that correspondence, which is the part a reader cannot.

**The universal is the clause this family has had to cure four times, and it is finally
clean in every place that lands.** The head clause reads *"AND NO LANDED LINE IS EDITED BY
ANY OF THEM"* — the exact wording the scripts door refused for and prescribed. Counted
wrap-safe, with literals joined and the blockquote prefix stripped, there are **zero**
unqualified occurrences across the two drafts, the two renders, the `PY2` template, the
rendered entry and the whole window; `nothing edited` and `nothing landed is edited` are
zero everywhere. And the three paths that *are* written are named individually with their
write mode, the one I could check independently — the README's `8 8` in-place
modification — measured rather than believed.

**Three things are owed and none of them is in what lands.** The fill's docstring carries a
synonym of the same false universal that four rounds of grepping could not see because it is
worded differently — build-only text, one clause, and the reason I name it loudly is that
the next hand will grep for the two strings the campaign has been chasing and get zero
again. `SPLITLANDINGS` fell to 1 when B1 and B2 merged and left a plural noun around a
singular count; the number is right and the grammar is not, and no door has seen it because
until this morning the marker read 3. The maker report says four files carry middle dots
where two do. **Not one of them touches a byte that lands, a number that is wrong, or a
claim a reader of `fix_plan.md` would be misled by.**

BANNER SAFE
