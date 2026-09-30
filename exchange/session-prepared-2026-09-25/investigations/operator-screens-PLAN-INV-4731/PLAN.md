*Saved by the orchestrator from investigator 4731 (the plan for the operator screens the console lacks)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4731 — THE PLAN for the operator screens the console lacks (ruling 147; SC-1 and SC-2; ledger rows G-A7-a, J-2, J-1.ambiguity)

## Basis

**The harness blocks a sub-agent from writing a report file.** This message is the whole plan. The only files I wrote are working files under `<S>/4731/` (listed in Closure).

**Trees I read**
- **`origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`.** I checked it in W2's object store with `git rev-parse origin/main` and read it in my own detached worktree `<S>/4731/wt`. That worktree is now removed.
- **The records checkout C.** HEAD is `9062cac4dcdee72496cb83622ce54c2a269d7996`. I read only:
  - `exchange/session-prepared-2026-09-25/investigations/roadmap-after-cut-c-INV-4681/PROGRAM-PHASE-1.md` (Part B's screens section, the row map, the order, Part E);
  - `…/doors/ledger-cutoff-DESIGN-DOOR-4723/REPORT.md` (whole);
  - `…/doors/as-recorded-console-DOOR-4651.md` and `…-DOOR-4645.md` (their fragment tables);
  - `exchange/PRESUMED_RULINGS.md` PR-177 and PR-178.
- **Effort.** My definition pins extra-high; the founder asked for high. I ran as defined.

**Read whole**
- Both briefs.
- `exchange/THE_HANDOFF.md` §2, §3 and §8 (with the §8.8 index).
- `exchange/TESTING_DOCTRINE.md`.
- `design/console/DESIGN.md`, 1,111 lines:
  - §1–§10 and §12 whole;
  - §11 rows A1–A23 whole, A31 and A42 whole, A24–A45 by their opening clauses.
- `design/ACCESSIBILITY_MATRIX.md`: 50 criterion rows (`grep -c "^| \[[0-9]"` → 50).
- Rulings:
  - 147 with the three corrections at the foot of `exchange/RULINGS_2026-09-30.md`;
  - 122–125 and 146;
  - 100, 110 and 112 (`RULINGS_2026-09-25.md`);
  - 64, 69, 70 and 72 (`RULINGS_2026-09-24.md`);
  - D10's bounds (`exchange/wording-enactment-2026-09-14/authority-addendum.md`).
- The ledger rows word for word (`exchange/CAPABILITY_LEDGER.md` :143, :172, :223, :228, :229).
- Register entries 1, 9, 10, 14 and 23 (`exchange/CHECKER_CHANGES.md`).

**Measurements**, all in my worktree, with `node_modules` copied from `gh-ride-back-windows-end-4721` after checking that both trees' `web/package-lock.json` sha256 values are equal (`b30a7670…`, and `package.json` `76a5b902…`):
- `npm --prefix web test` → exit 0, `Test Files  11 passed (11)`, `Tests  370 passed (370)`, `Duration  30.09s`.
- `npm --prefix web run build` → exit 0, `✓ built in 440ms`.
- `git status --porcelain` → 0 lines after both.
- I ran no Python test and no container.
- I imported `evals/statespec_shards.py` read-only: `discover()` gives 153 modules; `partition(…, 6)` gives shards of 26/26/26/25/25/25; `check_complete` returns `[]`.

**Where the brief is wrong against the bytes**
1. **The route count.** "`console_api.py` carries 47 route decorators … `app.py` 13." Those are unanchored matches, and five of them are prose:
   - `console_api.py` lines 104, 119, 143 and 2415 are docstring prose. Anchored `^@router\.(get|post)\(` → **43** (28 POST + 15 GET).
   - `app.py:1536` is prose. Anchored → **12**.
   - The brief omits a third router, `packages/spine/api/session.py:199` (`/api/console`, 5 routes: 2 POST, 3 GET).
   - The module's own docstring warns about exactly this (console_api.py:119–121: "an unanchored grep also catches this docstring's own prose").
2. **"Each with its `*.test.tsx`" is false for `Entry.tsx`.** It has no test file; its own comment says `CaseRoom.test.tsx` sabotages its signals (Entry.tsx:20). `lexicon.ts` has none; `reason.ts` has `reason.test.tsx`.
3. **"The 10 API-only acts" is 13 by my definition (§0.1).** That is the ledger's ten plus three governed-handoff POSTs that landed with 0127 (console_api.py:3499, :3524, :3562).
4. **The program says the screens are "web and vitest work: 0 Python seconds" (PROGRAM-PHASE-1.md:708). That is not true of the tree.**
   - Every screen landing must change the bound file `packages/spine/tests/test_journey_2_operator_accepts.py`. Its scan pins the absence of each screen (:704–717) and goes RED the moment a screen names its route.
   - Every landing must also change three Python checker lists (§4).
   - SC-1's abstention walk is a Python, database-backed witness.
5. **The brief's shared-file list names `router.tsx` and `lexicon.ts`; this plan changes neither.**
   - The console is one route (`router.tsx:93–97`) and surfaces mount in `ConsoleShell.tsx`.
   - No new wire word needs a lexicon key.
   - This design does not need `a11y.test.tsx` either; the reason is in §5.
6. **Minor:** the Ledger mark is JSX `className="exportnote"` at `Ledger.tsx:363`, not `class`.

## §0 What exists

### 0.1 The census, defined and counted

**Definition.** An *operator act* is a `POST` route under `/api/console` whose handler takes `Depends(require_operator)` within the nine lines after its decorator. Such a route changes or seals something in a named, witnessed operator's name.
- A *screen drives it* when a non-test `.ts`/`.tsx` under `web/src` contains the route's path with `${…}` in place of each `{param}`.
- The command is `<S>/4731/census.py <tree>`, output in `<S>/4731/census.txt`, last line verbatim: `POST decorators: 35 | behind require_operator: 28 | of those driven by a non-test web source: 15 | with no screen: 13`.
- The 7 POSTs outside the definition are:
  - `session/login` and `session/logout` (session acts, not behind `require_operator`; logout's body not read);
  - `/api/reports`, `/api/reports/{id}/deflection-rendered` and `POST /stop-email/{token}` (member);
  - `/webhooks/sms/inbound` and `/webhooks/email/events` (provider).

**28 = 15 screened + 13 unscreened. 13 = the ledger's 10 + 3 from 0127.**

| # | route (all `POST /api/console…`) | handler line | store it calls / what it seals | screen today | test that drives it |
|---|---|---|---|---|---|
| 1 | `/quarantine/{quarantine_id}/readmit` | :777 | `intake.damper::readmit_quarantined` | Quarantine.tsx | Quarantine.test.tsx |
| 2 | `/cards/{card_id}/handoff-confirmed` | :1081 | `triage.release::confirm_handoff`; seals `redirect.handoff_confirmed` (docstring :1093–1094) | Holds.tsx | Holds.test.tsx |
| 3 | `/stale/{task_id}/resolve` | :1330 | `escalation::resolve_stale_task` | Holds.tsx | Holds.test.tsx |
| 4 | `/cards/{card_id}/audiences/{audience_idx}/discharge` | :1424 | `protect::discharge_audience` | Holds.tsx | Holds.test.tsx |
| 5 | `/notices/{notice_id}/resolve` | :1677 | `notify.lifecycle::resolve_notice` | Holds.tsx | Holds.test.tsx |
| 6 | `/notices/{notice_id}/approve` | :1765 | `notify.compose::record_approval` | CaseRoom.tsx | CaseRoom.test.tsx |
| 7 | `/notices/{notice_id}/reject` | :1861 | `notify.lifecycle::reject_notice` | CaseRoom.tsx | CaseRoom.test.tsx |
| 8 | `/escalations/{task_id}/resolve` | :2118 | `notify.restore_reach::resolve_restore_reach_task` | Escalations.tsx | Escalations.test.tsx |
| 9 | `/send-posture/freeze` | :2400 | `notify.freeze::set_freeze` (an episode row, §11-A34) | ConsoleShell.tsx | ConsoleShell.test.tsx |
| 10 | `/send-posture/freeze/lift` | :2457 | same | ConsoleShell.tsx | ConsoleShell.test.tsx |
| 11 | `/pages/{page_id}/acknowledge` | :2849 | `paging::acknowledge_page` | Dispatch.tsx | Dispatch.test.tsx |
| 12 | `/cards/{card_id}/assign` | :2933 | `assign.store::assign_card` | Dispatch.tsx | Dispatch.test.tsx |
| 13 | `/assignments/{assignment_id}/acknowledge` | :2995 | `assign.store::acknowledge` | Dispatch.tsx | Dispatch.test.tsx |
| 14 | `/assignments/{assignment_id}/reassign` | :3114 | `assign.store::reassign` | Dispatch.tsx | Dispatch.test.tsx |
| 15 | `/assignments/{assignment_id}/acknowledge-on-behalf` | :3207 | `assign.store::acknowledge_on_behalf` | Dispatch.tsx | Dispatch.test.tsx |
| 16 | `/cards/{card_id}/ratify` | :1112 | `triage.ratify::ratify`; seals `claim.ratified` / `claim.reratified` (`statespec/model.py:810`) | **none** | — |
| 17 | `/cards/{card_id}/route` | :1202 | `route.apply::override`; seals `route.resolved` (model.py:813) | **none** | — |
| 18 | `/cards/{card_id}/not-campus` | :1249 | `triage.ratify::dispose_not_campus`; seals `report.dispositioned` (model.py:814) | **none** | — |
| 19 | `/cards/{card_id}/attest-verification` | :3306 | `verification::attest_verification`; stages `verification.class_selected` (verification.py:402), then `verification.confirmed` (docstring :3327–3328) | **none** | — |
| 20 | `/work-orders/{wo_id}/close` | :3397 | `workorder.store::close_work_order`; seals `workorder.closed` (store.py:431) | **none** | — |
| 21 | `/cards/{card_id}/reopen` | :2757 | `notify.correction::reopen_for_correction`; seals `card.reopened` (model.py:818) | **none** | — |
| 22 | `/cards/{card_id}/corrections` | :2549 | `notify.correction::issue_correction`; STAGES `correction.issued` (correction.py:37–105) | **none** | — |
| 23 | `/cards/{card_id}/confessions` | :2656 | `notify.confession::authorize_confession_send` (C1a·C1b·C1c, docstring :2661–2671) | **none** | — |
| 24 | `/notices/{notice_id}/withdraw` | :1607 | `notify.lifecycle::withdraw_from_approved_notice` | **none** (SC-3) | — |
| 25 | `/notices/{notice_id}/instruction` | :1993 | the notice's instruction line | **none** (SC-3) | — |
| 26 | `/emergency-handoff/artifacts` | :3499 | `triage.handoff::ratify_artifact` (0127) | **none** (SC-3) | — |
| 27 | `/emergency-handoff/artifacts/{artifact_id}/revoke` | :3524 | `triage.handoff::revoke_artifact` | **none** (SC-3) | — |
| 28 | `/emergency-handoffs/{episode_id}/claim` | :3562 | `triage.handoff::claim_handoff` | **none** (SC-3) | — |

**Column provenance.**
- "Store it calls": for #1–#15 this comes from the handler's import (console_api.py:199–243) and each route's name. I did not re-read those fifteen handler bodies; #2's body was read.
- #16–#28 were read in full.
- "Test that drives it" is a grep of each act's own segment in `web/src/console/*.test.tsx`.
- **Where it differs from the ledger:** the ledger counts ten (AC-7 :143, J-2 :223, J-all.inaccessible :229). Its ten are #16–#25; INV-JP-5 §8 lists the same ten. #26–#28 landed later, with 0127 on 2026-09-30, and the ledger does not count them.

### 0.2 The mechanisms this plan reuses (each quoted from the bytes)

**The acts' request models (`console_api.py`).** Each forbids extra fields and takes the actor from the session, never from the body.
- `RatifyIn` :1050. `issue_class` and `entity_ref` are 1–200 characters. `urgency: Literal["routine","elevated","urgent","critical"]`. `safety_adjacent: bool` is "NOT derivable from urgency, and NOT defaulted". `reason` is 1–512.
- `ManualRouteIn` :1068: `owner_ref`, `reason`.
- `DispositionIn` :1075: `reason`.
- `AttestIn` :3277: `reason_code`, `evidence`, optional `override_reason`.
- `CloseIn` :3376: `cause: Literal[CLOSE_CAUSES]`, with `CLOSE_CAUSES = ("done", "released", "cancelled")` (workorder/store.py:676); optional `note` with `min_length=1`.
- `CorrectionIn` :2503: `reason`, `corrects_event_id`, optional `corrects_notice_id`, and `harmed_recipients`, each matching `[!-~]{1,64}` (:2541).
- `ConfessIn` :2628: `correction_event_id`, `expiry`, with "THERE IS NO REASON FIELD … THERE IS NO APPROVER FIELD".
- `ReopenIn` :2747: `reason`.

**The lawful states.**
- `ratify` is lawful from `triage_review | triaged`: "lambda s: s.base in (Base.TRIAGE_REVIEW, Base.TRIAGED)" (model.py:246–253).
- `manual_route` is lawful from `routing_exception` only (:266–271).
- `early_not_campus` needs "received/understanding/triage_review/triaged … and terminals_unblocked(s)" (:273–279).
- `reopen_for_correction` needs `s.base in REOPENABLE`, where REOPENABLE = {resolved, resolved_pending_proof, closed_unverified, closed_not_campus} (model.py:57–60).
- Attestation needs `('active','work_done')`: "an attestation expected the card in ('active', 'work_done')" (verification.py:235–241).
- Close needs the work order in `("linked", "status_synced")` (workorder/store.py:785).
- `OVERLAY_LIVE = {ENGAGED, CONTACT_ATTEMPTED}` (model.py:93).

**The reads a screen can use (existing, all read).**
- `GET /api/console/queue` (app.py:566): open. Rows carry `card_id, base, resolve, overlay, stale_pending, content_text…` (console/queue.py:121–185). The page limit defaults to 200 (queue.py:285).
- `GET /api/console/cards/{id}/late-disposition` (console_api.py:1373): gated.
  - It carries `base`, `holds` and `work_orders` with `wo_id, state, local_close_causes, abandoned` (console/disposition_read.py:48–84).
  - It answers for any card: "Non-active cards still report their history with applicable=False" (:93–94).
  - **It carries no `resolve`.** The only reads that carry `base` are this one and the queue (`git grep "    base: str" packages/spine/console/*.py` finds two).
- `GET /api/console/cards/{id}/ledger`: gated. Entries carry `event_id, seq, literal, actor_type, actor_ref, payload_keys, recorded_at` (console/ledger.py:113–128). Payload values are withheld (§11-A22).
- `GET /api/console/cards/{id}/notices`: open. `CardNotice.confession: Confession | None` carries `correction_event_id` (console/notice_read.py:161–173, :280).
- **No read serves the six attestation reason codes.** They are rows of `spine.verification_params` (0005_releases.sql:255–260), read only by the store (verification.py:245).

**The house act grammar to reuse (Holds.tsx — the nearest card-scoped precedent)**
- `HOLD_MS = 900` at :177.
- `HoldToSign` (:185–242): "pointer-hold or Space-hold and NEVER Enter, an early release committing nothing, the 900ms ink ring … the `.fill small` accountability line naming the human".
- `post` (:247–260): "A validation 422's detail is a LIST, not a sentence — only a string detail is the server's own words".
- `Unsigned` (:264–270).
- `ReleaseAct` (:278–334).
- "A RE-READ AFTER EVERY ACT, not a local state patch" (:564–568).
- The same grammar appears in `Dispatch.tsx` (HOLD_MS :141, HoldToSign :149, post :212, Unsigned :230, a typed-refs form in AssignAct :528–638) and `Escalations.tsx` (HOLD_MS :127, ResolveAct :145).

**Focus-to-result precedent — the only one in `web/src`.**
- `ReportPage.tsx:84–86`: "if (state === 'done' || state === 'failed') statusRef.current?.focus()".
- `ReportPage.tsx:138–144`: `tabIndex={-1} role="status" aria-live="polite"`.
- No console surface moves focus today (grep for `.focus()` / `aria-live` in `web/src/console/*.tsx`: none).

**The mark precedent.**
- `Ledger.tsx:363`: `<p className="exportnote">DRAFT, not locked</p>`, first child of the derived form.
- Witnessed at `Ledger.test.tsx:901–909`: "expect(marks).toHaveLength(1) … expect(form.contains(marks[0])) … closest('[aria-hidden=\"true\"], [hidden]')).toBeNull()".
- `.console .exportnote` is at console-shell.css:251–255.

**The shell (`ConsoleShell.tsx`).**
- `<Storm />` is mounted bare at :874, under the comment "its rows offer no acts (the act ceremonies are their own arc, in the escalations grammar, with the seat's name)" (:871–873).
- Storm's own header says: "READ-ONLY, deliberately: the acts a row invites (ratify, not-campus, handoff) have their API doors; their SURFACES are the act ceremonies' own arc" (Storm.tsx:24–27).
- Card-scoped surfaces hang off `?card=` (:722–724, :900–944). `SessionRead` (:73–81) returns null while the seat is loading or errored.

**The design law's places.**
- §5.4 (DESIGN.md:396–404): the storm case card is `.band` over `.caseact` (audience + `.fill` + `.quiet` "Open the case-room"). The candidate draws that button at L336 and L344.
- §5.6 grave acts (DESIGN.md:475–484): "`<details>` folded shut … a required reason input and a `.quiet` (never `.fill`) commit". The candidate draws "▸ Issue a correction — an event beside the original, never over it" (L409), "The correction reaches the same audience through the same machinery." (L410), and `<input placeholder="what changed (required)"><button class="quiet">Draft correction</button>` (L411).
- The `.grave` CSS (L174–180) has **no rule in `web/src/console` today**: console-shell.css:259 says "The grave acts are still owed".
- C5-8, quoted in §11-A42 (DESIGN.md:938): "the quarantine gets A CARD IN THE ESCALATIONS GRAMMAR … inventing no visual language he did not draw". The dispatcher lane (console_api.py:2796–2798) and the holds (Holds.tsx:31–37) follow the same grammar.

### 0.3 What is witnessed today

- **All ten ledger acts are driven through their real routes by the E\* rehearsal** `test_journey_2_operator_accepts.py::OperatorAccepts::test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT` (⑤, :562–703; the bodies it posts are at :570–700).
- **The same rehearsal pins that no screen exists.**
  - `NO_SCREEN = ("ratify", "route", "not-campus", "attest-verification", "corrections", "confessions", "reopen", "close", "withdraw", "instruction")` (:191–193).
  - `WITH_SCREEN = ("assign", "acknowledge", "reassign", "dispatch")` (:196).
  - `self.assertEqual(drawn, set(WITH_SCREEN), "a screen now calls one of the ten acts (move J-2 and AC-7 in the ledger in the same act), or the scan no longer finds the screens that exist")` (:713–717).
  - Its regex is `rf"/{seg}\b"` over every non-test `.ts`/`.tsx`, **comments and strings included** (:710–712).
  - My standalone copy of that scan (`<S>/4731/j2scan.py`) at `main` → `files scanned: 17`, `drawn: ['acknowledge', 'assign', 'dispatch', 'reassign'] | equals WITH_SCREEN: True`.
- **That file is bound.** `tools/stranger_sources.json` binds it at `d9a7c75e87c6…` (my `shasum -a 256`: equal). `tools/stranger.py::check_source` (:132–150) raises "source differs from reviewed contract" on any drift, and `test_stranger.py:385–398` runs `check_source()` on the real root.
- **U3 abstention: walkable, not walked.** Both rehearsals say so (journey 1 :105–106; journey 2 :76–77).
  - A model-returned `{"abstained": true, "cause": "low_confidence"}` is admitted as `Abstained(cause="low_confidence")` (understand/runs.py:433–460; `MODEL_DECLINABLE_CAUSES = frozenset({"low_confidence"})`, contracts.py:172).
  - `_needs_an_operator` returns True for a real abstention (understand/pipeline.py:699–725).

## §1 The design

### 1.1 One rule for every new screen (derived, nothing invented)

1. **The grammar.**
   - An act the candidate never drew gets **a card in the Escalations grammar with the house hold ceremony**, taken byte-for-byte in shape from `Holds.tsx`: `.esc`, `.escwhat`, `.esckick`, `.escwho`, `.escmeta`, `.escact`, `.reasonlabel`/`.reasonin`, `.actrow`, `.fill.signhold` + `small` + `.holdring[data-safety-motion]`, `.wnote`/`.wmeta`, `.unsigned`, `.refused`, `.escrefused`, `.esccalm`. The founder ruled that grammar for undrawn acts (C5-8; R4a; the dispatcher lane).
   - An act the candidate **did** draw — the correction — takes **his drawing**: the `.grave` fold with a typed reason and a `.quiet` commit (§5.6, L409–L411).
2. **The mark.**
   - `<p className="exportnote">DRAFT, not locked</p>` is the **first child of every derived act region**, rendered once per region, as plain text, never `aria-hidden`. This is the Ledger rule: first child of the derived control.
   - For a new card-scoped section, the region is the section.
   - For the acts added to Storm rows, the region is each row's `.escact`.
   - The alternative (once per surface) is D2 in §6.
3. **Focus-to-result and announcement** (AC-7's two named failures, a11y.test.tsx:173–218).
   - Each surface mounts **one result region** `<p className="esccalm" role="status" aria-live="polite" tabIndex={-1}>`, empty, the moment its first act commits. It stays mounted through that act's re-read.
   - On success the surface writes the result sentence into it and moves focus to it with a `useEffect` keyed on the sentence (the `ReportPage.tsx:84–86` pattern).
   - **Never a `setTimeout`:** `test_console_design.py` refuses any `setTimeout` delay in a console file that is not `HOLD_MS`/`FREEZE_HOLD_MS` (DRAWN_CLOCKS, :510; the guard at :810–830).
   - Each act's refusal paragraph `<p className="refused" role="status">` is **mounted empty with the act face**, so a refusal arrives as a change in an existing live region (door 4723's A8). Focus stays on the hold button.
4. **Arming.** A hold arms only when every required fact is present:
   - reasons, evidence and notes through `hasVisibleCharacter` (reason.ts:46), never `.trim()` (test_reason_visible:836–839);
   - closed choices only once a non-empty option is chosen;
   - **no option pre-selected, no default expiry, no default code.**
5. **Bodies.**
   - Exactly the route model's fields, **as typed**.
   - Optional fields (`note`, `override_reason`, `corrects_notice_id`) are **omitted when empty**. `note: ""` and a blank `override_reason` are 422s (CloseIn `min_length=1`; console_api.py:3355–3361).
   - Never a name.
6. **Re-read after success, not after refusal** (the Holds precedent: "a refused act must leave the hold exactly where it was").
7. **Every new sentence ≤ 20 words.** `test_readability_floor.py:170–171` holds the console surface to ≥ 95% at ≤ 20 words and FK ≤ 8.
8. **No `??` anywhere in a new console file, comments included.** `test_console_lexicon.py` scans every `??` on every console `.tsx` and pins their sites (:916–1015).
9. **No `/<segment>` of a still-unscreened act in any non-test `.ts`/`.tsx`, comments included.** The J-2 scan cannot tell a comment from a fetch (:710–712). An SC-1 comment that says ".../reopen" reddens journey 2.

### 1.2 Screen A — the triage acts, on the Storm row (SC-1)

**Where, and why there.** The code names this home in two places:
- Storm.tsx:24–27, the acts a row invites "have their API doors; their SURFACES are the act ceremonies' own arc";
- ConsoleShell.tsx:871–873, "the act ceremonies are their own arc, in the escalations grammar, with the seat's name".

The drawn storm case card carries its act in `.caseact` (§5.4, L342–344). The queue row already holds everything the act needs to be lawful (`base`, `overlay`, `stale_pending`) and everything the human needs to judge it (the member's words `content_text`, channel, report count, what the mind did). A card-scoped alternative has none of the words (D1).

**What changes.**
- New file `web/src/console/Triage.tsx` exports `TriageActs({ row, seat, onActed, announce })`.
- `Storm.tsx`'s `Row` (:123) renders it inside its `.esc`, below `.escmeta`, as `<div className="escact">`.
- Storm gains `seat` (default `null`) and an `acted` counter that re-reads `/api/console/queue`. On the re-read it keeps the previous page until the new one lands (never `null`: that would unmount the result region).
- ConsoleShell passes the seat: `<Storm seat={seat.at === 'in' ? seat.who : null} />`.
  - **Storm is NOT wrapped in `SessionRead`.** `SessionRead` returns null while whoami loads or fails (:76), which would hide an open read.
  - The act region is keyed by `seat?.handle`, so a changed seat drops drafts (PR-34's purpose).

**What the region holds, in order:**
1. The mark.
2. `<a className="quiet" href={`/console?card=${row.card_id}`}>Open the case-room</a>`. These are his drawn words (L344). It is the only way from the queue to the card-scoped screens of SC-2. §11-A23 names this door as owed.
3. One `.quiet` opener per lawful act. Pressing one mounts that act's face. At most one face is open per row; this follows the freeze cover's precedent, ConsoleShell.tsx:434–442.
4. The open face.
5. That face's refusal region.

**Which acts are offered (from the row alone).**
- **Ratify:** `base ∈ {triage_review, triaged}`.
- **Route by hand:** `base === routing_exception`.
- **Not the campus's:** `base ∈ {received, understanding, triage_review, triaged}` and `overlay ∉ {engaged, contact_attempted}` and `!stale_pending`.
  - With a live overlay, the row says so and offers nothing: the act would meet `_OVERLAY_REFUSAL` (console_api.py:1000–1013).
  - With an open escalation, likewise: `stale_blocks_terminals` (:1025–1030).
  - The two holds the queue cannot see (an owed audience, a live notice) are left to the store's 409, spoken verbatim.
- These four tuples are copies of the statespec in TypeScript. `Holds.tsx:160–169` is the precedent ("Spelled once, here"). Drift is named in §9.

**The faces.**
- **Ratify:**
  - Issue class (text).
  - The one place (text, `entity_ref`).
  - Urgency: a select of the four raw bands `routine · elevated · urgent · critical`. All four are lawful raw words (lexicon `RULED_RAW` and `DELIBERATELY_RAW`).
  - Safety-adjacent: a select, empty / `yes` / `no`, with no default.
  - Reason, then the hold.
  - Body: `{issue_class, entity_ref, urgency, safety_adjacent, reason}` (the rehearsal's own body, journey 2 :600–602).
- **Route by hand:** desk ref (text) + reason → `{owner_ref, reason}`.
- **Not the campus's:** reason → `{reason}`.

**States.**

| state | what happens |
|---|---|
| idle | the region and its openers |
| pending | `sending`: the hold is disabled |
| done | the result region says what the record now holds and takes focus; the queue re-reads. A card that left triage loses its openers; a `triaged` card keeps "Ratify", because re-ratification is lawful and seals `claim.reratified` |
| refused | the server's sentence verbatim in the face's refusal region; the row is unchanged |
| stale | the store's CAS 409 or `_conn`'s "Refresh and review the card before acting again." (console_api.py:375–383), rendered verbatim; no auto-retry ("Never replay a named human's act automatically", :381) |
| interrupted | a 401 on the POST renders require_operator's flat sentence; the act stays |
| unavailable | a rejected fetch (no response) renders a fixed sentence (§3) that says the answer did not arrive and the act may have landed; a failed queue read is Storm's existing amber admission |

**Races.**
- Two operators ratify one card: both get 200. The second seals `claim.reratified` (ratify.py:104–130); the note says so.
- A second route or not-campus on a moved card gets the CAS 409.
- The hold's `timer.current !== null` guard plus `sending` prevents a double commit from one browser.

### 1.3 Screen B — "Closing" (SC-2a): work-order close, attestation, reopen

**The surface.**
- New file `web/src/console/Closing.tsx`: a card-scoped `<section className="closing" aria-label="…">`.
- Mounted in ConsoleShell between `Holds` (:938–940) and `LateDisposition` (:941), inside `<SessionRead session={seat} cardId={card}>` (the gated-read precedent, PR-34).
- It reads `GET …/late-disposition` (gated; `base`, `work_orders`) and validates the fields it uses.
- It renders **nothing at all when no act applies** (§7.1). Otherwise: the mark, then one card per applicable act.

**The acts.**
- **Close the work order:**
  - Offered for each `work_orders[i]` whose `state ∈ {linked, status_synced}`.
  - Cause: a select of `done · released · cancelled` (raw machine words, mono).
  - Optional note.
  - Body `{cause}` or `{cause, note}` → `POST /api/console/work-orders/${wo_id}/close`.
- **Attest the work:**
  - Offered when `base === 'active'` and, per D3's first recommendation, `resolve === 'work_done'`.
  - Code: a select of the six raw codes.
  - Evidence (required).
  - Optional override reason. The store requires it when the attestation weakens a person-facing class (console_api.py:3289–3291), and the screen cannot know that in advance, so the 409 names it.
  - Body `{reason_code, evidence}` plus `override_reason` when typed.
- **Reopen for correction:** offered when `base ∈ REOPENABLE`; body `{reason}`.

**States:** as §1.2. The read's 401 is the amber admission, never the calm (the Holds precedent, Holds.tsx:583–586).

### 1.4 Screen C — "Corrections" (SC-2b): his drawn grave act, and the confession it leads to

**The surface.**
- New file `web/src/console/Corrections.tsx`: `<section className="corrections">`, mounted directly after `CaseRoom` (:900–905).
- It sits there because §5.6 puts the grave stack at the foot of the case-room's act column: "gravity folds down".
- It is wrapped in `SessionRead` with `cardId`.
- It reads the ledger (gated) and the notices (open).
- It cannot live inside `CaseRoom.tsx`. CaseRoom is a **ruled** surface: `test_console_panel_sentences.py::test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE` (:1210) would refuse every new sentence there.

**The correction fold**, as his drawing, `.card.grave` → `<details>`:
- **Summary:** his L409 verbatim.
- **Fields:**
  - "the sealed entry it corrects": a select of ledger entries, each shown as `literal · seq · time` raw;
  - "the notice whose guidance was wrong": a select of the card's notices plus none. The face says a confession needs one; `corrects_notice_id` is "required for the confession's re-notify" (correction.py:51–54);
  - "member refs of anyone it harmed": space-separated, each checked client-side against `[!-~]{1,64}`, the server's rule at console_api.py:2541;
  - the reason input carrying his placeholder `what changed (required)` (L411) and a visible label.
- **Commit:** `.quiet` "Draft correction" (his, L411). It is **not a `<form>`, so Enter cannot submit**. An accountability caption beneath names the human (DON'T 11).
- **Body:** `{reason, corrects_event_id}`, plus `corrects_notice_id` when chosen, plus `harmed_recipients` (`[]` when none).
- **His L410 sentence is NOT rendered** (F2, §7).
- It stages. The result says the correction is sealed on the next beat: "IT STAGES; IT DOES NOT SEAL" (console_api.py:2562–2569).

**The confession card** (a send act, so it takes the hold ceremony: DON'T 9).
- **When it appears:** for each ledger entry with `literal === 'correction.issued'` whose `payload_keys` include `corrects_notice_id` and whose `event_id` no notice's `confession.correction_event_id` carries.
  - `payload_keys` is the only way the ledger read can show whether a correction named a notice.
  - Whether it named harmed people is a payload value the read withholds. A routine correction therefore gets the card, and the store's 409 "a correction naming nobody harmed" speaks (§9).
- **Face:** "when this apology stops being in effect", a `datetime-local` (D7), converted with `new Date(v).toISOString()`, with no default. Then the hold.
- **Body:** `{correction_event_id, expiry}`.
- **The accountability line** names the correction's `actor_ref`, from the ledger entry, as the signer, and the seat as the one who sets the clock. That is C1b and §11-A39 made visible. The response's `approved_by` / `authorized_by` (console_api.py:2743–2744) fill the result sentence.

### 1.5 What is not built here

- SC-3 and SC-4.
- Any server route, migration, organ or template.
- D3's first recommendation adds one field to one read; §6 names the choice.

**What SC-3 will need from this work:**
- the D10 v3 guard on `main` (LK-1: "copy under D10");
- `withdraw`'s drawn fold ("▸ End this notice early — a recorded act, never an erasure", L405–L407). It reuses Screen C's `.grave` rules and must live in an unruled file; Corrections.tsx is the natural home;
- the handoff list and detail as a seat-scoped lane in the Escalations grammar, plus a card-scoped detail;
- **new J-2 scan segments** for #26–#28 (`artifacts`, `revoke`, `claim` are in neither tuple today, so a screen for them is invisible to the scan until they are added);
- the same mark rule, result-region rule and three instrument lists;
- the send-rail read (F-3).

## §2 What the machine may not do

1. **It never sends a name.**
   - Every body is the route model's fields only, and each model forbids extras.
   - A confession's approver is read from the chain, never chosen.
   - Each act's vitest witness asserts `toEqual` on the body and `not.toContain(seat.handle)`.
2. **It never decides for the human.**
   - Nothing is pre-selected: `urgency`, `safety_adjacent`, `reason_code`, `cause`, the corrected event, and the harmed set (which "a machine may never compute", console_api.py:2516–2518).
   - There is no default confession expiry ("the act takes it as a required argument and invents nothing", :2645–2649).
3. **It never offers a path the read shows the store will refuse.** Where the read cannot tell, the store's sentence is shown verbatim, never re-worded and never as `[object Object]`.
4. **It never commits on Enter, on an early release, or on an invisible reason.** Held acts commit only after 900 ms of pointer or Space.
5. **It never claims** delivery, reach, "read", that a reporter was told, or that a card "can now close" ("IT REPORTS, IT DOES NOT PROMISE", Holds.tsx:43–50).
6. **It never renders a machine word as his sentence.** Base, state, code and cause words stay raw, in mono.
7. **It never auto-retries a named human's act.**
8. **What stays a named human's act:** every one of the eight acts. The founder's weekly lock or strike of each screen. The seating of every reserved-class sentence (§7).

## §3 What a person sees

The only person here is the operator. No member or recipient word changes. The confession's outward words are the existing templates, not this unit's.

**How each fragment is classed**, by D10's bounds (authority-addendum.md:16–26), as doors 4645 and 4651 classed the Ledger's twelve:
- **"deleg."** = "neutral navigation/field labels … instructions for an already-authorized interface, truthful explanations of an existing implementation limit, and accessibility text". This lands under ruling 70/100 with the two doors classing it.
- **"RESERVED"** = "who decides/approves/receives/reads, approval consequences". This is his to seat. Until he does, the build renders it followed by `DRAFT — not seated` (SR-5's letter; F6).
- **"his"** = his drawn words (L-cite) or the A43 no-seat class.
- **None of these words is in §11, and none is in `lexicon.ts`.**

### Screen A (Storm row, per lawful act)

| fragment | class |
|---|---|
| `DRAFT, not locked` | ruling 147's words |
| `Open the case-room` | his, L336/L344 |
| `Ratify this card` · `Route it by hand` · `Close as not the campus's` (openers) | deleg. |
| `Issue class` · `The one place it is about, by its ref` · `Urgency` · `Safety-adjacent` · `choose` · `yes` · `no` · `The desk that takes it, by its ref` | deleg. |
| `Why these claims are right, in your words` · `Why this desk, in your words` · `Why this is not the campus's, in your words` | deleg. (A43 ask shape) |
| `Yes lets its notice reach people who opted out of routine notices.` | **RESERVED** (who receives) |
| `Hold to ratify` · `Hold to route by hand` · `Hold to close as not the campus's` | deleg. |
| `ratified by {name} · reason required · sealed` (routed / closed the same) | deleg. (his L71 shape) |
| `A named person owns these claims; the next beat routes the card.` · `The card lands on the desk you name.` · `This card closes as not the campus's.` | **RESERVED** (consequence) |
| `The hold is the weight.` | his (L306, every sibling) |
| `a later ratification supersedes this one, and the record says so` · `an override with your reason — it names no issue class` · `a verdict on the record — nothing here tells the reporter` | deleg. (true limits: ratify.py:104–130; apply.py:589–600; the reporter's read answers only a re-entered card, app.py:521–563) |
| `An emergency hold is live. Confirm the handoff in the case-room first.` · `An open escalation holds this card. Answer its clock in the case-room first.` | deleg. (limit + instruction) |
| `Asking is free; acting signs your name. Sign in to act on this card.` | his lead L280 + deleg. imperative (A43 no-seat class) |
| `Ratified by {name}.` · `Routed by {name} to {owner}.` · `Closed as not the campus's by {name}.` | deleg. (result) |
| `the act was refused ({status})` · `The act's answer did not arrive. It may have landed; read the queue again.` | deleg. (retry) |

### Screen B

| fragment | class |
|---|---|
| section name `Closing and reopening this card` · the mark | deleg. · 147 |
| `this card's closing acts could not be read` (amber lead) · `no operator is signed in — closing a card's work answers only to a witnessed seat` · `the read failed ({status})` · `the read answered with no record` | deleg. (house admission shapes) |
| `work order · open in our own store` · `verification · a person vouches for the work` · `a closed card · reopening is for correction` | deleg. |
| `Why it closes` · `A note, if you have one, in your words` · `Why no person can be asked` · `What was tested, how, and what you saw` · `If this weakens a person-facing check, why` · `What was found after it closed, in your words` | deleg. (the last echoes the store's own 422, console_api.py:2781–2782) |
| `Hold to close the work order` · `Hold to attest the work` · `Hold to reopen for correction` | deleg. |
| `closed by {name} · cause required · sealed` · `attested by {name} · evidence required · sealed` · `reopened by {name} · reason required · sealed` | deleg. |
| `The work order closes in our own store.` · `The card's work is recorded as verified.` · `This card opens again for correction.` | **RESERVED** |
| `done records the work done; it does not verify it` · `an attestation is the floor, never the default where a person can be asked` · `the close stays on the record; the reopening stands beside it` | deleg. (store.py close; verification.py docstring; correction append law) |
| `Sign in to close this work order.` / `…to attest this work.` / `…to reopen this card.` after the L280 lead | his + deleg. |
| `Closed by {name}: {cause}.` · `Attested by {name}. The work is verified.` · `Reopened for correction by {name}.` | deleg. |

### Screen C

| fragment | class |
|---|---|
| section name `Corrections to this card's record` · the mark | deleg. · 147 |
| `▸ Issue a correction — an event beside the original, never over it` | his, L409 |
| `The correction reaches the same audience through the same machinery.` | his, L410 — **withheld** (F2) |
| `The sealed entry it corrects` · `The notice whose guidance was wrong (a confession needs one)` · `none` · `Member refs of anyone it harmed, separated by spaces` · `What changed, in your words` | deleg. |
| placeholder `what changed (required)` · commit `Draft correction` | his, L411 |
| `issued by {name} · reason required · sealed on the next beat` | deleg. (true: staged, then folded by the beat) |
| `A member ref is printable, with no spaces, at most 64 characters.` | deleg. (the server's own rule) |
| `Correction drafted by {name}. It is sealed on the next beat.` · `It names people it harmed; authorize its confession once it is sealed.` | deleg. |
| `a correction waiting for its apology` · `named by {actor}` · `When this apology stops being in effect` | deleg. (the last is the store's own phrase, :2706) |
| `Hold to authorize the confession` | deleg. |
| `signs {correction actor} · clock set by {name} · sealed` | deleg., brought to him as F5 (§11-A39) |
| `The people this correction named are told, through the same fence as every send.` | **RESERVED** |
| `a harm correction never passes a live STOP; an unreached person becomes a task` | deleg. (true limit, console_api.py:2668–2671) |
| `Confession authorized. It is signed by {approved_by}.` | deleg. |

**What each screen shows the founder in a screenshot:**
- **Storm:** each triage row grows a small grey "DRAFT, not locked", an outlined "Open the case-room", and one to three outlined act openers. With one open, a stacked form of sunk wells and a white-ink hold slab carrying the signer's name.
- **The card view:** a "Closing" card stack between the holds and the late-disposition facts, and a folded grave card under the case-room.

## §4 The paths

**No migration. No route, organ, template or sealed path. No canon.** D3's first recommendation adds one field to one existing read (below).

**U1 — SC-1** (maker M1)

| path | why |
|---|---|
| `web/src/console/Triage.tsx` (new) | the three acts, a local `HOLD_MS = 900` / `HoldToSign` / `post` / `Unsigned` (house convention, D8) |
| `web/src/console/Triage.test.tsx` (new) | its witnesses, rendering the real `Storm` |
| `web/src/console/Storm.tsx` | `seat` prop, act region per row, re-read, result region |
| `web/src/console/ConsoleShell.tsx` | pass `seat` to Storm (one line; a comment edit must not spell a scan segment) |
| `web/src/console/console-shell.css` | `min-height: 44px` scoped to the new controls (the Ledger precedent, :817, :828) |
| `packages/spine/tests/test_console_design.py` | `ACT_PANELS` (6 names, :74–77) += `Triage.tsx`. Its completeness check (`derived_act_panels() - ACT_PANELS`, :1094) reds the moment the file carries `const [reason, setReason] = useState` |
| `packages/spine/tests/test_console_panel_sentences.py` | `UNRULED_SURFACES` (6 keys, :175–205) += `Triage.tsx` with its reason and landing date. The census tooth (:1275–1302) reds a new surface otherwise |
| `packages/spine/tests/test_console_lexicon.py` | `READER_SITES` (15 rows, :1233–1250) += `("console/Triage.tsx", "${fallback} (${r.status})")`. "Adding a row here is the second half of adding a reader" |
| `packages/spine/tests/test_journey_2_operator_accepts.py` (**bound**) | move `ratify`, `route`, `not-campus` from `NO_SCREEN` to `WITH_SCREEN`; correct the docstring's ⑤ row (:43) and its cure line (:74–75) |
| `tools/stranger_sources.json` | journey 2's one digest (ruling 123) |
| `exchange/CHECKER_CHANGES.md` | one entry (drafted by the maker, landed by the hand) |

**U1w — the abstention walk** (witness maker W1, not M1)
- `packages/spine/tests/test_journey_1_member_reports.py` (**bound**; D5): in ⑤, one more report whose U3 answers `{"abstained": True, "cause": "low_confidence"}` via its stub, then ratify, then a beat. Update the legs-not-walked lines (:105–106) and any exact export list the journey asserts (the maker reads it; I did not).
- `tools/stranger_sources.json`: journey 1's digest.
- `exchange/CHECKER_CHANGES.md`.

**U2a — SC-2a** (maker M2a)
- `web/src/console/Closing.tsx` (new) and `Closing.test.tsx` (new).
- `ConsoleShell.tsx` (mount).
- `console-shell.css`: `.console .closing` joins the shared section rule at :595–599 (the C5-8 one-line precedent), plus 44px.
- The same three checker lists (+`Closing.tsx`; READER_SITES +2: its `post` fallback and `the read failed (${r.status})`).
- Journey 2: move `close`, `attest-verification`, `reopen`.
- Journey 2's digest in `stranger_sources.json`.
- The register.
- **If D3 takes (a):** `packages/spine/console/disposition_read.py` (`resolve: str` on `DispositionFacts` :76–84, read with `base` at :103–105) and a leg in `packages/spine/tests/test_disposition_preflight.py` (it reads `facts['base']` at :181; I found no exact-key pin by grep, which is not proof there is none).

**U2b — SC-2b** (maker M2b)
- `web/src/console/Corrections.tsx` (new) and `Corrections.test.tsx` (new).
- `ConsoleShell.tsx`.
- `console-shell.css`: `.console .corrections` joins the shared rule, plus the transcribed `.grave` rules from L174–180. Tokens and rungs only: `--hair`, `--ink-muted`, `--ink-soft`, `--sunk`, `--hair-strong`, `--r-sm`, `--fs-meta` (13px) and `--fs-note` (13.5px). §12 item 9 refuses any raw px font size.
- The three checker lists (+`Corrections.tsx`; READER_SITES +3: post + two reads).
- Journey 2: move `corrections`, `confessions`.
- Digest; register.

**Incumbent instruments, and the lawful move for each**
- **The three checker lists and journey 2's tuples.** Adding a name to `ACT_PANELS`, `UNRULED_SURFACES` and `READER_SITES`, and moving segments between journey 2's tuples, **widens** each instrument. Each is still an instrument change under ruling 64: one register entry per landing, one ordinary door, and one door charged only with the bypass question.
- **Journey 2 and journey 1 are bound.** Ruling 123's five conditions apply:
  1. the changed file signed by an ordinary door;
  2. one digest per changed file;
  3. the refusal recorded first (`check_source()` → `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_2_operator_accepts.py`);
  4. a second door answering "does this bind unreviewed bytes or weaken the instrument?" NO in writing;
  5. the register entry, a revert path and the digest.
  - Entries 14 and 23 of the register are the shape. `reviewed_base` stays unchanged, as in entry 23.
- **Obeyed, not changed:**
  - `test_console_design.py` §12 items 6/7/9/10/11: no colour literal, no third face, no off-rung size, no `style=`, every clock a `HOLD_MS`.
  - `test_reason_visible.py` (arming through `hasVisibleCharacter(reason)` for every `ACT_PANELS` member).
  - `test_readability_floor.py`.
- **Moved by the hand on landing, not by makers:** `test_capability_ledger.py`'s rows (ruling 125; §8).
- **Not met by this plan:** `test_migrations`, `test_tenant_coherence`, `test_rls_probe`, `test_access_matrix` (its surfaces are database surfaces), `test_human_act_actor`, `test_notice_templates`, `test_statespec`, `test_living_loop` (bound, unchanged), `test_archmap` (the map lists test modules by name only, `tools/archmap.py:156`, and carries no `.tsx`: `grep -c "\.tsx" ARCHITECTURE_MAP.md` → 0), and `db/apply_harness.py`.
- **`test_suite_integrity`:** not read (§9).
- **No sealed path, no bound file other than the two journeys, and no canon file is on any list.**

## §5 The witnesses, red-first

Seconds are the measured Holds hold cases: a full hold is 910–916 ms, an early release or ZWSP about 1.03 s, Enter-then-Space 1.93 s. Real timers only. No fake clock, no override.

**E1 — the incumbent E\* rehearsal, amended in each landing:** `test_journey_2_operator_accepts.py::OperatorAccepts::test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT` (shard 2 by `partition`; no module is added, so the deal does not move).
- **Failure mode:** an act a screen claims to drive has no screen naming its route.
- **Construction:** unchanged. The API walk of ⑤ and the scan (:704–717).
- **Red first.** Move the unit's segments into `WITH_SCREEN` before the screen exists. The first failing assertion is :713 `assertEqual(drawn, set(WITH_SCREEN), …)`: `drawn` lacks the moved segments because no source names them yet. At the same moment `test_stranger` refuses the unbound bytes, and that refusal is ruling 123's condition 3.
- **σ:** delete the fetch path from the new file's `post(…)` call → RED again.
- **Seconds:** +0 (a text scan in an existing test).

**E2 — U1w, the abstention card in journey 1 ⑤** (shard 1).
- **Failure mode:** a mind that abstains on U3 has its card routed on a guess.
- **Construction:** `_answers`-style stub (journey 2 :199–201; journey 1 `_ambiguous` :205), then `_beat`, `_card`, the ratify POST, `_beat`.
- **Assertions:** `to_a_human == 1` and base `triage_review`; ratify 200; the next beat routes it.
- **Red first:** the witness guards code that already exists, so its red is its σ run, recorded before it lands (doctrine §1 S1).
- **σ:** in `understand/pipeline.py::_needs_an_operator`, the `return True` for a real `Abstained` (:720–722) becomes `continue` → the card does not reach `triage_review`.
- **Seconds:** not measured (one report and two beats on the loop campus); the maker measures.

**Vitest witnesses** (the CI job "console witnesses (vitest)" runs `npx vitest run`, `ai-code-gates.yml:121–134`). One per written failure mode. Each file renders the real parent (`Storm`, or the section with `cardId`) with fetch mocked in the Holds shape (`Holds.test.tsx::mockWire` :78–100): a fresh `Response` per call, POST separated from GET.

| # | failure mode | witness (per new file) | first assertion red before the build, and why | σ |
|---|---|---|---|---|
| V1 | an act unreachable, or posting a name or an extra field | a full hold on each act POSTs to its own path with the exact body (`toEqual`) and no seat handle; typed text as typed; empty optionals omitted | Triage: `getByRole('button', {name: /Ratify this card/})` throws, because `Storm` renders no act region. Closing and Corrections: the import of the new module fails | swap one act's path; send `note: ''` |
| V2 | an act offered where the store refuses | per base / overlay / stale / work-order state / confessed-or-not, the exact set of openers and the withheld sentence | the same | invert one lawful-state check |
| V3 | a commit without deliberation | early release commits nothing (1.03 s); Enter never (1.93 s); a ZWSP reason never arms; ratify stays unarmed until all four claims and a reason are set (no default `safety_adjacent`); the correction fold's Enter commits nothing | the same | `start()` without the `ready` guard |
| V4 | AC-7 — result not announced, focus dropped | after a 200, the result region's text changes to the result sentence, `document.activeElement` is that region, and a second GET follows (the a11y.test.tsx:173–217 shape) | the same | drop the focus `useEffect` |
| V5 | refusal swallowed or garbled | 409 string detail rendered verbatim in the face's pre-mounted `role="status"`, the act still there, focus unmoved; a 422 list gives the fallback, never `[object Object]`; a rejected fetch gives the "did not arrive" sentence | the same | render `String(body)` |
| V6 | anonymous gravity | no seat → the unsigned sentence and no `.signhold` | the same | render the face regardless of seat |
| V7 | ruling 147 | exactly one `DRAFT, not locked` per derived region, inside it, not under `[aria-hidden="true"], [hidden]` (the Ledger.test.tsx:901–909 shape) | the same | delete the mark |
| V8 | inaccessible markup | axe on the region with a face open, `color-contrast` disabled (jsdom cannot judge it; Ledger.test.tsx precedent) | the same | remove a label |
| V9 (C only) | the confession's approver misattributed | the small line names the correction's `actor_ref` from the ledger, the seat as clock-setter | import fails | render the seat as signer |
| V10 (C only) | his L410 rendered where not established true | the sentence is absent (flips if he rules F2 the other way) | import fails | render it |

**What stays green, unchanged.**
- Every existing `Storm.test.tsx` case. All six `getByRole('status')` calls are in its refused branch (:56–79, :245–246), and the result region mounts only after an act, so each still finds exactly one status.
- `Storm.test.tsx`'s axe case (:210) now scans the act region with no seat.
- `a11y.test.tsx` needs no change: its census mocks `queue` with `rows: []` (:97–101) and selects no card, so none of these regions mounts there.

**Seconds.** About +9 s of test time per new file (three to five holds plus the ceremony cases), spread over parallel workers. Baseline `Duration 30.09s`. Estimated, not measured.

**Accessibility, by matrix row**
- 2.4.3 Focus Order and 4.1.3 Status Messages → V4, V5.
- 2.1.1 Keyboard and 2.5.2 Pointer Cancellation → V3.
- 1.3.1, 2.4.6, 3.3.2, 2.5.3 and 4.1.2 → V8 plus label queries.
- 3.3.1 and 3.3.3 → V5.
- 3.3.4 Error Prevention → the hold and the typed reason (V3).
- 1.4.3 and 1.4.11 → tokens only, held by `test_console_design`'s ledger. jsdom cannot measure them.
- 2.2.2 → `data-safety-motion` on each ring (§12 item 8).
- **The 44px rule maps to no row of the 50.** WCAG 2.1's 2.5.5 is AAA. jsdom cannot measure it; the design door checks the CSS.

## §6 Decisions for the orchestrator

- **D1 — where the triage acts sit.**
  - (1) On the Storm row. The code's own named home; the words, base and overlay are on the row; the drawn case card carries its act.
  - (2) A card-scoped section reading late-disposition for `base`. It has no member words and needs a new read to show them.
- **D2 — the mark's cardinality.**
  - (1) Once per derived region, so its scope is unambiguous (door 4723's A6). On Storm it repeats per row.
  - (2) Once per surface.
- **D3 — attestation's state.**
  - (1) Add `resolve` to `DispositionFacts`. One column; the house law is never to offer a path the store refuses.
  - (2) Offer attestation on every `active` card and let the store's precise 409 speak.
- **D4 — the six codes.**
  - (1) A TypeScript tuple of the six. The store reads only `verification-map/v0` (verification.py:245), the table is insert-only (0005:293–296), and a drift is refused in words that name the true set.
  - (2) A Python pin re-deriving them from 0005 (a new instrument).
- **D5 — the abstention walk.**
  - (1) Journey 1 ⑤, its natural home ("J-1.ambiguity's other half"). Disjoint from U1's file; one more re-binding.
  - (2) Journey 2 beside card B, sharing U1's re-binding and co-owning one file.
- **D6 — closed choices.**
  - (1) A native `<select>` styled `.reasonin`. The console's first select: a composition of the drawn input, flagged.
  - (2) A typed input and the store's refusal (the Dispatch precedent).
- **D7 — the confession expiry.**
  - (1) `datetime-local`, sent as UTC ISO.
  - (2) Typed ISO with offset (the Ledger precedent, with its A4 clock confusion).
- **D8 — shared helpers.**
  - (1) Local copies per new file (the house convention; five doored files untouched).
  - (2) Extract a shared module.
- **D9 — the ledger's count.**
  - (1) Adopt the §0.1 census: 28 acts; 15 screened today; after U1 18, after U2a 21, after U2b 23 (5 left for SC-3).
  - (2) Keep "ten" and ignore #26–#28.
- **D10 — granularity.**
  - (1) Three landings (U1, U2a, U2b), so a struck screen is rebuilt alone.
  - (2) One landing with one re-binding.
- **D11 — 44px.**
  - (1) Scoped `min-height: 44px` on new controls (Ledger L6's accepted composition).
  - (2) None, leaving the house sizes.

## §7 Forks for the founder

What can be built without waiting: **everything above, on the defaults named here.**

- **F1 — the weekly lock (ruling 147).** He locks or strikes Screen A (the Storm rows), B and C from screenshots. A strike is rebuilt, never argued. No ledger row claims his lock.
- **F2 — his L410** ("The correction reaches the same audience through the same machinery.").
  - The build cannot establish that it is true of every correction. A confession reaches the harmed people named, not the original audience; a routine correction on an active card re-notifies nothing I could find.
  - Options: withhold until true (**first**); render verbatim (second); he rewords.
- **F3 — his drawn grave commit is a `.quiet` click (L411).** Every act built since R4a is a 900 ms hold.
  - The correction stages and does not send, so DON'T 9's hold is not required.
  - Follow the drawing (**first**); hold it like its siblings (second).
- **F4 — §5.2's law for the confession (a send).** "Consequence … in people, beside the button."
  - The harmed count is a payload value the ledger withholds (§11-A22), and the notice does not exist until the act.
  - Default: a sentence without a count (the A31 precedent) (**first**); a read serving the harmed count, which is a disclosure he rules under A22 (second).
- **F5 — §11-A39 made visible.** One seat sets the clock on a colleague's confession. The line reads `signs {correction actor} · clock set by {name}`. His open flag; this screen does not decide it.
- **F6 — words to seat (RESERVED class).** These nine drafts:
  1. `Yes lets its notice reach people who opted out of routine notices.`
  2. `A named person owns these claims; the next beat routes the card.`
  3. `The card lands on the desk you name.`
  4. `This card closes as not the campus's.`
  5. `The work order closes in our own store.`
  6. `The card's work is recorded as verified.`
  7. `This card opens again for correction.`
  8. `The people this correction named are told, through the same fence as every send.`
  9. The confession's accountability line (F5).
  - Default: rendered followed by `DRAFT — not seated` until his weekly batch (SR-5).
- **F7 — acts on a locked screen.** Storm was locked on 2026-08-11. His drawn case card carries an act. If he strikes the placement, D1 (2) is the rebuild.
- **Not forks, named.**
  - His seated verification headlines (`exchange/SEATED_SENTENCES_2026-09-24.md` §4) are unwired: `lexicon.ts` keeps both `null`. Screen B's attestation will read raw in the ledger until a lexicon unit wires them, and that unit changes a checker.
  - No provisional number: no default expiry, code or cause.
  - No canon cell.
  - No hold of ruling 124 is needed.

## §8 The cut

**The units, and who owns what**

| unit | maker | beside | shared-file owner |
|---|---|---|---|
| U1 (SC-1 screens) | M1 | U1w (disjoint files) | first owner of `ConsoleShell.tsx`, `console-shell.css`, the three checker modules, journey 2 |
| U1w (abstention walk) | W1 (not M1) | U1 | journey 1 |
| U2a (SC-2a) | M2a | — (after U1 lands) | the same shared files, second |
| U2b (SC-2b) | M2b | — (after U2a lands) | third |

- `tools/stranger_sources.json` and `exchange/CHECKER_CHANGES.md` take one landing at a time. U1 and U1w land one after the other, and the second rebases its one JSON line before its doors sign.
- **Each landing carries three doors:**
  - a design door (ruling 147) charged with: derived, not invented; words lawful; the mark; a person's use; what the founder will see;
  - an ordinary door;
  - a bypass door (the ruling-64 question plus ruling 123's question).
  - The maker is none of them.

**Rows each landing would earn** (the hand moves them under ruling 125):
- **U1:** J-1.ambiguity's "there is no screen" becomes false. J-2, AC-7 and J-all.inaccessible's counts move (D9).
- **U1w:** J-1.ambiguity's "U3 abstention is not walked" becomes false.
- **U2a and U2b:** J-2's, AC-7's and J-all.inaccessible's counts move again.
- **G-A7-a stays RED until SC-3** (the program's map, PROGRAM-PHASE-1.md:157–159).
  - As an `ac` row with floor `UNMEASURED` it can never be GREEN without an `evidence/floors/` record (test_capability_ledger.py:570–595, :670–677).
  - A RED row that gains a mechanism must say it is in flight (:652–656).
- Ledger mechanisms and witnesses are Python-only forms (`module::symbol`, `route:`, `organ:`, `migration:`; `tests/<module>.py::…`), so the vitest witnesses cannot be cited there. The J-2 scan and the routes are what a row can cite.

**Done, per unit (commands and expected lines)**
- `npm --prefix web test` → `Test Files  12 passed (12)` for U1, 13 after U2a, 14 after U2b. `Tests  N passed (N)` with N above 370 by the new cases.
- `npm --prefix web run build` → `✓ built in`.
- `python3 -m unittest packages.spine.tests.test_console_design packages.spine.tests.test_console_panel_sentences packages.spine.tests.test_console_lexicon packages.spine.tests.test_readability_floor packages.spine.tests.test_reason_visible` → `OK`.
- `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_journey_2_operator_accepts` → `OK`. For U1w, `…test_journey_1_member_reports`.
- The refusal, recorded first:

  ```
  python3 -c "import sys; sys.path.insert(0, '<tree>'); import tools.stranger as s; s.check_source()"
  ```
  → `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_2_operator_accepts.py`.
- After re-binding, the same command printing `len(s.check_source()['files'])` → `14`.
- `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_stranger` → `OK`.
- The three doors' reports: design SAFE, ordinary SAFE, bypass NO.
- The hand's full oracle GREEN at the landing tip.

## §9 What I could not establish

1. **`test_suite_integrity` was not read.** This plan adds and deletes no Python module, but I have not checked what else that test counts.
2. **Whether `test_reason_visible`'s arming tooth accepts an act that posts no `reason`** (the work-order close, the confession) inside an `ACT_PANELS` file. Measure it on the built file.
3. **U3 abstention → `triage_review` on the loop campus.** Read, not driven.
4. **U1w's seconds.**
5. **The CI vitest job's durations.** Not measured.
6. **Whether his L410 is true on any correction path.** Read in part only.
7. **Whether `DispositionFacts` has an exact-keys pin** beyond my grep of `test_disposition_preflight.py`.
8. **Everything a browser would show:** rendering, focus rings, the `<select>` and `datetime-local` faces, the non-text contrast of new input boundaries, real screen-reader announcements, 375 px layout. I had no browser.
9. **The join between a screen's body and its route's model.** It is established only by review (V1's literals equal the rehearsal's bodies). Only SC-4's browser run against the server proves it.
10. **How LK-1's D10 v3 guard would class these drafts.** It is not on `main`.
11. **Drift of the TypeScript state tuples** (§1.2) against the statespec. Nothing machine-pins them.
12. **Rows past the queue's first page (200) offer no acts.** Storm has no pager. That is Storm's existing limit.

## Closure

- **Worktree removed.** `git -C "<W2>" worktree remove --force "<S>/4731/wt"` → exit 0; `worktree list | grep -c 4731` → 0. The copied `node_modules` went with it.
- **No container, no database test, no network, no `gh`, no push, no stash, no `cd` chain, no `&` chain.** W2 was used only for `git rev-parse`, `worktree add/remove`, `grep` and `show` at the pinned sha.
- **Files I wrote, all under `<S>/4731/`:** `census.py`, `census.txt`, `census_tests.py`, `j2scan.py`, `vitest-baseline.log`, `build-baseline.log`.
- **Walls.** No walled path was opened. One of my searches (`git grep` in a tree without the exclusion pathspec) printed only lines from `evidence/` and `exchange/investigations/`, none from a walled path. Fictional data only.
- **Clock:** Wed Sep 30 17:33:04 IST 2026 (12:03:04 UTC), read from `date`.
