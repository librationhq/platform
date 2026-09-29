*Saved by the orchestrator from the door's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the door did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the door wrote.*

# DOOR 4688 — the plan for send-crash recovery (investigator 4684): REFUSED

## Basis

- **What I read.** The brief and the plan (`…/scratchpad/4684/PLAN.md`), both whole.
- **W2 moved during my run.** At the start, `git rev-parse HEAD` returned `9887e5b5f7db25fbf9efd8c1d5be397813971d72`. Later in the run it returned `276fde735d2e0a0aef960a2f956c703a3ca380c2`.
  - This was a forward move by fast-forward onto Cut C: `git merge-base 9887e5b5 276fde73` = `9887e5b5`.
  - `git diff --stat 9887e5b5 276fde73` names 6 files: `ARCHITECTURE_MAP.md`, `design/console/DESIGN.md`, `test_governed_handoff_races.py`, `test_living_loop.py` (one line, the stopped-before list), `triage/handoff.py` and `worker.py`.
  - Every anchor I cite outside those files is identical at both tips. I give `worker.py` anchors at both tips (from `git show <sha>:packages/spine/worker.py | grep -n …`).
- **Cut C** I read as the commit `276fde73` (`git show` / `git grep 276fde73`). That commit is now also W2's HEAD.
- **Records checkout** is at `53fe9844` (the plan read `7edaf192`). From it I read:
  - PR-126 (`exchange/PRESUMED_RULINGS.md:1413-1419`);
  - the tail of `exchange/DOCKET-2026-09-26.md` (last 6,000 bytes);
  - `exchange/HANDOFF-2026-09-29-cut-c-performer.md`, whole.
- **What I did not do.** I edited nothing, started no container, ran no database test and used no network. My only scratch file is `…/scratchpad/4688/order.py`, a parse script that prints a test class's run order.
- **Disclosures:**
  1. One read-only census loop carried a `cd /private/tmp` inside a command chain. Every path in it was an absolute `git -C`, and it wrote nothing. This is the `cd`-in-a-chain slip the errors ledger names.
  2. One `git grep` used the pathspec `exchange/*.md` without the explicit `:!exchange/founder-lane` and `:!exchange/sealed-lane` exclusions. zsh expanded it against my own worktree's top-level `exchange/` files, and no line from a walled path printed. I opened no walled path.
- **Effort.** My definition pins extra-high; the founder asked for high. I ran as defined.
- **Which claims I chose to check.** Those whose falseness would change the design:
  - every path to `seam.send`, and every single-winner mechanism;
  - the reset's predicate against a live claimant;
  - the three strands;
  - each instrument's actual check;
  - each witness's first RED.

## The claims the design stands on

- **C1. Every wire call. CONFIRMED.**
  - `seam.send` is called at two lines only, both in `_drive_queued` (`send.py:1022`, `:1025`). Command: `git grep -nE "\.send\(" -- packages`, non-test. The only other hit is `beat_watch.py:320`, which is a generator's `.send`.
  - `_drive_queued` has three callers: `run_send` `:730`, `resume_send` `:1097` and `release_deferred` `:1193`.
  - The only production importer of the send entry points is `worker.py:273` (`release_deferred, run_send`). Command: `git grep -nE "\brun_send\(|\bresume_send\(|\brelease_deferred\(|\bmark_ambiguous\(|from packages.spine.notify.send import"`. `resume_send` and `mark_ambiguous` have no production caller.
  - All of this is the same at `276fde73`.
  - The Cut C fake's `send` raises `SendRefused` (`handoff_fake.py:219-220`), and `beat` routes that fake away from dispatch (`worker.py:1674-1675`, `:1731` @276fde73).
- **C2. The row compare-and-swap. CONFIRMED.**
  - It is `AND state = %(expect)s` (`send.py:225`), committed in its own transaction (`:214`).
  - `queued→sending` commits before `seam.send` (`:1017-1026`).
- **C3. Rows are minted in one place only. CONFIRMED.**
  - That place is inside the `approved → dispatching` transaction (`send.py:650-727`): the compare-and-swap is `:658-668`, the inserts are `:700-705` and `:712-727`.
  - Those are the only production inserts. Command: `git grep -n "INTO spine.delivery_projections" -- packages`, non-test, at both tips.
  - **Not named by the plan, and load-bearing beside it:**
    - `UNIQUE (tenant_id, notice_id, recipient_ref, channel)` (`0070:48-52`);
    - the ENABLE ALWAYS no-delete trigger (`0070:94`).
- **C4. "Rows exist ⇒ the notice is no longer `approved`." CONFIRMED by code only, not by schema.**
  - The only production writer of `state='approved'` is `compose.py:859-866`, and it moves only from `draft`/`pending_approval`. Command: `git grep -nE "notices SET state"` → `compose.py:860`, `lifecycle.py:241`, `reassess.py:327`, `send.py:659`, `send.py:1055`.
  - No migration defines a notice-transition trigger. `0003:117-119` is a CHECK on the set of states, `0004:59-61` is `approval_before_flight`, and `0106:241-246` guards content.
