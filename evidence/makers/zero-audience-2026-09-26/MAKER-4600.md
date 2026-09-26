*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 4 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4600 — ruling 118, the zero-audience rest (row `L-S7.zero-audience`)

Maker 4600 (Opus 5.5, xhigh). One unit, one commit, pushed. I spawned no agents. I did not land anything. The door is not mine to run.

## 1 · Tip and base

- **Base:** `origin/main` at my fetch (2026-09-26 00:44Z) is `df55890c781f5954432f26716b53dc9af962d1c4`, "fix: a stop during the worker's reconnect backoff is honoured; journey 4's heading".
- **Worktree:** `~/Work/.libration-platform-worktrees/zero-audience-rest-4600`, branch `claude/zero-audience-rest-4600`, made by `git worktree add -b … df55890c…`.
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
5. **Attribution trailer:** I used the brief's `Co-Authored-By: Claude Opus 5.5 (1M context) <[an address-shaped token the person-data guard refuses, redacted]>`. The harness's attribution reminder gives `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`. I followed the brief because it is the campaign's maker shape: `git log -5 origin/main` shows maker commits carrying it, beside a `Landing-Basis` that names `4002d60b`. The difference is disclosed here.

## 13 · Cost

- **Tokens:** about 425,000, by my own count from the harness's remaining-token counter (15,000,000 at the start, about 14,575,000 while writing this). This is context accounting, not a billed measurement.
- **Tool uses:** about 100, counted by hand from my transcript. That is an estimate, not a measurement.
- **Wall time:** from 00:44:23Z (the first `date`) to about 01:17Z, roughly 33 minutes.
- **Test compute:** the red run 17.1 s; the green run 17.8 s; nine sabotage runs of about 18 s each; two five-module runs of 89.5 s and 87.9 s.

---

## APPENDED 2026-09-26 01:48Z · the second commit, on door 4613's A1, A3 and A5

This section follows the coordinator's message relaying door 4613 (SAFE on `f564146a`, no blocking finding). I read the door report's Advisory whole: `…/scratchpad/doors/zero-audience-rest-DOOR-4613.md`. I spawned no agents.

### A · Tip

- **Base:** still `df55890c781f5954432f26716b53dc9af962d1c4`.
- **Branch:** now carries two commits:
  - `f564146ac435af5398096476b647d30890340c8b` (the unit);
  - `943805cefd5247d81c50ee9c34c2292daa686a54` (this cure).
- **Pushed:** `git push origin claude/zero-audience-rest-4600`, run as its own command with no pipe, printed `f564146a..943805ce  claude/zero-audience-rest-4600 -> claude/zero-audience-rest-4600`. `git ls-remote` then gave `943805cefd5247d81c50ee9c34c2292daa686a54	refs/heads/claude/zero-audience-rest-4600`.
- **Tree state:** `git status --porcelain` printed 0 lines.
- **`origin/main`:** has moved to `ce2ecb52` ("records: part 10 v3 …"). I did not rebase onto it; the coordinator named `--base df55890c`.

### B · Files changed by the second commit

Numstat is `git diff --numstat f564146a HEAD`; line counts and sha256 (first 16 hex) are at HEAD `943805ce`.

| file | +/− | lines | sha256 (16) |
|---|---|---|---|
| `web/src/console/Holds.tsx` | +16 / −0 | 711 | `7966b023e3a2fe04` |
| `web/src/console/Holds.test.tsx` | +16 / −0 | 480 | `e67072b160b75231` |
| `packages/spine/worker.py` | +17 / −13 | 2277 | `59db45f6e7a10b5a` |
| `packages/spine/notify/lifecycle.py` | +18 / −8 | 590 | `ec4018f3d77ab7c4` |
| `packages/spine/console/holds.py` | +10 / −7 | 286 | `9fabe9faba03eb00` |
| `packages/spine/tests/test_terminal_organ.py` | +37 / −2 | 1537 | `9526c482402acba8` |
| `ARCHITECTURE_MAP.md` (regenerated) | +1 / −1 | 1425 | `fc9941a4f3bd1767` |

For the first commit's own file table, §4 above still holds at `f564146a`.

### C · What changed, per advisory

**A1: the panel is silent, not calm, over a held rest.**
- `Holds.tsx`'s `clear` now also requires `(data.rest_holds ?? []).length === 0` and `(data.correction_holds ?? []).length === 0`.
- `CardHolds` gains the two optional fields, plus a `RestHold` type.
- Neither list is rendered and no sentence was added; their sentences are his to seat.
- No line carrying ⚑ or ⌁ was edited. The ⚑ comment block above the calm paragraph is untouched, and my explanation sits at the `clear` computation.
- Absent fields read as empty. The Python read always serves both, defaulting to `[]`. The older vitest fixtures omit them and still speak the calm, so the change is compatible with them.

**A3: `complete_recalls` moved to the terminal organ.**
- It runs per tenant, before the organ reads the gate, and is not gated on the SMS seam. The terminal organ's own seam, sign plus the pinned CA, is required for any rest at all.
- The terminal's output carries `"recalled": n` only when n > 0 (the `unverified` key's shape), so every existing exact-dict assertion on `out["terminal"]` is unchanged when nothing is recalled.
- **The dispatch-side call is removed.** It did only two things the terminal's does not, and neither changes what is sent or what rests:
  - It ended a recall made between beats before that beat's drain attempted it once. The fence refuses it at `claim_for_send` (`current_epoch` raises before the claim UPDATE), so nothing is claimed; the attempt shows once in `dispatch.refused`.
  - On a campus with the SMS seam but no proof seam, it ended recalled items the drain would otherwise attempt and refuse every beat. No card rests on such a campus, since the terminal organ does not run there.
