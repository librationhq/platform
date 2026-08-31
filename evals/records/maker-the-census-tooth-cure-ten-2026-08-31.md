# MAKER RECORD — THE CENSUS TOOTH, CURE ROUND TEN (2026-08-31)

**The artifact:** `crucible/check_census.py`, sha
`507940dfeff45dae2040554c324762fdec0f8ba564c072594eebe8da0eead3af`,
**356,880 bytes, 5,717 lines**, mtime `2026-08-31 17:23:47`.
**Baseline it is measured against:** the round-nine sha
`4de79a7a2b2e8743fd08c2ca0cafdbd3658469e6f6cd18c2bde9853c94ed4553`,
349,120 bytes / 5,586 lines — **kept on disk in this session's scratchpad AND
recorded in the artifact itself** (`check`'s opens paragraph), because the last
baseline was a scratchpad file and the scratchpad took it.

**Hygiene.** `SPINE_TEST_WORKER=107` throughout; `docker info` answered FIRST
(exit 0) and **no database was started — this tool is pure static analysis and
needed none**. `PYTHONDONTWRITEBYTECODE=1` and `python3 -B` on every drive;
**zero `.pyc` written anywhere** (`crucible/__pycache__/` still holds only its
pre-existing 2026-08-30 15:52 `check_cites` entry, and no `check_census` `.pyc`
exists). `spine-the62` re-checked at close: `Exited (255)`, untouched. Every
fixture, decoy and revert copy is **outside the repo**, each revert root
inventoried to exactly one file before it ran. **The real `.env` was never
opened** — it was reached by `os.stat` through the tool's own walk and by
nothing else; every secret in this record is a decoy of this hand's own writing
and every value is redacted. **All twelve §22 sentinels `test -e`'d and sha'd at
open and close, byte-identical** — and the stronger form holds too: all twelve
are tracked, HEAD is still `9670845`, and `git status` reports none of them
dirty. `sheets/` digest over 33 files unchanged. The dirty set is exactly this
lane's artifact plus its records.

---

## CURE (1) · FATAL F55 — THE ELEVENTH FACE

### The defect, reproduced end to end before anything was written

`SKIP_STEM in c.split('.')` wants `env` as a whole dot-separated component. A
tilde is not a dot, so `'.env~'.split('.')` is `['', 'env~']`.

Fixture outside the repo, carrying this repo's own two `.gitignore` env lines
verbatim (`.env`, `*.env`), three decoys of this hand's writing, root
inventoried to seven files:

| | pre-cure `4de79a7a…` | post-cure `507940df…` |
|---|---|---|
| `git check-ignore` on `.env~`, `#.env#`, `.env copy` | **NO / NO / NO** | NO / NO / NO |
| indexed | **6** | **3** |
| `stop_reason` on each | **`''`** | `'a protected name in its path'` |
| `index_note` names them | *(silent)* | `['#.env#', '.env copy', '.env~'] — 3 files NOT indexed and never opened` |
| `--derive grep in=".env~"` | **`s`→1 `sk`→1 `sk_l`→1 `zzzz`→0, exit 0** | **REFUSED on every prefix, exit 1** |
| …`in="#.env#"` | **`s`→1 `sk`→1 `sk_`→1 `sk_l`→1 `zzzz`→0, exit 0** | REFUSED, exit 1 |
| …`in=".env copy"` | **`s`→1 `sk`→1 `sk_`→1 `sk_l`→1 `zzzz`→0, exit 0** | REFUSED, exit 1 |
| decoy key lines in stdout | 0 | 0 |
| named on the command line | — | **UNREAD, exit 1, 0 keys — the same line `.env` itself produces** |

***The prefix oracle was live at exit 0 on all three spellings, not one*** —
which closes the round-nine door's own undeliverable 6 (*"I drove the prefix
oracle only on `.env~`"*). And post-cure the refusal is **byte-identical for a
real full key and for `zzzz`** (compared after normalising the needle), so no
differential remains in either direction.

### The shape claim was TESTED, not adopted

The door proposed a **declaration of shape** — *a name derived mechanically from
a declared name is the declared thing* — and suggested `c.rstrip('~#')`.

**The claim is RIGHT. The implementation it suggests is not, and there is a
second reading of the same sentence that is worse.** Both were built and driven
over 24 names before either was chosen:

| | wrong of 24 | what it gets wrong |
|---|---|---|
| shipped (round nine) | **6** | every no-dot derivation: `.env~`, `.env~~`, `#.env#`, `.env copy`, `.env 2`, `.ENV~` |
| **(A)** widen the alphabet — treat `~ # <space>` as SEPARATORS beside the dot | **3** | **over**-holds: `env~`, `env copy`, and **`notes on env.md` — an ordinary Markdown filename, in a tool whose subject is Markdown** |
| **(B)** un-derive, then apply the rule UNCHANGED | **0** | — |

**The ruling, and it is the part I ask a door to check first.** The sentence
*"a name derived mechanically from a declared name is the declared thing"* is
exactly true when read as an **un-derive**: the derived name is the declared
thing *iff the un-derived name is*. Read as a **tokenization** it asserts
something else — *any name carrying the stem as a token is the declared thing* —
and that over-reaches into ordinary filenames and protects `env~`, the backup of
a name this rule deliberately does not protect. **So: the claim holds, the
door's own `rstrip` is 2 wrong of 24 (it leaves the space family, and it also
leaves `#.envrc#`, because `rstrip` strips only the trailing hash), and what
ships is (B).**

