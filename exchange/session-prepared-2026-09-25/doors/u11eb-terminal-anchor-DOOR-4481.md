# DOOR 4481: U11e-b, the terminal verifies before it anchors, and the authority is pinned at boot

- **Door:** worker 4481, Claude Opus 5.5, acting as checker only. I built none of this and spawned no agents. Under ruling 89, only a BEHAVIOUR or SECURITY finding blocks.
- **Tip pinned:** `claude/u11eb-terminal-anchor-4475` at `ec6591387e5636fbafadf7ce1270484b895ed5c6`.
  - It is one commit over `701a7d00` (U11e).
  - `git diff --numstat 701a7d00 ec659138` gives: `1 0 test_living_loop.py`, `260 41 test_terminal_organ.py`, `162 35 test_worker_seams.py`, `99 47 worker.py`. These are the maker's counts.
- **The maker's worktree** (`…/.libration-platform-worktrees/u11eb-4475`):
  - HEAD was `ec659138` at the start and is `ec659138` at the end.
  - `git status --porcelain` was empty at both points.
  - The ignored set is byte-identical: 20 `__pycache__/` entries.
  - `find <worktree> -newer MARKER -not -path '<wt>/.git*'` returns **0**.
  - I wrote nothing there. Baselines ran from its root with `PYTHONDONTWRITEBYTECODE=1`.
- **Evidence directory:** `…/scratchpad/doors/u11eb-4481/`.
  - Scripts: `drive.py`, `sabotage.py`, `landing.sh`, `hygiene.sh`, `run_baseline.sh`.
  - Logs in `logs/`: `base_*.log`, `drive_tip.jsonl`, `drive_u11e.jsonl`, `drive_p1.jsonl`, `drive_tip_pin2.jsonl`, `sab_*.log`, `land_*.log`, `pick_*.log`, `hyg_*.log`.
  - Every drive used synthetic tenants `…4481c1`–`…4481d0`, the local `openssl` test authority, and a Python socket tripwire. The tripwire recorded **0** attempts in all four drive runs (`NET: {"python_socket_attempts": []}`).
- **Where each kind of work ran:**
  - Baselines ran in the maker's worktree.
  - Sabotages and drives ran in scratch worktrees under my scratchpad, removed at the end:
    - `wt-tip`, detached at the tip, with blobs identical to the maker's;
    - `wt-u11e`, at `701a7d00`;
    - `wt-p1`, the tip plus P-1's `proof/verify.py` and `proof/export.py` from `f0f6d09a`. The tip's two proof files equal P-1's base blobs (`a106a561`, `f6f9516a`), so this tree is exactly "P-1 applied".
  - The landing ran in `wt-land` and `wt-land3`.
  - The brief says both "read-only; write nothing there" and "in place". I did S1 and S3 on the identical bytes in `wt-tip`. They were restored with `git checkout -- packages/spine/worker.py`, and `porcelain_lines=0` after each.

**Verdict:** there are no blocking findings.
- The ending no longer signs before it judges. A flipped own token and a rewritten tail with a rewritten leaf both hold, and neither adds a row.
- The pin is read once, and it governs the signer and the verdict alike.
- The brief's premise for item 2 **is wrong in one respect, which I measured.** The seal can name a checkpoint that does not verify **on this branch today**, not only after P-1. It takes an INSERT by `spine_app` plus a vacuum-freed heap slot (I2 below). With P-1's bytes it takes the INSERT alone and is deterministic.
- I argue in A1 why this is advisory rather than blocking, and I state the coupling exactly.

---

## 1 · Verify-first, driven (`drive_tip.jsonl`; comparisons in `drive_u11e.jsonl`)

**Code read.**
- `_terminal` (`worker.py:1184-1288`) CASes cards at the gate to `resolved_pending_proof` (`:1232-1246`).
- It then makes one export, which it writes, hashes and verifies against `trusted_ca_pem` (`:1249-1260`).
- `if not verdict.ok:` holds every pending card at `verdict.failed_layer` and `continue`s before any seal (`:1263-1266`).
- Nothing calls `fold_staging` or `checkpoint_card` before the verdict. The only call that signs is `_seal(...)` under `if resolved:` (`:1286-1287`).

**What I drove on the tip.** Each case has its own tenant. The "bystander" is a triaged card beside the gate card.

**C, control.**
- Beat 1 had a signer and no CA. `terminal={"unconfigured": …}`, `chain.anchored=2`.
- Beat 2 gave `{"resolved": 1, "held": []}`. The base became `resolved`, and the checkpoints went 2 → 3.
- The seal:
  - carries actor `["system_job","worker.terminal"]`;
  - has keys `checkpoint_id` and `export_sha256`;
  - names a checkpoint whose root equals the card's root at seal time (`true`), with range `[2,2]`, and which verifies against the pin (`true`).

