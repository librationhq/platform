*Saved by the orchestrator from door 4741 (the plan door on EM-1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4741 — PLAN DOOR on EM-1 (a texted emergency's lawful end; the founder's ruling 126): investigator 4728's PLAN.md against the r17 tip `fc7782e3`

## Basis
- **Who I am.** I am door 4741, Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high. I ran as defined and cannot observe the setting.
- **Independence.** I did not write the plan, any witness or any build, and I spawned no agents. I read investigator 4728's `drive.log` as a claim and then drove my own.
- **What I judged.** `exchange/session-prepared-2026-09-25/investigations/em1-texted-emergency-end-PLAN-INV-4728/PLAN.md` in C (C's HEAD is `822cd0bb`; the file is tracked), against r17 `fc7782e36257ec80994bf163e0258a5015ae37c5`.
  - I checked the anchor gap: `git diff --stat 8255e63d fc7782e3` touches `ARCHITECTURE.md` and `design/console/DESIGN.md` only.
  - I read against the orchestrator's decisions: D-1 and D-3 to D-9 take the plan's first recommendation; D-2 means the unit is built on the `main` that carries the ride-back pair; F-1 and F-2 go to the founder.
- **Read whole, or in the named part:**
  - both briefs, plus `STANDING-PLAN-BRIEF-r17.md` and the investigator's brief;
  - `THE_HANDOFF.md` §2, §3, §4.7 and §8 (including 8.8), and `TESTING_DOCTRINE.md` whole;
  - `STANDING_AUTHORITY.md` rules 19–38;
  - `CHECKER_CHANGES.md`: header, entries 17–24 and the L8 note;
  - `RULINGS_2026-09-30.md` whole (C's copy, rulings 122–156, three corrections), plus rulings 69 and 70 of 09-24;
  - PR-140, door 4695's REPORT §4–§11 and its advisories, and PROGRAM-PHASE-1 on EM-1 and Part E;
  - the plan, all 747 lines;
  - every product and test region the plan cites, read at the tip.
- **What I ran**, all in my own detached worktree `<S>/4741/wt` at `fc7782e3`, one container `spine-intake-test-pg-4741`, sequentially:
  - `drive.py`: the store re-drive;
  - `j2_mixed.py`: journey 2 with the planned mixed-set change applied in memory;
  - `we1_base.py`: W-E1's legs at the base;
  - `we1_variant.py` A and B: which event the stranger refuses, and the cure's construction;
  - one read-only import of `statespec_shards.partition`.
  - Logs are under `<S>/4741/`.
- **Clock** (`date`): started Wed Sep 30 17:49:48 IST 2026; worktree removed at 18:22:38 IST.

## Findings

**P. The plan's citations against the bytes.** I spot-checked about 90 cited paths and lines with `sed -n`/`grep -n` at `fc7782e3`, and nearly all are true:
- `release.py` :34-84, :52-56, :63-67;
- `console_api.py` :240, :267, :375-386, :1016-1023, :1049-1057, :1091-1119, :1434-1503;
- `handoff.py` :215-217, :586, :642-690, :721-740, :823-866, :872-933, :1348, :1432-1553;
- 0127 :334, :376-385, :456, :768-805, :903-959, :1490-1510, :1668-1721, :1801-1818, :1877-1894, :1956;
- `fold.py` :128-133, :426-459; `test_human_act_actor` :163-209, :237-358, :755-825;
- journey 1 :662; journey 2 :190-194, :763;
- `Holds.tsx` :79-83, :147-152, :279, :293-349, :351-403; `Holds.test.tsx` :120, :239-246, :317-329;
- instrument pins 106/64, 53/456 and 85.

Wrong or stale:
- `EXPORT_FORMAT.md` ":568-588" (the file has 586 lines).
- "the sentence goes nowhere near its [test_workorder] section" (A6).
- ARCHITECTURE.md :1379/:1357, which are :1387/:1365 at `fc7782e3` (A11).
- "A machine filter would be a guess" (A4).
- "No bound file changes" is true of the bytes, but journey 1's words are made false (B1).

**1. "Nothing in the store refuses the act" — confirmed. I drove it myself** (`drive.log`: postgres as the test app connects, and `spine_app` where named).
- **The catalog, measured.** Cards carry one trigger, `card_hold_consistency`. `event_staging` carries `eh_existing_fact_mirror`, `eh_staging_guard` and `eh_staging_no_truncate`. Neither staging nor events has a foreign key on `card_id`.
- **The staging result, per card.** I staged `{variant:"human_recorded", by, reason, _actor:{human,"dean-rivera"}}`, plus the planned compare-and-swap where the card was `engaged`:
  - Every one of these was admitted: SMS `engaged` (`ADMITTED (cas rows 1)`), web unrendered, web rendered, mixed, `none`, `handoff_confirmed`, and a terminal card (`closed_not_campus`), the last three with `cas rows 0`.
  - `fold A: {'sealed': 12, 'quarantined': 0}`. Each sealed as `redirect.contact_attempted human 'dean-rivera' ['by','reason','variant']`.
- **Another campus's card.** As `spine_app`:
  - a row in campus B's name under campus A's context → `REFUSED InsufficientPrivilege 42501 … row-level security policy for table "event_staging"`;
  - a row in campus A's name carrying B's `card_id` → ADMITTED, and sealed into A's chain (`h's card sealed under tenant A: [('redirect.contact_attempted','human','dean-rivera'), …]`).
- **What each layer does.**
  - 0127's staging guard and `eh_event_shape` key on `schema`/`variant='governed_staff_fake'` and skip this shape. `eh_existing_fact_mirror` acts only on `handoff_confirmed` and page facts. `card_scope` passes a carded row.
  - The fold seals whatever actor is declared. The literal is not in `HUMAN_ACT_LITERALS`, so a missing actor seals `system_job 'unattributed'` (card i), a blank one seals `human ''` (card j), and a mismatched one seals `human 'someone-else'` (card k).
  - The census is static (tooth two, at build time).
  - The statespec has no actor dimension (`Action` = name, source, guard, effect, overlay_axis; model.py:175-180).
- **D-1's consequence.**
  - The staged row alone unlocks nothing. A web card rendered and then forged stays `eligible` and is discovered exactly like its control: both `manual_required/artifact_missing/callback_stage`.
  - The overlay move is different. It is incumbent: no trigger guards `overlay`, and it is the same UPDATE `deflection_rendered` runs. It makes the confirmation available (measured: `confirm b: ok … human_confirmed`). The confirmation stays a named human's act (release.py:41-48; 0127:942-956 needs the newest `handoff_confirmed`'s human `_actor.ref` to equal `by`).
  - On a **web** card the move also pre-empts the machine's ladder for good: pass 1 discovers it `manual_required/no_compatible_predecessor`. The person's genuine render afterwards answered `200 {"sealed":true,"already_sealed":false}`, but the stage was not written, the predecessor check stayed `no_compatible_predecessor` and the episode stayed manual.
  - Pass 5 owes a page (`unconfigured 8`).
  - The ride-back's `askable` refuses while the overlay is live either way (ride_back.py:247-248).
  - So "only makes the confirmation available" is not the whole consequence (A2). It is reachable without this unit, and D-1's second option would not close it.

**2. The act, the route and the payload.**
- **Validation and order.** Every validation comes before any write: the name and the reason, then the tenant, the 404, the channel predicate, the state, and only then the swap and the stage.
- **Locks.** The act holds only the card row. The performer's SHARE table locks (handoff.py:215-217, `_pre` :940-944) cover tables the act never writes. The engine takes the card with `FOR NO KEY UPDATE` (route/apply.py:93-95), which conflicts. I found no cycle.
- **Repeats** are sealed; the drive folded a second attempt.
- **Every reader of `redirect.contact_attempted` is disjoint from the new shape:**
  - product: handoff.py:642/653/682/690 filter on `surface` or `report_ref`; 0127's predecessor functions filter on `surface='member_web'`; the guards and the `eh_contact_once` index filter on the governed variant;
  - the verifier has no rule for this literal (grep `redirect|variant`: none);
  - the Ledger shows payload keys only;
  - the tests key on their own cards.
- **Time.** No time field is carried or accepted: `HandoffIn` has `extra="forbid"`, a reason only.

**3. The census and the statespec.**
- **The census's own rule.** Tooth two pins the per-module count of the AST constant `"human"`, and requires each listed literal to be in `HUMAN_ACT_LITERALS | MIXED` (test_human_act_actor.py:796-816).
  - It does not forbid a shared builder: `ride_back.py` is `(1, …three literals)`.
  - "No shared builder" follows the pin's stated purpose (:223-228, :803-807) and is lawful.
- **What the bypass door will be asked:**
  - a second `"human"` in release.py → 2 ≠ 1 → the pin and the tuple must move;
  - `MIXED` membership does not change the fold, which reads only `HUMAN_ACT_LITERALS`.
- **Journey 2 (bound) with MIXED grown, measured:** `MIXED grew by: ['redirect.contact_attempted']` … `Ran 1 test in 21.386s` / `OK`.
- **The statespec.** The model neither admits nor refuses a human actor: `overlay_contact_attempted` has no actor. `test_statespec` requires nothing. Repeated attempts have no model edge, which the governed ladder's repeats already share.

**4. What the operator sees and does.**
- **The asserted prefixes stay byte-identical as designed:** `the overlay is {state!r}, not 'contact_attempted' —` (W1 leg 9 :421, and W-E1 leg 2), and `…emergency overlay is still live…` (journey 1 :662).
- **The re-wordings are true for both channels.** W-12 and W-13 are true for web and texted cards (in production every card holds one report; intake.py:163 makes a card per report).
- **F-2's fact — can the paged human reach the texter?** No lawful channel exists:
  - the page is a row "on the seam" (door 4695 §10), and its sealed keys carry no number and no words (W1 leg 6);
  - the dispatcher lane prints the card id as text (Dispatch.tsx:656-657);
  - the queue shows the words and `member_sms` but never the number (queue.py:13-27; `content_text` unless the report is shield-elevated);
  - the only surface showing the number is the Ledger's `report.received` `actor_ref`, the recorded gap (door 4695's A6, PR-140 (6));
  - no console route texts or calls anyone.
- **What the operator can actually do after being paged:** acknowledge the page, claim the episode, read the card's words, act off-platform on what they say, and — after EM-1 — record an attempt and then confirm.
- **W-1's words promise more than that** (A5).

**5. The folded-in obligations.**
- **E-28, measured** (`drive.log`, in-memory σ):
  - base: `taken == oldest 20: True … newest taken: False`;
  - σ d4: `taken == oldest 20: False … newest taken: True`.
  - So W-E28 is green at birth and red under d4.
- **PR-140 (3), by line:**
  - door 4695's A2 is cured at handoff.py :846-850 and :851-855, and in test_overlay_release's header (:232-240);
  - its A3 at :486-489;
  - its A7 is records only, and the plan says so.
- **PR-140 (4):** the positive control is in W1 leg 12.
- **Door 4695's A5** is left as it is and said so (§1.9); `test_legacy_false_sms_stage_cannot_become_web_predecessor` (test_governed_handoff.py:1818-1840) stands.

**6. First reds, σs, cost and shard.**
- **W-E1 at the base, measured** (`we1_base.log`):
  - `LEG1 errors {}`; the texted episode `('manual_required','no_compatible_predecessor','discovery_only',1)`; the web control `[('observed','accepted')]`;
  - `LEG2 409 True`;
  - `LEG3 … 404 {"detail":"Not Found"}` — the predicted first red holds (no `web/dist`);
  - the receipts equal the web control's attempt and none of the texted card's.
- **But the stranger leg is RED with the plan's construction:** `RED [coverage]: event seq 1 rides under no verified checkpoint`, where `seed seq 1..3: [(1, 'emergency_handoff.artifact_ratified', True), …]` (`we1_A.log`). With W1 leg 12's shape (`we1_B.log`): `STRANGER GREEN; texted chain ['report.received', 'redirect.handoff_progress', 'page.sent']` / `OK` (A1).
- **σ2 (drop `_actor`)** is measured to seal `system_job 'unattributed'`, so it would redden leg 9.
- **W-I1's σ1–σ4 are consistent with the bytes.** Its zero-width probe is U+200B; `storable_text` admits it and `has_visible_character` refuses it, so σ4 answers 409.
- **The shard**, imported read-only: `modules 153 sizes [26, 26, 26, 25, 25, 25]`, `test_overlay_release shard 5`, not heavy. No module moves.
- **Cost.** My measured class with two beats and the verifier took `Ran 1 test in 18.467s` locally. That is below the plan's +66 s estimate and far below the 1,800 s cap.

**7. EM-3's attachment point.** Nothing here forces EM-3 to reopen EM-1:
- a texted episode stays absorbing-manual and never transfers (ruling 129);
- the attempt writes no episode or page;
- the count (ruling 128) keys on episodes the attempt does not change.

## What a person sees
- **The texter:** the returned reply (`SMS_EMERGENCY_REDIRECT` + " Your report was received.", app.py:825) and nothing more. There is no status door, and nobody reaches them through the platform.
- **The on-call human and the operator:**
  - the page row and the card id in the dispatcher lane;
  - the words and channel in the queue;
  - on the Holds panel, the attempt act (DRAFT words, the mark "DRAFT, not locked"), then the confirmation;
  - each attempt raw in the Ledger under their handle.
  - Nothing tells them how to reach the person, and W-1 should not imply it can (A5).
- **The verifier:** the texted chain in seal order, with each attempt under the human and no deflection seal. It cannot establish the attempt happened, only that it was recorded.
- **The maintainer:** no new organ or count.

## BLOCKING
**B1. Following the plan lands a tree whose bound E\* journey states the opposite of what the unit makes true, and the plan's instrument accounting says "No bound file changes."**

`packages/spine/tests/test_journey_1_member_reports.py:92-101` (bound; its sha256 `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d` equals `tools/stranger_sources.json`'s digest at `fc7782e3`) reads:

> "③'s card keeps `engaged`: only the web surface's render moves an overlay past it … so under 0003's `overlay_blocks_terminals` an SMS tripwire card reaches no terminal by any lawful path"

It also lists "the SMS deflection seal" as the missing half, which ruling 126 chose against. After EM-1 a named human's recorded attempt moves an SMS card past `engaged`, and the confirmation lets it terminate, so the sentence becomes false in a file that lands.

The plan's §4 table gives journey 1 only "the prefix at :662 and SESSIONLESS stay true | must be run", and says "No bound file changes." The program's own EM-1 entry moves "J-1.distress (the SMS clause)", and the ledger's J-1.distress row (CAPABILITY_LEDGER.md:227) carries the same sentence for the hand to move under ruling 125. The ride-back pair set the precedent: it re-bound journey 1 twice under ruling 123 to keep its words true (`d302104c`, `8255e63d`).

**Cure:** add to §4 and §8 a words-only, dated correction of that bullet as a ruling-123 re-binding, in its own commit after the build:
- one digest moves;
- an ordinary door, plus a second door charged only with "does this bind unreviewed bytes or weaken the instrument?";
- the `check_source` refusal recorded first;
- a register entry and a revert path.

The same correction can date the bullet's already-stale "anyone could advance an SMS card" (app.py:444-447 refuses every non-web report). Serialize it with EM-2 if EM-2 also corrects journey 1's reserved-words line.

## Advisory
- **A1. W-E1 as constructed cannot turn green.**
  - `gh.cutc_ratify` on the verified campus seals a card-free `emergency_handoff.artifact_ratified`, which fails COVERAGE (EXPORT_FORMAT.md:199-206). Measured: RED on seq 1.
  - The builder may not repair a witness, so U-B's "done" is unreachable.
  - Cure (measured GREEN): W1 leg 12's shape. Put `cutc_ratify`, `cutc_fake`, the web control and a second texted card that a human also attempts inside `with gh.cutc_on(self, other)`, with that campus's own beat. The positive control and the "no governed send on her card" assertions are then non-vacuous there.
  - Keep the seed campus for the texted story, the signed beats and the stranger.
- **A2. Restate D-1's evidence.**
  - Measured (finding 1): a forged overlay move on a web card permanently pre-empts that person's automatic ladder and owes a page.
  - The move was already reachable without this unit, and a staging trigger (D-1's second option) would not close it.
  - Only a guard on `spine.cards.overlay` would close it, and that is out of scope.
- **A3. Decide the classification of the human's attempt explicitly.**
  - As MIXED, the fold seals an actor-less human attempt as `system_job 'unattributed'` and a blank ref as `human ''` (measured). Contract 4650 line 152 reads "human omissions quarantine".
  - Either name the only guards (the function's own `_actor` dict, and W-E1's σ2 once W-E1 can go green), or seat the literal HUMAN. fold.py:426-441 folds explicit machine actors faithfully, which would keep the web and governed writers working, but fold.py's definition sentence would need a dated amendment. This is the orchestrator's call.
- **A4. "A machine filter would be a guess" is not true of the codebase.**
  - `pii.py::non_fictional_pii`, the repo scan's own patterns, is applied value-free to the operator's typed notice line (console_api.py:2066).
  - Apply it to the attempt's reason, whose natural content is how the person was contacted: a 422 that echoes nothing.
  - Its witness should build its probe as the notice-line witness does, never with a real-shaped literal in source.
- **A5. W-1 presupposes a reach the platform does not give.**
  - "A named human reaches them" implies a channel. The number is shown only in the Ledger's recorded gap, so W-1 would steer an operator toward it.
  - The plan's "W-1 says so without promising a channel" is not true of W-1's words.
  - Redraft (still "DRAFT — not seated") to say that this console shows no number and cannot reach them, and to record what was tried by the campus's own means.
- **A6. The test_workorder section: W-14 must not be a table row.**
  - The governed paragraph (`###` at :568) sits inside the `## Added 2026-09-26 — Reading a completion` section (:530 to end of file) that test_workorder.py:2345-2352 parses.
  - W-14 must not be a line beginning "| `"; that would change `readings`' count.
- **A7. Charge the census bypass door with the right question.**
  - §8.3 charges it with ruling 123's question. The census commit C is a ruling-64/89 checker change, so its bypass door is charged with "enumerate every check before and after; does any weaken, skip or acquire a bypass?", with cross-runs both ways.
  - Ruling 123's question belongs to B1's re-binding.
- **A8. Holds.tsx carries 24 lines with ⚑.**
  - They stay byte-identical (THE_HANDOFF §2.2; §4.7(5)).
  - The ⚑ header at :85-97 says the walled sheet lists every sentence on the screen. That becomes false with W-1 to W-8. Cure by a dated line beneath it, not an edit of it.
- **A9. Name who judges the operator refusal copy.**
  - W-9 to W-13 are called ruling-70 classifier copy, but §8 dispatches no classifier door.
  - Charge the ordinary door with their classification and truthfulness, or treat them as drafts for his batch.
- **A10. Witness tenancy with a real foreign card.**
  - W-I1 tests tenancy only with a random UUID, and the store admits a staged row naming another campus's card (measured).
  - Add a leg with a real second-campus card: a flat 404 and no stage anywhere. A σ that drops `tenant_id` from the act's lock would then redden.
- **A11. Minor citations.**
  - The canon cell's :1379/:1357 are :1387/:1365 at `fc7782e3`.
  - EXPORT_FORMAT.md is 586 lines long.
  - `_SMS_ONLY_ENGAGED`'s EXISTS reads `source_channel='member_sms'`, which is equivalent to the plan's `sms_only` because the column is NOT NULL.

## Could not verify
- My effort setting, and the production role the app connects as.
- `spine_app`'s behaviour on a same-campus swap and stage: I measured it only for the cross-campus stage. The other drives ran as postgres.
- W-E1 legs 4-9, W-I1, H-1 and H-2 at a built tip: the route is not built. I ran no vitest and no web build.
- D-5's race interleavings; journey 1 or any whole module at the tip.
- EM-2's plan (not read); `sheets/` (walled).
- The CI runtimes. Every figure here is local, on a shared machine.

## Closure
- **Container.** My one container, `spine-intake-test-pg-4741`, is removed: `docker ps -a --filter name=spine-intake-test-pg-4741` prints nothing. Its volumes went with `docker rm -f -v`. I touched no other container.
- **Processes.** No process of mine remains.
- **Worktree.** My scratch worktree is removed (`worktree remove --force`, exit 0; `worktree list | grep -c scratchpad/4741` → 0). Its status was clean before removal.
- **What I wrote.** Only `<S>/4741/`: `drive.py`, `drive.log`, `j2_mixed.py`, `j2_mixed.log`, `we1_base.py`, `we1_base.log`, `we1_variant.py`, `we1_A.log`, `we1_B.log`, and an empty `tmp/`.
- **Slips, disclosed.**
  - One command chain (the partition import) began with `cd "$W"`, against the walls.
  - The journey 2 run used the default `TMPDIR`; its own cleanups removed its temporary files.
- **The harness refused nothing.**

REFUSED
