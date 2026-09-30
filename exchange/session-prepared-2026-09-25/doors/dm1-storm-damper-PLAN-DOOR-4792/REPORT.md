*Saved by the orchestrator from door 4792's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4792 — PLAN door on DM-1, canon's B-13 storm damper (investigator 4769's plan)

## Basis
- **Who I am.** I am door 4792, a PLAN door running as Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined, at extra-high.
- **Independence.** I made none of what I judge. I did not write the plan, its brief, the SMS-1 or TH-1 plans, or any witness or build. I cure nothing and dispatch nothing.
- **Clock.** Start `Thu Oct 1 02:57:35 IST 2026`; closure `Thu Oct 1 03:19:27 IST 2026` (both from `date`).
- **Tips.**
  - r17 = `d3c31be4c45adb9e415cb00cef0437f7988480dd`, in my own detached worktree `<S>/4792/wt`, made from W2 and since removed.
  - `main` = `85434a0e40a8baea4ca094a29e73f407a55e47ff`, read with `git show`/`git diff`.
  - C was read at `558a8130d`. It moved to `7ade9f17d` during my run. Over my inputs that move adds only PS-12…PS-15 to `PROVISIONAL_SETTINGS.md` and BATCH 18 (rulings 189–192) to `RULINGS_2026-09-30.md`. None of those touches DM-1.
- **The plan judged.** `…/dm1-storm-damper-PLAN-INV-4769/PLAN.md`, sha256 `fde0ebcb83511ab0ff3c6e9c8a0680bd483169ca7c5c4eb648596f889be9d07c`. `wc -l` gives **564**; the unit brief says 562.
- **Read whole.** The standing door brief; my unit brief; investigator 4769's brief; the plan; `TESTING_DOCTRINE.md`; `THE_HANDOFF.md` §8.
- **Read in part.** STANDING_AUTHORITY rules 28/36/38. The SMS-1 plan (whole). TH-1's plan passages on card-free coverage. `PROVISIONAL_SETTINGS.md` (whole). Rulings 69, 72, 147, 161–188.
- **Code read against the plan's claims.** `ARCHITECTURE.md` :815-875, :1052-1057, :1414-1450, :1565-1583, :1998-2013; `DECISIONS.md:1044-1050`; `fix_plan.md:8644-8652`. Every product and test line the plan cites that my findings rest on, listed in the findings below.
- **What I ran.**
  - Two measurements, each in my container `spine-intake-test-pg-4792` (port 10293), one after the other. Each is a scratch script in `<S>/4792/`, never committed. Neither edits a product byte.
  - `git grep`/`sed` reads.
  - One Python partition computation (imported `evals/statespec_shards.discover/partition`; `main()` never run).
  - No network, no `gh`, no push, no stash, no `cd`, no `pkill`, no `acceptance_` method.

## Findings by charge

**Standing plan-door check: the plan's citations against the bytes.** Every citation I checked is true at r17, and at `main` where the plan says so. Checked:
- **Canon and records.** B-13 at `ARCHITECTURE.md:854-872`; §8.1 at `:2003`/`:2009`; `:820`, `:1055`, `:1419`, `:1569`; `DECISIONS.md:1047`; ruling 4 at `fix_plan.md:8647-8651` (8647 at `main` too).
- **`restore_reach.py`.** `_REACHED:227`, `_TIMEOUT_ROW:234`, `_CLOSED:262-265`, `_policy:328-354`, `:467`, `:563`, `:566`, `:722-726`, `:755-797`.
- **`send.py`.** `_ACCEPT_STATE:153`, `_move:214-251`, `record_dlr:1626/:1683`.
- **`paging.py`.** `:86-246`, arm 3 `:170-199`, `_page:249-294`.
- **Migrations.** 0120 `:108-121`; 0121 `:28-31`; 0127 `:1877-1899` and `eh_page_guard:1428-1466`, which passes other page kinds.
- **The worker.** Organ order at `worker.py:1762-1839`, pinned by `test_living_loop.py:1287-1307`.
- **Instruments.** Anchors 106/64 (`test_migrations.py:1729-1737`); access-matrix 85 (`:253`); kept-forever pair (`test_schema_immutability.py:465`); `test_governed_handoff.py:3168`/`:3187` are the only whole-dict literals over `sweep_pages`.
- **Web.** `lexicon.ts:191-192`, `Dispatch.tsx:653`, `Ledger.tsx:363`, `Escalations.test.tsx:209`.
- **Other.** `apply_harness.py:881-890`; `model.py:754`.
- **The re-run grep.** 15 hits at `85434a0e` and 15 at `d3c31be4`. No detector exists.
- **The partition.** Re-measured: 153 modules in shards `[26,26,26,25,25,25]`. `test_receipts_dark` lands in shard 6 and moves 46 modules; `test_the_receipts_go_dark` lands in shard 3 and moves 13.
- **Two statements that are false:** §9's "latent defect" (A11) and §3's "after hours one per escalation task" (A9).

**Charge 1 — canon's words against the design.**
- **"One operator incident per receipts brownout."**
  - Implemented at the `(campus, channel)` grain, the only grain a tenant-scoped reader can read (D-1).
  - Two unique indexes, `ON CONFLICT` and a compare-and-swap close give exactly one incident and one `degrade.entered` per silence. By reading, the design is sound.
- **"Held only while receipts are dark, never when submits fail."**
  - `failed` rows are never counted and never held (§1.1, §2).
  - Only `dispatched` rows accepted after the last receipt count.
- **"One page per cluster."** One `receipt_incident` page, held to once by `page_one_per_subject` (0120:121).
- **"The cohort attached."**
  - Present only with the hold (the held people) or with D-5's task→incident link.
  - Under the default the plan does not say which (A1).
  - Canon's "genuine per-recipient last-inch work spawns as the cohort is worked down" (plan :64) is released by machine events, not worked down by a human. That departure is unnamed (A9).
- **The trip, prototyped against the plan's own §1.1 SQL** (read-only, measurement):
  - no receipt ever on the channel → `receipt history=False dark_lapses=0 trips(N=10)=False`;
  - a receipt 60 min back and 10 silent lapses since → `dark_lapses=10 trips=True`;
  - the last receipt 20 min back → `dark_lapses=0 trips=False`.
- **A channel that has never produced a receipt** (the fictional running process; any new campus; a status route misconfigured at activation) never trips. Every lapse then tasks and pages exactly as ruling 4 has it, with no incident. That is the safe direction for a person, but it leaves the likeliest real brownout unexplained (A6).
- **A trickle of straggler receipts** keeps `t_last` fresh, so a partial brownout never trips. The ceiling is not named (A7).

**Charge 2 — the default (no hold), driven.**
- **Fixture.** 10 SMS-only rows, `dispatched`, accepted 31 minutes ago, 3 of the people declared high-need. Run through the incumbent r17 `worker._sweep` and `sweep_pages`. Verbatim:
  - `last_inch organ: {'opened': 10, 'standing': 0, 'refused': 0}`
  - `page organ, business hours: {… 'high_need_pages': 3, 'reason': 'window_open'}`
  - `page organ, after hours (next beat): {… 'high_need_pages': 0}`
  - `open tasks by high_need: [(False, 7), (True, 3)]`
  - `pages by subject_kind: [('restore_reach_high_need', 3)]`
- **So the default is the storm plus one.** H any-hour pages plus the incident page, and every task.
- **It is the lawful default.** Every hold option collides with ruling 4's "restore-reach task opens IMMEDIATELY at timeout" as well as its paging clause, so without his word nothing may be held. The added page is canon's own §8.1 trigger.
- **It is not the damper ruling 161's option promised** before real SMS (A5).
- **The storm's true size under R5** is every high-need person, plus ordinary people with no other live channel. Ordinary people with a staggered email leg are not tasked at the SMS lapse (A9).

**Charge 3 — the incident record.**
- **Migration.** Tenancy: a composite FK; RLS ENABLE+FORCE; `tenant_isolation`; its own append-only function with ENABLE ALWAYS row and statement triggers. Sound. INSERT is unguarded (A14).
- **`degrade.entered/exited`** are in the closed literal set (`0002:95-96`) and are admitted card-free with `scope` (0127:1877-1893). Driven: the plan's exact payload staged and folded clean — `folded degrade rows: [('degrade.entered', True)]`, `quarantined rows: 0`.
- **The ledger** shows it on no card: `console/ledger.py:239` filters a card's rows by card_id (A15).
- **The export** carries it in the whole chain. Driven: the same card's export went from GREEN to RED.
  - Before the seal:
    - verify_export `ok=True`;
    - published CLI `rc=0`, `GREEN: 1 anchored card(s); all 3 events covered … (head pinned and reached)`.
  - After one seal:
    - verify_export `ok=False layer=coverage`, `event seq 4 (card None) is covered by no verified checkpoint`;
    - CLI `rc=1`, `RED [coverage]: event seq 4 rides under no verified checkpoint`.
- **Idempotency across beats and the exit on return:**
  - The design is sound for the default.
  - `t_last` rests on an unguarded invariant (A13). I read every writer at r17: `send.py:217/990/1209/1729`, `lifecycle.py:307`; `app.py:1214` does not touch `updated_at`. By that reading the invariant is true today.
  - With the hold, the exit is not bounded when the detector fails (**B1**).

**Charge 4 — the provisional numbers.**
- **The derivation holds.** 0.5^10 = 1/1024 < 1/1000. The 15 minutes is B-14's seed (`ARCHITECTURE.md:820`). `max_hold` 30 equals the ratified SMS 30, giving "at most window + 30 + one beat". The plan says each is entered in `exchange/PROVISIONAL_SETTINGS.md`.
- **The register already exists** (created under ruling 188). PS-9 lists "storm N = 10 and a 30-minute hold (DM-1 plan)" but omits `settle_minutes = 15` (A10).

**Charge 5 — the surface and its words.**
- **Derivation.** The incident block is derived from existing atoms. `.esc.high` is amber, which `test_console_design.py:942-992` guards. It carries the ruling-147 mark on the `Ledger.tsx:363` precedent, and a design door is named.
- **No lexicon key moves.** Confirmed: `test_console_lexicon.REGISTRIES` names neither `pages.subject_kind` nor any new column.
- **Two draft sentences would be false under the default,** and one count is undefined (A3).

**Charge 6 — sequencing.**
- **TH-1 before DM-1 is confirmed by driving** (charge 3). By reading only (`worker.py:1431-1432`, plus TH-1's planner's own drive), the terminal organ then holds every card.
- **SMS-1 → U5 → TH-1 → DM-1 → U6 → activation** stands. DM-1 is not owed before rulings 167 or 168, by reading: one row cannot reach N, and the freshness floor involves no receipts.
- **Ruling 182** changes the plan's §2 and the program's sequencing, not DM-1's bytes (A4).

**Charge 7 — witnesses, seconds, instruments, forks, makers.**
- **Witnesses.** The predicted first reds are plausible:
  - E-1: `[] != ['sms']` at ④. The damper row is absent on the base, so the fixture's UPDATE is a no-op.
  - Every table-reading isolated witness: `UndefinedTable`.
  - E-1's cohort shape and its hold assertions need specifying (A2).
  - The web build goes red at the witness commit (A12).
- **Seconds.** About 95–110 s for E-1 plus about 30 s, in shard 6, which already holds `test_governed_handoff`, `test_paging` and `test_walked_reach`. That shard's 30-minute wait is an `acceptance_` method and does not run in the oracle.
- **Instruments.**
  - The anchors +2/+1, `ALLOWED_WEAKENINGS` and `KNOWN_WIDENINGS` are correct in shape.
  - The send_policy question is already answered by the bytes (A12).
  - `test_rls_probe` covers every column type and drops CHECKs and FKs while probing.
  - No bound file, sealed path or canon file is touched.
- **Forks.** Nothing of the founder's is resolved by the plan. Under ruling 188 the forks need more before they reach him (A9).
- **Can makers build asking nothing?** Not yet: DM-1a is not spelled out (A1, A2).

## What a person sees
- **The on-call.**
  - After SMS-1, a brownout pages once per high-need person at any hour (3 of 10 in my drive). Ordinary people are tasked, not paged.
  - DM-1a adds one `receipt_incident` page, shown raw in the machine voice on Dispatch, for 1 + H in total.
  - Under the hold, it depends on F-3.
- **The operator.** Under DM-1a:
  - An incident block marked "DRAFT, not locked" above tasks that open exactly as today. The calm is suppressed while an incident is open.
  - As drafted, the block would say "Each has a last-inch task below" when ordinary people with a live email leg have no task, and "{N} held" when no one is held (A3).
- **A recipient.** Nothing changes under DM-1a. Under the hold, the human comes later, and a harmed person owed a correction would be held like anyone ordinary (A8).
- **A texter in danger.** DM-1 touches no emergency path. But ruling 182's automatic ladder waits on a carrier receipt that a brownout never delivers (A4).
- **The verifier.** Before TH-1, one incident seal turns every card export on the campus RED [coverage] (driven). After TH-1, it is covered by the head checkpoint, by TH-1's plan.
- **The maintainer.** Beat counts only.

## BLOCKING
**B1. As designed, the hold (§1.4) becomes unbounded whenever the detector fails, and the plan's own failure analysis says the opposite.**
- **The predicate.** HELD (plan :230) is `… i.closed_at IS NULL AND d.accepted_at > i.dark_since`. It has no time term. The bound (`hold_expired`) and the settle close exist only as the detector's close step (§1.3 step 4; §1.6).
- **The failure.** Suppose the detector raises on every beat after an incident has opened. Causes include:
  - the `receipts_dark_damper` row being deleted — send_policy's DELETE guard covers only the kill switch (0083);
  - a refused `degrade.exited` staging;
  - a lock or statement timeout;
  - a failure on the other channel, if the per-channel loop is not isolated (the plan does not say).

  Then the incident is never closed. `_sweep` still runs the opener (plan :221), and HELD keeps every held person untasked with no end.
- **What that falsifies.**
  - "A broken detector never blocks the last inch" (:221).
  - The failure-table row "The database refuses (a CHECK or trigger) | `_Partial`; tasks still open" (:266).
  - §2's "may not hold … anyone past the bound he rules" (:288).
  - Under option A this reaches high-need people too.
- **Why it blocks now.** D-13 (:468) lets the hold be built "in one unit and one migration" from this plan if he answers F-3/F-4 first. The rulings are being batched to him now.
- **Evidence.** By reading the plan's own predicate text. There is nothing to drive: the SQL carries no bound term.
- **Cure (an errata, not a re-plan).**
  - Put the bound inside HELD itself: `AND i.opened_at + make_interval(mins => <max_hold>) > now()`, read in `derive_unreached`'s own policy read. The settle wait likewise, if it is to hold.
  - Isolate the per-channel transactions.
  - Correct :221 and :266.
  - Add a witness σ: with the detector made to raise, a held person past the bound is tasked on the next beat.
- **Scope.** DM-1a (§1.8) is unaffected and otherwise buildable with the advisories below.

## Advisory
- **A1. DM-1a is not spelled out, so its makers would have to ask.**
  - §1.2's typed arm requires `max_hold_minutes > 0` (:199) and `close_reason` admits `hold_expired` (:184). §1.8 and D-13 keep `max_hold` out of DM-1a. Cure: state DM-1a's exact arm and its `close_reason` vocabulary; adding a word later is a `KNOWN_WIDENINGS` move.
  - §1.8 says "Do not build 1.4" (:277), yet §4 (:348) and D-5 build the task→incident link that 1.4 defines. The hand's D-5 first says build it; say so for DM-1a.
  - Spell E-1's DM-1a assertions. Assertion 6 is hold-only. Assertion 8's tasks open at ④, not ⑥.
  - The block cannot sit "at the top of `.esccard`" in W-10's case, because `.esccard` renders only when `escalations.length > 0` (`Escalations.tsx:479-486`). Name the placement.
- **A2. E-1's cohort must be SMS-only (no email contact), or say what it asserts.**
  - `prepare_living_campus` seeds SMS and email for every member (`test_living_loop.py:453-473`).
  - R5's ordinary leg is `bool_and` over channels, and the cascade holds the email leg 15 minutes, so in a 61-second test no ordinary person is ever tasked. The hold's ordinary-leg σ ("drop HELD from the ordinary leg") therefore cannot turn E-1 red.
  - Assertion 5 ("the calm is absent", :416) is web-only; W-10 carries it, not the Python E-1.
- **A3. Two draft sentences are false under the default, and one number is undefined.**
  - The no-hold "why", "Each has a last-inch task below" (:337), is false for ordinary people whose email window is still open (R5).
  - The meta "{N} held" (:338) is false when nothing is held.
  - "{N} people's windows" counts rows, not people (dark lapses are per row). Define N or count people.
  - Cure: correct the drafts before they reach the design door or him.
- **A4. Ruling 182 (after the plan) changes §2 and the program, not DM-1's bytes.**
  - The texter's automatic ladder is keyed on the carrier receipt for the redirect reply, so a receipts brownout itself stalls every texter's automatic ladder; the human attempt remains the first rung.
  - DM-1's open incident is the evidence that the receipt will not come.
  - Add to §2: the machine may never hold, delay or suppress an emergency episode, its ladder or its page.
  - Tell the texter-ladder planner to read DM-1's incident and share one receipt signal.
  - Carry "equal protection during a receipts brownout" to him as a fork, since ruling 182 is silent on it.
  - The records overload "EM-4". `PROGRAM-PHASE-1.md:358` uses it for SEC-5's issuance limit; the hand's reading of 182 uses it for the texter ladder. Rename one.
- **A5. DM-1a is not the "storm damper" ruling 161's selected option promised before real SMS.**
  - The records, the activation sheet and the ledger words must not say it is. D-11's draft "held persons per F-3/F-4 — witnessed end to end" overclaims for DM-1a.
  - Activation waits for F-3/F-4 and DM-1b, or he is told plainly that only an explainer exists.
  - Under DM-1a, canon's "does NOT fan out one task per recipient" is still untrue of the build.
- **A6. The "never started" channel stays inert.**
  - Covers the activation day, and a status route misconfigured from the start, which is the likeliest real brownout.
  - For DM-1a, where there is no hold, consider opening the explanatory incident on no receipt history as well. The hold must still require history.
  - Or put "one carrier receipt observed on the campus's channel" on his activation sheet.
- **A7. Name the partial-brownout ceiling in §1.1 as a `ponytail:` comment.**
  - One straggler receipt per window keeps `t_last` fresh, so a degraded but not fully dark carrier never trips.
  - D-2's windowed ratio is the upgrade path.
- **A8. Name harmed persons in F-3.**
  - A person owed a `harm_correction` is ordinary for the clock (the R5 note in `restore_reach.py:182-190`), so the hold would hold them.
  - `correction.py::_reach_holds` would then label them "unreached — a channel still live: the clock is running" (:476), which is not what is happening.
- **A9. The forks, before they reach him (ruling 188, SR-13).**
  - F-3 and F-4 must name the ambitious road and state each option's cost.
  - Give F-3 the storm's true size: every high-need person, plus ordinary people with no other live channel. §3's "after hours one per escalation task" (:302) is not what a brownout does: the drive paged 0 more after hours.
  - D-6 (page hours) went to him as RA-1 F-5 by precedent. Ask him, or name it as presumed.
  - Ruling 175's reading makes a new ledger row's metadata his word, so D-11 is his.
  - Name canon's "spawns as the cohort is worked down" in the canon-prose draft.
- **A10. The provisional register.**
  - `exchange/PROVISIONAL_SETTINGS.md` exists now; the plan's "no such file exists" was true when written.
  - DM-1a sets `min_cohort = 10` and `settle_minutes = 15`; each needs its own row at build (SR-13(3)). PS-9 omits the 15.
  - `max_hold` enters only with DM-1b.
- **A11. §9's "latent defect" (:551) is not a defect.**
  - `send_policy.policy_key` is the PRIMARY KEY (0067:23), and `send_policy_bump` moves `version` in place (0068:33-46). A second version row cannot exist.
  - Strike it so no maker "fixes" `_policy`. The damper read's `ORDER BY version DESC LIMIT 1` is harmless.
- **A12. Two instrument notes the bytes already settle.**
  - `test_migrations.py:1386-1392` excludes send_policy's typed-value arms from `_COLUMN_VOCABULARY`, so no `KNOWN_WIDENINGS` line is owed (:549).
  - `web` builds with `tsc -b` over `src`, tests included. The witness commit's `incidents` fixtures under `satisfies OpenEscalations` will fail `npm run build` until the builder adds the type. Name that red.
- **A13. `t_last` rests on an unguarded invariant.**
  - The invariant: no writer moves `updated_at` on a `dlr:` row except a receipt. True at r17 by reading.
  - A future writer would move `t_last` silently. Under the hold, a moved `t_last` after `hold_expired` opens a second incident for the same silence.
  - Cure: pin it with a σ, or key on the sealed receipt moment.
- **A14. `receipt_incidents` INSERT is unguarded.**
  - `opened_at`, `receipts_returned_at` and `closed_at` can be supplied at birth.
  - Consider pinning `opened_at := now()` and NULL lifecycle columns at INSERT (0127's `eh_page_guard` sets `sent_at := transaction_timestamp()`), and say how W-5 and W-6 seat rows then.
- **A15. §3 should say the incident is on no card's ledger** (`console/ledger.py:239`). Its only human surfaces are the escalations block and the Dispatch page.
- **A16. E-1's lowered ratified window and real 61-second wait (D-8) conflict with SMS-1.**
  - SMS-1's §2 says "…change the ratified 30- or 60-minute windows. Tests seat rows instead", and its D-6 recommends against a real wait.
  - The orchestrator reconciles the two, and names the roughly +61 s on shard 6.

## Could not verify
- **The terminal organ.** That it holds every card on a campus with a card-free seal: by reading `worker.py:1431-1432` and TH-1's planner's drive only. I drove the export and both verifiers, not the organ.
- **Unlanded bytes.** SMS-1's (`FakeWire.report`, `record_dlr(channel=, wire=)`), U5's and TH-1's. Whether TH-1's head checkpoint covers `degrade.*` and card-free `page.*` exactly as the plan assumes.
- **Seconds and shard walls.** The plan's seconds (estimates) and the shard walls at DM-1's real base.
- **Incumbent tests.** Whether any incumbent seats 10 or more silent lapses after a receipt and would trip the detector.
- **Web guards.** `test_console_design`'s full rules against the new DOM, beyond the amber and `.esc` rule I read, and `test_console_escalations`' shape assertions.
- **The design door's verdict** (ruling 147).
- **The texter ladder's design** (unplanned).
- **Real-world inputs.** Real carriers' DLR fidelity and latency.

## Closure
- **Container.** `spine-intake-test-pg-4792` removed with its volume (`docker rm -f -v`, rc 0). `docker ps -a --filter name=spine-intake-test-pg-4792` counts 0. No other agent's container was touched.
- **Worktree.** `<S>/4792/wt` was clean (`git status --porcelain --ignored` printed nothing but caches). It was removed with `git worktree remove --force` (rc 0); `worktree list | grep -c scratchpad/4792` gives 0.
- **Scratch.** `<S>/4792/` holds my two measurement scripts, `coverage_probe.py` and `storm_probe.py`. They were never committed and are nothing else.
- **Processes and other trees.** No process of mine is running. Nothing was written in W2, C, any maker's tree or any canon file. No walled path was opened; the data is fictional.
- **The harness refused nothing.**

REFUSED