**T1, the finalizing card's own token flipped (last byte).**
- Each of 3 beats gave `held=[{card, "timestamp", "card 5db1a20b-…: the RFC-3161 token does not verify over the root+range digest against the pinned CA"}]`, `errors={}`, `chain.anchored=0`.
- Counts on every beat: checkpoints `2,2,2`, leaves 2, `card.proof_finalized` 0 (staged and folded).
- The base was `resolved_pending_proof` and never reached `resolved`.

**T2, tail event rewritten with its leaf rewritten** (the test's own device).
- Each of 3 beats gave `held` `merkle`: `"card 3a34dcf0-…: no checkpoint whose root_hash is this card's Merkle root"`.
- Checkpoints stayed `2,2,2` and finalized stayed 0.

**Maker's edge E1: `beat(sign=None, trusted_ca_pem=pin)`.**
- `terminal={"unconfigured": "sign + trusted_ca_pem (…)"}`, `chain.anchoring="unconfigured"`, and the card stays `active`.
- So "passing no sign" through `beat` does not produce a hold, because the terminal does not run at all.

**Maker's edge E2: `_seal(sign=None)` (fold only), then `_terminal(sign, pin)` direct.**
- The fold gave `{"sealed": 1, "anchored": 0}`.
- The terminal held the card at `merkle`: `"a card_merkle leaf does not match sha256(0x00 ‖ row_hash)"`. Checkpoints stayed at 2.
- The next beat gave `chain.anchored=1` and `terminal={"resolved": 1, "held": []}`.

**W, the same edge through `beat`: the chain organ fails that beat (a whole authority swapped after a good boot, §3).**
- Beat 2 gave `errors={"chain": "ValueError: the pinned authority refused the token"}` and no `chain` key.
- The terminal held the card at `merkle` because its new event is unanchored. Checkpoints stayed 2 → 2.
- After restoring the files, beat 3 gave `chain.anchored=1` and `terminal={"resolved": 1, "held": []}` in the **same** beat.

**The same cases on `701a7d00`, for contrast.**
- T1 and T2 resolved in beat 1 (`{"resolved": 1, "held": []}`), with checkpoints 2 → 4.
- So the cure is real. This is door 4470's A1, reproduced.

**Judgments.**

- **Is dropping the terminal's fold correct? Yes.**
  - In `beat`, the chain organ (`:1373`, `_seal` = fold, then anchor every unanchored card) runs immediately before the terminal (`:1379`).
  - Nothing between them stages or folds. The terminal's CAS is a bare `UPDATE spine.cards` and stages nothing: the control card has exactly 3 events after resolving (2 organic events and `card.proof_finalized`).
  - `fold_staging` and `checkpoint_card` have no production callers outside `_seal` (grep of `packages verifier scripts`, tests excluded).
  - A fold inside the terminal would only create unanchored rows, which is exactly E2's `merkle` hold, as the docstring says (`:1210-1212`).
- **The maker's edge claim holds, with one precision.** The hold arises only when the chain organ fails while a signer is configured (W). It lasts exactly as many beats as the chain organ keeps failing, and it clears in the first beat the chain organ succeeds.
- **Against D-7.**
  - D-7 (`evidence/maps/skeleton-critical-path-2026-09-24.md:945-962`) prescribes fold → `checkpoint_card` → export → verify. It also states the negative: "a tampered checkpoint → the terminal holds and `resolved` is never written".
  - The literal order made that negative false for the finalizing card's own checkpoint (the `701a7d00` contrast above). The statespec's own words are "a terminal that cannot finalize holds visibly" (`model.py:161-166`).
  - Verify-first keeps the negative and the visible hold. It drops a step whose only use was coverage that the chain organ had already provided one organ earlier. **It is the honest reading.**
- **Guarantees D-7 relied on.**
  - (a) *The export covers the card's folded events.* This is kept. GREEN requires every folded event to be under a verifying checkpoint (C). When the chain organ could not anchor, the terminal holds at `merkle` rather than re-signing (W, E2).
  - (b) *The finalization is itself anchored, and a stranger's later export is covered.* This is kept. After the seal there is 1 leaf on `card.proof_finalized` and 1 checkpoint over the final root. A later export verified by `verifier/verify_libration_export.py`, run as a subprocess with `--ca` and `--head` pinned, gives verbatim: `GREEN: 2 anchored card(s); all 3 events covered and verified against your CA bundle(s) (head pinned and reached)`. Against authority B's CA it gives `RED [timestamp] …`. The living loop's route-export test is green on the tip and on the landing (§6, §8).
  - (c) *What changed (reasoned, not driven).* Rows another writer stages between the chain organ's fold and the terminal's export are not in the verified export. They fold **before** `card.proof_finalized` at the post-seal `_seal`. The old order had the same window, only shorter. The seal is decided by the row guard under the card lock, not by events, so a notice approved concurrently still holds the card.
- **One weakness this unit does not cure (outside finding 1, §7).** A rewritten tail event whose leaf is **deleted** instead of rewritten (T2b) is re-anchored by the chain organ in the same beat, before the terminal runs. The result: `chain.anchored=1`, `terminal={"resolved": 1, "held": []}`, and a stranger export that is GREEN. That is identical on `701a7d00`, so it is pre-existing.

## 2 · The seal's checkpoint under the verifier's rule (`drive_tip.jsonl` I1/I2; `drive_p1.jsonl` I1/I3)

**Code.**
- `_checkpoint_over` (`worker.py:1169-1181`) recomputes the card's root exactly as `checkpoint_card` does (`anchor.py:165-175`: `leaf_hash(row_hash)` in seq order, then `merkle_root`).
- It then takes `ORDER BY issued_at DESC LIMIT 1` among `spine.checkpoints` rows with that root. **No step checks the chosen row's token.**
- The verdict chooses by a different rule. Today it is last-in-export-order (`proof/verify.py:204`), and the export has no ORDER BY, so that is heap order. With P-1 it is any verifying row, and P-1 names the earliest-genTime one.
- `issued_at` defaults to `now()` and is insertable (`0002:247`), and `spine_app` holds INSERT on every `spine` table (`0116:50`).

**Measured.**

| Case | Tree | What the actor did (no trigger touched) | Result (verbatim) |
|---|---|---|---|
| I1 | tip (last-wins) | INSERT one row over the gate card's current root and range, with the legit token's last byte flipped | The garbage row lands after the legit one (`ctid (0,40)`, then `(0,41)`). Held `timestamp`. No seal. This is the DoS door 4470 already named. |
| **I2** | **tip (last-wins)** | 3 aborted INSERTs before the anchor exists, then `VACUUM spine.checkpoints` (standing in for autovacuum), then the same garbage INSERT | The garbage row reuses a freed slot **before** the legit row (`(0,42)` before `(0,45)`), with `issued_at …12.831073` against `…12.787003`. Result: `{"resolved": 1, "held": []}`. **`sealed_is_garbage: [true]`, `sealed_names_verify: [false]`.** |
| I1′ | tip + P-1 | the plain INSERT from I1 | `{"resolved": 1, "held": []}`. The seal names the garbage row, and it does not verify. |
| I3 | tip + P-1 | the plain INSERT | The verdict is `ok=True`, and its detail reads `anchored: card 47c40222-… at 2026-09-24T09:36:09Z (checkpoint 215105b0-…)` / `unverified: checkpoint 3ec3bcf3-… [timestamp] over card 47c40222-…'s root`. **The seal names `3ec3bcf3-…`, the checkpoint P-1's own verdict lists as `unverified:`.** |
| T1 / T2 | tip + P-1 | the unit's tamper witnesses | Still held at `timestamp` and at `merkle`, now with P-1's multi-line detail. The unit's negatives survive P-1 while one checkpoint exists per root. |

**Is it reachable on this branch's rule today?** Yes, narrowly (I2). The brief assumed the tampered newest row always goes RED under last-wins. That holds only while heap order and `issued_at` order agree, and an INSERT-privileged actor can separate them after a vacuum. Once P-1 lands it is deterministic and needs one INSERT.

**The coupling, exactly.** Once any-verifies is in the tree, the `checkpoint_id` sealed in `card.proof_finalized` must be a checkpoint over the card's current root that **verified in the verdict the seal rests on**. There are two ways to get that:
- **(A) In the worker.** `_checkpoint_over` takes `trusted_ca_pem` and walks the candidates in order `issued_at, checkpoint_id`: earliest first, to match P-1's "earliest verifying genTime is the card's when", with a tiebreak that is missing today. It returns the first candidate whose token verifies over `checkpoint_digest(root, seq_from, seq_to)` against the pin. If none verifies, it raises, and the card is held at `seal`.
  - This closes I2 today, works with or without P-1, and costs about one `openssl` per seal.
- **(B) In P-1.** P-1 exposes the per-card accepted checkpoint as a structured field. It already computes this for its `anchored:` line, e.g. `VerifyResult.anchors: {card_id: checkpoint_id}`; the field must not be parsed out of `detail`. `_terminal` then seals `verdict.anchors[card_id]`.
  - This gives one source of truth and costs no extra `openssl`.

**Owner and order.**
- The coupling binds whichever of P-1 and U11e-b lands **second**. On the planned order (U11h → U11e → U11e-b, with P-1 still in flight), that is P-1.
- **P-1 must land WITH (B) plus the matching `worker.py::_terminal` change, or after a small worker unit ("U11e-c") that ships (A).**
- The P-1 door should refuse P-1 if `_checkpoint_over` is still blind to verification when P-1 lands. I1′ and I3 are the ready-made witnesses: one garbage INSERT over the gate card's root must never be sealed.
- **My first recommendation is (A) as U11e-c, landing before P-1**, because it also closes I2 on today's rule. (B) then aligns the seal with the checkpoint P-1 reports.

## 3 · The pin (`drive_tip.jsonl` P*, W; `drive_tip_pin2.jsonl` P4/P4b/P4c)

**Code.**
- `assemble_signer` (`:1835-1843`) reads `SPINE_TSA_CA`, else `<abspath(dir)>/ca.crt`, **once**, as bytes. If the file cannot be read, it raises `SystemExit`.
- `sign` (`:1846-1854`) runs `verify_reply` against a scratch `pin.crt` inside a `TemporaryDirectory`.
- `sign.pin = pin` is set at `:1856`. The trial sign (`:1857-1868`) is the same `sign`.
- `main` passes `trusted_ca_pem = sign.pin` (`:2002` → `:2038`).

**Measured.** Each boot ran through `main(["--once"])`, with `_connect`, `psycopg.connect` and `run_forever` counted and `builtins.open` spied.

| Case | Result (verbatim) |
|---|---|
| P1: `SPINE_TSA_CA` names authority B's CA, with a local signer on A | `worker: SPINE_LOCAL_TSA_DIR names '…/authA', whose trial sign failed (the pinned authority refused the token; the pin is '…/authB/ca.crt') — a worker told to anchor refuses to run on a broken authority`. Calls: `_connect` 0, `psycopg.connect` 0, `run_forever` 0. `assemble_signer` alone gives the same sentence. |
| W: whole authority swapped after a good boot (`tsa.crt`, `tsa.key`, `ca.crt` all from B) | `errors={"chain": "ValueError: the pinned authority refused the token"}`, no `chain` report, checkpoints 2 → 2 (nothing stored). Restored: anchored 1, resolved 1. **Door 4465's W case is closed.** |
| P3: `ca.crt` alone swapped after boot | `errors={}`, `anchored=2`, `terminal={"resolved": 1, "held": []}`. The stored tokens verify against the pin `[true,true,true]` and against the swapped file `[false,false,false]`. The pin governs. |
| P4: signer set, `SPINE_TSA_CA` unset | `worker: SPINE_TSA_CA unset — the pin is the local authority's own …/authA/ca.crt, read once at boot`. Python opens of that `ca.crt`: **1**. The bytes handed to `run_forever` equal the file (`true`). `terminal={"resolved": 0, "held": []}`. |
| P4c: as P4, but main's beat **anchors** a staged card | `chain={"sealed": 1, …, "anchored": 1}`. Opens of `ca.crt` are still **1**: the trial sign and the beat's sign read no file. |
| P4b: both set to the same CA | No `SPINE_TSA_CA` line is printed. 1 open. The bytes are equal. |
| P5: `SPINE_TSA_CA` set, no signer. The path was absent, a directory, or mode 000 | `worker: terminal unconfigured — SPINE_TSA_CA is set, but nothing anchors without SPINE_LOCAL_TSA_DIR, and an unanchored export cannot verify`. Opens of the pin: **0**. Boot completes (3 connections, 1 beat). The terminal is `unconfigured`. |
| P6: unreadable `SPINE_TSA_CA` **with** a signer | `worker: the pin '…/absent.crt' cannot be read (FileNotFoundError) — a worker told to anchor refuses to run without the authority it verifies against`. The directory and mode-000 cases give `(IsADirectoryError)` and `(PermissionError)`. A readable non-certificate gives the trial-sign sentence. **Every case: `_connect` 0, `psycopg.connect` 0, `run_forever` 0.** |
| P7: the scratch copy | `verify_reply` received `pin.crt` in a `0o700` directory that `TemporaryDirectory` created. The bytes equal the pin. After `sign` returns, the directory is gone (`any_made_dir_left: false`). |
| P7: never logged | I searched for a 60-character slice of the PEM body across the captured log handler, stdout, stderr, both beat reports (one of them refused), the `SystemExit` text and the boot output: **0** hits. `BEGIN CERTIFICATE`: **0** hits. |

**Judgment on P5, the maker's call (advisory).**
- Not reading an unreadable `SPINE_TSA_CA` when nothing anchors is honest. It is not silent: a line says the terminal is unconfigured and why.
- No trust decision is made from the file in that configuration. The moment a signer is added, the same path refuses the boot before any connection (P6).
- The relaxation from `701a7d00`, which refused the path, loses nothing. One nit: the line could name the path and say "not read", so a typo shows up at this boot rather than at the next configuration change.

**Pinned literals.**
- These unchanged sentences are byte-identical on both sides, measured as the same source lines at `701a7d00` and at the tip:
  - `which holds no` / `tsa.cnf — a worker told to anchor refuses to run unanchored`;
  - `anchoring unconfigured — {sign_reason}` plus the `no SPINE_LOCAL_TSA_DIR (a local test authority for` reason;
  - `wires unconfigured — sms (no provider), ` / `"email (no provider)"`.
- The changed sentences are pinned in full: `assertEqual` at `test_worker_seams.py:180-196`, and `assertIn` with the trailing `\n` at `:410-420`.
- No retired sentence survives anywhere I checked: `the authority's ca.crt refused the token`, `has no ca.crt`, `the terminal verifies against`, `the terminal's authority`. I grepped `packages verifier scripts tools evidence/maps REHEARSAL.md` with `sheets` excluded.

## 4 · The guard clauses (door 4470 A4)

**Driven (G, own tenant).**
- An active card with an `approved` notice on a served slot, and an active card with an open `notice_draft` task and `stale_pending` **false**, both gave `held=[…"guard","resolve_pending_proof"]`. Their bases stayed `active`.
- The control card gave `resolved=1`.
- On the second beat the same two cards were held again.

**Per-clause sabotages** in `test_terminal_organ`, each restored with `porcelain_lines=0`:

| Sabotage | Result (verbatim) |
|---|---|
| SA1 `notices=()` | `Ran 6 tests in 16.802s` / `FAILED (failures=1)`: EVERY_CLAUSE `3 != 1`. The approved and the live-notice cards both resolve, and no store CHECK stops them. |
| SA2 `stale_pending=stale` (the task half dropped) | `Ran 6 tests in 16.712s` / `FAILED (failures=1)`: `2 != 1` |
| SA3 `audiences=()` | `Ran 6 tests in 16.979s` / `FAILED (failures=1)`: `2 != 1` |
| SA4 `overlay=Overlay("none")` | `Ran 6 tests in 16.622s` / `FAILED (failures=2)`: EVERY_CLAUSE and HELD_card, each `('seal', 'CheckViolation: new row for relat…')` where `('guard', 'seal_proof')` was expected. The store CHECK is the backstop here, and the witness sees the layer change. |
| SA5 `seal_proof` row guard off | `Ran 6 tests in 16.942s` / `FAILED (failures=2)`: EVERY_CLAUSE `3 != 1` and HELD_card (CheckViolation) |

Door 4470's S3b, S4 and S5 gaps are closed: every clause `_real_state` reads now has a witness that goes red.

## 5 · Security and tenancy

- **Every statement carries its tenant.** I traced a recording cursor over `_terminal` resolving one card: 36 statements, 25 unique.
  - The only statement without `tenant_id` is `SELECT spine.current_tenant()`, the session assertion at `:1223`.
  - `_checkpoint_over`'s two statements are both tenant-scoped:
    - `SELECT row_hash FROM spine.events WHERE tenant_id = %s AND card_id = %s ORDER BY seq`
    - `SELECT checkpoint_id::text FROM spine.checkpoints WHERE tenant_id = %s AND root_hash = %s ORDER BY issued_at DESC LIMIT 1`
  - The unit adds no other SQL to `worker.py`. Its test fixtures bind `tenant_id` through `%s` everywhere.
- **No seal without GREEN.** The only `commit_action(… "seal_proof" …)` is at `:1275`, behind `if not verdict.ok: … continue` (`:1263-1266`). T1, T2, I1, W and E2 all measured `card.proof_finalized` = 0 while held.
- **`_actor` is unchanged.** It is imported from `route/apply.py:264`, which the unit does not touch. The seal carries `system_job` / `worker.terminal` (C).
- **Untouched functions.** An AST comparison shows `_seal`, `_unanchored_cards`, `beat`, `run_forever` and `_log_beat` are identical between `701a7d00` and the tip. `_seal` and `_unanchored_cards` are also identical to `origin/main`. Only `_checkpoint_over` (new), `_terminal`, `assemble_signer` and `main` changed.
- **No network, no contact data.**
  - The Python tripwire saw 0 connection attempts.
  - The `+` lines of the diff contain no `http`, `urllib`, `socket`, `.edu`, `.com` or `555`; the only `@` hits are `@staticmethod`.
  - The fixtures use seat handles `dean-rivera` and `facilities-day`, and synthetic tenants.
  - My evidence directory contains no `PRIVATE KEY` or `BEGIN CERTIFICATE` text and no e-mail address.

## 6 · Tests

**Baseline.** Run from the maker's worktree root with `SPINE_TEST_WORKER=4481`, both TSA variables unset, one module per process (`logs/base_*`):

| Module | Verbatim |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 16.528s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 24.354s` / `OK` |
| `test_worker_seams` | `Ran 12 tests in 17.249s` / `OK` |
| `test_terminal_organ` | `Ran 6 tests in 16.990s` / `OK` |
| `test_proof_export` | `Ran 1 test in 15.976s` / `OK` |
| `test_proof_verify` | `Ran 9 tests in 16.492s` / `OK` |
| `test_third_party_verifier` | `Ran 10 tests in 16.305s` / `OK` |
| `test_send_worker` | `Ran 17 tests in 16.572s` / `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 16.657s` / `OK` |
| `test_living_loop` (last) | `Ran 19 tests in 27.164s` / `OK` |

**S1, re-anchor before verifying.** I inserted `fold_staging` plus `checkpoint_card` for every pending card ahead of the export.
- Result: `Ran 6 tests in 17.313s` / `FAILED (failures=3)`.
  - `test_a_HELD_card_is_NOT_RE_ANCHORED…`: `Lists differ: [3, 4, 5] != [2, 2, 2]`
  - `test_a_REWRITTEN_TAIL_EVENT…`: `1 != 0 : the card resolved over a laundered root`
  - `test_the_CARDS_OWN_TOKEN_flipped…`: `1 != 0 : the card resolved over its own flipped token`
- `porcelain_lines=0` after restoring.

**S3, the signer checks `<dir>/ca.crt` instead of the pin.**
- Result: `Ran 12 tests in 17.027s` / `FAILED (failures=4)`.
  - `…BROKEN_authority…`: `main() connected before the broken authority refused the boot`
  - `…PIN_is_read_at_boot…`: `SystemExit not raised : …/not-a-certificate.pem`
  - `…ANOTHER_ca_alone…`: `{'chain': 'ValueError: the pinned authority refused the token'} != {}`
  - `…WHOLE_other_authority…`: `{} != {'chain': 'ValueError: the pinned authority refused the token'}`
- `porcelain_lines=0` after restoring.

**A8 probe (extra).** A shell exporting `SPINE_TSA_CA=/nonexistent/door4481-shell.crt`:
- The tip's `test_worker_seams`: `Ran 12 tests in 17.591s` / `OK`.
- The tip's `test_living_loop`: `Ran 19 tests in 27.429s` / `OK`.
- The same probe on `701a7d00`: `Ran 9 tests in 16.481s` / `FAILED (errors=1)` (`ERROR: test_the_PROCESS_ENTRY_anchors…`).
- So A8 is cured, and the probe is sensitive.

**Container.**
- After the mandated runs, `docker ps -a --filter name=spine-intake-test-pg-4481` printed nothing: `test_living_loop` had stopped it.
- My A8 probe ended on `test_worker_seams`, which has no `stop_db` on either side (`grep -c stop_db` gives 0 and 0; pre-existing). That left the container up.
- `docker rm -f -v spine-intake-test-pg-4481` printed the name, rc 0. The filter then printed nothing. Nothing was refused.

## 7 · Outside findings, judged

1. **The chain organ hides tampering. This is pre-existing, not BEHAVIOUR of this unit.** `_seal` and `_unanchored_cards` are byte-identical to `701a7d00` and to `origin/main`. Measured on the tip, and identically on `701a7d00`:
   - **T2b (leaf deleted).** A tail event rewritten with its leaf deleted is re-anchored by the chain organ **in the same beat**, before the terminal runs. The result: `anchored: 1`, `{"resolved": 1, "held": []}`, and a stranger export that is GREEN.
   - **T3.** The own token is flipped, and the card is held at `timestamp`. Then one ordinary new event arrives: `sealed 1 / anchored 1`, the card resolves, the flipped row stays stored (`flipped_verifies: false`) and is never consulted, and the stranger export is GREEN over 4 events.
   - The unit's scoped claim ("with its leaf rewritten") holds. The end-to-end tamper negative does not, because an attacker with the same trigger privilege chooses the deletion.
   - **Cure** (a worker unit on organ 5, not this one): before `_seal` anchors a card that already has a checkpoint, recompute the root over the card's events up to that checkpoint's `seq_to`. Check that every one of those events still has its leaf, that the root equals the checkpoint's root, and that its token verifies against `sign.pin`. If any check fails, refuse to anchor that card, name it in `errors["chain"]`, and let the terminal hold it at `merkle`.
   - Defence in depth (a successor to P-1): the verifier requires every exported checkpoint to match some card's prefix root and to verify. That catches orphaned checkpoints, but it turns a rotated authority's history RED unless a bundle is pinned.
2. **Covered in §2 and A1.** The finding is sharper than the brief stated: it is reachable today through I2.
3. **Permanent same-root duplicates.**
   - Under any-verifies they are harmless for acceptance, because each one is a real anchor from the pinned authority. Under last-wins they are harmless while all of them verify.
   - Their only live hazard is §2: the seal may name the newest duplicate while P-1 reports the earliest. The coupling cures that.
   - They exist only where `701a7d00`'s terminal ran without U11e-b. On `701a7d00`, one resolving beat took checkpoints from 2 to 4.
   - **Land U11e and U11e-b in one landing window, with no deploy between them.** §8 shows this is clean.
4. **Per-beat cost of a held card (advisory).**
   - In T1 each held beat ran a full-tenant export plus one `openssl` per card, and added **no** rows. Door 4470's A3 growth is cured.
   - The skip in the `ponytail:` comment (keep `(head_seq, head_hash, pending set) → verdict`, and skip export and verify while unchanged) pairs with P-1's ordered export: a skipped GREEN can reuse `export_sha256` byte for byte.

## 8 · Landing

- **The base moved.** `git fetch origin main` gave `1dbe9ab8`. During the review another session's fetch moved `origin/main` to **`99d5b0ad`** (reflog `2026-09-24 15:09:42`). It is a records landing touching 5 files: `evidence/NEXT_FREE.md`, `evidence/doors/records-3-…/DOOR-4473.md`, and `exchange/` DOCKET, PRESUMED_RULINGS and cost-ledger (names only; not read). None of the unit's files or `proof/` changed. U11e, U11e-b and U11h are not on main (`git cherry` shows `+`).
- **On `99d5b0ad`.**
  - `cherry-pick --no-commit 701a7d00`: `rc=0 unmerged=0` ("Auto-merging packages/spine/tests/test_living_loop.py").
  - `cherry-pick --no-commit ec659138`: `rc=0 unmerged=0`.
  - `worker.py` (`bc403132`), `test_terminal_organ.py` (`4e80b1a8`) and `test_worker_seams.py` (`88bf2d7b`) are identical to the tip. `test_living_loop.py` merged to `7a9e7f42`.
- **Tests on the combined bytes.**
  - `test_terminal_organ`: `Ran 6 tests in 16.706s` / `OK`
  - `test_worker_seams`: `Ran 12 tests in 16.723s` / `OK`
  - `test_living_loop`: `Ran 19 tests in 27.299s` / `OK`
- **The real order, as an extra check: U11h (`8f821b5d`), then U11e, then U11e-b.**
  - All three picks: `rc=0 unmerged=0`.
  - `test_terminal_organ`: `Ran 6 tests in 17.530s` / `OK`
  - `test_living_loop`: `Ran 19 tests in 27.539s` / `OK`
  - U11h touches only `console_api.py`, `compose.py`, `confession.py` and `test_lifecycle.py`, none of this unit's files.
- **Cleanup.** All five scratch worktrees were removed with `git worktree remove --force` plus `prune`. `git worktree list | grep -c u11eb-4481` returns 0.

## 9 · Which of the maker's claims held

**Held, and measured:**
- Verify-first:
  - no fold or `checkpoint_card` before the verdict;
  - a verdict short of GREEN holds every pending card at the verifier's layer and signs nothing;
  - the only anchor the organ causes is `_seal`'s, after a seal.
- The tamper cases:
  - the own token flipped holds at `timestamp`;
  - a rewritten tail with its leaf rewritten holds at `merkle`;
  - neither adds a checkpoint row;
  - a held card keeps `[2, 2, 2]`.
- The pin:
  - it is read once as bytes;
  - the trial sign and every token go through the same `sign`, against a scratch copy that is removed and never logged;
  - `sign.pin` reaches `main` and the terminal;
  - an unreadable pin with a signer ends the boot with `SystemExit` before any connection;
  - a non-certificate pin, or another authority's CA, refuses the boot;
  - a whole authority swapped after boot stores nothing;
  - `ca.crt` swapped alone changes nothing.
- `SPINE_TSA_CA` without a signer prints only the unconfigured line and is not read.
- The sentences are pinned.
- Ten modules are OK.
- S1 and S3 are red. One sabotage per clause is red (my SA1–SA5).
- A4 and A8 are cured.
- The maker's three calls hold: the edge case (with §1's precision), dropping the fold, and the `SPINE_TSA_CA` relaxation.

**Held literally, but narrower than it reads:** "each seal names the checkpoint whose root is the card's current root". That is true, but not "the checkpoint the proof rests on" (I2).

**Not driven:** S2 (not described in the brief).

---

## BLOCKING findings

**None.** I found no false `resolved`, no false GREEN, no cross-tenant effect, and no new power over the proof's content. A1 is the closest to the line and is argued below.

## Advisory

**A1. `_checkpoint_over` does not check that the checkpoint it names verifies (security-adjacent; highest priority; must be cured before or with P-1).**
- **What happens.** The seal can permanently name a checkpoint whose token does not verify:
  - on this branch, via an INSERT by `spine_app` plus a vacuum-freed earlier slot (I2);
  - with P-1, via the INSERT alone (I1′, I3).
- **Why it does not block:**
  - The verdict is honest: the card's root is proven by the legitimate row.
  - No code reads the payload's `checkpoint_id` (grep: only the literal and `lexicon.ts:162`).
  - The same INSERT grant already reaches `spine.event_staging`, which the fold seals and the chain organ anchors. The fold refuses only a human-act literal staged with no human, or a malformed `_actor` (`fold.py:188-193`). That is a strictly larger power.
- **What is lost** is the integrity of a pointer inside an append-only sealed event.
- **The cure and the coupling** are in §2: (A) now, as U11e-c; (B) with P-1. The P-1 door must refuse P-1 if the seal can still name an `unverified:` row.

**A2. P-1 × terminal log volume, and visibility (for the P-1 landing).**
- On RED, P-1's multi-line `detail` (one `anchored:` line per card verified before the failure) is copied into **every** pending card's `held.detail` on every beat. That is O(pending × cards) of log per beat. Trim it to the first line plus the lines naming that card.
- On GREEN, the terminal drops P-1's `unverified:` lines, so a garbage row or a tampered duplicate over a sealing card's root never reaches the beat report. Surface them.

**A3. The chain organ launders a deleted leaf, and a flipped token once a new event arrives** (§7.1; pre-existing). This needs its own worker unit, required before any tamper-negative claim is made end to end.

**A4. Cost of a held card** (§7.4). Add the skip rule.

**A5. Nits.**
- `_checkpoint_over`'s `cur.fetchone()[0]` on no match yields a `TypeError` sentence as the `seal` hold detail. That is fail-safe; say it in words instead.
- `ORDER BY issued_at DESC LIMIT 1` has no tiebreak.
- The default boot line prints the directory as spelled. The signer reads its absolute form, and `assemble_signer`'s own convention names both.
- The P5 line could name the unread path.
- `test_worker_seams` never stops its container (pre-existing).
- `evidence/maps/skeleton-critical-path-2026-09-24.md:949` still prescribes fold → `checkpoint_card` → export. Append a dated correction pointing at verify-first; do not rewrite it.

## Could not verify

- A real third-party TSA (walled). Real autovacuum timing: I ran `VACUUM` as superuser to stand in for it. That an attacker can trigger it with aborted inserts is reasoned from PostgreSQL's thresholds, not measured.
- Concurrency: rows staged or folded by another writer between the chain organ and the terminal's export, and two workers on one tenant. Reasoned only (§1(c)); it is fail-safe for `_checkpoint_over` (a hold at `seal`).
- P-1's final bytes. I measured `f0f6d09a`, which is still in flight.
- S2.
- The full oracle, `land.sh`, `crucible/boot.sh` and `test_fictional_register.py` were not run.

## Walls and cost

- **Walls.**
  - I opened no walled path, no `.env` and no vault path.
  - I printed no key and no person data.
  - Network: the mandated `git fetch origin main` only. No real TSA.
  - I touched only `spine-intake-test-pg-4481`, which is now absent. No `pkill`, no `&` chains.
  - No tracked file is left changed anywhere, and the maker's worktree has 0 files newer than the marker.
- **Cost.**
  - 0 agents spawned; about 340k context tokens.
  - 25 test-module processes: 10 baseline, 7 sabotage, 5 landing, 3 hygiene.
  - 4 drive processes: tip, `701a7d00`, tip + P-1, and a pin re-run.
  - Delegated nothing: this door is itself the delegated hand, and it spawns none.

SAFE
