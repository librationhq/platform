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
CRUCIBLE_TIP      08dd6252b91221e1bf3d869c32a9caad0a805a5d
GENERATED_AT      2026-09-12T15:22:42Z
GENERATED_BY      crucible/boot.sh --freeze
FILE_COUNT        52
MANIFEST_SHA256   babea68544317104fe534d03ad404003ce9677595953c919e6d89293c9ad911c

19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0   23385  1_Vision.md
b7fdd1ac58d6ebc8caf792dcdcd9dddd091df8b202f398f457864c931f5fc2ea  258217  3_Engineering.md
52cb57a8663763568041b3df3d968678246234b55ab010c58f35c5d13dcf8335   26993  A35_RATIFICATION.md
5ca0fa2c83bf6578bdac61b8abe1fc5734d3b6a31d397abe229461b3f5eac2c8   40035  A43_PANEL_SENTENCES.md
be4a11691ed9c8d09932f234213b56802fa685393f9a504a8a653aa73403be08   54400  A44_PANEL_SENTENCES_2.md
a0639fc30a2be35053bcd6a93479ddcac19458de59ca4ca2b02ea341d69970f4   34447  A45_NOTICE_TEMPLATES.md
748c80394a29858517ecccbdb2aab5734f4ea0045ed8f4ef5f545700a744f0c5   16222  AGENTS.md
8131b94d38f838b19c30531cc3f1caf72107cad33f5b13b4201af6c97984215f  154219  ARCHITECTURE.md
da40bbda9a43cdafac4cb6e9d34cf81df8fd77bcf2a83a45d1a1c3dacee08bf9   18377  CAMPAIGN_CONTRACT.md
6f3ab80098b00b427f0adc4a06549dd3659ef21f3458a572b267afa6fb477d3a   16131  CLAUDE.md
48ad2c3bf7109c93943f8b12580cc48217c14e45f5405eb182a3887059489899    6701  CONFESSION_BRIEF.md
d11359238a42a9b3546760bc6c367dc44d2cb7aa3eb5e58f3a0f0a9a21686f01    6410  CONSOLE_VISION.md
e47d25ddf098df9e5b9736665334274bf7188e59c59f4ba6af91418e56e2449b  293760  DECISIONS.md
50d68c681768c0ffbc88afa7cbba36ec03d091bc4adca9b047ba11ba31280108   39985  FORKS.md
15dff545b7f1ab54f6217a828f3bce315ca581244f0e343ce2aab5809bbdb8ab    7771  FORK_INVENTORY.md
85f844190a960897a0473076defbafb40bd08f68922bb795c022a6aaecac117c   65621  GROUNDWORK.md
261e7337804352a8390dd017c5521f4636dd5f0b4ef936971f6f9dd8e748e96e   99797  GROUNDWORK_VERIFICATION.md
b7470f922142ac52bd9cb7a8a8a5ef5d25f073e14cd5774e10096d7624a4ba2d   16502  PACE_COUNCIL.md
30c8e3b84e168e6d8524afb36372c68395471d2a23682b295b825db04d429c87   83918  PROMPTS_RATIFICATION.md
b0dea3193a71fca9d57f590cff0ff7d3e1952b13e693201186ad5b019cd375f9    3413  README.md
4a8555401b7f6bb076935606752bdc3fe33b84d836e4127f62a8bc0ec00bdb29   36744  REHEARSAL.md
cb6f81e009ec76e159d0bbf5e6900bcf7d91d38031c1f84d69f3ee7be3445d3e   59693  RESEARCH.md
6d6613bb0715af173da1d71542c30b136f736aa8f861b3f7fae27f1d481d3419   12779  WIRE_GATE_CHECKLIST.md
0d7b41d6789f08d7691061f50b0bf4ae12f6e49c50a2e0cbf1e6b4da87b20c24  133860  crucible/BOOK_II_THE_RATIFIED_DESIGN.md
9f337226831505c2fd2f2c9bae95e41899b8be26d6a099cba7b40e9e0ef953c3  115170  crucible/BOOK_IV_THE_FORKS.md
460d8475a38959562e955baf040a55bcd87b40d01df89bcb1f9f99077cc74470   32895  crucible/BOOK_VI_THE_BOUNDARIES.md
1b3cd6d68c02d3e6d479be0de9bc5461a53e5c2afa11e4346c3ea209dc617999  103479  crucible/BOOK_V_THE_GAP_LIST.md
5c4b2755424ee8b3bf6e84214e044152ce58acb3953e078396b6fdbb99948c4a   24070  crucible/THE_FOUNDERS_LETTER.md
d6563160471b28f47ffc7c07885f169b0dc019c77790881188b5a5fa66d735db   41509  crucible/boot.sh
f6d57480111ea26b469a2a6f5be7078471132288bb114ad0802b6a3574681185  179230  design/console/DESIGN.md
f8202503efce70cde789462dc1d7a3ea4ac3b80394e82aa5940219d1a049befd    4091  design/console/THE_DEMO_STUDY.md
5c808812ea23e38dd4400976140c63538eeefed3d392697cfbd4c16daa268767    5752  design/console/THE_DESIGN_CHARGE.md
6c148f510db82681fae9cbe994bf0c187225bef21bdda5fdcc175f2d93d69d5a   21724  design/console/variants/FINAL-the-quiet-cockpit.html
e493c7e2617d2c3ab46274fd453360322917e09f563016e43a8981990c64c86d   34475  design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html
9d6764ac88e497425f2a2770a6fc0aa3e0e1b105c08d263b5e47e783e837f8bc   16396  evals/check_pins.py
2ff94bf2c3304c4dbcf6f3e8823696abde0fb4b3a21312ccbf6a0342cfa4d63e   21681  exchange/MERGED_DRAFTS_PROPOSAL.md
7b3892ba160d2e33f5ebed7e05d8e1997b4c594f5b4ba8c45a518cfa64403532   17221  exchange/MERGED_FLOORS_PROPOSAL.md
b5035245ec6982417071fe4dfdda6ba014edf97807cbfe6e7081c58bade32f03   25589  exchange/founder-lane/DIRECTED_FLOORS.md
2bd11ca777d143729ec5f2193a8711886083e5b9871cf8e854fe9f353065dc68   19638  exchange/founder-lane/EXAM1_INDEPENDENT.md
68450aa278689903a2796fa02555c5cc5e7b0758000ab7e5b876e965155c682b   19824  exchange/founder-lane/EXAM2_HORIZON.md
6d8af7560782b2526b12e03bd9267603a802ed933a7c58017d57367112722598   34530  exchange/sealed-lane/DIRECTED_FLOORS.md
a8c5048e682584aec6c1e494f5640687c7384d4c277ce73b93eb5ea3e16aac9f   61661  exchange/sealed-lane/EXAM1_INDEPENDENT.md
f5f7569339df39c0134fe2276dafb261819242bab1b43776190b55be4c7460c7   50598  exchange/sealed-lane/EXAM2_HORIZON.md
f470fd8acf0274f89878b8809a242d1a29a26192dffb5ee879b82f4a4aa8470d     712  exchange/sealed-lane/MANIFEST.sha256
ebc2729f36907cf7a4b953be716906b703a6e1a1850887b55fd7538bc65b31a9  1500523  fix_plan.md
ed04689046fe793f7a6b15769cd621afe22017a13c71c51e63c36a9bf5cb820c   10134  packages/spine/statespec/TRANSITIONS.generated.md
2f84aecb469ecc70cd4d80b9fa3813ce97169b3cf8b639d1d52cf0ad21b9787c    7329  packages/spine/statespec/explore.py
73ac43e65480e19d0a848cf74c8483bc8e898ef5aa2248a8a0592e4f17108742   41865  packages/spine/statespec/model.py
9023de8a70911c28520be419f39bc8e970029fec7b118e85df61341e923c18d4    2500  packages/spine/statespec/table.py
94549b2c99ca3d6e0276c7414c36e02135a9f6dc9dbd392b7b8ade10450bea93   30135  sheets/DEPLOY_COUNCIL.md
964735dc73ab127fb77613be682291162f38f062e8a81eac18ca4eabb61521ad   27701  sheets/DEPLOY_RUNBOOK.md
804d2c4b2dde53dff97da55d47f2597407044c66b9d8eb1ebb0cc97bc26f8661    4141  specs/0001-h5-state-spec.spec.md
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
