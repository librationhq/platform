*Saved by the orchestrator from door 4824's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4824 — the PLAN door on TL-1, the texter's emergency ladder (investigator 4810's PLAN, ruling 182)

## Basis
- **Who I am.** I am DOOR 4824, running on Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high; I ran as defined. I made none of what I judge: not the plan, not EM-1, EM-2 or SMS-1, no witness, no build. I spawned no agent.
- **Tips I read.**
  - r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`, in my own detached worktree made from W2 and since removed.
  - EM-2 `origin/claude/em2-reserved-word-build-4759` @ `3d383b9d43ab3f3ad0690b067d417c87a91e1e56` and EM-1 `claude/em1-texted-end-build-4788` @ `df4ffa79156141c0b372c72d45c60e870410e0fd`, read through `git -C W2 show/diff`.
  - `origin/main` resolves to `e1273607…`. I did not re-derive that its product tree equals r17's.
  - Records checkout C read at HEAD `41d84ca7b`, read-only.
- **Read whole.** My unit brief; the standing door brief; investigator 4810's brief; the standing plan brief; the PLAN (all 655 lines); `exchange/TESTING_DOCTRINE.md`; DM-1's `DECISIONS-AFTER-ERRATA-1.md`.
- **Read in part, by span.**
  - In the product tree: `THE_HANDOFF.md` §2, §3 and §8 (§4.7 not read: it is the records door's); `STANDING_AUTHORITY.md` :51-220.
  - Rulings 122–129, 147, 161, 181–189 in C's `RULINGS_2026-09-30.md`.
  - The adapters' PLAN-V2 :140-250, :356, :680-683, and errata E1 (:54-121). R-0 §1 (:68-178). SMS-1 errata :60-170.
  - DM-1 errata :296, :537-539, :560-589. Contract 4650 at the lines I grepped (:15, :37, :55, :110, :193, :195).
  - 0127 at :1-500, :686-1229 and :1329-1919. `handoff.py` :55-66, :209-231 and :600-1553. `handoff_fake.py` :20-160.
  - `send.py` :150-185 and :1505-1700. `app.py` :230-284, :410-520 and :700-832. `paging.py` and `worker.py` at the plan's lines.
  - 0128 :40-182. `test_migrations` :1300-1440 and :1690-1745. `test_tenant_coherence` :255-400. `apply_harness` at the plan's lines.
  - `test_governed_handoff` fixtures; `test_overlay_release` :1-60 and :255-553; `db_util.py` whole.
  - `ARCHITECTURE.md` :843, :873-875, :1353-1396 and :1478-1482. Journey 1 at `df4ffa79` :88-114.
- **What I ran.**
  - `git` reads and greps (walled paths excluded).
  - One read-only import of `statespec_shards.partition` from `<S>/4824/shard.py`.
  - One container, `spine-intake-test-pg-4824` (port 10325), started by `db_util.start_db` for three runs of my prototype `<S>/4824/proto_tl1.py`. Run 1 errored in my own script on a psycopg placeholder before any prototype SQL. Runs 2 and 3 printed `Ran 1 test in 40.476s OK` and `Ran 1 test in 38.642s OK`.
  - No network, no `gh`, no push, no stash, no `cd`, no `&`, no `pkill`.
- **Clock (`date`, this machine).** Start Thu Oct 1 07:40:14 IST 2026 (02:10:14 UTC); end 08:01:41 IST (02:31:41 UTC).

**The prototype, said exactly.**
- **What it built** (measurement only, never a witness), on r17 migrations in my container:
  - the plan's `spine.texter_replies`, with its RLS and its edge trigger;
  - the SMS arm of `eh_predecessor_stage`, as a dispatcher plus an SMS function mirroring the web arm with the reply-row binding;
  - `eh_predecessor` counting both surfaces;
  - `eh_episode_guard` with the plan's revive branch and its unconfigured-contact clause;
  - `eh_page_guard` with the `discovery_only` clause;
  - `eh_progress_shape` with `predecessor_arrived`.
- **What it drove.**
  - On one isolated fictional campus: three danger texts from 555-01xx numbers through `POST /webhooks/sms/inbound` (T, F1 and F2), a ratified `fake_auto` artifact, the concrete fake and an on-call row.
  - A web control, W, through `POST /api/reports` and the real `/deflection-rendered`.
  - Passes 1c and 1d played by SQL as `spine_app`; Python passes are unbuilt.
  - Four real `worker.beat`s.

## Findings, numbered as the charges

### 1. F-1 is load-bearing: is there a receipt at all?
**Established.**
- **At r17.** The 911 reply is the JSON body `sms_inbound` returns (`app.py:822-829`): "the reply is RETURNED text the outbound seam carries later" (`app.py:280-281`).
  - No row records the reply and no provider id exists. I re-measured all six of the plan's zero-hit names at 0, and `record_accept|texter_replies` at 0 on `df4ffa79`, `3d383b9d` and `536e0788`.
- **AD-2 (planned).** It answers `<Response><Message>{reply}</Message></Response>` (PLAN-V2:231) and hands `sms_inbound` only `SmsInboundIn(from_number=From, body=Body)` (:229).
  - At the moment the reply is composed, no SID for it exists anywhere the platform can see.
- **R-0.** It documents status callbacks for messages created by the REST call: "provide your status callback URL in the `StatusCallback` parameter of each message" (row 94).
  - KV-T5, the TwiML reply examples, carries no status attribute. Nothing in R-0 establishes a status callback for a TwiML `<Message>`.
  - U1 sends `StatusCallback` with every REST create (errata E1 :77). U5's route maps delivered/undelivered/failed into `record_dlr` and acknowledges a `ValueError` (E1 :79-91).

**Answer.**
- **As drawn, the plan's mechanism serves a reply the platform creates by REST.** That is F-1 (2) or (3).
  - The mechanism is `texter_replies.provider_ref NOT NULL`, frozen at INSERT and unique, written by `record_accept(…, provider_ref, …)` and moved by `record_dlr(provider_ref=…)`.
  - Under (2) or (3) the 201 hands back the SID before the row is written, and the receipt rides U1 and U5 unchanged.
- **It does not fit a TwiML reply (F-1 (1)) as drawn.**
  - No provider ref exists when the reply is composed, so `record_accept` cannot be called there.
  - A callback, if Twilio sends one (not established), would carry a `MessageSid` the store never saw. `record_dlr` refuses it ("no delivery carries ref"), U5 acknowledges the refusal, and the ladder silently never starts.
  - Making (1) fit needs four things the plan's (1) cost does not say:
    - a per-reply callback address carrying a query, against AD-2's "no port and no query" rule (PLAN-V2:233);
    - `record_accept` called from that route on the first callback, so `accepted_at` would mean "first callback seen";
    - an answer for a `delivered` that outruns the first status ("no guarantee … in the order", R-0 row 96), which would be lost;
    - a true R-1 sentence, since an accept is never observed under (1).
- **A `delivery_projections` row is not needed, and it is not smaller.**
  - Its `notice_id uuid NOT NULL` with an FK to notices (0006:107-121) would make the 911 reply a notice, and every notice reader would meet it.
  - The one receipt writer, `record_dlr`, already serves the reply table through the plan's `_reply_dlr` branch.
- **The smaller, truer mechanism is F-1 (2).** `dispatched` is then an observed 201, and the receipt rides U1 and U5 unchanged. Its costs are unstated in the plan (see advisory A1).
- **Whether a TwiML `<Message>` yields delivery callbacks is not established, and it stays F-1's (after D-12).** My own recollection is that the verb documents an `action` attribute for status. I could not verify that, because I had no network.
- **Does anything block the build before F-1?**
  - No texter ladder starts in any running process until a carriage lands (TL-1c): `record_accept` has no production caller. The letter of 182 delivers nothing to a person before then.
  - If D-12 finds no callback for a TwiML reply, option (1) can never start the ladder.
  - The store as drawn presumes (2) or (3); see A1. The build is blocked regardless, for the reason in B1.

### 2. The ladder (§1.1), rung by rung against the bytes
- **Rung 0.** Tripwire or reserved word leads to `engaged`.
  - r17 `intake.py:112-113`. EM-2 `3d383b9d` `intake.py:145-147`: `hit, rw = _verdicts(...)`, then `held = hit or rw`.
- **Rung 1, the human.** Pass 1b (`handoff.py:858-866`) leads to the INSERT's `manual_required / no_compatible_predecessor / discovery_only` (0127:779-782); pass 5 pages.
  - Measured: beat 1 gave `discovered: 3`, `pages: {'sent': 3}`, and each episode read `('manual_required', 'no_compatible_predecessor', 'discovery_only', None, True)`.
- **"A texter's episode stays owed its page whatever its phase."**
  - True at r17 and at `df4ffa79`: EM-1's diff to `handoff.py` is comments only, and the episode is absorbing manual (0127:924-928, :963), so `_PAGE_OWED` (:922-923) holds until a page is written.
  - After revive the episode leaves manual. The plan's `discovery_only` clause on `_PAGE_OWED`, `eh_page_guard` and 0127:826-829 is what keeps it owed. That clause is correct, and it adds nothing for web episodes, which are discovery_only only when manual.
- **Rung 2, the machine's half.**
  - It is staged only when the episode exists (1c's `EXISTS(episode)`).
  - Measured: 1c played → `awaiting_fold`; 1d's revive admitted → `('waiting_proof', None, 'discovery_only', None, True)`; after beat 2's fold → `eligible`.
- **Rung 3+, the automatic ladder.**
  - Pass 2a binds: measured beat 3 `bound: 3`.
  - Pass 4 does not run "the same B/C fence and ladder on the same clocks". It refuses every revived texter at entry, measured; see B1.
  - There is no first deadline for a texter. `eh_episode_shape` forces `first_due_at IS NULL` for `discovery_only` (0127:176-177). So no `deadline_missed` fact is ever written, and AC-4's latency leg ("latency and authorization proven together", `ARCHITECTURE.md` §5.8) has no texter form.
- **Discovery never delayed (ruling 128).** Holds: discovery is untouched.

### 3. The store (§1.2)
- **The table.** It applies with ENABLE/FORCE RLS and the `tenant_isolation` policy, and its trigger behaves as drawn.
  - Governed FKs: 53 → 55 (+2), as the plan predicts.
  - RI triggers: 456 → 468 (+12), not the plan's +8 (A2). The table has three FKs (tenant_id→tenants, →cards, →reports) ×4, which is exactly 0128's own counting rule.
  - ALWAYS +2 and RLS +1 hold by the plan's own statement count (0128's precedent, anchors 106 and 64 at r17).
- **`_WEAKENING` includes `GRANT\s`.** No GRANT is needed: 0116's default privileges reach the new table. Five `CREATE OR REPLACE FUNCTION` weakening entries, each with a named probe, is the lawful form ("0089" is precedent).
- **"A forged stage is never eligible" — driven.**
  - **F1.** `spine_app` forged both SMS stages and the CAS while the reply read `dispatched`. Result: `F1 predecessor … source_incompatible`, `F1 revive REFUSED: CheckViolation eh_episode_transition`, still `manual_required` after two more beats. The claim holds against a stage-only forgery.
  - **F2.** `spine_app` also moved its own reply row to `gateway_accepted`. Result: `awaiting_fold` → `eligible`, the revive was admitted, and the episode was bound in beat 3.
  - So the arm binds to a row the application role may write. That is parity with the web arm, whose stage the render route writes as that same role (0127:2-3: "Existing SQL credentials can declare a valid human; this is not a signature"). A3 asks that this be said.
- **The five functions are not enough.** The entry fence, the fake's entry protocol and the sealed contact all require a first due time a revived texter cannot have (B1).

### 4. Code, transactions, failures (§1.3–1.5)
- **The SMS-1 dependency is named.** It is `record_dlr(…, door=, wire=)` from SMS-1 errata :78 (unlanded).
- **The order inside `record_dlr` is not.** After SMS-1, `door="sms"` reads `_dlr_row` before any move (errata 1.4 step 2), and `_dlr_row` raises for a reply's ref (`send.py:1532-1536`). The reply branch must come before that read (A4).
- **Idempotency.** The identity return is right, and so is the loud `failed`-after-`delivered` refusal (SMS-1's D-1 (a) parity).
- **Locks: no cycle by reading.** 1c and 1d take `_pre`/`_rows` in the performer's order (`handoff.py:947-959`). EM-1's act takes the card only (`df4ffa79` `release.py:151-153`). 1c reads the reply row unlocked, and its state is monotone. The clocks are the database's.
- **One unlisted race** (A5): a carrier report that outruns `record_accept`'s commit is lost.
- **F-2 is stated plainly.** §1.1's last row, §1.5 and R-3 all say it: the human was paged at discovery, and with no `delivered` the ladder simply does not start.
- **A consequence measured under B1.** The refused fence leaves the outbox `claimed`. After the lease, pass 3 re-pends it and pass 4 claims again, taking a new permit.
  - Beat 4: `claimed: 2, recovered: 2`, the same two `HandoffRefused`.
  - `permits on the campus: 5` (T 2, F2 2, W 1).
  - At `BEAT_SECONDS = 30` (`worker.py:344`) against `eh_budget`'s 10 per 70 s (0127:1182-1183), a handful of stuck texters would hold a campus's web ladders at `held.cap`. That last step is arithmetic; I did not measure it.

### 5. §2, what the machine may not do
- DM-1's sentence is quoted verbatim from errata :296, where I found it.
- The ladder starts on nothing but the reply row's `gateway_accepted` (subject to A3), and the page is never delayed.
- The new stages carry `system_job` actors on machine literals; no human-act word is sealed by the machine.
- No path of the sealed fifteen is on §4 (prompts included), and no canon file is on a maker's list.

### 6. What a person sees: see the section below.

### 7. Witnesses, seconds, partition, instruments, forks, makers
- **The partition, re-measured at r17.** `153 [26, 26, 26, 25, 25, 25]`; `test_texter_ladder` lands in shard 3 and moves 13 modules (the alternative names: shard 4 moving 12, shard 6 moving 28). The plan is right.
- **E-1 is a sound end-to-end witness.** Its step 6 ("one attempt (observed, accepted)") is red on the plan's own design, and stays red after the build (B1).
  - Its first red at the base is an `AttributeError`, an API red, disclosed.
  - W-1's σ is two hunks in two files (A7).
- **Journey 1's words at `df4ffa79` :92-112** read as the plan says. Both sentences become false under TL-1. Ruling 123's ceremony is named, and Q1/ruling 180 governs the keystrokes.
- **Forks.**
  - F-1, F-2, C-3 and F-3 carry SR-13's shape.
  - F-4 and F-6 do not (A9). F-1's costs need correcting (A1). F-7's cell must wait for B1's cure (A9).
  - D-1 and D-9 read his words (A8).
- **Sequence** after SMS-1, U5 and EM-1, with DM-1a for C-3 (1), in lane S, is right.
- **Can makers build asking nothing? No.** A maker following the plan reaches E-1 step 6 red with no design to turn it green; see B1.

## What a person sees
- **The texter.** The same reply, at once, in unchanged words (`app.py:239-241`). By default nothing new reaches them.
  - With the store built as planned, even a delivered receipt starts no automatic contact (B1). No ladder starts in any running process until TL-1c.
- **The on-call.** One page at discovery, content-minimal, as today. Measured: three texters, three pages, in the first beat.
- **The operator.**
  - Under B1 the console would show a texter's episode `queued` forever, a ladder that looks live and never sends. The worker's report grows by one `HandoffRefused` per stuck texter per beat.
  - The drafted Holds words (all DRAFT; ruling 147 owes a design door):
    - R-2's "the handoff record shows whether the safety desk was reached" overclaims. The governed attempt is a fake's acceptance (`simulation: true`, 0127:1397), never a reach.
    - R-1's "accepted by the text provider" is false under a TwiML carriage.
    - R-4 would show for every texter until TL-1c (A10).
- **The verifier.** The export is opaque to payloads, and the bound verifier is unchanged. Item 10 of the plan's chain, the governed contact, is unreachable for a texter under B1.
- **The maintainer.** The organ's `failures`, and the permit growth measured above.

## BLOCKING
**B1. The plan's design cannot run the governed ladder for the texter it revives: the entry fence refuses every one, measured.** A revived texter keeps `origin_basis='discovery_only'`, and 0127's `eh_episode_shape` forces `first_due_at IS NULL` for that basis (0127:176-177). The pieces that refuse it:
- `eh_validate_entry` returns `first_due_at_db` as `spine.eh_time(NULL)` (0127:1386).
- `_enter` refuses: `if entry.get("first_due_at_db") is None: _fail("store_refused", "The episode has no first due time to bind an entry to.")` (`handoff.py:1289-1290`).
- The fake's `canonical_entry` would refuse it too: `_time(value["first_due_at_db"])` (`handoff_fake.py:141`, `_time` :104-107).
- The sealed governed contact carries `first_due_at` and `first_deadline_met` (0127:1407). Contract 4650 requires the latter to be a boolean ("`first_due_at`, `first_deadline_met` boolean", line 55) and requires the receipt to carry `first_due_at_db` (line 195).

The plan names none of these, and §1.1 asserts that "pass 4 runs the same B/C fence and ladder on the same clocks". The prototype, built to the plan's five functions on r17 in my container:
- **Beat 3:** `{'bound': 3, 'claimed': 3, 'entered': 1, 'accepted': 1, … 'failures': [{… 'error': 'HandoffRefused'}, {… 'error': 'HandoffRefused'}]}`, and `BEAT 3 refusals said: [('store_refused', 'The episode has no first due time to bind an entry to.'), ('store_refused', 'The episode has no first due time to bind an entry to.')]`.
- **The web control W**, on the same campus, beat and fake, was accepted. The texter T was left `('queued', None, 'discovery_only', None, True) [(0, 'prepared', None, 'claimed', 1)]`, with `governed contacts staged: T 0 W 1`.
- **Beat 4** repeated the refusal and took a further permit (`permits on the campus: 5`).

So the build cannot do what the plan promises, and no maker can cure it without a decision the plan never makes. The decision is the texter's first deadline. One road keeps `discovery_only` and teaches the fence, the fake's receipt protocol and the sealed contact a null first due, against contract 4650 lines 55 and 195. The other gives the revived episode a first due:
- anchored at discovery: this changes `eh_episode_shape` (a DROP CONSTRAINT weakening), and the deadline is already missed at revive;
- anchored at the receipt: this moves the origin later, which contract 4650 line 193 forbids ("may move origin earlier once … never later").

Each changes what the sealed contact proves about latency (canon §5.8's AC-4 paired leg). Ruling 129 shows the founder amends that contract himself. **Cure:** the plan chooses with this evidence, or puts it to him as a fork in SR-13's shape. It then adds:
- the moved files (`handoff.py`, `handoff_fake.py`, and the sixth function or the constraint move);
- their `ALLOWED_WEAKENINGS` entries and `apply_harness` probes;
- the contract amendment's record;
- a re-cut §1.1, §3 and F-7.

E-1 step 6 already bites on this and stays the witness. The re-cut plan goes to a fresh plan door.

## Advisory
- **A1. F-1's costs, and the "carriage-neutral" claim** (§7 F-1; §1.3, "`record_accept` is the seam whichever carriage he rules").
  - As drawn, the store fits F-1 (2) and (3), whose REST create yields the SID at accept.
  - Under (1) it fits only through a per-reply callback address with a query (against PLAN-V2:233), `record_accept` called from that route on the first callback (`accepted_at` = first callback seen), and a lost receipt whenever `delivered` arrives first (R-0 row 96). R-1's "accepted by the text provider" would be unobserved.
  - (2) has costs the plan does not state:
    - the adapter's 20 s total against the route's 10 s answer bound means a REST send still in flight when the route answers its safety-line TwiML can produce two texts;
    - a captured signed inbound replay (PLAN-V2:356, open until FD-1's D-09) mints a new report and a new paid reply;
    - the app process holds the SMS credentials.
  - Cure: re-state (1)'s and (2)'s costs in person terms. State plainly that no texter ladder starts in any running process until TL-1c, and never under (1) if D-12 finds no callback. Either cut the store after F-1, or draw `provider_ref` as learned once at the first callback.
- **A2. The RI trigger prediction is wrong.**
  - The plan says +8 (§1.2, §4 item 9). Measured +12 (456 → 468), by the precedent rule at `test_tenant_coherence.py:387` (tenant_id→tenants counted, ×4 each).
  - Cure: +12, re-measured at the base.
- **A3. The SMS arm binds to a row the application role can write.** Driven: F2 is eligible and revived once `spine_app` moves its own reply row; F1, with the stages alone, is refused. This is the web arm's own strength (0127:2-3).
  - Cure: say so in §2 and W-4, and add F2's leg with its true outcome.
  - Optionally, bind the arm also to the `delivery.state_changed{reply_id, to: gateway_accepted, detail: dlr:delivered}` stage that `_reply_dlr` writes in the same transaction.
- **A4. `record_dlr`'s order after SMS-1.**
  - Name where the reply branch sits relative to SMS-1's door check (errata 1.4 step 2), which reads `_dlr_row` and raises "no delivery carries ref" for a reply's ref before any move.
  - Note that the complaint branch's `_dlr_row` refuses a reply ref with the incumbent sentence.
- **A5. The unlisted race.**
  - A carrier report committed before `record_accept` commits finds no row and is acknowledged at U5, so it is lost and, under F-2 (a), no ladder ever starts. This is SMS-1 errata A9's analogue.
  - Cure: add it to §1.5 and decide it (under (2), write the row before the send).
- **A6. The DELETE/TRUNCATE rule departs from 0128's precedent without saying so.**
  - 0128 admits a TRUNCATE that erases nothing because `TRUNCATE reports CASCADE` reaches it (0128:101-110). `spine.reports` is decided mutable, and reports are deleted in `apply_harness.py:821`, `test_damper.py:71` and `:1014`, `test_console_quarantine.py:156` and `:181`, and `test_schema_immutability.py:335`.
  - The reply's FK, with no ON DELETE, refuses deleting a report that has a reply.
  - Cure: state both behaviours and choose.
- **A7. Witness mechanics.**
  - W-1's σ ("from `_PAGE_OWED` and `eh_page_guard`") is two hunks in two files. Name σ-a and σ-b, each red alone.
  - E-1's first red is an API `AttributeError`, disclosed. The doctrine's "first assertion" is met only from step 4 on.
  - E-1 step 6 and chain item 10 stay red until B1 is cured.
- **A8. Readings of his words.**
  - D-1 reads ruling 182's "with the human attempt as its first rung". D-9 reads ruling 129. Each changes when the machine acts or what the on-call is told.
  - Cure: record each as a presumed ruling named in the digest (SR-13 (2)), or ask him in Batch H.
- **A9. The forks' shape and timing.**
  - F-4 (the Holds words) and F-6 (the ledger row) lack SR-13's options with person costs, first and second.
  - F-7's cell says "starts the same governed ladder a web render starts". It must not go to him until B1 is cured.
- **A10. Operator drafts** (DRAFT, ruling 69; design door owed).
  - R-2's "whether the safety desk was reached" overclaims a fake's acceptance (`simulation: true`).
  - R-1 is true only for a carriage that observes an accept.
  - R-4 would show for every texter until TL-1c. Say what is known: the reply was returned to the text service, and no delivery report is recorded.
- **A11. F-6 (1)'s row words.** They must say the carriage is played by the witness until TL-1c (ruling 125: a row moves only for a capability landed with its witnesses).
- **A12. A minor wording point.** D-4 reuses `delivery.state_changed` with `reply_id`, but `statespec/model.py:800`'s note says that literal "rides the delivery projection". Name the reply there, or say why not.

## Could not verify
- Whether Twilio posts delivered or undelivered status for a TwiML `<Message>` reply, through which attribute, and with which identifiers. Whether Twilio retries a failed status callback. Both need the network-permitted R-0 extension (D-12). My recollection of an `action` attribute is unverified.
- The plan's Python passes (1c, 1d, `_PAGE_OWED`, the `_source_*` mirror, `record_accept`, `_reply_dlr`), which are unbuilt.
  - My prototype played 1c and 1d by SQL as `spine_app`. I did not run E-1 or any W.
  - The same-beat path of W-1 (pass 5 under the new clause) was not exercised: pages were written at discovery.
- SMS-1, U5, EM-1 and EM-2 as landed; ruling 189's amendment 3; EM-3; TH-1.
- The anchors at TL-1's real base. I measured them at r17 only.
- The cap-starvation consequence at a 30 s beat is arithmetic, not measured.
- Not read whole: `CHECKER_CHANGES.md`, `ARCHITECTURE_MAP.md`, `design/console/DESIGN.md`, rulings 69, 72 and 4 of 2026-08-11, and THE_HANDOFF §4.7. No finding rests on them.
- `origin/main`'s product-tree equality with r17 (the investigator's claim; not load-bearing).

## Closure
- **Container.** `spine-intake-test-pg-4824` was started by `db_util.start_db` for each run and removed with its volume by `db_util.stop_db` (`docker rm -f -v`). `docker ps -a … | grep -c 'spine-intake-test-pg-4824$'` printed `0`. I touched no other container, and never `spine-scratch-pg`.
- **Processes.** None of mine is left; every run was in the foreground.
- **Worktree.** My scratch worktree `<S>/4824/wt` was clean (`git status --porcelain --ignored` gave 0 lines) and was removed with `git -C W2 worktree remove --force` (rc 0). `worktree list | grep -c scratchpad/4824` printed `0`.
- **Written.** Only under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4824/`: `proto_tl1.py` (the prototype, never a witness), `proto_run1.txt`, `proto_run2.txt`, `proto_run3.txt` (the verbatim run outputs quoted above), and `shard.py`. Nothing in any worktree or checkout.
- **Refused.** The harness refused nothing. No walled path was opened; every search excluded them.

REFUSED