**Is (B) the forbidden fork?** No, and here is the line. Fork (a) is a longer
list of **secret names**. (B) adds no name: `SKIP_NAMES` and `SKIP_STEM` are
byte-identical to round nine. It repairs the **extension** of the existing rule
along a different axis — how a component is read before the unchanged rule reads
it. If a door rules that crossing, I will take it; I state the reasoning rather
than assume the answer.

### The cure — one line

```python
parts += [c.split(' ', 1)[0].strip('~#') for c in parts]
```

**What a component separator IS, written down because it was nowhere:** the
**dot**, alone. `~`, `#` and the space are not separators — they are
**derivation marks**, stripped before the unchanged rule reads the component.
That is precisely why `.env~` is held and `env~` is not.

### The zero-occurrence test, run on MY OWN new rule — which is what the charge asked for

36 conventions probed by NAME (nothing opened), wider than the 28 the file
asserts:

| | closed | open |
|---|---|---|
| pre-cure `4de79a7a…` | 16 | **20** |
| door's literal `rstrip('~#')` | 23 | 13 |
| (A) widen the alphabet | 33 | 3 |
| **shipped `507940df…`** | **33** | **3** |

The 33 closed include vim `~`/`.swp`/`.swo`/`.un~`, emacs `#.env#`/`.#.env`/
`.env.~1~`, nano `.save`, patch `.orig`/`.rej`, Finder `copy`/`copy 2`/` 2`,
Nautilus `(copy)`, Explorer `- Copy`/`- Copy (2)`, browser `(1)`, Dropbox
`(conflicted copy)`, Syncthing `sync-conflict-…`, git merge
`BACKUP`/`LOCAL`/`REMOTE`, rsync partials, `~$.env`, `.envrc~`, `#.envrc#`,
`.ENV~`, `#.ENV#`, and `.env ` (a trailing space — **a partial answer to the
SMB/exFAT cell four records have carried untested; the trailing-space spelling
is now closed, the share and the bind mount are still undriven**).

**The 3 still open, named:** `.env___jb_tmp___`, `.env___jb_old___` (JetBrains)
and `.env-DESKTOP-A1B2C3` (OneDrive). **They are the boundary, not an
oversight**, and the boundary is driven: their marks are spelled with `_` and
`-`, which are ORDINARY WORD SEPARATORS in filenames. Stripping at `-` makes
`.env-local` held — a name this file explicitly declares NOT held — so that
extension collides with the rule's own published non-membership. Stripping at
`_` has the same shape (`.env_notes.md` → `.env`). Enumerating vendors past that
line is the LONGER-LIST fork, and it is not taken here.

### SPECIES TEST — reverts in isolated roots, each inventoried to one file

Isolated control **185 pass / 2 FAIL** (both the disclosed `F31` location
artefacts); 185 + 2 = 187 = the in-repo count.

| revert | pass | FAIL | **private** rows |
|---|---|---|---|
| **R6** · the un-derive line removed | 182 | 5 | **3**: the `F55 · .env~` walk row · the 28-name membership row · `F50/F51 · so ONE file of nine is read` |
| **R6a** · the door's literal `rstrip('~#')` | 184 | 3 | **1**: the membership row |
| **R6b** · (A), widen the separator alphabet | 184 | 3 | **1**: the membership row |
| **R2** · pre-cure `endswith` (my definition; `SKIP_NAMES` kept) | 181 | 6 | **4**: `F54 · .env.local` · the membership row · both `F50/F51` rows |