- The first witness's (c) assertion moved with the call: `out["dispatch"]["recalled"] == 1` became `"recalled": 1` inside `out["terminal"]`.
- The worker header's organ 3 and organ 10 sentences, and `complete_recalls`' docstring, say where it runs.
- `dispatch.py`'s amended sentence ("the one writer of `dead_letter` is `lifecycle.py::complete_recalls`") is still true and unchanged.

**A5: `rest_holds` is keyed on the rest gate.** I chose to key the read, not reword the paragraph.
- The SELECT now also requires `EXISTS (spine.cards c … base = 'active' AND resolve = 'verified_resolved' AND protect = 'protect_complete')`, with its own `c.tenant_id = %s`.
- A card off the gate reads `[]`. Such a card is not resting for a reason the four clauses, or its resolve track, already name.
- The `holds.py` header paragraph and field comment, and the `rest_holds` docstring, say so.
- One consequence to know: on an off-gate card whose four clauses are clear, for example `(active, work_done, protect_complete)` with a recall's rail item still live, the calm still renders. `rest_holds` is empty there by this choice, and the calm sentence "claims nothing about whether an act exists to close this card". The rest hold appears once the card reaches the gate.

### D · Red first, then green

- **Vitest red** (`npm --prefix web test -- src/console/Holds.test.tsx`, after the types and the witness were added, before the `clear` change):
  ```
  × src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a card held at REST or at its RETURN is never read as calm (door 4613 A1) — the panel stays silent 8ms
    → expected <p class="esccalm"></p> to be null
   Test Files  1 failed (1)
        Tests  1 failed | 29 passed (30)
  ```
- **Vitest green**, the same module: `Test Files  1 passed (1)` / `Tests  30 passed (30)`.
- **Vitest, the whole console suite** (`npm --prefix web test`): `Test Files  10 passed (10)` / `Tests  282 passed (282)` / `Duration  29.61s`.
- **`npm --prefix web run build`** (`tsc -b && vite build`): exit 0, `✓ built in 420ms`. I installed the locked set first with `npm --prefix <worktree>/web ci` (exit 0), because my worktree had no `web/node_modules`.
- **Python red**, `SPINE_TEST_WORKER=4600`, on `f564146a` plus the new witnesses:
  - `test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH`: `AssertionError: Lists differ: [('3f8b9a9c-…', 'withdrawn', 'recall_in_flight')] != []`. This is the D7 shape: off the gate, the read carried the hold.
  - The new `test_a_PENDING_RECALL_completes_and_the_card_RESTS_with_NO_SMS_SEAM`: `AssertionError: {'resolved': 0, 'returned': 0, 'held': [{'card_id': '4[118 chars]8'}]} != {'resolved': 1, 'returned': 0, 'held': [], 'recalled': 1}`. This is D5: with no seam, the card held.
  - Result: `Ran 2 tests in 15.936s` / `FAILED (failures=2)`.
- **Python green**, the three ruling-118 witnesses: `Ran 3 tests in 16.831s` / `OK`.
- The new witness's full dotted name: `packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_PENDING_RECALL_completes_and_the_card_RESTS_with_NO_SMS_SEAM`.

**Sabotages.** Each is one hunk, restored and re-hashed after the run; the driver is `<my scratchpad>/4600/sabotage2_4600.py`. All four bite. E\* was not run on any of them.

| σ | hunk | result line |
|---|---|---|
| t1 | terminal never completes (`recalled = 0`) | `FAILED (failures=2)`: the (c/d) witness and the D5 witness |
| t2 | gate clause made vacuous (`… OR true)`) | `FAILED (failures=1)`: the (c/d) witness, D7 assertion |
| t3 | calm ignores `rest_holds` | `Tests  1 failed \| 29 passed (30)` |
| t4 | calm ignores `correction_holds` | `Tests  1 failed \| 29 passed (30)` |

### E · The module runs, one process, on `943805ce`'s bytes

Command: `SPINE_TEST_WORKER=4600 … python3 -m unittest packages.spine.tests.test_terminal_organ packages.spine.tests.test_statespec packages.spine.tests.test_console_holds packages.spine.tests.test_tenancy_guard packages.spine.tests.test_suite_integrity`, run 01:44:41Z–01:46:09Z:
```
Ran 103 tests in 87.563s

OK
real 88.17
```
That is 102 plus the one new witness. Afterwards `docker ps -a --filter name=spine-intake-test-pg-4600` printed nothing.

### F · archmap and check_landing

