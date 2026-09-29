*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the investigator's hand-back message: the harness's standing instruction to sub-agents refuses a report file, and the investigator did not route around that. The harness indents every line of a hand-back by two spaces; that indentation is removed here and nothing else is changed.*

# INVESTIGATOR 4685 — THE PLAN for the ride-back ask (G-LS-1) and ruling 76's accessible-entrance story (G-LS-2)

## Basis

- **Interrupted and resumed.** A network failure stopped this run at about 01:02 IST, some forty-five minutes in. I resumed from what I had already read and established and did not start over. After resuming I re-measured the tips below. My scratch `…/scratchpad/4685/` holds three files (`shards.py`, `shards2.py`, `cutc_mods.txt`): parse scripts and a module list, nothing else.
- **W2** (`~/.codex/worktrees/platform-landing/Libration AI Platform`): `git rev-parse HEAD` → `9887e5b5f7db25fbf9efd8c1d5be397813971d72`, the expected tip, unmoved when re-read after the resume. `git status --short` printed nothing (clean).
- **Cut C** was read only as immutable commits from W2's object store:
- `2360c01182caf70b08b7f98855fc0b6a2a4f0f72` (the performer with its cure). `git diff --stat HEAD 2360c011` → 6 files: `ARCHITECTURE_MAP.md`, `design/console/DESIGN.md`, `test_governed_handoff_races.py`, `test_living_loop.py`, `triage/handoff.py`, `worker.py`.
- The cure branch now ends at `276fde735d2e0a0aef960a2f956c703a3ca380c2`. `git diff --stat 2360c011 276fde73` → `ARCHITECTURE_MAP.md | 5 ++---`, one file only, confirming the orchestrator's message. It is unjudged.
- **Records checkout C** (`~/Work/.libration-platform-worktrees/claude-continuation-20260923`) is at `7edaf192377837d1bfe63608a97ef3d81270d344`. Read there:
- `exchange/PRESUMED_RULINGS.md` PR-126 whole (:1413–:1419), with PR-81, PR-116, PR-124 and PR-125;
- `exchange/HANDOFF-2026-09-29-cut-c-performer.md` whole;
- INV-4681's `REPORT.md` (:110–:111, :278–:279, :296–:340);
- contract 4650's opening (`session-prepared-2026-09-25/makers/governed-handoff-CONTRACT-4650.md` :1–:20).
- **Effort.** My definition pins extra-high; the founder asked for high. I ran as defined.
- **Walls.** No walled path was opened. Every repository-wide `git grep` carried `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. Nothing under `~/Work/Libration Docs` was read. I ran no container, no database test and no network, wrote nothing outside scratch, and dispatched no agent.
- **One slip, disclosed.** One read-only command began with `cd /tmp 2>/dev/null;` against the no-`cd`-in-chains rule. It changed nothing and wrote nothing.
- **Line numbers** below are W2 unless marked C (records checkout) or 2360c011.
- **Line numbers rot.** A maker re-greps every one before using it.

---

## §0 What exists

### 0.1 The mechanisms this unit reuses or meets

| mechanism | path::symbol:line | what it does, in its own words |
|---|---|---|
| attestation store | `packages/spine/verification.py::attest_verification:191` | "A NAMED OPERATOR attests that the work holds, under a ratified reason code, with typed evidence — and the card's resolve axis takes its last edge." |
| the floor class | `verification.py::FLOOR_CLASS:176` = `"operator_attestation"` | :174–175: "The only class this act can select — the person-facing two are the sends' (arcs 4b/4c)." |
| the weakening | `verification.py:380–393` | Refuses a person-facing leaf without `override_reason`: "attesting it instead is a WEAKENING to the floor class". |
| the gap it names | `verification.py:36–40` | "which is the ride-back and sample SENDS (arcs 4b/4c: a governed send class under AC-2 whose words need the founder's seating act, and whose return path is F-009, open on his desk). Until a send exists there is no ask to have declined, no window to have waited out, and no honest reachability fact for this act to read." |
| the leaf read | `verification.py:263–345` | Newest `claim.ratified`/`claim.reratified` first, else the newest routing seal carrying `issue_class` (F-010 (A)). |
| the console attest route | `packages/spine/api/console_api.py::console_attest_verification:3306` | Maps `LookupError` → 404 `_FLAT_MISS`, `ValueError` → 409 with the store's own sentence. |
| the console close | `console_api.py::console_close_work_order:3397` | "a `done` cause walks the card's resolve track to `work_done` … and nothing past it — no `verification.*` word". |
| the two `work_done` producers | `workorder/store.py::_walk_to_work_done:282` (commit at :297); `assign/store.py:503` | Both reach `work_done` through `commit_action(... "resolve_work_done" ...)`. |
| the state engine | `packages/spine/route/apply.py::commit_action:156` | "Under the card lock, in its own transaction (a savepoint inside a caller's), it hydrates every axis from the rows … and seals the literal `REFINEMENT` maps". |
| the notice page | `packages/spine/api/app.py::notice_page:986` | Looks up `spine.delivery_projections.page_token` joined to `spine.notices` (:1060–:1070). "An unknown token is a flat 404: no enumeration oracle" (docstring). Raises `HTTPException(404, "no such notice page")` at :1075. Headers `Referrer-Policy: no-referrer`, `nosniff`, `no-store` at :1126–:1128. |
| the page markup | `app.py::_notice_html:1228` | Server-rendered, no script: `<html lang=en>`, charset, viewport, `<title>`, `<h1>`, and "If this is an emergency, call 911." at :1314. |
| the GET-writes-nothing precedent | `app.py::email_stop_confirm:1378` / `email_stop_record:1403`; `EMAIL_STOP_REFUSED:1326` | "WHY A GET WRITES NOTHING. Mail scanners … fetch every link in a message with no human near it"; one refusal sentence "for a forged link, a used one, another campus's … and the loser of two racing POSTs" (:1319–:1325). |
| the page token | `db/migrations/0073_…_page_gets_its_token.sql:37–43` | `page_token uuid NOT NULL DEFAULT gen_random_uuid()` + `delivery_page_token_unique` (:42–43). Frozen: `test_notice_page.py:858` expects `RaiseException` on UPDATE. |
| the approval token (NOT a page token) | `packages/spine/notify/token.py::issue_token:243`, `::load_token:333` | `load_token` is "THE ONLY LAWFUL PRODUCER OF AN `ApprovalToken`". `issue_token` reads `spine.approvals.snapshot_digest` and refuses when it is NULL ("a token over nothing binds nothing"). |
| the notice fence | `packages/spine/notify/dispatch.py::claim_for_send:704`, `::proceed_to_wire:738`, `::_notice_of:650` | `_notice_of` refuses every non-notice rail item: "this fence authorizes notice sends, and §5.7's rail carries other side effects it must not pretend to have checked" (:686–691). |
| the notice send | `packages/spine/notify/send.py::run_send:522` | "recipients come from the approval's own sealed snapshot" (header :13–15). Link built as `body = f"{rendered}\n{base}/n/{page_token}"` (:1008), `base` from `SPINE_PAGE_BASE_URL` defaulting to `https://notice.example.edu` (:965). |
| consent | `send.py::_consent_why:254` | Takes `(member_ref, channel, endpoint)` legs and returns why ∈ `declaration_revoked`/`no_endpoint`/`opted_out`/None. It reads the member belief and the endpoint's own suppression (Q-37). "Routine and elevated honor the opt-out" (Q-38, docstring). |
| suppression store | `send.py::record_endpoint_suppression:1248` | "SUPERSEDE-THEN-INSERT, and ONLY when the endpoint's state actually changes." |
| the SMS seam | `packages/spine/notify/sms.py::SmsAdapter:36` | `wire: str`; `send(*, endpoint, body, client_ref) -> str`; `SendRefused` / `SendAmbiguous` (:10–19). |
| SMS intake | `app.py::sms_inbound:706` | `reporter_ref=body.from_number` (:790), `source_channel=SMS_CHANNEL` (`"member_sms"`, :228). "A spoofable From header could not honestly claim more" (:717). STOP handled first; `("START", "UNSTOP", "YES")` → START (:754). |
| web intake | `app.py::create_report:624` | The reporter_ref is "A self-asserted contact so a named human can reach back. Its trustworthiness is stated by the tier, never assumed" (:207–208). Tier `unverified` (:130–142). |
| `{place}` | `packages/spine/notify/templates.py::_place:289`, `::render:416` | "EXACTLY ONE" entity, read through the `NAMEABLE` gate from `graph.nodes`. Any other count raises `NoLawfulTemplate`. `entrance` is NAMEABLE (`understand/prompts.py:478–481`, sealed, read-only). |
| the freeze read | `packages/spine/notify/freeze.py::_refuse_under_freeze:108` | "Missing PLATFORM row = FROZEN (fail closed); absent CAMPUS row = unfrozen." The switch-read SQL lives only here, wrapped in a confession-specific sentence. |
| the beat | `packages/spine/worker.py::beat:1625`; `organ("dispatch", …):1694` | "An organ whose seam is not configured reports `unconfigured`". The notice rail filters `side_effect_type = 'notice.dispatch'` (:816–827). `_Partial:1208`. `RATIFIED_PER_BEAT = 10` at :876. |
| the fold's human census | `packages/spine/store/fold.py::HUMAN_ACT_LITERALS` (set begins :80) | "LITERALS THAT EXIST TO RECORD A NAMED HUMAN'S ACT. They REFUSE to fold without one". `report.received` is seated as "the REPORTER's own filing". |

