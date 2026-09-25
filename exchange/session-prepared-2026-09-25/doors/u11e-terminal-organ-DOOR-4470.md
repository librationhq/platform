# DOOR 4470 — U11e, the terminal organ (D-7): the walking skeleton's ending

- **Door:** worker 4470, Claude Opus 5.5. Checker only. I built none of this and spawned no agents.
- **Tip pinned:** `claude/u11e-terminal-organ-4467` at `701a7d00d84a79e151f9d5993ea84d277875a765`. It is one commit over `11a5981f` (N1c). Three files changed: `packages/spine/worker.py` (+172/−3), `packages/spine/tests/test_living_loop.py` (+201), and the new `packages/spine/tests/test_terminal_organ.py` (+176).
- **Worktree state:** `/Users/deepankerseth/Work/.libration-platform-worktrees/u11e-4467`. `git status --porcelain` was empty at the start, after every sabotage restore, and at the end. HEAD is still `701a7d00`.
- **Design read:** `evidence/maps/skeleton-critical-path-2026-09-24.md` §D-7 (:945-962) and §D-8 (:964-977). Statespec: `statespec/model.py:151-172` and `:296-309`. Engine: `route/apply.py:60-80` and `:80-266`.
- **Scripts and logs:** my own drives are in `scratchpad/doors/d4470/`: `drive.py`, `drive2.py`, `boot.py`, `sab_drive.py`, the `sab3*_detail.py` scripts, and every `*.out` and `*.log`. All runs used fictional campuses, the local `openssl` test authority, and a socket tripwire. The tripwire recorded **0** network attempts.

**Verdict:** there are no blocking findings. The ending works. A card reaches `resolved` only on a GREEN verdict. The row-level guards match the model clause by clause. The CA seam refuses an unreadable authority before any connection is made. Every statement carries its tenant. The route export verifies GREEN in the standalone verifier running as a subprocess.

One advisory (A1) is close to the line and is argued in full below. The design's tamper negative holds only for another card's checkpoint. It does not hold for the finalizing card's own checkpoint, because the organ re-anchors that card before it verifies.

---

## 1 · The guard from rows against the model

**How the model defines the two guards:**
- `resolve_pending_proof` (`model.py:296-304`) requires: base `ACTIVE`, resolve `VERIFIED_RESOLVED`, protect `PROTECT_COMPLETE`, `not live_notice`, and `not stale_pending`. It has **no** overlay clause and **no** `obligations_met` clause.
- `seal_proof` (`:306-309`) requires base `RESOLVED_PENDING_PROOF` and `terminals_unblocked` (`:161-172`). That means: overlay not in `OVERLAY_LIVE`, `obligations_met`, `not live_notice`, and `not stale_pending`. The code gates "the sealed export" itself before the guard (`worker.py:1237`, `if not verdict.ok`).

**Which row answers each clause.** Everything below is read inside one transaction, after `SELECT base, resolve, protect, stale_pending FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR UPDATE` (`worker.py:1153-1155`).