- **C5. The delivery transition guard. CONFIRMED.**
  - 0089 is the last definer of `delivery_moves_are_lawful`. Its definers, by `grep -ln`, are 0070–0075, 0077, 0088 and 0089.
  - The edge list is `0089:131-150`. It has no edge out of `outcome_ambiguous` and no edge into `queued`.
  - `detail`, `attempt_count` and `updated_at` are mutable (`:84-87`).
  - The trigger is BEFORE UPDATE and ENABLE ALWAYS (`0071:56-60`).
- **C6. The fence. CONFIRMED.**
  - It is `SET state='executed' … AND o.state='claimed' AND o.claimant=%(c)s … AND o.lease_expires_at > now()` (`dispatch.py:832-1025`; the lease leg is `:1023`).
  - The courtesy check (`:773-776`) raises without releasing.
  - `_release` is `AND claimant=%s AND state='claimed'` (`:1057-1058`).
  - `claim_for_send` calls `current_epoch` (`:722`) before its UPDATE (`:724-731`). So a refused claim writes nothing and increments nothing.
- **C7. The outbox. CONFIRMED.**
  - States are at `0002:196-197`; `lease_shape` binds `claimed` only (`0002:204-207`).
  - No migration puts a trigger on `spine.outbox`. `grep -n "spine.outbox" db/migrations/*.sql` finds only the 0002 table and RLS lines and 0097's index.
  - Nothing in production writes `acknowledged` (`git grep -n acknowledged -- packages db`: no outbox writer).
  - `dead_letter` has one writer, `lifecycle.py:585-594`.
  - **What follows, which the plan does not state:** every successfully sent notice's item rests `executed` forever, with `lease_expires_at` = claim + 60 s (`send.py:545-546`; `dispatch.py:726-727`).
- **C8. One rail item per notice. CONFIRMED.**
  - 0097's index covers every state (`0097:105-107`; header `:52-57`).
  - The timezone refusal's remedy, "a fresh outbox item" (`send.py:630-632`), is therefore impossible.
- **C9. `_pending_items` and `_dispatch`. CONFIRMED.**
  - `_pending_items` selects `pending` only (`worker.py:826` @9887e5b5 / `:828` @276fde73).
  - `_dispatch` runs arm, drain and release (`:842/:844/:867` @9887e5b5 / `:844/:846/:869` @276fde73).
  - Refusals go into `refused`: an `EpochStale` is reported with `"refused"`, any other exception with `"error"` (`:849-858` @9887e5b5).
- **C10. `release_deferred`. CONFIRMED.**
  - It selects due `queued` rows of `dispatching`/`notice_active` notices (`send.py:1170-1180`).
  - It never calls `_activate` (`:1119-1245`).
  - It catches `EpochStale` only (`:1198`); on one it writes row detail and seals `delivery.release_refused` (`:1207-1231`).
  - **Not named by the plan:** a `ValueError` from `_drive_queued`'s seal refusals (`:884-915`) escapes `release_deferred` and `_dispatch` whole.
- **C11. The three strands exist with no crash. CONFIRMED, each from the bytes.**
  - **(1) A freeze thrown mid-loop.**
    - `_move` raises a typed `EpochStale` (`send.py:236-241`) out of `run_send` before `_activate` (`:761`).
    - After the thaw, `release_deferred` drives the remaining rows and never activates.
    - `resolve` and `expire` leave only `notice_active` (`lifecycle.py:127-129`), and `expire_due_notices` reads only `notice_active` (`:484-489`).
    - 0126 holds the card (`0126:48-50`, `:93-95`), and the kicker reads "going out now" (`lexicon.ts:325`).
  - **(2) A `ValueError` after the fence** (`send.py:570-574`, `:587-592`, `:633-638`).
    - It leaves the item `executed`, the notice `approved` and no rows.
    - It is reported once and never again (`worker.py:826`).
  - **(3) An expired `dispatching` notice.**
    - `verify_hold_epoch`'s "The expiry sweeper ends the notice" is at `dispatch.py:551-556`. The plan's `:531-541` is the wrong anchor for the right text, and the sentence is false for `dispatching`.
    - It is worse than the plan says: `release_deferred` re-selects that notice every beat and seals a `delivery.release_refused` every beat, forever.
    - Strand (3) needs strand (1) or a crash to arise; strand (1) needs no crash.
- **C12. restore_reach. CONFIRMED.**
  - An ambiguous-only person has no clock (`restore_reach.py:64-67`), and `_CLOSED` does not count their row closed (`:262-265`). Nobody is tasked for them.
- **C13. `mark_ambiguous`. CONFIRMED.**
  - It has no `ORDER BY` and no `except` (`send.py:1762-1774`).
  - It returns `len(stuck)`, which is the rows it SELECTED (`:1775`). The plan's "rows it moved" is a change in behaviour, but it is compatible with `test_send_worker.py:343-344`.
