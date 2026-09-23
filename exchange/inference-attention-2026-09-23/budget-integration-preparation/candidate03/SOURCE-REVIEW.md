# SOURCE REVIEW — candidate03 (budget-integration-preparation)

**Door:** an independent door, Claude Fable 5.1 (`claude-fable-5-1`), spawned
2026-09-24 as a report-only sub-agent. I authored none of candidate03 and none of
candidate02. I did not author candidate02's `SOURCE-REVIEW.md` either; I read it
as the predecessor door's record and test candidate03's claims against it.

**Role:** report-only under THE LAWS. This file is the only file I write. Tip
verified before anything else: `git rev-parse --short HEAD` printed `1779ec0e`
(matches the commanded `1779ec0`). The subject is uncommitted (`?? .../candidate03/`
in `git status`).

**Method:** static only. Read, `sha256sum`/`shasum -a 256`, stdlib `ast`,
stdlib `difflib`/`diff`, stdlib `json`. No candidate or product module was
imported or executed; no test, docker, psql or network was run.

**Walls held:** nothing under `sheets/`, `exchange/founder-lane/`,
`exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`,
`~/Work/libration-campaign/build/`, `~/Work/Libration Docs`, `~/.codex/` was
opened, listed or hashed. Nothing in the sealed set was edited.

**Subject (as commanded):**

- `candidate03/pipeline.py` — expected sha256 `f78dea334b909ec2bbe6543372a316bd002d8351a23c95de2db749c6b00458d8`
- `candidate03/pipeline.py.patch` — expected sha256 prefix `852551e3`
- `candidate03/BINDINGS.json` — expected sha256 prefix `c445ae07`
- `candidate03/CHANGES.md` — the maker's claims, under test

Findings are appended below in the order found. Verdict is the last line.

---

**Tip movement during the review (disclosed, not concealed).** The entry gate
passed: at start `git rev-parse --short HEAD` printed `1779ec0e`. The tip then
moved **twice** under me, by other sessions sharing this worktree: first to
**`cdb9f95b`** — "exchange, evidence: three independent verdicts, the lens's cure
confirmation, the workstream map, and a correction to the Q13 fork" (5 files, 1,704
insertions: `evidence/maps/workstreams-2026-09-24.md`,
`exchange/FORK_Q13_2026-09-24.md`, `candidate02/SOURCE-REVIEW.md`, and two
`INSTRUMENT-REVIEW*` files under `exchange/inference-whole-pass-2026-09-23/`) — and
then to **`c99b29a5`** — "exchange: the one source12 dispatch11 rehearsal, run and
recorded, with its enabling review; the independent outcome audit follows" (8 files,
7,146 insertions, all under `exchange/inference-whole-pass-2026-09-23/candidate12/`
and a `precheck/` directory). Of those thirteen files I opened only
`candidate02/SOURCE-REVIEW.md`, which is part of my subject. `git ls-tree -r` of
this lane at `1779ec0e` and at `c99b29a5` is identical except that
`candidate02/SOURCE-REVIEW.md` became tracked (blob `d00ffd21…`) with **the same
bytes** (`d51df011…`) that candidate03's `predecessor_approval` pins and that I had
already read untracked. `candidate03/` is untracked at every tip. Every subject and
predecessor digest re-hashed after the second movement equals the one recorded
below. The working tree also gained untracked files from other sessions
(`evidence/maps/journeys-2026-09-24.md`,
`evidence/maps/worker-latency-analysis-2026-09-24.md`,
`…/candidate12/phase-rehearsal-v2/INDEPENDENT-OUTCOME-run01.md`), none opened and
none mine. **This review therefore binds to the bytes named by sha256, not to a
tip.** The accountable hand decides whether a mid-review tip movement voids it; I
did not stop, because the gate was an entry gate and the subject's bytes did not
move.

---

## 0. Rehash of the subject and of candidate02's files

All three commanded digests match:

| file | sha256 | bytes |
|---|---|---|
| `candidate03/pipeline.py` | `f78dea334b909ec2bbe6543372a316bd002d8351a23c95de2db749c6b00458d8` | 115,907 (2,142 lines) |
| `candidate03/pipeline.py.patch` | `852551e36943d0dcb85a287e0e861be1390fd72bceaf746d7eab8d1e02e7e599` | 1,199 |
| `candidate03/BINDINGS.json` | `c445ae07a8f4173d85f153eb243acc37920e0097ee756763c196434e42893d32` | 26,920 |
| `candidate03/CHANGES.md` | `8784e9a2ff8bda5643d7083ac359c373621818eb35de44cc298851e15eefcc5b` | 4,521 |

candidate02 (all ten files, `shasum -a 256`): `pipeline.py` `d53165b4…` (115,845
bytes, 2,140 lines) · `BINDINGS.json` `759a9129…` (27,530) · `SOURCE-REVIEW.md`
`d51df011…` (40,889) · `CHANGES.md` `a4a32a06…` (6,111) · `STATIC.json`
`ed145f92…` (1,365) · `captured_finalization.py` `00ef6a30…` (23,205) ·
`captured_finalization.py.patch` `961006f7…` (17,440) · `pipeline.py.patch`
`73ea5c17…` (6,978) · `worker.py` `5ea625bb…` (110,978) · `worker.py.patch`
`e3b0c442…` (0 bytes). These equal the digests candidate02's door recorded.

The lane's parent directory (the originally approved predecessor, eight files):
`pipeline.py` `4ceb234f…` (113,886) · `pipeline.py.patch` `4596c0f1…` ·
`BINDINGS.json` `4e7927c1…` · `worker.py` `5ea625bb…` · `worker.py.patch`
`3064026f…` · `captured_finalization.py` `406aa7e5…` ·
`captured_finalization.py.patch` `2d17a592…` · `STATIC.json` `fc9446f1…`.
`git diff --stat HEAD -- <lane>` is empty: every tracked file in the lane is at its
committed bytes; the only untracked path in the lane is `candidate03/`.

Both `pipeline.py` files: 0 CRLF, 0 tabs, trailing newline present.

---

## Findings (in order found)

### F1 — P3 — `candidate03/CHANGES.md` + `BINDINGS.json::predecessor_binding`: "two new provenance entries" — one is re-pointed, not new, and the `predecessor_*` keys now span two generations
- **Claim tested:** CHANGES.md: "The bindings file itself differs from candidate02's in
  only four places: `scope`; the `packages.spine.understand.pipeline` entry;
  `candidate_files`; two new provenance entries, `predecessor_binding` and
  `predecessor_approval`."
