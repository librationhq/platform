# DOOR 4613: the zero-audience rest (ruling 118; maker 4600; row `L-S7.zero-audience`)

Door 4613 (Opus 5.5, xhigh). I made none of this unit. I spawned no agents, landed nothing, and did not touch `main` or the branch. Every drive used fictional campuses and `FakeWire` (no provider, no network). The report was written at 2026-09-26 01:34:56Z (07:04 IST), read from `date`.

## 1 · The tip and the bytes

- **Tip:** `origin/claude/zero-audience-rest-4600` = `f564146ac435af5398096476b647d30890340c8b`, read with `git rev-parse` at 01:19Z and again at 01:34Z (unchanged). It is one commit on `df55890c781f5954432f26716b53dc9af962d1c4`.
- **`origin/main` has moved** to `ce2ecb52` since then. It is one records commit ("records: part 10 v3 of 2026-09-26 …"), which by its subject touches no path in this unit. I did not diff it. The landing re-cuts on main in any case.
- **Numstat** (`git diff --numstat df55890c HEAD`) matches the brief and the maker's §4: lifecycle.py 85/0, worker.py 32/7, dispatch.py 6/2, holds.py 36/2, test_terminal_organ.py 245/1, ARCHITECTURE_MAP.md 4/1.
- **The maker's §4 table is confirmed row by row.** I ran `git show HEAD:<f> | wc -l` and `| shasum -a 256 | cut -c1-16` on each file: 580 `4fb71fe14de594fc` · 2273 `fe4d7a53e75bf769` · 283 `e21ce6408aea9af1` · 1059 `429e8becb42f290d` · 1502 `fc3e449335700738` · 1425 `254eeef5fdada281`.
- **Untouched:** the statespec, `db/`, `evals/` and `web/`. `git diff --stat df55890c HEAD -- packages/spine/statespec db/migrations evals` printed nothing, and `git diff --name-only df55890c HEAD -- db/ | wc -l` printed `0`. There is no migration.
- **Worktrees:** I made three throwaway worktrees under `~/Work/.libration-platform-worktrees/`:
  - `door-4613` at the tip;
  - `door-4613-base` at `df55890c`, with the tip's witness file laid over it;
  - `door-4613-mut` at the tip, for the mutations.
  All three are removed (`git worktree remove`, exit 0 each; `--force` for the base worktree, which carried my overlay).
- **Container:** `spine-intake-test-pg-4613` (port 10114). At the end, `docker ps -a --filter name=spine-intake-test-pg-4613` printed nothing.

## 2 · The reading (item 1)

**Where the rest happens.** The ruling acts on one move, `active → resolved_pending_proof`.
- `commit_action(… "resolve_pending_proof" …)` has one production caller, `worker.py::_terminal` (:1406). A grep of every `resolve_pending_proof` in product code found no other writer. No SQL writes `base = 'resolved_pending_proof'` directly.
- The other terminals in the model (`close_unverified`, `late_not_campus`, `merge`) have no performer outside the statespec.
- The new clause is read immediately before that one caller: `worker.py:1396-1405`.

**What can be live at the gate.** The gate is `active · verified_resolved · protect_complete`.
- `protect_complete` requires `not live_notice`, and `NOTICE_IN_FLIGHT = {approved, dispatching, notice_active}` (model.py:124, :157). So every notice on a gate card is in `draft`, `pending_approval`, `withdrawn`, `rejected`, `expired` or `notice_resolved`.
- The two serving ends mark their slot `served` unless it was already `discharged` (lifecycle.py `_SERVES` and the `a.status = 'unserved'` predicate).
- `discharge_audience` refuses while a notice for that slot is in flight (protect.py:180, "has a notice in flight").
- `record_approval` refuses on `(active, protect_complete)` (compose.py:804-813) and on a discharged slot (compose.py:~820).
- **So a card with no `served` slot cannot carry a dispatched notice.** It has no `queued` or `sending` delivery row, and no approved notice.
- **What remains is exactly the maker's set:** a rail item (`spine.outbox`, `notice.dispatch`) of a `pending_approval`, `withdrawn` or `rejected` notice. `draft` never had an approval to arm.

**Recall in flight = a `withdrawn`/`rejected` notice with a `pending` or `claimed` item. I read this as right, and as the whole set.**
- **`executed` is rightly not live.** `run_send` moves the notice `approved → dispatching` in its own transaction before any adapter call. A notice that is no longer `approved` is refused there (send.py:657, :662, "was not 'approved' at dispatch"). So an executed item of a recalled notice never reaches the wire. I could not drive this leg (see Could not verify).
- **`dead_letter` and `acknowledged` are ends.**
- **A queued leg or a sending row is not reachable on a zero-served card** (above). On a card with a served slot the ruling does not apply, and the maker leaves it alone (its F4).