**Confound check, stated rather than hidden.** Under R6 the third private row
(`F50/F51 · so ONE file of nine is read`) is an **exact-index** assertion that
reddens under ANY read-gate weakening. That is structural background — the
round-nine door graded the same class that way — and it is why the row **private
to the un-derive is the `F55 · .env~` walk row**, which reddens under R6 and
under none of R6a / R6b / R2. The membership row is deliberately NOT localizing:
it is a boundary assertion over the whole name rule, and it is the single row
that separates all three implementations, which is its whole point.

---

## CURE (2) · SEVERE — THE THREE INSTRUMENTS ARE IN THE FILE, AS RUNNABLE RULES

The charge: *"a criterion that lives only in a report cannot convict the next
round."* All three are now in the artifact, and two of them execute.

**(1) THE MANIFEST TEST → `name_vocabulary(root)`, module-level.** A door can
point it at any tree. Membership stated in its docstring: it returns NAMES,
never contents, of two kinds — **DECLARED** (a file in `NAME_SOURCES`, the
tree's own statement of the toolchains the PROJECT runs; F54 was one `grep vite
web/package.json` away and this arm is that grep) and **UNDECLARED** (a file
matching `BACKUP_MARKS` — the widening F55 forced, because *a manifest declares
the toolchains a PROJECT depends on, never the ones a DEVELOPER runs*, and
**F55 was written by software that appears in no manifest of any repository,
ever**). What it cannot see is stated: a toolchain leaving neither trace, and
artefacts outside `root` or under a pruned directory. **It reports and decides
nothing** — no read, no index, no refusal consults it — which is exactly why it
is allowed to be a list where `SKIP_NAMES` is not: a miss here loses a HINT.

Run on the live tree it returns `['declared: Dockerfile', 'declared:
package.json', 'declared: pyproject.toml']` and **zero undeclared artefacts** —
which is the same dormancy the name-only `find` sweep shows (`./.env` and
nothing else).

**(2) THE ZERO-OCCURRENCE TEST → the 28-name membership row.** See cure (3) for
why it takes this shape.

**(3) THE DECLARED-OR-GUESSED TWIN → beside its parent**, at `SKIP_DIRS`, three
lines under *a number is measured or it is remembered*: ***a name is DECLARED or
it is GUESSED*** — with the diagnosis that makes it a rule and not a slogan:
*every instrument in this file takes a NAME and asks what it RESOLVES to; none
asks where the name CAME FROM.*

And the file's own **falsifiability criterion** now carries the clause it was
reaching for: **(iv) the round's NAME rule has a `self_test` row asserting its
whole MEMBERSHIP — holds AND non-holds — driven through the rule.** (iii) stands
**failed**, twice, for the same reason; it is joined, not repaired. And (iv)'s
limit is published with it: *it catches F54 and F55 only so far as the table's
vocabulary is honest, so (iv) without `name_vocabulary` is a table of what you
already thought of.*

**SPECIES TEST.**

| revert | pass | FAIL | private |
|---|---|---|---|
| **R7** · `name_vocabulary`'s undeclared-artefact arm removed | 184 | 3 | **1** — the `F54/F55 · name_vocabulary` row |
| **R7a** · its manifest arm disabled | 184 | 3 | **1** — the same row |

Both arms are graded, by one row, and nothing else moves. **Confound: none** —
the row asserts on a private fixture under the self-test tempdir and touches no
index the other rows read.

---

## CURE (3) · MODERATE — THE DIRECTION, AND WHY IT IS A FORK RATHER THAN A KNOB

**The door is right that the test has no direction, and the reason is sharper
than "add one": DIRECTION IS NOT DERIVABLE FROM A VOCABULARY. It is a property
of the CONSUMER, not of the words.** No amount of probing tells you whether a
miss prints a key or sweeps wider; that is a fact about where the constant is
read.

**So the test is two tests, and the file now says which is which:**

* **WHERE A MISS PRINTS A KEY it must be a MEMBERSHIP assertion**, driven
  through the rule — built, at the 28 names. **A lexical count cannot serve
  here, and the proof is the round it convicted: a word count is satisfied by
  WRITING THE WORD.** Round nine's own instrument, applied to round nine's own
  rule, would have returned `.env~`; a maker who wrote `.env~` into a probe list
  would have satisfied it without closing anything. The membership row cannot be
  satisfied that way — the name has to pass through `stop_reason`.
* **WHERE A MISS IS LOUD it stays a REPORT**, and the report is now written
  beside the constant it is about: `SKIP_DIRS` **misses 27 of 27** probed
  ecosystem conventions (seven named in the file, all 27 cited to the
  round-nine record, which is in-repo at `evals/records/` and not a lost
  report), and `LEADER` does not know `<!--`. **Both are safe-direction and
  neither is cured**: a prune miss sweeps WIDER, every extra file landing in
  `files scanned S of N` with any finding printing its path; a `LEADER` miss
  reads MORE text.

**SPECIES TEST — and this cure has none, deliberately, which is the finding.**
The safe-direction half is a **disclosure, not a gate**: there is no revert that
can redden a row for it, because a `SKIP_DIRS` miss is not wrong — it is slower.
A test that cannot fail is not a test, and building one would be the very thing
this file convicts. The half that CAN fail is the membership row, and its
species test is R6/R6a/R6b/R2 above. **That asymmetry is the answer to "give it
direction or say why it cannot have one."**

---

## THE MINORS, AND WHAT I DID WITH EACH

| MINOR | disposition |
|---|---|
| `617` occurs 13× and cannot be re-derived | **Reduced to 4 occurrences, in two places, both dated.** Every other site now quotes the **invariant** (index IDENTICAL with a cure and without, `index_note` byte-identical). Policy stated in the file: *the absolute index figure is quoted here, dated, and nowhere else.* I re-derived it today at **620** — 617 at the stamp, 619 for the door, 620 now, unchanged rule, moved tree. **I also found and fixed two more moving absolutes the door had not flagged: `609` twice** (the F49 decode sweep). |
| `.env.example` is now REFUSED and the cost is unnamed | **Named**, at `SKIP_NAMES`: *the one dotenv spelling convention COMMITS and keeps secret-free, and the one dotenv file a census ought to read* — the accepted hammer direction, named because an accepted cost is not an unnamed one. |
| `pathlib`/`shutil` are VACUOUS holes | **Marked VACUOUS, and re-derived by this hand rather than carried** — `pathlib` has **zero** AST sites of any kind; `shutil` has **five**, all inside `self_test` (3629–5444 at the time of measurement), which the census rule excludes by construction. The hole list now separates LIVE from EMPTY, and the six `_git` argv subcommands are named as the live ones. |
| `LEADER` does not know `<!--` | Named with its direction, in the M19 fork above. Not cured. |
| the revert matrix's member list / the 40-of-45 figure | **Not inherited and not re-asserted.** My matrix is six reverts I defined myself and it is published above with its rows; **I make no disjointness claim**, because the round-nine figure needed ten reverts I cannot reconstruct and the door could not either. |
| SMB / exFAT / bind mounts, four records untested | **Partially driven, first time**: the trailing-space spelling `.env ` is now CLOSED (it was open pre-cure). The share and the bind mount remain undriven — no share and no sudo in this lane. **It is no longer wholly furniture, and it is not yet discharged.** |

**And two the door did not raise, found by re-running the file's own published
rules rather than reading them.** `self_test`'s docstring claimed **157
assertions from 101 `say` sites**; the two rules it publishes return **187 and
123** — stale by thirty and by twenty-two. Re-stamped, and the per-round delta
table that stood beside it is **deleted rather than re-stamped**, because it
needed a base that is not on disk. *That is the `617` crime in a second place,
and it was in the sentence that told you how to catch it.*

---

## THE NUMBERS, EACH WITH ITS RULE AND ITS SHA

All on `507940df…` unless the baseline is named.

* **Path-site census, re-derived under the rule published in the file** (AST,
  excluding every node inside the single `FunctionDef` named `self_test`):
  **56 sites, 20 names** — was 54/20 on `4de79a7a…`. join 7 · os.sep 6 ·
  relpath 5 · endswith 5 · stat 4 · replace 4 · fnmatch 3 · realpath 3 ·
  split 3 · abspath 2 · dirname 2 · exists 2 · islink 2 · walk 2 · isdir 1 ·
  isfile 1 · normpath 1 · pardir 1 · rstrip 1 · startswith 1. **The `os.path.*`
  subset is 26 across ten names, unmoved.** The delta is exactly
  `name_vocabulary`'s one `os.walk` and one `fnmatch.fnmatch`; **the F55 cure
  added NONE**, because `.split(' ', 1)` and `.strip('~#')` carry no separator
  argument the rule counts.
* **Compare survey, same rule as published:** per NODE **277**, per OP **279**,
  **99 outside `self_test`** — was 270 / 272 / 97. Group (a) *(compared to a
  list this file wrote)* rises from six to **eight**, and both new ones are
  `name_vocabulary`'s; the file says so and says they are the safe kind.
* **`--self-test` in the repo: 187 pass, 0 FAIL, `self-test: ALL PASS`, exit 0**
  (was 184/0). Isolated control **185 / 2**, and 185 + 2 = 187.
* **`test_fictional_register`: `Ran 7 tests … OK`**, worktree-wide, run on the
  edited artifact AND on this record before it was finished.

---

## GROWTH ACCOUNTING — WITH ITS BASELINE NAMED

Classifier: `ast`, docstring-first, trailing comments count as code — the same
rule the round-nine door published, and **it reproduces that door's baseline
classification exactly, class for class**, which is what makes the deltas
trustworthy.

| class | baseline `4de79a7a…` | shipped `507940df…` | delta |
|---|---|---|---|
| executable code | 1,992 | **2,049** | **+57** |
| `#:` comment | 1,695 | 1,813 | +118 |
| docstring | 1,555 | 1,507 | **−48** |
| plain `#` | 196 | 196 | 0 |
| blank | 148 | 152 | +4 |
| **total** | 5,586 | **5,717** | **+131** |
| **prose (3 classes)** | 3,446 | **3,516** | **+70** |
| ratio prose/code | 1.7299 | **1.7160** | **falls** |
| prose share by line | 61.69% | **61.50%** | falls |

**I did not hit +2, and I am not going to dress up +70 as +2.** Here is the
whole ledger, both directions.

**What went in (~165 prose lines):** F55's own disclosure at `stop_reason` (the
mechanism, the red-first drive, the shape ruling with its driven refutation, the
separator boundary, the residual three); cure (2)'s three instruments and their
stated membership — which is *by construction* prose moving from a report INTO
the file, and is the SEVERE I was told to cure; cure (3)'s direction fork; the
recorded growth-baseline sha; criterion (iv); the `.env.example` cost; the
vacuous-hole split; three re-stamped censuses.

**What came out (~95 prose lines), each verified to leave a surviving home
before it was cut:**

* **the M9 three-clock measurement, told TWICE in the same docstring** (−24) —
  the richer telling is kept, in the stdlib-defaults sweep entry. *This is the
  file's own finding at `_CNT` — "a figure written twice is how the 8.1s
  survived" — applied to a paragraph instead of a number.*
* the header's F52/F53 narrative (−14): every claim verified present at
  `stop_reason` first; the one thing without an in-place home was *"a path
  string is not a path"*, which the round-nine door had already ruled rhetoric
  and correctly removable.
* the header's second telling of `BLIND_PRECISION`'s seed, sample, intervals and
  lower-bound sentence (−4) — the in-place one is richer and carries the
  recomputation.
* the header's second tellings of the CommonMark indent decomposition (−7), the
  `_GIT_ENV` H2 drive (−6), the five `run_spec` ref refusals (−8), the
  `STRUCK_CAP` defence (−5), the F49 falls-off-both-sides argument (−6), the F44
  numbers (−3), the extension-allowlist sentence (−1).
* `self_test`'s stale per-round delta table (−4), and the moving index absolutes.

**The honest summary: prose grew by 70 where code grew by 57, so the marginal
ratio is 1.23 : 1 against a standing 1.73 : 1 — the second consecutive round
below the file's own ratio, and the file's ratio and prose share both FALL. It
is not +2, and the reason it is not is cure (2): I was told to move three
instruments out of a report and into the file, and that is prose by
construction.** If a door rules that I should have paid the rest out of the
918-line module docstring, the duplication detector I built for this round is in
the scratchpad and it still lists candidates.

---

## EVERY CLAIM I COULD NOT FULLY DERIVE

1. **I cannot confirm `617` was right when it was stamped**, and I did not try
   to reconstruct it. The tree has moved twice more since the door's 619; I read
   **620** today. What re-derives is the invariant, and it re-derives three ways
   (index identical, symmetric difference empty, `index_note` byte-identical).
   **The absolute is now dated in one place and gone from eleven.**
2. **The predecessor-of-the-predecessor artifact is still not on disk and I did
   not search for it again** — the round-nine door searched the whole filesystem
   and found nothing. **So round nine's claim that its growth figure had
   "nothing estimated in it" is WITHDRAWN as unconfirmable, in this record and
   in the file.** It was written honestly, believing the artifact had been kept;
   the scratchpad was recreated empty at a session boundary and took it. My own
   growth figure does not have that problem — the baseline is a sha recorded in
   the artifact, and the artifact is in the repo.
3. **My revert matrix is mine.** Six reverts, all defined by me; R2 in
   particular keeps `.envrc` in `SKIP_NAMES` and is therefore NOT the
   round-nine door's R2 (which is why the `.envrc` row does not redden under
   it). **I make no disjointness claim at all**, and the round-nine 40-of-45
   figure stays unverified rather than refuted — a second hand has now failed to
   reconstruct it.
