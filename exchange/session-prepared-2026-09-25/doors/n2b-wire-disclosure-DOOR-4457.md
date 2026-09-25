# DOOR 4457 · N2b: the export discloses the wire

**Door:** worker 4457 (Claude Opus 5.5), an independent checker. I built none of this, spawned no agents, and wrote this report only. Ruling 89 applies: only a BEHAVIOUR or SECURITY finding blocks. Date: 2026-09-24.

## 0 · Tip pinned

- **Branch:** `claude/n2b-wire-disclosure-4452` @ **`acf9e123b542d42d4dfd07f3e1df739d116a5dc9`**. I checked it with `git rev-parse HEAD` in `/Users/deepankerseth/Work/.libration-platform-worktrees/n2b-4452`. The parent is `e42126ca`, and `git diff --shortstat e42126ca acf9e123` gives `18 files changed, 181 insertions(+), 15 deletions(-)`.
- **`origin/main`:** `3beaedce4b57d8260f615558664f99920aefa3b7`. `git merge-base --is-ancestor dc4e613b origin/main` exits 0. `git diff --stat e42126ca dc4e613b` touches only evidence and exchange docs plus `test_fictional_register.py`, so none of N2b's files differ.
- **The reviewed worktree was never written.** `git status --porcelain` was empty before and after every run. The `--ignored` listing had 20 entries before and 20 after, and no `.pyc` file is newer than my first script, because every run used `PYTHONDONTWRITEBYTECODE=1`.
- **Two instructions conflicted.** The brief says the worktree is read-only ("write nothing there") and also asks for sabotages "in place" restored with `git checkout`. I kept the wall. Tests ran read-only in the reviewed worktree. Sabotages ran in a detached scratch worktree of the same commit `acf9e123`, so the bytes were identical. I created that worktree and removed it (`git worktree list | grep -c door4457` gives `0`).
- **Database:** `packages/spine/tests/db_util.py:24-27` gives container `spine-intake-test-pg-4457` on port `5501+4457 = 9958`. My scripts assert both values before connecting.

---

## 1 · Behaviour

**1a. All three drive moves out of `sending` carry both keys.** `said = {"wire": wires[channel], "channel": channel}` is built at `send.py:971` from the seam's declared `wire` and the row's own channel. It is spread into:
- the refusal move at `send.py:983-985` (`sending → failed`, `**said`);
- the ambiguity move at `send.py:988-990` (`sending → outcome_ambiguous`, `**said`);
- the accept move at `send.py:997-999` (`sending → _ACCEPT_STATE[channel]`, where `_ACCEPT_STATE` at `:147` maps sms to `gateway_accepted` and email to `dispatched`).

The seal adds both keys at `send.py:240-241`, `**({"wire": wire, "channel": channel} if wire else {})`. I measured this on my own export (§3, bundle A). There are 6 moves out of `sending`, and every one carries `wire == "fake"` and a `channel` equal to the row's `delivery_projections.channel`:
`{('email','dispatched','fake'): 3, ('sms','gateway_accepted','fake'): 1, ('sms','failed','fake'): 1, ('sms','outcome_ambiguous','fake'): 1}` and `lacking/false keys: []`.

**1b. Every mover out of `sending`.**
- `_move(` callers, from `grep -rn "_move(" packages/ verifier/ tools/ evals/ crucible/`:
  - `send.py:972` is `queued → sending` and carries no keys (by design).
  - `send.py:983`, `:988` and `:997` carry the keys.
  - `send.py:1497` is `record_dlr`. Its `expect` is the row's state, and the third key element in `_DLR_MOVE` (`send.py:1304-1315`) is only ever `gateway_accepted`, `dispatched` or `failed`, so it never leaves `sending`.
  - **`send.py:1585` is `mark_ambiguous`, `sending → outcome_ambiguous`, with no keys.** This is maker item (iv).
  - `workorder/store.py`'s `_move` is a different function, and `test_console_freeze.py:174` only calls `queued → sending`.
- Every non-test `UPDATE … delivery_projections`:
  - `send.py:207` is `_move` itself.
  - `send.py:952`, `send.py:1545` and `lifecycle.py:245` all have `AND state = 'queued'`. `send.py:1158` changes detail only, also under `state = 'queued'`.
  - `api/app.py:1003` is the fetch count and changes no state.
