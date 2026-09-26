# MAKER 4600 — ruling 118, the zero-audience rest (row `L-S7.zero-audience`)

Maker 4600 (Opus 5.5, xhigh). One unit, one commit, pushed. I spawned no agents. I did not land anything. The door is not mine to run.

## 1 · Tip and base

- **Base:** `origin/main` at my fetch (2026-09-26 00:44Z) is `df55890c781f5954432f26716b53dc9af962d1c4`, "fix: a stop during the worker's reconnect backoff is honoured; journey 4's heading".
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/zero-audience-rest-4600`, branch `claude/zero-audience-rest-4600`, made by `git worktree add -b … df55890c…`.
- **Pushed head:** `f564146ac435af5398096476b647d30890340c8b`. I confirmed it with `git ls-remote origin refs/heads/claude/zero-audience-rest-4600`, which returned `f564146ac435af5398096476b647d30890340c8b	refs/heads/claude/zero-audience-rest-4600`. `git status --porcelain` printed 0 lines after the commit.
- **Container:** `spine-intake-test-pg-4600`, with `SPINE_TEST_WORKER=4600` and port 10101. Each module's `tearDownClass` removed it. Afterwards `docker ps -a --filter name=spine-intake-test-pg-4600` printed nothing. I touched no other container.

## 2 · How I read the ruling's words in the code

These are readings, not measurements. The door should judge them.

- **"Audience count is zero after `protect_complete`" means no audience slot is `served`.**
  - Protection that reached nobody covers two cases: every slot was discharged, or no slot was ever seated.
  - Why this reading: `complete_protect`'s belt requires at least one slot (`lifecycle.py`, `belt=lambda s: len(s.audiences) > 0`), and a notice needs a slot (its FK).
  - So a zero-*slot* card can carry no notice at all, and a "draft armed / recall in flight" clause would be vacuous for it. The ruling bites only when the count is of *served* slots.
  - This also matches the question the ruling answered: "What does 'protected' promise when nobody was left to protect?"
- **"Armed" means a live `notice.dispatch` item on §5.7's rail.** Live means state `pending` or `claimed`.
  - This is how the tree uses the word: `worker.py::_arm_approved` ("Put every ORDINARY approved-and-unarmed notice on §5.7's rail"), and the docket at 2026-09-24 line 36 ("approved and armed for the wire").
  - At the rest gate the model already guarantees that no notice is `approved`, `dispatching` or `notice_active`, because `protect_complete` requires `not live_notice`. So the ruling's two clauses can only be about notices outside that flight set whose rail item is still live:
    - **draft armed** = a `pending_approval` notice with a live item. The notice was approved, armed, then retouched by `reassess.py`. It would fly on that item the moment it is signed again.
    - **recall in flight** = a `withdrawn` or `rejected` notice with a live item. Its approval was superseded, but the rail still carries it.
- **"Evaluate on every act (U11f part 2's shape)."**
  - U11f part 2 is door 4450's A4, at docket 2026-09-24 line 36: "the law can become true when the last in-flight blocker leaves flight without serving (a recall) and no evaluator runs → U11f part 2 (evaluate on every act)". It is already built: `complete_protect` runs after every `_end_notice` and after every discharge.
  - The rest has one mover, the terminal organ. That organ now evaluates the rest clause for every gate card on every beat, and the holds read evaluates it on every read.
  - I added no evaluation inside the notice acts.
- **"The proof never claims protection that a recall undid."**
  - I searched for the proof's protection claim and found none. `proof/export.py`, `proof/verify.py` and `verifier/verify_libration_export.py` carry no "protected" or served claim; `git grep -n -i 'protected'` over `packages` and `web/src` found no such claim.
  - `protect_complete` and `resolve_pending_proof` are INTERNAL and seal nothing. `card.proof_finalized` carries `{checkpoint_id, export_sha256, _actor}`.
  - The chain's only claims of reach are per-notice seals: `notice.dispatched`, the serving ends `notice.resolved` and `notice.expired`, and `delivery.*`. A recall produces none of them.
  - So "counts only what stands after recalls" has no count to correct. I did **not** add a protection claim to the proof; that would be a new claim, not what the ruling asks.
  - Witness (d) pins what the proof does say about a recalled notice.

## 3 · What the evaluator did before (measured, on `df55890c`)

I wrote the two witnesses first and ran them against unchanged product code. The run was one process with `SPINE_TEST_WORKER=4600`. Verbatim:

```
AssertionError: {'resolved': 3, 'returned': 0, 'held': []} != {'resolved': 2, 'returned': 0, 'held': [{'card_id': 'a[113 chars]0'}]}
AssertionError: {'resolved': 1, 'returned': 0, 'held': []} != {'resolved': 0, 'returned': 0, 'held': [{'card_id': '0[118 chars]3'}]}
Ran 2 tests in 17.144s
FAILED (failures=2)
```

- **First witness:** the base's terminal organ rested and sealed all three cards. That includes the zero-audience card whose draft was still armed on the rail.
- **Second witness:** it rested and sealed the zero-audience card on the first beat, while the recalled notice's rail item was still `claimed` by a dispatcher.
- Both failures stop at the first assertion. The later assertions, including (d), were therefore not evaluated on the base.

## 4 · The diff, explained

Six files. The numstat is from `git diff --numstat df55890c HEAD`; line counts are `git show HEAD:<f> | wc -l`; each sha256 is the first 16 hex characters of `git show HEAD:<f> | shasum -a 256`.

| file | +/− | lines at HEAD | sha256 (16) |
|---|---|---|---|
| `packages/spine/notify/lifecycle.py` | +85 / −0 | 580 | `4fb71fe14de594fc` |
| `packages/spine/worker.py` | +32 / −7 | 2273 | `fe4d7a53e75bf769` |
| `packages/spine/console/holds.py` | +36 / −2 | 283 | `e21ce6408aea9af1` |
| `packages/spine/notify/dispatch.py` | +6 / −2 | 1059 | `429e8becb42f290d` |
| `packages/spine/tests/test_terminal_organ.py` | +245 / −1 | 1502 | `fc3e449335700738` |
| `ARCHITECTURE_MAP.md` (regenerated by `tools/archmap.py`) | +4 / −1 | 1425 | `254eeef5fdada281` |

- **`notify/lifecycle.py`** (the recall's own module) adds four things:
  - `REST_HOLDS` = `("draft_armed", "recall_in_flight")`, and `_REST_REASON`, which maps `pending_approval` → `draft_armed` and `withdrawn` / `rejected` → `recall_in_flight`.
  - `rest_holds(cur, *, tenant_id, card_id)`: one SELECT. It returns each notice of the card in those three states that has a live `notice.dispatch` item (`pending` or `claimed`), but only when no slot of the card is `served`. Each tenant-scoped table in the statement carries its own `tenant_id = %s`, and the function calls `assert_session_tenant`.
  - `complete_recalls(conn, *, tenant_id)`: one UPDATE. It sets every **pending** item of a `withdrawn` or `rejected` notice to `dead_letter` and stamps `dead_lettered_at = now()`. It leaves `claimed` items alone (a dispatcher's lease; its own fence releases them), and it never ends a draft's arm (a human may sign it again, and 0097's one-item-per-notice index would then leave it no rail).
  - Its `ponytail:` comment names two ceilings. `dead_letter` is 0002's only never-delivered word, so a recalled item shares it with a failing item; a `superseded` state would be a migration. A claim whose dispatcher died is never released (dispatch.py's no-reaper gap), so that recall stays in flight and says so.
- **`worker.py`:**
  - `_dispatch` now calls `complete_recalls` before `_arm_approved` and the drain, and reports `"recalled": n` in its dict.
  - `_terminal`: for each `active` gate card it reads `rest_holds` first. If any hold is found, the card is held at `{"layer": "rest", "detail": "<reason> <notice_id>[; …]"}` and not moved; otherwise `resolve_pending_proof` runs as before.
  - Its `ponytail:` comment says the read happens before the engine's lock. That is sound because a hold can only clear at this gate: nothing arms a notice that is not `approved`, and nothing approves on a completed track. The upgrade is a re-read under the lock (a `belt=` over a cursor).
  - The module header's organ 3 and organ 10 paragraphs gained one sentence each.
- **`console/holds.py`:**
  - New `RestHold {notice_id, state, reason: Literal[REST_HOLDS]}` and `CardHolds.rest_holds: list[RestHold] = []`, filled by the same `rest_holds` the terminal organ decides with. `GET /api/console/cards/{card_id}/holds` therefore says which reason holds the card.
  - I amended the sentences that announce the read: the header gained a paragraph that says it now reads `spine.outbox`, and the `CardHolds` docstring now names the sixth list.
- **`notify/dispatch.py`:** docstring only. The header's "nothing ever writes `dead_letter` or `dead_lettered_at`" became false with this unit. I struck it and appended a dated correction naming the one writer and its narrow case. "A door drove six fail-closed cycles … no page" still stands.
- **Statespec: unchanged.** There is no new state, act or literal. The model has no rail axis, so the clause is a store-side strengthening beside `resolve_pending_proof`'s guard, following the `belt=` precedent. It refuses more than the model and never less.
  - This is a disclosed divergence: at this gate the store holds some cards the model would let rest.
  - Giving the model a rail axis would be a new axis, not "the smallest addition", so I did not add one.
- **E\* membership:** unchanged. My tests are new names inside `TheTerminalHolds`, and E\* is a list of test names that grows only by a dated append to the doctrine.

## 5 · The witnesses, red first then green

Both witnesses are in `packages/spine/tests/test_terminal_organ.py`, the module that owns the rest today (the `_terminal` organ). Failure modes F1–F9 are written in the section's comment ahead of the tests.

**(a), (b) and the scope** — `packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY`. One campus, three cards. Each reaches `protect_complete` through a named human's discharge after a recall.
- **Nothing armed:** the notice was recalled before any arm. The card **rests** (a).
- **Draft armed:** approved, armed by the worker's real `_arm_approved`, then retouched with `reassess.py`'s own CAS, applied by hand. The card stays `active`: `held = [{"layer": "rest", "detail": "draft_armed <n1>"}]`, and the holds read gives `[(n1, "pending_approval", "draft_armed")]`. The draft's rail item is still `pending` after the beat's `complete_recalls` has run (b).
- **Slot 0 served, slot 1's recall in flight** (claimed): the card **rests**, because the ruling applies only to zero-audience cards. Its holds read gives `[]`.

**(c) and (d)** — `packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH`. The acts are real where they exist: the worker's `_arm_approved`, `claim_for_send` by a stalled dispatcher, the real `withdraw_from_approved_notice`, the real `discharge_audience`, and `worker.beat` driven with the rehearsal's `FakeWire`.
- **Beat 1:** `held = [{"layer": "rest", "detail": "recall_in_flight <notice>"}]`. The base stays `active`, the holds read gives `[(notice, "withdrawn", "recall_in_flight")]`, and the rail item is still `claimed`.
- The dispatcher wakes and `proceed_to_wire` raises `EpochStale`, which releases the item.
- **Beat 2:** `dispatch.recalled == 1`, the item is `dead_letter`, `terminal == {"resolved": 1, "returned": 0, "held": []}`, the base is `resolved`, the holds read is `[]`, and `wire.sent == []`.
- **(d):** the card's export is written with `write_export` and read back with `read_export`, then checked:
  - `verify_export(…, trusted_ca_pem=<pinned local TSA CA>).ok`;
  - the recalled notice's events are exactly `["notice.approved", "notice.withdrawn"]`;
  - the withdrawal's `(from_state, superseded_approval_id) == ("approved", <that approval>)`;
  - the card's chain has no `notice.dispatched`, `notice.resolved`, `notice.expired` or `delivery.*` event;
  - `protect.obligation_discharged` comes before `card.proof_finalized`.

**Green**, the same two tests after the code, one process:
```
Ran 2 tests in 17.825s

