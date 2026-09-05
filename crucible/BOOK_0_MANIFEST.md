# BOOK 0 — THE MANIFEST

> ## ⚠ §4 IS WRITTEN ONLY BY `bash crucible/boot.sh --freeze`
>
> **Until the stamp, this file is a SHAPE, not a record.** A §4 header
> carrying a tip of zeroes means no freeze has happened. `bash
> crucible/boot.sh --freeze` writes §4 **mechanically, at the crucible tip**;
> `bash crucible/boot.sh --verify` re-checks it, both directions, and refuses
> aloud. Do not hand-edit the hash table; do not trust a hash in this file
> that `--verify` has not confirmed.
>
> **What IS load-bearing before the stamp:** the BIND LIST (§2) — which files
> are bound into the crucible at all — and the format (§1). Those are
> decisions, and they are reviewable today.

---

## §1 · FORMAT

One line per bound file. Tab-free, pipe-delimited, sorted by path, so the file
diffs cleanly and a human can eyeball it:

```
<sha256>  <bytes>  <path>
```

- **`sha256`** — lowercase hex, 64 chars, over the file's raw bytes.
  Computed by `shasum -a 256`.
- **`bytes`** — size in bytes. Redundant with the hash by design: a
  size mismatch is a faster, louder first signal than a hash mismatch, and it
  catches the `.pyc`-class staleness bug this repo has already paid for
  (CPython validates on `(mtime-seconds, size)`).
- **`path`** — repo-relative, POSIX separators. Files outside the repo (the
  vault) are **never** in this manifest; see §3.

The table is preceded by a **header block** carrying, each on its own line:

```
CRUCIBLE_TIP      <full 40-char sha of the frozen main tip>
GENERATED_AT      <ISO-8601 UTC, from the machine that generated it>
GENERATED_BY      <the command, verbatim>
FILE_COUNT        <n>
MANIFEST_SHA256   <sha256 of every line below this one, to the end of this block>
```

`MANIFEST_SHA256` is the self-check: `boot.sh` recomputes it before it
recomputes anything else, so a tampered manifest cannot verify itself.

**How `boot.sh` reads §2 (the machine-readable rule, so the writer and any
door derive the same list):** the first column of every table row in §2,
every backticked name in it; a bare name (no `/`) after the first in a cell
inherits that cell's directory; a row whose second column says *not yet
written* or *regenerates at freeze* is skipped only while its file is absent,
and the skip is said aloud; this file itself never has a row — a file cannot
carry its own hash — and is covered by `MANIFEST_SHA256` and by the tip.
§2.9's code trees have no rows: the tip sha binds them.

**Precedent, deliberately followed:** `exchange/sealed-lane/MANIFEST.sha256`
did exactly this for the 2026-07-28 exchange, and it was **re-verified 9/9 OK
before any report was read** — report-only was proven mechanically, not
promised (`DECISIONS.md` D-054).

---

## §2 · THE BIND LIST

*What is bound into the crucible. This is the reviewable decision in this
skeleton.*

### 2.1 · THE COVENANT AND THE CONSTITUTION

| path | why bound |
|---|---|
| `1_Vision.md` | the covenant. The philosophy pass attacks this. |
| `3_Engineering.md` | the constitution (traveling copy, E4.1). Carries §19/§21, E19.7, E16.7, the Card pin. |

### 2.2 · THE RATIFIED DESIGN AS LAW

| path | why bound |
|---|---|
| `ARCHITECTURE.md` | the mechanics spec. The architecture pass attacks this. |
| `GROUNDWORK.md` | the deliverable + §6 build path + §7d's 26 ratified Registry seeds + §7e's capacity model |
| `GROUNDWORK_VERIFICATION.md` | §8–§10, the verification ledgers. **Self-claims are docket items, never anchors.** |
| `DECISIONS.md` | D-001…D-087. The forks' primary source. |
| `FORKS.md` | F-001…F-006 with their founder dispositions |
| `FORK_INVENTORY.md` | the 2026-08-08 sweep's brief |
| `RESEARCH.md` | the evidence base under D-002…D-013 |