### 0.2 The store's states and what its constraints admit (quoted)

**Card resolve track (`packages/spine/statespec/model.py`).**
- `work_done` has exactly two exits: `resolve_verified` (`work_done → verified_resolved`, :454–456) and `close_unverified` (:311–319). The latter's guard is "`s.base is Base.ACTIVE and s.resolve is Resolve.WORK_DONE and s.protect is Protect.PROTECT_COMPLETE and terminals_unblocked(s)`".
- There is no backward edge off `work_done`.
- `reopen_for_correction` fires only from `REOPENABLE` = `{RESOLVED, RESOLVED_PENDING_PROOF, CLOSED_UNVERIFIED, CLOSED_NOT_CAMPUS}` (:55–58).
- `REFINEMENT`: `"resolve_verified": ("verification.confirmed",)` (:832), `"close_unverified": ("verification.unobtainable",)` (:817), `"no_impact_determination": ("impact.assessed",)`.

**The closed literal table.**
- 0002 seats five `verification.*` words: `class_selected, ride_back_sent, sample_sent, confirmed, unobtainable` (`0002_sealed_store.sql:81–87`; `ride_back_sent` at :85). The model mirrors them at `model.py:738–740`.
- **`verification.negative` exists in neither.** My `git grep` of it over the tree (walls excluded) found it only in prose: `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md:190`, the two seated/draft files, and `exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md:384`.
- Canon: "A literal not in this table does not exist; adding one is a versioned schema act" (`ARCHITECTURE.md:1067–1068`).
- 0091's caution: "Minting vocabulary is a founder act — the 0076/0079/0084 precedent, each one a ruling" (`0091_…:82–83`).

**The verification map (`0005_releases.sql`).**
- The twelve `reporter_ride_back` leaves (:195–206).
- `('verification-map/v0','window','nonresponse_hours','72')` (:255).
- `('verification-map/v0','floor','negative_rule','zero_unresolved_negative_responses')` (:253).
- The release row reads "localized defaults + mandatory promotion" (:30).
- The six attestation reason codes (:256–261), including `reporter_declined_and_no_sample_population`.
- Every release table is INSERT-only under an ENABLE ALWAYS trigger (:283–307).

**Notices and deliveries.**
- `spine.notices` requires `FOREIGN KEY (tenant_id, card_id, audience_idx) REFERENCES spine.audiences` (`0003:124–125`), so every notice sits on a protect-track audience slot.
- `approval_before_flight CHECK (state NOT IN ('approved','dispatching','notice_active') OR approval_id IS NOT NULL)` (`0004:59–61`).
- `spine.delivery_projections.notice_id uuid NOT NULL` with `FOREIGN KEY (tenant_id, notice_id) REFERENCES spine.notices` (`0006:107–120`).
- `delivery_honesty_ceiling` (`0006:124–125`). No delete or truncate (`0070:90–100`).

**Approvals.**
- `spine.approvals` columns: `card_id NOT NULL, approver_ref, reason, rendering_hash bytea NOT NULL, artifact jsonb NOT NULL, snapshot_digest bytea` (nullable) (`0006:18–30`).
- `approvals_insert_only` (BEFORE UPDATE/DELETE/TRUNCATE, ENABLE ALWAYS, `0006:190–193`).
- `approvals_approver_ref_is_visible` and `approvals_reason_is_visible` (`0107:241–251`).
- No INSERT trigger ties an approval to a notice or snapshot.
- Every production reader of `spine.approvals` reaches it through `n.approval_id` from `spine.notices`: `app.py:1066`, `console_api.py:2738`, `notice_read.py:300`, `confession.py:137,1637`, `dispatch.py:264,378,529,900,1010`, `living_candidate.py:167`, `reassess.py:227`, `restore_reach.py:626`, `send.py:560`. The one writer is `compose.py:851`. Neither Cut C commit names `spine.approvals`.

**The outbox and consent tables.**
- `spine.outbox`: `lease_shape CHECK (state <> 'claimed' OR (claimant IS NOT NULL AND lease_expires_at IS NOT NULL AND claimed_epoch IS NOT NULL))` (`0002:187–209`).
- `spine.member_contacts` is supersede-only and undeletable (`0069:23–52`).
- `spine.reports.reporter_ref text` is nullable; `source_channel` includes `member_sms` since `0078:28`.

**Protect track.**
- A zero-audience estimate "RESTS at `impact_estimated`: its ending is `no_impact_determination`, the operator's judgement this orchestrator does not make" (`notify/draft.py:163–166`; cf. :95–98).
- `lifecycle.py:190` calls it "a named operator's act".
- My grep for `no_impact_determination` outside `statespec/` and tests found **no producer**.

### 0.3 What is witnessed today, and by which test

- **Attestation**:
- `test_verification.py::Attestation`, 20 tests; e.g. `test_a_WEAKENING_to_the_floor_records_its_five_fields_or_is_REFUSED:540` with `access.entrance`.
- Its fixtures seat `member_web` reports with `'mallory.witness@example.edu'` (:244–248, :467, :680).
- The E\* loop-ends test attests with `"override_reason": "no sample send exists yet; the fix is proven on the panel, not by asking"` (`test_living_loop.py:2554–2560`) on the stub leaf `utility.electric_power` (`_confident:170`), an `affected_sample` leaf.
- **The loop-ends test's stand-ins**:
- `record_poll(` at `test_living_loop.py:2545`;
- the protect `UPDATE` at :2571–2573;
- the campus re-anchor `_one_authority:2578`.
- Its docstring names all three (:2651–2660).
- **`/n/{token}`**:
- `test_notice_page.py::NoticePage` (15 E\* per capability map :310), including `test_a_BOGUS_token_is_a_flat_404_no_enumeration_oracle:557` and `test_the_TOKEN_is_a_capability_the_schema_freezes:858`;
- `EmailStopLink:868`, including `test_a_FORGED_or_USED_link_is_REFUSED_flat_and_WRITES_NOTHING:1104` and `test_two_RACING_POSTs_of_one_link_one_STOPS_the_other_REFUSED_flat:1155`.
- **Accessibility of `/n/{token}`**: NOT FOUND. `test_notice_page.py` has no accessibility assertion (grep for `lang=`, `title`, `a11y`: none). `web/src/a11y.test.tsx` inspects the React route tree only (:229–:304).
- **Human-act census**: `test_human_act_actor.py::test_the_VERIFICATION_words_are_REFUSED_without_their_human_BY_NAME:810` and `::test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED:737`.
- **`verification.ride_back_sent`**: zero producers.

### 0.4 Where the brief's measured claims hold, and where I found otherwise

**Held.** Every path:line in the brief's "measured" list, except where noted below:
- `FLOOR_CLASS:176`, `attest_verification:191`;
- `notice_page:986`, `issue_token:243`, `load_token:333`;
- `proceed_to_wire:738`, `run_send:522`;
- `console_api.py:3306`, `0002:85`;
- `test_living_loop.py:2545`/`:2571`;
- `_consent_why:254`, `record_endpoint_suppression:1248`;
- rulings 90/89/76/71/77/72 at :1038/:989/:573/:390/:601/:425;
- `STANDING_AUTHORITY.md:95`;
- capability map :310, :463, :464.

**Found otherwise:**
1. **The window is RATIFIED, not provisional.**
 - `0005:255` `nonresponse_hours` `72`;
 - `GROUNDWORK.md:788` "| 11 | Verification (ride-back) window | 72 h | §5.4 |";
 - `FORKS.md:406–407` "a response within the ratified 72h window (Registry seed 11)".
 - Ruling 72 says "a provisional row never replaces a ratified value" (`RULINGS_2026-09-24.md:451–452`).