OK
```

**Sabotages.** Each is a one-hunk change to product bytes. The driver restores the original bytes after each run and asserts the sha256 matches again. Driver: `<my scratchpad>/4600/sabotage_4600.py`. Each run covered the two witnesses only; E\* was **not** run on any sabotage (see §9).

| σ | hunk | result (verbatim result line) | red |
|---|---|---|---|
| s1 (first form, **invalid**) | served clause spliced into a SQL syntax error | `FAILED (failures=2)` — but the failure is `SyntaxError: syntax error at or near "WHERE"` in the terminal organ, **not** the semantic sabotage | not counted |
| s1b | `a.status = 'served'` → `false` (the served clause made vacuous) | `FAILED (failures=1)` | (a/b) witness: the served card was held |
| s2 | terminal ignores the rest holds (`if waits and False`) | `FAILED (failures=2)` | both |
| s3 | `_dispatch` never completes recalls (`recalled = 0`) | `FAILED (failures=1)` | (c/d) |
| s4 | completion also ends `claimed` items | `FAILED (failures=1)` | (c/d): item not `claimed` |
| s5 | completion also ends a draft's arm (all three states) | `FAILED (failures=1)` | (a/b): draft's item not `pending` |
| s6 | holds read drops the rest holds (`rest_holds=[]`) | `FAILED (failures=2)` | both |
| s7 | an ended item (`dead_letter`) counted as live | `FAILED (failures=1)` | (c/d): the card never rests |
| s8 | the recall's payload loses `superseded_approval_id` (a renamed key) | `FAILED (errors=1)` — `KeyError: 'superseded_approval_id'` at the (d) assertion | (c/d) |

The sabotage runs and the first green run were made before three prose-only edits: two docstring sentences in `lifecycle.py`, the `holds.py` header paragraph, and the test module's import split onto two lines. The module run in §6 is on the committed bytes.

## 6 · The module runs, one process, on the committed bytes

The brief's set is the witness module plus `test_statespec` and `test_console_holds`. Because this unit adds SQL, I added the wall's `test_tenancy_guard` and `test_suite_integrity`.

Command: `SPINE_TEST_WORKER=4600 PYTHONPATH=<worktree> /usr/bin/time -p python3 -m unittest packages.spine.tests.test_terminal_organ packages.spine.tests.test_statespec packages.spine.tests.test_console_holds packages.spine.tests.test_tenancy_guard packages.spine.tests.test_suite_integrity`

Started 01:12:15Z, ended 01:13:43Z:
```
Ran 102 tests in 87.870s

