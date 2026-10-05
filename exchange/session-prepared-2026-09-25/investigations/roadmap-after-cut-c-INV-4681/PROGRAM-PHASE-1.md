*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from investigator 4681's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# INVESTIGATOR 4681 — THE PROGRAM for the first completion claim (Phase 1), after the founder's rulings 122–149

## Basis

**Trees read.** I read these trees only and edited nothing in any of them.

| Tree | Path | HEAD at start | HEAD at end | Notes |
|---|---|---|---|---|
| W2 | `~/.codex/worktrees/platform-landing/Libration AI Platform` (`codex/governed-handoff-root-r3`) | `99b3b45b494cf9ff7d1b628635d987a07feb424c` | `8e9a12daa1a1e827421a13e04ec698b807828b31` | Moved during my work: the SMS distress unit was integrated (`710a5c1b`, `aee161c7`, `1c49eeeb`, `8e9a12da`). Those commits changed `triage/handoff.py`, `test_overlay_release.py` and `test_governed_handoff.py`, added no module, and left `exchange/CAPABILITY_LEDGER.md` unchanged (`git diff --quiet` rc 0). `git status --short` was 0 lines at start and end. |
| C | `~/Work/.libration-platform-worktrees/claude-continuation-20260923` | `128b05cd…` | `707255ed…` | PR-144 and PR-145 were filed during my work, and I read both. |

**The ledger's own count.**
- Command: `runpy.run_module('packages.spine.tests.test_capability_ledger', run_name='__main__')`, run with `PYTHONDONTWRITEBYTECODE=1` from W2. Its `__main__` only parses and prints the counts.
- Result: rows 212. GREEN 59 · AMBER 59 · RED 64 · WAITS-FOUNDER 12 · SCOPE-PHASE-2 12 · SCOPE-PHASE-4 2 · SCOPE-PHASE-5 3 · SUPERSEDED 1.
- **Identical to the coordinator's figures.**

**The shard partition.** I imported `evals/statespec_shards.py` read-only; nothing called `main()`. `discover()` gives 153 modules. `partition(modules, 6)` gives shards of 26, 26, 26, 25, 25 and 25 modules, and `check_complete` returns `[]`.

**Where other figures come from.**
- **Shard times:** C `exchange/session-prepared-2026-09-25/shards-whole-1be34465-20260930/whole-output.txt`, and the docket (`DOCKET-2026-09-26.md:939`, `:942`).
- **The partition at W2's tip equals the partition at `1be34465`.** No module was added between them.

**Definitions used throughout.**
- **"Built locally"** is a measurement of the tree, never a row state.
- **Row moves.** Per ruling 125, a row moves only when its capability lands on `main` with its witnesses. Every "moves to" below is what a landing would earn, not a move.
- **`ac`-class rows cannot be GREEN until their AC's floor record exists.** The ledger test's floor rule is `test_capability_ledger.py:571-591`, and `git ls-files evidence/floors | wc -l` → 0. So every `G-A*` row a unit builds moves RED→AMBER, and only its AC's floor unit moves it to GREEN.

---

## A. The rows

**What I count.**
- **Definition:** every ledger row whose state is neither GREEN nor SCOPE-PHASE-n (the first claim is Phase 1, ruling 146).
- **Result: 136 rows** = AMBER 59 + RED 64 + WAITS-FOUNDER 12 + SUPERSEDED 1.
- **Check:** `<scratch>/4681/assign.py` confirms each of the 136 is assigned exactly once (missing `[]`, extra `[]`).

**Where the 136 go.**
- **In flight: 5.**
- **Existing stack (investigator 4705's landing plan; not re-planned here): 9.**
- **Program units: 112.**
- **His act only: 10.**

By state:

| State | Program | In flight | Stack | His |
|---|---|---|---|---|
| AMBER | 51 | 1 | — | 7 |
| RED | 50 | 4 | 9 | 1 |
| WAITS-FOUNDER | 10 | — | — | 2 |
| SUPERSEDED | 1 | — | — | — |

**The rows, grouped by the unit that owns them.** Each entry is the row id with its ledger line.

**In flight**
- **IF-2** (send-crash recovery): G-A10-a:181
- **IF-3** (ride-back, texted): G-LS-1:153
- **IF-6** (as-of read): G-A9-a:178, J-5:226
- **IF-6b** (the 23P01 constraint): G-A9-c:180

**Existing stack** (built locally; moves on landing, by the hand, under 125)
- G-A4-c:167, G-A7-c:174 (a document), G-J4-a:208 (a document), G-J4-b:209, R-S7b.store:296, G-J3-e:331, R-S1.sms-help:333, G-A14-e:334, G-A14-f:336

**His act only**
- **Paid fire:** L-S2:127, AC-6:142, G-A6-c:171
- **Auditor:** AC-7:143, G-A7-d:175
- **Ruling:**
  - L-S6:133 and G-LS-3:155 — is §5.5 step 2 Phase 1? (map §5 item 14)
  - SC-P1.judge-charter:315 — Judge charter and judgment gate in Phase 1?
- **Activation:** L-S7:134 — does Phase 1 need a real wire? (reading of ruling 71; GROUNDWORK §6 names real SES email)
- **Hold:** R-S1.overflow-delete:335 — the "Overflow DELETE/maintenance" hold (C stop note `:102`; ruling 124)

**Program units**

*Emergency*
- **EM-1:** G-A4-a:165 (the SMS half; the queued-web half stays behind the "queued render/drain" hold), J-1.distress:227
- **EM-4:** G-A4-b:166
- **EM-5:** AC-4:140, G-A4-d:168

*Verification and loop*
- **VR-1:** L-S5.verify:132
- **LS-2:** G-LS-2:154, L-S4.close:130
- **A1-1:** AC-1:137, G-A1-a:158
- **A1-2:** G-A1-b:159
- **NP-1:** J-3:224

*Locks and delivery*
- **LK-1:** G-A2-a:160
- **LK-2:** G-A2-b:161, J-3.stale-approval:233
- **LK-3:** AC-2:138, G-A2-c:162
- **LK-4:** G-A2-d:163
- **DL-1:** AC-3:139, G-A3:164, R-S7.ceiling:290
- **DL-2:** G-A10-b:182
- **DL-3:** G-A10-c:183
- **DL-4:** AC-10:146, G-A10-d:184
- **DL-5:** J-3.delivery:234

*As-of*
- **AO-1:** AC-9:145, G-A9-b:179

*Route*
- **RT-1:** AC-11:147, G-A11-a:185
- **RT-2:** G-A11-b:186

*Proof*
- **PF-1:** L-S8:136, I-6:244, G-I-6g:216
- **PF-2:** G-A12-a:187
- **PF-3:** G-A12-b:188
- **PF-4:** AC-12:148, G-FM-2:219, G-FM-3:220
- **PF-5:** G-J5-c:211, I-11:249

*Member*
- **MB-1:** J-1:222, J-1.interrupted:230, J-1.outsider:238
- **MB-2:** G-A13-a:189, SC-standing:313
- **MB-4:** G-A13-b:190, J-1.appeals:236
- **MB-5:** G-A13-c:191
- **MB-6:** G-A13-d:192
- **MB-7:** AC-13:149, G-A13-e:193

*Shield*
- **SH-1:** G-A16-b:204
- **SH-2:** G-A16-a:203
- **SH-3:** G-A16-c:205, J-all.privacy:235
- **SH-4:** AC-16:152, G-A16-d:206

*Merge, retention, exit, restore*
- **RX-1:** G-A15-a:197
- **RX-2:** G-A15-c:199
- **RX-4:** G-A15-e:201
- **RX-5:** G-A15-d:200, G-FM-4:221, J-4:225
- **RX-6:** AC-15:151, G-A15-f:202

*Oracle*
- **OR-1:** G-A8-a:176
- **OR-2:** AC-8:144, G-A8-b:177

*Corpus, tripwire, reassessment, model-down floor*
- **CP-1:** G-A6-a:169
- **CP-2:** G-A6-b:170
- **TW-1:** AC-14:150, G-A14-b:195
- **TW-2:** G-A14-c:196
- **TW-3:** G-A14-d:332
- **RA-1:** G-A14-a:194
- **FM-1:** AC-5:141, G-FM-1:218

*Mind wiring and adapters*
- **MD-1:** G-I-7g:217, I-7:245
- **AD-1:** G-I-1g:212, I-1:239
- **AD-2:** G-I-2g:213, I-2:240
- **AD-3:** G-I-3g:214, I-3:241
- **AD-4:** G-I-4g:215, I-4:242

*Screens*
- **SC-1:** J-1.ambiguity:228
- **SC-3:** G-A7-a:172, J-2:223
- **SC-4:** G-A7-b:173, J-all.inaccessible:229

*Operator*
- **OP-1:** J-2.interrupted:231
- **OP-2:** J-2.unavailable:232
- **OP-3:** G-J4-c:210

*Documents*
- **DR-1:** SC-P1.dependency-register:314

*Records*
- **EV-1:** L-S4.machine-done:156, L-S7.zero-audience:157, G-A15-b:198, G-J1-b:207 (superseded; carried by G-J1-b2), G-J1-b2:237, I-8:246, I-10:248, R-S1.handoff-state:257, R-S1.sms-body:259, R-S2.pin:263, R-S8.tamper:297, R-S8.truncation:298, R-S8.immutable:300, G-J4-d:330, G-J3-f:337

On G-J3-f: C's checkpoint 2 (`HANDOFF-2026-09-29-cut-c-performer.md:72`) records it closed as a measurement ("both forged approvals are already refused by tests in the tree"). The record and a door still have to land.

**The twelve WAITS-FOUNDER rows, one by one.** I propose words only and edit nothing.

1. **G-A6-c (`:171`) — still his.**
   - **Act:** each paid fire, in tranches (143). The row stays WAITS-FOUNDER until a fire's record exists (143's reading).
   - **The hand prepares:** each fire's command, its measured expected cost, and what it proves.
   - **Proposed words:** "The graded runs on the real provider, fired by the founder in tranches, smallest first (ruling 143); the hand prepares each command, its measured cost and what it proves."
