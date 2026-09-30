*Saved by the orchestrator from investigator 4790's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4790 — the PLAN for FD-1, the front door (ruling 3 of 2026-09-02; ruling 186 of 2026-10-01)

Clock: `date` read Thu Oct 1 03:33:11 IST 2026 (plan finished). The work ran from 02:57:36 to 03:33:11 IST by the same clock.

## Basis

- **Tips read.**
  - **Product and main.** `origin/main` = `85434a0e40a8baea4ca094a29e73f407a55e47ff`, in my own detached worktree `<S>/4790/wt`, now removed. `git diff --stat aec4670b 85434a0e` touches only `exchange/` and `session/HANDOFF_LOG.md` (12 files), so the product tree is `aec4670b`'s. The local `main` ref in W2 is stale at `cc207fd5`, and I did not use it.
  - **Branches, read with `git show` and `git diff` in W2:** EM-2 `552eeac9`; OV-1 witnesses `0a948bfb`; OV-1 builder `claude/ov1-never-deleted-build-4787` @ `8bf8c4cf` (migration `0129_the_flood_queue_is_never_deleted_from.sql`); MB-1 witnesses `604cfc7d`; PII-1 builder `claude/pii1-e164-build-4768`; r17 `d3c31be4`.
  - **Records, C (read only):** `0b4e57c9` at first. C moved to `7ade9f17` during my read, and I re-read ruling 186 there (`exchange/RULINGS_2026-09-30.md:418`). C also holds the plans under `exchange/session-prepared-2026-09-25/investigations/` (MB-1 v2, OV-1/OV-2, adapters v2 and errata 1, SMS-1 and errata 1, R-0), `PROVISIONAL_SETTINGS.md` and the docket.
- **Effort.** I ran as Claude Opus 5.5 (`claude-opus-5-5`) at the effort my definition pins. The orchestrator says that is extra-high; the founder asked for high. Nothing I can run reads the effort setting, so this is the definition's claim, not a measurement.
- **What I ran.**
  - Two measurements in container `spine-intake-test-pg-4790` (worker 4790), run one after the other. Both scripts call `db_util.stop_db()`, and the container is gone.
  - They changed no tracked byte. Their only substitution is `mock.patch` of `damper._CLAIM_SQL` and of `ADMISSION["window_seconds"]`, in process.
  - Scripts and output: `<S>/4790/drive_d04.py` → `drive_d04.out`; `<S>/4790/explain_d04.py` → `explain_d04.out`.
  - No npm and no vitest.
  - I read React's source (read only) in `~/Work/.libration-platform-worktrees/gh-ride-back-windows-end-4721/web/node_modules/react-dom`. Its version is 19.2.8, and its `package-lock.json` sha256 begins `b30a76703eeea7bf`, equal to `main`'s.