2. **`issue_token`/`load_token` are the approval (type-lock) token, not the page link.**
 - The `/n/{token}` capability is `delivery_projections.page_token` (0073).
 - `issue_token` cannot serve an ask: it refuses a NULL `snapshot_digest`, and an ask has no impact snapshot.
3. **`proceed_to_wire`/`run_send` cannot carry an ask.** The fence refuses non-notice items (`dispatch.py:686–691`), and a notice needs an audience slot on the protect track (`0003:124–125`).
4. **PR-126 (6) says "the ride-back touches neither" the performer nor `worker.py`** (C `PRESUMED_RULINGS.md:1417`). That does not hold for this design.
 - The ask must be driven by a beat (DECIDE and DRIVE are separate powers, `worker.py:777`).
 - So it adds one `organ(...)` call to `worker.beat`, and one element to the living loop's stopped-before list (`test_living_loop.py:1286–1288`).
 - Cut C changes both at 2360c011: the `emergency_handoff` organ, and "emergency_handoff" prepended to that list.
5. **`verification.negative` does not exist** (0.2), and a NO cannot "reopen" through the state model (0.2). The "(which reopens through correction machinery, per the map)" is F-009's option text (`FORKS.md:432`), not its ruling (:453–458).
6. **The sample is not G-LS-1's.**
 - G-LS-1's row (`exchange/CAPABILITY_LEDGER.md:153`) names only "The ride-back ask".
 - L-S5.verify (:132) ascribes "The reporter ride-back and the sample sends" to G-LS-1.
 - No ledger row names the sample alone.
 - This plan covers only §1's words. The sample (§2 of the seated file) is its own unit.
7. **The twelve ride-back leaves and the twelve seated questions are set-equal.** A leaf without a seated question cannot occur while `verification-map/v0` is in force. I parsed 0005's INSERT rows and §1's table: 12, 12, symmetric difference empty.

---

## §1 The design

### 1.1 The shape, in one paragraph

A named human approves one ask per card after the work is recorded done. That act inserts an existing kind of approval (a `spine.approvals` row: named approver, visible reason, the hash of the exact words approved) and one row in a new table, `spine.ride_back_asks`, and seals `verification.class_selected{class: reporter_ride_back}`. A new worker organ, `ride_back`, sends each approved ask once on the SMS seam (fake wires only), with the founder's seated SMS and a per-ask opaque link. The reporter opens `/n/{token}`: a GET renders the seated lead, the leaf's ONE seated question and three buttons, and writes nothing. A body-less POST to `/n/{token}/yes|no|unsure` records the answer in one transaction:
- YES seals `verification.confirmed{class: reporter_ride_back}` through `commit_action("resolve_verified")`;
- NO seals the new literal `verification.negative` and moves nothing (FF-C);
- "I can't tell from here" seals nothing, records the first such answer on the row, and leaves the window running.

`attest_verification` refuses where the reporter can be asked, is being asked, said NO, or let the ratified 72 h window lapse. A lapsed window ends in `closed_unverified`, which is the next unit's (1.9).

### 1.2 The ask row: migration `0128` (number allocated at landing, SR-3; ruling 88, `RULINGS_2026-09-24.md:978–979`)

**`spine.ride_back_asks` columns:**
- `ask_id uuid PK DEFAULT gen_random_uuid()`
- `tenant_id uuid NOT NULL REFERENCES spine.tenants`
- `card_id uuid NOT NULL`, FK `(tenant_id, card_id) → spine.cards`
- `report_id uuid NOT NULL`, FK `(tenant_id, report_id) → spine.reports` (the unique pair exists: `reports_tenant_report_unique`, `0004:88–89`)
- `approval_id uuid NOT NULL`, FK `(tenant_id, approval_id) → spine.approvals` (`approvals_tenant_approval_unique`, `0006:37–38`); `UNIQUE (tenant_id, approval_id)`
- `leaf text NOT NULL`
- `channel text NOT NULL CHECK (channel = 'sms')`
- `page_token uuid NOT NULL DEFAULT gen_random_uuid() UNIQUE`
- `state text NOT NULL CHECK (state IN ('approved','sending','sent','outcome_ambiguous','suppressed','failed','answered','lapsed','withdrawn'))`
- `claimant text`, `sending_at timestamptz`, `provider_ref text`, `wire text`, `window_ends_at timestamptz`, `answer text`, `answered_at timestamptz`, `unsure_at timestamptz`, `why text`, `created_at timestamptz NOT NULL DEFAULT now()`

**CHECKs:**
- `(state = 'answered') = (answer IS NOT NULL)`
- `answer IS NULL OR answer IN ('yes','no')`
- `state NOT IN ('sent','outcome_ambiguous','answered','lapsed') OR window_ends_at IS NOT NULL`
- `state NOT IN ('sending') OR (claimant IS NOT NULL AND sending_at IS NOT NULL)`
- `state NOT IN ('suppressed','failed','withdrawn') OR spine.is_visible_text(why)`

**Index:** `UNIQUE (tenant_id, card_id) WHERE state IN ('approved','sending','sent','outcome_ambiguous')`, so at most one open ask per card.

**RLS:** `ENABLE`, `FORCE`, and `CREATE POLICY tenant_isolation … USING (tenant_id = spine.current_tenant())`, the house form (`0069:36–39`).

**No endpoint column.** The bytes go to `spine.reports.reporter_ref`, read at send time, so no new person-data column exists and a shred of the report reaches the ask (§9).

**Triggers** (two, both `ENABLE ALWAYS`):
- a row trigger BEFORE UPDATE OR DELETE that:
- refuses DELETE;
- refuses any change to `ask_id, tenant_id, card_id, report_id, approval_id, leaf, channel, page_token, created_at`;
- refuses a change to `window_ends_at` or `answer` once non-NULL;
- admits only these state moves: `approved → sending | suppressed | withdrawn`; `sending → sent | failed | outcome_ambiguous`; `sent | outcome_ambiguous → answered | lapsed | withdrawn`; plus the one same-state write `unsure_at` NULL → value on `sent | outcome_ambiguous`.
- a statement trigger BEFORE TRUNCATE that refuses.
- `sending → approved` is refused. An ask whose bytes may have left is never re-sent.

**Also in 0128:**
- `INSERT INTO spine.event_literals (literal, namespace, added_version, note) VALUES ('verification.negative','verification','0128-ride-back/v1', <note citing F-009 (A) "a Yes or No seals confirmed or negative" (FORKS.md:453–458) and ruling 90's "NO means it did not (seals `negative`)" (SEATED_SENTENCES:17)>)`. These are his words; 0091's caution is met by his naming the word (§6 D-11 flags it for the door).
- The `schema_migrations` row.

### 1.3 The acts, each with its transaction, locks and failures

**Lock order, everywhere:** the card row `FOR UPDATE` first, then the ask row `FOR UPDATE`. That is `verification.py`'s law (:156–163): "THE CARD LOCK IS TAKEN ONCE, FOR UPDATE, FIRST". Every writer of an ask takes the card lock first, so the attestation path's plain read of asks under its card lock is serialized with every ask write.

**All time comparisons use the database's `now()`**, never a Python clock (`dispatch.py`'s "one clock for a fact about time", `current_epoch:244`).

