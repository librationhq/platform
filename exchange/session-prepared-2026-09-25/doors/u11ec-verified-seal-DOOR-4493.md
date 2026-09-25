# DOOR 4493: U11e-c, the seal names only a checkpoint that verifies

- **Door:** worker 4493, Claude Opus 5.5, checker only. I built none of this and spawned no agents. Under ruling 89, only a BEHAVIOUR or SECURITY finding blocks.
- **Tip pinned:** `claude/u11ec-verified-seal-4487` at `a49ce80e0b948b7895ffb80e668ad3bd323622e1`, one commit over `ec659138` (U11e-b, door 4481 SAFE).
  - `git diff --numstat ec659138 a49ce80e`: `175 5 packages/spine/tests/test_terminal_organ.py`, `82 19 packages/spine/worker.py`. These match the brief.
  - An AST comparison shows only `_Unsealable` (new), `_checkpoint_over` and `_terminal` changed. `_seal`, `_unanchored_cards`, `_real_state`, `beat`, `run_forever`, `assemble_signer`, `main` and `_log_beat` are identical. `git diff ec659138 a49ce80e -- packages/spine/proof verifier packages/spine/store` is empty.
- **The maker's worktree** (`…/.libration-platform-worktrees/u11ec-4487`):
  - HEAD was `a49ce80e` at the start and is `a49ce80e` at the end.
  - Before and after: `git status --porcelain` 0 lines, `--ignored` 0 lines, and `find . -newer MARKER -not -path './.git*'` returns **0**.
  - Only the baseline ran there, from its root, with `PYTHONDONTWRITEBYTECODE=1`. I wrote nothing there.
- **The brief says both "read-only; write nothing there" and "re-drive S1 and S3 in place".** I resolved this as door 4481 did.
  - The sabotages ran on identical bytes in `wt-tip`, a scratch worktree detached at `a49ce80e` (clean, same HEAD).
  - Each was restored with `git checkout -- packages/spine/worker.py`, and `porcelain_lines=0` after each.
- **Evidence:** `…/scratchpad/door4493/`.
  - Scripts: `drive.py`, `drive_naming.py`, `sabotage.py`, `run_modules.sh`.
  - Logs in `logs/`: `base_*`, `land_*`, `p1_*`, `sab_*`, `verbose_*`, `drive_base.jsonl`, `drive_p1.jsonl`, `drive_naming_p1.jsonl`, `hyg_*`.
- **Drive conditions:**
  - Each case had its own synthetic tenant (`…0000a14493NN`, `…0000b24493NN`, `…0000c34493NN`).
  - The authority was a local `openssl` test authority. A second one ("authority B") minted the foreign token.
  - A Python socket tripwire recorded **0** attempts in all three drive processes (`NET: {"python_socket_attempts": []}`).
- **Where the drives ran:**
  - Base, last-wins: `wt-tip`.
  - P-1, any-verifies: `wt-p1`, which is `origin/main` (`829dc8de`) + `8f821b5d` + `701a7d00` + `ec659138` + `a49ce80e` + `f0f6d09a` + `e9a6f1b2`. All six picks: `rc=0 unmerged=0`. Its `worker.py` is the tip's blob `9623e069`. Its `proof/verify.py` `3d560fc5`, `proof/export.py` `fabf1026` and `verifier/verify_libration_export.py` `93bea409` are P-1 tip's blobs exactly.
- **The "precure" contrast** runs the same cases on each stack with `worker._checkpoint_over` patched in-process to `ec659138`'s body, verbatim. This shows the drive can see the defect.

**Verdict: no blocking findings.**
- The seal now names a checkpoint only after checking it the way the verifier checks it:
  - the same `openssl ts -verify` over `checkpoint_digest(root, seq_from, seq_to)`;
  - the same pin bytes;
  - the same non-validating `b64decode` of `tsa1_ref`.