- In the migrations, `'sending'` appears only in the transition-guard edge lists. `0089:142-144` holds the four edges out of `sending`: `dispatched`, `gateway_accepted`, `failed`, `outcome_ambiguous`. No SQL function moves a row out of `sending`.
- Nothing else leaves `sending`.

**1c. The payload shape is stable for the fold and both verifiers.**
- `_seal` (`send.py:150-155`) always writes `"_actor": _ACTOR`, and `_ACTOR` at `:125` is `{"type","ref"}`.
- The fold's shape rule (`fold.py:428`, `if set(actor) != {"type", "ref"}`) is never reached by `wire`.
- The fold hashes the payload minus `_actor` with sorted-key canonical JSON (`fold.py:431-440`).
- `proof/verify.py:169` and `verifier/verify_libration_export.py:221` re-serialize `payload` without interpreting it.
- Measured key sets are `('channel','delivery_id','detail','from','to','wire')` on moves out of `sending` and `{delivery_id, detail, from, to}` on every other `delivery.state_changed`. That is two shapes of one literal, and both are lawful.
- 0002:65 carries no ruled band, and the fold, the `event_staging` triggers and the verifiers enforce none. `quarantined_total=0`, and both verifiers are GREEN (§3).
- The console ledger shows payload *keys* only (`console/ledger.py:57-62`), so it will list `wire`/`channel` but never the value.

**1d. The refusal is complete and echoes nothing but the channel.** I measured this with no database, since the refusal is the first statement of `_drive_queued` (`scratchpad/door4457/refusal_unit.py`):

| seam on the pass | result |
|---|---|
| `wire` missing (sms) | REFUSED: `the sms seam declares no \`wire\`: the export must say which wire answered each send (ruling 71 — a fake's states disclosed as a fake's), and a guessed wire would be that undisclosed answer; refusing before any row moves` |
| `wire = None` | REFUSED (same sentence) |
| `wire = ""` | REFUSED (same sentence) |
| `wire = b"fake"` | REFUSED (not a `str`) |
| explicit subclass of `SmsAdapter` or `EmailAdapter` with no `wire` | REFUSED (`the email seam …`). `'wire' in vars(SmsAdapter)` is `False` and the annotations are `{'wire': 'str'}`, so there is no inherited default |
| both seams bare | REFUSED: `the email/sms seam declares no \`wire\`…` |
| `wire = "   "` | **passes** (advisory A4) |
| declared sms with email seam `None` | passes: a `None` seam is skipped, as its rows are `unroutable` |

I planted a seam whose `secret` attribute is `TOKEN-XYZ…` and whose custom `__repr__` returns `SEAM-REPR…`. `leak=False` in every row, because the sentence carries only the sorted channel keys.

**1e. Maker item (iii), the refusal after the fence: honest, recoverable, advisory.** Before the refusal fires in `run_send`, the fence moves the outbox `pending → claimed → executed` (`dispatch.py:721`, `:829`). The dispatch transaction then moves the notice `approved → dispatching`, seals `notice.dispatched` and mints the rows (`send.py:612-679`). **No delivery row is moved and no wire is touched.**
- Maker's witness (`test_send_worker.py:876-936`): every row is `queued`, both `sent` lists are empty, and 0 `delivery.state_changed` are staged.
- My `staged_on_refusal.py`: `new on the refusal: {'notice.dispatched': 1} | outbox: executed`.