4. **F55's residual boundary rests on a judgement I state rather than bury.**
   That `-` and `_` are "ordinary word separators" and `~`/`#` are not is an
   empirical claim about filenames, not a theorem. The `-` half is DRIVEN — it
   collides with `.env-local`, which the file declares not held. The `_` half is
   argued by analogy (`.env_notes.md`) and I did not find a declared non-member
   it collides with. **What would move me: a door showing that `_` buys more
   than one vendor's tmp suffix.**
5. **I did not confirm any editor on THIS machine is configured to write
   `.env~`.** Emacs's `make-backup-files` and vim's `backupext` defaults are
   read from knowledge, not from a config in this tree — the round-nine door
   said the same and I did not improve on it. The dormancy argument does not
   need it; the phrase "one editor-save deep" does.
6. **`name_vocabulary`'s two tuples are lists and will be short.** `NAME_SOURCES`
   has eight entries and misses `package-lock.json`, `tsconfig.json`,
   `vite.config.ts`, `vitest.config.ts` — which the round-nine door's own
   manifest sweep returned. I priced the miss direction rather than lengthening
   the list, and that pricing is the defence, not a claim of completeness.
7. **The SMB share and the bind mount are still undriven** — fifth record. Only
   the trailing-space spelling is closed, and only on APFS.
