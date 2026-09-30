*Saved by the orchestrator from investigator 4769 (DM-1 plan, canon's B-13 storm damper)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# PLAN — DM-1: canon's B-13 storm damper, so that a receipts brownout does not bury the on-call (INVESTIGATOR 4769)

Hand-back time: Wed Sep 30 23:55:19 IST 2026, read with `date`. I ran as Opus 5.5 at the extra-high effort my definition pins. The founder asked for high.

**The plan in brief**
- **What canon asks for** (`ARCHITECTURE.md:854-872`, §8.1 at `:2003-2011`): one operator incident per receipts brownout, with the cohort attached. Per-recipient timers are held only while "receipts are dark" and never when submits are failing. One page per cluster.
- **What the design does.** On each beat, inside the existing last-inch organ, it asks one question per channel of each campus: have at least N windows run out since the last carrier receipt this channel ever produced?
  - If yes, one incident row opens and is sealed with canon's own words `degrade.entered/exited` (card-free).
  - The on-call gets one page.
  - The escalations surface shows the incident with its cohort.
- **No new organ, event literal, route or lexicon word.** One migration.
- **The hold itself waits for the founder** (F-3: high-need; F-4: the bound). The lawful default is no hold: the incident, page and surface are added, and every person's task and page stays exactly as ruling 4 has it.
- **A sequencing correction.**
  - The SMS-1 plan says DM-1 "can be built after SMS-1, in parallel with U5". It cannot land before TH-1.
  - Any card-free seal in a campus's chain makes every card export fail COVERAGE, and makes the terminal organ hold every card on that campus (`export.py:19-22`; r17 `worker.py:1431-1432`).
  - DM-1's incident seals and its page are card-free by nature.
- **Not owed before ruling 167 or 168.** A single real email cannot trip a threshold of 10. The freshness floor touches no receipts. DM-1 is owed before the founder switches on SMS, which ruling 161's selected option names. By ruling 167's own option, that switch comes at the pilot.

## Basis

**The tips I read**
- `main`:
  - `origin/main` = `85434a0e` in W2.
  - W2's local `main` ref is a stale `cc207fd5`. I did not use it.
  - `git diff --stat aec4670b 85434a0e` touches only `exchange/` (11 files) and `session/HANDOFF_LOG.md`, so the product tree equals `aec4670b`'s, as the brief says.
- r17 = `d3c31be4c45adb9e415cb00cef0437f7988480dd`, in my detached worktree `<S>/4769/wt`, now removed.
  - Every line below is r17's unless marked "main".
  - Where both were checked, the passage is byte-equal (`ARCHITECTURE.md:849-875`: `diff` rc 0).
- C at `ec7e01475`, read only:
  - `exchange/RULINGS_2026-09-30.md` is **modified and uncommitted** in C (`git status` ` M`). I read the working copy, BATCH 10–14, between about 23:25 and 23:46 IST.
  - `…/sms-accept-rung-INV-4749/SMS1-PLAN.md` is untracked in C.
  - I also read `…/th1-whole-campus-proof-PLAN-INV-4753/PLAN.md`, `…/adapters-to-seams-PLAN-INV-4730/PLAN-V2-ERRATA-1.md:54-121`, `PROGRAM-PHASE-1.md` (EM-3 at `:348-357`) and `DOCKET-2026-09-26.md:1068-1081`.

**What I measured**
- I computed the shard partition in Python (`evals/statespec_shards.discover()`/`partition()`), with no database.
- No container, no database test, no network.

**What I found wrong or incomplete in my inputs, against the bytes**
1. **Canon's B-13 is longer than the brief's `853–862`.**
   - The paragraph runs to `:872`. It includes "The damper is general, not channel-scoped (cures W3-4)": pre-track stale-escalation storms, the waiting-card clocks.
   - Its reconciliation with the SLO is in §8.1: `:2003-2007` at r17, `:1993-1997` at main. That is where "the §5.6a damper lawfully holds per-recipient clocks — the SLO then measures from cluster resolution" sits, and where "channel-failure cluster" is named as a page trigger (`:2008-2009`).
   - DM-1 as briefed is the channel half. The general half is not planned here (D-12).
2. **The SMS-1 plan's sequencing is wrong for DM-1** (`SMS1-PLAN.md:518`: "built after SMS-1, in parallel with U5").
   - DM-1's natural records are card-free: `degrade.*` is system-scoped (`ARCHITECTURE.md:1569-1572`), and its page has no card.
   - `export.py:19-22`: "a tenant carrying `card_id=NULL` system events … such an export fails COVERAGE".
   - r17 `worker.py:1431-1432`: "ONE export per beat: it carries the tenant's whole chain, so one GREEN verdict proves every pending card, and one refusal holds them all."
   - TH-1's planner drove the consequence ("no card on such a campus can finish", `PLAN.md:47`, a claim of investigator 4753). I confirmed it by reading, not by driving.
   - So DM-1 lands after TH-1. By the docket's 18:08:57Z line, TH-1 itself follows the held per-card fix (ruling 162, landing maker 4772) and VF-1.
3. **The re-run grep matches the brief.**
   - Command: `git grep -n -i -E 'brownout|B-13|cluster|channel-failure|cohort' <tip> -- packages/spine`, minus lines under `packages/spine/tests/corpus/`, counted by `grep -vc`.
   - Result: **15 hits at `85434a0e` and 15 at `d3c31be4`**. None is a detector:
     - `dispatch.py:495` (the frozen audience cohort);
     - `CLUSTER` SQL in `proof/export.py:43`, `proof/verify.py:55`, `test_proof_export.py`;
     - role-cluster docstrings.
   - `intake/damper.py` is §5.0's flood damper, a different mechanism, and the name must not be reused.
4. **Ruling 4** is at `fix_plan.md:8647-8651` at both tips (the brief says 8647–8650).
5. **Rulings 171–174 (BATCH 14) were recorded at 23:33 IST, after my brief (23:20).** Ruling 171 (unit SB-1, the sibling-cancel sentence, before U5) is a neighbour, not DM-1's.

## §0 What exists

**Canon, quoted**
- **B-13** (`ARCHITECTURE.md:854-864`): "a provider-wide DLR brownout that trips many timeouts at once does NOT fan out one task per recipient — the channel-failure-cluster detector collapses them into a single operator incident with the affected cohort attached — **holding per-recipient timers only when the evidence says delivery likely succeeded and receipts are dark (a DLR/status brownout); when submits themselves are failing, per-recipient channel failover for high-need recipients stays LIVE (cures W4-P3a …)** — so a status-API stall cannot bury the lone business-hours human under 400 tasks; genuine per-recipient last-inch work spawns as the cohort is worked down."
- **W3-4** (`:864-872`): "per-card timers held while the shared cause is live … the escalation names the dependency once."
- **What canon does not state:** a threshold, a window, a grain (tenant, channel or provider), what "resolution" is, or a bound on the hold.
- **§8.1** (`:2003-2011`): "unreached-high-need escalation ≤ 10 min from final channel failure (… during a provider-level failure cluster the §5.6a damper lawfully holds per-recipient clocks — the SLO then measures from cluster resolution …)"; "**Page on harm-risk** … channel-failure cluster".
- **B-14's bound principle, one clause over** (`:819-829`, "Registry seed: 15 min" at `:820`): "at the reconciliation window's expiry the duplicates-over-drops law FIRES REGARDLESS … an indefinite visible hold is a drop with a dashboard entry, and this machine does not take that trade for anyone".
- **Degraded mode** (`:1418-1420`): "every entry and exit self-records as `degrade.entered/exited{scope, window}`".
- **The closed table** lists "`degrade.` entered · exited" (`:1055`). They are system-scoped, `card_id = NULL` with a required `scope` (`:1569-1572`, `:1580-1581`).
- **`DECISIONS.md:1047-1048`:** "Escalation **clustering** damps the DLR-brownout storm (B-13)."

**The ruling and its rows**
- Ruling 4 (`fix_plan.md:8647-8651`): "SMS channel-timeout 30 min from dispatch · email 60 min · restore-reach task opens IMMEDIATELY at timeout · unreached HIGH-NEED pages the named human immediately at timeout."
- 0091 seeds those as rows `channel_timeout_sms` {minutes 30}, `channel_timeout_email` {60}, `restore_reach_opens_at_timeout` and `high_need_pages_at_timeout` {immediate true} (`0091:147-160`).

**The last inch** (`packages/spine/notify/restore_reach.py`, unchanged between the tips)
- `_REACHED` (`:227`) = `("gateway_accepted", "carrier_delivered", "confirmed_read")`.
- `_TIMEOUT_ROW` (`:234`) = `{"sms": …, "email": …}`. "A channel absent from this table has no ruled timeout, and this module REFUSES".
- `_CLOSED` (`:262-265`) = `d.state = 'failed' OR (d.accepted_at IS NOT NULL AND d.accepted_at + make_interval(mins => CASE d.channel …) <= now())`.
- `_policy` (`:328-354`) refuses a missing row or a non-immediate behaviour row.
- `derive_unreached` (`:396-581`):
  - it groups per `(notice_id, recipient_ref)`;
  - `if reached: continue` (`:467`);
  - R5's split, "the WHOLE RULING, IN ONE LINE" (`:563`): `if any_closed if mark else all_closed:`;
  - its reason is `channel_failed` if any row is dead, else `unreached_timeout` (`:566`).
- `open_restore_reach_tasks` (`:667-800`):
  - it needs an idle AUTOCOMMIT connection (`:722-726`);
  - one transaction per task, READ COMMITTED, the notice locked `FOR NO KEY UPDATE` (`:755-761`);
  - it skips a person already resolved (`:764-770`);
  - `INSERT … ON CONFLICT (tenant_id, notice_id, member_ref) WHERE resolved_at IS NULL DO NOTHING` (`:771-779`);
  - it stages `restore_reach.opened` only when a row was inserted (`:781-797`).
- The module's own measured statement (`:55-61`): "the ratified SMS 30-minute window now governs no reachable row", because `send.py::_ACCEPT_STATE:153` = `{"sms": "gateway_accepted", "email": "dispatched"}`.
- **So today only email can go dark.** SMS can go dark after SMS-1.

**The receipt signal**
- `send.py::record_dlr` accepts three words (`:1626`) and moves with `detail=f"dlr:{status}"` (`:1683`).
- `_move` writes `updated_at = now()` and `detail = COALESCE(%(detail)s, detail)` in the same UPDATE.
- Identity retries return without touching the row.
- **A row whose `detail` begins `dlr:` therefore carries its last receipt's moment in `updated_at`.** Nothing else in `send.py` writes a `dlr:` detail (by reading).

**The page lane** (`packages/spine/paging.py`)
- `sweep_pages` (`:86-246`) returns `{"stale_pages","pages_sent","quarantine_pages","high_need_pages"}` (`:99-100`).
- The stale arm is window-blind (`:109-151`).
- An absent on-call contact returns `unconfigured` before any sending arm (`:155-162`).
- **Arm 3**, any hour, pages each open `high_need` task (`:165-199`).
- The window gate covers arms 1–2 only (`:201-206`).
- `_page` (`:249-294`): row and seal in one transaction, `ON CONFLICT ON CONSTRAINT page_one_per_subject DO NOTHING`. A card-free page's payload gets `scope: "system"` (`:281-283`).
- Subject kinds: 0120 (`:108-109`) + 0121 (`:29-31`) + 0127 (`:1897-1899`) = `escalation_task`, `fold_quarantine`, `restore_reach_high_need`, `emergency_handoff`.
- 0127's `eh_page_guard` (`:1428-1466`) runs on every page. It returns early for a non-`emergency_handoff` kind, and its UPDATE clause binds only `OLD.subject_kind='emergency_handoff'`. `eh_page_noerase` and `eh_page_complete` also pass other kinds.

**The beat** (r17 `worker.py`)
- `beat` runs its organs in this order (`:1762-1839`): `emergency_handoff`, `understanding`, `lifecycle`, `dispatch`, **`last_inch`** (`_sweep`), `chain`, `terminal`, `ratified`, `workorder`, `stale`, **`page`**.
- The page organ is skipped whole when `window_at` is None (`:1836-1839`).
- `_sweep` (`:1857-1877`) returns counts only.
- `_Partial` (`:1232-1240`): "An organ moved SOME rows and was then refused".
- `BEAT_SECONDS = 30` (`:344`).
- **The organ order is pinned by the bound file `test_living_loop.py:1287-1307`.**

**The store**
- **`spine.delivery_projections`:**
  - states: 0070's nine (`0070:43-47`);
  - edges: `0070:57-67`, `0089`'s later list;
  - no delete or truncate: `0070:80-99`, function `a_per_person_record_is_kept`, ENABLE ALWAYS;
  - `accepted_at` fill-once (0089);
  - **no per-row provider/wire column**: `0006:107-126`, `0070:35-39`. The wire rides seal payloads only.
- **`spine.restore_reach_tasks`:**
  - `0007:89-100` (RLS ENABLE and FORCE);
  - `0091:168-192` (notice FK, reason, `high_need`, one-open partial unique);
  - `0094:86-100` (reason ∈ `unreached_timeout`, `endpoint_suppressed`, `channel_failed`);
  - `0095:89-100` (resolved together).
- **`spine.pages`:** `0120:105-137`.
- **`card_scope`,** last restated whole by 0127 (`:1877-1893`). Its first arm admits `degrade.*` card-free with a `scope` key. **`db/apply_harness.py:881-890` already witnesses "card-less degrade WITH scope lands"**, with `{"scope": "tenant"}`.
- **`send_policy_value_is_typed`:** last restated whole by `0120:142-219`.
- `spine_app` gains SELECT, INSERT, UPDATE on every new `spine` table by default privileges (`0116:67-68`), and 0128 relied on that.

**The console**
- `GET /api/console/escalations` (`console_api.py:632-698`, gated) → `console/escalation_read.py::read_escalations` (`:230-261`).
  - `_OPEN` (`:158-167`) orders "high_need DESC, opened_at ASC".
  - The models are `extra="forbid"` (`:170-227`).
- `web/src/console/Escalations.tsx`:
  - rows use the `.esc`/`.esc.high`/`.esckick`/`.escwho`/`.escwhy`/`.escmeta` grammar (`:311-376`);
  - the seated calm "No one is unreached — every notice's audience has been reached, or its last inch is already worked." (`:468-477`, A44 esc:calm);
  - the seated count "`{n} unreached · a named human is owed`" (`:479-486`, A44 esc:count).
- `Dispatch.tsx:653` renders a page's `subject_kind` raw, in the machine voice.
- `lexicon.ts:191-192`: `'event:degrade.entered': null`, `'event:degrade.exited': null`.
- The ruling-147 mark precedent: `Ledger.tsx:356-363`, `<p className="exportnote">DRAFT, not locked</p>`.

**Witnessed today**
- The last inch: `test_restore_reach.py` (rows seated directly).
- A walked last inch through routes and beats: `test_walked_reach.py`, whose harness imports `test_living_loop` and `test_restore_reach` (`:26-58`).
- Pages: `test_paging.py`.
- The case room and escalations surface: `test_console_escalations.py`, `Escalations.test.tsx`.
- **Nothing witnesses a cluster, and nothing detects one.**

## §1 The design

**1.1 What is detected, exactly** (the answer to the brief's item 1)
- **The grain is one channel of one campus**, `(tenant_id, channel)` for `channel ∈ restore_reach._TIMEOUT_ROW`.
  - Canon's "provider-wide" cannot be read by a tenant-scoped worker under RLS.
  - A worker holds one SMS and one email adapter (`beat(…, adapter, email_adapter)`), so channel stands in for provider.
  - A provider-wide brownout trips separately in every campus whose traffic crosses the threshold (D-1).
- **The signal, with no fixed window:**
  - `t_last` = `max(updated_at)` over the channel's rows whose `detail LIKE 'dlr:%'`: the last receipt the channel ever produced.
  - `dark_lapses` = the count of the channel's rows with `state = 'dispatched'`, `accepted_at > t_last` and `accepted_at + window(channel) <= now()`. These are sends the provider accepted after the last receipt, whose ratified window has run out with no receipt.
  - **It trips when `t_last IS NOT NULL` and `dark_lapses >= min_cohort`.**
- **"Receipts are dark" means receipts *stopped*, never "never started".** A channel with no receipt history never trips. This keeps the damper inert:
  - on the fictional running process before U5 (no receipt route exists);
  - on any campus whose receipt path never worked. There, "delivery likely succeeded" has no evidence.
- **Dead is never dark.** `failed` rows are never counted and never held.
  - So when submits are failing (the wire refuses, which is R6's `channel_failed`), per-person work stays live, as canon requires.
  - An email fallback minted beside the SMS row still fires under the cascade. Nothing here touches sends.

**1.2 The record** (one migration, `01NN_the_receipts_go_dark.sql`; it follows 0128's shape and writes no GRANT)
- **`spine.receipt_incidents`:**
  - `incident_id uuid PK DEFAULT gen_random_uuid()`
  - `tenant_id uuid NOT NULL REFERENCES spine.tenants`
  - `channel text NOT NULL CHECK (channel IN ('sms','email'))`
  - `dark_since timestamptz NOT NULL` (the `t_last` at the trip)
  - `opened_at timestamptz NOT NULL DEFAULT now()`
  - `dark_lapses integer NOT NULL CHECK (dark_lapses > 0)`
  - `receipts_returned_at timestamptz` (the first receipt's own `updated_at` newer than `dark_since`)
  - `closed_at timestamptz`
  - `close_reason text CHECK (close_reason IN ('receipts_returned','hold_expired'))`
- **Constraints:**
  - `(closed_at IS NULL) = (close_reason IS NULL)`;
  - `close_reason <> 'receipts_returned' OR receipts_returned_at IS NOT NULL`;
  - `UNIQUE (tenant_id, incident_id)`, the composite FK target;
  - `UNIQUE (tenant_id, channel, dark_since)`: **one incident per dark period**, so an expired hold is final for that silence;
  - a partial unique index `(tenant_id, channel) WHERE closed_at IS NULL`.
- **Row security:** ENABLE and FORCE, `tenant_isolation USING (tenant_id = spine.current_tenant())`.
- **Its own function, `spine.receipt_incident_moves()`** (never `a_per_person_record_is_kept`, which would change the pinned kept-forever class, `test_schema_immutability.py:465`):
  - DELETE and TRUNCATE are refused;
  - the identity columns (`incident_id, tenant_id, channel, dark_since, opened_at, dark_lapses`) are frozen;
  - `receipts_returned_at` and `closed_at`/`close_reason` move only NULL→value;
  - wired as a row trigger (`BEFORE UPDATE OR DELETE`) and a statement trigger (`BEFORE TRUNCATE`), both `ENABLE ALWAYS`.
- **`spine.restore_reach_tasks` gains `incident_id uuid`** (nullable), with `FOREIGN KEY (tenant_id, incident_id) REFERENCES spine.receipt_incidents (tenant_id, incident_id)` (D-5).
- **`pages_subject_kind_check`** is restated whole from the *then-latest* restatement, plus `'receipt_incident'`. send-crash V5 adds `send_dead_letter` and EM-3 will add its own, so the maker copies whatever is newest at integration.
- **`send_policy_value_is_typed`** is restated whole from `0120:143-219`, plus one arm for `receipts_dark_damper`: an object whose number keys are `min_cohort ≥ 2`, `settle_minutes ≥ 0` and `max_hold_minutes > 0`.
- **One seeded row, `receipts_dark_damper`,** whose `ratified_by` begins "PROVISIONAL (ruling 72) …". This is 0120's "BORROWED INTERIM" form.
- **No new event literal.** Canon's `degrade.entered/exited`, admitted since 0002 (`0002:95-96`), are the seals.
- **No lexicon key moves** (`lexicon.ts:191-192`), no registry moves, and §11-A20/A35's counts are unchanged.

**1.3 The detector:** `packages/spine/notify/receipts_dark.py::sweep_incidents(conn, *, tenant_id) -> dict` (NEW).
- It is called by `worker._sweep` **before** `open_restore_reach_tasks`, on the same idle autocommit connection. There is no new organ (D-4).
- **For each channel, one READ COMMITTED transaction:**
  1. Run `assert_session_tenant`. Read the windows through `restore_reach._policy(cur)` (one home), and the damper row as `ORDER BY version DESC LIMIT 1` (`escalation._clock_minutes`'s form). A missing row raises loudly.
  2. `SELECT … FROM spine.receipt_incidents WHERE tenant_id=%s AND channel=%s AND closed_at IS NULL FOR NO KEY UPDATE`.
  3. **None open:** compute `t_last` and `dark_lapses`. If the trip holds:
     - `INSERT … ON CONFLICT DO NOTHING RETURNING incident_id`;
     - only if a row returned, stage `degrade.entered` with `card_id = NULL` in the same transaction. The payload is content-minimal:

       `{"scope": "tenant", "dependency": "delivery_receipts", "channel": c, "incident_id": …, "window": {"dark_since": …}, "trip": {"dark_lapses": n, "min_cohort": N}, "_actor": {"type": "system_job", "ref": "notify.receipts_dark"}}`

       It carries no `member_ref`.
  4. **One open:**
     - if `receipts_returned_at IS NULL` and a receipt newer than `dark_since` exists, stamp `receipts_returned_at` with the *earliest* such receipt's `updated_at` (`WHERE receipts_returned_at IS NULL`);
     - then close by compare-and-swap (`WHERE closed_at IS NULL RETURNING`) when `receipts_returned_at + settle <= now()` (`'receipts_returned'`), or, with a hold only, when `opened_at + max_hold <= now()` (`'hold_expired'`);
     - only if the close returned a row, stage `degrade.exited` with the same scope keys plus `why` and the four timestamps.
- **The return is counts:** `{"opened": n, "returned": n, "closed": n, "open": n}`. `_sweep` carries them as `"incidents"`.
- **If the detector raises**, `_sweep` still opens the tasks and then raises `_Partial(report, sentence)`. A broken detector never blocks the last inch.
- **Lock order:**
  - The detector locks only its own incident row, never a notice.
  - A task INSERT's FK check takes FOR KEY SHARE on the incident, which is compatible with the detector's FOR NO KEY UPDATE.
  - The opener's notice-then-task order is unchanged. There is no cycle.
- **The clock:** every comparison is SQL `now()`, `accepted_at` or `updated_at`. There is no Python clock.

**1.4 The hold** (built only after F-3 and F-4; §1.8 is the default before them)
- `derive_unreached` gets a second predicate beside `_CLOSED` for the rows the hold covers:
  - **HELD** = `d.state = 'dispatched' AND EXISTS (SELECT 1 FROM spine.receipt_incidents i WHERE i.tenant_id = d.tenant_id AND i.channel = d.channel AND i.closed_at IS NULL AND d.accepted_at > i.dark_since)`;
  - `_CLOSED_HELD` = `d.state = 'failed' OR (<lapsed> AND NOT HELD)`.
- **The ordinary leg** becomes `bool_and(_CLOSED_HELD)`.
- **The high-need leg follows his F-3 answer:**
  - Option A: `bool_or(_CLOSED_HELD)`;
  - Options B and C: `bool_or(_CLOSED)`, unchanged.
- **The effect on tasks:**
  - A held person gets no task, and no `restore_reach.opened`.
  - At the close, the same beat's derivation no longer holds them, and a still-silent person gets an ordinary task (`unreached_timeout`, or `channel_failed` if their row failed meanwhile).
  - Each task carries `incident_id` when its lapse fell inside an incident's silence: `accepted_at` in `(dark_since, coalesce(receipts_returned_at, 'infinity'))` on that channel.
  - A person whose receipt arrived while held is reached and dropped by `if reached: continue`.

**1.5 The page**
- **Arm 4 in `sweep_pages`** runs after the contact check. It pages each open incident not yet paged, through `_page(subject_kind='receipt_incident', subject_id=incident_id, card_id=None, extra={"class": "receipts_dark", "channel": c, "held": n})`.
  - The payload is content-minimal and card-free, so its scope is "system".
  - It pages once ever per incident (`page_one_per_subject`).
  - The existing stale arm seals `page.stale_escalated` if the page is unacknowledged.
  - The existing act `POST /api/console/pages/{page_id}/acknowledge` answers it.
- **Timing** (D-6): any-hour, placed beside arm 3, is recommended.
- **`sweep_pages`'s dict gains `"incident_pages"`.**
- **Under F-3's option B only,** arm 3 adds `AND r.incident_id IS NULL`, so high-need tasks opened inside an incident are covered by its page.

**1.6 How it ends**
- **Receipts return:** the first receipt newer than `dark_since` stamps `receipts_returned_at`. The hold continues for `settle` so the carrier's backlog can land and reach people. Then the incident closes `receipts_returned`. The §8.1 SLO measures from that close.
- **The bound** (F-4): `hold_expired` at `opened_at + max_hold`. The unique `(tenant, channel, dark_since)` means no second incident holds the same silence.
- **Without a hold** (§1.8), only the return closes it, and an incident stays open while the silence lasts.
- A single straggler receipt ends the silence. That is the safe direction: more tasks, never fewer.

**1.7 Each failure**

| what happens | result |
|---|---|
| The worker dies before the commit | Nothing is written. The next beat re-derives. |
| The worker dies after the incident commit, before tasks | The next beat holds (the row exists). |
| The worker dies after the close, before tasks | The next beat opens the tasks. |
| Two workers race | The unique indexes and `ON CONFLICT` give one incident and one `degrade.entered`. The close CAS gives one `degrade.exited`. `page_one_per_subject` gives one page. |
| The database refuses (a CHECK or trigger) | `_Partial`; tasks still open. |
| A seal is quarantined by the fold | The existing quarantine arm pages. The E-1 witness asserts that `degrade.entered` folds into `spine.events`. |
| No SMS adapter | No new rows; the detector still reads the store. |
| No window seam, or no on-call contact | No page (arm 3's behaviour today). The surface still shows the incident. |
| A human resolves a task at the same moment | Different tables; each keeps its CAS. |
| The on-call acknowledges while the incident closes | Different rows. |
| The database clock steps | The same exposure `restore_reach` already has. |
| A stale approval, or a freeze | Nothing here sends. |
| A second campus | Every statement is tenant-predicated, and the HELD join carries `i.tenant_id = d.tenant_id` (witness W-9). |

**1.8 The lawful default until he rules**
- Build 1.1–1.3, 1.5 without arm 3's change, and §3's surface. **Do not build 1.4.**
- Everyone's task and page are then exactly as ruling 4 has them. The on-call also learns the cause once.
- `max_hold_minutes` enters with the hold, not before: a knob nothing reads is the lie 0091's header refuses (`0091:23-29`).

## §2 What the machine may not do

- **It may not hold:**
  - a `failed`, `queued`, `sending` or `outcome_ambiguous` row;
  - a row on a channel that has never produced a receipt;
  - a row accepted before the last receipt heard;
  - anyone, before the founder has answered F-3 and F-4;
  - anyone past the bound he rules.
- **It may not change reach or sending:**
  - it never counts anyone reached because of an incident;
  - it never cancels, delays or suppresses a send, a fallback or a failover;
  - it never closes a restore-reach task. Only a named human closes one.
- **It may not put a `member_ref` into a page or a `degrade.*` seal.**
- **It may not rewrite the incident record:** it never deletes, re-opens or re-dates an incident, and never opens two for one silence.
- **It may not read a Python clock** for any age or threshold.
- **It may not decide F-3 or F-4, or seat a word.**
- **It takes no human act.** No new route and no act exist, except the release act that option A would bring, which is his to choose.

## §3 What a person sees

**The on-call** (the page lane, seam channel; nothing physical is sent until his activation)
- **Today:** in a brownout, one page per high-need task (arm 3), and after hours one per escalation task.
- **With DM-1:**
  - one `receipt_incident` page per silence, shown raw in the machine voice on Dispatch (`Dispatch.tsx:653`), acknowledged by the existing act;
  - high-need pages follow F-3: A none until release; B covered by the incident page; C one each, as today.

**The operator (the last-inch surface)**
- One incident block at the top of `.esccard`, derived only from existing atoms (`.esc`, with `.esc.high` only when the cohort holds a high-need person; `.esckick`, `.escwho`, `.escwhy`, `.escmeta`), carrying the mark "DRAFT, not locked" (`.exportnote`, the `Ledger.tsx:363` precedent).
- Beneath it, the held people: who, which notice, since when. They have no act, because no task exists yet.
- The incident block is checked by a design door (ruling 147).

**Recipients**
- The same texts, links and email fallback.
- What changes is **when a human is sent to them**: an ordinary held person gets one after receipts return plus the settle, or at the bound. A high-need person follows F-3.
- No words change for them.

**Reporter:** nothing.

**Verifier**
- The chain carries `degrade.entered` and `degrade.exited`, card-free with `scope`: when the silence was declared and ended, and the counts.
- The per-person `restore_reach.opened` seals follow at release.
- These verify only once TH-1 covers card-free records.

**Maintainer:** `last_inch` beat counts gain `"incidents"`, and `page` gains `"incident_pages"`. Counts only.

**Two seated sentences become false while anyone is held**
- **The calm** would say "No one is unreached" beside held people. **The build suppresses the calm whenever an incident is open.** That is code, not a new word.
- **The count** "N unreached · a named human is owed" counts only tasks. That is his word; see §7.

**Every word DM-1 needs** (all are DRAFT — not seated, SR-5, except the mark)

| slot | seated? | text |
|---|---|---|
| the mark | seated (his phrase in ruling 147) | "DRAFT, not locked" |
| incident kicker | draft | "receipts silent · held"; with no hold, "receipts silent" |
| incident who | draft | "SMS delivery receipts". "SMS" is his seated `channel:sms`. |
| incident why | draft | "No delivery receipt has come back on SMS since {HH:MM}, and {N} people’s windows ran out in that silence. Their texts were accepted and probably arrived; the machine cannot prove it." Then, with a hold: "Their last-inch tasks wait until receipts return or {M} minutes pass. Anyone below can be reached by hand now." With no hold: "Each has a last-inch task below." |
| incident meta | draft | "silent since {HH:MM} · {N} held · {H} high need", plus "· receipts back {HH:MM}" |
| a held person's row | draft | kicker "held · receipts silent"; why: "their window ran out while the carrier sent no receipts — held, not dropped" |
| a released task's meta fragment | draft | "held while receipts were silent, {HH:MM}–{HH:MM}" |

## §4 The paths

**Product (the builder)**
- `db/migrations/01NN_the_receipts_go_dark.sql` (new): the whole of §1.2.
- `packages/spine/notify/receipts_dark.py` (new): §1.3. This name, not "damper" (`intake/damper.py` exists).
- `packages/spine/worker.py::_sweep`: one call, the `_Partial` wrap, and the counts.
- `packages/spine/notify/restore_reach.py`: the `incident_id` on INSERT (§1.4's link) and the docstring sentences at `:24-33`, `:55-67` and `:103-112`. The HELD predicate comes only with the hold.
- `packages/spine/paging.py`: arm 4, the dict key, and (option B) arm 3's clause.
- `packages/spine/console/escalation_read.py`: a `ReceiptIncident` model, `OpenEscalations.incidents`, the held-people rows, and `Escalation.incident_*` fields.
- `packages/spine/api/console_api.py`: the `console_escalations` docstring only. **No route is added**, so `test_console_route_guard`'s count holds.
- `web/src/console/Escalations.tsx`: the block, the calm suppression and the task meta.
- `ARCHITECTURE_MAP.md`: regenerated.

**Instruments** (ruling 64: a register entry, an ordinary door and a bypass door)
- `packages/spine/tests/test_migrations.py`:
  - the ALWAYS anchor `:1731` (106 at r17) +2, and the RLS anchor `:1737` (64) +1, re-measured at integration after TH-1's and every earlier migration;
  - the docstring's dated line;
  - `ALLOWED_WEAKENINGS["01NN"] = ["DROP CONSTRAINT", "DROP CONSTRAINT"]`, with its authorising comment block;
  - `KNOWN_WIDENINGS += ("01NN", "spine.pages.subject_kind", <latest restater>, ("receipt_incident",))`;
  - whether the send_policy arm counts as a vocabulary widening is measured. 0120's arm has no `KNOWN_WIDENINGS` line.
- `packages/spine/tests/test_access_matrix.py:254`: the surface count +1 (85 at r17), with its sentence.
- `db/apply_harness.py`: live named re-witnesses:
  - a bogus `subject_kind` still refuses (`pages_subject_kind_check`);
  - a malformed damper value refuses (`send_policy_value_is_typed`);
  - the seeded row says PROVISIONAL;
  - DELETE, TRUNCATE and identity changes on `receipt_incidents` refuse by the function's messages.

**Tests (the witness maker)**
- `packages/spine/tests/test_receipts_dark.py` (new; §5).
- `web/src/console/Escalations.test.tsx`: new cases; existing fixtures gain `incidents: []` where `satisfies OpenEscalations` (`:209`).
- `packages/spine/tests/test_governed_handoff.py:3168` and `:3187`: each whole-dict literal gains `'incident_pages': 0`. **This is another unit's witness; the expectation move is disclosed** (D-10).

**Incumbents met, and the lawful move for each**

| instrument | move |
|---|---|
| `test_rls_probe` | Probes the new table by itself (every type is in FILL, `:91-94`). |
| `test_tenant_coherence` | The composite FK satisfies the governed-edge law; RI survives replica mode (measure). |
| `test_schema_immutability` | The table's own function keeps the kept-forever pair at `:465`. ENABLE ALWAYS satisfies the all-triggers law. |
| `test_living_loop` (**bound**) | Unchanged: no organ is added, and its asserts read `["opened"]` (`:853`, `:1785`). Its 4-person campus cannot reach N=10 (measure). |
| `test_console_lexicon`, `DESIGN.md` §11-A20/A35 | Unchanged. |
| `test_statespec` | Unchanged (`degrade.*` are closed-table members with no REFINEMENT, `model.py:754`). |
| `test_human_act_actor` | Unchanged (no human act; option A would change it). |
| `test_notice_templates` | Unchanged. |
| `test_archmap` | `--check`. |
| `test_suite_integrity` | The new class builds its own database. |
| `test_capability_ledger` (bound) | Its file is unchanged; the hand's row words must keep it green. |

- **No bound file changes, so there is no ruling-123 re-binding.** DM-1 imports `test_living_loop`'s harness and edits none of it.
- **No sealed-fifteen path, and no canon** (canon text is drafted in §7 only).
- The records (the register entry, `exchange/PROVISIONAL_SETTINGS.md`, the ledger row and the digest) are the hand's.

## §5 The witnesses, red first

**E-1 (end-to-end): "A receipts silence reaches the on-call once, the operator sees the dependency and the cohort, and when receipts return only the still-silent get a human; the record verifies."**
- **Where:** `test_receipts_dark.py::ReceiptsDark`, on a base carrying SMS-1 and TH-1.
- **Failure mode:** a carrier silence becomes one task and one page per person, or no incident, or a held person dropped.
- **Construction:**
  - `setUpClass` as `test_walked_reach.py::WalkedReach.setUpClass` (`:34-57`): `db_util.start_db()`, `loop.prepare_living_campus(cls)` and the on-call contact.
  - Add K fictional members with 555-01xx SMS contacts, one declared high-need, by `prepare_living_campus`'s own seeding path. The maker reads `test_living_loop.py:404` first.
  - The fixture's policy UPDATEs (`test_notice_page.py::_window` precedent, `:645-650`): `channel_timeout_sms` = 1 minute; `receipts_dark_damper` = `{min_cohort: 3, settle_minutes: 0 …}`. These are stated as fixture configuration.
  - ① Notice A is approved through the route (`WalkedReach._approved`, `:107-116`). A beat dispatches it through `loop.FakeWire`. SMS-1's `FakeWire.report` (NOT FOUND at r17; planned by 4749) plays one `delivered`: this is the baseline receipt.
  - ② Notice B is approved for the cohort. A beat dispatches it; no reports follow.
  - ③ A real wait until the database says `accepted_at + 1 min <= now()`, polled with a 90-s bound that fails by name; about 61 s.
  - ④ A beat, then `GET /api/console/escalations`.
  - ⑤ A second beat changes nothing.
  - ⑥ One cohort member's report is played. A beat follows.
  - ⑦ The route again.
  - ⑧ `LivingLoop._skeptic` on the card's route export.
- **Assertions, in order:**
  1. **The first failure, at ④:** `[i["channel"] for i in r.json().get("incidents", [])] == ["sms"]`. On the base this is `[] != ['sms']`, because the read has no such key (`escalation_read.py:217-227`) and nothing writes one. The beat's own `errors == {}` passes on the base.
  2. Exactly one `receipt_incident` page.
  3. One `degrade.entered` folded in `spine.events`, `card_id` NULL.
  4. Wren, whose number the carrier refuses (`test_living_loop.py:123`), still has a `channel_failed` task and an arm-3 page: **dead is not dark**.
  5. The calm is absent.
  6. Under the ruled hold, no task for held ordinary people. The high-need assertions follow F-3.
  7. At ⑤, no new page, seal or incident.
  8. At ⑥, the incident closes `receipts_returned`, `degrade.exited` is present, and tasks open for the still-silent only, with `incident_id` set.
  9. At ⑧, GREEN with the head pinned.
- **σ:**
  - delete the `sweep_incidents` call in `_sweep`: red at the first assertion;
  - with the hold, drop HELD from the ordinary leg: red at the no-task assertion.
- **Finite:** one real wait (at most 90 s, bounded); no clock override, no trigger disablement, no `session_replication_role`.
- **Seconds:** about 95–110 s (class about 20 s, wait about 61 s, beats, export and CLI; estimated, not measured).

**Isolated witnesses**
- Class `test_receipts_dark.py::ReceiptsDarkRules`, one database, about 20 s plus about 1 s each.
- Rows are seated at their honest states through `test_restore_reach.py::RestoreReach._row`, which `test_walked_reach.py:58` already borrows. The notice fixture is `RestoreReach._notice` (cited by 4749; I did not re-read it).
- The entry is `worker._sweep(conn, tenant_id=…)`, which exists on the base.
- Any witness that reads `spine.receipt_incidents` goes red on the base with `psycopg.errors.UndefinedTable`. That is the named expected red.
- **Each σ must satisfy S2:** the witness maker runs E\* on it, and an isolated witness whose σ E-1 already refuses is folded, not kept.

1. **W-1, the threshold, at the real provisional N=10.** With a baseline receipt seated an hour back, 9 silent lapses open no incident and 10 open one. σ: `>=` becomes `>`.
2. **W-2, no history, no hold.** 20 silent lapses on a channel with no `dlr:` row open no incident, and the tasks open as today. σ: drop the `t_last IS NOT NULL` guard.
3. **W-3, dead is never held.** With an incident open, a `failed` row's person gets `channel_failed` at once. σ: apply HELD to every state. (Only with the hold.)
4. **W-4, high-need per F-3's option.** σ: collapse R5's split onto the held predicate (B/C), or the reverse (A).
5. **W-5, the bound.** An incident row seated with `opened_at` 31 minutes back closes `hold_expired`, seals once, releases, and does not re-open for the same `dark_since`. σ: remove the max-hold arm. (Only with the hold.)
6. **W-6, the settle.** An incident seated with `receipts_returned_at` 14 minutes back stays open; at 16 minutes it closes. σ: close on the first receipt.
7. **W-7, the race.** Two connections run `sweep_incidents` with a thread event (`test_walked_reach.py::test_c`'s pattern): one incident and one seal. The close race gives one `degrade.exited`. σ: drop `ON CONFLICT` or the CAS predicate.
8. **W-8, the table's law.** DELETE, TRUNCATE, identity change, re-open and a second open per channel are each refused. σ: delete one clause of `receipt_incident_moves`. This may instead live in the apply harness (D-9).
9. **W-9, the second campus.** Campus B's open incident holds no one on campus A. σ: drop `i.tenant_id = d.tenant_id`.
10. **W-10 (web, `Escalations.test.tsx`):** an answer with `incidents` non-empty and `escalations` empty renders the block and "DRAFT, not locked" once, and never the calm. σ: render the calm on `escalations.length === 0` alone.

**The module name and its shard**
- `discover()` finds 153 modules at r17; the six shards hold `[26, 26, 26, 25, 25, 25]`.
- **`test_receipts_dark` lands in shard 6 and moves 46 other modules' shards.**
- Measured alternatives: `test_the_receipts_go_dark` (shard 3, moves 13); appending to `test_restore_reach.py` (shard 1, moves 0).
- The partition at DM-1's real base differs, because TH-1 and others add modules. The maker re-computes it and reports every shard's wall against the 1,800-s cap.

## §6 Decisions for the orchestrator

- **D-1, the grain.** First: `(tenant, channel)`, because RLS makes it the only readable grain. Second: a cross-tenant provider detector run by an operator-role job. That is a new role and a new cross-tenant read, and is not recommended.
- **D-2, the signal.** First: "N silent lapses since the last receipt heard, with a receipt history" (one number). Second: a windowed ratio (a window W and a ratio ρ: two more provisional numbers, and more false-trip tuning).
- **D-3, the seals.** First: canon's `degrade.entered/exited`, card-free, sequenced after TH-1. Second: a minted card-scoped word per affected card under ruling 151. That departs from canon §5.8's own word, and the page would still be card-free.
- **D-4, no new organ.** First: inside `_sweep`, because the bound living loop pins the organ list (`:1287-1307`). Second: a new organ plus a ruling-123 re-binding.
- **D-5, the task→incident link.** First: build it. Without it the seated "waiting {age}" (`Escalations.tsx:366-368`) reads minutes for someone held for an hour, and option B cannot exclude covered tasks. Second: omit it, and describe the hold only on the incident block.
- **D-6, the incident page's hours.** First: any-hour, beside arm 3. Canon §8.1 names the channel-failure cluster as a page trigger with no hours clause, and under options A/B the page stands in for high-need pages. Second: after hours only, like arms 1–2 (acceptable only under options C/D).
- **D-7, the witness home.** First: the new module `test_receipts_dark.py`, provided the maker's measured shard walls keep margin under 1,800 s. Second: append the classes to `test_restore_reach.py` (moves 0).
- **D-8, the E-1 clock.** First: a lowered window plus one bounded real wait. Seated past accept moments are not public journey evidence, in `test_walked_reach.py:8-10`'s own words. Second: seat the rows.
- **D-9, where the table's law is witnessed.** First: the apply harness's live named probes (an instrument, and the house form for schema law). Second: W-8 in the module.
- **D-10, `test_governed_handoff`'s two literals.** First: an expectation move judged by the ordinary door, as SMS-1's D-9 does. Second: fold it into the register entry.
- **D-11, the ledger.**
  - No row names B-13 today (grep for damper, cluster, storm or brownout in `CAPABILITY_LEDGER.md`).
  - Whether to add one, and whether adding one falls inside ruling 124's register-metadata hold, is the hand's to check.
  - Draft words: "The channel-failure-cluster detector (B-13): a receipts silence on one channel of one campus opens one sealed incident (`degrade.entered/exited`), one page, and the cohort on the last-inch surface; held persons per F-3/F-4 — witnessed end to end by `test_receipts_dark`".
- **D-12, canon's general half (W3-4):** the pre-track stale-escalation storm (a model brownout; `escalation.sweep_stale`'s per-card tasks). First: plan it as its own unit, DM-2, with a different signal (`spine.provider_health`'s breaker) and a different store (`escalation_tasks`). Second: widen DM-1's `cause` column now. That is speculative, and not recommended.
- **D-13, if F-3 and F-4 are unanswered when TH-1 lands.** Build DM-1a (the §1.8 default; its migration without `max_hold_minutes`). DM-1b follows with the hold and a small migration adding the `max_hold_minutes` key. If he has answered first, it is one unit and one migration.

## §7 Forks for the founder

**F-3: during a receipts silence, what does a high-need person's page do?** (ruling 4 against canon's B-13)
- **Ruling 4, quoted:** "unreached HIGH-NEED pages the named human immediately at timeout", and "restore-reach task opens IMMEDIATELY at timeout".
- **Canon:** "holding per-recipient timers … when … receipts are dark", and §8.1: "the SLO then measures from cluster resolution".
- **Ruling 128's precedent,** for emergencies: "one page that says how many emergencies are waiting; every episode still needs its own claim and keeps its own clock; discovery is never delayed". EM-3, `PROGRAM-PHASE-1.md:348-357`, is its unbuilt unit.

**The options, by what each person experiences:**
- **A, canon's letter: hold everyone.** High-need people get no task and no page of their own until receipts return, the bound passes, or a named human releases them (a new act; a word used by both machine and human, which needs his ruling). The on-call gets one page. **The most-at-risk person waits as long as the outage lasts.**
- **B, hold ordinary; high-need tasked on time; one page for the incident.** Each high-need person's task opens at their own 30 minutes and is listed first. The on-call gets one page per silence naming the count. **A high-need person who lapses after that page gets no page of their own.** A per-beat count page on EM-3's mechanism is a later refinement.
- **C, hold ordinary; high-need tasked and paged one by one.** Ruling 4 and arm 3 are unchanged, plus the incident page. The on-call gets 1 + H pages.
- **D, no hold for anyone.** The incident and page are added; every task and page proceeds. This is the storm, now explained.

**Recommendation:**
- **First, B.** It keeps each high-need person's task at ruling 4's timeout ("discovery is never delayed"), follows his newest paging precedent (ruling 128), and cures the pager storm canon exists to prevent.
- **Second, C.** It is literal to ruling 4 and needs no arm-3 change.
- **What can be built without him:** everything in §1.8 (option D's machinery).

**F-4: is the hold bounded?**
- Canon's W3-4: "per-card timers held while the shared cause is live". Canon's B-14: "an indefinite visible hold is a drop with a dashboard entry".
- **First:** bounded at `max_hold_minutes` = 30, provisional.
- **Second:** unbounded while the silence lasts, with a named human's release act, which becomes owed.
- **Tradeoff:** a bound returns the task storm after 30 minutes of a long outage; unbounded delays ordinary people for as long as the outage lasts.

**Provisional numbers** (ruling 72; the hand sets them, he ratifies weekly, and they are entered in `exchange/PROVISIONAL_SETTINGS.md`; no such file exists at r17, `85434a0e` or C)
- **`min_cohort` = 10.** If a healthy carrier returns a receipt for a fraction q of accepted texts independently, ten silent lapses with no receipt at all between them happen by chance with probability (1−q)^10, which is below 1/1000 for q ≥ 0.5 (0.5^10 = 1/1024). Carrier-correlated gaps break the independence. What would change it: the pilot's measured DLR fidelity and latency (canon: "measured empirically at pilot").
- **`settle_minutes` = 15.** Canon B-14's reconciliation-window seed (`ARCHITECTURE.md:820`), the same class of wait: evidence from a provider API that was degraded.
- **`max_hold_minutes` = 30** (only with F-4's first option). The shortest ratified window (ruling 4's SMS 30). An ordinary held person's time to a human is at most their window plus 30 minutes plus one beat.

**Words to seat:** the table in §3. He also rules whether the seated count "N unreached · a named human is owed" should count held people; draft: "{n} unreached · {h} held while receipts are silent · a named human is owed".

**Canon prose** (his; ruling 95; ruling 151 covers cells, not prose)
- If he takes B or C and a bound, `ARCHITECTURE.md:857-859` no longer describes the build.
- Draft for his words: "…holding ordinary recipients' per-recipient timers — for at most the ratified hold — only when the evidence says delivery likely succeeded and receipts are dark; a high-need recipient's timer is never held: their task opens at their own timeout and the cluster's single page names them."

## §8 The cut

**Sequence**
1. **Prerequisites** (not DM-1's units):
   - SMS-1 landed (its `FakeWire.report` and `record_dlr(channel=, wire=)` are what E-1 uses);
   - the held per-card fix (ruling 162, landing maker 4772 in flight), then VF-1, then TH-1 (its migration `01NN_the_chain_has_a_head.sql`);
   - F-3 and F-4 answered in the digest, or D-13's split.
2. **DM-1/W, the witness maker (not the builder).**
   - Base: the integration tip carrying 1.
   - Files: `test_receipts_dark.py`, `Escalations.test.tsx`, `test_governed_handoff.py:3168`/`:3187`.
   - Done: `SPINE_TEST_WORKER=<id> python3 -B -m unittest packages.spine.tests.test_receipts_dark` ends `FAILED`, with only §5's named first failures (E-1's `[] != ['sms']`; UndefinedTable where stated). `npm --prefix web test` fails only W-10.
3. **DM-1/B, the builder.**
   - Files: every product and instrument path in §4, in the next migration slot at integration.
   - Done:
     - the same module command ends `OK`;
     - the incumbent modules (`test_migrations`, `test_access_matrix`, `test_rls_probe`, `test_tenant_coherence`, `test_schema_immutability`, `test_paging`, `test_restore_reach`, `test_walked_reach`, `test_console_escalations`, `test_governed_handoff`, `test_living_loop`, `test_journey_3_recipient_guided`) end `OK`;
     - `python3 -B tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`;
     - `npm --prefix web test` and `npm --prefix web run build` pass;
     - the apply harness prints its new probes.
4. **Doors:**
   - an ordinary door on 2 and 3;
   - a bypass door on the instrument changes ("does this bind unreviewed bytes or weaken the instrument?" → NO);
   - a design door on the incident block (derived from `DESIGN.md`, no new visual language, the mark present).
5. **The hand:** the register entry, the provisional-settings entries, the ledger decision (D-11), the digest lines (F-3, F-4, words, numbers, canon draft), and the landing in queue order.

**Who owns which file:** the witness maker owns the test files; the builder owns the product and instrument files; the hand owns the records.

**Beside other work:** the witnesses can be written while TH-1 is being built, stacked on its tip. The build cannot land before TH-1.

**The smallest honest sequence to rulings 167 and 168, without DM-1**
- **167:** U3 (the SES adapter to its seam) → SB-1 (ruling 171; before U5) → U5 (the signed webhooks, including SES events) → his activation steps → one real row, `dispatched`.
  - One row cannot reach N=10, and a lapse of it opens one task.
  - Ruling 167's option keeps "all SMS … on the fake wire until a pilot".
- **168:** the production timestamp signer (ruling 138) → the three graded local-authority runs → his timestamp activation → one 60-minute run against both authorities. No receipts are involved.
- **DM-1 belongs on the pilot's SMS-activation path:** SMS-1 → U5 → TH-1 → DM-1 → U6 → ruling 136's question → his switch (`PLAN-V2-ERRATA-1.md:110-115`; ruling 161's selected option).

## §9 What I could not establish

- **Shard walls.** Per-shard wall seconds at r17, or at DM-1's base, so whether moving 46 modules stays under 1,800 s. The maker's full-oracle run measures it.
- **Existing tests tripping the detector.** Whether any incumbent test class seats at least 10 silent lapses after a receipt on one channel and so would trip the detector. That needs the code; the builder runs §8.3's module list.
- **The living campus.** The exact seeding path for added cohort members in `prepare_living_campus` (`test_living_loop.py:404`); not read.
- **TH-1's final design.** Errata are pending (door 4760, the docket's 18:08:57Z line), and whether its head checkpoint covers `degrade.*` and card-free `page.*` rows exactly as I assume. Its plan says card-free records are covered "at or below a covering row's head".
- **SMS-1's and U5's landed bytes.** SMS-1's (`FakeWire.report`, `record_dlr`'s new parameters) and U5's (whether a Twilio `sent` leaves any durable trace; by `ERRATA-1.md:86-87` it is "acknowledged, not recorded, and counted").
- **Two incumbent guards not read whole:** `test_console_design`'s rules for the new DOM, and `test_console_escalations`'s shape assertions.
- **Whether the send_policy arm needs a `KNOWN_WIDENINGS` line.** `test_migrations`' widening detector decides; 0120's arm has none.
- **Whether AC-15's worst-night trace needs W3-4's pre-track damper.** It names "model brownout" (`GROUNDWORK.md:319-322`), but its eleven perturbations and sixteen assertions are Part F lists no permitted source carries.
- **A latent defect, not DM-1's.** `restore_reach._policy` builds `dict(cur.fetchall())` with no `ORDER BY version` (`:335-338`), so a second version row of a timeout would be read in an unordered way.
- **DLR latency and fidelity** for any real carrier, which is the basis of every number above.
- **C's rulings file is uncommitted.** Its BATCH 12–14 lines may still move before they are committed.

## Closure

- **Worktree:** `<S>/4769/wt` (detached at `d3c31be4`) had no changes (`git status --porcelain --ignored` printed nothing). It was removed with `git worktree remove --force` (rc 0), and `worktree list | grep -c scratchpad/4769` gives `0`.
- **Scratch:** one comparison file I made (`<S>/4769/arch_main_849_875.txt`, canon lines 849–875 of `main`) was deleted. `<S>/4769/` is empty.
- **Container:** none was ever created, and `docker ps -a --filter name=spine-intake-test-pg-4769` printed nothing.
- **Not done:** no database, no test run, no network, no `gh`, no push, no commit, no stash, no `cd`, no `pkill`.
- **What ran:** only `git` reads, `grep`/`sed` reads, and one Python partition computation against my worktree with `sys.path[0]` set to it.
- **Walls:** no walled path opened. `sheets/PAGE_LANE.md` is cited only as named by 0120, 0121 and 0122. The vault was not opened. The data is fictional.
- **The harness refused nothing.**
- **Written:** nothing but this hand-back.