This is not BEHAVIOUR under the brief's line. It is also the same after-the-fence position as the four pre-existing refusals in `_drive_queued`: no approved artifact, no signed words, a hash mismatch, and the belt (`send.py:847-872`).
- **Recovery by `resume_send` works.** Measured in [C]: `{'accepted': 2, …}`, and the notice is `notice_active`.
- **In the worker (measured in [D]).** A beat with an undeclared seam returns `errors.dispatch = ValueError: the sms seam declares no \`wire\`…`. It has **no `dispatch` key**, sends no bytes, leaves the outbox `executed`, and leaves the notice `dispatching` with its row `queued`.
- **The next declared beat** drives that row through `release_deferred`: `'released': [{… 'accepted': 1 …}]`. **But the notice stays `dispatching`.** `release_deferred` never calls `_activate`, and the worker never runs `resume_send` (`worker.py:176`). This already happens after a crash under schedule (i) (the stranding existed before N2b); the refusal is a new, config-driven way in.
- **Where a pre-fence check would go:** the top of `run_send`, before `claim_for_send` (`send.py:500`). Put the same check at the head of `release_deferred` before its scan (`send.py:1105`) and in `resume_send` before `verify_hold_epoch` (`send.py:1048`). Keep `send.py:826-835` as the belt. Then an undeclared seam leaves the outbox `pending` and the notice `approved`.
- **This is not owed now.** `main()` hands `run_forever` no seam at all (`worker.py:1725-1732`: `worker: wires unconfigured — sms (no provider), email (no provider)`). Only tests and hand runs reach the refusal. The check is owed before the first real adapter lands. (A2.)

**1f. Maker item (iv), the sweeper's move: advisory.** Bundle B in §3 contains the swept delivery's two seals, verbatim:
`{"detail": null, "from": "queued", "to": "sending"}` and `{"detail": "stuck in sending > 300s", "from": "sending", "to": "outcome_ambiguous"}`.
Neither carries a `wire` or a `channel`, and both verifiers are GREEN over the bundle.

**What an auditor concludes from the bundle alone:** this delivery was handed to *some* wire and its outcome is unknown. Nothing says which channel, or whether bytes could have reached a real provider. That is exactly the "fake's state" ruling 71 wants disclosed (`RULINGS_2026-09-24.md:415-416`), and it is not disclosed here. An auditor could only infer it from sibling deliveries, and a bundle whose only send was swept has none. DLR moves (`record_dlr`) carry no keys either. They are still attributable, because their delivery's answered move out of `sending` carries the keys and the two join by `delivery_id` inside the bundle. So only histories that never got an answer lack the disclosure.

**Smallest cure:** pass `**said` on the `queued → sending` move (`send.py:972-973`). `said` already exists one line above, at `:971`. Every delivery that reaches the wire then seals which wire and channel took it, a swept one included. The sweep's own seal can stay keyless (it is the sweeper's inference). A per-notice line is weaker, because `resume_send` and `release_deferred` can drive one notice through different seams from the pass that dispatched it. (A1.)

## 2 · Security and privacy: no finding

- **`wire` never enters `_actor`.** `send.py:155` writes `json.dumps({**payload, "_actor": _ACTOR})`. In bundle A the actors are `[('system_job', 'notify.send')]` and `any payload with _actor: False`. Sabotage S3, which moves `wire` into `_actor`, is quarantined by the fold (§4).
- **No default provider name.** The Protocols declare `wire: str` with no value (`sms.py:44`, `email.py:52`). An AST scan of `packages/spine/tests/*.py` found 23 seam classes. 22 declare `wire = 'fake'`; the 23rd is the deliberate `Undeclared` (`test_send_worker.py:900`). None subclasses a Protocol. "twilio" and "ses" appear only in comments.
- **The disclosure is per move.** It rides each `delivery.state_changed` payload. `notice.dispatched` is unchanged.
- **No real adapter, credential, network or address.** The added lines contain no import, no network client and no key. `SES-…` is a fake reference string. The only address the diff adds is `d1-wir-{i:02d}@example.edu`, and the SMS endpoints come from the pre-existing `+1555010xx` fixture.
- **Tenant legs.** Every statement of the maker's new SQL carries its tenant (`test_send_worker.py:889-927`): the `member_contacts` INSERT has a `tenant_id` column, and each UPDATE and the three SELECTs have `WHERE tenant_id = %s`. The removed living-loop SELECT carried one too, and `send.py` adds no SQL. Every statement in my scratch SQL carries `tenant_id = %s` (or the column on INSERT). `test_tenancy_guard` gives `Ran 11 tests … OK`.

## 3 · The verifiers over an export that carries the keys