- **C14. `_activate` and the statespec. CONFIRMED.**
  - `_activate` moves from `dispatching`; a rowcount of 0 is lawful only when the notice is already `notice_active` (`send.py:1049-1067`). It stages nothing.
  - The statespec's `notice_active_{j}` has no sealed literal (`model.py:650-652`; the literal map at `:845-858` omits it).
- **C15. §1.5, "A late claimant after a reap hits :773 or the fence".**
  - CONFIRMED for a `claimed` (B2) claimant.
  - WRONG for an `executed` (B3) claimant. It is past both. `run_send` reads the rail item only for its payload (`send.py:552-555`), and its dispatch transaction re-checks the notice, never the item (`:650-668`). See B1.
- **C16. §1.5, "A withdraw racing an executed reset: the item is claimed and refused (dispatch.py:365-373)". WRONG in anchor and in wording.**
  - The refusal is at `dispatch.py:353-361`, and it runs before the claim's UPDATE (`:722` vs `:724`). So the item is never claimed. It stays `pending` until `complete_recalls` runs (`lifecycle.py:589`), and that happens only in the terminal organ.
  - The opposite order (the withdraw first, the reaper after) leaves the item `executed` forever.
- **C17. "Four independent mechanisms" hold never-twice. PARTLY WRONG** (see the design section and A1).
- **C18. Journey 4 leg ④. CONFIRMED.**
  - Its steps: a claim with `lease_seconds=1` (`test_journey_4…:412-413`); the held beat asserts `(0, [], [])` (`:414-420`); after 1.5 s the fence refuses and the item is `pending` (`:421-427`); and `[(item, "executed")]` after the send (`:438`).
  - The plan is right that R must be much larger than the held beat's latency.