### 2.3 · THE FLOORS AND THE DRAFTS

| path | why bound |
|---|---|
| `exchange/MERGED_FLOORS_PROPOSAL.md` | **the ratified acceptance basis.** AC-1…AC-16. Pinned as `FLOORS_SHA256` in `evals/check_pins.py` — the acceptance basis cannot drift silently. |
| `exchange/MERGED_DRAFTS_PROPOSAL.md` | the ratified taxonomy v0 + ontology/expansion rules v0 + verification map v0 |
| `exchange/sealed-lane/DIRECTED_FLOORS.md` | AC-2's six lifecycle classes (the list a build brief once wrongly called absent — Book IV F-W22) |
| `exchange/founder-lane/DIRECTED_FLOORS.md` | the nine authorization mutations |
| `exchange/sealed-lane/EXAM1_INDEPENDENT.md`, `EXAM2_HORIZON.md` | **the previous foreign lineage's verdicts.** Bound so this pass can see what the last one found — and what it withstood. |
| `exchange/founder-lane/EXAM1_INDEPENDENT.md`, `EXAM2_HORIZON.md` | the founder's own lane |
| `exchange/sealed-lane/MANIFEST.sha256` | the precedent this manifest follows |

### 2.4 · THE DESIGN AND THE LOCKED CANDIDATE

| path | why bound |
|---|---|
| `design/console/DESIGN.md` | the console's law, incl. §10's map and **§11's register (A1…A45) — the founder's open-flag queue** |
| `design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html` | **the locked drawing.** Every "his drawing" citation in Books IV/V resolves here. |
| `design/console/variants/FINAL-the-quiet-cockpit.html` | the final draft the lock candidate came from |
| `design/console/THE_DESIGN_CHARGE.md` | his verbatim bar for the console |
| `design/console/THE_DEMO_STUDY.md` | the demo-as-reference study (reference, **never alibi**) |
| `CONSOLE_VISION.md` | the six human jobs |

### 2.5 · THE STATESPEC

| path | why bound |
|---|---|
| `specs/0001-h5-state-spec.spec.md` | H-5's spec, incl. its declared out-of-scope list — **which is a gap list** |
| `packages/spine/statespec/model.py` | the guarded actions, the tuple, the refinement map |
| `packages/spine/statespec/explore.py` | the bounded BFS explorer |
| `packages/spine/statespec/table.py` | the generator |
| `packages/spine/statespec/TRANSITIONS.generated.md` | **the authoritative enumeration. Prose defers to it. Never hand-edited.** |

### 2.6 · THE RATIFIED SHEETS

*Read the structural warning in Book IV §4 before citing any of these: **the
header is the ruling; the body is the pre-sitting ask.***

| path | cite minted |
|---|---|
| `A35_RATIFICATION.md` | `A35-RAT 2026-08-14` |
| `PROMPTS_RATIFICATION.md` | `A40-PROMPT-RAT 2026-08-14` + `2026-08-15` |
| `A43_PANEL_SENTENCES.md` | `A43-RAT 2026-08-15` |
| `A44_PANEL_SENTENCES_2.md` | `A44-RAT 2026-08-16` |
| `A45_NOTICE_TEMPLATES.md` | **not minted — this sheet has not returned** |

### 2.7 · THE CAMPAIGN RECORD

| path | why bound |
|---|---|
| `fix_plan.md` | **the restore point.** The banners are the raw record. Books IV and V are built from it. |
| `CAMPAIGN_CONTRACT.md` | hash-pinned; carries the START MANIFEST + the governed test-growth door |
| `evals/check_pins.py` | the enforcement root. `CONTRACT_SHA256`, `FLOORS_SHA256`, the Card and Vision pins. |
| `PACE_COUNCIL.md` | the measured basis under the pilot topology |
| `sheets/DEPLOY_COUNCIL.md`, `DEPLOY_RUNBOOK.md` | the deploy shape and **the unruled two-gate reading** — path amended 2026-09-02: both sheets live under `sheets/` (added there in `8a6a2fb`, never at the root); the bare second name inherits the first's directory by §1's reading rule; the freeze refused `BOUND PATH ABSENT` on the old row |
| `WIRE_GATE_CHECKLIST.md` | the founder's one-sitting wire gate |
| `REHEARSAL.md` | the live console walkthrough script |
| `CONFESSION_BRIEF.md` | the §5.6 trades brief |
| `CLAUDE.md`, `AGENTS.md` | the two doors. **AGENTS.md carries THE LAWS.** |
| `README.md` | the repo's own front door |