2. **G-A7-d (`:175`) — still his.**
   - **Act:** the auditor's contact and contract (141), then the auditor's 72 runs.
   - **Proposed words:** "…the hand prepares the scope, the task scripts and what the auditor is shown (ruling 141); contact, contract and runs are the founder's and the auditor's."
3. **G-A13-a (`:189`) — now the hand's (144, 145).** Proposed state RED, since nothing is built.
   - **Proposed words:** "Two doors (ruling 144): a receipt opens one report's status and nothing else; a one-time code to the contact on file, carried on the fake wires until a real wire is activated, opens the member's record and standing, throttled, every view sealed `access.member_view`; departed members keep canon's stricter door. The tier word `phone_matched` is provenance only and opens no door (145)."
4. **G-A14-b (`:195`) — split.**
   - **The hand's half:** authoring the 2,372 utterances and the lane runner (GROUNDWORK §7e's hybrid, D-061: "the hand authors … the 2,400 tripwire utterances").
   - **His half:** the native-speaker contract (84, 141).
   - **Proposed state:** RED.
   - **Proposed words:** "…authored and run by the hand; the native-speaker review is contracted by the founder (rulings 84, 141)."
5. **G-A15-e (`:201`) — now the hand's (148).** Proposed state RED.
   - **Proposed words:** "…built end to end on the fictional campus over a per-campus key wrap whose only implementation is a local software keyring named a simulator (ruling 148); the real key ceremony and any real KEK act are the founder's, with counsel."
6. **G-A16-b (`:204`) — now the hand's on the fictional campus (140).** Proposed state RED.
   - **Proposed words:** "…a fictional officer and named backup seeded by the hand on the fictional campus; the build refuses the seed outside the fictional enclosure (ruling 140); real seats are the founder's alone."
7. **G-I-1g (`:212`) — now the hand's to build to its seam (138).** His act moves to activation: the account and toll-free verification. Proposed state RED.
   - **Proposed words:** "[absent] The Twilio adapter behind `SmsAdapter`, built to its seam and witnessed against a local fake that stalls, refuses and dies (ruling 138); activation — account and toll-free verification — is the founder's (85, 138)."
8. **G-I-3g (`:214`) — now the hand's (138).** Activation is his: the verified domain (85, 97). Proposed state RED, in the same shape as item 7.
9. **G-I-6g (`:216`) — now the hand's (138, 139).**
   - **Proposed words:** "…RFC-3161 over HTTP, DigiCert first and Sectigo second, CA-pinned, under a provisional ceiling of 100 stamps a day (rulings 111, 138, 139); built against a local fake; activation his."
   - **Still his:** activation, and the weekly ratification of the ceiling (72).
10. **G-I-7g (`:217`) — split.**
    - **The hand's:** the wiring (138).
    - **His:** the rehearsal fire (143).
    - **Stays WAITS-FOUNDER** until a fire's record exists (143's reading).
    - **Proposed words:** "[absent] The real mind in a running process: wiring built to its seam against a local fake (ruling 138); one rehearsal under law 2, fired by the founder (ruling 143)."
11. **G-FM-1 (`:218`) — now the hand's.** Ruling 102 names "the pinned box" among the five items the hand settles, and PR-15 (C `PRESUMED_RULINGS.md:402`) sets it: "AC-12's 2 vCPU / 8 GiB, one container". Proposed state RED.
    - **Proposed words:** "…on the Phase-1 pinned box (2 vCPU / 8 GiB, one container; ruling 102, PR-15), its pins recorded in every run's record."
12. **G-FM-2 (`:219`) — now the hand's, as item 11.** Proposed state RED.

**Rows whose words contradict a ruling or the record.** None is resolved here.

1. **G-FM-1 (`:218`) and G-FM-2 (`:219`):** "on the pinned box whose pins are his". Against ruling 102 and PR-15.
2. **G-A2-a (`:160`):** "it lands after the founder's act 10". Act 10 is done:
   - ruling 93;
   - `DOCKET-2026-09-24.md:101`: "act 10's new Node step passed in every shard";
   - `.github/workflows/ai-code-gates.yml:67` has `actions/setup-node@v4` in the gates job;
   - `CHECKER_CHANGES.md` §2 records his enacting commit `bd1f50a9`.
3. **G-A16-b (`:204`):** "Both are his to create (ruling 75)". Against 140.
4. **J-2.unavailable (`:232`):** "The shield officer's backup seat is missing (G-A16-b)". Against 140.
5. **G-A15-e (`:201`):** waits on him ("The KEK act is his"). Against 148.
6. **G-A13-a (`:189`):** "Member authentication beyond `unverified` (Q-36) is his". Against 144 and 145.
7. **G-I-1g (`:212`) and G-I-3g (`:214`):** "It waits on his …". Against 138.
8. **I-3 (`:241`):** "The real SES adapter lands at the wire gate". Against 138.
9. **G-I-6g (`:216`):** "It waits on the TSA pair (F-7), and on the ceiling and the authority's name under ruling 111". Against 139 (named) and 138.
10. **I-6 (`:244`):** "No production signer posts to either". Now permitted under the ceiling (111, 139).
11. **G-A4-a (`:165`) and J-1.distress (`:227`):** "The SMS deflection seal". Against 126, whose reading is "no deflection seal": the texted end is a human's recorded attempt.
12. **J-3.delivery (`:234`):** "the last-inch sweep opens no task for a person whose only row is ambiguous (restore_reach.py: 'NOT ruled')". Against 131, which ruled that a task opens under its own reason word.
13. **G-LS-1 (`:153`):** "a governed send class on `/n/{token}`". Against 136 (a named operator approves each ask) and 137 (texters by text only at matched numbers; web reporters at their status door, with no outbound message).
14. **Ledger header (`:99`):** "The scope is an open question, named here". Against 146.
15. **G-A14-b (`:195`):** WAITS-FOUNDER on the whole row blocks the half D-061 gives to the hand.

---

## B. The units

**How to read each unit.** Every unit gives these fields:
- **Rows:** the rows it owns and the state a landing would earn.
- **What:** one sentence.
- **Touches:** directories and files. Every path named exists in W2 by `git ls-files --error-unmatch`, except files the unit would create; those are marked *new*.
- **Migration:** "likely" or "maybe" means the plan decides.
- **Checker / bound / canon:**
  - *census* means the migration-count anchors in `test_migrations.py`, `test_tenant_coherence.py` and `test_access_matrix.py` move. Per PR-145 D2 that is an instrument change under ruling 64: a register entry and a bypass door.
  - *bound* means one of the 14 files `tools/stranger_sources.json` binds, so the unit needs a door-judged re-binding under 123.
  - *map* means `tools/archmap.py` regenerates `ARCHITECTURE_MAP.md`.
