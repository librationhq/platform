*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refuses a report file, and the door did not route around that. The harness indents every line of a hand-back by two spaces; that indentation is removed here and nothing else is changed.*

# DOOR 4689: the ride-back plan (investigator 4685), read against the bytes

## Basis

- **What I judged.** The plan at `…/scratchpad/4685/PLAN.md`, 753 lines, read whole. I wrote none of it and will build none of it.
- **W2 moved while I was reading. I am saying so up front.**
  - At my first measurement `git -C W2 rev-parse HEAD` returned `9887e5b5f7db25fbf9efd8c1d5be397813971d72`, and `git status --short` printed nothing.
  - By the end it returned `276fde735d2e0a0aef960a2f956c703a3ca380c2`. `git reflog` shows `276fde73 HEAD@{2026-09-30 01:38:25 +0530}: merge 276fde73…: Fast-forward`.
  - `git diff --stat 9887e5b5 276fde73` names 6 files: `ARCHITECTURE_MAP.md`, `design/console/DESIGN.md`, `test_governed_handoff_races.py`, `test_living_loop.py`, `triage/handoff.py`, `worker.py`.
  - Every other file I cite is byte-identical at both tips. Where I cite `worker.py` or `test_living_loop.py` I give the line at both tips, or I read it with `git show <sha>:`.
- **Cut C** was read as immutable commits only (`git -C W2 show 276fde73:<path>`, and `git diff`).
- **The records checkout had also moved.** `git rev-parse HEAD` → `53fe98440dde383a2297be2f760cfd518091df48` (the plan read it at `7edaf192`). I read:
  - `exchange/PRESUMED_RULINGS.md`: PR-81 (:1016–1024), PR-116 (:1332–1339), PR-117, PR-118 and PR-126 (:1413–1419);
  - the Cut C handoff whole (92 lines);
  - the docket tail;
  - contract 4650 (:1–25).
- **What I chose to verify, and why.** I picked every claim whose falseness would change the design:
  - the state model's edges and who produces them;
  - the closed-literal table and the rules for minting a word;
  - who reads and writes approvals, notices and deliveries (this decides D-1 and D-2);
  - the attestation store and its route;
  - the notice page and its tests;
  - the consent function;
  - every reader of an actor reference;
  - the freeze read;
  - the worker's seam gate and its production entry;
  - the seated sentences, byte-checked;
  - the canon and rulings on who authorizes a send and who edits canon;
  - PR-116 and PR-81;
  - the instruments the unit will hit.
- **Walls.**
  - I opened no walled path.
  - Every `git grep` carried `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`.
  - One grep printed `exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md:384`. That line reports that a founder-lane file contains the string `verification.negative`. I did not open that file, and nothing below depends on it beyond noting that it exists.
  - No network, no `gh`, no container, no database test, no `cd` in a chain, no `&`.
  - I created an empty directory `…/scratchpad/4689/` and wrote nothing in it.
- **Effort.** My definition pins extra-high effort; the founder asked for high. I ran as defined.

## The claims the design stands on

1. **"`work_done` has exactly two exits (`resolve_verified`, `close_unverified`); there is no backward edge."** WRONG as written, right in practice.
   - There is no backward edge: CONFIRMED (`statespec/model.py:454–456`; `REOPENABLE` at :55–58 excludes `active`).
   - But two more actions leave an active `work_done` card:
     - `late_not_campus` (`model.py:281–285`, guard `s.base is Base.ACTIVE and terminals_unblocked(s)`);
     - `merge` (`:288`ff; any pre-resolved base including `ACTIVE`).
   - The stale-clock and overlay actions also fire on active cards.
   - None of `close_unverified`, `late_not_campus` or `merge` has a production producer. `git grep '"late_not_campus"\|"merge"\|"close_unverified"…' -- packages/spine ':!tests' ':!statespec'` finds only `early_not_campus` (`triage/ratify.py:435`) and `reopen_for_correction` (`notify/correction.py:150`).
   - So the plan's conclusion holds in the product: after a NO, nothing moves the card.
2. **`verification.negative` exists nowhere.** CONFIRMED.
   - `0002_sealed_store.sql:84–88` seats five `verification.*` words; `model.py:738–740` mirrors them.
   - **Omission:** the ratified D-058 map names a different spelling. `exchange/MERGED_DRAFTS_PROPOSAL.md:278–280`: "The founder lane's `verification.*` event sub-namespace (plan_selected · ride_back/sample approved/sent · response_received · negative_received · …) descends into §5.7's namespace at build". The plan never mentions `negative_received`.