- **The existing proof tests.** In `test_proof_export.py` and `test_third_party_verifier.py`, `grep -c "run_send|resume_send|release_deferred|delivery.state_changed|delivery_projections|_move("` returns 0 and 0, so neither has a delivery move.
- **The rehearsal.** In `test_full_loop_rehearsal.py`, every seam is `FakeWire` (`:227-235`, with `wire = "fake"`), passed at `:669-671`, `:746-749`, `:925-928` and `:938-940`. Step ⑩ folds, checkpoints, exports through the route and requires `verify_export(...).ok` (`:952-975`). So `verify_export` does run over moves out of `sending` that carry the keys, and the module gives `Ran 1 test in 16.616s` / `OK`.
- **My own mint** (`scratchpad/door4457/door_export.py`) used the send-worker fixture, the proof tests' local TSA (`test_proof_export._generate_local_tsa`) and the story's fold → `checkpoint_card` → `export_card` → `write_export`/`read_export` path, with worker 4457. Verbatim:

```
[A] run_send: {'notice_id': '8590e0b9-…', 'accepted': 4, 'failed': 1, 'ambiguous': 1, 'unroutable': 0, 'withheld': 0, 'suppressed': 0, 'deferred': 0, 'withdrawn': 0}
[A] fold={'sealed': 16, 'quarantined': 0} quarantined_total=0 cards_checkpointed=1 null_card_events=0 events=16
[A] proof/verify.py verify_export (no head): VerifyResult(ok=True, failed_layer=None, detail='1 anchored card(s); all 16 events covered and verified (HEAD NOT PINNED — a deleted trailing card is undetectable; pin the head out of band to close it)')
[A] proof/verify.py verify_export (head pinned): VerifyResult(ok=True, failed_layer=None, detail='1 anchored card(s); all 16 events covered and verified (head pinned and reached)')
[A] verifier/verify_libration_export.py rc=0 stdout='GREEN: 1 anchored card(s); all 16 events covered and verified against your CA bundle(s) (HEAD NOT PINNED — a deleted trailing card is undetectable; pass --head SEQ:ROWHASH_HEX to close it)' stderr=''
[A] verifier/verify_libration_export.py --head rc=0 stdout='GREEN: 1 anchored card(s); all 16 events covered and verified against your CA bundle(s) (head pinned and reached)' stderr=''
[A] moves out of sending: 6 | lacking/false keys: []
[A] (channel, to, wire) counts: {('email', 'dispatched', 'fake'): 3, ('sms', 'gateway_accepted', 'fake'): 1, ('sms', 'failed', 'fake'): 1, ('sms', 'outcome_ambiguous', 'fake'): 1}
[A] moves into sending: 6 | any carrying wire: []
[B] mark_ambiguous swept: 1
[B] proof/verify.py verify_export (head pinned): VerifyResult(ok=True, failed_layer=None, detail='2 anchored card(s); all 22 events covered and verified (head pinned and reached)')
[B] verifier/verify_libration_export.py --head rc=0 stdout='GREEN: 2 anchored card(s); all 22 events covered and verified against your CA bundle(s) (head pinned and reached)' stderr=''
[B] moves out of sending in bundle B lacking keys: [{'to': 'outcome_ambiguous', 'from': 'sending', 'detail': 'stuck in sending > 300s'}]
```

- **The assertion held for bundle A:** every move out of `sending` carries both keys and `wire == "fake"`. Bundle B adds the sweep on purpose to measure item (iv). Its one keyless move is the swept one.

## 4 · Tests (worktree root, `SPINE_TEST_WORKER=4457`, one module per process)

**The mandated eleven**, run in order on `acf9e123` in the reviewed worktree:
```
test_tenancy_guard        Ran 11 tests in 16.174s   OK
test_suite_integrity      Ran 6 tests in 22.657s    OK
test_send_worker          Ran 18 tests in 16.239s   OK
test_send_deferral        Ran 9 tests in 15.824s    OK
test_confession           Ran 53 tests in 21.276s   OK
test_notify_compose       Ran 23 tests in 30.787s   OK
test_cascade_wire         Ran 12 tests in 15.803s   OK
test_epoch_hold           Ran 10 tests in 47.460s   OK
test_stop_during_hold     Ran 7 tests in 15.869s    OK
test_full_loop_rehearsal  Ran 1 test in 16.616s     OK
test_living_loop          Ran 18 tests in 24.917s   OK
```