**(a) APPROVE: `ride_back.approve_ride_back(conn, *, tenant_id, card_id, approver_ref, reason)`.** One transaction:
1. `assert_session_tenant`; card `FOR UPDATE`.
2. Require `(base, resolve) = ('active','work_done')`.
3. Leaf via the helper extracted from `attest_verification:263–345` (same F-010 (A) order; one copy).
4. Class from `spine.verification_map` must be `reporter_ride_back`.
5. `askable()` (1.7) must be true; else refuse with its why.
6. No open ask exists. The partial unique index is the fence behind this check.
7. Render the words (1.5) and refuse on `NoLawfulTemplate` or on PII (`pii.non_fictional_pii`, the templates' own check).
8. `artifact = {template: "ride-back/v1", leaf, sms: <rendered SMS without link>, lead, question, labels, recipient: {"report_id": …}, channel: "sms", link_rule: "{base}/n/{token}"}`, by ref only.
9. `rendering_hash = token.commit_fields(...)` over those fields (`token.py:459`).
10. `INSERT spine.approvals (card_id, approver_ref, reason, rendering_hash, artifact, snapshot_digest=NULL)`, then `INSERT spine.ride_back_asks (… state 'approved')`.
11. Stage `verification.class_selected {class: "reporter_ride_back", leaf, leaf_source, ask_id, approval_id, actor: approver_ref, _actor: {type: human, ref: approver_ref}}`.
12. Commit.

Idempotency and failures:
- A second approval finds the open ask under the lock and refuses; a racer that slips past meets `UniqueViolation`, and the route answers 409.
- A crash anywhere rolls the whole act back.

**(b) SEND: the organ `ride_back`, `ride_back.sweep(conn, *, tenant_id, adapter, claimant)`.** It is placed after `dispatch` and before `chain` in `worker.beat`, and gated on the SMS adapter seam exactly as `dispatch` is (`worker.py:1694–1697`). Per beat, each ask is isolated in its own `try`, and the organ raises `_Partial` with its report when some asks moved and one raised (the worker's convention, `worker.py:1208`; Cut C's R4).

Passes, in this order:
1. **RECOVER.** `sending` rows with `sending_at <= now() - PROVISIONAL stale_sending_seconds` move to `outcome_ambiguous`. `window_ends_at = now() + nonresponse_hours` is read from `verification_params` (never a literal). The pass seals `verification.ride_back_sent {…, outcome: "outcome_ambiguous", recovered: true}`. Death between the `sending` commit and the record cannot be told from bytes-left-then-death (`sms.py:15–19`), so the row says it does not know. It never re-sends.
2. **LAPSE.** `sent | outcome_ambiguous` rows with `window_ends_at <= now()` move to `lapsed`, recorded on the row only. Sealing is the next unit's (1.9).
3. **WITHDRAW.** Open asks whose card is no longer `('active','work_done')` move to `withdrawn` with `why = 'card_moved'`, on the row only.
4. **SEND**, oldest `approved` first, at most `worker.RATIFIED_PER_BEAT` (:876) per beat:
 - **T1**, one transaction:
   1. card `FOR UPDATE`; ask `FOR UPDATE`; require `state = 'approved'`.
   2. Card must still be `('active','work_done')`; else move to `withdrawn('card_moved')`.
   3. The freeze is read through the switch-read extracted from `freeze.py:136–144`. If either switch is frozen: leave the ask `approved`, count `frozen`, and end T1.
   4. Overlay `engaged | contact_attempted`, or report `shield_level = 'elevated'`: move to `withdrawn(why)`.
   5. Recompute the words and compare with `approvals.rendering_hash`. On a mismatch, move to `withdrawn('words_changed')`, the SEC-17 analogue (`ARCHITECTURE.md:614–619`).
   6. Consent: `_consent_why(cur, tenant_id, legs=[(reporter_ref, 'sms', reporter_ref)], urgency='routine', safety_adjacent=False, harm_correction=False)`. On a why, move to `suppressed(why)` and seal `delivery.endpoint_suppressed {ask_id, channel, why}`.
   7. Otherwise `UPDATE … SET state='sending', claimant, sending_at=now() WHERE state='approved'`.
   8. Commit.
 - **Wire**, no transaction open (the contract `dispatch.py` states: "`proceed_to_wire` is never inside the atomicity-law transaction"): `adapter.send(endpoint=reporter_ref, body=f"{sms}\n{base}/n/{page_token}", client_ref=str(ask_id))`, with `base` read as `send.py:965` reads it.
 - **T2**, one transaction:
   1. card `FOR UPDATE`; ask `FOR UPDATE`.
   2. `sending → sent` on accept: `provider_ref`, `wire = adapter.wire`, `window_ends_at = now() + nonresponse_hours`; seal `verification.ride_back_sent {ask_id, leaf, class, channel, wire, outcome: "gateway_accepted", window_ends_at, approval_id}`.
   3. `→ failed(why)` on `SendRefused`, with no seal (D-8).
   4. `→ outcome_ambiguous` plus the window and the seal with `outcome: "outcome_ambiguous"` on `SendAmbiguous`.
   5. Commit.

Failures:
- The worker dies in T1: rollback; retried next beat.
- The worker dies between T1 and T2: RECOVER.
- The DB refuses: that ask's error goes in the report and the beat continues.
- The seam is absent: `unconfigured`.
- Two workers: the `WHERE state='approved'` CAS lets one win; the loser's `rowcount 0` counts `lost_race`.
- The clock moved: `now()` only.
- A human acts at the same moment: the card lock serializes them.
- The freeze has one residual window, between T1's commit and the wire. It is the same as `dispatch.py`'s after-proceed window; named, not closed.

**(c) ANSWER: `ride_back.answer(conn, *, tenant_id, token, word)`.** Called by `POST /n/{token}/{word}`. One transaction:
1. A plain SELECT of `card_id` by `page_token`; then card `FOR UPDATE`; ask `FOR UPDATE`.
2. Refuse, one shape (1.4), unless: ask `state IN ('sent','outcome_ambiguous')`, `window_ends_at > now()`, card `('active','work_done')`, and `word ∈ {yes, no, unsure}`.
3. `unsure`: `UPDATE … SET unsure_at = now() WHERE unsure_at IS NULL`. Idempotent; no seal; the window keeps running.
4. `yes`: `state='answered', answer='yes', answered_at=now()`; then `commit_action(conn, tenant_id, card_id, "resolve_verified", {class: "reporter_ride_back", leaf, ask_id, answer: "yes", "_actor": <D-6>}, expect_base="active", expect_resolve="work_done")`, which seals `verification.confirmed` and moves the card to `verified_resolved`. This is the same shape as `verification.py:407–410`.
5. `no`: `state='answered', answer='no'`; stage `verification.negative {class, leaf, ask_id, answer: "no", _actor}`; no card move (FF-C).
6. Commit.

Two racing answers are serialized by the card lock: the second sees `answered` and is refused. A crash rolls back, and the answer can be given again.

**(d) ATTEST.** In `attest_verification`, under its lock, after the map read at :346–358, when `mapped == 'reporter_ride_back'`, read the card's newest ask and refuse with a `ValueError` when any of these holds:
- no ask exists and `askable()` is true;
- an ask is `approved | sending | sent | outcome_ambiguous`;
- the newest ask is `answered` with `no` (the `negative_rule` floor, `0005:253`);
- the newest ask is `lapsed` ("a card cannot wait out a person-facing window and call silence an attestation", `MERGED_DRAFTS_PROPOSAL.md:249–250`).

`failed`, `suppressed`, `withdrawn` and not-askable fall through to today's recorded weakening. The route already maps this to 409 with the store's sentence (`console_api.py:3355–3359`).

The store is the one enforcement site: every caller routes through it, and the console route is its only production caller. `verification.py:29–48` ("…CANNOT BE ENFORCED YET") gets a dated in-place strike and correction in the file's own `~~…~~` convention.

### 1.4 The token

- **What it is:** 122 random bits (`gen_random_uuid()`), one per ask, frozen by the row trigger.
- **What it names:** the ask row, which names the card, leaf, report and approval.
- **What it never reveals:** it encodes nothing. The page shows no reporter ref, no number, no card id, no approver and no time.
- **Where it never appears:** in any seal, the export, a log or the organ's return.
- **Lifetime:** the ratified window, `window_ends_at` = accept + 72 h, from `verification_params`, compared with `now()`.
- **Answers:** single YES/NO; `unsure` does not spend it.
- **One refusal shape:** a second answer, a forged token, another campus's token, an expired window, a card that moved, and an unknown answer word all get the existing flat `HTTPException(404, "no such notice page")` (`app.py:1075`). GET and POST alike write nothing.

### 1.5 The page

**GET `/n/{token}`.** `notice_page` keeps its delivery lookup. On a miss only, it looks up `spine.ride_back_asks.page_token` with `state IN ('sent','outcome_ambiguous')` and `window_ends_at > now()`, and renders; otherwise the same 404 as today.

**Markup**, following `_notice_html`: `lang=en`, charset, viewport, no script, the same three headers. The body carries:
- the seated lead with `{place}`;
- a `<form>`/`<fieldset>` whose `<legend>` is the leaf's seated question;
- three native `<button type=submit>`s, each with `formaction="/n/{token}/yes|no|unsure"`, carrying the seated labels "Yes", "No", "I can't tell from here". The apostrophe is ASCII 0x27, verified by `od -c` on SEATED:17 and :34.

**POST `/n/{token}/{word}`** takes no body, because `pyproject.toml:9–14` (sealed) carries no `python-multipart`, so FastAPI form parsing is unavailable (D-4). It renders the seated "Thank you. That is recorded against your report."

**Words** are constants in `ride_back.py`, copied byte for byte (D-5). `{place}` = `templates._place(conn, tenant_id=…, entities=[the card's single entity])`, where the entity is the newest ratification's `entities` (`triage/ratify.py:187`) or else the routing seal's `reached` (`route/resolve.py:166`). Any count other than one refuses.

**No leaf without a seated question can occur** (0.4 item 7). If a future map release adds one, approval refuses ("no seated question for …") and the card is not askable.

### 1.6 Sealing, and what each seal claims

| literal | when | actor | payload (no person-data, no token) |
|---|---|---|---|
| `verification.class_selected` | approval | the approving human (HUMAN_ACT) | class `reporter_ride_back`, leaf, leaf_source, ask_id, approval_id |
| `verification.ride_back_sent` | the fake wire's accept, or ambiguity | `system_job` / `verification.ride_back` | ask_id, leaf, class, channel, wire, outcome, window_ends_at, approval_id |
| `delivery.endpoint_suppressed` | a STOPped reporter at send | `system_job` | ask_id, channel, why (D-9) |
| `verification.confirmed` | YES | D-6 (human) | class `reporter_ride_back`, leaf, ask_id, answer |
| `verification.negative` (new) | NO | D-6 (human) | class, leaf, ask_id, answer |

`verification.negative` joins `HUMAN_ACT_LITERALS` (`store/fold.py`). It has no `REFINEMENT` row: it is a closed-table member with no action, `report.received`'s precedent (`model.py:700`, :755).

### 1.7 "Can be asked": the one predicate (`ride_back.askable(cur, tenant_id, card_id) -> (bool, why)`)

Read under the card lock. True only when all of these hold:
1. the map's class for the card's leaf is `reporter_ride_back`;
2. the card is `('active','work_done')` with overlay not in `{engaged, contact_attempted}`;
3. exactly one report on the card, with `shield_level = 'default'`, `source_channel = 'member_sms'`, and a visible `reporter_ref` (FF-B's first recommendation);
4. an `impact.assessed` exists for the card, and nobody beyond the reporter was found: the newest ordinary-lineage `spine.impact_snapshots.recipient_count` is 0; or it is 1 and the one person, resolved by `send._signed_audience` (`send.py:413`), has a live SMS contact equal to the report's `reporter_ref` (D-10; the map's promotion rule, `MERGED_DRAFTS_PROPOSAL.md:251–252`, `0005:30`);
5. `_consent_why(... urgency='routine' ...)` returns None.

The channel is SMS, one of Phase 1's two (ruling 71).

Whys it can return: `not_ride_back_class`, `not_work_done`, `emergency_overlay_live`, `elevated_card`, `not_one_report`, `not_an_sms_report`, `no_reporter`, `no_assessment`, `people_beyond_the_reporter`, `opted_out`, `no_endpoint`.

### 1.8 STOP and consent

- The ride-back is **routine**. Its own seated words say "Reply STOP to opt out of routine texts." (SEATED:12).
- Q-38 has routine honor an opt-out (`send.py` `_consent_why` docstring).
- **An opted-out reporter is not askable at approval** (`opted_out`). The operator then attests with a reason code and override (a recorded weakening, as today).
- **A STOP that lands between approval and send** makes the organ move the ask to `suppressed('opted_out')` and seal `delivery.endpoint_suppressed`. No bytes leave.
- **The record says so** on the row and in that seal.
- **`sms_inbound` is unchanged.** A texted "YES" is a START synonym (`app.py:754`); a texted "NO" becomes a new report (FF-E).

### 1.9 The window's end

- `lapsed` is a row fact in this unit.
- The card's lawful end is `close_unverified`, whose guard needs `protect_complete` and `terminals_unblocked` (`model.py:311–319`) and whose word is `verification.unobtainable` (:817).
- The seated §3 disposition "closed unverified" goes with it.
- **It is the NEXT unit's (U-CU)**:
- No producer of `close_unverified` exists (grep: none outside statespec and tests).
- X-11 requires every terminal to be proof-finalized before it commits (`ARCHITECTURE.md` §5.9 terminal law), which belongs to the terminal organ (`worker.py::_terminal:1386`).
- G-LS-1's words do not include it.
- **Until U-CU lands, a lapsed card holds at `work_done`.** It is visible only through the attestation refusal and the absence of `confirmed`. §8 orders U-CU next.

### 1.10 G-LS-2: the story, by beats and routes only

**The campus.** A fresh module database: its own `setUpClass` with `db_util.start_db()` (`db_util.py:52`) and its own campus seeded on the `prepare_living_campus` pattern (`test_living_loop.py:404`). It has:
- an `entrance` node;
- a `route_to` edge with `{"issue_class":"access.entrance"}` to a duty seat;
- one member reporter with SMS contact `+1555016x` and an `example.edu` email;
- the campus timezone.

**The walk:**
1. `POST /webhooks/sms/inbound` (the reporter; FF-B's first recommendation).
2. BEAT: a stub mind answering `access.entrance` and the entrance entity (the loop's disclosed seam, `test_living_loop.py:58–59`).
3. The audience is exactly the reporter (D-13). The notice is approved by route; a BEAT sends it on both fake wires; the notice is resolved by route, so protect completes organically (`lifecycle.py` `complete_protect`).
4. Assign, then acknowledge.
5. Console close with cause `done`. This retires `record_poll`.
6. Answer the stale clock.
7. The operator's attestation is refused (409).
8. Approve the ask by route (FF-A's first recommendation).
9. BEAT: the organ sends.
10. The member GETs and POSTs `yes`.
11. BEAT with the local-TSA `sign` and `trusted_ca_pem`: the terminal organ moves the card to `resolved`.
12. The export route writes a file; the published CLI runs in its own process with `--ca` and `--head` and prints `GREEN:`.

**No protect `UPDATE`; no `record_poll`; no re-anchor.** Every beat passes the real `sign`, and the database holds no fake-signed card.

**If the engine cannot yield an audience of exactly the reporter on a lawful fixture** (`declared_dependencies.target_kind` admits only `'asset','route','space','service'`, `0006:178–179`), the fallback is a zero-audience card. That needs a producer for `no_impact_determination`, and there is none. **That is a finding: for the map-true zero-audience shape, protect completion has no organic producer** (0.2). It would be its own unit (U-NI).

### 1.11 Provisional numbers (ruling 72; each recorded in `exchange/PROVISIONAL_SETTINGS.md` by the hand)

- `stale_sending_seconds`: proposed 300 s, PROVISIONAL. It must exceed the adapter's slowest call (`send.py` header's `mark_ambiguous` floor).
- The per-beat bound reuses `RATIFIED_PER_BEAT`. No new number.
- The window is ratified (72 h): not provisional, never a literal in code.

---

## §2 What the machine may not do

- **Never sends:**
- without a `spine.approvals` row by a named human for that ask;
- to a STOPped endpoint (routine);
- into a live emergency overlay;
- on an elevated card (the shield seat does not exist: "elevated cards run verification through the shield officer + named backup", `MERGED_DRAFTS_PROPOSAL.md:257`);
- under either freeze;
- with words whose hash differs from what was approved;
- more than once per ask. `sending` is never returned to `approved`.
- **Never seals:**
- `confirmed` from a GET, from `unsure`, after the window, on a moved card, or with class `operator_attestation`;
- `ride_back_sent` for a clean refusal;
- `unobtainable` (U-CU's).
- **Never decides:**
- promotion to `affected_sample` (it withholds the ask instead);
- what a NO does to the card (FF-C);
- which web reporter is the person (FF-B).
- **Never claims:**
- that the reporter personally answered. The answer came through the link sent to the reporter's number (D-6);
- that a fetch is a read;
- reach from a fake wire. Every accept is a fake's (ruling 71).
- **Never composes or parses:** it never composes a member-facing sentence (constants plus `{place}` only) and never parses a texted reply (F-009 (A)).
- **Never lets an operator attest** over an open ask, a NO, or a lapse.
- **Never reaches a real person.** Fake adapters only; fictional numbers `555-01xx` and `example.edu` (ruling 20).

---

## §3 What a person sees

- **Reporter.**
- One SMS carrying the seated sentence plus the link.
- A page: the lead, one question, three buttons. After answering, the seated thank-you.
- Uncertain: nothing they can see says whether a NO changes anything (FF-C).
- Next: answer, or say "I can't tell from here" and come back within 72 h.
- A reopened spent or expired link gives the flat refusal ("no such notice page").
- **Operator (console, API-only for verification):**
- the approve route (FF-A) and its 409 refusals, each naming the why;
- the attest route's new 409 sentences;
- the card ledger shows `verification.class_selected`, `ride_back_sent`, `confirmed` / `negative` **raw** (lexicon `null`, `web/src/console/lexicon.ts:307–311`) with their actors (`console/ledger.py:180`).

D-6's first recommendation keeps the reporter's identity out of those actor refs.
- **Maintainer:**
- `beat()["ride_back"]` = counts `{sent, ambiguous, failed, suppressed, frozen, withdrawn, lapsed, recovered, lost_race}`, or `unconfigured` without the SMS seam;
- errors per ask under `errors["ride_back"]`.
- **Verifier:** the export carries the seals in 1.6 in chain order, with no endpoint and no token. The published CLI is literal-agnostic (`verifier/verify_libration_export.py:438–449` read literals as strings), so no verifier change is needed.

**Words the unit needs, and whether they are seated:**

| word | status |
|---|---|
| carrying SMS | SEATED (`SEATED_SENTENCES_2026-09-24.md:12`) |
| page lead | SEATED (:15) |
| `access.entrance` question (and eleven others) | SEATED (:21–32) |
| buttons "Yes", "No", "I can't tell from here" | SEATED (:34; label spelling per :17) |
| after an answer | SEATED (:35) |
| page `<title>` | **NOT SEATED** (FF-D) |
| a safety line on the page | **NOT SEATED for this page** (FF-D); the SMS's seated first sentence exists; `app.py:1314`'s line is the notice page's |
| the page's refusal | **NOT SEATED**; uses the existing `"no such notice page"` (`app.py:1075`) |
| `event:verification.negative` headline | **NOT SEATED** → `null`, raw |
| `event:verification.ride_back_sent` | not seated → `null`, raw |
| `event:verification.class_selected` / `confirmed` headlines | SEATED (:63–64) but **not wired** (lexicon `null`); not wired by this unit (FF-D: the `{actor}` fill for a reporter, SEATED:5 "never by a person's name") |
| attest/approve 409 sentences | machine sentences like the store's existing refusals (`verification.py:208–398`), not lexicon |

---

## §4 The paths

**U-RP (the product unit).** Migration: yes, the next free number at landing (0128 if nothing lands first).

| path | why |
|---|---|
| `db/migrations/0128_<name>.sql` | 1.2: the table, RLS, triggers, `verification.negative` |
| `packages/spine/ride_back.py` (new) | words, `askable`, `approve_ride_back`, `sweep`, `answer`, page render |
| `packages/spine/verification.py` | the refusal (1.3d); the extracted leaf/class helper; the dated docstring correction |
| `packages/spine/api/app.py` | the GET fallback in `notice_page`; `POST /n/{token}/{word}` |
| `packages/spine/api/console_api.py` | `POST /api/console/cards/{card_id}/ride-back` (gated; only if FF-A = A) |
| `packages/spine/worker.py` | one `organ("ride_back", …)` after `dispatch` |
| `packages/spine/notify/freeze.py` | extract the switch read into one function used by `_refuse_under_freeze` and the organ |
| `packages/spine/store/fold.py` | `verification.negative` into `HUMAN_ACT_LITERALS` |
| `packages/spine/statespec/model.py` | `verification.negative` into `CLOSED_LITERALS` (no action) |
| `ARCHITECTURE.md` | one cell in §5.7's closed table (D-11) |
| `web/src/console/lexicon.ts` | `'event:verification.negative': null` |
| `design/console/DESIGN.md` | §11 A35/A20 re-derived (PR-118's precedent) |
| `ARCHITECTURE_MAP.md` | regenerated |
| `packages/spine/tests/test_ride_back.py` (new; written by U-RW) | the witnesses |
| incumbent tests | as below |

No sealed path is on the list.

**Incumbent instruments met, and the lawful move for each:**
1. **`test_migrations`.**
 - ENABLE ALWAYS anchor 104 (`test_migrations.py:1715–1719`) → measured (2 expected); ENABLE RLS 63 (:1721–1725) → measured (64 expected); the docstring gets a dated paragraph.
 - `test_migrations_exist_and_gapless:1478`.
 - `test_rls_law_every_table:1879`: tenant_id, ENABLE, FORCE and a policy are required.
 - `test_no_silent_weakening_after_migration_zero:1565`: 0128 drops nothing.
2. **`test_tenant_coherence`.** Governed FKs 50 (:284–285) → measured, three composite edges expected. RI triggers 440 (:380–381) → measured, +16 expected by the message's own ×4 rule. Each comes with a dated entry.
3. **`test_rls_probe`.** It probes the new table from the catalog at run time (header :9–11). No edit. A red "not probed" is cured in the table, never in the probe.
4. **`test_access_matrix`.** Surfaces 84 → 85 (:251–252) with a dated entry, "granted to no matrix role" as 0127's.
5. **`test_assignment_words`.** Mirror (:71) and canon table (:87) both gain `verification.negative`.
6. **`test_console_lexicon` + `DESIGN.md` §11.** `test_the_map_is_TOTAL…:439`, `test_A35_carries_exactly_the_unmapped_words:765`, `test_A20…:784`.
7. **`test_human_act_actor`.** `HUMAN_ACTOR_SITES` gains `ride_back.py` with its measured count of `"human"` constants and its literals (:737–806).
8. **`test_notice_templates` OnlyReader.** `ride_back.py` must not contain `spine.notice_templates`, `t.body` or `SELECT body` (:1780, :1794–1795). No move.
9. **`test_living_loop`.** The stopped-before list (:1286–1288) gains `"ride_back"` at its position. **A checker change** under PR-115's conditions: register entry, ordinary door, bypass door, revert, digest. The founder admits the register entry (C handoff :47).
10. **`test_archmap`.** `test_the_committed_map_is_the_tree:161`: regenerate.
11. **`test_suite_integrity`.** The new module builds its own DB, with no skip and no duplicate method names (:59–:282).
12. **`test_console_route_guard`.** The new console route is gated by `require_operator` (no `RATIFIED_PUBLIC` entry, :84). `/n/…` lies outside its scope.

Also re-run:
- `test_notice_page` (18 tests; the bogus-token 404 must still hold);
- `test_verification` (its `member_web` fixtures are not askable under FF-B's first recommendation; measure);
- `test_statespec` (`REFINEMENT` ⊆ closed; :280–292);
- `test_fictional_register`;
- the E\* set in the full oracle.

**U-S (G-LS-2):**
- `packages/spine/tests/test_ride_back_story.py` (new).
- No product path, unless the measurement in 1.10 fails; then U-NI (a console route for `no_impact_determination`) is its own unit, with `test_human_act_actor`'s `MIXED` classification for `impact.assessed`.
- E\* admission is the hand's dated append in `exchange/TESTING_DOCTRINE.md` §8, not the maker's.

---

## §5 The witnesses, red-first

**Module and shard.** Everything is in `packages/spine/tests/test_ride_back.py` except W13. Replicating `statespec_shards.partition` (`evals/statespec_shards.py:268–284`, `HEAVY` at :155–156) over both W2's and 2360c011's module lists (153 each), I computed:
- `test_ride_back` lands in **shard 3**; `test_ride_back_story` lands in **shard 4**;
- `test_governed_handoff` stays in **shard 6**;
- adding either name reassigns **43** of the 153 existing modules to a different shard. That is inherent to the alphabetical round-robin.

**Runtime.** Not measured. For scale only, the inventory measured container build plus migrations at "≈ 15 s of every DB module", locally at `cc207fd5` (`exchange/investigations/testing-inventory-INV-4507.md:169`).

**Finiteness, for every witness:** no skip, no clock override, no trigger disablement. The published CLI runs under `timeout=600` (the loop's precedent). The race witness uses a `threading.Event` wait bounded at 10 s, and reaching the bound is a failure that says so.

**Fixtures:**
- `test_living_loop.py::prepare_living_campus:404` (pattern), `::LivingLoop._understanding:513`, `::_confident:170`, `::_scripted_prompt:203`;
- `::LivingLoop._authority:2491` and `::_skeptic:2597` (borrowed as journey 5 borrows, `test_journey_5_verifier_establishes.py:117–131`);
- `test_notice_page.py::Adapter:72` (records `(endpoint, body, client_ref)`);
- `test_living_loop.py::FakeMail:156`.

**E1 — `ReporterIsAsked.test_the_REPORTER_is_ASKED_and_a_STRANGER_VERIFIES_the_ANSWER`**
- *Failure mode:* work recorded done is closed by an operator's attestation while the reporter could be asked, and the reporter's answer never reaches the proof.
- *Construction:* SMS report by route → BEAT (stub mind, zero audience) → assign / acknowledge / console close / stale answer by routes → **attest → expect 409** → approve by route (FF-A) → attest → 409 → BEAT with `Adapter` → exactly one SMS whose body equals the seated SMS with `{place}` filled, plus `\n{base}/n/{token}` → GET page → POST `unsure` (card unchanged, nothing sealed) → POST `yes` → POST `yes` again → 404 → BEAT with `sign` → export route → CLI GREEN with the head pinned.
- *Surfaces:* route status codes, `Adapter.sent`, page HTML, card tuple, and the verified chain: `verification.class_selected{class: reporter_ride_back}` → `ride_back_sent` → `confirmed{class: reporter_ride_back}` in order, and no `operator_attestation` on the card.
- *First assertion to fail before the build:* the first attest's `assertEqual(status, 409)`, which gets 200. It must be this one because it uses only routes that exist today and is the refusal G-LS-1 names.
- *σ:* delete the refusal hunk in `attest_verification`.

**I1 — attestation predicate matrix** (refuses / allows).
- *Failure mode:* the refusal fires where the reporter cannot be asked, or misses where they can.
- *Rows:* refused for askable-no-ask, open, NO and lapsed; allowed (with override) for a `member_web` report, opted out, elevated, two reports, audience beyond the reporter, `failed` and `suppressed`.
- *Construction:* direct fixture INSERTs of cards, reports and asks (the `test_verification.py:236–249` pattern).
- *First red:* the askable-no-ask row's 409.
- *σ:* the `ask open` branch removed.

**I2 — one refusal shape.**
- *Failure mode:* a forged, used, other-tenant, expired, moved-card or bad-word token either seals or tells a stranger which it was.
- *Assertion:* every GET and POST gets 404 `"no such notice page"`, and the row, staging and card are unchanged.
- *First red:* the approve route's 404 (route absent) at construction.
- *σ:* drop the `window_ends_at > now()` clause in `answer`.
- The expired case uses a fixture INSERT of a `sent` ask with a past `window_ends_at`, which is lawful at the schema (the trigger governs UPDATE).

**I3 — NO.**
- *Failure mode:* a NO seals `confirmed`, moves the card, or can be overwritten.
- *Assertion:* `verification.negative` staged; the card stays `('active','work_done')`; a second answer is refused; attestation is refused.
- *σ:* polarity inverted (`no` → `resolve_verified`).

**I4 — "I can't tell from here".**
- *Failure mode:* the third answer seals or spends the link.
- *Assertion:* nothing staged; `unsure_at` set once; a later `yes` seals `confirmed`.
- *σ:* `unsure` sets `state='answered'`.

**I5 — STOP.**
- *Failure mode:* bytes reach a number that said STOP.
- *Assertion:* STOP by route after approval, then BEAT → `Adapter.sent == []`, the ask `suppressed`, `delivery.endpoint_suppressed` staged; attestation then accepted with override.
- *σ:* the organ skips `_consent_why`.

**I6 — freeze.**
- *Failure mode:* an ask flies under a freeze.
- *Assertion:* freeze route → BEAT → nothing sent, ask `approved`; lift route → BEAT → exactly one sent.
- *σ:* the organ skips the switch read.

**I7 — race.**
- *Failure mode:* two workers double-text one person.
- *Construction:* two `sweep` calls in threads; the first adapter blocks on an Event.
- *Assertion:* exactly one `send`.
- *σ:* the CAS without `WHERE state='approved'`.

**I8 — crash between the commits.**
- *Failure mode:* a `sending` row is re-sent or stranded.
- *Construction:* fixture INSERT of a `sending` row older than the provisional age, then BEAT.
- *Assertion:* `outcome_ambiguous`, sealed with `recovered: true`, no `send` call.
- *σ:* recovery moves the row to `approved`.

**I9 — the words and the page.**
- *Failure mode:* a byte not his; a page carrying a person; a GET that writes.
- *Assertion:* each constant is found byte for byte in `exchange/SEATED_SENTENCES_2026-09-24.md` §1, read from disk (`test_notice_templates.py:522`'s precedent). The page carries no endpoint, reporter ref or card id; carries the three headers, `lang`, a `<legend>`, and three native buttons. A GET leaves the table unchanged.
- *σ:* one byte of a constant.

**I10 — words changed after approval.**
- *Failure mode:* an approval replayed onto different words.
- *Construction:* a new graph release relabels the entrance between approval and BEAT.
- *Assertion:* nothing sent; `withdrawn('words_changed')`.
- *σ:* skip the rendering-hash recheck.

**I11 — who is never asked.**
- *Failure mode:* the machine asks into an emergency, an elevated card, a multi-report card or a card with no single place.
- *Assertion:* approval returns 409 with the why, and nothing is written.
- *σ:* drop the overlay/shield guard in `askable`.

**E2 (U-S, `test_ride_back_story.py`)** — the story of 1.10.
- *First red before U-RP:* the approve route's 404. After U-RP, before any story-specific cure, it is whatever the measurement in 1.10 shows.
- *σ set:* the organ's send removed; the refusal removed; the console close forced to 409.
- It must stay red under each. No other witness is claimed to refuse those.

The E\* redundancy column for each I-witness is owed with U-RP's σ runs (the doctrine's §3). A witness that proves REDUNDANT with E1 is folded, by the doctrine, never on opinion.

---

## §6 Decisions for the orchestrator

- **D-1. Own table, not notices or deliveries.**
- Evidence: 0.2 (the notice → audience FK; delivery `notice_id NOT NULL`); `_notice_of`'s refusal.
- First: `spine.ride_back_asks`. Second: none lawful.
- **D-2. The rail.**
- First: the ask row is its own rail (one CAS). Precedent: 0127's class-specific `spine.emergency_handoff_outbox` (`0127:208`).
- Second: `spine.outbox` with `side_effect_type 'verification.ride_back'` (§5.7's "rail for all", `dispatch.py:651–654`; the notice organ filters its type at `worker.py:816–827`), coordinated with plan 4684's reaper.
- **D-3. The path.**
- First: the same `/n/{token}` with a miss-branch fallback (F-009 (A) "on the existing `/n/{token}` pattern", FORKS.md:454–455; G-LS-1's words).
- Second: a sibling `/r/{token}`, which keeps `notice_page` byte-identical.
- **D-4. Body-less POST paths.** `pyproject.toml:9–14` (sealed) has no form parser. No alternative without his act.
- **D-5. Words as constants with a byte-equality witness.**
- First: that.
- Second: template-store rows. That needs a new table, because 0103's selection key is `(urgency, harm_correction)` (`templates.py:36–43`).
- **D-6. The answer's actor.**
- First: `{type: human, ref: "reporter-of:<report_id>"}`, a role naming the report, with no new person ref in the chain or on the console ledger.
- Second: `reporter_ref`, exactly as `report.received` seals it (`intake/intake.py:141`).
- **D-7. The third answer.** Record `unsure_at` once, so the seated "That is recorded against your report." is true.
- Alternative: show it without recording, which would be false.
- **D-8. A clean refusal.**
- First: `failed` on the row only, named as a gap (0091's precedent: "the task ROW is the record and the seal awaits his word", `0091_…:82–84`).
- Second: reuse `delivery.state_changed`.
- **D-9. A STOPped reporter at send.**
- First: reuse `delivery.endpoint_suppressed` with `{ask_id, channel, why}`.
- Second: row only.
- **D-10. Promotion read literally.** Ask only when the engine found nobody beyond the reporter (1.7 item 4). This is his ratified text ("PROMOTE to affected_sample when the engine finds people beyond the reporter", `MERGED_DRAFTS_PROPOSAL.md:251–252`). Recorded here so he can overturn it; not a fork.
- **D-11. The canon cell and the literal.**
- The hand appends `negative` to §5.7's table as PR-116 did (commit `f5c4a84d`; C `PRESUMED_RULINGS.md:1332–1339`), declared in the landing.
- The door should see the tension: "`ARCHITECTURE.md` is edited by him alone (77)" (`RULINGS_2026-09-24.md:635–636`, in BATCH 4's scope note), and 0091's "Minting vocabulary is a founder act". This plan reads the word as his (F-009 (A); ruling 90).
- Second: he adds the cell himself.
- **D-12. Sequencing against PR-126 (6).** U-RP touches `worker.py`, `test_living_loop.py`, `DESIGN.md` §11 and the map, all of which Cut C changes.
- First: build U-RP on the integrated Cut C tip.
- Second: base it on `276fde73` and re-cut after integration.
- U-RW (tests only) may start now.
- **D-13. The story's audience.**
- First: reporter-alone. It meets AC-1's notice leg on the same report (`GROUNDWORK.md:258–262`) without promotion. Measure first.
- Second: zero audience plus U-NI.
- **D-14. No `db/apply_harness.py` probe for 0128.** The module's witnesses carry it.
- Second: a `probe_0128` like `probe_0127_governed_handoff:204`.
- **D-15. The loop-ends test keeps its stand-ins.** The story is added beside it. Their deletion is a checker change under the doctrine's §6.

---

## §7 Forks for the founder

**FF-A — What authorizes a machine-initiated ride-back?**
- *What canon says:*
- "every send in the system, without exception, is an approved, sealed, testable one" (`ARCHITECTURE.md:372–374`).
- The sibling reporter-only class: "Clarify sends are their own send class with their own lock: reporter-only audience, template-bound, **operator-approved in v1** (pre-approved-template automation is a later ladder rung)" (:263).
- Contract 4650 §1: "A change to who may authorize a real class, recipients/content, human hold release or institutional promises is the precise reserved fork" (C `…/makers/governed-handoff-CONTRACT-4650.md:11`).
- *No ruling grants an approver.* Ruling 90 seats the words: "Nothing here sends" (SEATED:5). F-009 (A) rules the return path.
- *Options:*
- (A) a named operator approves each ask after work is done: U6's v1 shape, and `class_selected` gets its human;
- (B) a standing per-campus authority ratified by a named human: 0127's artifact precedent, "a later ladder rung";
- (C) the work-done close is itself the approval: that close can be THEIR record or a machine done (ruling 115), with no human;
- (D) his seating is the standing approval: this widens ruling 90.
- *Tradeoff:* (A) costs one human act per card, and a quiet-veto risk if nobody acts (no clock exists on `work_done` today). (B) is faster, and the machine asks unwatched.
- *Recommendation:* first (A), second (B).
- *Without waiting:* all of U-RP except the console route; the witnesses whose first red is independent (E1's first assertion, I9's word checks). The route itself waits.

**FF-B — Which reporter may be asked?**
- *Evidence:* the web `reporter_ref` is "A self-asserted contact so a named human can reach back" (`app.py:207`), tier `unverified`. The SMS From is "spoofable" (:717).
- *Options:*
- (1) SMS reporters only, on the number that texted;
- (2) also web reporters whose `reporter_ref` names a live, consented `member_contacts` row, accepting that a self-asserted ref can direct a text to another member;
- (3) the raw web ref as an endpoint (unconsented).
- *Recommendation:* first (1), second (2).
- *Without waiting:* everything, with (1). Under (1), G-LS-2 enters by `POST /webhooks/sms/inbound`, not the `POST /api/reports` the ledger's G-LS-2 row names (`CAPABILITY_LEDGER.md:154`, a description, not a ruling).

**FF-C — What does a NO do to the card?**
- *What F-009 (A) rules:* "a Yes or No seals confirmed or negative" (`FORKS.md:456–457`).
- *What the floor says:* "one credible 'not fixed here' splits scope or reopens, never averages away" (`MERGED_DRAFTS_PROPOSAL.md:268–269`).
- *What the model allows:* no edge off `work_done` but verify and close (0.2).
- *Options:*
- (a) seal only; the card holds at `work_done`, attestation refused;
- (b) a new resolve edge `work_done → in_progress` sealed by the negative: an amendment to §5.9 in his hand;
- (c) let it lapse to `closed_unverified`: false, since the reporter answered;
- (d) let an operator attest over it: a convenience downgrade.
- *Recommendation:* first (b), second (a).
- *Without waiting:* (a) is built. A NO card holds visibly (fictional data only) until he rules.

**FF-D — Words not seated.**
- The page `<title>` (accessibility needs one). I recommend he seat one; until then, render the seated question verbatim as the title.
- A safety line on the page. I recommend the SMS's seated first sentence verbatim.
- A refusal sentence (the flat `"no such notice page"` stands meanwhile).
- The `verification.negative` headline.
- How `{actor}` fills in "Verified: the fix held, attested by {actor}." for a reporter's YES (SEATED:5 and :64).
- The discrepancy between SEATED:66 ("his phrasing of the three classes is owed") and ruling 90's "Seat both headlines and the three class phrasings as drafted" (`RULINGS_2026-09-24.md:1050–1051`).
- *Without waiting:* all build with `null`/raw console words and the existing refusal.

**FF-E — Texted replies to the ride-back.** A texted "YES" is a START synonym (`app.py:754`). A texted "NO" files a new one-word report, answered "Your report was received." (:814–816).
- *Options:*
- (1) leave it, disclosed (F-009 (A) chose no parsing);
- (2) point a bare YES/NO from a number with an open ask at the link: free-text classification on a safety channel, F-009 (B)'s rejected class.
- *Recommendation:* first (1).
- *Without waiting:* everything.

**FF-F — His own lane's question.** "Where his own lane already holds a leaf's ride-back question, his stands" (SEATED:3). I cannot read his lane. The sweep map rates this "Not blocking: the seated row governs until he strikes it" (`evidence/maps/sweep-2-…:108`).

---

## §8 The cut

0. **Now, to the founder, in one batch:** FF-A (it gates the route and the witnesses that need an ask); FF-B, FF-C, FF-D, FF-E and FF-F beside it. None blocks U-RW.
1. **U-RW (witness maker; tests only; one new file).**
 - Off W2 now. It uses a database, so it counts in PR-126 (8)'s four.
 - Done:
   - E1 and I1–I11 are red at their named first assertions with 0 errors (`Ran N … FAILED (failures=N)`);
   - `git diff --stat` shows one added file;
   - incumbents untouched.
 - Door: ordinary.
2. **U-RP (product maker).**
 - On the integrated Cut C tip (D-12). Not beside another migration-bearing unit (PR-126 (6)), and not beside Cut C's integration (E-7).
 - Done:
   - every U-RW witness green, with a σ log per witness (red under σ, green without) and its E\* column;
   - the §4 instruments re-measured and green;
   - sealed files byte-identical;
   - the CLI's `GREEN:` line captured;
   - then the root-owned full oracle.
 - Doors: ordinary, plus a bypass door (the living-loop list; the anchor moves), a register entry, a revert path and a digest line.
3. **U-S (story; maker; tests only).** After U-RP is integrated.
 - Its first act is D-13's measurement. If the reporter-alone audience cannot be seated lawfully, stop and report; U-NI is then planned.
 - Done:
   - E2 green, with no `record_poll(`, no `UPDATE spine.cards` and no `checkpoint_card` in the module (grep output);
   - the σ set red;
   - the CLI output captured.
 - Door: ordinary. E\* admission is the hand's.
4. **U-CU (the window's end → `closed_unverified`).** Report-only plan first, written beside U-RP; built right after U-RP, because a lapsed card has no exit until then.
5. **If FF-C = (b):** a small unit for the resolve edge: the founder's §5.9 words, then model, generated table and witness.

**What can run side by side:** U-RW beside Cut C's re-judgment (disjoint paths); the U-CU plan beside U-RP. U-RP and U-S are strictly in order.

---

## §9 What I could not establish

- **Whether the loop's protect `UPDATE` (`test_living_loop.py:2571–2573`) changes any row at W2.** Its docstring says it changes nothing where D-6's movers are present. To establish: assert `cur.rowcount == 0` in a scratch run.
- **Whether the criteria engine, seeded at an `entrance`, yields an audience of exactly the reporter on a lawful fixture** (D-13). `target_kind` excludes `entrance` (`0006:178–179`). To establish: run `assess_and_draft` on the fixture.
- **Whether `spine.reports.reporter_ref` is scrubbed by the shred path.** The ask reads it at send.
- **Runtimes and the per-shard load.** No suite was run. I could not verify that shard 6 is "the fullest".
- **`_signed_audience`'s full contract** for the one-person case. I read its signature and docstring (`send.py:413–440`), not its body.
- **Whether a role ref (D-6) passes every consumer of `actor_ref`** beyond the fold's visibility check.
- **His own lane's `access.entrance` question** (walled).
- **CI's OpenSSL for the published verifier's path** (the standing hedge; `CAPABILITY_LEDGER.md:41`).
- **Whether `notice_page`'s added miss-branch keeps all 18 `test_notice_page` tests green.** Not run.