**Draft armed = a `pending_approval` notice with a live item.** This is the only arm that survives on a notice outside the flight set. Its one production writer is `reassess.py`'s retouch, and `reassess_notice(` has no call site outside its own definition (grep over `packages/spine` and `web/src`, tests excluded). It is unreachable in production today, as the maker says.

**The audience count** is read as "no slot `served`". `complete_protect`'s `belt=lambda s: len(s.audiences) > 0` (lifecycle.py) makes a zero-slot reading vacuous, so I agree with the maker.

**"Evaluate on every act".**
- **Every act that recalls runs `_end_notice → complete_protect` in the same transaction:** `withdraw_from_approved_notice`, `reject_notice` and `withdraw_notice`, and their console routes (console_api.py:1572, :1869).
- **The rest is decided only by `_terminal`, every beat.** The holds read evaluates the same function on every read (holds.py:274).
- **No act can create a hold at the gate.**
  - `_arm_approved` arms only `approved` notices (worker.py, the `n.state = 'approved'` predicate).
  - `authorize_confession_send` arms only its own approved confession, and moves protect back to `guiding` (confession.py:320, :477).
  - `_release` keeps a live item live.
  - So the read-before-lock ponytail (worker.py:1388-1395) holds.
- **Every act that clears a hold is followed by the terminal organ's evaluation** in the same beat (`complete_recalls`, drive D3) or the next beat (`_release`, D4; a reject, D2).
- **Statespec untouched, no new state or act:** confirmed (§1).

## 3 · The acts driven (item 2)

This is my own module, `<my scratchpad>/4613/drive_4613.py`. It subclasses `TheTerminalHolds` for its helpers and runs only its own `d*` methods. There were seven drives, each on its own fictional tenant, all driven by the real acts where they exist: `withdraw_from_approved_notice`, `discharge_audience`, `reject_notice`, `claim_for_send`, `proceed_to_wire`, `worker._arm_approved` and `worker.beat`. The run was `SPINE_TEST_WORKER=4613`, 01:31:45Z–01:32:02Z:
```
Ran 7 tests in 17.084s

OK
real 17.41
```
- **(a) D1, zero audience with nothing in flight: rests and seals.**
  - The notice was recalled before any arm, so the rail is `[]`.
  - The holds read is `{'unserved': 0, 'in_flight': 0, 'open_tasks': 0, 'rest': []}`. The beat returns `terminal: {'resolved': 1, 'returned': 0, 'held': []}`, the base is `resolved`, and one `card.proof_finalized` is staged.
  - **Published CLI:** `verifier/verify_libration_export.py` ran in its own process with `--ca` and `--head` pinned from `spine.chain_state`. It returned exit 0 and `GREEN: 1 anchored card(s); all 5 events covered and verified against your CA bundle(s) (head pinned and reached)`.
- **(b) D2, a draft armed: stays active and the read says `draft_armed`.**
  - Beat 1 returns `held: [{'layer': 'rest', 'detail': 'draft_armed <n>'}]`, the base is `active`, and the rail is `['pending']`. The holds read gives `rest: [('pending_approval', 'draft_armed')]`. The dispatch organ's `refused` names the draft's item ("is 'pending_approval' with approval None"), which is the fence's own refusal and was there before this unit.
  - Then a named human rejects the draft. The read now says `[('rejected', 'recall_in_flight')]`.
  - Beat 2 returns `recalled: 1` and `terminal: {'resolved': 1, …}`. The base is `resolved`, the rail is `['dead_letter']`, and `wire.sent: []`.
- **(c) D3, a pending recall.** Before the beat, the read says `[('withdrawn', 'recall_in_flight')]`. In one beat the result is `recalled: 1`, `refused: []` and `terminal: {'resolved': 1, …}`. The rail is `['dead_letter']`, with `dead_lettered_at` set, `attempt_count` 0 and `claimant` None.
- **(c) D4, a claimed recall.**
  - Beat 1 holds: `held: [{'layer': 'rest', 'detail': 'recall_in_flight <n>'}]`, the rail is `[(item, 'claimed')]`, and the read says `[('withdrawn', 'recall_in_flight')]`.
  - Beat 2, with the claim still held: still held, `recalled: 0`.
  - The dispatcher wakes: `proceed_to_wire` raises `EpochStale` ("notice … is 'withdrawn' with approval None …") and the rail goes back to `['pending']`.
  - Beat 3: `recalled: 1`, `terminal: {'resolved': 1, 'returned': 0, 'held': []}`, the base is `resolved`, the rail is `['dead_letter']`, and `wire.sent: []`.