8. **I am not claiming there is no twelfth face.** I probed 36 conventions,
   closed 33, named 3 open with the reason they are open, and drove one new
   walk-level row. *A count of the faces I found is not a count of the faces* —
   this file's own law, and it binds this record.

---

## THE QUESTION FOR THE FOUNDER — DO I ACCEPT THE DOOR'S RULING ON THE (d) SPLIT?

> *"the FATAL in rounds eight AND nine is (d-derive), governed by **index
> membership**, not printing policy — one name test still decides both."*

**I accept it, without reservation, and this round is a third instance of it:
F55's FATAL cell is `--derive grep` answering `s`→1 at exit 0, and it stopped
answering for exactly one reason — `stop_reason` began refusing the name, so the
file left the index. Nothing about printing changed. The door is right that the
split is sound and settles less than it looks.**

**And I would put it more strongly than the door did.** The split I drew was
between two *questions* — a boolean against a fixed pattern versus a count
against a caller-supplied needle. What three FATALs now show is that both
questions are answered by the same *gate*. `stop_reason` is a **single point of
failure with two consumers**, and every face this campaign has found reached
both consumers at once. That is not a printing problem or a deriving problem. It
is an admission problem.

**So what is left for a printing policy to do?** Three things, and they are
small, and the founder should know they are small:

1. **Nothing at all for a file the index correctly excludes.** Post-cure the
   deriver's refusal is byte-identical for `zzzz` and for a real full key — there
   is not even a differential to police. A printing policy over an excluded file
   is dead code.
2. **Everything for a file the index correctly INCLUDES.** This is the real
   residue and it is the one open FATAL-adjacent finding this file still
   carries: `.GIT/config`'s remote URL, and any credential that lands in an
   ordinary indexed file. The name gate is *right* to admit those files — they
   are not secrets — and the credential inside is reached through the note
   window. M17 bounded that window at both ends; a printing policy is what would
   close it. **That is the only place where (d-print) is doing work the index
   cannot do.**
3. **A second line of defence for the day the name gate is wrong again.** It has
   been wrong eleven times. A printing policy does not fix admission, but it
   changes the consequence of a future miss from *a walkable oracle* to *a
   count with no text* — which is the difference between F55 and a MODERATE.

**The honest conclusion, and it is the one for the desk: the fork the founder
holds is not "printing policy or not". It is "what may be ADMITTED", and the
shape declaration this round shipped is a genuine third option on that fork — it
is strictly larger than a name list, strictly cheaper than a content test, it
required no new founder declaration, and it closed 17 more conventions than the
list did. It does not close the class and the file says so. What no shape
declaration can ever reach is a secret under a name nobody derived from anything
— `id_rsa`, `.npmrc`, `credentials.json` — and those are named in the file, held
by nothing, and still the founder's.**