OK
real 88.47
user 38.32
sys 6.71
```

`unittest.TestLoader().loadTestsFromName(...).countTestCases()` gives the split: `test_terminal_organ 25 · test_statespec 33 · test_console_holds 27 · test_tenancy_guard 11 · test_suite_integrity 6` = 102. `test_terminal_organ` went from 23 to 25 tests.

An earlier run of the same set, before the prose-only edits, gave `Ran 102 tests in 89.527s` / `OK` / `real 90.14`.

## 7 · archmap and check_landing

- `python3 tools/archmap.py --check` first failed on my unregenerated tree, as expected: `committed: **88 modules · 393 public symbols**` vs `generated: **88 modules · 396 public symbols**` (the three new public symbols are `RestHold`, `rest_holds`, `complete_recalls`). I regenerated the map with `python3 tools/archmap.py > <scratch>` and copied it in. The final check printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` with exit 0.
- `python3 evals/check_landing.py --base df55890c781f5954432f26716b53dc9af962d1c4 --head HEAD` gave exit 0. I read the exit status in its own command, and ran `git push` as a separate command afterwards. Verbatim:
```
check_landing: base df55890c781f  head HEAD  1 commit(s)  6 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · f564146 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df5
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 408 added line(s) in 6 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

## 8 · The ledger delta, proposed for `L-S7.zero-audience`

This is a delta to merge into the base row. It is not a paste.

- **state:** RED → **AMBER**. The mechanism and witnesses are named. The witnesses are isolated (neither is E\* or a carve-out), and no door has run yet.
- **capability**, the new sentence:
  > The zero-audience rest (ruling 118): a card whose audience count is zero after `protect_complete` (read as no audience slot served) rests as `resolved_pending_proof` only when no draft is armed and no recall is in flight on §5.7's rail: a live `notice.dispatch` item of a `pending_approval`, `withdrawn` or `rejected` notice. Otherwise the terminal organ holds it `active` at layer `rest`, and the card's holds read names the reason and the notice, evaluated on every beat and every read. The rail completes a recall: a pending item whose approval was superseded ends `dead_letter` before the drain, and the next beat rests the card. The proof carries no protection claim of its own; a recalled notice's chain is its approval and the withdrawal superseding it, with no dispatch, serving end or delivery. Witnessed in isolation only. `draft_armed` is reachable in production only through `reassess.py`'s retouch, which has no production caller. A claim whose dispatcher died keeps its recall in flight (no reaper).
- **mechanism:** `packages.spine.notify.lifecycle::rest_holds; packages.spine.notify.lifecycle::complete_recalls; organ:terminal; organ:dispatch; route:GET /api/console/cards/{card_id}/holds`
- **witness**, in the ledger's syntax:
  - `tests/test_terminal_organ.py::TheTerminalHolds::test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY`
  - `tests/test_terminal_organ.py::TheTerminalHolds::test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH`
  - Full dotted names: `packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY` and `packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH`.
- **floor:** `n/a`.
- **evidence:** `<report>`: this report and the door's, at the tracked paths the landing gives them, plus `exchange/RULINGS_2026-09-25.md` as the row already carries. The row's evidence column accepts only tracked files, and this report is in the scratchpad until a landing carries it.
- **ceilings:**
  - (i) The rest read happens before the engine's lock; the upgrade is a `belt=` under the lock.
  - (ii) `dead_letter` is shared with failing items until a `superseded` state exists (a migration).
  - (iii) A dead dispatcher's claim holds its recall in flight forever (no reaper).
  - (iv) The recall completes only where the dispatch organ runs, which needs the SMS seam. Arming happens only there too, apart from a confession's human act.
  - (v) The web surface does not render `rest_holds` yet; the API field comes first, as with `correction_holds`.
  - (vi) The store holds more than the model at this gate, because the model has no rail axis.

## 9 · What the brief asked that I did not do, and why

- **The console's card read:** I read this as `GET /cards/{id}/holds`, the card's own "why will this not close" read, and it carries the reason. The queue row (`console/queue.py`) is unchanged. `web/src/console/Holds.tsx` does not render `rest_holds`: the sentence for each reason is his to seat, and the raw machine word rides the API as `correction_holds` does. The surface is a follow-up.
- **"Counts only what stands after recalls":** there is no protection count in the proof to correct (§2). I pinned the absence and the chain's own account in (d) and added no claim. If the orchestrator wants the proof to state a count, for example on `card.proof_finalized`, that is a new unit and possibly his word.
- **Statespec addition:** none. I judged that the smallest faithful place for a rail clause is the store, not a new model axis. That is a judgment for the door.
- **Signal against E\*:** not established. I did not run E\* on any sabotage, so condition S2 of doctrine §1 ("no end-to-end test already refuses that σ") is unmeasured for all eight.
- **Modules I did not run** (the brief limits the runs): `test_lifecycle`, `test_notify_dispatch`, `test_console_reject`, `test_confession`, the journeys, `test_living_loop` and `test_archmap`. Several of them drive `_dispatch` with a fake wire.
  - Read, not run: I searched the tests for exact-dict assertions on the dispatch organ's output and found none. I also found no test asserting that a withdrawn or rejected notice's pending item stays `pending` across a beat with an adapter. Journey 4 asserts an **approved** notice's item stays `pending` under a freeze and later becomes `executed`; `complete_recalls` does not touch approved notices.
  - The oracle is the verdict on these.
- **Production reach of `draft_armed`:** not established. `reassess_notice` has no production caller (`protect.py`'s own inventory says so), so the witness applies `reassess.py`'s retouch CAS by hand. `recall_in_flight` is production-reachable: approve, a beat arms it, the send is refused (for example by a freeze) or a dispatcher holds the claim, then the recall and the discharge.

## 10 · Not verified

- CI's interpreter (3.12) and OpenSSL: every run here used the local `python3` and the local test TSA.
- Behaviour under two real worker processes. The `claimed` case is a stalled claim made in-process (journey 4's pattern), not a second process.
- Whether a rail item is ever `claimed` for a `pending_approval` notice in production. The fence refuses such a notice before it claims, so I believe not, but I did not drive it.

## 11 · The revert

`git revert f564146ac435af5398096476b647d30890340c8b` on whatever branch carries it. The unit is one commit and touches no migration.

## 12 · Slips, disclosed

1. **s1 was not a sabotage.** My first splice turned the SQL into a syntax error. Its red was a `SyntaxError`, not the semantic defect. I caught it by reading the output, redid it as s1b, and kept both rows in §5.
2. **I piped `git push` into `tail`.** That hid the push's own exit status, which is the "pipe hiding an exit status" class. The push decision was gated on check_landing's exit 0, read in its own earlier command, and I confirmed the push afterwards with `git ls-remote` (sha `f564146a…` equals HEAD). It was still a pipe on a push.
3. **I used `cd <worktree> && …` in several early read-only search commands**, which is the "`cd` in a command chain" class. None of them wrote anything; every write, commit and push used absolute paths or `git -C`.
4. **Some of my searches over `exchange`/`evidence` excluded the three walled directories but not `*DOSSIER*`, `crucible/ANSWERS*` or `.env`.** `git ls-files`, filtered for those name patterns, lists 0 tracked files, so no hit was possible. None of my searches printed a line from a walled path.
5. **Attribution trailer:** I used the brief's `Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>`. The harness's attribution reminder gives `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. I followed the brief because it is the campaign's maker shape: `git log -5 origin/main` shows maker commits carrying it, beside a `Landing-Basis` that names `4002d60b`. The difference is disclosed here.

## 13 · Cost

- **Tokens:** about 425,000, by my own count from the harness's remaining-token counter (15,000,000 at the start, about 14,575,000 while writing this). This is context accounting, not a billed measurement.
- **Tool uses:** about 100, counted by hand from my transcript. That is an estimate, not a measurement.
- **Wall time:** from 00:44:23Z (the first `date`) to about 01:17Z, roughly 33 minutes.
- **Test compute:** the red run 17.1 s; the green run 17.8 s; nine sabotage runs of about 18 s each; two five-module runs of 89.5 s and 87.9 s.
