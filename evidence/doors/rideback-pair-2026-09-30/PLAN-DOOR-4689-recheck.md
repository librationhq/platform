*Saved by the orchestrator from door 4689's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4689: re-judgment of the ride-back plan v2 as amended (investigator 4685 plan v2; orchestrator Amendment 1)

## Basis

**Tips**
- **W2:** `git -C W2 rev-parse HEAD` → `1be34465a26686865a02027b66069b2bfc4de706`, and `git status --short` printed nothing.
- `git diff --stat 276fde73 1be34465` → `packages/spine/tests/test_governed_handoff_races.py | 301 +++`, 1 file changed. The plan's anchors at 276fde73 therefore hold for every file I cite.
- I read the tip only with `git show 1be34465:<path>`.
- **Records checkout C:** `git rev-parse HEAD` → `fced91eab664971db966ee099ff82c94b6e9daa7`.

**Measurement**
- Every question below was settled by reading. I started no scratch worktree, no container and no database test.
- No network, no `gh`. The walls were held; no walled path was printed.

**Effort**
- My definition pins extra-high; the founder asked for high. I ran as defined.

## What I read

- `S/4685/PLAN-V2.md` (758 lines) whole, and `S/4685/PLAN-V2-AMENDMENT-1.md` (27 lines) whole.
- `C/exchange/PRESUMED_RULINGS.md`: PR-130 (:1445–1451), PR-132 (:1461–1467), PR-134 (:1477–1483).
- At 1be34465:
  - `packages/spine/worker.py`: `beat`, `organ`, `_expire`, `_dispatch`, `_terminal`'s selection and moves, and `_log_beat`;
  - `notify/lifecycle.py::expire_due_notices`;
  - `console/holds.py` (`CardHolds`);
  - `web/src/console/Holds.tsx`, `Holds.test.tsx` and `LateDisposition.tsx`;
  - `api/app.py`'s console mount;
  - `notify/cascade.py::plan_channels`;
  - `escalation.py` (the scope comment at :86 and the sweep's arms);
  - `statespec/model.py` (the close_unverified action :310–313 and REFINEMENT :817);
  - `exchange/MERGED_DRAFTS_PROPOSAL.md` (:250–251 and :268–269);
  - `ARCHITECTURE.md` (:355, :676, :1487);
  - `tools/stranger.py::check_source` and `tools/stranger_sources.json`;
  - the anchor tests `test_migrations`, `test_tenant_coherence`, `test_access_matrix` and `test_human_act_actor`;
  - `test_verification.py`'s outline;
  - `test_suite_integrity`'s test list;
  - `test_console_lexicon`'s `REGISTRIES`;
  - `0001`'s tenants table.

## A. Is B1 cured? Yes, with one ordering condition

**The host organ is ungated.**
- `worker.py:1725` `organ("lifecycle", lambda: _expire(conn, tenant_id=tenant_id))` carries no seam argument. The helper's gate applies only `if seam_name and seam is None` (:1685).
- `dispatch` is gated on `sms_adapter` (:1730–1733; `sms_adapter` is set at :1675).
- The production entry prints "worker: wires unconfigured — sms (no provider)" (:2405).

**The walk: a synthetic campus, a ride-back leaf, no adapter, under the plan as amended.**
1. **The card reaches `('active','work_done')` with `askable` true, and no ask exists.** Attestation is refused with "ask the reporter first" (plan §1.4e). The lever is the approve route, which is not a machine hold.
2. **The operator approves.** The ask is `approved` and `class_selected` is sealed. Attestation is refused because the ask is open.
3. **Each beat:**
   - `lifecycle` runs the housekeeping. NOT_SENT has not yet elapsed. WITHDRAW re-asks `askable(at="send")`, and any clause failure withdraws the ask.
   - `dispatch` returns `{"unconfigured": …}` without calling `_dispatch` (:1685–1687), so no send is attempted.
4. **After the provisional 900 s, the next beat's NOT_SENT moves the ask to `withdrawn('not_sent')`.** It reports `lifecycle["ride_back"]`, which is non-zero.
5. **Attestation with a lawful weakening now falls through to today's recorded weakening** (plan §1.4e: `withdrawn('not_sent')`). The card reaches `verified_resolved`, and the terminal organ ends it wherever a signer exists.

**Is "never raises out of `_expire`" achievable?** Yes, if the whole housekeeping is inside one outer catch: its candidate SELECTs, its read of `verification_params` and its `assert_session_tenant`, not only the per-ask moves. But the plan does not say where in `_expire` the housekeeping runs.
- `_expire` today is `ended = expire_due_notices(…)` followed by `return {"expired": len(ended)}` (worker.py:685–713).
- `expire_due_notices` has no per-notice isolation: its loop at `lifecycle.py:492` is not wrapped.
- If the maker places the housekeeping after that call, one notice whose ending raises every beat stops NOT_SENT on that campus. That is B1's quiet veto again, only louder: it shows in `errors["lifecycle"]` every beat.
- Housekeeping first, each call in its own catch, closes it (A1).

**Two residuals.**
- The housekeeping runs only while a worker beats. That is pre-existing, as with every clocked end.
- An operator who never approves keeps attestation refused. That is a human lever left unused, not a machine hold.

## B. The amendment's first point: a NO is held and never closed by the machine

**(i) Is sealing `verification.unobtainable` over a NO a false statement? Yes.**
- The action's own description is "active → closed_unverified (work_done, verification unobtainable in window — honest terminal" (`model.py:311–313`), and its REFINEMENT word is `verification.unobtainable` (:817).
- The ratified trigger is silence: "nonresponse inside the ratified **72h** window ⇒ `closed_unverified`" (`MERGED_DRAFTS_PROPOSAL.md:250–251`).
- A NO is an obtained, negative verification. The same ratified text says what a negative does: "one credible 'not fixed here' splits scope or reopens, never averages away" (:268–269).
- Closing would seal a false word into an append-only chain and average the negative away. The amendment is right.

**(ii) Is the NO-held card visible, and can anything end it by accident?**

Visibility:
- It is visible per card on a named, gated operator read: `GET /api/console/cards/{card_id}/holds` (`console_api.py:1387–1391`, `Depends(require_operator)`), whose new `ride_back` list carries `{state:"answered", answer:"no"}` in raw codes.
- On the web, Holds.tsx folds the list into `clear` and stays silent, never calm (the door 4613 A1 precedent, `Holds.tsx:620–631`).
- It is not discoverable. The queue shows a generic `active/work_done` row, and no list read names NO-held cards.
- `LateDisposition.tsx` (:20, :51, :96) is a second consumer of `CardHolds` that the plan does not list. It renders counts of three lists and would not mention the hold. It claims no calm, so this is only a gap (A12).

Every producer of a terminal or of `resolve_verified` at the tip, and what each does to a NO card:
- `git grep -A2 'commit_action('` over production finds these action names: `resolve_verified`, `resolve_pending_proof`, `early_not_campus`, `reopen_for_correction` and `audience_added`, plus the resolve-track moves and the routing actions.
- `_terminal`'s `moves` list (`seal_proof`, `reterminalize`, `reopen_verdict_error`) is invisible to that grep and was read separately.

| producer | what it does to a NO card |
|---|---|
| `attest_verification` (the console route) | Refused on newest `answered/no` (plan §1.4e; the amendment's C2 asserts the 409). |
| `ride_back.answer` YES (new) | Needs a live `sent|outcome_ambiguous` ask. The NO ask is `answered`, its `answer` is frozen by the trigger, and approving a new ask on this card is refused (§1.4a step 4). Unreachable. |
| `_terminal`'s `resolve_pending_proof` / `seal_proof` | Selects `resolve = 'verified_resolved'` only. Never selects this card. |
| `_terminal`'s `reterminalize` / `reopen_verdict_error` | `reopened_for_correction` only. Never selects this card. |
| `early_not_campus` (`triage/ratify.py:357`, `_lawful_bases`) | Triage bases only. Never an active card. |
| `reopen_for_correction` (`notify/correction.py:150`) | From terminals only. |
| `close_unverified` | U-CU, lapsed asks only under the amendment. |
| `late_not_campus`, `merge` | No producer. |
| the stale sweep | Clocks pre-track bases, owner_assigned and assignments, so it never opens a task on a work_done card. |

Nothing can close, attest or otherwise end the NO card by accident.

**(iii) Is the narrowed rule a quiet veto in canon's terms? Yes.** `ARCHITECTURE.md:1487`: "a card waiting on a human … carries the same floor-4 escalation clock as any waiting track state — delay is never a quiet veto anywhere" (also :355 and :676). The NO card waits on a human (the founder) with no clock and no escalation.

It is the smaller wrong, for three reasons:
- the hold states nothing false;
- it is reversible when he rules;
- it is confined to fiction by `askable()`'s synthetic clause. A NO can exist only on a synthetic campus.

A third interim is lawful for the hand without a word or a canon edit, but it changes discoverability, not the lack of an exit:
- a non-zero-only count of NO-held cards in the beat's report;
- a gated list read of held asks, with ids and raw states only.

No lawful exit exists without him:
- reopen needs a §5.9 edge;
- splitting scope needs a closing word (see I);
- an escalation widens a ratified clock's scope, which `escalation.py:86` records as needing his word, and needs a word of its own.

I find the amendment right. No finding against it (A3, A4).

## C. No new organ

**The exact-dict assertions the plan lists hold under non-zero-only keys.**
- `test_terminal_organ.py:1027` `{"expired": 1}` holds: no ask exists in that test, so no `ride_back` key.
- The exact `terminal` dicts (`test_terminal_organ`, `test_worker_seams:507/512`, `test_living_loop:2684`) hold: `closed` appears only when non-zero.
- One exact dict the plan did not list is also unaffected: `test_governed_handoff.py:3689` asserts `out.get('dispatch') == {'unconfigured': …}`. An unconfigured organ never calls `_dispatch`.
- The many `out["errors"] == {}` assertions (journeys 1–5, the living loop) are untouched, because ride-back failures report inside the host's key.

**Isolation.**
- One direction holds by design: the requirement "never raises out of `_expire`/`_dispatch`" plus an outer catch means a ride-back failure cannot erase the host's report.
- The other direction does not: a host failure can starve the ride-back.
  - `_dispatch`'s `_arm_approved` and `release_deferred` are unisolated (worker.py:833–872). A send starved this way is bounded by NOT_SENT.
  - The housekeeping has no such bound (A1).

**The stop law.**
- It is unchanged in shape; `test_living_loop.py:1286–1287`'s list does not move.
- A stop before `lifecycle` skips the housekeeping and the sends. A stop between `lifecycle` and `dispatch` runs the housekeeping and skips the sends.
- No stop can fall between notice sends and ride-back sends, since they finish in one organ.
- A killed process mid-wire is recovered by RECOVER after 300 s.

## D. The enclosure

The synthetic check sits at every entry:

| entry | where the check is |
|---|---|
| approve | `not_fictional` before any read (§1.4a.1) |
| send | T1's `askable(at="send")` under the card lock (§1.4c) |
| housekeeping | WITHDRAW moves a non-synthetic campus's open ask to `withdrawn('not_fictional')`; the other passes only move rows toward an end |
| page GET | the miss-branch filters on synthetic |
| POST | the unlocked SELECT and `askable(at="answer")` both carry it |

- Behind all of these, no SMS provider exists (`notify/sms.py:1–8`).
- **One residual the plan does not name:** `spine.tenants.synthetic` is mutable (`0001:37`, and no trigger on `spine.tenants`), so a flip between T1's commit and the wire is the same window as the freeze residual. Name it (A9).

## E. The token and the uniform refusal

- **Refusals are indistinguishable.**
  - Unknown, dead (spent, expired, withdrawn) and non-synthetic tokens take the same filtered SELECT and end in the same `HTTPException(404, "no such notice page")` for GET and POST.
  - There is no body, status, header or lock difference: the POST's unlocked SELECT filters before any lock.
  - Only a live token renders, which is the capability working.
- **Two small edges:**
  - a non-UUID "forged" token is a 422 today and after, so W-TOK must forge UUID-shaped tokens;
  - validate the word before any read, so a live token with a bad word takes no card lock (A10).
- **The POST cannot be replayed, raced, or aimed at another ask.**
  - A replayed YES or NO meets the live-state filter and gets 404. A replayed `unsure` is idempotent (`WHERE unsure_at IS NULL`).
  - Racing answers serialize on the card lock and re-read state.
  - A YES racing LAPSE, WITHDRAW or an attestation also serializes on the card lock.
  - A token names exactly one row (`UNIQUE page_token`), tenant-filtered, so it cannot end an ask it does not own.

## F. `askable()`

**Clause 5 (count 1, and the one person is the reporter by live SMS endpoint) is D-058's promotion rule read literally.** Anyone else, or two or more people, means promote, so the reporter is not asked.

**Clause 3's `protect_complete` is not the promotion rule.** It excludes zero-audience cards, which rest at `impact_estimated` (`notify/draft.py:163–166`), where the rule itself would not promote. For those cards attestation falls through where the reporter could be asked. G-LS-1's words ("refused where the reporter can be asked") are therefore met only for protect-complete cards. The plan discloses this in §1.3; the founder and the ledger row should hear it (A6).

**Nothing leaks the reporter's number by design.**
- `askable` returns `(bool, term)`, and `why` is a fixed code.
- `_consent_why` and `_signed_audience` stay internal.
- W-PRIV scans staging, events, the artifact, the page and `json.dumps(beat output)`.
- The one gap is the housekeeping's error entries. Their content is unspecified: a `str(exc)` of a `KeyError` keyed by `(reporter_ref,'sms')` would print the number (A11).

## G. The witnesses

**The first-red status code depends on the console build.**
- At this tip the console's catch-all is mounted only when `web/dist` exists (`app.py:1594–1595`).
- With the build present, a POST to the absent approve route partially matches the GET catch-all and answers 405 (`test_health_seam.py:586–604`). Without it, the answer is 404.
- Every witness asserts 200 or 409, so it goes red either way. The docstrings must not claim 405 (A7).

**First reds by witness.**
- E1 (200 before the build, because the lawful weakening is accepted today), W-NW and W-AT: plausible.
- W-RECOVER and W-LAPSE: no first red named. Their fixture INSERT into `spine.ride_back_asks` would ERROR before the build unless a failing assertion comes first (A7).
- C3: green at birth, like C2, and not declared so (A7).

**Sabotages.**
- They pass through the schema.
- W-UNSURE's σ passes the CHECK only if it routes `unsure` into the whole YES branch. `answer='yes'` with `state` still `sent` violates `(state='answered') = (answer IS NOT NULL)` (A7).
- W-RACE's σ (drop the partial index) is right: v2 has no Python open-ask check, so the index is the one fence.

**C2 as inverted** is green at birth, with its σ ("`closable` also names `answered/no`") reddening at the tuple. This is the campaign's precedent (maker 4686's "ok BY CONSTRUCTION" witnesses, PR-133).

**W-STOP contradicts the design.**
- The housekeeping's WITHDRAW runs in `lifecycle`, before `dispatch`, with `askable(at="send")`, which includes consent.
- So a STOP after approval yields `withdrawn('not_askable:consent')`, never the `suppressed('opted_out')` that W-STOP asserts.
- The same pass withdraws a SENT ask when its reporter texts STOP, killing the link. That contradicts §1.3's own "STOP governs texts, not the reporter's own click" (A2).

**Imports.** The borrowed fixtures must be imported as modules, as journey 5 does ("Modules, not classes: a TestCase imported here would be run here too"). Otherwise `LivingLoop` runs again inside `test_verification` (A7).

## H. The instruments

**`test_migrations`**
- ENABLE ALWAYS 104 → 106 and RLS 63 → 64.
- The regex counts statements (:1716–1724), so +2 and +1 hold if both triggers are ALTERed ENABLE ALWAYS.

**`test_tenant_coherence`**
- Governed FKs 50 → 53: FKs into tables carrying `tenant_id`, excluding `spine.tenants` (:260–285). Cards, reports and approvals give +3.
- RI triggers 440 → 456 (:380–381): every FK whose referencing and referenced tables carry `tenant_id` counts ×4. That includes `tenant_id→tenants`, as 0127's "seven tenant_id→tenants ×4" shows. Four FKs give +16.

**`test_access_matrix`**
- 84 → 85 (:251–252).
- `spine_app`'s reach rides 0116's rule and is checked separately (:441–446). The table needs nothing extra if created normally.

**`test_human_act_actor`**
- The census gains `ride_back.py` with its "human" count and `class_selected`/`confirmed`, both already refusing without a human.
- No new literal, so `_HUMAN_ACT_PAYLOADS` is untouched.

**The fourteen bound files**
- The JSON lists 14 (parsed from `tools/stranger_sources.json`). Neither unit's path list names any of them, and `test_verification.py` is not one.
- The plan's done-condition "byte-identical (sha256 against `tools/stranger_sources.json`)" cannot hold at this tip. `test_living_loop.py` already differs from its bound digest (PR-132), so the check must be "unchanged versus the base tip" (A8).

**The amendment's second point (`test_verification.py`)**
- Not bound.
- Appending classes leaves the module set, and so the name-dealt partition, unchanged.
- Its cost:
  - two more classes, each building its own database (`test_suite_integrity::test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE`), about +15 s each (INV-4507:169);
  - about 20 tests and two CLI runs, projected +60–90 s on shard 3's measured 673.8 s (PR-132);
  - the module's header prose (:1–76) goes stale;
  - its runtime triples when run alone.

**Unaffected, and why**
- `test_console_lexicon`: its `REGISTRIES` (:77–89) are fixed and do not include the new table.
- `test_schema_immutability`: D-9 FIRST, the ask's own trigger function.

## I. What the founder is told

**FF-A**
- "Cost: none now" is true in code.
- But the pre-wire list presents "the routine quiet-hours window honoured" as his condition. It is ratified law (Q-32; `cascade.py::plan_channels` holds the routine class in quiet hours, :129–175) that this send omits in the fiction.
- Tell him it is a known deviation to be built, not a choice. It interacts with NOT_SENT's 900 s bound.
- Add FF-C to the pre-wire list: lifting the synthetic clause would make NO holds bind real people (A5).

**FF-B**
- Every cost and foreclosure is true.

**FF-C, as amended**
- True, and it should add that the hold is confined to synthetic campuses.
- Row (c)'s cost is understated. "The first … closes unverified" would seal `verification.unobtainable` over a NO, the very false word the amendment refuses. (c) needs its own closing word or terminal (A4).

**FF-D**
- True.

## J. What v2 and the amendment did that my v1 report did not foresee

1. The bound-file contract (PR-132), and its done-condition wording (A8).
2. The coupling of housekeeping to its host (A1).
3. WITHDRAW consuming consent (A2).
4. The narrowed reach of the refusal through the protect term (A6).
5. `LateDisposition.tsx` as a second holds consumer (A12).
6. C3 is green at birth too (A7).
7. Quiet hours, which I missed in v1 as well (A5).
8. The status code of the approve route's first red depends on the environment (A7).
9. Stale rationale inside the plan: §1.1, §1.4a step 4 and §1.4e still say NO cards "close unverified". The amendment governs, but the maker's brief should strike those sentences (A13).

## BLOCKING

**None.**

## Advisory

- **A1. Run the housekeeping first in `_expire`, each call in its own catch, and witness it.**
  - `expire_due_notices` is unisolated (`notify/lifecycle.py:492`).
  - Placed after it, one notice whose ending raises every beat stops NOT_SENT, and B1's quiet veto returns on that campus.
  - Add a W-NW variant: a poisoned expiry does not stop the withdrawal.
- **A2. Decide WITHDRAW's consent reading.**
  - For `approved` asks, leave consent to T1 so `suppressed('opted_out')` is reachable (W-STOP), or change W-STOP's expectation.
  - For `sent|outcome_ambiguous` asks, ask at `"answer"` (no consent), so a STOP does not kill the reporter's own link, as §1.3 says it should not.
- **A3. The NO hold: make it discoverable, and say its scope.**
  - Add a non-zero-only count in the beat's report and/or a gated list of held asks. Neither mints a word or edits canon.
  - Tell him the hold is a quiet veto in canon's letter (`ARCHITECTURE.md:1487`) and exists only on synthetic campuses.
- **A4. FF-C row (c)'s cost omits that its closure of the first card needs a word other than `verification.unobtainable`, or a merge terminal.** That follows from the amendment's own reasoning.
- **A5. Quiet hours are ratified, not a pre-wire choice.**
  - State the fiction's deviation plainly (ruling Q-32; `cascade.py:129–175`), build it before G-LS-1 is called met, and account for it in NOT_SENT.
  - Add "FF-C ruled" to FF-A's pre-wire conditions.
- **A6. Clause 3 (`protect_complete`) narrows G-LS-1: zero-audience cards fall through where the reporter could be asked.** Tell him, and keep the ledger row's claim to protect-complete cards.
- **A7. Witness precision.**
  - Name first reds for W-RECOVER and W-LAPSE, for example a failing `to_regclass('spine.ride_back_asks')` or an attestation-409 assertion before the fixture INSERT.
  - Declare C3 green at birth, with its σ.
  - W-UNSURE's σ must route `unsure` into the whole YES branch.
  - The approve-route red is 404 or 405, depending on `web/dist` (`app.py:1594–1595`).
  - Import borrowed fixtures as modules, never classes.
- **A8. Rephrase the done-condition as "the fourteen bound files unchanged versus the base tip".** `test_living_loop.py` already mismatches the contract until FF-9.
- **A9. Name the T1→wire window for a `synthetic` flip, beside the freeze residual.**
- **A10. W-TOK: forge UUID-shaped tokens (non-UUIDs are 422 today and after), and validate the word before any read.**
- **A11. The housekeeping's and the send's error entries must be exception types plus fixed codes, never `str(exc)`.**
- **A12. Name `LateDisposition.tsx` as a `CardHolds` consumer.** It does not render the new list; say so.
- **A13. Strike the plan's stale "NO cards close unverified" rationale** (§1.1, §1.4a step 4, §1.4e) in the maker's brief, so the code's refusal sentences do not repeat it.

## Could not verify

- Any runtime. Shard 3's projected wall is the plan's derivation, which I did not re-derive or run. I did not read the sealed runner's cap constant; the 1,800 s figure is PR-117's.
- D-13 (a reporter-alone audience from an `entrance`).
- Protect completing with no `UPDATE`.
- That appending leaves the partition unchanged is logical (the module set is unchanged). I did not run `statespec_shards.partition`.
- I did not open the founder's lane (FF-F).

## Closure

- **B1 is cured.** The housekeeping runs in the ungated `lifecycle` organ, and an unsent ask ends in `withdrawn('not_sent')`, after which attestation falls through. One ordering sentence (A1) must go into the maker's brief.
- **The amendment is right.** Sealing `verification.unobtainable` over a NO is false. The visible, fiction-only hold is the smaller wrong, nothing can end it by accident, and its quiet-veto cost is the founder's FF-C.
- **The rest holds on the bytes:** no organ is added, the enclosure is structural at every entry, the refusal is uniform, and the anchor arithmetic holds under each test's own rule. None of my advisories is a behaviour or security defect in the normal configuration.

SAFE