**The other seven modules the diff touches:**
```
test_channel_suppressions Ran 13 tests in 46.720s   OK
test_consent_carveout     Ran 2 tests in 15.394s    OK
test_lifecycle            Ran 17 tests in 16.435s   OK
test_notice_page          Ran 18 tests in 19.330s   OK
test_policy_floors        Ran 5 tests in 15.478s    OK
test_q34_q35              Ran 3 tests in 15.661s    OK
test_revoked_during_hold  Ran 7 tests in 15.855s    OK
```

**Five adjacent modules** the diff does not touch but that read the same seals or exports:
```
test_cascade_cancel       Ran 20 tests in 16.882s   OK
test_console_freeze       Ran 15 tests in 16.391s   OK
test_proof_chain          Ran 2 tests in 15.165s    OK
test_proof_export         Ran 1 test in 15.332s     OK
test_third_party_verifier Ran 10 tests in 16.218s   OK
```

**Sabotages**, in a scratch worktree of `acf9e123`. Each was restored with `git checkout -- packages/spine/notify/send.py`, and `git status --porcelain` was empty after each (`restored; post-status []`).
- **S1: drop `"wire"` from the payload** (`send.py:241` → `**({"channel": channel} if wire else {})`).
  `test_living_loop`: `Ran 18 tests in 24.835s` / `FAILED (failures=1)`, `FAIL: test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`, `AssertionError: Items in the first set but not the second: ('sms', 'gateway_accepted', None) ('sms', 'failed', None) ('email', 'dispatched', None) …: a move out of \`sending\` in the export does not say which wire answered it`.
- **S2: remove the refusal** (deleted `send.py:830-835`).
  `test_send_worker`: `Ran 18 tests in 16.430s` / `FAILED (failures=1)`, `FAIL: test_a_seam_that_declares_NO_WIRE_is_refused_before_ANY_row_moves`, `AssertionError: ValueError not raised`.
- **S3: move `wire` into `_actor`** (in `_seal`).
  `test_living_loop`: `FAILED (failures=1)`, raised at `self.assertEqual(b2["chain"]["quarantined"], 0)` → `AssertionError: 3 != 0`.
  `test_full_loop_rehearsal`: `Ran 1 test in 16.826s` / `FAILED (failures=1)`, with a SEALED_CHAIN multiset mismatch.

**Container.** Once all runs were done, `docker ps -a --filter name=spine-intake-test-pg-4457` still listed `spine-intake-test-pg-4457 Up 16 seconds`, left by the adjacent run. I removed it with `docker rm -f -v spine-intake-test-pg-4457` (rc 0), and the listing is now empty. I touched no other container.

## 5 · The N1 collision (maker item i)

- **Scratch worktree** of `origin/main` @ `3beaedce`, which I created and then removed:
  - `git cherry-pick --no-commit 34e859fe` gave `rc=0`;
  - `git cherry-pick --no-commit acf9e123` gave `rc=0`;
  - `git diff --cached --stat` gave `20 files changed, 393 insertions(+), 17 deletions(-)`, with no conflict.
- **The file sets are disjoint.** `comm -12` of the two commits' file lists gives `0`, so the reverse order cannot conflict either.
- **The combined bytes match each tip.** `git diff acf9e123 -- <N2b's 18 files>` and `git diff 34e859fe -- worker.py test_worker_seams.py` are both empty.
- **On the combined bytes:**
```
test_worker_seams  Ran 4 tests in 15.620s   OK
test_send_worker   Ran 18 tests in 16.284s  OK
test_living_loop   Ran 18 tests in 25.376s  OK
```
- **N1's fakes need no `wire`, because N1 has none.** In `test_worker_seams.py` at `34e859fe`, `grep -c "def send|adapter|email_adapter|wire"` gives `0`. N1's `main()` adds only `sign=` and passes no seam, and its wires line is byte-identical.
- I also scanned eight other in-flight `claude/*` branches. None adds a seam-shaped fake beyond `origin/main`'s set.

## 6 · `REHEARSAL.md` (maker item ii): advisory