- I drove 7 cases on 2 verifiers. The seal never named a row that fails an independent `openssl` check. The same cases with the pre-cure selection sealed a failing row 5 times under a real verdict: 4 on P-1, and door 4481's I2 on today's last-wins verifier.
- Door 4483's coupling condition is therefore met, provided U11e-c lands before or with P-1 (§5).

---

## 1 · The seal names only a verified checkpoint (`drive_base.jsonl`, `drive_p1.jsonl`)

**Code** (`worker.py`):
- `_checkpoint_over` (`:1178-1223`) recomputes the root over the card's events `ORDER BY seq`.
- It selects candidates with `WHERE tenant_id = %s AND root_hash = %s ORDER BY issued_at DESC, checkpoint_id DESC` (`:1198-1202`).
- It writes the pin to `TemporaryDirectory()/pin.crt` (`:1210-1213`). It skips a row whose decode or digest raises `(TypeError, ValueError, OverflowError)`, and returns the first row that `verify_token` accepts (`:1214-1221`).
- It raises `_Unsealable` in words when there are no candidates (`:1205`) or none verifies (`:1222`).
- `_terminal` turns `_Unsealable` into `held {"layer": "seal", "detail": <sentence>}` (`:1337-1339`).
- `seq_from` and `seq_to` are `NOT NULL` (`0002:244-245`), so no `None.to_bytes` `AttributeError` can escape the skip. `tsa1_ref` is nullable, and `b64decode(None)` is a caught `TypeError`.

**Tip mode.** "Named" is the `card.proof_finalized` payload's `checkpoint_id`, staged and folded. "Verifies" is my own `openssl ts -verify` over `sha256(root‖seq_from‖seq_to)` against the pin, built from hashlib and a subprocess with no unit code.