3. **0091's caution.** CONFIRMED. `0091_the_restore_reach_slate_becomes_rows.sql`: "Minting vocabulary is a founder act — the 0076/0079/0084 precedent, each one a ruling".
4. **D-1's basis: a notice needs an audience slot, and a delivery needs a notice.** CONFIRMED.
   - `0003_cards_and_tuple.sql:124–125`: `FOREIGN KEY (tenant_id, card_id, audience_idx) REFERENCES spine.audiences`.
   - `0006:105–120`: `notice_id uuid NOT NULL` with an FK to notices.
   - `dispatch.py:650–693`: `_notice_of` raises `EpochStale` for "not a notice dispatch".
5. **Approvals: its columns, INSERT-only, no INSERT trigger, and every reader keyed by approval id or through a notice.** CONFIRMED.
   - `0006:18–30` gives the columns; `snapshot_digest` is nullable. `approvals_insert_only` is at `0006:190–193`.
   - `git grep 'ON spine.approvals\|ALTER TABLE spine.approvals' -- db/migrations` finds only RLS, the unique constraint, the insert-only trigger and 0107's two visibility CHECKs.
   - Every production reader joins through `n.approval_id` or selects `WHERE approval_id = %s` (`dispatch.py:378`, `token.py:254`). A notice-less ride-back approval pollutes none of them.
6. **`attest_verification`.** CONFIRMED: its structure, `FLOOR_CLASS`, the weakening refusal (`verification.py:369–387`), the leaf read and the "CANNOT BE ENFORCED YET" paragraph (:29–48). The console route is its only production caller and maps `ValueError` to 409 (`console_api.py:3306–3375`).
7. **`notice_page` and its flat 404.** CONFIRMED: `app.py:1060–1075`, `HTTPException(404, "no such notice page")`.
   - For delivery tokens the GET does write today (`_record_fetch`). The plan's "writes nothing" applies to its new branch only.
8. **D-4's basis.** CONFIRMED. `packages/spine/pyproject.toml` depends on psycopg, fastapi, uvicorn and procrastinate. There is no `python-multipart`.
9. **`_consent_why`.** CONFIRMED in substance (`send.py:254–412`), loose in shape.
   - It returns `{(member_ref, channel): (endpoint, why)}`, not a bare why.
   - The plan's call passes `member_ref = reporter_ref`, a phone number. That matches no `member_contacts.member_ref`, so the member-belief leg is empty.
   - A texted STOP is still caught by the Q-37 endpoint suppression (`send.py:360–372`), which `sms_inbound`'s STOP writes (`app.py:977–982`).
10. **`sms_inbound`.** CONFIRMED: `reporter_ref=body.from_number`; a texted YES is a START synonym (`app.py:754–756`); anything else becomes a new report.
11. **The fold's human-act checks.** CONFIRMED (`store/fold.py:406–445`). A human actor needs a visible ref and exactly `{type, ref}`. `report.received` seals the reporter's contact as its actor (`intake/intake.py:141`).
12. **`{place}`.** CONFIRMED.
    - `templates._place` takes exactly one NAMEABLE entity (`templates.py:289–323`).
    - `route/resolve.py:166` sets `reached = list(known)`: the known entities only, not the path.
    - `token.commit_fields` exists (`token.py:459`).
13. **The freeze read.** CONFIRMED: `freeze.py:136–144` (a missing platform row reads as frozen; a missing campus row as unfrozen).
14. **The seated words, byte for byte.** CONFIRMED.
    - A python read of `SEATED_SENTENCES_2026-09-24.md` lines 17 and 34 finds ASCII `can't` on both.
    - Line 34's separator is U+00B7; line 17 contains U+2014; lines 12, 15 and 35 are pure ASCII.
    - The twelve `reporter_ride_back` rows in `0005_releases.sql:195–206` and the twelve question rows in SEATED:21–32 are the same set (read both).
15. **The 72 h window is ratified.** CONFIRMED: `0005` window row `nonresponse_hours 72`; `FORKS.md:405–407`.
16. **The zero-audience rest, and entrances.** CONFIRMED.
    - A zero audience rests at `impact_estimated` (`notify/draft.py:163–166`).
    - `no_impact_determination` has no production producer (grep finds only `model.py:490`, `:833`).
    - `target_kind` admits `asset|route|space|service` (`0006:178–179`).