- **Where the unit brief is wrong against the bytes** (a brief is a claim):
  1. **"it lands before the ride-back pair" cannot hold.** The pair was cut as pull request 318 at 21:33:21Z = 03:03:21 IST (C `exchange/DOCKET-2026-09-26.md`, the docket's line at that time), before this plan existed. Nothing in FD-1 depends on landing first.
  2. **"`ReportPage.tsx:148-175` (the queued banner)" is off.** The queued banner is `web/src/ReportPage.tsx:169-181`, and its sentence "It does not have a reference number until then." is at :175-176. Lines :146-152 are the *sending* banner.
  3. **`_CLAIM_SQL` is `packages/spine/intake/damper.py:518-525`**, not :518-524.
  4. **D-03's "(+ render `safety_line_elevated`)" is half done.** The elevation is already rendered through the posture route since G-A14-f: `ReportPage.tsx:32-60`, and `app.py:1420-1431`'s docstring ("Current-state correction, 2026-09-28"). What is still unread is the *submit response's* field. `app.py:369-374` says so: "The web surface does not read it".
  5. **"a `<noscript>`" covers scripts-off only.** A person whose scripts are slow, blocked or failed still gets a blank page. Static markup inside `#root` covers all four cases (§1.1).
  6. **The receipt parenthetical is wrong.** The brief says "MB-1's receipt (…: a queued web report's receipt". MB-1's plan gives a queued web reporter **no** receipt ("The queued banner is unchanged: a queued report has no report and no receipt.", C `…/member-receipt-door-PLAN-INV-4732/PLAN-V2.md:247`; also :365). MB-1's witness branch pins that: "W1b: a queued deflection has no receipt, so no link and no mark" (`git diff d3c31be4 604cfc7d -- web/src/a11y.test.tsx`, +707).
  7. **"U1/U5 — the same DTO" names the wrong unit.** The inbound DTO's other constructor is the adapters' signed Twilio route: AD-2 in `adapters-to-seams-PLAN-INV-4730/PLAN-V2.md` §1.3, step 5 `SmsInboundIn(from_number=From, body=Body)`, placed with U5 by errata 1. U1 is not involved.
  8. **"the normal report must reach a claim in every window" cannot be met.** Under a sustained flood above the drain cap, no claim order can claim a fresh normal report every window, because the queue grows. Measured: the queue went 21 → 241 across 12 windows under every order I drove. The witness therefore measures Book V's own quantity: one genuine report, within 12 windows.
  9. **"one lane-M unit, all four" does not fit the bytes.** D-09 needs a migration (`app.py:283` forbids extra fields, and no column anywhere stores a carrier id; §0). D-06 cannot be true before OV-1's link and MB-1's door exist (§1.3). That is a fork: §7 F1.

## §0 What exists

**The web surface**
- `web/index.html:8-11` is `<body><div id="root"></div><script type="module" src="/src/main.tsx">`. There is no static text, no `<noscript>` and no `tel:`.
- `web/src/main.tsx:7` mounts `ReactDOM.createRoot(document.getElementById('root')!)`.
- React 19.2.8 clears a non-hydrated root's existing children on the first commit. I read this; I did not run it:
  - the HostRoot completion sets the flag when `null === current || null === current.child` and the root is not dehydrated (`react-dom-client.development.js:12456-12463`, `workInProgress.flags |= 1024`);
  - the commit then runs, for an element container not named HTML/HEAD/BODY, `root.textContent = ""` (:13898-13914).
- `web/src/SafetyLine.tsx:8-17` renders `<div className="safety-line" role="note" aria-label="Emergency guidance">`. It reads "Emergency? Call 911 now, or Campus Safety at 555-0199 (demo). This page never waits on AI for an emergency." followed by `<Link to="/emergency-help">Is this an emergency?</Link>`. The numbers are `<strong>`, not links.
- `web/src/router.tsx:62-73`: the root route renders `<header><SafetyLine /></header>`. `Stranded` (:40-60) repeats the line.
- `web/src/ReportPage.tsx`:
  - :18-23 — the `Result` type has `disposition`, `card_id`, `report_id`, `emergency_redirect`, and no `safety_line_elevated`;
  - :32-60 — the posture read ("Only a successful, explicit false can reduce it");
  - :62-82 — `submit` only does `setResult(await r.json())`;
  - :108-123 — the guidance region "If someone may be in danger";
  - :169-181 — the queued banner.
- CSS reaches the page only through the bundle (`main.tsx:4`, `import './tokens.css'`; `tokens.css:55-62` `.safety-line`). Without scripts the page is unstyled.
- The server serves the shell for every client path: `app.py::mount_console` :1527-1588 (`FileResponse(dist / "index.html")`), called at :1594-1595.
- CI runs the web witnesses: `.github/workflows/ai-code-gates.yml:120-134`, the job `web-tests`, `npx vitest run`. `scripts/land.sh:532-536` runs `npm --prefix web test` and `npm --prefix web run build`.
- The PII guard does not flag the planned links. On `main`, `pii.py:55-68` has no PHONE branch matching `555-0199` or `911`; PII-1's added E.164 branch needs a `+`.

**The queue and its claim**
- The table: `db/migrations/0004_intake_and_cures.sql:129-137` (`overflow_id … DEFAULT gen_random_uuid()`, `priority` CHECK over three lanes, `enqueued_at`, `drained_at`).
- The claim index: `0010:77-83`, `intake_overflow_claim_by_channel (tenant_id, source_channel, array_position(ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[], priority), enqueued_at)`.
- The age index: `0008:84-85`, `intake_overflow_age (tenant_id, enqueued_at)`.
- `0012:56` added `not_before`. `0100:131-137` made `source_channel` include `member_sms`.
- `damper.py::_CLAIM_SQL` :518-525 orders by `array_position(…), enqueued_at LIMIT 1 FOR UPDATE SKIP LOCKED`. Its comment :494-509 says a bound list parameter would lose the index.
- `damper.py::_drain_locked` :929-1021 is the one claimer, used by:
  - `drain_overflow` :906-926;
  - `submit_report`'s opportunistic drain :801-807, under `pg_advisory_xact_lock(hashtext(tenant:channel))` :783-785;
  - through `drain_overflow`, the beat `intake/worker.py::drain_tick` :132-188, which uses a try-lock :164-168 and the headroom :169-173.
- A drained row is DELETEd on `main` (census W1 :979-982). OV-1 (lane S, builder 4787) replaces the DELETE with `_FINISH_SQL`, which sets `drained_at` and `report_id` and scrubs `payload`. OV-1 adds `AND drained_at IS NULL` to `_CLAIM_SQL` and re-creates all three queue indexes partial `WHERE drained_at IS NULL` (its 0129).
- `ADMISSION` (:84-87) = 20 per 60 s. The age reading `overflow_age_seconds` :1392-1409 is printed by the beat (`worker.py:187-188`). The alarm is parked (`damper.py:62-67`: "the SEED is still his — parked as Q-6").
- The seed is in fact ratified: `GROUNDWORK.md:791` "| 14 | Intake overflow queue-age alarm | 10 min | §5.0/W14-2 |", "RATIFIED WHOLESALE" (D-048). Canon pages on it: `ARCHITECTURE.md:2000` "intake queue-age past seed (W14-2)". The page ledger's `subject_kind` CHECK (latest form `0127:1899`) has no queue-age kind.

**The reference**
- `submit_report` returns `{"disposition": "overflowed", "overflow_id": str(overflow_id)}` (:903). `create_report`'s queued branch (`app.py:641-648`) drops it.
- No operator surface shows an `overflow_id`: `console.intake_backlog` is "Counts and a clock only" (`0023:33-55`).

**SMS inbound**
- `SmsInboundIn` (`app.py:272-292`) has `from_number` and `body`, with `model_config = ConfigDict(extra="forbid")` (:283). Any extra field gets the fixed 400 `{"detail": "Invalid inbound message."}` (:76-79).
- `sms_inbound` (:704-828) handles the keywords first (:749-758). `_sms_consent` (:918 onward) opens its own connection. The report path calls `submit_report` (:787-804).
- No table stores a carrier message id.
- `intake_meta` is the "damper's OWN cache", with S/I/U/**D** for `spine_app` (`0116:48, :60-61, :77-78`) and the short-clock precedent `intake_meta.content_keys` (`0011:78-99`). Canon §5.0(3) says intake metadata is "sequestered into a separate short-clock store — used for verification and de-dup only" (`ARCHITECTURE.md:201-204`).

**What is witnessed today**
- `test_damper.py::DamperTest`:
  - `test_overflow_orders_tripwire_and_lep_first` :132 (fresh rows);
  - `test_same_priority_drains_oldest_first` :156 — it ages one row `interval '1 hour'` (:196-197) and forces sequential scans;
  - `test_drain_claim_is_indexed_at_flood_scale` :1186 (EXPLAINs `_CLAIM_SQL`, names `intake_overflow_claim_by_channel`, forbids "Sort");
  - `test_claim_order_matches_the_law` :1288 (exactly one ARRAY literal in `_CLAIM_SQL`);
  - `test_a_FAILURE_BEFORE_THE_CLAIM_re_raises_ITSELF` :1678.
- `test_drain_worker.py::DrainWorkerTest`, with the window-roll precedent `_roll_the_window` :79-90.
- `test_sms_inbound.py::SmsInbound` :54, including the repeated-STOP idempotence at :156-175.
- The a11y suite `web/src/a11y.test.tsx` :135-171 (the line in the banner landmark) and :438 onward (posture). Its local `at()` helper :48-55 mounts the production router.
- Journey 1 (bound) posts `/api/reports` and `/webhooks/sms/inbound` without extra fields. It never compares the whole web receipt dict.

**Book V's starvation drive, re-driven at `main`** (my `drive_d04.out`)
- Construction: through the real door (`submit_report`) and the beat (`worker.drain_tick`); the window patched to 2 s; real `sleep(2.4)` per window; 20 fill reports; 40 tripwire texts before and after each window (2 × the cap); one genuine normal report N after the first flood.
- **N was claimed in 0 of 12 windows.**
- With `_CLAIM_SQL` replaced by the 2026-09-02 scrub's predicate (`ORDER BY (enqueued_at < now()-bound) DESC, rank, enqueued_at`, bound 4 s): **also 0 of 12.**
- With first-come-first-served past the bound: N was **claimed in window 3.**

## §1 The design

### 1.0 The shape
Four arcs, split by what each needs to be true (the fork is §7 F1; this is my first recommendation):
- **FD-1 (lane M, now)** — D-03 and D-04. No migration, no bound file.
- **FD-2 (lane S, the stack's queue)** — D-09, with its migration `01NN`.
- **FD-3 (after MB-1 and OV-1)** — D-06, the queued report's receipt.
- **OV-4 (lane S, after OV-1)** — the queue-age alarm (Registry row 14). Its own unit.

### 1.1 D-03 — the safety line without scripts, with numbers to tap
- **Static line inside the root.** `web/index.html`: inside `<div id="root">`, and before the module script:
  ```html
  <header><div class="safety-line" role="note" aria-label="Emergency guidance"><strong>Emergency?</strong> Call <a href="tel:911"><strong>911</strong></a> now, or Campus Safety at <a href="tel:555-0199"><strong>555-0199 (demo)</strong></a>. This page never waits on AI for an emergency. <a href="/emergency-help">Is this an emergency?</a></div></header><p><small>DRAFT, not locked</small></p>
  ```
  - Where scripts never run, fail, are blocked, or are slow, this is the page.
  - When React's first commit happens, it clears `#root` (§0) and renders its own `<header>`. So there is never a second line.
  - No new words: the sentence is `SafetyLine`'s. The mark is ruling 147's for a new member-page element.
- **The numbers tappable with scripts too.** `web/src/SafetyLine.tsx`: `911` and `555-0199 (demo)` become `<a href="tel:911">` and `<a href="tel:555-0199">`, each around the existing `<strong>`, so the words and styling stay. The static copy and the component must stay equal; W1 compares them.
- **The submit response's elevation.** `web/src/ReportPage.tsx`:
  - `Result` gains `safety_line_elevated?: boolean`.
  - In `submit`: `const out = await r.json(); if (out?.safety_line_elevated === true) setElevateSafetyLine(true); setResult(out)`.
  - It only ever raises, never lowers: G-A14-f's law ("only a successful, explicit false can reduce") stays with the posture read.
  - If the breaker opened after the page loaded, the guidance region returns above the result.
- **Failure modes this answers:**
  - scripts off, slow, blocked or failed → blank page;
  - the number is not tappable;
  - the static line survives the mount and appears twice;
  - the two copies drift;
  - an elevation at submit is ignored;
  - a false at submit lowers an elevated line.
- **Named gap:** without scripts there is still no form. Reporting needs the scripted page, or a call to 555-0100 (demo), which the page does not offer without a new sentence (§7 F5).
- `/emergency-help` without scripts serves the same shell, so the same static line.

### 1.2 D-04 — age bounds priority in the claim
- **The rule** (my first recommendation; the fork is F2).
  - Among the queued rows of one channel, a row that has waited longer than `CLAIM_AGE_BOUND_SECONDS` is claimed before any row that has waited less. Among those overdue rows, the longest-waiting goes first.
  - Rows younger than the bound keep the law's order: tripwire, then LEP, then normal, oldest first.
  - That is the founder's "age bounding priority in the claim query" (`RULINGS_2026-09-02.md:7`), and the program scrub's own prose, "rows older than a bound are promoted ahead of rank" (`PROGRAM_2026-09-02.md:23`).
  - The scrub's SQL, which keeps rank among overdue rows, is refuted by the measurement in §0: 0 of 12.
- **The constant.** In `damper.py`, beside `ADMISSION` and `BURST`: `CLAIM_AGE_BOUND_SECONDS = 600`, marked PROVISIONAL (ruling 72).
  - 600 s is Registry row 14's ratified alarm seed. The order therefore turns strictly first-come at the age where the desk is to be paged.
  - A per-campus stored setting would need a migration, because `send_policy` has a typed CHECK (`0080`/`0120:143`). That is decision D4.
- **The statement.** A second statement, `_CLAIM_OVERDUE_SQL`, sits beside `_CLAIM_SQL`, which stays **byte-identical**. That keeps `test_claim_order_matches_the_law` and `test_drain_claim_is_indexed_at_flood_scale` meaningful.
  - It picks the oldest overdue row from the three lane heads, each an index probe on `intake_overflow_claim_by_channel`. In each lane head:
    - `tenant_id = %(tenant)s AND source_channel = %(channel)s AND drained_at IS NULL`;
    - `AND (not_before IS NULL OR not_before <= now())`;
    - `AND enqueued_at < now() - make_interval(secs => %(bound)s)`;
    - `AND array_position(ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[], priority) = k`, for k = 1, 2, 3;
    - `ORDER BY enqueued_at LIMIT 1`.
  - The three heads are joined by `UNION ALL`, then `ORDER BY enqueued_at LIMIT 1`.
  - That id is locked by an outer `SELECT overflow_id, payload, priority, enqueued_at FROM spine.intake_overflow WHERE tenant_id = %(tenant)s AND drained_at IS NULL AND overflow_id = (…) FOR UPDATE SKIP LOCKED`. The outer predicate is re-checked after the lock.
  - `drained_at IS NULL` is always true on `main`. It is there so OV-1's partial indexes serve the statement, and a row another drainer finished is skipped.
- **Measured** on `main`'s schema (`explain_d04.out`), on a tenant with 20,000 overdue SMS rows and one overdue web row:
  - **this statement:** 11 buffers, 0.059 ms, each head an index scan with four index conditions on `intake_overflow_claim_by_channel`;
  - **the simpler form over `intake_overflow_age`:** 364 buffers, 1.762 ms, "Rows Removed by Filter: 20000" — it reads every other channel's overdue rows on each claim;
  - **the one-statement ORDER BY:** Seq Scan plus Sort (from the first measurement run).
- **`_drain_locked`, in the same per-row transaction:**
  1. execute `_CLAIM_OVERDUE_SQL`;
  2. if no row, execute `_CLAIM_SQL`.
  - Everything after the claim is unchanged: `claimed["id"]`, `intake_report`, the finish or DELETE, and the two-axis catch.
  - The one change is in the shared function, so the opportunistic drain, the beat, `drain_overflow` and `readmit_quarantined`'s re-entry all obey the bound.
- **Failure cases:**
  - *Two drainers race.* Both statements use SKIP LOCKED. If the overdue candidate is locked by the other drainer, this one falls back to the law's order. That is correct: the other drainer is claiming it. It is also the one ceiling: a second overdue row is not taken on that claim.
  - *The worker dies mid-claim.* The transaction rolls back, and the row stays active.
  - *The overdue statement raises a non-WORLD error.* No row is claimed, so it re-raises (the incumbent `"id" not in claimed` leg).
  - *The clock jumps.* `now()` is the database's (ruling 132). A step forward makes more rows overdue, which is still FIFO and loses nothing; a step back does the reverse.
  - *The beat is dead.* The arrival path's opportunistic drain obeys the same rule.
- **Lock order:** unchanged. The advisory lock is taken by the caller; then the row lock; there is no new lock.
- **Idempotent:** a claim is one transaction.
- **The cost, stated** (reasoned, not measured). Under a normal-worded flood above the cap that lasts longer than the bound, a genuine tripwire report waits behind the overdue rows older than it, instead of going first. Today it goes first. Its person has already been told "call 911 now" by the deflection or the SMS redirect. The ambitious alternative is F2 (c).

### 1.3 D-06 — the queued reporter's reference is the queued receipt (FD-3, not FD-1)
- **Why not now.** A reference that nobody can resolve is the false clause MB-1 v2 removes from the admitted banner: "you can ask about this report with that reference"; "no route accepts that" (`PLAN-V2.md:62`, :244-246). On `main`:
  - the queue row is DELETEd at drain (:979-982), so after the drain an `overflow_id` names nothing;
  - no operator surface shows one (`0023`).
- **Design, after MB-1 (the `receipt_door` module and `/r/{receipt}`) and OV-1 (`intake_overflow.report_id`):**
  - `create_report`'s queued branch returns a *queued receipt*: MB-1's capability over the queue row, with its own MAC domain tag, on fictional campuses only, as MB-1 does.
  - `/r/{receipt}` answers:
    - an active row → a "waiting in line" status (draft words);
    - a finished row with `report_id` → MB-1's `status()` of that report;
    - a finished row without one (a dead letter) → a draft sentence.
  - The queued banner's "It does not have a reference number until then." is replaced by a drafted sentence plus MB-1's status link and the mark.
- **It is not the raw `overflow_id`.** The console's re-admit answer returns that id to operators (`damper.py:1240-1243`, `**out` at :1387-1389), which is why OV-2 D10 refused it as a capability.
- **It survives OV-1:** a finished row keeps `overflow_id` and gains `report_id` (0129 header, "WHAT A FINISHED ROW HOLDS").
- **OV-2's render token.** OV-2's planned `render_token` column (a migration) could be retired in favour of this capability; that is decision D11.
- MB-1's W1b ("a queued deflection has no receipt") becomes an instrument change in FD-3.

### 1.4 D-09 — inbound SMS is idempotent on the carrier's id (FD-2)
- **Migration `01NN_inbound_sms_is_received_once.sql`** (my suggested name):
  ```sql
  CREATE TABLE intake_meta.inbound_receipts (tenant_id uuid NOT NULL, message_sid text NOT NULL CHECK (length(message_sid) BETWEEN 1 AND 64), disposition text CHECK (disposition IN ('admitted','queued','consent','help')), received_at timestamptz NOT NULL DEFAULT now(), expires_at timestamptz NOT NULL, PRIMARY KEY (tenant_id, message_sid));
  ```
  - ENABLE and FORCE RLS; `tenant_isolation` policy `USING (tenant_id = spine.current_tenant())`; index `(tenant_id, expires_at)`.
  - No FK, as in `content_keys`/`report_meta`.
  - `spine_app` reaches it through 0116's default privileges.
- **DTO.** `SmsInboundIn.message_sid: str | None = Field(default=None, min_length=1, max_length=64)`, run through the same storable-text rule. No shape regex: a genuine text refused for its id's shape would be a lost report.
- **`sms_inbound` becomes one transaction on one connection:**
  - set the tenant context and assert it;
  - if `message_sid` is present, `INSERT … (tenant_id, message_sid, expires_at) VALUES (…, now() + make_interval(secs => INBOUND_RECEIPT_SECONDS)) ON CONFLICT DO NOTHING RETURNING 1`;
  - **no row returned** → a replay. Read the stored disposition, and return the same `SmsInboundOut` the first delivery computed: the keyword and redirect are recomputed from the same body, and the elevation is read live. Nothing is written;
  - **otherwise** run today's branches on this connection. `_sms_consent` takes `conn` instead of opening its own; it has one caller. `submit_report` becomes a savepoint inside the transaction. Then `UPDATE … SET disposition`.
- **Concurrency.** A second delivery of the same id blocks on the key until the first commits, then reads its disposition. If the first rolls back, the second processes.
- **Lock order:** the receipt's key first, then `submit_report`'s advisory lock. A different id never waits on the receipt, so there is no cycle.
- **Clock.** `INBOUND_RECEIPT_SECONDS = 86400`, PROVISIONAL. `damper.sweep_expired_receipts` is called by `drain_tick` beside `sweep_expired_keys`.
- **What stays as today:**
  - no id → today's behavior;
  - a different id with the same body → a new report (this is not content dedupe);
  - another campus's same id → not a replay.
- **Residual, named:** a captured signed request replayed after the clock (AD-2's "Replay, named and not closed", `PLAN-V2.md:356`).

### 1.5 The queue-age alarm (OV-4, its own unit)
Recommended as its own unit, not part of FD-1:
- it needs a migration (the `spine.pages.subject_kind` CHECK widening, `0127:1899`);
- it touches `paging.py::sweep_pages` (:86 onward), the beat's page lane;
- it needs an episode rule under ruling 128 ("one page naming the count").

Its value is ratified (10 min), so nothing about the value is his to re-ask. No "sustain" parameter is needed: the oldest active row's age exceeds 600 s only if that row has waited 600 s without a break. Q-6's per-lane tighter floor stays his (F6). It is built after OV-1, because the partial `intake_overflow_age` index serves `overflow_age_seconds`.

## §2 What the machine may not do
- Never drop, refuse or delete a queued report. FD-1 adds no DELETE. The claim order is fairness, not a triage verdict.
- Never send anything. A `tel:` link dials from the person's own phone. The only numbers are 911 and the fictional `555-0199`; a real campus number is his act.
- Never show a reference or receipt that no door accepts (why D-06 waits).
- D-09:
  - never treats two ids as one report, or a text with no id as a replay;
  - never refuses a text for its id's shape;
  - never stores a phone number or words in the receipt, and never keeps it past its clock;
  - never writes the carrier id into the sealed chain.
- Never lower an elevated line on a response's false.
- The provisional numbers are the hand's, marked; his to ratify (ruling 72).

## §3 What a person sees
- **Reporter, scripts off, slow, blocked or failed:** an unstyled page with a banner landmark and a note, "Emergency guidance". It reads "Emergency? Call 911 now, or Campus Safety at 555-0199 (demo). This page never waits on AI for an emergency. Is this an emergency?" with three links: "911", "555-0199 (demo)", "Is this an emergency?". Below it, "DRAFT, not locked".
  - A screen reader gets the title, the banner landmark, the labelled note and three named links. There is no heading and no form.
  - What a screen reader says when the static line is swapped for React's on a normal load is not established (§9).
- **Reporter with scripts:** the same line, with tappable numbers. If the breaker opened between page load and sending, "If someone may be in danger" and the line return above the result.
- **A normal report queued during a tripwire flood:** the incumbent queued banner, unchanged. The report is now claimed once it passes the bound and the rows older than it are drained (window 3 in the drive). Before, it was never claimed.
- **An emergency queued during a normal flood that has lasted past the bound:** the incumbent deflection or SMS redirect. The card may reach the desk later than today (F2's cost).
- **Texter (FD-2):** a carrier's retry gets the same reply and makes no second report or card. A replayed STOP or START with the same id changes nothing.
- **Operator:** under a long flood, cards arrive oldest-first once past the bound. The backlog panel is unchanged.
- **Verifier:** FD-1 and FD-2 change nothing sealed.
- **Words:** FD-1 needs no new sentence. FD-3 and F5 need drafts (§7).

## §4 The paths
**FD-1 (a maker may change exactly these):**
- `web/index.html` — the static line (§1.1);
- `web/src/SafetyLine.tsx` — the two `tel:` anchors;
- `web/src/ReportPage.tsx` — `Result` and `submit`;
- `web/src/FrontDoor.test.tsx` — new (W1, W3, W3b);
- `packages/spine/intake/damper.py` — the constant, `_CLAIM_OVERDUE_SQL`, `_drain_locked`'s claim, and dated notes at :22-25 and :44-68 (strike-and-amend);
- `packages/spine/tests/test_front_door.py` — new (W4, W6);
- `packages/spine/tests/test_damper.py` — one incumbent edit, `test_same_priority_drains_oldest_first` :196-197, `'1 hour'` → `'1 minute'`, with a dated comment. Under D-04 the older row is overdue, so the overdue statement claims it, and `_CLAIM_SQL`'s "oldest first" half would lose its only behavioural witness. This is an **instrument change** (ruling 64): register entry, ordinary door, bypass door.
- **Not on the list:** no migration, no bound file, no sealed path, no canon.

**Instruments FD-1 meets, and the lawful move for each:**

| Instrument | Move |
|---|---|
| `test_claim_order_matches_the_law`, `test_drain_claim_is_indexed_at_flood_scale` | unchanged; `_CLAIM_SQL` is byte-identical |
| `test_archmap` | no new public `def`, so the map should not move; verify with `python3 tools/archmap.py \| diff - ARCHITECTURE_MAP.md` |
| `test_suite_integrity` / partition | a new module (below) |
| pii-lint (`test_fictional_register`, `test_pii`) | green by pattern (§0) |
| `a11y.test.tsx` | unchanged, must stay green |
| `test_console_design` | scans `web/src/console` only; SafetyLine is outside it |
| journeys, living loop | unchanged |
| `test_migrations`, `test_access_matrix`, `test_tenant_coherence`, `test_rls_probe`, `db/apply_harness.py` | not met (no migration) |
| design door (ruling 147) | owed: the static line and SafetyLine are member and console elements |

**FD-2:**
- the migration;
- `api/app.py` (DTO, `sms_inbound`, `_sms_consent`'s signature);
- `intake/damper.py` (`sweep_expired_receipts`, the constant);
- `intake/worker.py` (the call, and a `receipts_expired` key; `test_drain_worker` asserts fields, not the whole dict, :193-201);
- `tests/test_sms_replay.py` (new);
- `ARCHITECTURE_MAP.md` (regenerated);
- instrument changes, each with register entries and bypass doors:
  - `test_access_matrix` surface count N → N+1 (:254), with the reason prose;
  - `test_migrations` ENABLE RLS anchor N → N+1, in the assert (:1720-1724) and the docstring.

N is the count at FD-2's integration base, not today's 84/63. `test_rls_probe` probes the new table generically (column types text, uuid and timestamptz). No bound file changes: no journey posts a `message_sid`, but journeys 1 and 3 and the living loop must be run.

**Shared files and owners:**
- `damper.py` — FD-1 now. OV-1 must add nothing to `_CLAIM_OVERDUE_SQL` on rebase, because it already has `drained_at IS NULL`. EM-2 and EM-4 have disjoint hunks. EM-4 plans to touch `damper.py:34` (`PROGRAM-PHASE-1.md:358-362`).
- `ReportPage.tsx` — FD-1 and MB-1 both add a field to `Result` :18-23; the second to land rebases.
- `app.py::SmsInboundIn` / `sms_inbound` — FD-2. EM-2 changes `sms_inbound` first (`552eeac9`). U5 adds `message_sid=params.get("MessageSid")` in its signed route.

## §5 The witnesses, red-first
Makers write these on `origin/main` as it stands at dispatch. No skip. Real waits only. No clock override, no trigger disablement, no `session_replication_role`.

**W1 — the page as served, without scripts, and after the mount (e2e, vitest, `web/src/FrontDoor.test.tsx`)**
- *Failure mode:* a person without working scripts sees no line and no tappable number, or the line appears twice once scripts run.
- *Construction:*
  - `import html from '../index.html?raw'` (with `/// <reference types="vite/client" />`; precedent `Ledger.test.tsx:15-21`), parsed by `DOMParser`;
  - axe over that body;
  - the production router mounted at `/` (the `at()` pattern, `a11y.test.tsx:48-55`) for the comparison;
  - then `document.body.innerHTML` = the parsed body, and `createRoot(#root).render(<RouterProvider router={router}/>)` at `/emergency-help`.
- *Assertions:*
  - `#root header .safety-line` exists — **first red at main, because `#root` is empty (`index.html:9`)**;
  - `a[href="tel:911"]` and `a[href="tel:555-0199"]` are present;
  - whitespace-normalised text and the href list equal the scripted banner's line;
  - axe finds no violations;
  - after the mount, exactly one `header` remains and no "DRAFT, not locked" text.
- *σ:* delete the static block; change one word; drop an `href`; move the block outside `#root` (two headers).

**W3 — elevation at submit (vitest, same file)**
- *Construction:* fetch mock where posture is `false`, and the POST returns `{disposition:'admitted',card_id:'c',report_id:'r',emergency_redirect:false,safety_line_elevated:true}`; submit.
- *Assertion:* the region "If someone may be in danger" is present after "Received". **First red: `getByRole('region')` throws**, because `submit` (:62-82) never reads the field.
- *σ:* delete the raising line.

**W3b — a false at submit never lowers**
- *Construction:* posture `true`, response `false`.
- *Assertion:* the region stays.
- *σ:* `setElevateSafetyLine(Boolean(out.safety_line_elevated))`.

**W4 — the Book V drive through the door and the beat (e2e, DB, `test_front_door.py::FrontDoorFlood::test_a_TRIPWIRE_FLOOD_cannot_STARVE_a_normal_report_through_the_BEAT`)**
- *Construction:* the drive of §0, exactly:
  - `mock.patch.dict(damper.ADMISSION, {"window_seconds": 2})` and `mock.patch.object(damper, "CLAIM_AGE_BOUND_SECONDS", 4, create=True)`. `create=True` makes the red a failing assertion, not an AttributeError;
  - 20 fill reports; 40 tripwire texts; N; then 12 windows of `time.sleep(2.4)`, `worker.drain_tick`, 40 more tripwire texts;
  - stop when N lands, checked by `spine.reports.content_text`.
- *Assertions:*
  - `assertIsNotNone(first_claimed, "0 of 12 windows …")` — **first red at main, measured 0 of 12**;
  - `assertLessEqual(first_claimed, 4)`. Derivation: N is overdue after 4 s; the 40 rows older than N drain at 20 per window; measured window 3, plus one window of margin.
- *σ:* call only `_CLAIM_SQL` → 0 of 12; rank among overdue rows → 0 of 12 (measured).
- *Finite:* at most 12 windows, 28.8 s of sleep. About 36 s red, about 9 s green.

**W6 — the bounded claim does not scale with another channel's flood (isolated, same class)**
- *Failure mode:* the defence's cost grows with the attack (the damper's own law, `test_damper.py:1113-1119`).
- *Construction:* 2,000 SMS rows `enqueued_at = now() - interval '2 hours'`, one overdue web row, `ANALYZE`; `EXPLAIN damper._CLAIM_OVERDUE_SQL`.
- *Assertions:*
  - `getattr(damper, "_CLAIM_OVERDUE_SQL", None)` is not None — **first red at main**;
  - no `Seq Scan on intake_overflow`;
  - no Sort node, matched by `(?m)^\s*(->\s+)?Sort\s`, because Merge Append prints "Sort Key";
  - `using intake_overflow_claim_by_channel` appears 3 times;
  - `intake_overflow_age` does not appear.
- *σ:* the age-index form.

**Incumbent guards, not new tests:**
- `test_overflow_orders_tripwire_and_lep_first` refuses a bound of 0: every row becomes overdue, so the drain goes FIFO. Reasoned, not run.
- `test_same_priority_drains_oldest_first`, after its edit, keeps its σ (deleting `enqueued_at` from `_CLAIM_SQL`). Reasoned, not run.
- No isolated test pins F2's cost; W4 refuses the sabotages.

**Module and seconds:**
- `test_front_door` → shard **4**, measured by `evals/statespec_shards.partition(discover()+["test_front_door"], 6)` at `85434a0e`. Sizes [26,26,26,26,25,25]; `check_complete` `[]`; 96 of 153 modules change shard.
- It adds about 20 s of class setup plus about 11 s (green).
- The maker re-runs the partition at its own base.

**FD-2's witnesses (module `test_sms_replay` → shard 6 at `85434a0e`, 28 modules move):**
- **W7 (e2e, the route).**
  - Two POSTs `{from_number:"+15550140", body, message_sid:"SM"+32 hex}` → both 200, equal JSON, one report. **First red: the first POST answers 400**, because of `extra="forbid"` (`app.py:283`).
  - Legs: the queued variant; STOP(sid1), START(sid2), replayed STOP(sid1) leaves the member opted in; same body with a new sid → two reports; no sid → two reports; another tenant → not a replay.
- **W8 (the in-flight replay).** A raw connection holds the receipt row uncommitted; a thread POSTs the same sid and blocks; commit; its answer carries the first's disposition, and no report is minted by it.
  - σ: check-then-insert.
- **W9 (the short clock).** A receipt with `expires_at` in the past is gone after `drain_tick`.
  - σ: drop the call.

## §6 Decisions for the orchestrator
Each with my first recommendation, then the second.

- **D1.** First: the static line inside `#root`. Second: `<noscript>`, which leaves slow or failed scripts blank.
- **D2.** First: tappable numbers in `SafetyLine` too (a design door, ruling 147). Second: only in the static copy.
- **D3.** First: the lane-heads statement (measured 11 vs 364 buffers). Second: the `intake_overflow_age` form, with its ceiling named.
- **D4.** First: a module constant. Second: a per-campus setting, which needs a migration and lane S.
- **D5.** First: edit the incumbent's interval, with a register entry. Second: leave it and record its moved σ.
- **D6.** Modules: `test_front_door`, `web/src/FrontDoor.test.tsx`, `test_sms_replay`.
- **D7.** First: FD-1 on `origin/main` after whichever of EM-2 and MB-1 has landed. Second: FD-1 first, with EM-2 and MB-1 rebasing. EM-2 was refused by door 4784 at 03:19 IST; its cures are in flight.
- **D8.** First: the receipt in `intake_meta`. Second: a jsonb key in the sealed `provenance`, refused because canon §5.0(3) and the per-message lookup cost over the queue argue against it.
- **D9.** First: store the disposition only. Second: store the reply text.
- **D10.** First: no id-shape regex. Second: U5's `^(SM|MM)[0-9a-fA-F]{32}$`.
- **D11.** First: FD-3's capability replaces OV-2's `render_token` column. Second: keep both. This is for OV-2's owner.

## §7 Forks for the founder
**F1 — ruling 186 as written vs the bytes.**
- His words: "The four arcs as one lane-M unit with red-first witnesses, doored, landed before the pair" (C `RULINGS_2026-09-30.md:418`).
- The evidence against the letter:
  - D-09 needs a table, so a migration. PR-180's lanes put migrations in the stack's queue.
  - D-06 is true only after OV-1's `report_id` link and MB-1's door. Without them it is the false clause MB-1 strikes.
  - The pair's PR 318 was cut at 03:03 IST, before this plan.
- **(A)** FD-1 = D-03 + D-04 now, in lane M; FD-2 = D-09 in the stack's queue; FD-3 = D-06 after MB-1 and OV-1; each with its ledger row now (proposed ids `G-J1-c`…`f` plus one for OV-4; the ledger unit names them). Cost: two arcs later than he asked.
- **(B)** One lane-M unit carrying D-09's migration onto `main`, numbered at landing; the stack's queued migrations (OV-1's) renumber at their integration, as they already must. Cost: anchor re-derivation in OV-1. D-06 still waits.
- **(C)** Everything waits and lands as one unit on the stack.
- **The ambitious road:** (B), which is his letter for D-09.
- **Recommendation:** first (A), second (B).
- **Built without waiting for him:** all of FD-1. D-09's witnesses and build can proceed on `main`; only where it lands waits.

**F2 — D-04's exact rule.** Ruling 3 says "age bounding priority" and names no predicate.
- **(b) FIFO past the bound.** The build default: his word literally; measured to claim N at window 3; costs a tripwire report under a long normal overload.
- **(c) The ambitious road: a guaranteed share.** Every other claim goes to the longest-waiting overdue row, and the rest follow the law's order, so neither lane loses protection. It needs alternation state: a migration, or a derivation from the last landing that I have not designed. The loop index is not robust, because arrivals decide the batch sizes.
- **(a) The 09-02 SQL.** Refuted: 0 of 12.
- **Recommendation:** first (b), second (c).
- **Built without waiting for him:** (b).

**F3 — provisional numbers (ruling 72; `PROVISIONAL_SETTINGS.md` shape; the records unit enters them):**

| # | value | where it lives | reason | what would change it |
|---|---|---|---|---|
| PS-NN | `CLAIM_AGE_BOUND_SECONDS = 600` | `intake/damper.py` | Registry row 14's ratified seed, so the claim order changes at the paged age | the queue's measured drain on the pinned box |
| PS-NN+1 | `INBOUND_RECEIPT_SECONDS = 86400` | `intake/damper.py` | a wide margin over Twilio's documented retry defaults (retry policy `ct`, count 1, 15 s totals; R-0 record, `R0-RECORD.md:93`, [Q], not re-read by me) | the replay risk he weighs |

**F4 — the canon cell, drafted for his ratification** (`ARCHITECTURE.md:216-219`, §5.0 step (4)). Draft, not enacted: "…and the overflow queue orders tripwire-lexicon and LEP/low-confidence-language candidates first — until a queued report has waited past the claim bound; past it, the longest-waiting report is claimed first (ruling 3 of 2026-09-02)."

**F5 — words (SR-5; each "DRAFT — not seated").**
- *FD-3:*
  - "Your report is saved and waiting in line. It has not been opened yet. This page will say when it is." — each sentence at or under 20 words;
  - the queued banner's replacement: "Your report's status" as the link label (MB-1's D15 pattern);
  - the dead-letter status: "Your report could not be opened. A person will look at it."
- *Optional for FD-1, not rendered:* "To report without this page, call Campus Facilities at 555-0100 (demo)."

**F6 — Q-6's residue.**
- Whether the emergency lane gets a tighter alarm floor than 10 min. The ambitious road is Q-6's own recommendation: 60 s / 5 min / 15 min.
- OV-4 builds on the ratified 10 min without waiting for this.

## §8 The cut
1. **FD-1 witness maker** (not the builder), off `origin/main` at dispatch. Writes W1, W3, W3b, W4, W6.
   - Done: `npm --prefix web test` shows W1, W3 and W3b failing at the named assertions; `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_front_door` shows W4 FAIL "0 of 12" and W6 FAIL at the `None` check.
2. **FD-1 builder.** The §4 FD-1 files.
   - Done: `npm --prefix web test` all passing; `npm --prefix web run build` then `grep -c 'href="tel:911"' web/dist/index.html` → 1.
   - Done: `python3 -m unittest packages.spine.tests.test_front_door packages.spine.tests.test_damper packages.spine.tests.test_drain_worker packages.spine.tests.test_sms_help packages.spine.tests.test_console packages.spine.tests.test_console_quarantine packages.spine.tests.test_triage packages.spine.tests.test_fictional_register packages.spine.tests.test_pii packages.spine.tests.test_archmap packages.spine.tests.test_journey_1_member_reports` → `OK`.
   - Done: each σ of §5 red, reported.
3. **Doors:** an ordinary door, a bypass door (the incumbent edit), and a design door (ruling 147).
4. **Landing** (lane M): the register entry; F3's PS entries; the ledger rows.
5. **After it:**
   - FD-2 on the stack after OV-1 in queue order: witness maker, then builder, then ordinary and bypass doors;
   - FD-3 and OV-4 each get their own plan after OV-1 and MB-1.
   - FD-1 and FD-2 can be built beside each other. They share no file except `damper.py`'s disjoint hunks, and the owner of those is whoever lands first.

## §9 What I could not establish
- That vitest loads `../index.html?raw`. Vite documents `?raw`, but I did not run it; the witness maker's first run settles it.
- React clearing the root, in jsdom. I read the source; I did not run it.
- What a screen reader announces at the static-to-React swap. This is a human AT run (AC-7).
- The lane-heads statement on OV-1's partial indexes. Measured on `main`'s schema only.
- F2's cost for a tripwire report under a normal overload. Reasoned, not driven.
- The two incumbent σ claims in §5. Reasoned, not run.
- Twilio's retry behaviour. It is R-0's quoted record; I had no network.
- The "a11y matrix row". G-A7-c (the 50-row WCAG matrix) exists only as a ledger row, and no matrix document exists to update.
- OV-4's episode and page rule, and FD-3's exact capability format. They are not designed here.
- The ledger ids. They are the ledger unit's to assign.

## Closure
- My worktree `<S>/4790/wt` is removed (`git worktree remove --force` exit 0; no `/4790/` entry in `git worktree list`).
- Container `spine-intake-test-pg-4790` is gone (`docker ps -a --filter` shows 0).
- I wrote only `<S>/4790/drive_d04.py`, `drive_d04.out`, `explain_d04.py`, `explain_d04.out`.
- No tracked byte changed. No agent spawned. No harness refusal.
- Cost: `total_tokens` went from 14,976,747 at the first read to 14,484,997 at the last reading, which is 491,750 tokens.