| Case | Base (last-wins, heap order) | P-1 stack (any-verifies) |
|---|---|---|
| **(a)** older `L` verifying, newer `N′` tampered (last byte flipped at rest, the test's device) | Direct call → `L`. Beat: **held `timestamp`**. `N′` is last in the heap (`(0,4)` after `(0,2)`), so the last-wins verdict is RED. Nothing sealed, base `resolved_pending_proof`. | Direct call → `L`. Beat: `{"resolved": 1, "held": [], "unverified": ["unverified: checkpoint 22eadfee-… [timestamp] over card 22112fc3-…'s root"]}`. **The seal names `L` (`b1515407`)**, which verifies (`true`) and whose root equals the card's (`true`). |
| **(b)** newer `N` verifying, older `L′` tampered | Direct call → `N`. `{"resolved": 1, "held": []}`. **The seal names `N`**, which verifies (`true`) and whose root matches (`true`). | Direct call → `N`. Resolved 1, with `unverified: [L′'s line]`. **The seal names `N`** (`177f1b53`), which verifies (`true`). |
| **(c)** door 4481's I1′: a plain INSERT as `spine_app` (`current_user` = `spine_app`, no trigger touched) of the legit row with its last byte flipped | Direct call → legit. Beat: **held `timestamp`**, because the garbage is last in the heap (`(0,12)`). Nothing sealed. This is the known DoS (door 4470). | Direct call → legit. Resolved 1, with `unverified: ["unverified: checkpoint 02ebf7f3-… [timestamp] over card …'s root"]`. **The seal names the legit row** (`1bbbda29`), which verifies (`true`). |
| **(c2)** five garbage rows, all newer (`issued_at` +1 to +5 days): flipped, `NULL` token, non-base64, a genuine token from **authority B**, negative `seq_from` | Direct call → legit, with all five passed over. Beat: held `export`, `OverflowError: can't convert negative int to unsigned`. The base verifier's `by_root` picked the negative-seq row. This is pre-existing and not this unit. | Direct call → legit. Resolved 1, all five under `unverified`. **The seal names the legit row**, which verifies. |
| **(d)** the only checkpoint tampered | Direct call → `RAISED _Unsealable: no checkpoint over this card's root verifies against the pinned authority`. Real verdict: **held `timestamp`**, checkpoints `[2, 2]`, nothing sealed. Stub GREEN: **held `seal`** with that sentence, nothing sealed, checkpoints 2. | Same. The real hold's detail is the first line plus its own `unverified:` line. |
| **(e)** no checkpoint over the card's root (folded by `_seal(sign=None)`, so unanchored) | Direct call → `RAISED _Unsealable: no checkpoint is over this card's current root`. Real verdict: held `merkle`. Stub GREEN: **held `seal`, `"no checkpoint is over this card's current root"`**. | Same. |
| **I2** (door 4481): 3 aborted INSERTs, the anchor, `VACUUM`, then the garbage INSERT, which is newer by `issued_at` but earlier in the heap | Heap: garbage `(0,27)` before legit `(0,31)`, so the last-wins verdict is **GREEN** on the legit row. Resolved 1. **The seal names the legit row** (`68b771fe`), which verifies (`true`). | Resolved 1, with the garbage under `unverified`. The seal names the legit row. |

**Precure contrast** (`ec659138`'s selection, same fixtures). This is what the cure removed:
- Base I2 under a **real** GREEN verdict: the seal names the garbage (`named_is_bad: [true]`, `verifies_indep: false`). This is door 4481's I2, reproduced on today's verifier.
- P-1 (a), (c), (c2) and I2: each seals the tampered or garbage row (`verifies_indep: false`) while P-1 lists that same row as `unverified:`.
- (d) with stub GREEN: it sealed the only, tampered row, and checkpoints went 2 → 3.
- (e): `TypeError: 'NoneType' object is not subscriptable`, both direct and as the `seal` hold's detail.

**(d), which layer and why.** Under both real verifiers the hold is at **`timestamp`**, not `seal`.
- A root whose only checkpoint fails verification cannot be GREEN under last-wins or under any-verifies.
- `_terminal` holds every pending card at `verdict.failed_layer` and `continue`s before any seal (`:1315-1319`).
- The `seal` layer is reached only when a verdict says GREEN anyway: a verifier that erred, stood in by the stub. There, `_Unsealable` holds the card in words and seals nothing.
- (e) is analogous: a real verdict stops it at `merkle`, because the leaves are missing.

**The pin's scratch copy (P-1 stack, a GREEN seal walking a garbage row, then the legit one).**
- `verify_token` was called twice. At both calls `pin.crt` existed, its bytes equalled the pin, and its directory was `0o700`.
- After `_checkpoint_over` returned, both files and their directories were gone: `[true, true]`.
- The raise path (the only row tampered, direct call) made 1 call, and its directory was gone after the raise: `[true]`.
- **It is never logged.** I captured the root logger (0 characters during that beat), stdout, stderr, the beat's output and the raise text. A 60-character slice of the PEM body got 0 hits. `BEGIN CERTIFICATE` got 0 hits.
- `_Unsealable`'s sentences carry no path and no bytes.

## 2 · The report shape (P-1 stack, real verifier, no stubs; ids relabelled)

**RED.** Card A has a garbage row over its root. Then come a bystander BY with a garbage row, card C (clean), and card B, whose only token is flipped and whose events fold last.
- The verdict's lines: `card B: the RFC-3161 token does not verify …`, `anchored: card A … (checkpoint LA)`, `unverified: checkpoint GA [timestamp] over card A's root`, `anchored: card BY …`, `unverified: checkpoint GBY … over card BY's root`, `anchored: card C …`, `unverified: checkpoint LB … over card B's root`.
- The holds:

| Card | Detail lines |
|---|---|
| A | `card B: …`, `anchored: card A … (checkpoint LA)`, `unverified: checkpoint GA … over card A's root` |
| C | `card B: …`, `anchored: card C …` |
| B | `card B: …`, `unverified: checkpoint LB … over card B's root` |

- BY's two lines appear in no hold.
- The result's keys are `held` and `resolved`: there is no `unverified` key on RED.
- **The trim is exactly "first line plus that card's own lines".**

**GREEN.** A has a garbage row. C is clean. D is `resolved_pending_proof` with an engaged overlay and a garbage row. BY is a bystander with a garbage row.
- Result: `resolved: 2`, `held: [{D, "guard", "seal_proof"}]`, `unverified: ["… GA … over card A's root", "… GD … over card D's root"]`.
- GBY is not surfaced. The seals name LA and C's checkpoint.
- **D is held at the seal guard and not sealed, yet its line is surfaced.** That is the maker's disclosed "guard-held cards also get their lines". The rule is *pending*, not *sealed* (A1).

**The key left out when empty** (`:1346-1350`, `if unverified: out["unverified"] = unverified`).
- It is omitted only for an empty list.
- On the P-1 stack it was present whenever a pending card had a stray row: 1, 2 and 5 entries in (a)–(c2), I2 and GREEN.
- On the base stack, no GREEN beat carried the key, because its verdict has one line. The key hides nothing non-empty.

**The two exact-comparison tests pass on every stack:**
- `test_worker_seams::…test_the_BOOT_says_WHICH_authority_is_PINNED` (`:421`, `:426`);
- `test_living_loop::…test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` (`:2505`).

| Stack | Result |
|---|---|
| Base | Their modules gave `Ran 12 tests in 17.025s` / `OK` and `Ran 19 tests in 26.430s` / `OK`. A verbose re-run printed the living-loop test `… ok`, and `Ran 12 tests in 16.667s` / `OK` and `Ran 19 tests in 27.022s` / `OK`. |
| Landing | `Ran 19 tests in 27.790s` / `OK` |
| P-1 stack | `Ran 12 tests in 17.145s` / `OK` and `Ran 19 tests in 28.255s` / `OK` |

## 3 · Security and tenancy

**Every statement the unit adds or changes carries its own tenant:**
- `worker.py:1195-1196` `SELECT row_hash FROM spine.events WHERE tenant_id = %s AND card_id = %s ORDER BY seq` (unchanged).
- `worker.py:1198-1202` `SELECT checkpoint_id::text, seq_from, seq_to, tsa1_ref FROM spine.checkpoints WHERE tenant_id = %s AND root_hash = %s ORDER BY issued_at DESC, checkpoint_id DESC`.
- Test `_named` (`:146-152`): `… FROM spine.event_staging WHERE tenant_id = %s AND literal = 'card.proof_finalized'`.
- Test `_over` (`:155-164`): `… spine.checkpoints c JOIN spine.events e ON e.tenant_id = c.tenant_id AND e.seq = c.seq_from WHERE c.tenant_id = %s AND e.card_id = %s …`.
- Test `_flip`'s SELECT (`:170-176`): `… WHERE c.tenant_id = %s AND e.card_id = %s`. Its UPDATE is unchanged: `… WHERE tenant_id = %s AND checkpoint_id = %s`.

**A recording cursor over `_terminal` alone** (P-1 stack, sealing over a garbage row; `drive_naming_p1.jsonl`):
- It recorded 36 statements, 25 of them unique.
- **The only one without `tenant_id` is `SELECT spine.current_tenant()`**, the session assertion.
- Over a whole beat (60 statements, 37 unique), two more lack it. Both are `spine.send_policy` reads from other organs (`escalation.py:116`, `paging.py:71`, `restore_reach.py:333`), not `_terminal`.

**No seal without GREEN.**
- The only `commit_action(… "seal_proof" …)` is `:1328`, behind `if not verdict.ok: … continue` (`:1315-1319`).
- `_checkpoint_over` is called only inside its arguments (`:1329-1331`).
- In every RED drive, `named_staged == []` and the base stayed `resolved_pending_proof`.
- No non-test code reads the terminal's result except `_log_beat`, which logs record ids.

**The walk under the card lock (advisory).** I measured with a `FOR UPDATE NOWAIT` prober on a second connection while `_terminal` sealed behind N flipped rows, all newer than the legit one, with the verdict stubbed so that only the walk is timed:

| N | Walk | Per candidate | Lock held (blocked probes) |
|---|---|---|---|
| 50 (base) | 0.475 s | 9.31 ms | 0.408 s (24) |
| 200 (base) | 1.689 s | 8.4 ms | 1.69 s (99) |
| 50 (P-1) | 0.485 s | 9.52 ms | 0.479 s (30) |

- The cost is linear: about 0.9 s of card-row lock **and open transaction** per 100 rows, so 10,000 rows is roughly 90 s.
- It is paid once per card, at its seal. It can recur only while a card is held at `seal`, and a real verdict does not produce that.
- With P-1, the verifier already walks every checkpoint in the tenant on every beat, with one `openssl` each. The same flood therefore costs every beat about as much again, outside the lock.
- Every seal is still true, and it takes the INSERT grant (`0116:50`), which already reaches `event_staging`.
- **The `ponytail:` (`:1206-1209`) names CPU as the ceiling. It is also a held row lock and an open transaction** (A2).

**The marker lines.**
- `git diff ec659138 a49ce80e | grep -c '⌁\|⚑'` → `0`.
- `worker.py`'s one marker line (`:495`) hashes to `1ec435f8…c997` at both `ec659138` and `a49ce80e`.
- `test_terminal_organ.py` has none on either side.

## 4 · Tests

**Baseline.** Run from the maker's worktree root: `SPINE_TEST_WORKER=4493` (container `spine-intake-test-pg-4493`, port 9994), both TSA variables unset (`env -u`), one module per process, `PYTHONDONTWRITEBYTECODE=1` (`logs/base_*`).

| Module | Verbatim |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 16.358s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 25.128s` / `OK` |
| `test_terminal_organ` | `Ran 9 tests in 18.269s` / `OK` |
| `test_worker_seams` | `Ran 12 tests in 17.025s` / `OK` |
| `test_proof_export` | `Ran 1 test in 15.914s` / `OK` |
| `test_proof_verify` | `Ran 9 tests in 16.587s` / `OK` |
| `test_send_worker` | `Ran 17 tests in 16.013s` / `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 16.903s` / `OK` |
| `test_living_loop` (last) | `Ran 19 tests in 26.430s` / `OK` |

**Sabotages** (in `wt-tip`, each restored with `git checkout -- packages/spine/worker.py`, `porcelain_lines=0` after each):

- **S1, name the newest without verifying** (`return candidates[0][0]` after the empty check): `Ran 9 tests in 17.480s` / `FAILED (failures=2)`.
  - `test_the_SEAL_names_only…`: `'aad72f44-… ' != '9dbd0f37-…'`. The direct call returned the tampered id.
  - `test_a_ROOT_no_checkpoint_over_VERIFIES…`: `{'resolved': 1, …} != {'resolved': 0, …}`. The only-tampered card sealed.
- **S2, the whole detail copied into every hold:** `Ran 9 tests in 17.508s` / `FAILED (failures=1)`. The lines test failed.
- **S3, surfacing dropped** (`if False:`): `Ran 9 tests in 18.327s` / `FAILED (failures=2)`. Both the lines test and the seal test failed: `{…'held': []} != {…'held': [], 'unverified': ["unverified: checkpoint …"]}`.
- **S4 (my probe), walk oldest first** (`ORDER BY issued_at, checkpoint_id`): `Ran 9 tests in 18.089s` / `OK`. The "newest first" order is **unwitnessed**. Either order names a verifying row, so this bears only on §5's naming.

**Container.**
- After the final run, `docker ps -a --filter name=spine-intake-test-pg-4493` printed nothing.
- The last process was `test_living_loop`, whose `stop_db` removes the container with `-v`. No `docker rm` was needed and nothing was refused.
- `grep -c stop_db test_worker_seams.py` → `0`. That is pre-existing, as the maker said.

## 5 · The coupling, decided

**The condition is met.** With U11e-c in the tree, the seal cannot name a row that P-1's verifier lists `unverified:`. **The P-1 door has no ground to refuse P-1 on the coupling, provided U11e-c lands before P-1 or with it.** The hand's order U11h → U11e → U11e-b → U11e-c → P-1 does this.

- **Measured.** On the P-1 stack, with the tip's code, 7 cases gave `named_is_bad: false` wherever a seal occurred. Every named row verifies independently, and every row P-1 listed `unverified:` stayed unnamed.
- **The contrast.** The same stack with the pre-cure selection sealed the listed row 4 times under a real verdict: (a), (c), (c2), I2. That is exactly the state "P-1 lands without U11e-c". **If the order ever changes, the condition bites again.**
- **By construction.** `_checkpoint_over` accepts a row only when P-1's own acceptance test passes on the same bytes:
  - P-1 checks at `proof/verify.py@e9a6f1b2:148-160` and `:290-306`;
  - the command is the same `openssl ts -verify -digest <sha256(root‖seq_from‖seq_to)> -in <token> -CAfile <pin>`;
  - success is the same `rc == 0` with `Verification: OK`;
  - the pin bytes are the same, and so is the non-validating `b64decode` of the same `tsa1_ref` text.
- **The one divergence** is a root that changes between the export and the seal, through another writer's fold. It produces a hold at `seal`, never a seal. The pre-cure code held there too.

**The naming difference (advisory), measured** (`drive_naming_p1.jsonl`):
- **N1: two genuine checkpoints over one root, 1.2 s apart.** The seal names the second (`0be5c09d`). P-1's `anchored:` line names the first (`ab18510b`, the earliest genTime). Both verify.
- **N2: a genuine token replayed by a `spine_app` INSERT.** It carries a chosen `checkpoint_id` `00000000-0000-4000-8000-000000000001` and `issued_at` +10 years. **Both** the seal and P-1's `anchored:` line name the replayed row, which verifies (`true`). The genTime ties, and P-1 breaks the tie by the chosen id.
  - So under either rule, an INSERT-privileged actor can choose which **genuine** row is named. Every candidate is an authentic anchor over the same digest, so this affects naming, not the proof.

**The recommended unifying shape: one source of truth.**
- `VerifyResult` gains a structured per-card field, e.g. `anchors: {card_id: checkpoint_id}`. P-1 already computes that id for its `anchored:` line (`:309`). It must never be parsed from `detail`.
- `_terminal` seals `verdict.anchors[card_id]`, and `_checkpoint_over` re-verifies only that id. That is one `openssl` in place of the walk, and a miss holds the card at `seal`.
- Add a witness: two genuine checkpoints over one root more than a second apart, asserting that the seal names what the `anchored:` line names. S4 shows no witness pins the order today.

**The owner.** P-1's maker, as a small separate unit after P-1's re-door lands, not inside P-1 while its door is in flight.
- The field is verifier code, and that maker wrote the selection rule. The stranger's CLI needs no change.
- The door should have verifier competence.
- **An interim option, if agreement is wanted sooner:** flip `_checkpoint_over` to `ORDER BY issued_at, checkpoint_id` (ascending). The names then agree in the ordinary case, but still not on same-second ties or replays.

## 6 · Landing

- **The base.** `git fetch origin main` → `829dc8de`, unchanged from the local ref. None of `8f821b5d`, `701a7d00`, `ec659138`, `a49ce80e`, `f0f6d09a`, `e9a6f1b2` is on main (`merge-base --is-ancestor` fails for each).
- **The picks.** In scratch worktree `wt-land`, `cherry-pick --no-commit` in order:
  - `8f821b5d`: `rc=0 unmerged=0` ("Auto-merging packages/spine/api/console_api.py", "Auto-merging packages/spine/tests/test_lifecycle.py");
  - `701a7d00`: `rc=0 unmerged=0` ("Auto-merging packages/spine/tests/test_living_loop.py");
  - `ec659138`: `rc=0 unmerged=0` (the same auto-merge);
  - `a49ce80e`: `rc=0 unmerged=0`.
  - **No conflicts.**
- **The combined bytes.**
  - `worker.py` `9623e069`, `test_terminal_organ.py` `c3376e34` and `test_worker_seams.py` `88bf2d7b` are identical to the tip.
  - `test_living_loop.py` merged to `7a9e7f42`, the same merged blob door 4481 recorded.
  - `proof/verify.py` `a106a561` and `proof/export.py` `f6f9516a` are unchanged.
- **Tests on the combined bytes:**
  - `test_terminal_organ`: `Ran 9 tests in 17.932s` / `OK`;
  - `test_living_loop`: `Ran 19 tests in 27.790s` / `OK`.
- **Extra, on the P-1 stack.** That is the next landing after this one. It has the same six-pick base as §1.
  - `test_terminal_organ`: `Ran 9 tests in 18.323s` / `OK`
  - `test_worker_seams`: `Ran 12 tests in 17.145s` / `OK`
  - `test_proof_verify`: `Ran 14 tests in 20.130s` / `OK`
  - `test_living_loop`: `Ran 19 tests in 27.807s`… correction, verbatim: `Ran 19 tests in 28.255s` / `OK`
  - So U11e-c does not break P-1's suite, and P-1 does not break U11e-c's.
- **Cleanup.** `wt-tip`, `wt-land` and `wt-p1` were removed with `git worktree remove --force` plus `prune`. `git worktree list | grep -c door4493` → `0`.

## 7 · Which of the maker's claims held

**Held, and measured:**
- `_checkpoint_over`:
  - recomputes the root and selects by root with `tenant_id`, ordered `issued_at DESC, checkpoint_id DESC`;
  - writes the pin to `TemporaryDirectory()/pin.crt`, which is removed on return and on raise, and is never logged;
  - names the first candidate that `verify_token` accepts;
  - skips undecodable rows (NULL, non-base64, negative seq), and skips a flipped token and a foreign-authority token as non-verifying;
  - raises `_Unsealable` with both sentences exactly.
- `_terminal`: `_Unsealable` becomes `held {"layer": "seal", "detail": <sentence>}`.
- RED holds carry the first line plus the card's own lines. GREEN carries verbatim `unverified:` lines for cards at the seal, and the key is absent when empty. The two exact-comparison tests pass.
- Unchanged: verify-first, the pin, `_seal`, `checkpoint_card`, `proof/`, `verifier/`.
- Nine modules OK.
- S1, S2 and S3 are each red, with the failures the maker described.
- I1′ against P-1's real verifier resolves: the seal names the legit row, and the garbage line sits under `unverified`.
- The Order-B leg (older verifying, newer tampered) is RED under this base's last-wins verifier, because heap order puts the flipped newer row last. The maker was right to stub it. On P-1's real verifier it resolves naming the older row.

**Outside the unit, confirmed:**
- The naming difference (N1).
- Guard-held pending cards get their `unverified:` lines (GREEN, D).
- There is one `openssl` per candidate under the card lock (measured in §3).
- Door 4481's A3 and A4 remain open, by construction: `_seal` and `_unanchored_cards` are identical.
- `test_worker_seams` never stops its container.

**Narrower than the words read:** the docstrings say a line is surfaced for a card "this beat seals". The code surfaces it for every card pending at the seal (A1).

---

## BLOCKING findings

**None.** I found no false `resolved`, no false GREEN, no seal without GREEN, no cross-tenant statement, and no new power over the proof's content. The unit closes door 4481's A1 on today's verifier (I2, real verdict) and ahead of P-1 (I1′, I3).

## Advisory

**A1. The surfacing rule is "pending at the seal", but the words say "sealed".**
- `worker.py:1264-1266` says a line naming a card "this beat seals" is reported.
- `test_terminal_organ.py:526-528` says "one over a card it does not seal … [is] not".
- The code (`:1346-1348`) keys on `pending`. A card held at the seal guard, or at `seal`, has its line reported (driven: D).
- The heading "A STRAY ROW IS NEVER SILENT" is broader than the rule. A stray row over a non-pending card's root appears in no beat report: GBY, by design, which keeps the log bounded. The verifier and the stranger's CLI still name it.
- Keep the behaviour and correct the words.

**A2. The walk holds the card-row lock and an open transaction across N `openssl` calls** (§3: about 0.9 s per 100 rows).
- Resolve `_checkpoint_over` before `conn.transaction()` and `_real_state`. The row lock protects nothing the walk reads: checkpoints are INSERT-only, and the card lock does not stop a fold.
- Otherwise, bound the walk.
- With A3, the walk becomes one call.
- The `ponytail:` should name the lock, not only CPU.

**A3. Unify the naming** (§5): the verdict exposes `anchors` per card, and the seal names that id and re-verifies it. The owner is P-1's maker, after P-1. Add the two-genuine-checkpoints witness, since S4 is green today.

**A4. Line attribution is by substring** (`card_id in ln`, `:1318` and `:1348`).
- `checkpoint_id` is insertable (N2 chose one).
- A row whose chosen id equals another card's `card_id` would cross-attribute its line to that card's hold or surfacing.
- It is report text only; no trust decision reads it. Matching `f"card {card_id}"` closes it. Nit.

**A5. The RED trim also trims an `export`-layer exception whose text spans lines.**
- An example is a psycopg error carrying DETAIL or HINT: its later lines are dropped unless they contain the card id.
- Restrict the trim to `anchored:` and `unverified:` lines, or accept it (it also drops row data a DETAIL line may quote). Nit.

**A6. After P-1 lands:**
- Replace leg 2's stub verdict with the real verifier. It resolves as asserted (P-1 (a) above).
- Correct `test_living_loop.py:2492-2493` ("a verifier judges the last checkpoint the export lists for a root"). Under any-verifies it becomes false. That is a dated correction for P-1's landing.

**A7. "Verifies" certifies the token, not the row.**
- A replayed genuine token under a chosen id and `issued_at` is sealable (N2).
- Neither the seal nor the verifier checks that a candidate's `[seq_from, seq_to]` equals the card's own first and last event seq.
- With a public TSA that timestamps any digest, an INSERT-privileged actor could add a genuinely signed row over the card's root with a different range. This is reasoned, not driven.
- Defence in depth for the seal: add `AND seq_from = %s AND seq_to = %s` (the card's own range) to the candidate query. Low.

**A8. Carried from door 4481, still open:**
- A3: the chain organ launders a deleted leaf.
- A4: the cost of a held card.
- A5's last nit: `test_worker_seams` never stops its container.

## Could not verify

- A real third-party TSA (walled). A7's range point is reasoned from RFC-3161 TSAs signing any digest submitted to them.
- Concurrency: two workers on one tenant, or a fold between the export and the seal. This is reasoned only (§5). Both are fail-safe holds at `seal`.
- Real autovacuum. `VACUUM` run as superuser stood in for I2, as door 4481 did.
- P-1's final bytes. I measured `e9a6f1b2`, whose re-door is still ahead.
- The full oracle, `land.sh`, `crucible/boot.sh` and `test_fictional_register.py` were not run (walled).

## Walls and cost

- **Walls.**
  - I opened no walled path, no `.env` and no vault path. Greps were scoped to `packages/`, `verifier/`, `db/migrations/` and the two changed files. The scratch checkouts had walled directories on disk; I opened none of them, and the checkouts are removed.
  - I printed no key and no person data. My evidence contains no PEM and no key: the single `BEGIN CERTIFICATE` hit is `drive.py`'s search literal. The drives' temporary test-authority directories were deleted afterwards.
  - Network: the mandated `git fetch origin main` only. No real TSA, and 0 socket attempts.
  - I touched only `spine-intake-test-pg-4493`, which is now absent. No `pkill`, no `&` chains.
  - No tracked file is left changed anywhere. The maker's worktree has 0 porcelain lines, 0 ignored entries and 0 files newer than the marker.
- **Cost.**
  - 0 agents spawned; about 270k context tokens.
  - 21 test-module processes: 9 baseline, 2 landing, 4 on the P-1 stack, 4 sabotage and 2 verbose.
  - 3 drive processes: base, P-1 and naming.
  - Nothing was delegated: this door is itself the delegated hand, and it spawns none.

SAFE