| Clause | Row read | Counter-case I drove (own tenant each, `drive.out`) | Result |
|---|---|---|---|
| base / resolve / protect | the locked card row (`:1153-1156`). The DB CHECK `resolved_requires_verified` (0003:73-75) backs it | control | `{"held": [], "resolved": 1}` → `resolved`. Checkpoints went 1 → 3 → 3 |
| not live_notice (entry) | `read_holds` notices `state = ANY(_IN_FLIGHT)` (`holds.py`, derived from `NOTICE_IN_FLIGHT`) | an in-flight notice in state `approved`, `dispatching`, or `notice_active` (each with a real approval row) | all three held: `{"card_id": …, "detail": "resolve_pending_proof", "layer": "guard"}`. Base stays `active`. No checkpoint added (`[1, 1, 1]`). No `card.proof_finalized` |
| resting draft is not in flight | same | notice `draft` | resolves, which is correct per the model |
| not stale_pending: column | locked row `stale_pending` | column true, no task | held `guard`/`resolve_pending_proof`. Base `active` |
| not stale_pending: open clock, column clear | `read_holds` `escalation_tasks … resolved_at IS NULL`, ORed in at `:1164` | task open, column false | held `guard`/`resolve_pending_proof`. Base `active` |
| obligations_met (seal only) | `read_holds` `audiences … status = 'unserved'` | an `unserved` audience | the card **enters** `resolved_pending_proof` (lawful: the model's entry guard has no such clause), then holds `guard`/`seal_proof` on every beat. `served` resolves |
| overlay not live (seal only) | `read_holds` `SELECT overlay` | `engaged` and `contact_attempted` | enters pending, which the model allows ("rides beneath a live overlay exactly as its first entry did", `model.py:328-331`), then holds `guard`/`seal_proof`. `handoff_confirmed` resolves |
| seal guard on an already-pending card | the same reads under the lock | pending with: live notice / unserved / open task (column clear) / stale column / engaged overlay | all five held `guard`/`seal_proof`. `resolved` never written. `P_control` resolves |

- **On "nothing must move":** it holds for every clause in the entry guard. For the unserved-audience and live-overlay cases the card does move to `resolved_pending_proof`, and that is what `model.py` says, not a defect. The brief's expectation is stricter than the model. I judged against the model.
- **Is the claim exact?** Yes, for these two guards. No axis comes from the engine's fiction:
  - `protect` is the real column: `Protect(protect)` from the locked row (`:1159`).
  - `prior_terminal` keeps its default, and neither guard reads it.
  - `audiences` and `notices` are filtered to the rows that hold (`:1161-1163`). That is exact for `obligations_met` and `live_notice`, but it is not a faithful tuple: `NoticeObj.audience` points into unfiltered slot numbers. Neither guard dereferences it. See advisory A9.
- **The engine refuses these moves, measured:** `_guard_and_effect('resolve_pending_proof','active','verified_resolved')` → `ValueError: the statespec forbids 'resolve_pending_proof' from 'active' (resolve 'verified_resolved')`. `_guard_and_effect('seal_proof','active','verified_resolved')` → the same refusal (this is the maker's sabotage 2). The CAS is therefore necessary.
- **The compare-and-swap outside `commit_action` is advisory, not behaviour:**
  - It is the same shape door 4450 accepted for U11d's `complete_protect`: an INTERNAL, sealless move.
  - I measured that it stages nothing. The gate card carried exactly 2 events: `understand.pipeline_completed` and `card.proof_finalized`.
  - It runs under the card's `FOR UPDATE` lock in one transaction, and `resolved_requires_verified` backs resolve and protect.
  - Residuals (see A9): `rowcount` is not asserted, which is harmless under the lock. The notice, audience and task rows are read by separate SELECTs, not inside the UPDATE, and not every writer of those rows takes the card lock. The `seal_proof` re-read under the lock is the backstop for `resolved`. Nothing backs `resolved_pending_proof` (outside finding 5).

## 2 · The proof leg (my database, T1 so the route serves it; `drive.out`)

- **The ending beat:** `{"held": [], "resolved": 1}`, base `resolved`. The in-tree verdict was `ok=True … 2 anchored card(s); all 2 events covered and verified (HEAD NOT PINNED …)`. The terminal does not pin the head, which is correct because pinning would be self-referential.
- **The payload:** `{"checkpoint_id": "755c387c-…", "export_sha256": "eac9fd58…3d58"}` with actor `["system_job", "worker.terminal"]`.
  - The sha256 of the file `write_export` actually wrote, captured by wrapping it, is `eac9fd58…3d58`. **It matches.**
  - I also reproduced it **from the store alone**: `export_card` now, minus the 1 later event, its leaf, and the 1 later checkpoint, then `write_export`. That gives the same sha, `matches: true`. This depends on heap order; see A2.
- **The finalization is folded and covered:** 1 `card_merkle` leaf for the `card.proof_finalized` event, **1 checkpoint over the card's final root**, the payload's checkpoint exists, and final seq 3 = head seq 3.
- **Standalone verifier as a subprocess over the ROUTE export** (`GET /api/console/cards/{id}/export` → file, `--ca` local CA, `--head 3:<hex>`), rc 0, verbatim:
  `GREEN: 2 anchored card(s); all 3 events covered and verified against your CA bundle(s) (head pinned and reached)`
  - The same file checked against *another* authority's CA: `RED [timestamp]: card c25b0744-… — the RFC-3161 token does not verify over the root+range digest against your CA bundle(s), by either path`.
- **Route bytes differ from `write_export` bytes, and the verifier does not care.** The route returned 15,653 bytes of compact JSON (`{"events":[{"event_id":…`). `write_export` produced 16,301 bytes (`{\n  "card_merkle": [\n …`). The bytes are not identical, the parsed JSON is equal, and the verifier gives the same GREEN line over both. This confirms outside finding (4): `console_api.py:1398` and `:1427-1428` overstate.
- **Tamper legs** (each on its own campus; the insert-only trigger is back to `tgenabled = 'A'` afterwards):
  - Flipped byte in the **bystander's** token → held `timestamp` twice, naming the bystander. Base `resolved_pending_proof`. `card.proof_finalized` count 0. **Holds.**
  - Flipped byte in the **bystander's** root → held `merkle` (`no checkpoint whose root_hash is this card's Merkle root`). **Holds.**
  - Flipped byte in the **finalizing card's own** token → before the beat, the export is `RED [timestamp]` in both verifiers. The beat returns `{"held": [], "resolved": 1}`, base `resolved`. Afterwards both verifiers say GREEN (`drive2.out` `own_tamper`). **Does not hold.**
  - The **own root** flipped → before: `RED [merkle]`. After: `resolved`, GREEN. **Does not hold.** See A1.

## 3 · The CA and the boot (`boot.out`, driven through `main(["--once"])` with `run_forever`, `_connect` and `psycopg.connect` counted)

- **Both variables unset:** `ca_kwarg: null`. The terminal is `{"unconfigured": "sign + trusted_ca_pem (the anchor, and the authority the export is verified against)"}`. The gate card stays `active`.
- **`SPINE_TSA_CA` set with no signer:** the CA bytes flow through, but the terminal is still `unconfigured` and the card stays `active`. No boot line names the terminal (A5).
- **`SPINE_LOCAL_TSA_DIR` alone:** the printed line, verbatim: `worker: SPINE_TSA_CA unset — the terminal verifies against the local authority's own <dir>/ca.crt`. The CA bytes equal `run_forever`'s `trusted_ca_pem`, and **the one beat resolved the gate card** (`terminal: {"resolved": 1, "held": []}`), so the CA flows main → run_forever → beat. An empty `SPINE_TSA_CA=""` falls back to the same default.
- **Unreadable authority → `SystemExit` before any connection.** Each of these gave `connect_calls: 0`, `psycopg_connect_calls: 0`, `run_forever_calls: 0`:
  - missing file (`FileNotFoundError`)
  - missing file with a local dir set
  - a directory (`IsADirectoryError`)
  - mode 000 (`PermissionError`)
  - Example message: `worker: the terminal's authority '…/absent/ca.crt' cannot be read (FileNotFoundError) — a worker told to verify refuses to run without it`.
  - A local dir with its `ca.crt` removed is refused earlier, by the signer's trial sign (`CalledProcessError`), also with 0 connections.
- **A readable file that is not a certificate boots.** The terminal then holds every pending card at `timestamp` on every beat (A5).
- **Pinned boot literals are byte-identical.** `test_worker_seams.py:223` (`worker: anchoring unconfigured — no {VAR}`) and `test_living_loop.py:1656-1657` (`wires unconfigured — sms (no provider), email (no provider)`) appear verbatim in my boot output. The diff removes no print line: its only `-` lines in `worker.py` are an import, the `beat` signature line, and the `run_forever` call. The new line and the new `SystemExit` sentence are pinned by no test (A5).

## 4 · Security and tenancy

- **Tenant predicates.** I traced `_terminal` with a recording cursor on a two-card campus that resolved 2 cards: 68 statements, 23 unique. **Every one carries `tenant_id` except `SELECT spine.current_tenant()`**, which is the session assertion. In order:
  - the selection (`… WHERE tenant_id = %s AND base IN (…) … ORDER BY created_at, card_id`)
  - the lock (`… FOR UPDATE`)
  - `read_holds`' four reads: overlay, unserved audiences, in-flight notices, open tasks
  - **the CAS** `UPDATE spine.cards SET base = %s WHERE tenant_id = %s AND card_id = %s AND base = %s`
  - the fold's `chain_state` insert, lock and update, its staging read, event insert and staging mark
  - `checkpoint_card`'s event read, leaf insert and checkpoint insert
  - `export_card`'s events, `card_merkle` and checkpoints reads
  - `commit_action`'s UPDATE and staging INSERT
  - `_seal`'s `_unanchored_cards` read
- **Actor:** `card.proof_finalized` carries `system_job` / `worker.terminal` (twice).
- **No seal for the INTERNAL move:** the gate card had exactly 2 events after resolution.
- **The temp export is removed:** the file and its directory are gone after the beat (`tmp_removed: true`).
- **No network:** the socket tripwire saw 0 attempts. `openssl ts -verify` has no `-url`.
- **Fixtures:** the diff adds no contact data. The ending's report uses the existing `wren@example.edu` helper and seat handle `dean-rivera`.

## 5 · Tests (worktree root, `SPINE_TEST_WORKER=4470`, both TSA variables unset, one module per process, `PYTHONDONTWRITEBYTECODE=1`)

| Module | Result |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 16.222s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 23.514s` / `OK` |
| `test_worker_seams` | `Ran 9 tests in 16.545s` / `OK` |
| `test_proof_export` | `Ran 1 test in 15.638s` / `OK` |
| `test_proof_verify` | `Ran 9 tests in 16.440s` / `OK` |
| `test_third_party_verifier` | `Ran 10 tests in 16.233s` / `OK` |
| `test_send_worker` | `Ran 17 tests in 16.405s` / `OK` |
| `test_verification` | `Ran 19 tests in 17.178s` / `OK` |
| `test_walk_join` | `Ran 1 test in 16.175s` / `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 17.069s` / `OK` |
| `test_terminal_organ` | `Ran 2 tests in 16.043s` / `OK` |
| `test_living_loop` (last) | `Ran 19 tests in 27.232s` / `OK` (19 methods, 19 ran) |

**Sabotages**, each applied in place and restored with `git checkout -- packages/spine/worker.py`; `git status --porcelain` was empty after each.

- **S1, seal on any export** (`if not verdict.ok:` → `if False:`): `FAIL: test_a_FLIPPED_BYTE_in_a_stored_token_HOLDS_the_card_and_NAMES_the_layer` — `AssertionError: 1 != 0` — `Ran 2 tests in 16.152s` / `FAILED (failures=1)`. **Red.**
- **S3, the stale check dropped** (`stale_pending=False`): `FAIL: test_an_OPEN_CLOCK_keeps_the_card_ACTIVE_until_a_human_answers_it` — `AssertionError: {'res[77 chars]r': 'seal', 'detail': 'CheckViolation: new row[279 chars].'}]} != {…'guard', 'detail': 'resolve_pending_proof'}]}` — `Ran 2 tests in 16.142s` / `FAILED (failures=1)`. **Red.** The full detail, driven: `CheckViolation: new row for relation "cards" violates check constraint "stale_blocks_terminals"`, and the card is left at `resolved_pending_proof` with the clock open. That confirms the maker's claim and outside finding (5).
- **My own sabotages, to locate witness gaps (A4):**
  - **S3b**, only the task half dropped (`stale_pending=stale`): `Ran 2 tests in 16.197s` / `OK`. Driven: a card with an open task and the column clear goes to `{"resolved": 1}`, base `resolved`, and no CHECK sees it.
  - **S4**, the `seal_proof` row guard disabled: `test_terminal_organ` gives `Ran 2 tests in 15.934s` / `OK`, and `test_living_loop` gives `Ran 19 tests in 27.448s` / `OK`. Driven: a pending card with an `approved` notice goes to `{"resolved": 1}`, base `resolved`, notice `approved`.
  - **S5**, the in-flight notice read dropped (`notices=()`): `Ran 2 tests in 16.685s` / `OK`. Driven: an active card with an `approved` notice resolves in one beat.
  - The shipped code holds in all four cases (§1). Only the witnesses are missing.

**Containers:** `docker ps -a --filter name=spine-intake-test-pg-4470` is empty at the end. `docker rm -f -v spine-intake-test-pg-4470` was run; nothing remained.

## 6 · The re-anchor in the test — judged

- **It is an honest device.** It is disclosed in the docstring and in the comment at `test_living_loop.py:2484-2494`, and it adds rows only (`checkpoint_card` is INSERT-only additive).
- **It is necessary.** In a scratch worktree at `701a7d00` with the re-anchor loop removed: `FAIL: test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` — `AssertionError: {'resolved': 0, 'held': [{'card_id': '89ec323f-…', … 'layer': 'timestamp'}]} != {'resolved': 1, 'held': []}` — `Ran 19 tests in 26.552s` / `FAILED (failures=1)`.
- **It rests on last-wins heap order.** See §7: reversing the checkpoint list turns a campus like this RED.
- **It masks no defect in U11e. It masks outside findings (2) and (3):** because the export is tenant-wide, one unverifiable anchor anywhere holds every terminal in the tenant, forever.
- **What a real campus does when its authority changes, measured** (`item6.rotation`): an old-authority card beside a new gate card.
  - Pinned to the new CA only: held `timestamp`, naming the old card.
  - `SPINE_TSA_CA` pointed at a **bundle of both CAs** (a PEM file can carry several): `{"held": [], "resolved": 1}`. No code change is needed while the old CA stays trusted.
- **If the old CA cannot be kept, the smallest sweep is this.** Re-anchor under the new authority every card whose latest root has no checkpoint verifying against the pinned CA. Record each in `spine.anchor_supersessions` (0002:258-265: `orphaned_ref`, `superseded_by`, `declared_gap`; the table exists and has no writer) so the time gap is declared, not hidden. It needs §7's any-verifies semantics so the new anchor counts whatever the heap order.

## 7 · Outside finding (1) — severity judged (`drive2.out` `order.*`)

- **Where the choice is made:** both verifiers use `by_root = {c["root_hash"]: c for c in …}` (`proof/verify.py:204`, `verifier/verify_libration_export.py:254`), so the last checkpoint for a root wins. The rows come from `export_card` (`proof/export.py:103`, `:108`) with no ORDER BY, so "last" is heap order.
- **The demonstration:**
  - One card K carries two checkpoints over one root: A, a valid token from another authority, then B, from the pinned authority.
  - As stored: in-tree `ok=True` and standalone `GREEN`.
  - The same export with the list reversed: in-tree `timestamp` and `RED [timestamp]: card 5835e00c-…`.
  - The terminal resolved gate card G, then `CLUSTER spine.checkpoints` on an index ordering newest first. The terminal then **held** the next gate card G2 at `timestamp`, naming K. K's data did not change.
- **Severity: no false GREEN is possible from ordering.** Whatever checkpoint is picked, its token is checked over `digest(root, seq_from, seq_to)` against the pinned CA. A tampered checkpoint cannot pass.
- **A false RED is possible, and so is non-determinism across physical reorganisation** (CLUSTER, restore; and, not driven, synchronized seq scans on large tables). Because `spine.checkpoints` accepts INSERT, anyone who can insert a garbage-token row with a card's current root makes that card RED. Since the export is tenant-wide, that holds every terminal in the tenant: a proof-availability denial of service. And, measured in §2, a tampered checkpoint that is *not* chosen is invisible.
- **"Accept a card if ANY checkpoint over its root verifies" is sound.** Each verifying token independently proves the root and its range existed by its genTime under the pinned CA. It removes the order dependence and the DoS. On its own, though, it keeps a non-verifying duplicate invisible, so pair it with a named line listing checkpoints that failed.
- **On the "when":** neither verifier prints a time today, so a stranger reads no "when" at all. Because the terminal re-anchors, the chosen checkpoint's time is the finalization time. Only the latest root per card is ever checked, so the per-beat history anchors are never consulted (that design predates this unit). Report the **earliest** verifying genTime per card.
- **Recommended unit** (`proof/export.py` + `proof/verify.py` + `verifier/verify_libration_export.py` + `EXPORT_FORMAT.md`):
  - `ORDER BY issued_at, checkpoint_id` for checkpoints and a stable order for `card_merkle`, so export bytes and `export_sha256` are reproducible.
  - Any-verifies acceptance.
  - Non-verifying checkpoints named in the verdict.
  - The earliest genTime reported.
- **Before N4's AC-1 claim:** *required* if N4 runs on the shared LivingLoop campus with the fake-anchor and re-anchor device, because its GREEN would rest on heap order. For fresh single-authority tenants every stored token verifies (N1c), so it cannot flip there. I still recommend it before any "zero flakes" claim.

## 8 · Landing

- **The base moved during the session.** `git fetch origin` gave `01c3f568`. By the time I cut the scratch worktree, `origin/main` had moved to **`3cf43416`**. It now carries U11c, U11d, **U11f (`c33ea6b2`)** and **N1c (`57a862e7`, patch-id identical to `11a5981f`)**.
- **The cherry-picks are clean:**
  - `git cherry-pick --no-commit 11a5981f` was a no-op: nothing staged, because N1c is already on main.
  - `git cherry-pick --no-commit 701a7d00` was clean (`Auto-merging packages/spine/tests/test_living_loop.py`, no conflict).
  - A *plain merge* of the branch conflicts in both files, because its base commits landed under other SHAs. Cherry-pick is the landing rule's method.
- **On the combined bytes:**
  - `test_terminal_organ`: `Ran 2 tests in 16.031s` / `OK`
  - `test_worker_seams`: `Ran 9 tests in 16.657s` / `OK`
  - `test_living_loop`: `Ran 19 tests in 27.272s` / `OK`
- **The direct `protect_complete` write:** a rowcount probe in scratch copies showed `DOOR4470 protect rowcount 0` on main + U11e (D-6's movers already wrote it) and `DOOR4470 protect rowcount 1` on `701a7d00` alone. This confirms the maker's "1 row here, 0 on the landing base".
- **Cleanup:** all three scratch worktrees were created under my scratchpad and removed with `git worktree remove --force` plus `prune`.

## 9 · Claims beyond evidence

**Held:**
- `beat(..., trusted_ca_pem=None)` is additive.
- The organ sits right after `chain`, and its stop-list place is witnessed.
- It is `unconfigured` unless both halves are present.
- Selection, oldest-first order, and no per-beat bound.
- The `_real_state` reads, and the stale axis as the column OR a task.
- The CAS and its reason (verbatim engine refusal).
- Fold, then checkpoint per pending card, then one export → write → sha → read → verify.
- On GREEN, the row guard and then `commit_action("seal_proof")`, sealing `card.proof_finalized {checkpoint_id, export_sha256}` as `system_job`/`worker.terminal`.
- `_seal` covers the finalization.
- The layers `guard`/`anchor`/`export`/`timestamp`/`merkle`/`seal` (I saw guard, timestamp, merkle and seal).
- Held cards are retried.
- `main()`'s CA behaviour, including `SystemExit` before any connection and the CA flowing to `beat`.
- Twelve modules OK.
- The route export GREEN as a subprocess. My line differs in counts because my campus differs; the maker's "1 card / 34 events" was not reproduced (see could-not-verify).
- All three sabotages red, including S2 via the engine's verbatim refusal.
- The re-anchor device is needed.
- The protect write changes 1 row on this base and 0 on the landing base.
- Outside findings (1)–(5) are all confirmed, (1) and (4) by measurement and (5) by S3.

**Did not hold as stated:**
- The commit's "a flipped byte in a stored token holds at timestamp" is true only for **another** card's checkpoint. The finalizing card's own token or root is re-anchored over and the card resolves (A1).
- "Never a seal without GREEN" is literally true, but the GREEN can be one the organ produced itself by that re-anchor.

---

## BLOCKING findings

**None.** Under ruling 89 only behaviour or security findings block. Nothing below produces a false `resolved`, a false GREEN, a cross-tenant effect, or an attack path that did not already exist. A1 is argued in full because it is the nearest to the line.

## Advisory (with the follow-up units I recommend)

**A1 — D-7's tamper negative holds only for another card's checkpoint.** (Security-adjacent; highest priority.)
- `_terminal` re-anchors every pending card (`worker.py:1221`) **before** it exports and verifies. With last-wins, a flipped byte in the finalizing card's **own** checkpoint is superseded by the organ itself. The stored proof was RED in both verifiers a moment before (§2). The card is sealed `resolved`, and the tampered row becomes invisible to both verifiers.
- The same happens to a rewritten tail event with its leaf rewritten (`launder.terminal`): RED `merkle` before the beat, `resolved` and GREEN after.
- **Why it is not blocking:**
  1. D-7's own step order prescribes `checkpoint_card` before `export_card`.
  2. It gives an attacker nothing new. With the same privilege (disabling an `ENABLE ALWAYS` trigger), deleting the leaf makes the pre-existing **chain organ** re-anchor the rewritten event. Measured in `launder.chain_organ`: RED `merkle` before, `anchored: 1`, GREEN after.
  3. In the flip-only case the events are genuine and the new anchor is true.
- **What is lost** is a tamper signal and the original "when", healed silently instead of held visibly.
- **Cure unit (worker, small):** anchor a pending card only when it has unanchored events, the way `_seal` does. Otherwise reuse the checkpoint whose root is the card's current root, and verify before any re-anchor. Add a witness that flips the finalizing card's own token. This also cures A3.

**A2 — Checkpoint and leaf order is heap order.** This is §7's unit: ORDER BY, any-verifies, failed checkpoints named, earliest genTime reported. `export_sha256` is reproducible from the store only while heap order holds. Land it before N4 if N4 uses the re-anchor device.

**A3 — Growth for held cards.** A held pending card gets a new permanent checkpoint row, a TSA sign plus a verify, a whole-tenant export and one `openssl` per tenant card, **every beat**. I measured `[1, 2, 3]` checkpoints across beats. At a 30 s beat that is about 2,880 rows per day per held card, each about 2.5 KB of token, carried in every future export. It contradicts the chain organ's cadence rule (`test_living_loop.py:1104-1109`). The maker disclosed it in the ponytail note. It is cured by A1's reuse, plus a skip while the chain head has not moved. Land before any long-running deployment.

**A4 — Witness gaps.**
- The `seal_proof` row guard (all of its clauses) and D-7's named "no in-flight notice" clause have no witness: S4 and S5 stay green while a card with an `approved` notice resolves.
- The task half of the stale axis has no witness either (S3b green).
- Add to `test_terminal_organ.py`:
  - an active card with an `approved` notice held at `guard`/`resolve_pending_proof`
  - a pending card with a live notice (and one with an unserved audience or engaged overlay) held at `guard`/`seal_proof`
  - an open task with the column clear

**A5 — Boot.**
- A readable non-certificate, or a mismatched `SPINE_TSA_CA`, boots, and then every pending card is held at `timestamp` on every beat (feeding A3). Fix: verify the signer's boot trial token against the pinned CA at boot, the same shape N1b gave the signer.
- `SPINE_TSA_CA` set without a signer prints no line naming the terminal `unconfigured`.
- The new boot line and the `SystemExit` sentence are pinned by no test.

**A6 — Route docstring overstates.** `console_api.py:1398` and `:1427-1428` say the route serves "the bytes `write_export` writes". The route renders compact JSON, a different byte sequence with equal content. Say "the same content".

**A7 — `resolved_pending_proof` with an open clock is not refused by the store** (outside finding 5). S3 left one there. The unit to cure it is a CHECK extending `stale_blocks_terminals`, or the approved-bounded `terminal-hold-invariants` belt. It is his merge and needs G-0's migration path.

**A8 — Test hygiene.** `test_worker_seams.ProcessEntryAnchors._main` pops only `SPINE_LOCAL_TSA_DIR`. With `SPINE_TSA_CA=/nonexistent/…` in the shell: `ERROR: test_the_PROCESS_ENTRY_anchors_with_the_local_TSA_and_SAYS_when_not` — `SystemExit: worker: the terminal's authority … cannot be read` — `Ran 9 tests in 16.307s` / `FAILED (errors=1)`. The living loop's honest-first-run test has the same shape. Pop `SPINE_TSA_CA` in both.