- **(d) D4's proof.** The published CLI gave exit 0 and `GREEN: 1 anchored card(s); all 5 events covered … (head pinned and reached)`.
  - The card's literals in seal order are `['understand.pipeline_completed', 'notice.approved', 'notice.withdrawn', 'protect.obligation_discharged', 'card.proof_finalized']`.
  - The recalled notice's events are `['notice.approved', 'notice.withdrawn']`. The withdrawal carries `from_state` `approved` and a `superseded_approval_id` equal to the approval.
  - The chain has no `notice.dispatched`, `notice.resolved`, `notice.expired` or `delivery.*`.
  - The proof carries no protection claim at all. A grep of `packages/spine/proof` and `verifier/` for `protect|served|audience` returns one unrelated README line. The chain's only protect literal is `protect.obligation_discharged` (0002:74).
- **D5, with no SMS seam, a pending recall holds indefinitely.** On both beats the output is `dispatch: {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}` and `held … 'recall_in_flight <n>'`. The base stays `active` and the rail stays `['pending']`. This is ceiling (iv), measured (A3).
- **D6, an executed item then a recall: not established.** The fixture's hand-made approval fails the fence (`EpochStale … failed the compare-and-proceed INSIDE the claim`), so the item never reached `executed`. The recall then landed on a pending item and the card rested with `wire.sent: []`. This does not test the executed leg (see Could not verify).
- **D7, the holds read off the gate.** A `guiding` card with its slot still `unserved` and a claimed recall reads `unserved: 1, rest: [('withdrawn', 'recall_in_flight')]`. The rest list is filled on a card the rest gate does not reach (A5).

## 4 · `complete_recalls`, line by line (item 3)

The UPDATE is at lifecycle.py:547-580:
```
UPDATE spine.outbox o SET state = 'dead_letter', dead_lettered_at = now() FROM spine.notices n
WHERE o.tenant_id = %s AND n.tenant_id = %s AND o.side_effect_type = 'notice.dispatch'
  AND o.state = 'pending' AND n.notice_id::text = o.payload_ref->>'notice_id' AND n.state = ANY(%s)
```
The array parameter is `sorted(s for s, r in _REST_REASON.items() if r == "recall_in_flight")`, which is `['rejected', 'withdrawn']`.