17. **No SMS wire exists; the production worker has none.** CONFIRMED.
    - `notify/sms.py:1–8`: "NOTHING in this repo can reach a phone".
    - The worker's entry prints "worker: wires unconfigured — sms (no provider)" and passes no adapter to `run_forever` (`worker.py:2369` at 9887e5b5; `:2405` at 276fde73).
    - A gated organ with no seam returns `{"unconfigured": …}` and runs nothing (`worker.py:1658` at 9887e5b5; `:1685` at 276fde73).
18. **PR-126 (6) says "the ride-back touches neither".** The plan is right that this is false. The organ must sit in `worker.beat`, and Cut C changes both `worker.py` and the living loop's list (diff stat above; `git show 276fde73:…/test_living_loop.py` line 1286 now begins `["emergency_handoff", …`).
19. **G-LS-1's own words.** CONFIRMED (`CAPABILITY_LEDGER.md:153`): "…with the seated sentences (ruling 90). Attestation is refused where the reporter can be asked".
20. **The E\* loop-ends test.** CONFIRMED: it attests `utility.electric_power`, an `affected_sample` leaf, with an override (`test_living_loop.py:2554–2560`). The refusal does not touch it.
21. **PR-116 as the D-11 precedent.** WRONG as the plan uses it.
    - PR-116 mirrored into canon three literals that PR-81 had already minted into the store, forced by the set-equality test.
    - Its own undo line says "nothing here admits a literal to a ratified vocabulary beyond what PR-81 already adopted".
    - Its canon edit was integrated "under the founder's live word".
    - The mint's actual precedent is PR-81: "root's disclosed engineering interpretation, not a claim that the founder personally minted the words. 0091's vocabulary reservation … remain on record".
22. **The founder admits the living-loop register entry.** CONFIRMED: Cut C handoff, "For the founder", FF-3.
23. **The published verifier is literal-agnostic.** CONFIRMED: `verify_libration_export.py:439–451` reads literals and actors as strings.
24. **The console route guard's scope.** CONFIRMED: `test_console_route_guard` classifies console routes only; `/n/…` is outside it.
25. **The `test_notice_templates` OnlyReader scan.** CONFIRMED that it scans only for `spine.notice_templates`, `t.body` and `SELECT body` (:1780–1795). But `templates.py:94–97` claims "every production path to member-facing bytes goes through `render_body`", and D-5's constants make that false.

## The design, attacked

**Authority (FF-A).** Building the approve route under a named operator's approval of each ask is ordinary engineering inside the fictional enclosure. It is the hand's.
- **The decisive sentence** is canon's. `ARCHITECTURE.md:263`: "Clarify sends are their own send class with their own lock: reporter-only audience, template-bound, **operator-approved in v1** (pre-approved-template automation is a later ladder rung)". Read it with `:367–372`: "Ride-back and sample asks are a governed send class … every send in the system, without exception, is an approved, sealed, testable one."
  - Canon already requires the ride-back to be approved.
  - It already fixes "operator-approved in v1" for the sibling reporter-only, template-bound class.
  - Option (A) is that v1 shape. Options (B), (C) and (D) are the "later ladder rung" and are his.
- **Ruling 100** (RULINGS_2026-09-25) puts "engineering inside those promises" on the hand's side. (A) changes no promise; it restricts.
- **Ruling 69's selected option** (RULINGS_2026-09-24:318): "builds proceed on drafts … never reachable by a real person".
- **The enclosure is real today.** Claim 17 above; ruling 71: "no real wire is connected without his word".
- **Contract 4650:11 reserves "who may authorize a real class".** That is crossed only when a real SMS provider is connected, which is already his act.
- **Conditions:** see A11.

**Vocabulary and canon (D-11).**
- He has named the seal twice:
  - F-009's ruling: "a Yes or No seals confirmed or negative" (`FORKS.md:453–458`);
  - ruling 90 seated §1 "as drafted", including "NO means it did not (seals `negative`)" (SEATED:17).
- So minting a literal for that seal implements his ruling. It is not a new word he never named. As a disclosed reading under ruling 100 it is the hand's, on PR-81's precedent, not PR-116's.
- The spelling is not settled by his words alone: D-058's ratified `negative_received` (claim 2) competes, and the plan must disclose the choice.
- The canon cell is forced once the literal exists. `test_assignment_words.py::test_canons_authoritative_table_carries_every_sealed_literal` is a two-way set-equality between the store and `ARCHITECTURE.md` §5.7.
- But two record sentences say canon is his:
  - `RULINGS_2026-09-24.md:504`: "`ARCHITECTURE.md` is edited by no one but him";
  - `:635–636`: "edited by him alone (77)".
  The plan cites only the second.