### 2.8 · THE BOOKS

| path | status |
|---|---|
| `crucible/BOOK_0_MANIFEST.md` | **this file** — regenerates at freeze |
| `crucible/BOOK_I_NORTH_STAR.md` | ⚠ **not yet written** — North Star + covenant, attackable as philosophy |
| `crucible/BOOK_II_THE_RATIFIED_DESIGN.md` | ⚠ ~~not yet written~~ written (marker amended 2026-09-02: the file exists at `c69d67b`, 133860 bytes; the earlier mark read not-yet-written) — the ratified design as law |
| `crucible/BOOK_III_WHAT_WAS_BUILT.md` | ⚠ **regenerates at freeze BY MEASUREMENT** — see §5 |
| `crucible/BOOK_IV_THE_FORKS.md` | ✅ written |
| `crucible/BOOK_V_THE_GAP_LIST.md` | ✅ written |
| `crucible/BOOK_VI_THE_BOUNDARIES.md` | ✅ written |
| `crucible/THE_FOUNDERS_LETTER.md` | ⚠ ~~not yet written~~ written (marker amended 2026-09-03: entered on his word, ruling 29 — the interview's answers verbatim, assembled and marked) — comes by INTERVIEW (D-087a): his answers verbatim, assembled and marked, returned for his hand before it enters the book |
| `crucible/boot.sh` | regenerates at freeze |

### 2.9 · THE CODE — bound by TREE, not by file

The `packages/`, `db/`, `web/`, and `evals/` trees are **not enumerated
file-by-file** in this manifest. They are bound by the **CRUCIBLE_TIP sha**,
which covers them exactly and cannot drift.

**Reason, stated rather than assumed:** an enumerated code manifest would go
stale on the first cure and would then have to be regenerated inside the pass —
turning the integrity check into a formality. The tip sha is the stronger
binding and the cheaper one. **Book III measures the tree; the manifest pins
the commit.**

---

## §3 · WHAT IS NOT BOUND, AND WHY

- **The vault (`~/Work/Libration Docs`).** Readable in full per D-053; **never
  copied, never hashed into this repo, never quoted.** Book VI §1.3 is the
  whole law. A vault file in this manifest would be a reproduction-wall breach
  by itself.
- **Sister repos** (`Libration Website`, `Libration Continuity AI Demo`,
  `Libration Design System`). Read-only references; cited by path, not bound.
- **`node_modules/`, `__pycache__/`, `.git/`, build output.** Derived.
- **`crucible/DOSSIER/`.** The pass writes it; it cannot be pinned before it
  exists.

---

## §4 · THE HASH TABLE

> **Written only by `bash crucible/boot.sh --freeze`, at the crucible tip;
> checked by `bash crucible/boot.sh --verify`. A tip of zeroes means
> unstamped.**

```
CRUCIBLE_TIP      0000000000000000000000000000000000000000
GENERATED_AT      0000-00-00T00:00:00Z
GENERATED_BY      crucible/boot.sh (skeleton — never run)
FILE_COUNT        0
MANIFEST_SHA256   0000000000000000000000000000000000000000000000000000000000000000

0000000000000000000000000000000000000000000000000000000000000000       0  1_Vision.md
0000000000000000000000000000000000000000000000000000000000000000       0  3_Engineering.md
0000000000000000000000000000000000000000000000000000000000000000       0  ARCHITECTURE.md
…
```

---

## §5 · WHAT BOOK III'S REGENERATION MUST MEASURE

*Book III is "what was actually built, measured from the tree never memory"
(D-087). It regenerates mechanically at the freeze. This section is its
specification — the measurements it must take, so no hand writes a number from
recollection.*

**Every item below is a COUNT or a LIST derived by a command. None is a
narrative claim.**

### 5.1 · The tree

| measurement | how |
|---|---|
| Migration count + the last migration's number and name | `ls db/migrations/ \| wc -l`; `ls db/migrations/ \| tail -1` |
| Table count, per schema | catalog query via the apply harness |
| Access-matrix surface count + the granted-cell list | `test_access_matrix.py`'s own pins |
| Governed FK edges + internal RI triggers | `test_tenant_coherence.py`'s pins (with their movement record) |
| Python modules under `packages/spine/`, by package | `find packages/spine -name '*.py' \| grep -v tests` |
| `web/src` component + test file inventory | `find web/src -name '*.tsx'` |

### 5.2 · The witnesses

| measurement | how | known trap |
|---|---|---|
| Test **files** | `ls packages/spine/tests/test*.py \| wc -l` | — |
| Test **functions** | AST count of `def test_` | **1,479 by this count vs 968 by the runner's own claim (`run_evals.py:56-59`). Book III must report BOTH and name the reconciliation as unmade.** |
| Vitest suites | `find web/src -name '*.test.tsx'` | **none of them run in CI** (Book V, V-O02) |
| Runtime-bound tests | **not measurable from source** — `setattr`/`type()` bindings are invisible to any scan (`statespec_shards.py:181-183`). **State the ceiling; do not report a number as total.** |
| Sabotage/mutation counts, per arc | from `fix_plan.md`'s own banners | these are historical claims, not live measurements — **cite as claims** |

### 5.3 · The gate

| measurement | how |
|---|---|
| The three live gates + their commands | `evals/run_evals.py` `GATES` |
| The six unwired `GATE_CHECKS` placeholders, by name | `run_evals.py:82-90` |
| `CASES` length | `run_evals.py:97-99` — **currently 0** |
| Shard count, cap, and the measured wall-clock | `statespec_shards.py` |
| **The last green oracle run: its sha, its RESULT line, its date** | pasted from the log, never asserted |
| **CI's last successful run** | `gh run list` — **currently none since Aug-14 (billing)** |

### 5.4 · The record

| measurement | how |
|---|---|
| Event literals in the closed taxonomy, and how many have a producer | migration scan + `grep` for staging sites |
| Lexicon map: total keys / null keys | `web/src/lexicon.ts` — **107 / 81 at last measure** — *(corrected 2026-08-29, ratified, BOOK DELTAS 3: the path was WRONG — the file is `web/src/console/lexicon.ts`, never `web/src/lexicon.ts` — and the count is **113 / 87** at 0122's landing)* |
| Statespec: states, transitions | `TRANSITIONS.generated.md`, regenerated by its own command |
| Corpus: cases on disk / counted against 824 / zero strata | `test_corpus.py` pins — **62 / 47 / 36 at last measure** — *(corrected 2026-08-29, ratified: **62 / 48 / >30** at the pin — the zero-stratum floor is an `assertGreater(…, 30)`, not a pinned count — and D-084's stricter accounting is **62 authored / 40 counting**)* |
| Notice templates: rows, and how many are `FOUNDER_RATIFIED` | migration 0103 — **7 rows, 0 ratified** — *(corrected 2026-08-29, ratified: 0103's seven are still 0 ratified, and 0104 and 0106 each add seven `FOUNDER_RATIFIED` rows — the store holds **21 rows across three releases, 14 ratified**; see Book II §8.3 and Book V V-F10)* |
| Ratified sheets: rows ruled, rows open | the sheets' headers |

### 5.5 · The rule Book III must obey

**Measured from the tree, never from memory, and never from `fix_plan.md`.**
`fix_plan.md` is the *record of what was claimed*; Book III is the *measurement
of what is*. Where they disagree, Book III reports both and names the
disagreement — that disagreement is itself one of the most valuable things the
crucible could be handed.

**And Book III states its own ceilings.** Three are already known and must
appear: runtime-bound tests are unmeasurable from source · the two test counts
do not reconcile · the code tree is bound by sha, not enumerated.