- **Only withdrawn and rejected notices.** Their pending items are ended, and `pending_approval` is excluded, so a draft's arm is kept (D2 beat 1: rail still `['pending']`). No edge leaves `withdrawn` or `rejected` (model.py:116-117, :126; the only writers are `_end_notice`'s CAS), so an ended item could never have flown.
- **Never a claimed item.** My mutation m2 proves the clause bites (§5). It never touches an `executed`, `acknowledged` or `dead_letter` item either.
- **Tenant-scoped on both tables.** This matters because the app connects as a superuser that bypasses RLS (holds.py's own comment). `assert_session_tenant` is called first. `payload_ref->>'notice_id'` is written as `n.notice_id::text` by `_arm_approved` and as `str(uuid)` by the confession, both lower-case, so the join matches.
- **Concurrency.** A claim racing the UPDATE contends on the row. `claim_for_send`'s `WHERE state = 'pending'` and this UPDATE's re-check leave exactly one winner. For a withdrawn notice, `current_epoch` refuses before the claim's UPDATE in any case.
- **`dead_letter` is shared with failing items.** I grepped every consumer of `dead_letter` in product code, migrations, `web/src` and `verifier/`, excluding records:
  - The only writer is lifecycle.py:570. 0002:197/:202 define the state; 0097:53 names it in a comment.
  - **No product code reads outbox `dead_letter`.** The readers of `spine.outbox` are:
    - confession.py:1306-1313, an `EXISTS` over any state, read as "armed". A withdrawn confession is confessed by `s != 'approved'` regardless, so nothing changes;
    - `dispatch.py` claim and proceed, both by id;
    - send.py:547, by id;
    - worker.py `_arm_approved`, a `NOT EXISTS` over any state;
    - `_pending_items`, `state = 'pending'`;
    - `rest_holds`, `pending`/`claimed`.
  - The console's quarantine "dead letter" (`test_console_quarantine`) is `staging_quarantine`, a different table.
  - The confession's counts (`confession_reach`) read `delivery_projections`.
  - There is no outbox reaper. The send worker's `mark_ambiguous` reaps `sending` delivery rows.
  - **So no reader misreads a recalled item as a failed delivery today.** Nothing dead-letters a failing item (dispatch.py:61-66 as amended). A recalled item is distinguishable by joining its notice's state (`withdrawn`/`rejected`), and D3's item carries `attempt_count` 0. See A6 for the future page.
- **The dispatch organ.** worker.py:830 runs `complete_recalls` before `_arm_approved` and the drain. The organ is gated on the SMS seam (worker.py:1585), which is ceiling (iv) (D5). The call is tenant-wide, not only for gate cards (A4).

## 5 · Red first (item 4)

**On the base.** This ran in the `df55890c` worktree with only the tip's `test_terminal_organ.py` laid over it, running the two witnesses, 01:25:33Z–01:25:50Z:
```
AssertionError: {'resolved': 3, 'returned': 0, 'held': []} != {'resolved': 2, 'returned': 0, 'held': [{'card_id': 'e[113 chars]a'}]}
AssertionError: {'resolved': 1, 'returned': 0, 'held': []} != {'resolved': 0, 'returned': 0, 'held': [{'card_id': '2[118 chars]5'}]}
Ran 2 tests in 16.967s
FAILED (failures=2)
real 17.40
```
**On the tip**, 01:25:56Z–01:26:13Z: `Ran 2 tests in 16.682s` / `OK` / `real 17.18`. The maker's §3 and §5 are reproduced in shape; the timings are mine.

**My two mutations** were driven by `<my scratchpad>/4613/mutate_4613.py`. Each is a one-hunk replacement in `door-4613-mut`, run against the two witnesses, then restored, with the sha asserted to be `4fb71fe14de594fc` after each:

| mutation | hunk | result | red |
|---|---|---|---|
| m1, the recall clause dropped | `rest_holds`' state parameter `sorted(_REST_REASON)` → `['pending_approval']` (lifecycle.py:542) | `Ran 2 tests in 16.384s` / `FAILED (failures=1)` | (c/d): `{'resolved': 1, …} != {'resolved': 0, … held …}` |
| m2, `complete_recalls` touches claimed items | `"AND o.state = 'pending' "` → `"AND o.state IN ('pending', 'claimed') "` (lifecycle.py:574) | `Ran 2 tests in 16.423s` / `FAILED (failures=1)` | (c/d): the card rested on beat 1 |

Both are red. m1 reddens only (c/d): the (a/b) witness's recall-in-flight card has a served slot, so the recall clause is covered by (c/d) alone. E\* was not run on either mutation, so S2 is unmeasured (Could not verify).

## 6 · The runs (item 5)

This was one process, `SPINE_TEST_WORKER=4613 PYTHONPATH=<tip worktree> /usr/bin/time -p python3 -m unittest`, over:
- `test_terminal_organ`, `test_statespec` and `test_console_holds` (the brief's);
- `test_tenancy_guard` and `test_suite_integrity` (the maker's §6);
- `test_living_loop` and `test_send_worker` (the loop and the send worker);
- `test_journey_3_recipient_guided`;
- `test_lifecycle`. **`test_notify_lifecycle` does not exist.** `test_lifecycle` ("D6 — THE ACTS THAT LET A NOTICE END", which imports `packages.spine.notify.lifecycle`) is the module that tests `notify/lifecycle.py`, so I ran it in its place. That is my reading of the brief's name.

It started at 01:27:54Z and ended at 01:31:04Z:
```
Ran 178 tests in 188.751s

OK
real 189.55
exit=0
```
The loader's split (`countTestCases`) is test_terminal_organ 25 + test_statespec 33 + test_console_holds 27 + test_tenancy_guard 11 + test_suite_integrity 6 + test_living_loop 20 + test_send_worker 20 + test_journey_3_recipient_guided 1 + test_lifecycle 35 = 178.

The maker's five-module figure of 102 is the first five of these (25+33+27+11+6), and matches. `test_terminal_organ` has 23 `def test_` at the base and 25 at the tip.

## 7 · The walls (item 6)

- `python3 evals/check_landing.py --base df55890c --head HEAD` gave **exit 0**, read in its own command. Its output is identical, line for line, to the maker's §7:
  - sealed set: none of the 12 sealed paths touched, no never-open lane touched;
  - append-only: `fix_plan.md` and `session/HANDOFF_LOG.md` untouched;
  - trailers: `unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df5`;
  - digests: 0 claims;
  - person-data: clean over 408 added lines in 6 files;
  - the last line: `check_landing: ✓ all five checks clean`.
- `python3 tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- `git status --porcelain` in the tip worktree printed 0 lines, before and after every run.
- **No migration.** No path under `db/` changed. No changed path matches `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`, `crucible/ANSWERS` or `.env`.
- **Person data:** the fixtures are fictional campuses (`terminal-zero-rest`, `door4613-d*`, synthetic tenants) with role refs (`dean-rivera`, `facilities-day`), cleared by check 5.
- **My searches.** Every search excluded the three walled directories. Some excluded neither `*DOSSIER*`, `crucible/ANSWERS*` nor `.env`, but `git ls-files | grep -cE 'DOSSIER|crucible/ANSWERS|(^|/)\.env'` prints `0`, so no hit was possible. No search printed a line from a walled path. I read no vault path.
- **My own slip, disclosed:** one read-only command (the loader count above) began `cd /tmp && …`, the errors ledger's "`cd` in a command chain" class. It wrote nothing.

## 8 · The ledger delta (item 7)

I checked the maker's §8 against the bytes.
- **State AMBER: right.** GREEN needs an E\* or carve-out witness (the ledger's header; rules 13 and 14).
  - Neither witness is in E\*. Doctrine §8.8 names eight `test_terminal_organ` tests by name, and these two are not among them. E\* grows only by a dated append.
  - Neither is a carve-out (not a security refusal, a privacy boundary, a floor's only witness or a law guard).
  - AMBER with a mechanism and witnesses satisfies rules 11 and 17.
- **Mechanism: every token resolves at the tip.**
  - `packages.spine.notify.lifecycle::rest_holds` (:517) and `::complete_recalls` (:547);
  - `organ:terminal` and `organ:dispatch`, both run by `beat` (worker.py:1597, :1585);
  - `route:GET /api/console/cards/{card_id}/holds` (console_api.py:1317, on the console router; the same `/api/console` prefix form as `L-S4.close`'s route).
  - I did not run `test_capability_ledger` on a merged row. That is the landing's own check.
- **Witnesses:** both full dotted names exist, at test_terminal_organ.py:1356 and :1419.
- **Capability sentence:** true of the bytes as I drove them.
  - D1–D4 show every-beat evaluation and the read naming reason and notice.
  - D3 shows that "the next beat rests the card" holds after a pending recall: the completing beat rests it.
  - D4 shows that the proof carries the approval and the superseding withdrawal, with no reach.
  - "Witnessed in isolation only" is true.
  - The reachability of `draft_armed` is as stated.
- **Ceilings (i)–(vi):**
  - (i), the read before the lock: worker.py:1396-1397 precedes `commit_action`. True.
  - (ii) and (vi): true.
  - (iii): D4 beat 2 shows a held claim keeps the hold. A dead dispatcher was not driven.
  - (iv): measured by D5.
  - (v): true, but it omits the false calm (A1).

## BLOCKING

**None.**

## Advisory

- **A1. The console panel tells the operator "Nothing holds this card open … no notice in flight" about a card this unit now holds at `rest`.** This is a sentence a person reads that the bytes contradict.
  - `web/src/console/Holds.tsx:610-612` computes `clear` from overlay, `unserved`, `in_flight` and `open_tasks` only, and :627-633 renders the ⚑ sentence.
  - On every held card I drove (D2, D4, D5), the read carries `overlay 'none'` (not live), `unserved 0`, `in_flight 0`, `open_tasks 0` and a non-empty `rest_holds`, so `clear` is true by the code. I read this; I did not render it in a browser.
  - `grep rest_holds web` finds nothing.
  - Before this unit such a card rested on the next beat, so the calm sentence was not false for long. Now the hold can last indefinitely (A3).
  - The maker's ceiling (v) says the surface "does not render `rest_holds` yet" but does not say the calm sentence renders instead. This is the same shape as door 4525's A9 for `correction_holds` (evidence/doors/u11i-reterminalize-2026-09-24/DOOR-4525.md:642-644), and I class it the same way. Its production reach at T0 is narrow by reading: no SMS provider exists, and `draft_armed` has no production writer.
  - A cure that needs none of his words is to also require `rest_holds` (and `correction_holds`) to be empty before the calm sentence renders, so the panel stays silent rather than calm. The reason sentences remain his to seat.
- **A2. The commit message says "the evaluator rested all three zero-audience cards of the first witness".**
  - The witness's third card has slot 0 `served` (test_terminal_organ.py:1382). It is the card that tests the ruling does not reach, so it is not zero-audience.
  - The base run's `{'resolved': 3, …}` rests two zero-audience cards and one served card.
  - The maker's report says it correctly ("rested and sealed all three cards").
  - The landing's cut should carry "all three cards (two of them zero-audience)" or the report's words. The message joins append-only history on merge.
- **A3. Holds that no machine act clears**, measured and by reading. The ruling's direction is conservative (the card waits), and nothing pages about it.
  - Without the SMS seam, a pending recall holds the card indefinitely (D5: two beats, `dispatch: {'unconfigured': …}`, rail `['pending']`).
  - A claim whose dispatcher died holds it indefinitely: ceiling (iii), since dispatch.py names no reaper.
  - In both cases the word is `recall_in_flight` for an item the fence will refuse on every attempt.
  - The capability sentence names (iii) and (iv).
  - Whether `complete_recalls` belongs in an organ that is not gated on the SMS seam (the terminal organ already runs per tenant) is the orchestrator's call. It would clear D5's case without a reaper.
- **A4. `complete_recalls` is tenant-wide.**
  - It ends every pending item of every withdrawn or rejected notice, on cards with a served slot and on cards not at the gate, not only on the ruling's zero-audience cards.
  - This is safe by reading: those items could never fly, and no edge leaves either state.
  - It changes what the dispatch organ reports: such items no longer appear in `refused` on every beat (D3 `refused: []`).
  - The capability sentence's general wording ("The rail completes a recall") covers it. A reader of the ruling's scope should know that the rail change is wider than the rest.
- **A5. The holds read fills `rest_holds` off the rest gate.**
  - D7: a `guiding` card with an unserved slot reads `rest: [('withdrawn', 'recall_in_flight')]`.
  - The `CardHolds` field comment ("empty unless no audience slot is `served` and a notice's rail item is still live") is accurate.
  - The header paragraph (holds.py:64-70) frames the list as what holds a *rest*, which that card is not at.
  - This is harmless while nothing renders it. When the surface lands, key it on the gate, or say so.
- **A6. The future dead-letter page.**
  - Today no reader of outbox `dead_letter` exists (§4), so nothing misreads a recall as a failed delivery.
  - The §8.1 dead-letter alarm that dispatch.py names as future work must key on the notice's state (or on a `superseded` state, a migration). Otherwise every recall will page as a failing send. Carry this to that unit.
  - 0097's header comment "(`dispatch.py` only ever UPDATEs `state`)" is now narrower than the tree, because `lifecycle.py` also UPDATEs. Its law, that nothing deletes an outbox row, still holds. The migration is immutable; this is noted only.
- **A7. Signal and E\*.**
  - Neither the maker's eight sabotages nor my two were run against E\*, so doctrine S2 is unmeasured for all ten.
  - By §2's letter the (c/d) witness may qualify for E\*: it drives `worker.beat` to an export read back and verified. §8.8 admitted eight sibling tests of this module on that shape. In D4 I verified the same shape's export with the published CLI in its own process, GREEN.
  - Admission is by a dated append only. It is the orchestrator's to make or decline.

## Could not verify

- **The `executed`-then-recalled leg (D6).** The test fixture's approval cannot pass `proceed_to_wire`'s fence, so no item reached `executed`. The claim that an executed item of a recalled notice never flies rests on reading `run_send`'s `approved → dispatching` CAS before the wire (send.py:654-662). It was not driven.
- **CI's interpreter and OpenSSL.** Every run here used local Python 3.14.3 and OpenSSL 3.6.3. CI pins 3.12 on `ubuntu-latest` (OpenSSL 3.0.x).
- **Two real worker processes.** The claimed case is a stalled claim made in-process. A dispatcher that dies holding a lease was not driven.
- **The console panel.** A1's false calm is derived from reading `Holds.tsx` and the API values; it was not observed in a rendered page.
- **The route-served export.** My exports were written by `export_card` and `write_export`, not fetched from `GET /api/console/cards/{id}/export`.
- **The reopen return.** A reopened card's return (`reterminalize`, gated by `correction_holds`) with a recall in flight lies outside the rest gate. I did not examine it.
- **The maker's sabotage table (s1–s8)** was not re-run. I ran only my two mutations.
- **Production reach of `recall_in_flight` at T0** (no SMS provider; only a confession's human arm puts an item on the rail) is by reading only.
- **`origin/main`'s newer commit `ce2ecb52`** was not diffed against this unit.

## Cost

- **Tokens:** about 235,000, by my own count from the harness's remaining-token counter (14,987,334 at the start, about 14,752,000 while writing this). This is context accounting, not a billed measurement.
- **Tool uses:** about 55, counted by hand from my transcript. That is an estimate.
- **Wall time:** 01:19:32Z (the first `date`) to about 01:36Z, roughly 17 minutes.
- **Test compute:**
  - the red run, 17.4 s real;
  - the green run, 17.2 s;
  - two mutation runs of about 17 s each (the driver took 01:26:36Z–01:27:10Z);
  - the named-module run, 189.6 s;
  - my drive, 17.4 s.
- **Delegated:** nothing. I spawned no agents.

SAFE

## Confirmation at 943805ce (2026-09-26, 01:48Z–01:53Z; 07:23 IST at writing, from `date`)

The coordinator asked for this after maker 4600's second commit. I ran it in a new throwaway worktree, `door-4613-c`, detached at `943805cefd5247d81c50ee9c34c2292daa686a54`. The worktree is removed (`git worktree remove`, exit 0). `docker ps -a --filter name=spine-intake-test-pg-4613` printed nothing afterwards. I spawned no agents and wrote nothing to the branch.

**The tip and the diff.**
- `git ls-remote origin refs/heads/claude/zero-audience-rest-4600` gives `943805cefd5247d81c50ee9c34c2292daa686a54`.
- `git log --oneline df55890c..943805ce` shows two commits: `943805ce` on `f564146a`.
- `git diff --numstat f564146a 943805ce` lists exactly seven files, matching the coordinator's figures:
  - ARCHITECTURE_MAP.md 1/1
  - console/holds.py 10/7
  - notify/lifecycle.py 18/8
  - tests/test_terminal_organ.py 37/2
  - worker.py 17/13
  - web/src/console/Holds.test.tsx 16/0
  - web/src/console/Holds.tsx 16/0
- No path under `db/`, `packages/spine/statespec` or `evals` changed (`git diff --name-only df55890c HEAD -- …` prints 0 lines). There is still no migration and the statespec is still untouched.

**The points, against the bytes.**
- **The panel stays silent over a held rest (door A1).** `Holds.tsx:627-628` adds `(data.rest_holds ?? []).length === 0` and `(data.correction_holds ?? []).length === 0` to `clear`, so the calm sentence at :648 renders only when both lists are empty. Neither list is rendered. `RestHold` is typed, and `correction_holds` is typed `unknown[]`.
- **The rest read is keyed on the gate (door A5).** `rest_holds` gains `EXISTS (… spine.cards c WHERE c.tenant_id = %s AND … base 'active' AND resolve 'verified_resolved' AND protect 'protect_complete')` (lifecycle.py:537-540). A sixth parameter is passed for the added `c.tenant_id = %s`, so the placeholders and parameters match (6/6). The header, docstring and field comment say "off the gate it is empty".
- **`complete_recalls` moved to the terminal organ (door A3).** It is at worker.py:1377, per tenant, before the gate read. The dispatch-side call and its `recalled` key are removed from `_dispatch`. `_terminal`'s output carries `recalled` only when it is non-zero (:1419, :1478).
  - The only readers of `"recalled"` at the tip are the two witness assertions (test_terminal_organ.py:1470, :1529). A grep over `packages` and `web` finds the word elsewhere only as a reason string in `test_lifecycle`.
  - The terminal organ is gated on `sign` and `trusted_ca_pem` (worker.py:1601-1605), not on the SMS seam.
- **The first commit's message (door A2)** is corrected in the second commit's body ("the base rested all three cards, two of them zero-audience"). The first commit's message itself stands, as append-only history.

**Driven by me.** The module is `<my scratchpad>/4613/drive_c_4613.py`, five drives on fictional tenants, run with `SPINE_TEST_WORKER=4613`, 01:52:42Z–01:52:58Z. It gave `Ran 5 tests in 16.432s` / `OK` / `real 16.74`.
- **D5's shape now rests: a pending recall with no SMS seam.**
  - Before the beat, the read gives `rest: [('withdrawn', 'recall_in_flight')]`.
  - The beat, with `adapter=None`, returns `dispatch: {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}` and `terminal: {'resolved': 1, 'returned': 0, 'held': [], 'recalled': 1}`.
  - The base is `resolved`, the rail is `['dead_letter']`, and the read gives `rest: []`.
  - At `f564146a`, the same shape held for two beats (D5 above).
- **D7's shape reads no rest hold.**
  - A `guiding` card with its slot unserved and a claimed recall reads `{'unserved': 1, …, 'rest': []}`.
  - After the discharge the card reaches the gate (`protect_complete`) and the read gives `rest: [('withdrawn', 'recall_in_flight')]`. So the hold appears on the gate and only there.
- **D4's shape still holds, then rests.**
  - Beat 1 returns `held: [{'layer': 'rest', 'detail': 'recall_in_flight <n>'}]` with the rail `['claimed']`.
  - The dispatcher's `proceed_to_wire` raises `EpochStale`.
  - Beat 2 returns `terminal: {'resolved': 1, 'returned': 0, 'held': [], 'recalled': 1}` with the rail `['dead_letter']` and `wire.sent: []`.
- **The fate of the dispatch-side call is as the maker states it.**
  - *A recall made between beats is tried once by the drain, which claims nothing, and then ends in the terminal organ the same beat.* D3's shape with the SMS seam: `dispatch.refused` names the item once ("notice … is 'withdrawn' with approval None:"). The terminal returns `{'resolved': 1, 'returned': 0, 'held': [], 'recalled': 1}`. The item ends `('dead_letter', claimant None, attempt_count 0, dead_lettered_at set)`, and `wire.sent: []`.
  - *With the SMS seam but no proof seam, the item is tried and refused every beat and no card rests.* Two beats with `adapter=FakeWire()` and no `sign`/CA: `dispatch refused n=1` on each, `terminal: {'unconfigured': 'sign + trusted_ca_pem …'}`, the base stays `active`, the rail stays `['pending']`, and `wire.sent: []`.
  - Neither case changes what is sent or what rests.

**The console witnesses.**
- I ran `npm --prefix <worktree>/web ci` (exit 0), then `npm --prefix <worktree>/web test`, which is `vitest run --reporter=verbose`. CI runs `npx vitest run`: the same runner, a different reporter. The result was exit 0:
```
 ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a card held at REST or at its RETURN is never read as calm (door 4613 A1) — the panel stays silent 9ms
 Test Files  10 passed (10)
      Tests  282 passed (282)
```
- **The witness bites.** With the one line `&& (data.rest_holds ?? []).length === 0` deleted from `Holds.tsx`, `npm --prefix <worktree>/web test -- src/console/Holds.test.tsx` gave `× … a card held at REST or at its RETURN is never read as calm (door 4613 A1) …` / `Test Files  1 failed (1)` / `Tests  1 failed | 29 passed (30)` / exit 1. The bytes were restored (sha256 `7966b023e3a2fe04` before and after), and `git status --porcelain` printed 0 lines.
- I did not delete the `correction_holds` clause separately.

**The runs, one process.** The command was `SPINE_TEST_WORKER=4613 PYTHONPATH=<worktree> /usr/bin/time -p python3 -m unittest` over the same nine modules as §6 (test_console_holds is among them), 01:49:28Z–01:52:34Z:
```
Ran 179 tests in 185.453s

OK
real 186.35
exit=0
```
The split is test_terminal_organ 26 + test_statespec 33 + test_console_holds 27 + test_tenancy_guard 11 + test_suite_integrity 6 + test_living_loop 20 + test_send_worker 20 + test_journey_3_recipient_guided 1 + test_lifecycle 35 = 179. test_terminal_organ has gained `test_a_PENDING_RECALL_completes_and_the_card_RESTS_with_NO_SMS_SEAM` (test_terminal_organ.py:1504).

**check_landing and archmap.**
- `python3 evals/check_landing.py --base df55890c --head HEAD` gave **exit 0**, read in its own command:
  - `2 commit(s)  8 path(s)`;
  - sealed set: none touched, no never-open lane touched;
  - append-only: `fix_plan.md` and `session/HANDOFF_LOG.md` untouched;
  - trailers: both commits declare `unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df5`;
  - digests: 0 claims;
  - person-data: `clean over 489 added line(s) in 8 file(s)`;
  - the last line: `check_landing: ✓ all five checks clean`.
- `python3 tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- `git status --porcelain` printed 0 lines throughout; `web/node_modules` is ignored by `web/.gitignore`.

**Disposition of my advisories at 943805ce.**
- **Door A1 (the calm over a held rest): cured.** It is witnessed by the vitest test above, which bites. The same cure silences the calm over `correction_holds`, which is door 4525's A9.
- **Door A2 (the first message): corrected** in the second commit's body.
- **Door A3 (indefinite holds): partly cured.** D5's no-SMS-seam case now rests. A claim whose dispatcher died (ceiling iii, no reaper) still holds indefinitely. Recalls complete only where the terminal organ runs, which needs the proof seam, and there no card rests in any case.
- **Door A4 (tenant-wide scope): stands as written.** It is now in the terminal organ.
- **Door A5 (the read off the gate): cured** (D7 above).
- **Door A6 and door A7: stand unchanged.**
- **One small precision, not a blocking matter.** `complete_recalls`' docstring says "never gated on the SMS seam, so a campus with no seam still completes a recall". It is still gated on the proof seam. The maker's commit body says so; the docstring does not.

**BLOCKING at 943805ce: none.** The behaviour I drove matches the ruling's reading of §2, and the three cures do what the coordinator's message says.

**Could not verify at 943805ce:**
- The journeys 1, 2, 4 and 5 and the rest of the oracle were not run here. They are the oracle's.
- The `correction_holds` half of the calm's cure was not mutated separately.
- CI's Python 3.12 and OpenSSL 3.0.x, as before.

**Cost of the confirmation:** about 17,000 tokens by the harness counter (about 14,752,000 to about 14,735,000), about 30 tool uses (an estimate), and 01:48Z–01:53Z of wall time. Test compute was 186 s for the module run, 16.7 s for the drive, about 30 s for vitest and about 10 s for the vitest mutation, plus the `npm ci`. Nothing was delegated.

SAFE