- **Evidence:** stdlib `json` key-by-key diff, candidate02 → candidate03: **18 leaf
  differences under exactly 5 top-level keys** — `scope` (changed),
  `proposed_product_modules` (one entry, `packages.spine.understand.pipeline`:
  path/bytes/sha256), `candidate_files` (2 entries changed, 4 removed — see F2),
  `predecessor_binding` (**changed**: from the lane parent's `BINDINGS.json`,
  24,177 bytes `4e7927c1…`, to `candidate02/BINDINGS.json`, 27,530 bytes
  `759a9129…`), and `predecessor_approval` (**added**:
  `candidate02/SOURCE-REVIEW.md`, 40,889 bytes `d51df011…`). So the **set** of
  touched places is exactly the maker's five (his four bullets name five keys), but
  `predecessor_binding` existed in candidate02's file and was re-pointed. The digest
  `4e7927c1` now occurs **0** times in candidate03's `BINDINGS.json`; it is
  recoverable only transitively (candidate02's pinned `BINDINGS.json` carries it).
  Meanwhile `predecessor_refusal` (unchanged → the lane parent's `SOURCE-REVIEW.md`,
  8,259 bytes `6d204d1f…`: the refusal of the **grand**-predecessor) and
  `historical_predecessor_metadata` (unchanged: the grand-predecessor's artifacts,
  e.g. its 5,204-byte `worker.py.patch` `3064026f…`) now sit beside
  `predecessor_binding`/`predecessor_approval`, which name **candidate02**.
- **Consequence:** a reader who trusts key names reads a predecessor that was both
  refused and approved; a reader who assumed "new" would look for a second lineage
  link that is not there. Nothing is lost — the paths in the same file disambiguate,
  and the chain candidate03 → candidate02 → parent holds by hash. Same species as
  candidate02's F1 (P3).
- **Cure:** one sentence in CHANGES.md ("`predecessor_binding` re-pointed from the
  original predecessor's binding `4e7927c1…` to candidate02's; `predecessor_refusal`
  and `historical_predecessor_metadata` still describe the original predecessor"), or
  rename `predecessor_refusal` → `original_refusal` and carry `4e7927c1…` under an
  `original_predecessor_binding` key.

### F2 — P3 — `candidate03/BINDINGS.json::candidate_files` no longer binds the maker's own `CHANGES.md`; no `STATIC.json` is shipped or bound
- **Evidence:** candidate02's `candidate_files` bound eight entries including its own
  `CHANGES.md` (`a4a32a06…`) and `STATIC.json` (`ed145f92…`). candidate03's binds
  four: `pipeline.py` and `pipeline.py.patch` (candidate03's) and
  `captured_finalization.py`, `worker.py` (candidate02's, by path, digests verified).
  `CHANGES.md`, `STATIC.json`, `captured_finalization.py.patch`, `worker.py.patch`
  were removed. Three of the four removals match files candidate03 does not ship;
  `CHANGES.md` (4,521 bytes, `8784e9a2…`) **is** shipped and is not bound.
- **Consequence:** the claims document under review is the one file in the packet that
  the packet's own bindings do not pin; a later edit to it would be invisible to a
  hash check of `BINDINGS.json`. (This file pins it, above.) The AST-delta claim
  ("exactly one change") rests on the patch and on this door's `ast` comparison, not
  on a maker-declared static record.
- **Cure:** add the `CHANGES.md` entry; state in CHANGES.md that no `STATIC.json` is
  shipped because the delta is one function (or ship one).

### F3 — P3 — `pipeline.py::reconcile_fictional_runtime`, claimant exit: the cure closes the acquisition window; the inherent marking-loop window remains, is shared with the originally approved predecessor, and is not named in CHANGES.md
- **Claim tested:** the retained source comment "First selected control propagates
  only after the bounded cleanup opportunity. Retained slots cannot replay it next
  beat." and CHANGES.md's F2 paragraph, which names only the control "raised while
  that contended lock was being acquired".
- **Evidence:** candidate02's F2 named **two** places — "a control raised at
  `with owner.lock:` … **or during the `for slot in observed_controls` loop**". The
  prescribed cure (the predecessor's two-line nesting) closes the first: an exception
  at or before `owner.active=False` now reaches the innermost `finally`, which marks
  every observed slot and raises the first selected control (Drive 2, rows I1–I2). It
  cannot close the second: an **asynchronous** control delivered inside the marking
  loop propagates instead of `control` and leaves the remaining slots unmarked, so
  their control is re-selected next beat (row I3); one delivered between the loop's
  end and `raise control` loses the first control but marks every slot, so no replay
  (row I4). Any structure that must mark before it raises has this window; the
  original predecessor (`../pipeline.py`, innermost `Try` **ast-identical** to
  candidate03's) carried it when it was approved.
  **Reachability in the product process:** the bound `worker.py`'s
  `_install_signal_handlers` (called by `main()`) sets `_STOPPING = True` and logs —
  it raises nothing; there is no `except KeyboardInterrupt`, no `sys.settrace`/
  `setprofile`, and no `PyThreadState_SetAsyncExc` in `worker.py`, `pipeline.py` or
  `captured_finalization.py`; CPython delivers signal handlers to the main thread
  only. So in the worker the window is **undeliverable**; it is reachable in a bare
  harness (default SIGINT handler) or by a trace injector — the same discriminator
  candidate02's door and the original refusal ("the established trace/profile
  mechanism") name.
  **A second shared residual, named for the record:** if the exception fires at or
  before the store (acquisition, or between `__enter__` and `owner.active=False`),
  `owner.active` stays `True` in candidate03 exactly as in candidate02 and the
  predecessor; every later beat in that process would then return `runtime_busy`
  and `_understand` would return `captured_backpressure`. The only exception that can
  fire there is an asynchronous control, after which the process is exiting; a
  harness that swallowed it and kept beating would be stuck until restart. Not
  introduced here; not deliverable in the worker.
- **Consequence:** none in the product process; in a harness, a lost or reordered
  control at beat/shutdown exit and a possible second delivery of one slot control.
  No durable state, custody or card outcome is touched.
- **Cure:** one sentence in CHANGES.md naming the marking-loop window as inherent,
  asynchronous-only and undeliverable in the worker (and, if wanted, "cannot replay"
  → "cannot replay under the worker's flag-setting handlers" in the comment).

### Noise (recorded, not counted)
- CHANGES.md: "the trace-based injector that `TEST-DRAFT-PLAN.md` item 8 plans" —
  item 8 ("Controls and cleanup") plans the *behaviour* (actual
  KeyboardInterrupt/SystemExit at body, owner-exit and close boundaries retain the
  first selected control); the *mechanism* is named by the original refusal
  (`../SOURCE-REVIEW.md`: "the established trace/profile mechanism") and by
  candidate02's door ("a trace-based injector"). Citation imprecise; the witness and
  its mechanism are both real.
- CHANGES.md cites "`SOURCE-REVIEW.md` F2" without a directory; from inside
  `candidate03/` the bare name now resolves to this file.
- CHANGES.md's "F10 … left as they are" concerns candidate02's `STATIC.json`, which
  candidate03 neither ships nor binds (F2 above).
- `raise control` in the innermost `finally` while an acquisition exception X is
  pending sets `control.__context__ = X` (CPython chains the new exception to the
  one being handled, overwriting any context the control carried from its original
  raise). Diagnostic only; on that path candidate02 lost the control entirely, so
  this is a strict gain.
- `slot.error` is always a `BaseException` instance (`_DurableSlot.error:
  BaseException | None = None`; the only assignment is `except BaseException as exc:
  slot.error=exc` in the launcher), so `raise control` cannot meet a non-exception.
  Pre-existing invariant, unchanged.
- Maker identity ("Claude Code (Opus 5.5)") and "under the founder's live command
  of 2026-09-24" — unverifiable statically.

---

## Drive 1 — patch reproduction and AST comparison

- **Patch:** `difflib.unified_diff(candidate02/pipeline.py → candidate03/pipeline.py,
  n=3)` with the patch's own repo-relative headers reproduces
  `candidate03/pipeline.py.patch` **byte-exactly** (both `852551e3…`). One hunk
  (`@@ -450,12 +450,14 @@`), 8 lines added, 6 removed. Applying the shipped patch
  with `patch -p0` to a scratchpad copy of `candidate02/pipeline.py` yields
  `f78dea33…` — candidate03's `pipeline.py`. "`pipeline.py.patch` is the whole delta"
  — **true**.
- **AST (Python 3.14.3 `ast`; equality of `ast.dump` per node, positions ignored; both
  files parsed by the same interpreter, so the equality is sound even though CI runs
  3.12):** 91 top-level statements in each file, same order; 31 module-level non-def
  statements identical; **66** named units (top-level `def`/`class` plus
  `Class.method`) in each, 0 only-in-one; **exactly one** differs:
  `reconcile_fictional_runtime`. Within it: arguments, decorators, return annotation
  identical; 9 body statements, 8 identical; `body[7]` (the outer `Try`) differs at
  **exactly one subtree**, `finalbody[0].finalbody` — candidate02 `[With, If]` →
  candidate03 `[Try(body=[With], finalbody=[If])]`. The outer `Try`'s body and its
  handler are identical; the middle `Try`'s body (the final checkpoint loop) is
  identical to candidate02's; candidate03's innermost `Try` is **ast-identical** to
  the original predecessor's `finalbody[0]` (`../pipeline.py`, the claimant exit).
  candidate02's `[With, If]` flattened equals candidate03's innermost
  `body + finalbody`. "Nothing else changed" — **true** for `pipeline.py`.

## Drive 2 — does the cure deliver candidate02's F2 guarantee?

Structure at the claimant exit (candidate03):

```
finally:                                   # outer Try's finally
    try:  <final checkpoint loop>          # middle Try (unchanged from candidate02)
    finally:
        try:  with owner.lock: owner.active=False     # innermost Try (= predecessor)
        finally:
            if control is not None:
                for slot in observed_controls: slot.control_observed=True
                raise control
```

Invariant used: `observed_controls` is non-empty only if `control` is set (the
append at the slot-selection site is followed by `if control is None: control=slot.error`,
and `control` is never reset), so the `if control is not None` gate never skips a
slot that needs marking.

Entry into the innermost `try` (what the middle `finally` leaves pending):

| entry | pending | `control` | result |
|---|---|---|---|
| E1 | none | None | store, nothing raised, `return fictional_recovery_status(runtime)` |
| E2 | none (body control swallowed by the handler) | set | store, mark all, `raise control` — the cure's main path, as before |
| E3 | ordinary E re-raised by the handler | None | store, `finally` does nothing, E continues |
| E4 | ordinary E | set by the middle loop (a later control) | store, mark (list empty), `raise control`, `control.__context__ = E` — a later control outranks an ordinary primary, the helper's `_preferred` rule |

Inside the innermost `try` (the F2 subject), with `control` set:

| row | exception fires… | lock | `owner.active` | propagates | slots marked | vs candidate02 |
|---|---|---|---|---|---|---|
| I1 | at or before acquisition (`LOAD_ATTR`/`__enter__`; contended `acquire` interrupted, or async at a bytecode boundary) | never held | stays True (shared residual) | **`control`** (`__context__`=X) | **all** | **cured** — candidate02 propagated X, marked none |
| I2 | after the store, at/before `__exit__` (async only) | released by the `with` exception path | False | **`control`** | **all** | cured (same mechanism) |
| I3 | inside the marking loop (async only) | released | False | Y, not `control` | partial | **same** — inherent; undeliverable in the worker (F3) |
| I4 | between loop end and `raise control` (async only) | released | False | Y, not `control` | all (no replay) | same |
| normal | — | released | False | `control` | all | same |

With `control` None the `finally` body is inert and behaviour is identical to
candidate02 on every row. **The lock is released on every path where `__enter__`
succeeded** — that is the `with` statement's contract, `_thread.lock.__exit__` is a C
call the eval loop cannot interrupt, and `release()` cannot raise on a held lock. No
path can raise from the release itself.

**Verdict on Drive 2:** the guarantee — first selected control propagates only after
the bounded cleanup opportunity; retained slots cannot replay it next beat — is
delivered on the acquisition path (the F2 finding) and on every path where the
exception is synchronous. The remaining window is I3/I4: asynchronous only, inherent
to marking-before-raising, ast-identical to the originally approved predecessor,
undeliverable in the product process (flag-setting handlers; signals reach the main
thread only; no other asynchronous-exception source in the bound sources). It does
not matter in the product process; it is the discriminator a trace injector exists
to exercise (F3).

## Drive 3 — any other behaviour changed?

| aspect | changed? | evidence |
|---|---|---|
| return value | no | `return fictional_recovery_status(runtime)` ast-identical; reached only on E1, exactly as before |
| exception chaining | no loss; one gain | on I1/I2 the control now carries X as `__context__` where candidate02 propagated X and lost the control; E3/E4 chaining unchanged |
| `owner.active` reset | unchanged | reset on every path where the store executes; the only paths where it does not (I1) are shared with candidate02 and the predecessor |
| lock release | unchanged | released whenever `__enter__` succeeded, on both normal and exception exits |
| checkpoint loop above | unchanged | the middle `Try`'s body is ast-identical to candidate02's |
| everything else in the module | unchanged | 65 of 66 named units and all 31 module-level statements ast-identical |

## Drive 4 — BINDINGS.json

- **Well-formed:** parses; **0 duplicate keys** (`object_pairs_hook`);
  `execution_enabled: false`; `requirements` unchanged (four items, the first being
  "Independent source review of this exact successor").
- **Key-by-key diff vs candidate02:** 18 leaf differences under 5 top-level keys — F1
  for the two provenance keys, F2 for `candidate_files`; `scope` and the
  `packages.spine.understand.pipeline` entry (`candidate03/pipeline.py`, 115,907,
  `f78dea33…`) as claimed. **No other key differs**; in particular the other 78
  `proposed_product_modules` entries, `source11_basis`, `source11_review`,
  `qualified_budget_*`, `Q5_schema`, `schema_recipe_reference`,
  `raw_visibility_design`, `historical_predecessor_metadata` and `predecessor_refusal`
  are byte-for-byte candidate02's.
- **Hash walk** (every dict carrying both `path` and `sha256`; each path filtered
  against the walls before opening): **108 pairs, 104 distinct paths, 108 verified
  (sha256 and declared `bytes`), 0 mismatched, 0 absent, 0 walled.** By destination:
  3 into `candidate03/` (`pipeline.py` twice, `pipeline.py.patch`), 6 into this lane's
  `candidate02/` (`worker.py` ×2, `captured_finalization.py` ×2, `BINDINGS.json`,
  `SOURCE-REVIEW.md`), 12 into the lane's parent directory (`predecessor_refusal`,
  `raw_visibility_design`, ten `historical_predecessor_metadata.artifacts`), 87
  elsewhere under `exchange/` and the two `driver_sources_read` paths. Where
  candidate02's door found those two psycopg files absent
  (`/private/tmp/libration-living-loop-runtime-a616srbn/venv/…`), they exist now and
  hash to the declared `f89cce45…` / `5dfacd2e…`; I did not investigate why.
- **"Every other product file is candidate02's, bound by path"** — true:
  `candidate_files` and `proposed_product_modules` bind
  `candidate02/captured_finalization.py` (`00ef6a30…`) and `candidate02/worker.py`
  (`5ea625bb…`).
- **"Builds on source11's bindings … source12 is not adopted"** — true, re-derived:
  against `BINDINGS-v11.json` `selected_product_modules` (76): 74 aliases identical,
  2 differing (`packages.spine.understand.pipeline`, `packages.spine.worker`), 3 new
  (`inference_attention_evidence`, `inference_budget_disposition`,
  `inference_captured_finalization`), 0 missing — candidate02's door's "5 differing".
  `inference_dispatch_composition` is still `candidate10/composition.py`
  (`360d0d2d…`), not source12's `candidate12/composition.py` (`4745a9ec…`).

## Drive 5 — CHANGES.md

- **F3 stated faithfully:** "during persistent debt on card A, an open-head card B
  without an owner is not landed by the worker, and new `received` cards are not
  started, until A's debt resolves" is candidate02's F3 consequence **verbatim**; the
  design quotation ("do not add an unbounded scan of all tenant cards") is the
  fragment that review quotes; the discriminator ("an open head without a retained
  owner while another card's debt is retained") matches the review's cure wording.
- **F8 stated faithfully:** effect, cost ("records that pass as a failure … routing
  step … skipped"), what holds ("no durable outcome is lost"; "the `finally`
  checkpoint lands the card in the remaining window") and the discriminator ("about
  100 ms before the deadline" for the review's "~100 ms") are the review's own
  substance; "its database timeouts" stands for
  `statement_timeout`/`lock_timeout`/`transaction_timeout`.
- **"Named … because candidate02's door asked"** — true: that verdict reads "The
  successor should carry the F2 cure and name F3/F8 in its limits before
  qualification." "None conditioned that door's approval" — true (its approval was
  unconditional with two P2 and eight P3 open; F1, F4–F10 listed correctly).
- **F2 paragraph:** "candidate02 had put the lock release and `raise control` in one
  block" — true (`[With, If]`); "the cure that door prescribed" — true (innermost
  `Try` ast-identical to the predecessor's). Narrower than F2's own window — F3 here.
- **Witness paragraph honest:** no witness is claimed; the test, its assertion and its
  requirement (candidate02 fails, candidate03 passes) are stated; "this cure is a
  reviewed source change, not a qualified behaviour" is the right status. The item-8
  citation is loose (noise).
- **Status:** "disabled and unqualified", "no runtime, integration or landing claim"
  — consistent with `execution_enabled: false`, no tests, no `.sql`, nothing outside
  `exchange/`.

---

## Accounting

**Could not verify (static door):** any runtime behaviour — no exception was raised,
no lock contended, no signal delivered; the reachability argument is from the bound
sources and CPython semantics (signal handlers run on the main thread; `with` calls
`__exit__` whenever `__enter__` returned; C calls are not interrupted by the eval
loop's pending-signal check), not from a run. The maker's identity and the
"founder's live command". Why the two venv driver files now exist. Whether the
accountable hand accepts a review across a moved tip (disclosed at the top).

**Corrected during the review:** (1) my first bucketing of bound paths matched
`/candidate02/` and `/candidate03/` as substrings and counted 10 and 4; the exact
lane prefixes give 6 and 3, which is what I report. (2) I first read
`candidate02/SOURCE-REVIEW.md` as untracked (it was, at `1779ec0e`); `git ls-tree
HEAD` then listed it, which is how I noticed the tip had moved — re-verified rather
than assumed.

**Numbers, with definitions:** files hashed by `shasum -a 256`: 22 (4 candidate03 +
10 candidate02 + 8 lane-parent). Patch: 1 hunk, +8/−6 lines, 1,199 bytes,
reproduced byte-exactly and applied cleanly. AST: 91 top-level statements per file;
66 named units per file (top-level `def`/`class` plus class methods); 1 differing
unit; 1 differing subtree. BINDINGS: 18 leaf differences / 5 top-level keys;
108 pairs / 104 distinct / 108 verified / 0 mismatched / 0 absent / 0 walled;
destinations 3 / 6 / 12 / 87. Source11: 76 modules; 74 identical / 2 differing /
3 new / 0 missing. Findings: **P0 0 / P1 0 / P2 0 / P3 3 (F1, F2, F3) / noise 6.**
CHANGES.md claims tested: 12 (patch-is-whole-delta; nothing-else-changed; four
places in BINDINGS; bound-by-path; F3 wording; F8 wording; door asked; none
conditioned; F2 description; cure-as-prescribed; witness-not-claimed;
source11/source12) — **11 true, 1 half-true** (F1: the set of touched keys is
complete, "new" is wrong for `predecessor_binding`).

**One file written:** this one. Post-review `git status` shows `candidate03/` as
the only lane path outside HEAD, and nothing of mine outside it.

## Verdict

The delta is exactly what is claimed: one function, one subtree, the predecessor's
own nesting restored ast-identically. It delivers candidate02's F2 guarantee on
the acquisition path and on every synchronous path; the only remaining window is
asynchronous, inherent to marking-before-raising, shared with the originally
approved predecessor and undeliverable in the worker. Return value, chaining,
`owner.active`, lock release and the checkpoint loop are otherwise unchanged. The
bindings pin candidate02's other product files by path and hash, every one of
108 pairs re-hashes, source11 is kept and source12 is not adopted. F3 and F8 are
carried in the review's own words and no witness is claimed. Open findings are
three P3 (a re-pointed key called "new", the unbound `CHANGES.md`, the unnamed
inherent window); none conditions this verdict. No P0, P1 or P2 is open.

This approval is of **disabled source for separately instrumented fictional
qualification only** — never runtime, integration or landing. The owed F2 witness
(candidate02's `pipeline.py` fails, candidate03's passes) stays owed.

APPROVED