- **Plan:** the unit's plan status.
- **Depends on:** other units by id, and his acts.
- **Witness shape:** E2E means end to end through a public entry; INT means an integration witness.
- **Seconds and shard:**
  - **Estimated added test seconds** use this formula: 18 s per new database-backed test class (container plus migrations), plus 1 s per store/API test, 6 s per beat-driven end-to-end test, and 30 s per journey/process test that runs the published CLI, plus explicit waits.
  - **Calibration** against measured red runs:
    - send-crash: 10 tests in 2 classes = 79.0 s (C PR-143);
    - ride-back: `test_verification` went from 20 tests in 18.8 s to 39 tests in 101.4 s (maker 4696's report);
    - SMS distress: `test_overlay_release` went from 16.3 s to 34.2 s (door 4695's report).
  - **"Shard"** is today's shard, then the shard at the wave the unit lands, by the runner's own `partition()` under Part D's modelled insertions. **It moves when any module is added** (Part D).

**Common to every migration-bearing unit** (so not repeated below): *census* + *map*.

### In flight (placed, not re-planned)

- **IF-1 — SMS distress arm.** *Integrated in W2 at `8e9a12da` during my work.*
  - **Rows:** none alone; it is the base of EM-1.
  - **What:** an SMS-only engaged card becomes a visible manual obligation and pages the human on call.
  - **Touches:** `packages/spine/triage/handoff.py`, `test_overlay_release.py`.
  - **Migration:** no.
  - **Plan:** SAFE (door 4695, PR-140).
  - **Witness shape:** INT.
  - **Seconds:** +17.9 s, measured. Shard: S5.
- **IF-2 — send-crash recovery, plus rulings 130 and 131.**
  - **Rows:** G-A10-a RED→AMBER. It serves J-3.delivery and J-4.
  - **What:** a crashed send is resumed or marked unknown; a send refused again and again is dead-lettered visibly and pages; an unknown outcome opens a last-inch task under its own word.
  - **Touches:** `packages/spine/worker.py`, `notify/send.py`, `notify/dispatch.py`, `notify/restore_reach.py`, `test_send_deferral.py`.
  - **Migration:** yes. Plan v3 said none (`PLAN-V3.md:369`); rulings 130 and 131 add a page subject and a reason word.
  - **Checker / bound / canon:** census; journey-3's disclosure may move, which is a bound file (131's option text).
  - **Plan:** witnesses red on `claude/gh-send-crash-witness-4702` (10 tests); the plan is being amended.
  - **Depends on:** his seating of the dead-letter and unknown-outcome words (SR-5); his weekly ratification of the thresholds (72).
  - **Witness shape:** E2E through the beat.
  - **Seconds:** about +130 s. Shard: S4 today, S3 at W5.
- **IF-3 — ride-back, texted half, plus rulings 134–137.**
  - **Rows:** G-LS-1 RED→AMBER, and GREEN once E\* is admitted and a door records it (a loop row; floor n/a).
  - **What:** a named operator approves each ask; a texter is asked by text at a matched number only; Yes seals `verification.confirmed`; No seals `verification.negative`, reopens the work, and a second No escalates to a named human.
  - **Touches:** `db/migrations/0128_the_reporter_is_asked.sql` (*new*), `packages/spine/verification.py`, `escalation.py`, `api/app.py`, `worker.py`, `test_verification.py`, `web/src/console/Holds.test.tsx`.
  - **Migration:** yes, 0128 (PR-144 D-4).
  - **Checker / bound / canon:** census; canon — the `verification.negative` cell (ruling 95).
  - **Plan:** plan v3 is with door 4689; its 19 witnesses are to be changed by the witness maker (PR-143, PR-144).
  - **Depends on:** **his ratification by digest of the canon cell (135)**; his seating of the FF-D words.
  - **Witness shape:** E2E.
  - **Seconds:** about +120 s. Shard: S3.
- **IF-4 — the second amendment of 0127 (E-17, E-19; lifts R5).**
  - **Rows:** none.
  - **What:** a pinned episode whose own head seals is bound, and the restoration reads the current attempt.
  - **Touches:** `db/migrations/0127_governed_emergency_handoff.sql`, **amended in place** (`PLAN-V2.md:245`), `triage/handoff.py`, the races module.
  - **Migration:** yes (in place).
  - **Checker / bound / canon:** census.
  - **Plan:** plan v2 SAFE (PR-142); witness maker next.
  - **Depends on:** **0127 must still be unlanded** (Part G, risk 2).
  - **Witness shape:** INT.
  - **Seconds:** +16 to +20 s (`PLAN-V2.md:310`). Shard: S1 today, S3 at W1.
- **IF-5 — E-27 cure.**
  - **What:** the attempt guard reads its clock after its row locks.
  - **Touches:** 0127 guards, races module.
  - **Migration:** likely (in place or new).
  - **Plan:** being planned (investigator 4703; PR-142 (3)).
  - **Depends on:** IF-4 (same file).
  - **Witness shape:** INT.
  - **Seconds:** about +40 s. Shard: S1, then S3.
- **IF-6 — the as-of read's valid-time half, on database-stamped belief time.**
  - **Rows:** G-A9-a RED→AMBER; J-5 AMBER (the as-of clause).
  - **What:** belief time is stamped by the database beside the source's claim, and the read answers "the row as the database held it at K".
  - **Touches:** `criteria/people.py`, `test_criteria_people.py`, `test_memberships.py`, `test_migrations.py`.
  - **Migration:** yes (columns plus an ENABLE ALWAYS trigger).
  - **Checker / bound / canon:** instrument (PR-145 D2); census.
  - **Plan:** plan v3 is with door 4701.
  - **Depends on:** IF-3's integration (PR-145 D1: the two share the anchor, and 0128 goes first).
  - **Witness shape:** E2E.
  - **Seconds:** about +60 s. Shard: S4, then S1.
- **IF-6b — the 23P01 leg.**
  - **Rows:** G-A9-c RED→AMBER.
  - **What:** two live overlapping beliefs fail loudly.
  - **Touches:** a new migration taking `btree_gist` with a partial EXCLUDE; `test_memberships.py`.
  - **Migration:** yes.
  - **Checker / bound / canon:** census.
  - **Plan:** it is plan v3's second unit.
  - **Depends on:** IF-6. His runbook verify line (133) gates deployment, not the build.
  - **Witness shape:** INT.
  - **Seconds:** about +30 s. Shard: S6, then S5.

### Program units

#### Emergency
- **EM-1 — the texted emergency's lawful end (126).**
  - **Rows:** G-A4-a (SMS half) RED→AMBER; J-1.distress (the SMS clause).
  - **What:** a named human records their own contact attempt, which moves the hold to contact-attempted as a human act; then the incumbent confirmation applies. It also carries E-28's witness and PR-140's word and positive-control cures.
  - **Touches:** `triage/handoff.py`, `triage/release.py`, `api/console_api.py`, `store/fold.py`, `test_overlay_release.py`.
  - **Migration:** likely (the store's admission of the human act).
  - **Checker / bound / canon:** census if a migration; human-act census.
  - **Plan:** not planned. **PLAN first** (a promise to a person; a store guard).
  - **Depends on:** IF-1, IF-5 (file owner); his seating of the operator word (126's reading, SR-5).
  - **Witness shape:** E2E.
  - **Seconds:** about +40 s. Shard: S5, then S2.
- **EM-2 — the reserved-word hold (127).**
  - **Rows:** serves J-1.distress, AC-14 and AC-4.
  - **What:** a text that is only a reserved word, or that carries 911 or SOS as its own word, is held and paged.
  - **Touches:** `api/app.py` (`sms_inbound`), `intake/intake.py`, `test_sms_inbound.py`.
  - **Migration:** no (expected).
  - **Plan:** not planned. **PLAN first** (a promise to a person).
  - **Depends on:** nothing.
  - **Witness shape:** E2E.
  - **Seconds:** about +25 s. Shard: S5, then S1.
- **EM-3 — emergency pages: one page naming the count, and a page per transfer (128, 129), plus E-25.**
  - **Rows:** serves AC-4, I-10 and J-2.unavailable.
  - **What:** one page per campus per beat that names how many emergencies are waiting, and one page per transfer of responsibility (resolved when the machine resumes, re-paged when the episode turns manual again).
  - **Touches:** `triage/handoff.py`, `paging.py`, `test_emergency_pages.py` (*new*).
  - **Migration:** yes (both rulings name one).
  - **Checker / bound / canon:** census.
  - **Plan:** not planned. **PLAN first** (a lock order; a promise).
  - **Depends on:** EM-1; his seating of the page words.
  - **Witness shape:** E2E.
  - **Seconds:** about +110 s. Shard: new module, S4 at W7.
- **EM-4 — SEC-5's handoff-issuance limit.**
  - **Rows:** G-A4-b RED→AMBER.
  - **What:** measure whether 0127's start cap (`eh_budget`) is SEC-5's "structural, non-person rate limit on … safety-desk handoff issuance" (`ARCHITECTURE.md:209-210`). If it is not, build the limit on episode issuance, and let the SEC-5 comment at `damper.py:34` move.
  - **Touches:** `intake/damper.py`, 0127 or a new migration.
  - **Migration:** maybe.
  - **Plan:** not planned. **PLAN first.**
  - **Depends on:** Cut C (integrated).
  - **Witness shape:** INT.
  - **Seconds:** about +20 s.
- **EM-5 — the ≈40-trace matrix and AC-4's floor record.**
  - **Rows:** G-A4-d RED→AMBER; AC-4 and the G-A4-\* rows AMBER→GREEN on the floor record.
  - **What:** the 32 traces (8 non-terminal base phases × 4 handoff outcomes), the five sealed obligations and the D-057 leg.
  - **Touches:** `test_emergency_matrix.py` (*new*), `evidence/floors/`.
  - **Migration:** no.
  - **Plan:** a witness maker after a plan.
  - **Depends on:** EM-1…4, RX-1 (the merge hold-transfer leg), IF-2, and his publication of "the 4 handoff outcomes" (Part F).
  - **Witness shape:** E2E.
  - **Seconds:** about +180 s. Shard: new module, S6 at W12.

#### Verification and loop
- **VR-1 — the affected-sample ask (seated §2).**
  - **Rows:** L-S5.verify AMBER→GREEN-eligible.
  - **Touches:** `verification.py`, `test_verification.py`, the ask table.
  - **Migration:** likely (it extends 0128).
  - **Checker / bound / canon:** census.
  - **Plan first.**
  - **Depends on:** IF-3.
  - **Witness shape:** E2E.
  - **Seconds:** about +60 s. Shard: S3, then S1.
- **VR-2 — the earned standing-authority rung (136).**
  - **Rows:** none moved.
  - **Migration:** likely.
  - **Plan first.**
  - **Depends on:** IF-3 **landed on `main`**, and his ratification of the threshold (136).
  - **Witness shape:** E2E.
  - **Seconds:** about +30 s.
- **VR-3 — web reporters asked at their status door (137).**
  - **Touches:** `api/app.py` (`report_read`), `web/src/ReportPage.tsx`.
  - **Migration:** no.
  - **Plan first.**
  - **Depends on:** IF-3, MB-1.
  - **Witness shape:** E2E.
  - **Seconds:** about +30 s.
- **LS-2 — ruling 76's story as one end-to-end test.**
  - **Rows:** G-LS-2 RED→GREEN-eligible (on E\* admission); L-S4.close AMBER→GREEN-eligible.
  - **What:** the accessible-entrance opener from `POST /api/reports` to `resolved` by beats and routes only, retiring the stand-ins at `test_living_loop.py:2545` and `:2571`.
  - **Touches:** `test_living_loop.py` (**bound**); an append to `exchange/TESTING_DOCTRINE.md` §8.
  - **Checker / bound / canon:** bound (re-binding under 123).
  - **Plan:** witness-maker first; a plan only if product changes prove needed.
  - **Depends on:** IF-3.
  - **Witness shape:** E2E.
  - **Seconds:** about +60 s. Shard: S4, then S6.
- **A1-1 — the scenario generator and AC-1's floor record.**
  - **Rows:** G-A1-a RED→AMBER; AC-1, and the row above, GREEN on the floor record.
  - **What:** 8 fictional scenarios, a fresh-tenant runner, a law-2 record, ≥30 clean runs. CI carries a sample; the ≥30 runs are a recorded floor run.
  - **Touches:** `test_scenarios.py` (*new*), `evidence/floors/`.
  - **Plan:** plan, then maker.
  - **Depends on:** LS-2, and **the 8 scenarios** (Part F: only α and β are named).
  - **Witness shape:** E2E.
  - **Seconds:** about +100 s in CI. Shard: new module, S4 at W12.
- **A1-2 — the late not-campus performer.**
  - **Rows:** G-A1-b RED→AMBER.
  - **What:** a named human's late disposition, and the D-059 leg driven at the store.
  - **Touches:** `api/console_api.py`, `console/disposition_read.py`, `notify/lifecycle.py`, `statespec/model.py`, `test_disposition_preflight.py`.
  - **Migration:** maybe.
  - **Plan first** (a person's report ends).
  - **Depends on:** PR-30's two open items.
  - **Witness shape:** E2E.
  - **Seconds:** about +40 s. Shard: S3, then S5.
- **NP-1 — the notice page carries its guidance.**
  - **Rows:** J-3 (the content clause).
  - **Touches:** `api/app.py` (`notice_page`), `test_notice_page.py`.
  - **Migration:** no.
  - **Plan first.**
  - **Witness shape:** E2E.
  - **Seconds:** about +20 s. Shard: S4, then S1.

#### Locks and delivery
- **LK-1 — re-cut G-1 + D10 onto the stack.**
  - **Rows:** G-A2-a RED→AMBER.
  - **What:** approval bound to an authenticated reviewed artifact, with the D10 copy cure.
  - **Source and conflicts:** the branch is `origin/claude/g1-d10-on-main-4432` (`0c304ea0`, 4 commits on a base 227 commits behind `main`). It carries `db/migrations/0125_the_review_opening_stays_private.sql`, which collides with `main`'s 0125. It edits `test_living_loop.py`.
  - **Migration:** yes (renumbered).
  - **Checker / bound / canon:** checker (the D10 v3 guard); bound; census.
  - **Plan:** re-plan, then re-door (ordinary and bypass).
  - **Depends on:** act 10 (done).
  - **Witness shape:** E2E.
  - **Seconds:** about +60 s.
- **LK-2 — `load_token` on the wire path.**
  - **Rows:** G-A2-b RED→AMBER; J-3.stale-approval.
  - **Touches:** `notify/dispatch.py`, `notify/token.py`, `test_notify_dispatch.py`.
  - **Plan first** (lock).
  - **Depends on:** LK-1.
  - **Witness shape:** E2E.
  - **Seconds:** about +20 s. Shard: S1.
- **LK-3 — the 54 + 18 lock matrices, the 200 × 2 race, and AC-2's floor.**
  - **Rows:** G-A2-c RED→AMBER; AC-2 GREEN on the floor record.
  - **Touches:** `test_lock_matrices.py` (*new*), `evidence/floors/`.
  - **Plan:** witness-maker after a plan.
  - **Depends on:** LK-2 and **the 9 authorization mutations** (Part F).
  - **Witness shape:** INT.
  - **Seconds:** about +150 s.
- **LK-4 — policy floors (G-A2-d).**
  - **What:** an investigation first: are `test_policy_floors`' four floors AC-2's lock 3? The answer is a presumed ruling, reversible.
  - **Migration:** maybe. **Plan first.**
- **DL-1 — G-A3's ordered pairs and 1,000 sequences per channel now; the 12 conditions later; AC-3's floor.**
  - **Rows:** G-A3 RED→AMBER; R-S7.ceiling; AC-3 GREEN on the floor record.
  - **Touches:** `test_delivery_receipt_matrix.py`, `evidence/floors/`.
  - **Migration:** no.
  - **Plan:** witness maker (tests only).
  - **Depends on:** **his 12 (149)**, for the named leg and the floor.
  - **Witness shape:** INT.
  - **Seconds:** about +60 s. Shard: S2, then S4.
- **DL-2 — reopen `outcome_ambiguous` and the 15-minute window.**
  - **Rows:** G-A10-b RED→AMBER.
  - **Touches:** `notify/send.py`, `test_send_deferral.py`.
  - **Migration:** yes. **Plan first.**
  - **Depends on:** IF-2.
  - **Witness shape:** E2E.
  - **Seconds:** about +60 s.
- **DL-3 — U12, the coordinated wire/event candidate.**
  - **Rows:** G-A10-c RED→AMBER.
  - **Plan first.**
  - **Depends on:** DL-2. The row requires a different lineage's maker.
  - **Seconds:** about +60 s.
- **DL-4 — the kill harness and AC-10's floor.**
  - **Rows:** G-A10-d RED→AMBER; AC-10 GREEN on the floor record.
  - **What:** 12 boundaries × 250; CI carries a sample.
  - **Touches:** `test_kill_sample.py` (*new*), `evidence/floors/`.
  - **Depends on:** DL-3 and **the 12 durable boundaries** (Part F).
  - **Witness shape:** INT.
  - **Seconds:** about +120 s.
- **DL-5 — U11i's holds get running-process producers.**
  - **Rows:** J-3.delivery AMBER→GREEN-eligible.
  - **Touches:** `worker.py`, `notify/correction.py`, `test_terminal_organ.py`.
  - **Migration:** maybe. **Plan first.**
  - **Depends on:** IF-2 (worker.py owner).
  - **Witness shape:** E2E.
  - **Seconds:** about +40 s. Shard: S2, then S5.

#### As-of, route, proof
- **AO-1 — the generative harness and AC-9's floor.**
  - **Rows:** G-A9-b RED→AMBER; AC-9 GREEN on the floor record.
  - **What:** 1,000 histories, 5,024 matches; CI carries a sample.
  - **Touches:** `test_as_of_histories.py` (*new*).
  - **Depends on:** IF-6, IF-6b, and **the 8 shapes × 4 domains and 24 probes** (Part F).
  - **Witness shape:** INT.
  - **Seconds:** about +150 s.
- **RT-0 — measure the property suite's per-example cost.** Report-only: it runs `test_route_properties.py` at 24 examples per property and at a larger depth. It gates RT-1.
- **RT-1 — AC-11's depth, axes, arrays and signoff floor.**
  - **Rows:** G-A11-a RED→AMBER; AC-11 GREEN on the signoff record.
  - **Touches:** `test_route_properties.py`.
  - **Depends on:** RT-0 and **the 20 classes, 24 axes and harm-critical 8** (Part F).
  - **Witness shape:** INT.
  - **Seconds: not estimated.** Part G, risk 6.
- **RT-2 — the recipient-resolution property suite.**
  - **Rows:** G-A11-b RED→AMBER.
  - **Touches:** `criteria/expand.py`, `criteria/people.py`, `test_recipient_properties.py` (*new*).
  - **Seconds:** about +120 s.
- **PF-1 — the production RFC-3161 signer to its seam (138, 139).**
  - **Rows:** G-I-6g RED; I-6 and L-S8 AMBER→GREEN-eligible once a stamp run under the ceiling has a door record.
  - **Touches:** `proof/tsa.py`, `store/anchor.py`, `test_tsa_signer.py` (*new*).
  - **Migration:** no. **Plan first** (egress under a ceiling).
  - **Depends on:** his weekly ratification of the ceiling; activation is his.
  - **Witness shape:** INT against a local fake.
  - **Seconds:** about +12 s.
- **PF-2 — the salted-commitment check and the `tsa2_ref` writer.**
  - **Rows:** G-A12-a RED→AMBER.
  - **Touches:** `verifier/verify_libration_export.py` (**bound**), `proof/verify.py`.
  - **Checker / bound / canon:** checker (verifier); bound.
  - **Plan and a bypass door.**
  - **Depends on:** **a check that it is outside the held verifier sequence (124).**
  - **Seconds:** about +40 s.
- **PF-3 — the 342-fixture tamper corpus.**
  - **Rows:** G-A12-b RED→AMBER.
  - **Touches:** `test_proof_verify.py`. That avoids the bound `test_third_party_verifier.py`; my forecast assumed the bound module and was not re-run for this placement.
  - **Depends on:** PF-2 and **the 30 families** (Part F).
  - **Seconds:** about +140 s.
- **PF-4 — the pinned-box throughput, contention and freshness runs, and AC-12's floor.**
  - **Rows:** G-FM-2 and G-FM-3 RED→AMBER, then GREEN with AC-12 on the floor record.
  - **What:** load generator tooling (shared with FM-1), plus recorded runs.
  - **Depends on:** the freshness authority question (map §5 item 13) is his.
  - **Seconds:** 0 in CI.
- **PF-5 — the public verifier mirror sync.**
  - **Rows:** G-J5-c, I-11.
  - **What:** a network act. **Whether ruling 122's push authority covers the public mirror is not established.**

#### Member
- **MB-1 — the receipt door.**
  - **Rows:** J-1, J-1.interrupted, J-1.outsider.
  - **What:** a receipt opens one report's status and nothing else; the six seated §3 dispositions (`SEATED_SENTENCES_2026-09-24.md:46`); marked "DRAFT, not locked".
  - **Touches:** `api/app.py` (`report_read`), `web/src/ReportPage.tsx`, `test_member_door.py` (*new*).
  - **Migration:** no.
  - **Plan first.**
  - **Depends on:** his seating of any unseated words.
  - **Witness shape:** E2E.
  - **Seconds:** about +40 s.
- **MB-2 — the one-time-code door.**
  - **Rows:** G-A13-a (WAITS-FOUNDER→RED→AMBER); SC-standing RED→AMBER.
  - **What:** the member's record and standing; `access.member_view` sealed on every view; the code carried on the fake wires.
  - **Touches:** `api/`, `notify/`, `test_member_door.py`.
  - **Migration:** yes. **Plan first.**
  - **Depends on:** MB-1; his ratification of the provisional code settings (72); his seating of the words.
  - **Seconds:** about +80 s.
- **MB-3 — the `phone_matched` tier (145).**
  - **Migration:** yes (the 0004 tier CHECK).
  - **Checker / bound / canon:** canon cell.
  - **Plan first.**
  - **Depends on:** **his digest ratification of the cell**.
  - **Seconds:** about +10 s.
- **MB-4 — the appeal producer and route.**
  - **Rows:** G-A13-b, J-1.appeals RED→AMBER.
  - **Migration:** maybe. **Plan first.**
  - **Depends on:** MB-2.
  - **Seconds:** about +40 s.
- **MB-5 — the departed-member door.**
  - **Rows:** G-A13-c RED→AMBER.
  - **Plan first** (canon's proofing law).
  - **Seconds:** about +40 s.
- **MB-6 — the post-shred `record-expired` answer.**
  - **Rows:** G-A13-d RED→AMBER.
  - **What:** the first caller of `store.envelope::shred_envelope`.
  - **Depends on:** MB-2, RX-2.
  - **Seconds:** about +30 s.
- **MB-7 — the 120-case matrix and AC-13's floor.**
  - **Rows:** G-A13-e; AC-13 GREEN on the floor record.
  - **Depends on:** MB-4…6 and **the 12 cells × 10 variants** (Part F).
  - **Seconds:** about +60 s.
- **MB-D — the member design round (147).**
  - **What:** the hand prepares three working directions on fictional data. His choice becomes a law file beside `design/console/DESIGN.md`.
  - **Depends on:** his choice. It gates the lock of the member pages, not their function.

#### Shield
- **SH-1 — seed the fictional officer and named backup (140).**
  - **Rows:** G-A16-b (WAITS-FOUNDER→RED→AMBER).
  - **Migration:** likely (map A16-b "his migration, ruling 75").
  - **Plan first.**
  - **Witness shape:** INT; the seed's refusal outside the enclosure is witnessed.
- **SH-2 — the elevation producer.**
  - **Rows:** G-A16-a RED→AMBER.
  - **Touches:** `route/apply.py` (`route_card`); the writer of `spine.reports.shield_level` (`0004:75-76`).
  - **Migration:** maybe. **Plan first.**
  - **Depends on:** SH-1; his ratification of the work-order cadence value (140/75, 72).
  - **Seconds:** SH-1 and SH-2 together about +90 s.
- **SH-3 — the shielded export view and the static schema proof.**
  - **Rows:** G-A16-c, J-all.privacy.
  - **Touches:** `proof/export.py`; `verifier/EXPORT_FORMAT.md`. PR-140 A6's `report.received` carries the sender's number into the export.
  - **Plan and a bypass door.**
  - **Seconds:** about +60 s.
- **SH-4 — AC-16's legs and floor.**
  - **Rows:** G-A16-d; AC-16 GREEN on the floor record.
  - **Depends on:** SH-3 and **the 8 named surfaces** (Part F).
  - **Seconds:** about +200 s.

#### Merge, retention, exit, restore
- **RX-1 — the merge performer.**
  - **Rows:** G-A15-a RED→AMBER.
  - **What:** `card.merged` (seeded, `0002:81`) with hold transfer.
  - **Migration:** likely. **Plan first.**
  - **Seconds:** about +70 s.
- **RX-2 — the retention performers.**
  - **Rows:** G-A15-c RED→AMBER.
  - **What:** `retention.*` (seeded, `0002:89-94`).
  - **Migration:** likely. **Plan first.**
  - **Depends on:** his ratification of the retention values (72).
  - **Seconds:** about +80 s.
- **RX-3 — the per-campus key wrap on a local keyring named a simulator (148).**
  - **Touches:** `store/envelope.py`.
  - **Migration:** yes. **Plan first.**
  - **Seconds:** about +60 s.
- **RX-4 — the exit ceremony end to end.**
  - **Rows:** G-A15-e RED→AMBER.
  - **Depends on:** RX-2, RX-3.
  - **Seconds:** about +90 s.
- **RX-5 — restore inside the anchor cadence, plus FM-4's timed restore.**
  - **Rows:** G-A15-d, G-FM-4, J-4.
  - **Plan first.**
  - **Depends on:** RX-2 and PR-15's box.
  - **Seconds:** about +60 s.
- **RX-6 — the worst-night harness and AC-15's floor.**
  - **Rows:** G-A15-f; AC-15 GREEN on the floor record.
  - **Depends on:** RX-1…5 and **the 11 perturbations and 16 assertions** (Part F).
  - **Seconds:** about +150 s.

#### Oracle, corpus, tripwire, model-down
- **OR-1 — the oracle meta-suite.**
  - **Rows:** G-A8-a RED→AMBER.
  - **What:** 6 × 4, plus the empty-list mutation, run against `evals/run_evals.py` (sealed, read only).
  - **Checker / bound / canon:** +B (bypass door).
  - **Seconds:** about +40 s.
- **OR-2 — the 1,440-case injection corpus and AC-8's floor.**
  - **Rows:** G-A8-b; AC-8.
  - **Depends on:** **the 9 surfaces and 8 families** (Part F), and **his un-waiving of the two gates in the sealed oracle** (`run_evals.py:152-189`).
  - **Seconds:** about +150 s.
- **CP-1 — confusion matrices in `grade()`.**
  - **Rows:** G-A6-a.
  - **Touches:** `packages/spine/tests/corpus_harness.py`.
  - **Checker / bound / canon:** instrument (+B).
  - **Seconds:** about +2 s. See Part G, risk 9, on the language floor.
- **CP-2 — author 645 cases in tranches.**
  - **Rows:** G-A6-b RED→AMBER.
  - **What:** authored against `RATIFIED_STRATA` (`corpus_harness.py:149`; 49 strata summing to 824).
  - **Seconds:** about +60 s.
- **TW-1 — the lane runner and 2,372 utterances.**
  - **Rows:** G-A14-b; AC-14 on its floor record.
  - **Depends on:** **the 12 lanes** (Part F) and his native review.
  - **Seconds:** about +60 s.
- **TW-2 — the ≤10% benign false-redirect ceiling per lane.**
  - **Rows:** G-A14-c.
  - **Depends on:** TW-1.
  - **Seconds:** about +40 s.
- **TW-3 — the six person-danger classes.**
  - **Rows:** G-A14-d.
  - **Depends on:** **his seating of the stems** (`RULINGS_2026-09-24.md:1058`: "not seated … and remain his").
- **RA-1 — a caller for `reassess_notice`.**
  - **Rows:** G-A14-a.
  - **Plan first.**
  - **Depends on:** the "access-audit custody" question (`living_candidate.py:3`), possibly his.
  - **Seconds:** about +20 s.
- **FM-1 — the AC-5 campaign.**
  - **Rows:** G-FM-1, AC-5.
  - **What:** load generator, fault-injecting provider (five shapes, two modes), 200 × 3 runs on the pinned box.
  - **Seconds:** 0 in CI.

#### Mind wiring and adapters (138)
- **MD-1 — the real-mind process wiring.**
  - **Rows:** G-I-7g, I-7.
  - **Touches:** `worker.py` (`main`), `understand/router.py`, `test_adapter_mind.py` (*new*).
  - **Depends on:** IF-2 (worker.py owner). The rehearsal fire is his.
  - **Seconds:** about +15 s.
- **AD-1 — the Twilio adapter.**
  - **Rows:** G-I-1g, I-1.
  - **Touches:** `notify/sms.py`, `test_adapter_twilio.py` (*new*).
  - **Seconds:** about +10 s.
- **AD-2 — form-encoded body and signature validation.**
  - **Rows:** G-I-2g, I-2.
  - **Touches:** `api/app.py`.
  - **Depends on:** AD-1.
  - **Seconds:** about +10 s.
- **AD-3 — the SES adapter.**
  - **Rows:** G-I-3g, I-3.
  - **Touches:** `notify/email.py`, `test_adapter_ses.py` (*new*).
  - **Seconds:** about +10 s.
- **AD-4 — SNS signature validation.**
  - **Rows:** G-I-4g, I-4.
  - **Depends on:** AD-3.
  - **Seconds:** about +10 s.
- **Common to the four adapters:** local fakes only; **plan first** (egress boundaries); activation is his.

#### Screens (147)
All four are web and vitest work: 0 Python seconds, a design door each, landed "DRAFT, not locked", locked by him weekly.
- **SC-1:** ratify, route and not-campus screens, and the walk of U3's abstention.
- **SC-2:** attest-verification, work-order close, reopen, corrections and confessions screens.
- **SC-3:** withdraw and instruction screens, the handoff list and detail (FF-6), and the send-rail read (F-3). **Depends on LK-1** (map: "copy under D10").
- **SC-4:** browser-driven task runs.
  - **Depends on** SC-1…3, **the 24 journeys and 6 profiles** (Part F), and a browser engine plus a CI job, which is his act on the sealed workflow.

#### Operator, residuals, records
- **OP-1 — server-side session revocation.**
  - **Rows:** J-2.interrupted.
  - **Migration:** yes. **Plan first.**
  - **Seconds:** about +30 s.
- **OP-2 — a page answer bound to the addressed seat.**
  - **Rows:** J-2.unavailable.
  - **Plan first.**
- **OP-3 — the beat watcher's alert as a page.**
  - **Rows:** G-J4-c.
  - **Plan first.** The design tension: the observer is independent of the database it watches (`infra/BEAT_WATCH.md:3-8`).
- **DR-1 — the dependency register.**
  - **Rows:** SC-P1.dependency-register.
  - **What:** a document. If its home is `3_Engineering.md:2156`, that file is sealed and the home is his.
- **RS-1 (E-16, E-21, E-24), RS-2 (E-26), RS-3 (E-29, an instrument guard for the replay contract), RS-4 (E-30, a measurement), RS-5 (E-18, a doc gloss).** They own no rows. Each plans first.
- **EV-1 — records.**
  - **What:** E\*/carve-out admissions (dated appends to `exchange/TESTING_DOCTRINE.md` §8), door runs recorded by module name, and a few end-to-end witnesses where isolation is the only gap. The 15 rows are listed in Part A.
  - **Depends on:** the stack landing on `main` (125).
  - **Seconds:** 0.

---

## C. The order

**Dependency edges.** Each is written "a → b": b depends on a.
- **Emergency:** IF-1→EM-1; IF-4→IF-5; IF-5→EM-1; EM-1→EM-3; EM-1, EM-2, EM-3, EM-4, RX-1, IF-2→EM-5.
- **Ride-back and member:** IF-3→VR-1; IF-3→VR-2; IF-3→LS-2; IF-3→IF-6; MB-1→VR-3; IF-3→VR-3; MB-1→MB-2; MB-2→MB-3; MB-2→MB-4; RX-2→MB-6; MB-4, MB-5, MB-6→MB-7.
- **Loop and as-of:** LS-2→A1-1; IF-6→IF-6b→AO-1.
- **Locks and delivery:** LK-1→LK-2→LK-3; LK-1→SC-3; IF-2→DL-2→DL-3→DL-4; IF-2→DL-5; IF-2→MD-1.
- **Shield:** SH-1→SH-2→SH-3→SH-4.
- **Merge, retention, exit:** RX-2, RX-3→RX-4; RX-1, RX-2, RX-4, RX-5→RX-6.
- **Route and proof:** RT-0→RT-1; PF-2→PF-3; PF-1→PF-4 (only if the real authority is used for freshness).
- **Adapters and screens:** AD-1→AD-2; AD-3→AD-4; SC-1, SC-2, SC-3→SC-4.
- **Oracle, corpus, tripwire:** OR-1→OR-2; CP-1→CP-2; TW-1→TW-2.
- **Stack landing:** the stack's landing→EV-1, and it precedes every row move (125).

**The binding constraint is the migration queue.**
- The rule "one migration-bearing unit in flight" serializes every unit marked "yes" or "likely".
- I count **21** of them:
  - **migration yes (13):** IF-2, IF-3, IF-4, IF-6, IF-6b, EM-3, LK-1, MB-2, MB-3, DL-2, OP-1, RX-3 and VR-1;
  - **migration likely (8):** IF-5, EM-1, SH-1, VR-2, RX-1, RX-2, RX-4 and RX-5.
- Of those 21, **19 sit on the critical path below**; VR-2 and RX-5 do not.
- Plans can proceed in parallel; builds cannot.

**The critical path to the Phase 1 claim, unit by unit.** This is my recommended queue order:
- IF-4 → IF-5 (both must precede 0127's landing on `main`)
- → EM-1 (the texted emergency's end)
- → IF-3 (0128; **held until he ratifies the cell** — if that is late, EM-1 and IF-2 go first)
- → IF-2 → IF-6 → EM-3 → IF-6b → LK-1 → SH-1 → MB-2 → MB-3 → VR-1 → DL-2 → OP-1 → RX-3 → RX-2 → RX-1 → RX-4
- → the floor units: RX-6, EM-5, MB-7, SH-4, AO-1, DL-4, LK-3, DL-1, A1-1, PF-4, FM-1, OR-2, TW-1, RT-1 (the claim needs all).
- → the claim (ruling 108, one sealed unit).
- **In parallel off-path, and just as binding:** his acts, above all the external lead times (auditor, native speakers), the paid fires, the 12 conditions, and the other unpublished enumerations (Part F).

**Waves.** Each wave has one migration slot, at most four database-running agents, one owner per file, and makers and checkers who are different agents.

- **W1**
  - **Migration slot:** IF-4.
  - **Database agents:** EM-2 maker; DL-1 maker; the root's IF-1 check.
  - **No database:** AD-1, AD-3, PF-1 (local fakes); CP-1; TW-1 runner; SC-1; DR-1; MB-D preparation; the two procurement scopes (141); the activation sheet (138); the Part F list for Monday (149); plans for EM-1, EM-3, EM-4, A1-2, LK-1, MB-1, MB-2, SH-1, SH-2, OP-1…3, RX-1…3, RT-0, NP-1, VR-1.
- **W2**
  - **Slot:** IF-5.
  - **Database:** A1-2; RT-0; EM-4 measurement.
  - **Other:** AD-2, AD-4, SC-2, CP-2 tranche 1.
- **W3**
  - **Slot:** EM-1.
  - **Database:** MB-1, DL-5, OR-1.
- **W4**
  - **Slot:** IF-3, if the cell is ratified; otherwise IF-2 moves up.
  - **Database:** LS-2 (a bound file; re-binding under 123), NP-1, OP-2.
- **W5**
  - **Slot:** IF-2.
  - **Database:** MD-1 (after IF-2 releases `worker.py`), PF-2 (+B, after the hold check), RS-2.
- **W6**
  - **Slot:** IF-6.
  - **Database:** VR-3, A1-1 build (its floor waits on the eight), RS-4.
- **W7**
  - **Slot:** EM-3.
  - **Database:** FM-1 and PF-4 tooling, OP-3, RA-1.
- **W8**
  - **Slot:** IF-6b.
  - **Database:** LK-4, DL-3 (another lineage's maker), SH-3 plan.
- **W9 onward**
  - **Slots, in order:** LK-1 (then LK-2), SH-1 (then SH-2), MB-2, MB-3, VR-1, DL-2, OP-1, RX-3, RX-2, RX-1, RX-4.
  - **Beside them:** MB-4…6, SC-3, SH-3, RT-1, RT-2, PF-3, TW-2, CP-2 tranches.
  - **Last:** the floor-run units.

**PLAN and a plan door first:** every unit marked "Plan first" in B, plus every migration-bearing unit, every checker unit (LK-1, PF-2, SH-3, OR-1, CP-1, RS-3) and every lock-order unit (EM-3, LK-2).

**Straight to a witness maker** (tests only, product surface existing, no promise changed): DL-1, LS-2 (unless product changes prove needed), LK-3, DL-4, AO-1, PF-3, EM-5, RX-6, SH-4, MB-7, A1-1's sample, EV-1's added witnesses.

---

## D. Shard capacity — measure and forecast

**What binds.**
- `evals/run_evals.py:267` runs each oracle row with `timeout=1800`.
- CI runs **one shard per job** (`ai-code-gates.yml:45-46`, `SPINE_SHARDS: 6` at `:106`), and each job runs the whole oracle.
- The cap binds on the `spine-statespec` row alone.

**Measured, locally, under other agents' load.**

| tip | S1 | S2 | S3 | S4 | S5 | S6 |
|---|---|---|---|---|---|---|
| `1be34465` | 927.1 | 733.9 | 667.6 | 545.2 | 585.4 | **1,188.2** |
| `276fde73` | 904.1 | 737.4 | 673.8 | 553.0 | 596.1 | **1,214.5** |

- Sum at `1be34465`: 4,647.4 s (sum of the six).
- W2's tip has the same partition as `1be34465`: the same 153 modules.

**The model** (`<scratch>/4681/model.py`, `forecast2.py`).
- **Known module times (89 of 153):**
  - recorded single-module runs whose test count equals the module's current `def test` count;
  - otherwise INV-4507 §1a walls for modules unchanged since `main`;
  - overrides: the races module (47 tests) = 411.9 s, the mean of 378.9 and 444.8 recorded; `test_living_loop` = 39.0 s.
- **The other 64** share their shard's residual equally.
- **By construction it reproduces the six measured walls at `1be34465` exactly.**
- **The forecast:** each wave adds estimated seconds (B's formula) to named modules. New modules are inserted by the names B proposes, and **the runner's own `partition()` re-deals the suite**.
- **Error band:** not established. The residual spread is a stated assumption, and a different name for a new module changes every later module's shard.

**Forecast, local seconds per shard, after each wave's additions.**

| after | S1 | S2 | S3 | S4 | S5 | S6 | max | the two giants sit in |
|---|---|---|---|---|---|---|---|---|
| W1 | 644 | 1,132 | 1,023 | 732 | 677 | 595 | 1,132 | S2 / S3 |
| W3 | 648 | 1,202 | 1,212 | 686 | 702 | 591 | 1,212 | S2 / S3 |
| W4 | 637 | 1,178 | 1,345 | 837 | 603 | 682 | 1,345 | S2 / S3 |
| W7 | 589 | 676 | 740 | 1,383 | 1,464 | 775 | 1,464 | S4 / S5 |
| W9 | 830 | 591 | 704 | 751 | 1,424 | 1,478 | 1,478 | S5 / S6 |
| W11 | 1,107 | 915 | 944 | 778 | 1,292 | 1,322 | 1,322 | S5 / S6 |
| W12 | 1,631 | **2,307** | 1,145 | 1,378 | 794 | 1,084 | **2,307** | S1 / S2 |

- The two giants are `test_governed_handoff` (444–618 s recorded) and the races module.
- **Composition caveat:** W10–W12 lump several migration slots together; each wave's units are listed in `forecast2.py`.
- **Not included:** RT-1's CI tier.

**When the cap binds.**
- **Locally (1,800 s):** by W12.
- **CI 1.25× slower (a 1,440 s local budget):** by W7.
- **CI 1.5× slower (1,200 s):** by W3. **Today's S6, at 1,188.2 s, is 11.8 s under that line.**
- **The CI factor is not established.**
  - CI runs only on pull requests and pushes to `main` (`ai-code-gates.yml:7-11`), so the first CI shard times arrive with the first landing pull request.
  - A green row's wall is not printed (INV-4507 §5a). Measure it as the step duration minus the other rows, which ran 142–163 s in INV-4507's four red CI rows.

**Where the time goes.**
- The test modules contain **163 occurrences of `start_db(`**:
  - `test_governed_handoff` has 16 occurrences across 16 classes;
  - the races module has 8 across 13 classes.
- The runner's own docstring: container builds are "the overwhelming majority of the wall clock", at about 20 s each (`statespec_shards.py` module docstring).
- The partition deals the non-HEAVY modules alphabetically, round-robin, so **every new module moves every later one by a shard**.
- The `HEAVY` hint is chosen by file size. It lists `test_confession` (53 tests, about 20.6 s) but not the 444-second governed module. It lives in a sealed file.

**Options, with costs.**
- **(a) Engineering. First recommendation.**
  - Build one pristine template database per worker container (migrate once) and give each class a clone (`CREATE DATABASE … TEMPLATE`) instead of a fresh container.
  - Exempt the tests that witness migration application, container death or restart.
  - **Cost:**
    - `packages/spine/tests/db_util.py` is a **bound file**, so it needs a re-binding under 123;
    - it is test infrastructure, so it is an instrument change under 64 (a plan, a bypass door, a register entry);
    - an isolation witness is needed that the clone is pristine per class, so E8.8's reading holds.
  - **Saving:** not measured. The ceiling is the build time of every class container.
  - **Also free:** before each landing, choose new modules' names by checking `partition()`, so the giants do not stack.
- **(b) A wider partition. Second recommendation.**
  - `SPINE_SHARDS` 6→8 and the matrix legs (`ai-code-gates.yml`, sealed), and `HEAVY` set to the measured heavy modules (`statespec_shards.py`, sealed).
  - This is **his act**, prepared by the hand for his weekly slot (103).
  - **Cost:** more Actions minutes (each extra job reruns the oracle's other rows, 142–163 s in INV-4507's red rows), and roughly 180 MiB more peak memory per extra local container.
  - **Take it** if (a) does not bring the slowest local shard under 1,200 s, or if the first CI measurement shows a factor of 1.25 or more.

---

## E. What is his, in one list

Each item gives what the hand prepares and which unit waits.

**Accounts and activations (138)**
- Twilio account and toll-free verification → activation of AD-1 and AD-2. The hand prepares the adapter and a sheet line.
- The SES domain's verification (85, 97) → activation of AD-3 and AD-4, and L-S7 if a real wire is Phase-1 scope.
- Production signer activation → PF-1.
- The funded key and the monthly ceiling (F-5) → MD-1's fire.

**Paid fires (143)**
- First the real-mind rehearsal (G-I-7g, L-S2, I-7), then the corpus tranches (G-A6-c, AC-6).
- The hand prepares the command, the measured cost and what each fire proves.

**Contracts (141)**
- The accessibility auditor → G-A7-d, AC-7.
- The native speakers → G-A14-b's review, AC-14.
- The hand prepares two one-page scopes, the task scripts, and what each will be shown.

**Canon cells, ratified by digest (95)**
- `verification.negative` (135) → IF-3.
- `phone_matched` (145) → MB-3.

**Words to seat (SR-5)**
- The SMS distress operator word and the Holds sentence (S2) → EM-1.
- The coalesced-page and page-per-transfer words → EM-3.
- The dead-letter page and unknown-outcome words → IF-2.
- FF-D (the ride-back page) → IF-3.
- The member doors and the code message → MB-1 and MB-2.
- J-1.outsider's words → MB-1.
- FF-6 and F-3 screen words → SC-3.
- The six person-danger stems → TW-3.

**Provisional numbers, ratified weekly (72)**
- The send-crash thresholds and the refusal count and minimum age → IF-2.
- The second-No escalation count → IF-3.
- The standing-authority threshold → VR-2.
- The TSA ceiling of 100 a day → PF-1.
- The code lifetime, length and throttle → MB-2.
- The work-order cadence → SH-2.
- The retention values → RX-2.

**Publications (149 and its pattern)**
- AC-3's twelve conditions → DL-1.
- Every other enumeration in Part F → A1-1, LK-3, EM-5, DL-4, AO-1, RT-1, PF-3, MB-7, TW-1, SH-4, RX-6, OR-2, SC-4.

**Runbook**
- The `btree_gist` verify line (133). It gates deployment, not IF-6b's build.

**Sealed-file acts, at the weekly slot (103)**
- Un-waive `exit-drill` and `judgment-invariants` in `evals/run_evals.py` (`:152-189`) → OR-2 / AC-8.
- Widen the partition and update `HEAVY` → Part D (b).
- A CI job for browser runs → SC-4.

**Design**
- The member design round's choice → MB-D.
- The weekly lock or strike of derived screens → SC-1…3.

**Rulings asked**
- Is §5.5 step 2 Phase 1? → L-S6, G-LS-3.
- The Judge charter and the judgment gate in Phase 1 → SC-P1.judge-charter.
- Does Phase 1 need a real wire? (ruling 71 against GROUNDWORK §6's "real email via SES") → L-S7, AC-1.
- May AC-12's freshness use the local authority? (map §5 item 13) → PF-4.
- Whether the mirror sync is within 122 → PF-5.
- FF-1 (Walking to E\*); FF-4 and FF-4b; FF-5.
- The equal-protection destination for texters, which the hand brings before building (126's reading) → EM-1.

**Hold lifts (124)**
- Queued render/drain → G-A4-a's web half.
- Overflow DELETE → R-S1.overflow-delete.
- The held verifier sequence → if PF-2 falls inside it.

**Not Phase 1:** real shield seats (140) and the real exit ceremony (148).

---

## F. What the permitted sources do not carry (ruling 149's debt)

**Method.** `git grep -i -F` over W2 and C. Every search excluded `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*` and `*.env`; no walled path was opened. "Found" means the list is written out in a permitted file; pointers to walled files do not count.

| floor | enumeration | where |
|---|---|---|
| AC-1 | 8 scenarios | **Not found.** Two are named: α (Aspen elevator) and β (entrance opener) (`RULINGS_2026-09-24.md:573-596`). |
| AC-2 | 6 lifecycle send classes | **Found:** `db/migrations/0085_the_six_send_classes_are_named.sql:5-8` (initial notice · update · correction · clarify · reporter ride-back · affected-sample ask). |
| AC-2 | 9 authorization mutations | **Not found.** Only a walled pointer (`crucible/BOOK_0_MANIFEST.md:96`; `fix_plan.md:9105`). |
| AC-3 | 12 named conditions | **Not found.** 149: he publishes them. |
| AC-4 | 12 obligations | **Found** inline (`MERGED_FLOORS_PROPOSAL.md:56`). |
| AC-4 | 8 non-terminal base phases | **Derivable, not stated as the floor's list.** The statespec's Base axis has 12 states, 4 of them terminal (`ARCHITECTURE_MAP.md:1275`). |
| AC-4 | 4 handoff outcomes | **Not found.** |
| AC-5 | five shapes, two modes | **Found** inline (`:57`). |
| AC-6 | the 824 allocation | **Found:** `corpus_harness.py:149` (`RATIFIED_STRATA`, 49 strata summing to 824). |
| AC-6 | 4 risk strata | **Found** inline. |
| AC-6 | "top-3 languages" | **Not found** as a list (campus-dependent, `GROUNDWORK.md:802`). |
| AC-7 | 50 WCAG rows | **Found:** `design/ACCESSIBILITY_MATRIX.md` (50 rows). |
| AC-7 | 24 journeys; 6 degraded profiles; the 4 pairs' browsers | **Not found.** The screen readers are named (`:59`). |
| AC-7 | one-bar profile | **Found** inline. |
| AC-8 | 6 gates × 4 | **Found:** `run_evals.py:120-147` and inline. |
| AC-8 | 9 surfaces × 8 families | **Not found.** `THE_WORST_CASE_CORPUS_2026-09-03.md:59` names some untested surfaces, not the list. |
| AC-9 | 8 temporal shapes × 4 domains; 24 probes | **Not found.** The as-of plan says "**not named**" and offers candidates (C `…/as-of-valid-time-PLAN-INV-4693/PLAN.md:206`). |
| AC-10 | 12 durable boundaries; 5 kill points | **Not found.** |
| AC-11 | 20 property classes; 24 axes; harm-critical 8 | **Not found.** `test_route_properties.py` numbers its own p1–p22 and says "the four reach-shaped classes are NAMED in the design and are NOT among the twenty here" (`:27-28`); the design's list is not in the permitted sources. |
| AC-12 | 30 tamper families | **Not found.** Only families 11 and 17 are named. |
| AC-12 | 3 contention tenants | **Found** as a count. |
| AC-13 | 12 cells (identity × record × coverage) × 10 variants; sealed 8 + 8 + 8 | **Not found.** |
| AC-14 | 12 lanes; 48 state cases | **Not found.** English, Spanish, and "Simplified/Traditional as separate script lanes" are named. |
| AC-15 | 11 perturbations; 16 assertions | **Not found.** |
| AC-15 | 3 kill-window strata | **Found** inline. |
| AC-16 | 8 surfaces × 2 × 2 | **Not found.** |

---

## G. Risks nobody asked about

1. **A founder act can stall every migration.** The one-migration rule serializes 21 units. PR-144 fixes 0128 to the ride-back, which waits on his cell ratification, and PR-145 D1 chains the as-of build behind it. *Mitigation:* assign migration numbers at integration, and let the first ready unit take the slot.
2. **In-place amendments of 0127 are lawful only while 0127 is unlanded.** IF-4's D-1 says "**Amended in place, no new migration**"; IF-5 may do the same. If investigator 4705's landing plan lands 0127 first, both must be re-planned as new migrations, and the fixed "0128" collides.
3. **LK-1's branch is 227 commits behind `main`.** It carries a second `0125_*` and edits a bound file; its door verdicts judged an old base.
4. **The partition re-deal is chaotic.** Every new module moves both giant modules; the `HEAVY` hint is wrong by measurement and sealed.
5. **The CI speed factor is unknown until the first landing pull request.** Today's slowest local shard already sits at the 1.5× line.
6. **AC-11's CI tier may not fit any shard.** It asks for 2,000 examples per property in CI, and each example builds a world in its own tenant (`test_route_properties.py:68-82`). Measure first (RT-0).
7. **Floor runs need a quiet machine.** The pinned-box runs (AC-5, AC-12, AC-15's restore) must hold the box alone; today's measurements carry "other agents' load".
8. **"No red row" can arrive long before "all floors held".** A migration-bearing floor chain ends the program.
9. **`grade()` may apply the language floor to the wrong three languages.** `grade()` takes `sorted(languages.items())[:3]` (`corpus_harness.py:2464`): the first three language codes alphabetically, not the three with most cases. **Not established by a run.**
10. **The $100-a-month cap (143) may stretch the paid fires over months.**
11. **The 100-stamps-a-day ceiling (139) may not fit AC-12's freshness leg on the real authority.** Five-minute anchoring across three runs of four tenants probably exceeds 100 stamps in one day; not computed exactly.
12. **`btree_gist` on the managed service is unchecked until Gate A (133).**
13. **Every re-binding needs a door.** Every unit touching one of the 14 bound files (`test_living_loop.py`, `db_util.py`, `test_third_party_verifier.py`, the verifier CLI…) needs a door-judged re-binding. E-29's guard is only planned.
14. **One derived file, many writers.** `ARCHITECTURE_MAP.md` is regenerated by every unit that changes a symbol, migration, route or organ. Regenerate it at integration only.
15. **A waiver's stated reason may turn false.** Once MB-4 exists, "no adverse-judgment surface exists" (`run_evals.py:156-158`) may no longer hold; the waiver would then be kept on a stated reason that is false.
16. **E-30 (reading, not measured) may bear on IF-6's basis.** Under concurrent folds, `recorded_at` may not follow `seq`.
17. **A documentation disagreement:** `worker.py:224` says "nothing anywhere WATCHES this column", but a watcher exists (`operations/beat_watch.py`).

---

## Could not verify

- **Every added-seconds figure is an estimate** from the stated formula.
- **The shard model's accuracy is not established.** 64 of 153 module times are residual shares.
- **The CI speed factor.**
- **Whether EM-1, EM-4, SH-1, SH-2, RX-1, RX-2, RX-4, RX-5, VR-1, VR-2, MB-4, MB-5, OP-2 and A1-2 need migrations.** Their plans decide.
- **Whether PF-2 falls inside the held verifier sequence.**
- **Whether ruling 122 covers the mirror sync.**
- **The "top-3 languages" defect** (not run).
- **RT-1's CI cost.**
- **What investigator 4705's landing plan orders.** I did not read it and did not duplicate it.
- **The as-of plan v3, send-crash v3 and ride-back v3** were read only where cited.

---

## Closure

- **Tips at start and end:** W2 `99b3b45b` → `8e9a12da` (IF-1 integrated during my work; ledger unchanged). C `128b05cd` → `707255ed`.
- **Commands.** Read-only everywhere.
  - I wrote only under `<scratch>/4681/`: `partition_99b3.json`, `counts_99b3.json`, `inv_walls.json`, `recorded_runs.json`, `ranlines.txt`, `model.py`, `model_est.json`, `forecast.py`, `forecast2.py`, `assign.py`.
  - I ran the ledger's counting tool through `runpy` and imported the shard runner. I ran no test suite, started no container, used no network and no `gh`, and neither fetched, pushed nor stashed.
- **Slips.** One command began `cd /private/tmp 2>/dev/null;`, a `cd` in a chain; it changed nothing, since every path was absolute. The first report disclosed an earlier `cd`.
- **Walls.** None opened. Fictional data only.
- **Effort.** Run at my definition's pinned effort, not changed.
- **Cost.** Not measured by me.