- PR-116, the precedent, integrated its cell "under the founder's live word". The mint is the hand's; the cell is the hand's to draft and lawful to integrate only on PR-116's own condition, or by his hand (D-11 second). See A10.

**The state model.**
- Confirmed apart from claim 1's wording.
- A card held at `work_done` after a NO is honest in the record: the seal exists and the page told the truth.
- It is not visible as a hold:
  - `console/queue.py:91` serves it as a generic `resolve='work_done'` row, the same as any card awaiting its ask.
  - `console/holds.py`, the "why will this card not close" read, names only the four `terminals_unblocked` clauses and says nothing about verification.
  - No clock covers it. `escalation.py:114–115` clocks pre-track bases, and its only resolve arm is `owner_assigned` (:285–286).
  - No lever exists: attestation is refused and no terminal has a producer.
- Canon calls that a quiet veto: `ARCHITECTURE.md:1487` "delay is never a quiet veto anywhere". It is a new silent hold in the operational sense. The plan's "A NO card holds visibly" is wrong. See A8.

**The window's end (until U-CU).** For a lapsed card:
- the queue shows `active / work_done`;
- the gated ledger shows `verification.class_selected` and `verification.ride_back_sent` raw, and no `confirmed`;
- `holds.py` says nothing;
- the attestation route answers 409 with the new sentence;
- the reporter's link answers `404 {"detail":"no such notice page"}`, a JSON error, to a person who really was sent the link;
- the beat reports `lapsed` once, as a count.

Nothing can close it: no producer of `close_unverified`, `late_not_campus` or `merge` exists, attestation is refused, and a YES is impossible after the window. See A9.

**Privacy.** No token, no number and no report words reach a seal, the page or the organ's return, by the design as written.
- The payloads in §1.6 carry ids, the leaf, the class, the channel, the wire and times.
- The ask row has no endpoint column, so a failing-row DETAIL cannot carry the number.
- The approval artifact holds the recipient by `report_id`.
- The D-6 actor `reporter-of:<report_id>` passes every consumer I read and reveals nothing new:
  - the fold (claim 11);
  - `0002:115–116`'s `actor_type` CHECK;
  - `proof/verify.py` and the published verifier (strings);
  - `console/ledger.py:180`/`:250`, typed `str`;
  - `web/src/console/Ledger.tsx:190–198`, which renders "act of reporter-of:<uuid>";
  - 0127's actor checks, which bind only the `emergency_handoff.*` literals (`0127:313`, `:353`);
  - the human-act census, if its payload table gains an entry (A13).
  The `report_id` is already served by the open queue (`api/session.py:78–88`). D-6's second option would copy the reporter's number into a second permanent chain event (`report.received` already carries it).