**A9 — Small robustness items in `_terminal`.**
- `_real_state`'s docstring should say its tuple is exact only for the four-predicate guards, because audiences and notices are filtered and `audience` is a slot number.
- The CAS loop has no per-card exception isolation, so one malformed row errors the whole organ.
- If the final `_seal` raises, the beat loses the `resolved` count. The cards are correctly resolved.
- An eventless pending card holds all pending cards at `anchor`.
- The full tenant export, including `member_ref` payloads, is written to a 0700 temp directory every beat. A SIGKILL mid-block leaves it on disk.

**A10 — Tenant-wide coupling** (outside findings 2 and 3). One unverifiable anchor holds every terminal in the tenant. Operationally answered by a CA bundle (§6, measured). The re-anchor sweep with `anchor_supersessions` is the unit for when the old CA cannot be kept.

## Could not verify

- A real third-party TSA (no network, by the walls). The production signer is not wired.
- Concurrency between `read_holds` and notice or task writers that do not take the card lock. This is reasoned, not driven.
- Heap-order flips from synchronized seq scans on large tables, or across PostgreSQL versions. I showed order dependence only by list reversal and `CLUSTER`.
- The maker's exact verifier line (`… 1 anchored card(s); all 34 events …`). My campus gave `2 anchored card(s); all 3 events`. The maker's line is consistent with running the ending test alone, which I did not reproduce.
- No agents were spawned. Test processes run: 12 plus 3 on the landing, 1 hygiene probe, 1 no-re-anchor probe, 2 rowcount probes, and 5 sabotage module runs. Own drives: 6 scripts.

SAFE