- **archmap:** `--check` first printed `differs from regeneration at line 392` (the `rest_holds` docstring's first line). I regenerated the map, and the check then printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **check_landing:** `python3 evals/check_landing.py --base df55890c781f5954432f26716b53dc9af962d1c4 --head HEAD` gave exit 0. I read the exit status before pushing.
  ```
  check_landing: base df55890c781f  head HEAD  2 commit(s)  8 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  • trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
    · 943805c declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df5
    · f564146 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df5
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 489 added line(s) in 8 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```
- **Trailers:** as before. The subject names door 4613's A1, A3 and A5. The body also corrects the first commit's sentence: "rested all three zero-audience cards" should read "rested all three cards, two of them zero-audience" (A2).

### G · Corrections to the sections above, pointing back

- **§3 (A2):** the exact wording is that the base rested and sealed all three cards of the first witness, **two of them zero-audience**. The third has slot 0 `served` and is the scope control. §3's words were true but did not give the split. The first commit's body got it wrong ("all three zero-audience cards"), and the second commit's body corrects it.
- **§4, `worker.py` bullet:** `_dispatch` no longer calls `complete_recalls` and no longer reports `recalled`. The terminal organ does both (§C above).
- **§8, the ledger delta** is superseded in these points:
  - **mechanism:** `packages.spine.notify.lifecycle::rest_holds; packages.spine.notify.lifecycle::complete_recalls; organ:terminal; route:GET /api/console/cards/{card_id}/holds`. `organ:dispatch` is dropped.
  - **capability, the sentences that change:**
    - "rests … only when … no recall is in flight" now reads at the rest gate, and the holds read is empty off it.
    - "The rail completes a recall" now reads: the terminal organ, per tenant and whatever the SMS seam, ends every **pending** item of every `withdrawn` or `rejected` notice before it reads the gate, and the card rests in that beat.
    - **A4, as the ledger sentence should say:** this rail change is wider than the rest. It ends such items on every card of the tenant, including cards with a served slot and cards off the gate. That is safe because those items could never fly and no edge leaves either state.
    - The console panel stays silent, not calm, while `rest_holds` or `correction_holds` holds.
  - **witness:** add `tests/test_terminal_organ.py::TheTerminalHolds::test_a_PENDING_RECALL_completes_and_the_card_RESTS_with_NO_SMS_SEAM`. The Holds vitest case ("a card held at REST or at its RETURN is never read as calm") is the surface's witness; the ledger's witness syntax names Python tests only, so it is listed here for the record.
  - **ceilings:**
    - (iv) now reads: a recall completes wherever the terminal organ runs, which needs the sign and pinned-CA seam. That is the same seam a rest itself needs, so the SMS seam no longer matters.
    - (v) now reads: the surface does not render `rest_holds` and stays silent over it.
    - (i), (ii), (iii) and (vi) stand.
    - New: an off-gate card with clear clauses and a live recall item can still read calm (§C, A5).
  - **state:** AMBER, unchanged.

### H · Not done, and not verified

- **A6 (the future dead-letter page) and A7 (E\* admission)** are the door's notes for later units and for the orchestrator. I made no change for them.
- **E\* against the new sabotages:** not run, so doctrine S2 is unmeasured for t1–t4, as for s1–s8.
- **The door's could-not-verify items** stand as the door wrote them. I did not drive D6, the `executed`-then-recalled leg.
- **Modules outside the allowed set** were not run, including `test_living_loop`, the journeys and `test_worker_seams`.
  - Read, not run: `test_living_loop.py:2601`, `test_worker_seams.py:503/508` and journeys 5 and the loop's `waiting` compare `out["terminal"]` to an exact dict. I found no recall of an armed notice in those tests (a grep for withdraw/reject over the relevant spans came back empty), so `recalled` stays absent there.

### I · Slips in this part

- None new that I know of. Every command used absolute paths or `git -C`. The push ran as its own command with no pipe.

### J · Cost of this part

- **Tokens:** about 60,000, by my count from the counter (about 14,562,700 at the first handback, about 14,502,000 now). This is context accounting, not a billed measurement.
- **Tool uses:** about 22, counted by hand. That is an estimate.
- **Wall time:** from the door read to this line, about 12 minutes; `npm ci` started at 01:38:50Z.
- **Test compute:**
  - Python: the red run 15.9 s; the green run 16.8 s; two Python sabotages of about 16 s each; the module run 88.2 s real.
  - Vitest: the red and green module runs, two vitest sabotages, and the whole suite (29.6 s).
  - The build.

---

## Re-cut onto 8190d3be

Written 2026-09-26 at about 04:35Z, in answer to the coordinator's message: the landing cut of `f564146a` and `943805ce` onto `origin/main` `8190d3be` stopped with conflicts in `worker.py`, `test_terminal_organ.py` and `ARCHITECTURE_MAP.md`. I spawned no agents, and I touched neither main nor any landing branch.

### 1 · The new branch

- **Base:** `origin/main` = `8190d3be831f4c4b0f0f4bddd6eec2969ad459ff`, fetched at 04:13:16Z. Its subject is "outsider: a reopened not-campus card with no dispatched audience re-enters triage …", the #278 landing, which includes `9cbb570b` and `5ba9a7d9`.
- **Worktree and branch:** `~/Work/.libration-platform-worktrees/zero-audience-rest-4600-v2`, branch `claude/zero-audience-rest-4600-v2`.
- **The two commits** come from `git cherry-pick -x`; each message ends with a `(cherry picked from commit …)` line after the trailers, the same shape as #278's commits.
  - `6bd30b341e58e3ddb80c693503169f9c0fe2d048` — "fix: the zero-audience rest — a card that protected nobody rests only when nothing it armed is still on the rail (ruling 118)", from `f564146a`.
  - `20f2d4517e2ede47a65ed8e474e15e789f913475` — "fix: door 4613's A1, A3 and A5 on the zero-audience rest — …", from `943805ce`.
- **Subjects:** unchanged.
- **Message edits:** only three.
  - The Landing-Basis trailer is now exactly the coordinator's, `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md`, without the old "at df55890c".
  - Commit 1's red-first sentence now says what door 4613's A2 asked: "rested all three cards of the first witness, two of them zero-audience".
  - Commit 2's A2 paragraph now points at the first cut's `f564146a` as the commit that carried the wrong sentence.
- **Pushed:** `git push -u origin claude/zero-audience-rest-4600-v2`, run as its own command after the checker's exit 0, printed `* [new branch] claude/zero-audience-rest-4600-v2 -> claude/zero-audience-rest-4600-v2`. `git ls-remote` then gave `20f2d4517e2ede47a65ed8e474e15e789f913475	refs/heads/claude/zero-audience-rest-4600-v2`, equal to HEAD.
- **Tree state:** `git status --porcelain` printed 0 lines.
- **The old branch** `claude/zero-audience-rest-4600` (`943805ce`) stands as pushed. I neither deleted nor force-pushed it.

### 2 · What I read first

I read `git log -p 9cbb570b^..8190d3be -- packages/spine/worker.py packages/spine/console/holds.py`. Only those two #278 commits touch this unit's files after my old base. They are the only commits in `df55890c..8190d3be` on any of the eight paths (`git log df55890c..8190d3be -- <the eight paths>`).
- `9cbb570b` added to `worker.py`:
  - `_REENTRY`, `_LIVE_RATIFICATION` and `_LIVE_PARAMS`;
  - the live-ratification read in `_ratified_claims` and `_route_ratified`;
  - `_DISPATCHED` and `_verdict_errors`;
  - in `_terminal`, `reentering = _verdict_errors(...)`, the export fallback `(pending or list(returning) or reentering)[0]`, the `reopen_verdict_error` moves, and `returned = reterminalize + reopen_verdict_error`.
- `5ba9a7d9` moved `_DISPATCHED` to `notify/correction.py` as `DISPATCHED` and `BACK_TO_TRIAGE`, changed the correction import, and dropped the `Notice` import.
- In `test_terminal_organ.py`, `5ba9a7d9` added a module-docstring paragraph, the `_turned_away` helper and two tests.
- In `holds.py`, it widened one `CorrectionHold` field comment.

### 3 · The resolved hunks

**Pick 1** (`f564146a` → `6bd30b34`). Three files conflicted; `holds.py`, `lifecycle.py` and `dispatch.py` auto-merged.

| # | where | main had | mine had | kept |
|---|---|---|---|---|
| 1 | `worker.py` imports (≈268) | `from packages.spine.notify.lifecycle import expire_due_notices` + `from packages.spine.notify.correction import (BACK_TO_TRIAGE, DISPATCHED, correction_holds)` | `from packages.spine.notify.lifecycle import (complete_recalls, expire_due_notices, rest_holds)` + `from packages.spine.notify.correction import correction_holds` | both widened imports: my lifecycle line, main's correction line |
| 2 | `test_terminal_organ.py` module docstring (≈61) | the "OTHER return on §5.9's row (J-1.outsider, ruling 117; door 4611 …)" paragraph | the "THE ZERO-AUDIENCE REST (ruling 118)" paragraph, at the same spot | both, main's first |
| 3 | `test_terminal_organ.py` class tail (≈1294) | `_turned_away` and the two outsider tests | the ruling-118 section (helpers `_slot`, `_approved`, `_recall`, `_discharge`, `_rail`, `_protect`, `_waits` and the two witnesses) | both, main's first. No collisions: both `uniq -d` checks printed nothing, one over tenant ids and one over `def _…` helper names. |
| 4 | `ARCHITECTURE_MAP.md` line 15 | `**88 modules · 395 public symbols**` | `**88 modules · 396 public symbols**` | not hand-edited. Regenerated with `python3 tools/archmap.py > <scratch>`, copied in, and checked byte-equal. It now reads `398`, which is main's 395 plus `RestHold`, `complete_recalls` and `rest_holds`. |

My `_terminal` rest check, before `resolve_pending_proof`, auto-merged into main's `_terminal`.

**Pick 2** (`943805ce` → `20f2d451`). One conflict; `ARCHITECTURE_MAP.md`, `holds.py`, `lifecycle.py`, `test_terminal_organ.py` and both `web/src/console` files auto-merged.

| # | where | main had | mine had | kept |
|---|---|---|---|---|
| 5 | `worker.py` `_terminal`'s early return (≈1501) | `reentering = _verdict_errors(conn, tenant_id=tenant_id)` / `if not pending and not returning and not reentering:` / `return {"resolved": 0, "returned": 0, "held": held}` | `if not pending and not returning:` / `return {…, "held": held, **({"recalled": recalled} if recalled else {})}` | main's `reentering` line and three-way condition, plus my `recalled` key |

The later `out = {…}` merged cleanly: main's `returned = reterminalize + reopen_verdict_error` with my `recalled` key. The map auto-merged, and `archmap --check` already read byte-equal; I regenerated it anyway and it stayed equal.

**Proof that the resolution adds nothing beyond the two units**, measured:
- For each of the eight paths, I compared the `+`/`−` lines of `git diff -U0 df55890c 8190d3be` (main's own change) with those of `git diff -U0 943805ce 20f2d451` (the re-cut minus my old tip). The result was `SAME-DELTA` for `worker.py` (139 lines), `test_terminal_organ.py` (94), `holds.py` (5), and the five paths main never touched (0 each).
- The only difference is `ARCHITECTURE_MAP.md`'s regenerated count: `393→395` on main against `396→398` on mine.
- Each re-cut commit's `--numstat` equals its original's: pick 1 is 4/1, 36/2, 6/2, 85/0, 245/1, 32/7; pick 2 is 1/1, 10/7, 18/8, 37/2, 17/13, 16/0, 16/0.

**Files at the re-cut tip.** `git diff --numstat 8190d3be HEAD`; line counts are `git show HEAD:<f> | wc -l`; sha256 is the first 16 hex.

| file | +/− vs 8190d3be | lines | sha256 (16) |
|---|---|---|---|
| `packages/spine/worker.py` | +33 / −4 | 2368 | `2e19b69fa307c78f` |
| `packages/spine/tests/test_terminal_organ.py` | +280 / −1 | 1631 | `4ba75d1573ac6b8e` |
| `packages/spine/notify/lifecycle.py` | +95 / −0 | 590 | `ec4018f3d77ab7c4` (= `943805ce`'s) |
| `packages/spine/console/holds.py` | +39 / −2 | 287 | `466025b006318a4b` |
| `packages/spine/notify/dispatch.py` | +6 / −2 | 1059 | `429e8becb42f290d` (= `943805ce`'s) |
| `web/src/console/Holds.tsx` | +16 / −0 | 711 | `7966b023e3a2fe04` (= `943805ce`'s) |
| `web/src/console/Holds.test.tsx` | +16 / −0 | 480 | `e67072b160b75231` (= `943805ce`'s) |
| `ARCHITECTURE_MAP.md` | +4 / −1 | 1428 | `32c1a273fcf0729f` |

### 4 · Red first on this unit's own σ, then green, on the re-cut tree

The driver is `<my scratchpad>/4600/sabotage_v2_4600.py`. It applies one hunk at a time, restores the original bytes and re-hashes them. It runs the three ruling-118 witnesses with `SPINE_TEST_WORKER=4600`, or the Holds vitest module. It ran 04:17:09Z–04:20:18Z. Verbatim:

```
v2-none: exit 0 | OK |
v2-s1b-served-clause-vacuous: exit 1 | FAILED (failures=1) | test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY
v2-s2-terminal-ignores-rest: exit 1 | FAILED (failures=2) | test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY; test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH
v2-s4-completion-ends-claimed: exit 1 | FAILED (failures=2) | test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY; test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH
v2-s5-completion-ends-draft-arm: exit 1 | FAILED (failures=1) | test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY
v2-s6-holds-read-silent: exit 1 | FAILED (failures=3) | test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY; test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH; test_a_PENDING_RECALL_completes_and_the_card_RESTS_with_NO_SMS_SEAM
v2-s7-ended-item-counted-live: exit 1 | FAILED (failures=2) | test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH; test_a_PENDING_RECALL_completes_and_the_card_RESTS_with_NO_SMS_SEAM
v2-s8-recall-payload-unsuperseded: exit 1 | FAILED (errors=1) | test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH
v2-t1-terminal-never-completes: exit 1 | FAILED (failures=2) | test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH; test_a_PENDING_RECALL_completes_and_the_card_RESTS_with_NO_SMS_SEAM
v2-t2-rest-read-off-the-gate: exit 1 | FAILED (failures=1) | test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH
v2-t3-calm-ignores-rest: exit 1 | Tests  1 failed | 29 passed (30) | × src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a card held at REST or at its
v2-t4-calm-ignores-correction: exit 1 | Tests  1 failed | 29 passed (30) | × src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a card held at REST or at its
```

- The unsabotaged line (`v2-none`) is `Ran 3 tests in 16.342s` / `OK`, from its own output file.
- s3 (the dispatch-side call) is gone with that call; t1 is its successor.
- On this tree s4 and s6 redden more witnesses than on the first cut. Under s4, the terminal organ now ends the served card's claimed item and reports `recalled`. Under s6, the D5 witness reads the holds too.
- All eleven σ turned their witnesses red. E\* was not run on any σ, so doctrine S2 stays unmeasured, as before.

### 5 · The module runs, one process, on `20f2d451`'s bytes

The command, with `SPINE_TEST_WORKER=4600` and container `spine-intake-test-pg-4600`: `PYTHONPATH=<v2 worktree> /usr/bin/time -p python3 -P -m unittest` over `test_terminal_organ`, `test_worker_seams`, the E\* modules this unit's code runs through (`test_living_loop`, `test_full_loop_rehearsal`, `test_journey_1_member_reports` … `test_journey_5_verifier_establishes`, `test_console_holds`, `test_lifecycle`), and `test_statespec`, `test_tenancy_guard` and `test_suite_integrity`.

- **First run, 04:20:37Z–04:26:35Z: RED, and the cause is my own race** (slip 2 below):
  ```
  FAIL: test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG (packages.spine.tests.test_journey_1_member_reports.JourneyOne.test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG)
  AssertionError: Lists differ: [] != ['/assets']
  Ran 182 tests in 357.053s
  FAILED (failures=1)
  real 357.82
  ```
  - While that run was in progress, I ran `npm --prefix <v2>/web run build` in the same worktree. `web/dist`'s mtime is 09:51:18 local (04:21:18Z), after the run started at 04:20:37Z.
  - So the app had been imported with no `web/dist` and no `/assets` mount. When journey 1 later asked `CONSOLE_DIST.is_dir()`, the answer was true.
- **Re-run, with nothing else touching the tree, 04:27:11Z–04:33:15Z:**
  ```
  Ran 182 tests in 363.327s

  OK
  real 363.98
  ```
  - `unittest.TestLoader().countTestCases()` gives the split: `test_terminal_organ 28 · test_worker_seams 16 · test_living_loop 20 · test_full_loop_rehearsal 1 · test_journey_1 1 · test_journey_2 1 · test_journey_3 1 · test_journey_4 1 · test_journey_5 1 · test_console_holds 27 · test_lifecycle 35 · test_statespec 33 · test_tenancy_guard 11 · test_suite_integrity 6` = 182.
  - Afterwards `docker ps -a --filter name=spine-intake-test-pg-4600` printed nothing.
- **Console:**
  - `npm --prefix <v2>/web ci` (exit 0) first, then `npm --prefix <v2>/web test` gave `Test Files  10 passed (10)` / `Tests  282 passed (282)` / `Duration  29.55s`.
  - `npm --prefix <v2>/web run build` gave exit 0, `✓ built in 449ms`.

### 6 · archmap and check_landing

- `python3 tools/archmap.py --check` gave exit 0: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- `python3 evals/check_landing.py --base origin/main --head HEAD` gave **exit 1**:
  ```
  check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD. Both shas are in this checkout, so this is the range as given.
    This is a JUDGEMENT, not an inability.
  ```
  - `origin/main` had moved after my 04:13Z fetch to `9a14322d67d750934fd1e51f11cf2ff012a0a040`: four commits (`c90892ef`, `a74d1dca`, `20fc6126`, `9a14322d`), all "a stop between the worker's beats is honoured (door 4588 A1)" and its follow-ons.
  - They touch `worker.py` (+/− 29 lines), `test_worker_seams.py`, `CAPABILITY_LEDGER.md`, `session/HANDOFF_LOG.md` and two evidence files (`git diff --stat 8190d3be 9a14322d`).
  - `git merge-base --is-ancestor 8190d3be HEAD` gives exit 0; the base I cut from is the ancestor.
- So I ran the checker over the range this re-cut actually spans, `--base 8190d3be831f4c4b0f0f4bddd6eec2969ad459ff --head HEAD`, which gave **exit 0**. I read that exit status before the push:
  ```
  check_landing: base 8190d3be831f  head HEAD  2 commit(s)  8 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
    · fix_plan.md untouched
    · session/HANDOFF_LOG.md untouched
  • trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
    · 20f2d45 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md
    · 6bd30b3 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 489 added line(s) in 8 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```
- **Will the two commits apply onto the newer main?** I simulated both picks without touching any branch:
  - `git merge-tree --write-tree --merge-base=8190d3be 9a14322d 6bd30b34` gave exit 0, tree `a4af42c9…`. That tree went into an unreferenced scratch commit whose parent is `9a14322d`.
  - `git merge-tree --write-tree --merge-base=6bd30b34 <that commit> 20f2d451` gave exit 0, tree `b7ab9b85…`.
  - The resulting tree differs from my tip's tree by exactly main's four commits: 6 files, +997/−9, the same figures as `git diff --stat 8190d3be 9a14322d`.
  - **Not tested:** I ran no test on that combined tree.

### 7 · Slips in this part

1. **The harness moved my working directory to the main checkout** (`~/Work/Libration AI Platform`). My first sabotage run used `python3 -m unittest`, which puts the working directory ahead of `PYTHONPATH`. All ten Python runs of that pass (the unsabotaged run and nine σ) failed at import (`ModuleNotFoundError: No module named 'packages.spine.tests.test_terminal_organ'`) and nothing ran against main's code; the two vitest σ ran correctly regardless. From then on every Python run used `python3 -P` (and the driver `cwd=<v2 worktree>`). The table in §4 is the second driver run. Nothing wrote to the main checkout.
2. **I built `web/dist` in the worktree under test while the module run was in progress.** That red journey 1 on `/assets`. I re-ran the whole set with nothing else touching the tree, and it was green. Both runs are pasted in §5.
3. **`check_landing --base origin/main` was refused** because main moved after my fetch (§6). I did not re-cut a second time. I pushed on the checker's exit 0 over the re-cut's own range, and measured by merge-tree that both commits apply cleanly onto `9a14322d`. Whether to land from `8190d3be` or re-cut again is the hand's call.

### 8 · Cost of this part

- **Tokens:** about 70,000, by my count from the harness's remaining-token counter (about 14,496,600 at the previous handback, about 14,426,000 now). This is context accounting, not a billed measurement.
- **Tool uses:** about 35, counted by hand. That is an estimate.
- **Wall time:** 04:13:16Z (the first `date`) to about 04:36Z, roughly 23 minutes.
- **Test compute:**
  - Python: the sabotage driver 3 min 9 s, plus the first, import-failed driver run of 24 s; the module run twice (357.8 s red, 364.0 s green).
  - Web: `npm ci`, the vitest suite (29.6 s) and the build.

---

## The lexicon guard cure

Written 2026-09-26 at about 06:16Z. It answers the coordinator's message on #283's shard 1, relaying investigator 4616's report (`…/scratchpad/investigations/shard1-283-INV-4616.md`, read as a claim: §0, §1, §4, §5). I spawned no agents, and I worked only in `~/Work/.libration-platform-worktrees/zero-audience-rest-4600-v2`.

### 1 · The rule, as I read it

I read the guard whole: `packages/spine/tests/test_console_lexicon.py`, its module header item 5 ("NO SECOND HOME"), and the class `TheMapIsTheOnlyHome` with `SURFACES`, `FALLBACK`, `_BARE_READ`, `FALLBACK_SITES` and `test_no_surface_composes_prose_where_the_map_answers_null` (:937–1061).
- Founder ruling R8 makes `web/src/console/lexicon.ts` the only home of a wire word's human sentence.
- On every non-test `web/src/console/*.tsx`, **every `??` is a lexicon fallback**. Its right side may only be a bare read of the wire's own field (`x ?? n.state`), because `null` in the map means "render the machine's word raw". Anything else there is a call site composing its own answer.
- The set of fallback sites is pinned by name, as eight `(surface, field)` rows, and compared by equality, so a new `??` is a new site owed a row.
- My door-4613-A1 cure (`20f2d451`) put two `??` reads in `Holds.tsx`: `(data.rest_holds ?? []).length` and `(data.correction_holds ?? []).length`. They were not lexicon fallbacks at all but defaults for possibly-absent arrays. They broke the one meaning the guard gives `??`, and they added two unpinned sites. The guard's first assertion refused the first: `Holds.tsx:627`.
- **The honest cure is not a different spelling of a default** (for example `?.`, which the regex would not see). It is to stop defaulting at all, because the wire never omits these lists:
  - `console/holds.py::CardHolds` declares `correction_holds: list[CorrectionHold] = []` and `rest_holds: list[RestHold] = []`;
  - `read_holds` always passes both (`correction_holds=corrections, rest_holds=waits`);
  - the route `GET /api/console/cards/{card_id}/holds` is `response_model=CardHolds`, which serializes every field. I read that, not measured it at the route.
- For a body that lacks them, I followed the surface's own form for an absent field: the 200-shape check ("A 200 must carry the WHOLE contract … admit it rather than crash or blank"). Such a body is admitted amber and never read as calm.

### 2 · The diff

Commit `8433c818bbe51cd6c44d12808d84460cb0f66e72` on `claude/zero-audience-rest-4600-v2`, parent `20f2d451`. Its subject: "fix: the lexicon guard TheMapIsTheOnlyHome — the holds panel reads its rest and return lists as served, with no `??` on a console surface". It changes two files, +20/−8.

- **`web/src/console/Holds.tsx`** (+11/−8):
  - `CardHolds.correction_holds` and `rest_holds` are now required. Their comment says they are always served (`holds.py`'s defaults are `[]`).
  - The 200-shape check adds `&& Array.isArray(h.correction_holds) && Array.isArray(h.rest_holds)`.
  - Its comment's "all three arrays" becomes "every list". That sentence announces what the check requires, and it had already been wrong at four arrays.
  - `clear` reads `data.rest_holds.length === 0 && data.correction_holds.length === 0`.
  - `Holds.tsx` now has no `??` at all. No line carrying ⚑ or ⌁ was touched: `git diff | grep '^-' | grep -c '⚑\|⌁'` gives `0`.
- **`web/src/console/Holds.test.tsx`** (+9/−0):
  - The fixture `holds()` now carries `correction_holds: []` and `rest_holds: []`, under its own fixture-honesty rule ("every field here is one `console/holds.py` really serves").
  - The door-4613-A1 witness gains one leg: a 200 without the two lists is admitted amber (`.escrefused`) and never calm.
- No product change beyond `Holds.tsx`. `packages/` is untouched, so the architecture map is unchanged.

### 3 · The runs, pasted

All runs used `SPINE_TEST_WORKER=4600` and `PYTHONPATH=<v2 worktree> python3 -P`, with no `cd`.

- **Red first, on the old head `20f2d451`** (`python3 -P -m unittest packages.spine.tests.test_console_lexicon`), exit 1:
  ```
  FAIL: test_no_surface_composes_prose_where_the_map_answers_null (packages.spine.tests.test_console_lexicon.TheMapIsTheOnlyHome.test_no_surface_composes_prose_where_the_map_answers_null)
  AssertionError: unexpectedly None : Holds.tsx:627 falls back to something OTHER than the wire's own word. On these surfaces every `??` is a lexicon fallback …
  Ran 19 tests in 0.337s
  FAILED (failures=1)
  ```
- **Green, same command after the cure**, exit 0: `Ran 19 tests in 0.339s` / `OK`.
- **The Holds vitest module** (`npm --prefix <v2>/web test -- src/console/Holds.test.tsx`), exit 0. Door 4613's A1 witness still passes, with its new leg:
  ```
  ✓ src/console/Holds.test.tsx > §7.1 / §7.3 — the calm is EARNED, the admission is AMBER > a card held at REST or at its RETURN is never read as calm (door 4613 A1) — the panel stays silent 10ms
   Test Files  1 passed (1)
        Tests  30 passed (30)
  ```
- **Sabotages of the cure**, one hunk each, bytes restored and re-hashed (driver `<my scratchpad>/4600/sabotage_lex_4600.py`):
  ```
  x1-shape-check-drops-the-lists: exit 1 | Tests  1 failed | 29 passed (30) | × … a card held at REST or at its RETURN is never read as calm (
  x2-calm-ignores-rest: exit 1 | Tests  1 failed | 29 passed (30) | × … a card held at REST or at its RETURN is never read as calm (
  x3-calm-ignores-correction: exit 1 | Tests  1 failed | 29 passed (30) | × … a card held at REST or at its RETURN is never read as calm (
  ```
- **The whole console suite** (`npm --prefix <v2>/web test`), exit 0: `Test Files  10 passed (10)` / `Tests  282 passed (282)` / `Duration  29.71s`.
- **`npm --prefix <v2>/web run build`** (`tsc -b && vite build`): exit 0, `✓ built in 116ms`.
- **`test_terminal_organ` and `test_worker_seams` in one process**, 06:11:33Z–06:13:35Z, exit 0:
  ```
  Ran 44 tests in 121.765s

  OK
  real 122.08
  ```
  - That is 28 + 16 tests.
  - **Afterwards `spine-intake-test-pg-4600` was still running.** `test_worker_seams` calls `db_util.start_db()` (:267, :532) and never `stop_db`, so when it is the last module the container stays. That is the module's own existing behaviour; I did not change it.
  - I removed my container with `docker rm -f -v spine-intake-test-pg-4600` (exit 0). `docker ps -a --filter name=spine-intake-test-pg-4600` then counted 0.
- **archmap:** `python3 tools/archmap.py --check` gave exit 0: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.

### 4 · check_landing, and which base

- **`--base 912ad9eb --head HEAD`**, as named, gave **exit 1**: `check_landing: ✗ REFUSED — git did not confirm base 912ad9ebb360 as an ancestor of head HEAD …`. This branch was cut from `8190d3be`, and `git merge-base --is-ancestor 912ad9eb HEAD` gives exit 1. The branch's third commit rides the same base as its first two.
  - `origin/main` was still `912ad9eb` at 06:14Z.
  - #283's landing branch `claude/land-zero-audience-2026-09-25` (`a0b58b9c`) is the only place my commits sit on `912ad9eb`.
- **`--base 8190d3be831f4c4b0f0f4bddd6eec2969ad459ff --head HEAD`**, the branch's own range, gave **exit 0**. I read that exit status in its own command before pushing:
  ```
  check_landing: base 8190d3be831f  head HEAD  3 commit(s)  8 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
    · fix_plan.md untouched
    · session/HANDOFF_LOG.md untouched
  • trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
    · 8433c81 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md
    · 20f2d45 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md
    · 6bd30b3 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 503 added line(s) in 8 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```
- **Pushed:** `git push origin claude/zero-audience-rest-4600-v2`, its own command with no pipe, printed `20f2d451..8433c818  claude/zero-audience-rest-4600-v2 -> claude/zero-audience-rest-4600-v2`. `git ls-remote` then gave `8433c818bbe51cd6c44d12808d84460cb0f66e72	refs/heads/claude/zero-audience-rest-4600-v2`, equal to HEAD.
- **Tree state:** `git status --porcelain` printed 0 lines.
- **Onto the landing head**, simulated without touching any branch: `git merge-tree --write-tree --merge-base=20f2d451 a0b58b9c 8433c818` gave exit 0, tree `62250c56…`. Its diff from `a0b58b9c` is exactly this commit: 2 files, +20/−8.
  - On that tree, `grep -o '??'` over the nine console surfaces counts `CaseRoom 6 · Escalations 1 · Ledger 1 · Holds 0 · the other five 0`. That is 8, the same count as `FALLBACK_SITES`' eight rows (CaseRoom 6, Escalations 1, Ledger 1).
  - I did **not** run `test_console_lexicon` on that combined tree: it reads files from a checkout, and I made no checkout of it. The investigator's §5 found the other eight sites on the landing head to be bare reads.

### 5 · Not verified, and slips

- **Not run:** the lexicon guard and the shard-1 slice on main plus these three commits. The cure's effect on the landing tree is by count and by the investigator's measurement, not by a run of mine.
- **No slip that I know of in this part.** I did not use `cd`. The push was its own command. The container was removed at the end, after a module that does not stop it (§3).
- **Why no run caught this earlier:** none of my runs, and none of door 4613's, included `test_console_lexicon`. It is a Python test over the console's `.tsx` sources, so a unit that touches `web/src/console` should run it. I name that here for the next hand; I changed no brief.

### 6 · Cost of this part

- **Tokens:** about 30,000, by my count from the harness's remaining-token counter (about 14,416,000 at this message's arrival, about 14,386,000 now). This is context accounting, not a billed measurement.
- **Tool uses:** about 18, counted by hand. That is an estimate.
- **Wall time:** 06:08:17Z (the first `date`) to about 06:17Z, roughly 9 minutes.
- **Test compute:** two lexicon runs of 0.34 s each; four Holds vitest module runs (three of them sabotages); the whole vitest suite (29.7 s); the build; one two-module Python run (122.1 s real).