What a hand running the blocks today gets. The rehearsal's own copies are not changed, and none of the three `class Wire:` blocks declares `wire`.
- **`:310` (§5, the wire):** `run_send` passes the fence and the dispatch transaction, then raises `ValueError: the sms seam declares no \`wire\`: …`. `BYTES WENT TO` never prints, and the notice is left `dispatching` with its rows `queued`.
  Re-running the block does not recover. It inserts a fresh outbox item, and the fence refuses because the notice is no longer `approved`. I measured the same shape in [C]: `EpochStale notice '…' is 'dispatching' with approval …`. The hand needs `resume_send`.
- **`:389` (§6, the confession):** the same `ValueError`. The apology does not go, `confession_reach` never prints, and the confession notice is left `dispatching`.
- **`:532` (§7, the freeze):** the frozen leg still prints exactly what the document says. [C] verbatim: `REFUSED: the tenant send FREEZE is live (§5.6.3's kill switch): no wire proceeds while it holds` / `BYTES WENT TO: []`, because the fence refuses before `_drive_queued`.
  The document's "Re-run the block above" after the lift raises the uncaught `ValueError` instead of printing two numbers. [C]: `re-run after lift: ValueError: the sms seam declares no \`wire\`…`, `BYTES WENT TO: []`, the outbox `executed`, the notice `dispatching`.

So the maker's "three snippets hit the refusal" holds for `:310`, `:389` and the second leg of `:532`.

**Judgement.** A dated note is enough, provided it sits **immediately before each of the three blocks**, not once at the top. The failure is not idempotent: a first run strands the notice `dispatching`, and a corrected re-run is refused at the fence. Each note should say to add `wire = "fake"` to `class Wire`, and that if the block was already run the recovery is `resume_send(conn, tenant_id=T, notice_id=…, adapter=w)`.

Editing the snippet bytes in place would falsify the document's own claim (`:742-744`, "run against `0f46c56` … reproduced from that run"). So the choice is either dated notes or a re-measurement at a new commit.

`REHEARSAL.md` is crucible-bound. `crucible/BOOK_0_MANIFEST.md:225` records `4a8555401b7f…bdb29 36744 REHEARSAL.md`, which equals today's `shasum -a 256`. Any note adds it to the stamp's drift set. At least five bound files have already changed since stamp `08dd625`: AGENTS.md, CLAUDE.md, FORKS.md, crucible/boot.sh and fix_plan.md, measured with `git diff --stat` over the non-walled bound paths. The next `--freeze` re-stamps them; I did not run `boot.sh`.

**No test executes the snippets.** `grep -rln REHEARSAL` over `packages/ verifier/ tools/ evals/ scripts/ infra/` returns only a sentence in the docstring at `test_full_loop_rehearsal.py:109`, plus records and the manifest in `evals/` and `crucible/`.

## 7 · Claims against evidence

| maker claim | verdict | evidence |
|---|---|---|
| `_drive_queued` refuses a missing, `None` or empty `wire` by name, before any row moves | **Held** for delivery rows | §1d table; §1e shows the notice and outbox have moved and `notice.dispatched` is staged in `run_send` (A5) |
| `_move` seals `wire` + `channel` in the payload on the three moves out of `sending`, never in `_actor` | **Held** | §1a, §1b, §2; S3 |
| Protocol `wire: str` has no default | **Held** | `vars()` and `__annotations__` (§1d) |
| `wire = "fake"` on 22 fake classes in 15 modules | **Held** | AST scan: 22 of 23, the 23rd the deliberate `Undeclared`; 15 files |
| Refusal witness: "moves nothing, sends nothing, **seals nothing**", then the declared pair resumes all four | **Held except "seals nothing"** | No `delivery.state_changed` is staged, but `notice.dispatched` is (`new on the refusal: {'notice.dispatched': 1}`) |
| The story reads `channel` and `wire == "fake"` from the exported payload with no database join | **Held** | `test_living_loop.py:1126-1136`; S1 goes red |
| Nine mandated modules plus eleven more OK | **Held as far as measured** | 23 modules OK on the tip, 3 on the combined bytes; the maker's own logs were not given to me |
| Four sabotages red | **Held** | S1, S2 and S3 reproduced (§4); "the refusal fires through the worker" reproduced in [D] (`errors.dispatch = ValueError …`) |
| The 0002:65 note is NULL, so no ruled band and no migration | **Held** | `0002_sealed_store.sql:65` = `('delivery.state_changed','delivery','v0',NULL)`; the literal table is insert-only (`0006:198-201`); no fold, trigger or verifier band check |
| (i) N1 may collide | **Did not happen** | §5 |
| (ii) three snippets hit the refusal | **Held, one qualified** | §6: the `:532` frozen leg is refused at the fence first |
| (iii) the refusal after the fence is recoverable; in the worker the item lands in `refused` and the raise in `errors["dispatch"]` | **Held with a nuance** | The beat returns **no** `dispatch` key, so the `refused` entry is dropped when `release_deferred` raises. A later declared beat drives the rows but leaves the notice `dispatching` ([D]) |
| (iv) the sweep and `queued → sending` carry neither key | **Held** | [B], [A] |