- **C19. test_confession §9.3. CONFIRMED.**
  - `_drive` (`:443-453`) leaves `executed` strands.
  - `python3 …/4688/order.py test_confession.py` puts the class's 53 tests in this order around the beat: #8 `test_a_SECOND…` (`:558`), #9 `test_a_STALE_membership…`, #10 `test_a_STRANDED…`, whose beat is at `:1723`.
  - #10's assertions are scoped to `orphan` and `real` (`:1724-1797`).
  - The other `_drive` tests (#11, #23, #37, #53) run after the class's only beat.
- **C20. The borrowed apparatus exists at both tips. CONFIRMED.**
  - In `test_governed_handoff_races.py`: `CutCWatch` `:294`, `cutc_watch` `:328`, `cutc_child_main` `:373`, `cutc_child` `:430`, `cutc_child_beats` `:440`, `_thread` `:724`, `_until` `:736`.
  - Its at-commit exit code is fixed at 31 (`:318-319`).
- **C21. test_suite_integrity, "the class calls start_db explicitly, via the borrowed setUpClass". WRONG about how the instrument reads.**
  - It walks each ClassDef's own AST. It flags a class that names an attribute `DSN` or `TENANT`, or calls `.connect(`, with no `start_db` call in its own body (`test_suite_integrity.py:320-342`).
  - A borrowed `setUpClass = …__dict__[…]` is not a call.
  - Journey 4 passes only because its class never spells those names: it uses `os.environ["SPINE_DATABASE_URL"]` and `loop.T1` (`:283`, `:412`).
- **C22. I-3's first RED. CONFIRMED.**
  - An unknown `/api/…` GET answers 404, even with the console build mounted (`app.py:1571-1576`).
- **C23. The route census. CONFIRMED.**
  - The route guard is derived, with a floor rather than a pin (`> 25`, `test_console_route_guard.py:590-601`).
  - Journey 1 (E\*) pins the sessionless set by equality (`test_journey_1…:178-190`, `:512`). The plan does not list it.
- **C24. Words. CONFIRMED.**
  - `lexicon.ts:191`, `:325`, `:332`, `:370`, `:372` and `:402-404` hold what the plan says.
  - A rail-state axis: NOT FOUND (`grep -nE "'(rail|outbox|rail_state|outbox_state)[:_]|dead.?letter|executed" lexicon.ts` → nothing).
  - `SEATED_SENTENCES_2026-09-24.md` has none of them (`grep -niE "ambigu|dead.?letter|strand|reaper"` → nothing).
- **C25. The provisional register. CONFIRMED NOT FOUND.**
  - `exchange/PROVISIONAL_SETTINGS.md`: `ls exchange | grep -i provisional` is empty in W2 and in checkout C, and `git log --all -- exchange/PROVISIONAL_SETTINGS.md` is empty.
- **C26. worker.py anchors.**
  - All CONFIRMED at `9887e5b5`.
  - At `276fde73`: `_Partial` `:1210`, `beat` `:1646`, `organ` `:1677`, the stop check `:1682`, the closed-connection check `:1704`. The plan's @C `:1730` is `:1731`.
  - `_Partial(report, sentence)` takes one sentence (`:1213-1216` @9887e5b5), so the plan's `sentences` must be joined.

## The design, attacked

### Every path by which bytes reach `seam.send`, before and after

**Before the plan (both tips):**
- **P1.** `beat` → the `dispatch` organ → `_dispatch` → `run_send` for each `pending` item.
  - The organ is gated on the SMS seam; @276fde73 a `GovernedHandoffFake` is routed away from it.
  - Inside `run_send`: claim → fence → dispatch transaction (the notice compare-and-swap, then the mint) → `_drive_queued` → a committed `queued→sending` compare-and-swap per row → `seam.send`.
- **P2.** `_dispatch` → `release_deferred` → for each `dispatching`/`notice_active` notice that has due `queued` rows: `verify_hold_epoch` → `_drive_queued` → the same per-row compare-and-swap → `seam.send`.
- **P3.** `resume_send` → `verify_hold_epoch` → `_drive_queued`. It has no production caller.

**What makes each call single-winner:**
- a row's bytes follow only a committed `sending` move, and exactly one mover wins it (C2);
- no edge returns a row to `queued` (C5);
- rows cannot be deleted and re-minted (C3: the no-delete trigger, the UNIQUE constraint, and minting only inside the notice compare-and-swap).

**After the plan:**
- The same three paths, and no new call site.
- New **feeders**:
  - (i) a reaped claim → `pending` → P1, fenced afresh;
  - (ii) a reset `executed` item → `pending` → P1, fenced afresh;
  - (iii) activation, which adds no row to P2, because P2 already takes both states;
  - (iv) the sweep, which removes `sending` rows from every path.
- Per-send single-winner is unchanged.
- Under (ii), per-notice single dispatch rests on the notice compare-and-swap alone, backed by the UNIQUE constraint. A late claimant already past the fence is never fenced again.

**So the "four independent mechanisms" each hold a different case:**
- the fence holds claimants that have not yet passed it;
- the notice compare-and-swap (with 0070's UNIQUE) holds the D1 race;
- the row compare-and-swap holds concurrent drivers of one row;
- 0089 holds against re-queueing.

For D1's case, the fence is not one of the holders.

### D1 — the brief's scenario

Worker W1 passes the fence and stalls past its lease and R. The reaper resets its item. W2 claims, fences and dispatches. Then W1 wakes.

- **Who sends, and is it once?** The winner of `approved → dispatching` (`send.py:658-668`) sends; the loser's compare-and-swap matches nothing and it raises `ValueError` before minting. So yes, it is once. The root's own reading in the docket is right about the send.
- **But it stops short of the record.** If W1 wakes before any re-claim fences — or between a re-claim and its fence — W1 dispatches over an item that reads `pending`. A re-claimer's fence fails on the notice and `_release`s it.
- **The same happens with no stall at all** if W1 is merely holding its dispatch transaction open. Under READ COMMITTED:
  - the reaper's EXISTS/NOT EXISTS subqueries neither wait on nor see W1's uncommitted notice update and rows;
  - the reaper's UPDATE locks only the rail row, which W1's transaction never touches.
- **Relation to the recorded defect (`dispatch.py:1049-1056`).** That defect was: `executed → pending` "destroying the record that the side effect happened AND queueing it to send again".
  - The predicate (notice `approved`, zero rows, lease past by R) is true at the instant it is read. The claimant it presumes dead can falsify it afterwards.
  - So the record-destroying half, and the re-queue, re-open. Only the second send stays held off, by the notice compare-and-swap. See B1.

### Canon (`ARCHITECTURE.md:895-911`)

- Canon asks for "crash-replay across every boundary", says a stale claimant "fails closed back to re-validation before the wire", and says "an expired claim returns to the queue".
- In this code, `executed` means "the fence authorized the wire", and it is set before any byte moves. An expired `executed` item whose dispatch never committed is therefore an expired claim whose side effect never executed.
- Returning it to re-validation **implements** canon rather than colliding with it. So D1 is not the founder's fork — **provided the reset is single-winner with the claimant**, which canon's "single-claimant leases" presume.
- As designed it is not single-winner (B1). That is a correctness defect, not a fork.
- The comment at `dispatch.py:1055-1056` is a door's gloss on a race-loser's release, not a ruling. It becomes false when the reaper lands, and it is not in §4's list (A7).

### The plan's listed failures, checked

- **The worker dies mid-recovery:** true.
- **Two workers:** true for rows and notices; false for a B3 claimant (B1). The worker's own law is that the one-process posture "is not a fence" (`worker.py:725` @9887e5b5).
- **The database refuses:** true for recovery steps. `release_deferred`'s `ValueError` still escapes whole (A11).
- **The seam is absent:** true. Recovery also does not run on a campus whose seam is the Cut C fake.
- **The clock moves:** a forward jump of at least lease + R reaps live claims. That is harmless at B2, where the fence refuses, but it opens B1's window at B3. Never a second send.
- **A human acts at the same moment:** see C16.
- **Stop flag and locks:** unchanged.

### Failures the plan did not list

- B1's race.
- A regression of the executed arm's predicate, which would mass-reset every past send (B2).
- D1's retry loop, which the read cannot see (B3).
- A revocation before a re-claim (A2).
- A resolve or expiry removing a person from the `unknown` list (A9).
- Readers whose answers move (A10).
- A PID claimant colliding across containers (A15).

### What the machine can now do that it could not before, against §2

- Send a claimed or executed strand late. This is in §3.
- Send an executed strand whose approval was revoked after its first fence. **Not in §2** (A2).
- Leave a rail item `pending` over a dispatched notice. **Not in §2** (B1).
- Retry a deterministic post-fence refusal forever, with `attempt_count` climbing. **Not in §2 or in the read** (B3).
- Make a stranded notice resolvable or expirable; its card can then close and its slot reads `served`. This is in §3.
- End a formerly stranded notice's `queued` rows through that resolve or expiry. This is implied by §3; say it.
- Mark unknown a row whose live worker's call runs longer than A. This is in §1.5 and §2.

### What the unit cannot do for a person — is it said truthfully?

- The plan's own Q5 is truthful.
- Where a person reads:
  - The case room's aggregate renders `outcome_ambiguous` raw (`notice_read.py:312-320`; `lexicon.ts:370` is null).
  - The kicker reads `live` (seated, `:332`). That is "in effect", not "reached".
  - After a resolve, the slot reads `served` (`lifecycle.py:159-165`), a lifecycle word. The card may now close over an unknown and untasked person, as `SendAmbiguous` already allows today.
  - The new read is API only and carries no sentences.
- Three places imply more than is true: the route's name (A8), the read's scope (A9), and the correction-hold word `unreached` (A10).
- The two quoted "content requirements" in §3 are sentence-shaped. Nothing in the plan builds them. They must enter no code, docstring-as-display or lexicon.

## The witnesses

- **W1.**
  - **First RED, (d) `'dispatching' != 'notice_active'`: CONFIRMED.**
    - Every earlier assertion holds on the incumbent code. The child's state is incumbent `run_send`.
    - (a) and (b) hold because `release_deferred` drives `wren` (`send.py:1170-1193`), and on this campus (seeded synthetic, `0001:61-64`) the @276fde73 `emergency_handoff` organ does not refuse.
    - (c) holds because parent beat 1 runs well inside A.
  - **σ "remove the `activate_stranded` call"** is one hunk, turns W1 red at (d), and no E\* test refuses it. Signal.
  - **The "drop the sweep" and "drop the age predicate" σs** redden W1 as the plan says.
  - **The "drop `Depends(require_operator)`" σ carries no S2 signal**: journey 1's census already refuses it (A4). The leg is kept anyway as a security refusal.
  - **Waits:** bounded (poll 120 s, child 120 s).
- **I-1.**
  - **First RED, notice 1's recipients at 0 calls: CONFIRMED.** The claimed item is not in `_pending_items`.
  - **σ "claimed arm removed"** reddens I-1 and journey 4 stays green, so it has signal. The executed-arm σ reddens notice 2's count.
  - The `executed_strands == 1` equality is exact only on a campus with no older, dispatched item past lease + R (it is order-dependent inside the shared class). That is incidental, not a designed witness of B2.
  - The child's at-commit exit is 31, fixed by the apparatus (C20).
- **I-2.**
  - **First RED, the one-seal count at 0: CONFIRMED.** Before the build, worker A pauses at `release_deferred`'s first `queued→sending`. B drives tam and wren. A's compare-and-swap fails into `release_deferred`'s `EpochStale` handler. Both beats' `errors` are `{}`.
  - **σ** (per-row except removed) reddens the first assertion through step isolation → `_Partial`.
  - **"Wait until A has passed" and "release A when B's thread ends" name no bound** (A13).
- **I-3.**
  - **First RED, 404: CONFIRMED** (C22).
  - **σ "drop `n.state='approved'`"** reddens the control.
  - It **does not cover B3's class**.
- **What is missing.**
  - A control for the executed arm's predicate (B2).
  - The post-fence retry class (B3).
  - FM13 is called unwitnessable but is witnessable with the apparatus already borrowed (A5).
  - The never-twice guard assertions stay honest as guards with no σ: I found no one-hunk σ in the unit's own code that sends twice, because the notice compare-and-swap and the UNIQUE constraint hold.

## The instruments

| Instrument | Verdict |
|---|---|
| `test_migrations`, access matrix, RLS, tenant coherence | "not moved" is right: no relation, no migration. |
| `test_tenancy_guard` teeth (`:537-640`) | "must be satisfied" is right. Both teeth read module source for `assert_session_tenant(cur, tenant_id)` and per-statement tenant scoping. |
| `test_console_route_guard` | "derived, no exemption" is right. Its count is a floor (`> 25`), not a pin. |
| `test_suite_integrity` | **WRONG reading** (C21, A3). |
| `test_living_loop` organ list | "not moved under D2(A)" is right. At @276fde73 it lists `emergency_handoff` first. |
| Journey 4 leg ④ | Right (C18). |
| `test_terminal_organ` | Leases of 600 s are right (`:1508-1509`, `:1553-1554`). |
| `test_confession` | The reading is right (C19). |
| `test_archmap` | "moved: regenerate" is right. |
| `test_send_worker:343` | Still an `int` 1: right. |
| `test_send_deferral:316` | Unaffected: right. |
| **Not listed: journey 1 (E\*)** | A gated route leaves its sessionless census unmoved, and the census refuses W1's gate σ (A4). |
| **Not listed: `resume_send` callers** | 14 call lines in 5 test modules (`git grep -nE "resume_send\(" -- packages/spine/tests`). Unmoved under D3(A). |
| **Not listed: `"executed"` witnesses** | 14 lines in 6 modules (`git grep -nE '"executed"\)\|'"'"'executed'"'"'\)\|, "executed"\|"executed"\]' -- packages/spine/tests`). These move only if B1 is cured with `acknowledged`. |

## The forks

- **F-1 is REAL.**
  - Canon says "dead-letters VISIBLY on the §8.1 page list". The tree's law is that the machine never ends a named human's approved send, and the paging classes are his.
  - The options are complete.
  - Its first recommendation, (c), departs from canon's letter. The plan must say so (A14).
- **F-2 is REAL.** restore_reach says "NOT ruled", and journey 3's pin must move with any cure.
  - The options are complete.
  - (a) changes an E\* pin.
  - A10's two readers belong in it.
- **F-3 is REAL.** The words are his.
- **D1 is not a fork** if it is made single-winner (see Canon above).
- **Nothing else** the plan settles as engineering is his. A, R and N go to his weekly batch under SR-4.

## BLOCKING

**B1. D1's reset is not single-winner against the claimant it presumes dead, and the plan answers that case falsely.** The executed arm resets on a predicate read in one READ COMMITTED statement: notice `approved`, no delivery row, lease past by R. But a claimant that has already passed the fence is never fenced again. `run_send` reads the rail item only for its payload (`send.py:552-555`), and its dispatch transaction re-checks the notice, never the item (`send.py:650-668`). So with two live workers — the case §1.5 and I-2 both treat, in a tree whose own law says the one-process posture "is not a fence" (`worker.py:725` @9887e5b5 / `:727` @276fde73) — a claimant stalled for lease + R in the fence-to-commit window can be reset under it. So can one merely holding its dispatch transaction open, because the reaper's subqueries neither wait on nor see its uncommitted notice update and rows, and the reaper's UPDATE locks only the rail row; a forward jump of the database clock opens the same window. That claimant then wins `approved → dispatching` and sends. **Never-twice holds:** exactly one of it and any re-claimer wins that compare-and-swap, 0070's UNIQUE backs it, and the fence plays no part. **The recorded defect's other half re-opens** (`dispatch.py:1049-1056`). When the late claimant dispatches before a re-claim fences — or between a re-claim and its fence, whose failure `_release`s it — the item rests `pending` over a dispatched notice, so the rail says the send never executed. The next beat's drain re-offers it, and `claim_for_send` refuses it in `current_epoch` before any write (`dispatch.py:353-361`, `:722`). `attempt_count` never moves, and the plan's `refused` read (notice `approved` only) never lists it: a permanent, silent refusal in `dispatch.refused`, every beat. §1.5's "a late claimant after a reap hits :773 or the fence" is true only of a `claimed` claimant. The plan must choose, and the choice is not the maker's. (i) Make the dispatch single-winner with the reset. One way: the dispatch transaction first locks and re-checks its own claim (`SELECT … FROM spine.outbox WHERE … AND state='executed' AND claimant=%s FOR UPDATE`), and the reaper locks the item and re-reads the notice and rows in a later statement; this moves no incumbent assertion. Another: the dispatch transaction moves the item to canon's `acknowledged` under its claimant; that makes `executed` mean exactly "fenced, not dispatched", but it moves journey 4's `[(item, "executed")]` (`:438`, E\*), a checker change. (ii) Accept the residual in writing: correct §1.5 and §2, and make the read show a `pending` item whose notice has left `approved`. (iii) Take D1's second option. Whichever is chosen, its failure mode must be written and witnessed.

**B2. The executed arm's guard has no written failure mode and no witness — and it is the only thing between the reaper and every notice ever sent.** Nothing writes `acknowledged` (C7), so every dispatched notice's item rests `executed` with a lease that expired 60 s after its claim. On any campus older than lease + R, the executed arm's candidate set is therefore every past send, and only its two legs spare them. FM1–FM13 do not name "the reset takes an item whose notice has left `approved`", which is the very defect `dispatch.py:1049-1056` records. No σ of either leg reddens W1, I-1, I-2 or I-3 by design:
- W1's item never passes lease + R before its last beat.
- I-1's two items are both strands.
- I-2's item has rows and has not passed lease + R when it beats.
- I-3's items are `pending`.
- A mass reset would surface only by the accident of method order inside the shared campus, because a reset item's re-claim refuses into `refused`, never `errors`.

By code, the rows leg is subsumed by the notice leg (C4), so the notice leg is load-bearing. Its distinct cases are zero-row notices that left `approved`: a strand withdrawn, rejected or retouched after its fence, and a dispatched notice with an empty signed audience, if one can be approved (not established). "Lease-predicate removal is refused by journey 4" is true of the claimed arm only. The executed arm's lease-plus-grace leg is also unwitnessed, and removing it widens B1's window to every post-fence moment. The plan must write the failure mode and give it controls. For example, I-1 gains a strand the console withdraws before the wait: it must stay `executed` with `attempt_count` unchanged, and σ "drop `n.state='approved'`" must turn it red. It also gains a dispatched notice whose item has passed lease + R: that item must stay `executed`, and σ "drop both legs" must turn it red. The plan must also declare the subsumed leg, in the tree's own convention (`dispatch.py:861-872`).

**B3. The `refused` read cannot show the retry loop that D1 itself creates.** Under D1, a deterministic refusal after the fence no longer strands once: the count belt (`send.py:587-592`), a missing snapshot (`:570-574`), or a campus without a clock (`:633-638`). Every lease + R, the reaper resets the item (`attempt_count + 1`), the same `_dispatch` call re-claims and re-fences it, and `run_send` refuses again. Between beats the item rests `executed`. So the read's `pending`/`claimed` scope (§1.4) never lists it, however high `attempt_count` climbs, and I-3 exercises only fence refusals, whose items rest `pending`. That is FM11's harm — "retries forever and no human is shown it" — re-created by D1's route, invisible to the unit's own remedy, and unwitnessed. The cure is small, but the plan must carry it. `refused` must include `executed` items whose notice is still `approved` and whose `attempt_count >= N`. A witness must cycle one post-fence refusal N times — by real waits of N × (lease + R), or by the tree's aging-by-SQL precedent (`test_send_worker.py:340-343`) applied to `lease_expires_at`, which has no trigger — with σ "drop `executed` from the read's rail states" turning it red.

## Advisory

- **A1. "Four independent mechanisms" is not the right account of never-twice.**
  - Name which mechanism holds which case: fence / notice compare-and-swap + 0070 UNIQUE + no-delete / row compare-and-swap / 0089.
  - That gives D9's bypass door the right list to attack.
- **A2. A revocation before a re-claim makes a new send possible, and §2 does not name it.**
  - `current_epoch` pins the live-token list (`dispatch.py:362-366`). The fence refuses only when that list moves between claim and wire. The all-revoked refusal exists only in `verify_hold_epoch` (`:580-594`).
  - So a B3 strand whose case token is revoked after its first fence is re-claimed with an empty pinned list, and flies. Today it strands.
  - The same hole already exists for any `pending` item.
  - Nothing in production writes `revoked_at` (`git grep -nE "SET revoked_at|revoked_at *=" -- packages db/migrations` → none).
  - Name it in §2, or carry the hold-epoch revocation leg into the executed arm.
- **A3. test_suite_integrity reads the class's own AST (C21).**
  - Tell the maker to keep `DSN`, `TENANT` and `.connect(` out of the class body, following journey 4's idiom.
- **A4. W1's 401 leg carries no S2 signal for the gate σ.**
  - Journey 1's census (`:178-190`, `:512`) and `test_console_route_guard` both refuse that σ.
  - Keep the leg as a carved-out security refusal, but do not count its σ.
- **A5. FM13 can be witnessed.**
  - A `before_statement` hook that raises on the reaper's statement (`CutCCursor.execute`, `test_governed_handoff_races.py:286-291`) is Cut C's own lawful fault.
  - Assert that the drain and release still ran, and that `errors["dispatch"]` carries the sentence beside `recovered`.
- **A6. Anchors to correct before a maker reads them.**
  - `dispatch.py:531-541` → `:551-556`.
  - `:365-373` → `:353-361`, and "claimed and refused" → never claimed.
  - B5's `:1000-1015` → `:988-1005`.
  - `resume_send`'s head: `:1095` → `:1096`.
  - @C `:1730` → `:1731`.
  - Checkout C is now at `53fe9844`, and W2 is now `276fde73`.
- **A7. The prose the maker rewrites needs its required content.**
  - Affected: `worker.py:196-206`, `send.py:51-63` and `:79-85`, `dispatch.py:53-76` and `:209`.
  - The plan says what to strike, not what must survive. These facts stay true and must survive:
    - nothing is dead-lettered for failing;
    - nothing pages;
    - there is no screen;
    - an ambiguous person is never resent to and never tasked.
  - `dispatch.py:1049-1056` ("`executed → pending` is not in it") becomes false when the reaper lands, and it is missing from §4's list.
- **A8. "dead-letter" names a state the read never contains.**
  - `/api/console/dead-letter` and `dead_letter_read.py` list `pending`/`claimed` items that are retried every beat, plus `outcome_ambiguous` rows. The unit writes no `dead_letter` (F-1).
  - The console's existing dead-letter reader is `/quarantine` (`console_api.py:690-691`, C4-3).
  - A name that implies an ending the machine did not make is the "implies more" failure. Choose a neutral name.
- **A9. D7's scope removes people from the only list when their notice ends.**
  - `unknown` covers only `dispatching`/`notice_active` notices. A resolve or an expiry drops those people from the list while they are still unknown and untasked.
  - State this in the read's contract, or take D7's second option.
- **A10. Two readers whose answers move are missing from §3. Both belong with F-2.**
  - `confession_reach`: `sending` reads `pending`, and `outcome_ambiguous` reads `unknown` (`confession.py:1433`, `:1592-1595`). The sweep turns a stranded harmed person from `pending` to `unknown`; both are ratified words.
  - Correction holds: they put an ambiguous-only harmed person under `unreached`, whose own comment says "the clock is running" (`correction.py:470-471`). That is false for them. The card stays held, which is the safe direction, but the word promises a clock that will never run.
- **A11. `release_deferred`'s escape falls outside the `_Partial` promise.**
  - It catches only `EpochStale` (`send.py:1198`). A seal refusal from `_drive_queued` (`:884-915`) escapes `_dispatch` whole, and that beat then carries neither `recovered` nor the drain report.
  - This is pre-existing. Say so in §1.2, or isolate per notice.
- **A12. Strand 3's cost is understated, which strengthens the case.**
  - An expired `dispatching` notice seals `delivery.release_refused` every beat, forever (`send.py:1170-1180`, `:1229-1231`).
  - D2's activation caps it at one.
- **A13. Wall-clock and bounds.**
  - The plan's own estimates put about 270 s of real waits (80 + 105 + 70 + 15) into one module, unmeasured.
  - Every wait needs its bound named, the way `_until(predicate, bound, what)` does. I-2's two waits have none.
  - Where end-to-end fidelity is not the point, the plan may rule on aging by SQL, which the tree already does (`test_send_worker.py:340-343`, `test_send_deferral.py:311-314`).
- **A14. F-1 (c) departs from canon's letter.**
  - Canon is `ARCHITECTURE.md:909-911`. Option (b) is the letter. Option (a) — this unit — neither dead-letters nor reaches the §8.1 page list.
  - Say so in the fork.
- **A15. The claimant is a PID.**
  - It is `spine.worker:{os.getpid()}` (`worker.py:1647` @9887e5b5 / `:1668` @276fde73), so it collides across containers that run the worker as the same PID.
  - Never-twice still holds, through the fence's `state='claimed'` and the notice compare-and-swap. But §1.5's two-worker reasoning must not lean on the claimant string.

## On the orchestrator's provisional answers

- **D1 — not as written.**
  - The reading is right: crash-replay through full re-validation is what canon asks at this boundary.
  - The mechanism is wrong: it is not single-winner (B1), its guard is unwitnessed (B2), and it creates a loop the read cannot see (B3).
  - I would take FIRST only in B1's form (i), with B2's and B3's witnesses. Otherwise, SECOND.
- **D2 — agree, FIRST.** Record the costs: no recovery without an SMS seam, or with the Cut C fake in the seam; and A11.
- **D3 — agree, FIRST.**
  - `resume_send` should stay. It has 14 test call lines in 5 modules (command in the instruments table), and `verify_hold_epoch` names it as a door (`dispatch.py:465-468`).
  - Deleting it would be a checker change that gains nothing.
  - Correct its docstring: it is the single-notice library door, not the worker's recovery.
- **D4 — agree, FIRST.** Say that ruling 72's "in the row" is read as the register's row. The tree's precedent for person-timing values is typed `send_policy` rows (restore_reach's `_TIMEOUT_ROW`).
- **D5 — agree, SECOND.**
  - I found no reason the witnesses cannot live at the end of journey 4's module, given A3 and an importable child main.
  - It moves no module between shards: the partition is by module (`statespec_shards.py:268-282`).
- **D6 — agree.**
- **D7 — FIRST only with B3's widening and A9's statement.** Otherwise, SECOND.
- **D8 — yes.**
- **D9 — yes.** Charge the bypass door explicitly with B1's interleavings and A1's list.

## Could not verify

- **Nothing was run.** Every behaviour I report is from reading.
  - B1 rests on PostgreSQL's READ COMMITTED semantics: plain subqueries neither wait on nor see another transaction's uncommitted writes, and the UPDATE locks only its own target row. This is reasoned, not driven.
- Whether a notice with an empty signed audience can be approved and dispatched. Not established.
- The plan's figure of 36 modules reshuffled. Not re-derived; it is moot under D5 SECOND.
- Runtimes and shard wall-clock.
- psycopg's `_exec_command` path for autocommit BEGIN/COMMIT. Not re-measured.
- Whether W2 at `276fde73` has had its full oracle and acceptances run (PR-126 (2)). Not observed. Maker 4686's `1be34465` is not in W2.
- W2 moved mid-run. My early `worker.py` reads were at `9887e5b5`; every `worker.py` line I cite is re-anchored at both tips.
- DOCKET-2026-09-26: I read only its tail.
- Journey 1 reddening under the gate σ: by reading its equality assertion, not by running it.
- Which of the 14 `"executed"` assertions follow a full `run_send`. Relevant only to B1's `acknowledged` option; not read.

REFUSED