- Residual risks: A14 (`why` from `str(exc)`; §2's wording about who answered).

**The page.**
- An unknown token gets today's response byte for byte by construction: the fallback ends in the same `HTTPException(404, "no such notice page")`.
  - Nothing witnesses that. `test_notice_page.py:557–560` asserts only the status and the absence of "ops-lead".
- The fallback cannot act as an oracle through the body or the status:
  - unknown tokens and dead-ask tokens run the same extra SELECT and end in the same 404;
  - only a live ask renders, which is the capability working.
- The POST path takes a card `FOR UPDATE` for any existing-but-dead token before refusing. Over a 122-bit space that is a negligible oracle, but it lets anyone holding an old link make the server take a card lock on demand (A14).

**Size.** By my reading of §4 (plan lines 460–496), U-RP edits 14 named paths plus 5 incumbent test modules (`test_migrations`, `test_tenant_coherence`, `test_access_matrix`, `test_human_act_actor`, `test_living_loop`). Three parts exceed what G-LS-1's own words need:
- the LAPSE pass: only U-CU consumes `lapsed`, and an expired `sent` ask already refuses attestation the same way;
- D-9's seal: the row alone suffices;
- the whole `verification.negative` train (migration row, model, fold, `ARCHITECTURE.md`, `lexicon.ts`, `DESIGN.md` §11): a NO recorded on the row, on 0091's precedent that the plan itself uses for D-8, keeps "That is recorded against your report" true.

Splitting these out takes the canon edit off the critical path. The four-unit cut (witnesses, then product, then story, then the window's end) is otherwise the right shape (A19).

**The plan's own failures, checked against the design.**
- A death in T1, a death between T1 and T2, a DB refusal, a moving clock, a simultaneous human act, two racing answers and a racing approval: true of the design, provided the passes run (see B1).
- "Two workers … the loser's `rowcount 0` counts `lost_race`" is not true. The loser is stopped earlier, by T1's locked re-check "require `state = 'approved'`" after `FOR UPDATE`, so `lost_race` is unreachable and I7's σ is redundant (A3).

**Failures the plan did not list.**
- No SMS wire, which is every deployment today (B1).
- An operator who never approves: a quiet veto by inaction. It appears only in FF-A's trade-off.
- An ask `withdrawn` while the reporter is askable again falls through to attestation (A7).
- `askable()` is not re-evaluated whole at T1 or at the answer (A7).
- A provider's error text landing in `why` (A14).
- Lock-taking POSTs on dead tokens (A14).
- The kept-forever census (A13).

**What the machine can now do that it could not before**, and whether §2 names it:
- text a reporter's number: named;
- let an unauthenticated link-holder move a card to `verified_resolved`: F-009 (A)'s design, partly named;
- refuse a named operator's attestation: named;
- cancel a human-approved send on its own account (card moved, overlay, elevated, words changed): not named;
- hold a card with no exit (a NO, a lapse, and an unsent approval): not named;
- keep a new per-person record of a link interaction (`answered_at`, `unsure_at`): not named.

## The witnesses

- **E1.** The first red ("gets 200") holds only if the first attest carries a lawful weakening (`reason_code`, `evidence`, `override_reason`).
  - Without an override, today's store already answers 409 (`verification.py:369–387`). The assertion passes before the build.
  - Worse, under the σ (the refusal hunk deleted) every attest still returns the weakening's 409, and E1 stays green.
  - The payload must be specified, and the refusal's own sentence asserted (A2).
  - Zero audience means the card rests at `impact_estimated`, so E1 cannot reach `resolved`. Its CLI GREEN on a non-terminal export is not established.
- **I1.** The same payload precision applies. Rows that INSERT asks must run after the first failing assertion, or the build-free run ERRORs on the missing table (A4).
- **I2.** The first red is a construction 404 on the approve route. That is acceptable on PR-81's "actual new route 404" precedent, but it does not discriminate I2's claim. Its σ bites. Add a byte-equality check of the unknown-token response (A6).
- **I3.** No first red is named. Its σ (polarity inverted) bites.
- **I4.** Its σ ("unsure sets `state='answered'`") violates the plan's own CHECK `(state = 'answered') = (answer IS NOT NULL)`. The σ reddens through a schema error, not through the claim (A5).
- **I5 and I6.** Sound. Their σs bite.
- **I7.** Decorative as constructed.
  - The adapter blocks after T1 has committed, so worker 2's candidate query never sees the ask as `approved`, and no race is exercised.
  - Its σ (drop the CAS's `WHERE`) is redundant with the locked re-check, so it would stay green (A3).
- **I8.** Pre-build, its fixture INSERT hits a table that does not exist: an ERROR, which contradicts U-RW's "0 errors" done-condition. Its σ (`sending → approved`) is refused by the plan's own trigger (A4, A5).
- **I9.** Importing constants from a module that does not exist pre-build is an ERROR unless the import comes after a failing assertion. Its σ (one byte of a constant) bites.
- **I10 and I11.** Sound. Their σs bite.
- **E2.** Its premise (D-13) is unmeasured, as the plan says.
- **Waits.** I7's `Event` is bounded at 10 s and the CLI at 600 s: real and bounded.
- **Unwitnessed:**
  - a beat with no SMS wire (B1);
  - the LAPSE pass;
  - the WITHDRAW pass for `card_moved`;
  - a scan of staged payloads and actors for the reporter's ref or the token (a privacy boundary);
  - the second-approval race's `UniqueViolation` fence (A6).

## The instruments

- **`test_migrations` anchors.** 104 ENABLE ALWAYS and 63 RLS (`test_migrations.py:1715–1725`). Moved as the plan says: +2 and +1 by its DDL.
- **`test_assignment_words`.** The store/model mirror and the canon set-equality both move. This is what forces the `ARCHITECTURE.md` cell.
- **`test_console_lexicon` plus `DESIGN.md` §11.** Moved (PR-118's precedent). I did not re-derive the counts.
- **`test_human_act_actor`.** Moved, with one miss.
  - Tooth one runs `payload = _HUMAN_ACT_PAYLOADS[literal]` for every member of `HUMAN_ACT_LITERALS` (:709). Adding `verification.negative` without a payload entry fails with a KeyError.
  - The plan names only `HUMAN_ACTOR_SITES`.
  - `test_the_VERIFICATION_words_are_REFUSED_without_their_human_BY_NAME` (:810) names two words and should name the third.
- **`test_notice_templates` OnlyReader.** Not moved (claim 25). The prose claim at `templates.py:94–97` becomes false.
- **`test_living_loop` stopped-before list.** Moved. It is a checker change whose register entry is the founder's (Cut C handoff FF-3).
- **`test_console_route_guard`.** Not moved; the new route is gated.
- **`test_schema_immutability::test_the_PER_PERSON_RECORDS_ARE_NEVER_DELETED_OR_TRUNCATED` (not listed).** It pins the kept-forever set to exactly `{delivery_projections, member_contacts}`.
  - If the maker reuses `a_per_person_record_is_kept` for the ask row, the test goes red.
  - If the maker writes a new function, a third per-person record sits outside that census.
  - The plan must choose.
- **`test_journey_2` `NO_SCREEN` (not listed).** Not moved. But the approve route is an eleventh console act with no screen, so the AC-7 debt (J-all.inaccessible) grows. Say so.
- **The sealed `statespec_shards` 1800 s shard budget.** Neither the plan nor I measured it.
- **Not re-read:** `test_access_matrix`, `test_tenant_coherence`, `test_rls_probe`.

## The forks

- **FF-A.** Real for options (B), (C) and (D): each widens who may authorize. Option (A) is not truly a fork (see above). The options are complete if one condition is added: connecting a real SMS provider re-opens the question.
- **FF-B.** Real: who may be texted, and a self-asserted ref can direct a text to another member. The options are incomplete:
  - an email ride-back for web reporters whose ref is an email (ruling 71's second channel; it needs his seated email words);
  - limiting SMS to `endpoint_matched` numbers, given the "spoofable" From (`app.py:717`).
- **FF-C.** Real (his §5.9; D-058's "splits scope or reopens"). The options are incomplete:
  - "splits scope" (a NO opens a new card for the still-broken thing) is not offered;
  - a floor-4 visible escalation with the card held is not offered;
  - option (a) is described as visible, and it is not (A8).
- **FF-D.** Real, and complete.
- **FF-E.** Already ruled: F-009 (A) chose no parsing, and option (2) is F-009 (B)'s rejected class. It is a disclosure, not a new fork.
- **FF-F.** Walled; I cannot verify it. The sweep map rates it not blocking.
- **Forks the plan treats as engineering but which are partly his:**
  - D-11's canon cell (A10);
  - FF-3's register admission, which applies again to this unit's living-loop element.

## BLOCKING

**B1. The attestation refusal fires where no text can be sent, and the plan builds no way out.** Four facts combine:
- The plan puts every pass of the `ride_back` organ (RECOVER, LAPSE, WITHDRAW, SEND) inside one organ, "gated on the SMS adapter seam exactly as `dispatch` is" (plan 1.3(b)).
- A gated organ with no seam returns `{"unconfigured": …}` and runs nothing (`worker.py:1658` at 9887e5b5; `:1685` at 276fde73).
- The worker's only production entry passes no SMS adapter: "worker: wires unconfigured — sms (no provider)" (`worker.py:2369` / `:2405`).
- `askable()` (plan 1.7) has no term for whether a wire exists, and the refusal (plan 1.3(d)) fires both when "no ask exists and `askable()` is true" and while an ask is `approved`.

So in every deployment that exists today, an SMS-reported card on a ride-back leaf reaches `work_done` and then:
- the operator's attestation is refused;
- an approved ask never leaves `approved`, because no pass runs and `approved` has no age bound;
- the WITHDRAW and LAPSE passes never run.

`close_unverified`, `late_not_campus` and `merge` have no producer, so the card has no exit at all. The same unbounded hold happens under a long freeze.

This removes the only lever the product had. It is the quiet veto canon forbids (`ARCHITECTURE.md:355`; `:1487` "delay is never a quiet veto anywhere"). It is also I1's own named failure mode ("the refusal fires where the reporter cannot be asked") with no row that drives a beat without an adapter, so the witnesses cannot catch it. A maker following the plan exactly builds it.

The cure is engineering and the plan's author should choose it:
- run RECOVER, LAPSE and WITHDRAW outside the seam gate, as `lifecycle` runs;
- give `approved` a bounded life (a provisional number under ruling 72) that ends in `withdrawn('not_sent')`, after which attestation falls through to the recorded weakening;
- add a red-first witness: a beat with no adapter, then the bound passes, then attestation with an override returns 200. Its σ is the bound removed.

## Advisory

- **A1. The refusal must not land without the approve route.**
  - §7 says "Without waiting: all of U-RP except the console route … The route itself waits". §8's done-condition needs E1 green, and E1 needs the route.
  - Built as §7 says, the "no ask and askable" arm refuses every eligible card and nothing can create an ask.
  - The maker's brief must bind them to land together (the orchestrator's FF-A intention does this).
- **A2. E1, I1 and I3 must attest with a lawful weakening payload and assert the ride-back refusal's own sentence.**
  - Otherwise today's weakening refusal (`verification.py:369–387`) returns the same 409.
  - Then E1's first red is wrong, and E1 stays green under its own σ.
- **A3. I7 does not exercise the race.**
  - Hold worker 1 inside T1 (after the locks, before the commit) so worker 2's candidate read and lock really contend.
  - Name a σ that reddens it (remove the locked re-check; the CAS clause alone is redundant), or disclose that no one-hunk σ exists.
  - `lost_race` via `rowcount 0` is unreachable. Drop it or re-derive it.
- **A4. Name every witness's first red, and keep the build-free run free of ERRORs.**
  - I8's fixture INSERT into the absent table errors pre-build; I9's import of the absent module errors pre-build.
  - I1's and I2's ask-bearing rows must come after the first failing assertion.
  - I3–I8, I10 and I11 name no first red.
- **A5. Choose σs that pass through the schema.**
  - I4's σ violates the plan's own answered/answer CHECK, and I8's σ (`sending → approved`) is refused by its own trigger. Each reddens through an error, not through the claim.
  - For example, I4: unsure recorded as `answer = 'yes'`.
- **A6. Add the missing witnesses:**
  - the LAPSE pass;
  - WITHDRAW for `card_moved`;
  - a privacy-boundary scan of every staged payload and actor for the reporter's ref and the token (carve-out class);
  - byte-equality of the unknown-token 404 (status, body and headers) against today's;
  - the second-approval race.
- **A7. Make `askable()` the one predicate, and ask it at approval, at T1 and at the answer.**
  - T1 re-checks only a subset, and the answer re-checks only the card tuple, so a second report or a later reassessment finding people beyond the reporter would be missed.
  - Today `reassess_notice` "has no production caller" (`escalation.py:39`), so this is future-proofing, not a live defect.
  - Let a `withdrawn` ask fall through to attestation only for a why that means the reporter cannot be asked; overlay and `card_moved` withdrawals should re-ask `askable()`.
- **A8. FF-C's option (a) is a clockless, leverless hold.**
  - It appears as a generic `work_done` row; `holds.py` is blind to it; no escalation arm covers it.
  - Correct the plan's "holds visibly". Tell the founder plainly that, in canon's terms, it is a quiet veto of a person's "not fixed" (`ARCHITECTURE.md:1487`).
  - Add the missing options: "splits scope" (D-058's own words), and a held card with a visible escalation.
- **A9. Do not let U-RP reach `main` without U-CU.**
  - A lapsed card has no exit in between (the plan says so).
  - Moving the LAPSE pass into U-CU shrinks U-RP at no cost.
- **A10. D-11 as it stands is not lawful on the hand's authority.**
  - Record the mint as its own presumed ruling on PR-81's pattern, citing F-009 (A) and SEATED:17, and disclose D-058's `negative_received` and why `negative` was chosen.
  - The migration's `note` must not say "These are his words" of the spelling.
  - Draft the canon cell and integrate it only on PR-116's own condition ("under the founder's live word"). "The founder is told" afterwards is not that condition.
  - Put `RULINGS_2026-09-24.md:504` and `:635–636` in front of him.
  - Cite sources that are in the tree, the Cut C handoff FF-4 lesson (F-009, SEATED, ruling 90), not a contract outside the tree.
  - A smaller path: a NO recorded on the row only in U-RP, with the literal as its own small unit.
- **A11. FF-A conditions.**
  - Record (A) as a presumed ruling under ruling 100, reversible.
  - Record that connecting any real SMS provider re-opens FF-A as his.
  - Consider making the enclosure structural with 0127's precedent: `spine.tenants.synthetic` exists (`0001:37`), and 0127 refuses a non-synthetic tenant (`0127:496–497`).
- **A12. FF-B options are incomplete.** Add email for web reporters with an email ref, and a limit to `endpoint_matched` numbers.
- **A13. Instruments and second-site prose the plan missed:**
  - `_HUMAN_ACT_PAYLOADS` (KeyError in tooth one);
  - the kept-forever census (choose which way);
  - prose that goes false: `templates.py:94–97`; `console_api.py` "WHAT THIS DOOR DOES NOT KNOW" (:3325–3331); `notice_page`'s docstring; `fold.py`'s comment that arcs 4b/4c "re-seat these words";
  - the eleventh screenless console act;
  - the shard runtime against the sealed budget.
- **A14. Privacy details.**
  - `failed(why)` must be a fixed machine word, never `str(exc)`, because a provider's refusal text can carry the number.
  - The POST's unlocked SELECT should filter by tenant and live state before taking any card lock.
  - §2's "never claims that the reporter personally answered" sits beside a `type: human` seal that the console renders "act of reporter-of:…". Say exactly what the seal claims.
- **A15. Say what the maker renders on the page for the title and the safety line while FF-D waits.**
  - The plan recommends seated sentences verbatim but does not say what is built meanwhile.
  - Placing his words is itself a small choice to disclose.
  - Every other member page carries an emergency line.
- **A16. D-9 changes the payload of `delivery.endpoint_suppressed`.**
  - The incumbent is `{notice_id, member_ref, channel, why}` (`send.py:704–709`); D-9's is `{ask_id, channel, why}`.
  - No reader of the sealed payload breaks: every consumer found by `git grep endpoint_suppressed` reads delivery rows.
  - Recording it on the row only (D-9 second) keeps `delivery.*` meaning deliveries.
- **A17. `_consent_why` returns a map, and the member-belief leg never matches.**
  - `member_ref` equal to a phone number matches no member row.
  - STOP safety rests on the Q-37 endpoint suppression alone; I5 drives STOP through the webhook, which covers it.
- **A18. Sequencing.**
  - PR-126 (6)'s "the ride-back touches neither" is false (claim 18).
  - U-RP is migration-bearing and touches `worker.py` and the living loop, so it waits for the integrated Cut C tip. W2 is now there.
  - FF-3's register admission applies again.
- **A19. Size.** Consider moving the LAPSE pass, D-9's seal and the `verification.negative` train out of U-RP. G-LS-1's own words need none of them.

## On the orchestrator's provisional answers

- **D-1 and D-2.** Agree. D-2's single-row rail departs from `dispatch.py:651`'s "the outbox is the rail for all external side effects"; state it as a class-specific rail on 0127's precedent.
- **D-3.** Agree, with A6's byte witness and the `notice_page` prose.
- **D-4.** Agree (claim 8).
- **D-5.** Agree, with `templates.py:94–97` corrected.
- **D-6.** Agree. Every consumer accepts `reporter-of:<report_id>` and it reveals nothing new, provided the human-act census gains its payload entry (A13) and §2's wording is fixed (A14).
- **D-7.** Agree.
- **D-8.** Agree, with a fixed `why` (A14).
- **D-9.** Acceptable. I would take the second option, row only (A16).
- **D-10.** Agree, with `askable()` asked at T1 and at the answer (A7).
- **D-11.** I would decide otherwise as stated.
  - The mint is the hand's on PR-81's pattern, not PR-116's.
  - The canon cell integrates only under the founder's live word (PR-116's own condition) or by his hand, given RULINGS:504 and :635–636.
  - The smaller path, a NO on the row only, is available (A10).
- **D-12, D-13, D-14 and D-15.** Agree. D-12 is now satisfiable: W2 is at 276fde73.
- **FF-A.** Your intention is lawful:
  - the decisive text is `ARCHITECTURE.md:263` read with `:367–372`, plus ruling 100;
  - no wire can reach a phone;
  - it holds on the conditions in A11, and together with A1.
  - Bringing it to him with (A) recommended and (B) as the alternative is right. Also tell him that (A) is canon's v1 shape rather than a widening.

## Could not verify

- `test_access_matrix`, `test_tenant_coherence` and `test_rls_probe` counts; `DESIGN.md` §11's A35/A20 re-derivation.
- The plan's shard arithmetic ("43 of 153 modules move"; shard 3 and 4 placement) and any runtime.
- Whether E1's zero-audience, non-terminal export verifies GREEN with the published CLI.
- `send._signed_audience`'s behaviour for a one-person audience, beyond its docstring.
- D-13 (whether an audience of exactly the reporter can be seated on a lawful fixture).
- Whether the orchestrator acts under the founder's live word, which PR-116's condition needs.
- The contents of the founder-lane file that contains `verification.negative` (walled; not opened).
- `ARCHITECTURE.md:614–621` (SEC-17) and `worker.py:777`: not read.
- Whether psycopg's `str(exc)` carries a failing row's DETAIL into `errors[]`. The ask row holds no endpoint, so the number cannot appear that way.

REFUSED