## BLOCKING findings

**None.** No move out of `sending` made by the drive lacks the disclosure. Both verifiers stay GREEN over bundles that carry it. The refusal moves no delivery row and touches no wire. No person-data, provider, credential or network path was added. The tenant legs are intact.

## Advisory (non-blocking under ruling 89)

- **A1 (item iv): seal the wire on the way in.** Pass `**said` on `queued → sending` (`send.py:972-973`). A swept or stranded delivery then discloses its wire and channel in the export. With it:
  - update the `_move` docstring (`send.py:163-172`) and the seal-shape comment at `test_notice_page.py:318-319`;
  - widen the living-loop witness to the moves into `sending`.

  This is owed before an AC-1 or N4 claim leans on an `outcome_ambiguous` row in an export.
- **A2 (item iii): hoist the refusal before the fence.** Place it at `send.py:500` (`run_send`, before `claim_for_send`), `send.py:1105` (`release_deferred`, before the scan) and `send.py:1048` (`resume_send`), and keep `:826-835` as the belt. It is owed before the first real adapter, not now. The same shape exists without this unit: under the worker, a notice left `dispatching` gets its rows driven by `release_deferred` but is never activated until an operator runs `resume_send` ([D]).
- **A3 (item ii): dated notes in `REHEARSAL.md`.** One immediately before each of the blocks at `:305`, `:356` and `:525`, naming `wire = "fake"` and the `resume_send` recovery. Do not edit the blocks in place. Expect crucible drift on `BOOK_0_MANIFEST.md:225` until the next freeze.
- **A4: a whitespace-only `wire` (`"   "`) passes** and would seal a blank-looking disclosure. `packages/spine/reasons.py::has_visible_character`, already used by the fold and the worker, is the one-word cure if wanted.
- **A5: wording.** The refusal sentence and docstring say "before any row moves", and the commit says "seals nothing". In `run_send` the notice and outbox rows have moved and `notice.dispatched` is sealed. "Before any delivery moves" would be exact.
- **A6: design note.** The refusal is pass-wide: a declared SMS seam does not send when the email seam is undeclared. A `None` seam is instead skipped and counted `unroutable` (`send.py:782-786`). This is deliberate and tested ("no partial dispatch"), and only a code defect in a seam class can reach it. The first real adapter's own tests should pin `wire`.
- **A7: `_move` keeps `channel` only when `wire` is truthy** (`send.py:241`). A future caller that passes `channel` alone would lose it without an error. Nothing does that today.

## Could not verify

- The maker's report and logs were not given to me. Every maker claim above was re-measured, not read.
- I did not run the full oracle (walled). 23 distinct modules ran on the tip, plus `test_worker_seams` on the combined bytes, and every one is green.
- Crucible drift was counted over non-walled bound paths only, hence "at least five". I did not run `crucible/boot.sh --verify` (walled).
- I did not render the console's Delivery ladder for a hand who hits the §5 refusal. §6 states row states only.

## Scratch artefacts (outside the repository; fictional data only)

`/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/door4457/`:
- scripts: `refusal_unit.py`, `door_export.py`, `staged_on_refusal.py`, `sabotage.py`, `run_mods.sh`, `run_sabotage.sh`;
- exports: `export-out/export-A.json` and `export-out/export-B.json`, signed by a throwaway local test TSA;
- logs: `logs/{tip,touched,adjacent,combined,sab}/` and `logs/door_export.log`.

Both scratch worktrees are removed, and no container named for 4457 remains.

SAFE
