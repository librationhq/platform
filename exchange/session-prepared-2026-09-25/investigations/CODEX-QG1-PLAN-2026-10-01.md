## Basis

**QG-1 is a report-only plan. No implementation or landing is authorized.**

- Product/canon basis: `origin/main` **`f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`**, verified at the beginning and end. All product/canon reads used `git -C C show origin/main:<path>`.
- Current records: C’s direct record files; root reports records checkpoint **`914b861bf238885b1b8cba39e44e97ea8675e510`**. I did not independently resolve that records commit.
- C: `/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923`.
- Requested worker setting: **GPT-6.1 Sol, High**, under ruling 219. This is the exposed request, not independent proof of the served model or effort.
- Clock readings: investigation began **2026-10-01 13:15:16 UTC**; final source read ended **13:32:57 UTC**. A capacity failure interrupted the earlier turn. This is the one bounded recovery authorized by root; no repeated failure occurred.
- Investigation: **T0, off-cliff**. Eventual authentication implementation: **T3, cliffs 3 and 6**. Changed witnesses/instruments: **T2**, subject to instrument ceremony. Program classification: **P1, lane M, first in settlement Part V.2**; P1 is separate from the engineering tier.

Pin output obtained from main’s bytes:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  -
```

Required sources read include the continuation brief and authority addendum; standing plan brief r17; current settlement and sweep-4836 disposition; ruling 213 and relevant authority rulings; PR-192/193/207/208/216; main’s door/adapter and Engineering Card/E2.1/E2.2; THE_HANDOFF §§2, 3, 8; TESTING_DOCTRINE; STANDING_AUTHORITY; relevant architecture, map, ledger, register, seated words, lexicon and design sections; bound-source manifest; shard partition; route, session and affected-test bytes.

Corrections to the briefs and historical prose:

1. The old model, scratch-worktree and measurement instructions do not apply. No scratch worktree or measurement was authorized.
2. The route guard’s historical “39” route count is stale. The scoped source census finds **51 console route declarations: 20 GET and 31 POST**, defined below. This is a static declaration count, not a measured resolved-route count.
3. Four console **data** reads are presently open, rather than notices alone.
4. The blanket older requirement to ask for ordinary canon, new ledger rows, draft words or fictional provisional numbers is superseded by rulings 198/199/201/209.
5. Ruling 219 changes worker procurement. It does **not** complete act 1 or permit a blocked manifest edit.
6. Some existing UI/tests explicitly expect open reads. They must be changed with their substantive assertions preserved.

## 0. What exists

Source anchors below mean **C/path at the pinned `origin/main`**, not C’s old working product.

### Existing authentication

`packages/spine/api/session.py::require_operator:530`:

> “a witnessed identity or a loud 401 — never a body-supplied name.”

Its only request input is the signed cookie. It refuses absent cookies, failed token verification and unresolved operator seats using `_UNWITNESSED`. It does not accept a caller-supplied operator in a body, query or path.

Relevant mechanisms:

| Anchor | Existing behavior |
|---|---|
| `session.py::mint_token:310` | Mints a signed session token; accepts a issuance-time argument useful for constructing genuinely expired test credentials. |
| `session.py::_verify_token:322` | Verifies signature/payload and rejects expired tokens against the real clock. |
| `session.py::WitnessedOperator:383` | Carries operator ID, handle, display name, tenant and campus. It has no general application-role or zone field. |
| `session.py::_SEAT_SELECT:483` | Resolves an active operator in the current tenant. |
| `session.py::_resolve_operator:497` | Rejects a foreign token tenant before opening its directory connection; resolves an active local seat. |
| `session.py::_set_session_cookie:610` | Retains the existing HttpOnly, SameSite and scheme-dependent Secure behavior. |
| `session.py::login:630` | Uses the fictional directory password seam; refuses password login when SSO is configured or required but incomplete. |
| `session.py::whoami:698` | Already depends on `require_operator`. |
| `session.py::oidc_start:727` | Begins the signed state/nonce flow before there is an operator session. |
| `session.py::oidc_callback:777` | Validates the flow and identity assertion, resolves the seat, then creates the session. |
| `session.py::logout:862` | Clears the browser cookie without requiring it to be valid. |

The existing session TTL is **12 hours**; the OIDC flow TTL is **600 seconds**. QG-1 changes neither. Logout is browser-cookie removal: it does not revoke a copied signed token before expiry.

`db/migrations/0092_the_seat_gets_a_witnessed_name.sql` establishes `spine.operators`, including operator UUID, tenant FK, handle, display name, password hash and active state; tenant/handle uniqueness; nonblank display-name and password-hash constraints; ENABLE/FORCE RLS and tenant policy. **No migration, session store or new database state is needed.**

### Verified console GET inventory

The 20 static GET declarations are:

| Source/decorator line | Effective path | Present posture |
|---|---|---|
| `app.py:567` | `/api/console/queue` | Open data |
| `app.py:594` | `/api/console/cards/{card_id}/evidence` | Open data |
| `console_api.py:398` | `/api/console/send-posture` | Open data |
| `console_api.py:553` | `/api/console/health` | Guarded |
| `console_api.py:632` | `/api/console/escalations` | Guarded |
| `console_api.py:701` | `/api/console/quarantine` | Guarded |
| `console_api.py:905` | `/api/console/cards/{card_id}/ledger` | Guarded |
| `console_api.py:943` | `/api/console/cards/{card_id}/ledger/as-recorded` | Guarded |
| `console_api.py:972` | `/api/console/cards/{card_id}/notices` | Open data |
| `console_api.py:1320` | `/api/console/stale` | Guarded |
| `console_api.py:1383` | `/api/console/cards/{card_id}/late-disposition` | Guarded |
| `console_api.py:1397` | `/api/console/cards/{card_id}/holds` | Guarded |
| `console_api.py:1506` | `/api/console/cards/{card_id}/export` | Guarded |
| `console_api.py:2817` | `/api/console/dispatch` | Guarded |
| `console_api.py:3584` | `/api/console/emergency-handoff/artifacts/{artifact_id}` | Guarded |
| `console_api.py:3608` | `/api/console/emergency-handoffs` | Guarded |
| `console_api.py:3622` | `/api/console/cards/{card_id}/emergency-handoff` | Guarded |
| `session.py:697` | `/api/console/session/whoami` | Guarded identity read |
| `session.py:726` | `/api/console/session/oidc/start` | Bootstrap |
| `session.py:776` | `/api/console/session/oidc/callback` | Bootstrap |

The remaining declarations are 29 guarded `console_api.py` POSTs and two session-control POSTs, login/logout. Count definition: explicit route decorators in these three modules, with their declared prefixes applied. Runtime includes/mounts, duplicates and unusual route shapes remain the **resolved census’s** responsibility.

### Existing census

`packages/spine/tests/test_console_route_guard.py`:

- `CONSOLE_PREFIXES:77` derives the console prefixes.
- `RATIFIED_PUBLIC:84` presently contains four bootstrap/control exceptions **and three data exceptions**.
- `DOCKETED_OPEN:159` presently contains notices.
- `_resolved:180` walks resolved dependencies and included/mounted routes.
- `_is_gated:279` recognizes the actual `require_operator` dependency through the dependency tree.
- `console_routes:307` retains route candidates rather than collapsing duplicates into a dictionary.
- `TheConsoleAuthorizationCensusIsDerived:357` includes totality, unknown-shape, dependency inheritance, HEAD/OPTIONS-only, shadowing, docket, vacuity and stale-exemption controls.

The docket comparison at 542–565 presently expects the notices entry. Changing the route guard alone leaves that old comparison stale and red.

### Existing browser ownership

`web/src/console/ConsoleShell.tsx::SessionRead:73` keys child read/action context by:

```text
[tenant_id, operator_id, handle], cardId
```

It currently unmounts on loading/error, but mounts children when signed out. Storm, CaseRoom and ThisSeat are outside that ownership boundary at 874, 901 and 952.

The test at `ConsoleShell.test.tsx:1136` explicitly expects queue/notices/send-posture requests while whoami is unresolved.

PR-34’s identity-key and stale-response cleanup reasoning is reusable. Its “open reads remain” claim is superseded by ruling 213.

## 1. The design

### Resolve bootstrap explicitly

Ruling 213 selected:

> “Every console route requires a witnessed operator session; the guard test’s open list is emptied. One small unit. Cost to a person: none; a local demo needs a sign-in.”

Its selected option was **“Gate every console read (Recommended)”**. Neither that sentence nor the settlement explicitly reconciles the session-minting GETs.

The buildable interpretation is:

**Every console data or identity read requires a witnessed operator session. Exactly four existing authentication-bootstrap/control method/path pairs remain callable without one:**

1. `POST /api/console/session/login`
2. `POST /api/console/session/logout`
3. `GET /api/console/session/oidc/start`
4. `GET /api/console/session/oidc/callback`

Start/callback create the session they cannot require. Logout must permit removal of a bad cookie. These exceptions expose no console data. **Whoami remains guarded.**

This is an explicit semantic interpretation for the plan door to challenge. Do not exempt the `/session` prefix, gate the entire session router, create a new exception class for data, or reinterpret directory lookup as a console-data clearance.

### Backend change

Add the existing `WitnessedOperator = Depends(require_operator)` dependency to exactly four functions:

- `app.py::console_queue:568`
- `app.py::console_card_evidence:596`
- `console_api.py::console_send_posture:399`
- `console_api.py::console_card_notices:973`

`app.py` needs the corresponding FastAPI `Depends` import. It already imports the session module; use that existing binding consistently.

The dependency resolves **before the handler opens its protected-data connection**. Preserve each reader, tenant assertion, reporter shield, query validation, flat missing-card behavior and response shape. Do not broaden the reader’s role or add a second tenant source.

### Census change

- Remove queue, evidence and send-posture from `RATIFIED_PUBLIC`.
- Set `DOCKETED_OPEN = {}`.
- Change the independently stated expected docket to empty.
- Independently pin the **exact four** bootstrap/control exceptions. Comparing the route table only to an editable exemption dictionary would allow a fifth data exception to pass.
- Retain both-direction totality and stale-exemption checks.
- Retain all inherited-dependency, mounted-route, unknown-shape, duplicate/shadow, HEAD/OPTIONS and vacuity controls.
- Correct historical prose with dated notes identifying ruling 213; preserve the history it describes.

### Browser change

Reuse `SessionRead`:

- Render children only for `seat.at === 'in'`.
- Wrap Storm and ThisSeat with the session boundary.
- Wrap CaseRoom with `cardId` as well as the session identity.
- Preserve the existing sign-in surface outside the boundary.
- Preserve current protected siblings and their identity/card ownership.
- Correct the comments claiming reads remain open.

Resulting states:

| Shell state | Console data panels | Existing sign-in |
|---|---|---|
| Loading | Unmounted; no panel data request | Existing loading behavior |
| Signed out | Unmounted; no panel data request | Available |
| Read error | Unmounted; no stale panel facts | Existing error behavior |
| Signed in | Mounted under witnessed identity | Existing behavior |
| Observed identity/card change | Old context retired; new context reads | Existing behavior |

The server remains authoritative on every request. Browser identity props grant no authority.

**QG-1 promises cleanup when the shell observes session loss/change.** It does not promise instantaneous eviction of already displayed data at the exact cookie-expiry instant. Continuous expiry observation, server revocation and general refresh-race repair are named follow-ons in §6, rather than hidden additions.

### State, failure and transaction boundaries

No new product transaction, lock, worker state, retry, timeout or numeric threshold is added.

- Missing/invalid/expired/foreign session: flat 401; handler data connection and projection reader are not entered.
- Validly signed but missing/disabled local seat: the authentication directory lookup can occur; protected data reader cannot.
- Valid local active seat: existing data read proceeds under its existing tenant and role constraints.
- Missing card after authentication: existing flat missing-card response remains.
- Malformed protected query after authentication: existing validation remains. In particular, the as-recorded cutoff and handoff-list limit retain their existing validation.
- Authentication database unavailable: preserve existing error behavior; do not convert it into an empty successful result or anonymous fallback.
- Worker death, approval concurrency or stale approval: QG-1 adds no worker/approval write and preserves those mechanisms.
- Browser unmount/context retirement: existing effect cleanup suppresses retired child replies.
- In-flight request whose authentication already succeeded: QG-1 adds no cancellation or revocation guarantee.
- Clock movement: preserve existing real-clock token behavior; no clock override or new expiry rule.

The read guard is repeatable and side-effect free apart from its existing directory lookup. Login/logout retain their existing semantics; this unit does not call them “idempotent” beyond what their existing code demonstrates.

## 2. What the machine may not do

The machine must refuse:

- Console data reads without a resolved active local witnessed seat.
- Foreign-campus cookies, disabled/missing seats, expired or malformed credentials.
- Caller-supplied operator identity as a substitute for the cookie.
- A fifth public console exception disguised as bootstrap.
- Data access through a broad prefix exemption, mount, duplicate route or dependency-wrapper bypass.

It must preserve:

- Reporter shielding and elevated-content withholding **after** authentication.
- Existing RLS/role boundaries and flat non-enumerating missing-card behavior.
- Member-owned routes and their established bearer semantics.
- OIDC flow validation and password-seam retirement.

This unit never sends a real notice, seals new product evidence, provisions a real operator, changes who may approve, seats words, declares real-use readiness, narrows a covenant promise, or closes an unrelated floor.

The founder retains sealed-file changes, real activation, unresolved value conflicts and act 1’s physical permission/keystroke act.

## 3. What a person sees

| Person | Observable outcome and next action |
|---|---|
| Operator without a session | Existing sign-in remains available; console data panels do not fetch or display data. |
| Operator signing in locally | Existing real login creates the cookie; whoami resolves the seat; data panels then read. |
| Operator using SSO | Existing start/callback flow remains reachable before sign-in; after successful callback, ordinary guarded reads work. |
| Operator whose loss/change is observed | Old panel context disappears; signed-out/error state is shown through existing shell behavior. |
| Reporter/member/recipient | Their own routes and page behavior are unchanged. Their words, IDs and notice content cease to be available through anonymous console reads. |
| Maintainer | Explicit 401/authentication failure rather than an anonymous successful read; no new maintenance power. |
| Verifier | Existing authenticated export/CLI journey remains intact; QG-1 does not open the held verifier lane. |

### Words and design specification

Update **C/exchange/WORDS-TO-SEAT-2026-10-01.md**, false words first, under ruling 201:

1. **False/current claims to retire:** console aggregates/notices/send posture remain open; unresolved or signed-out shell keeps those reads available; “the acting-plane guard gates acts, never reads.”
   - Sources: the route guard’s exception prose; ConsoleShell comments; affected incumbent tests.
   - Replacement factual record: ruling 213 now guards console data reads; the four exact bootstrap/control exceptions remain.
2. **Existing API refusal:** `_UNWITNESSED` says the seat has no witnessed session and deliberately does not distinguish absent, expired or forged credentials.
   - Preserve these response bytes in QG-1.
   - **Seating provenance was not established by this investigation.** Do not mark the sentence seated.
3. **Existing shell labels:** “no operator signed in” and “the seat could not be read.”
   - Reuse current behavior; do not invent replacement labels.
   - Record their source and existing seating references accurately; this investigation does not establish fresh seating.
4. **Optional explanatory draft**, only if the design door finds an otherwise unexplained empty room:
   - **DRAFT — not seated:** “Sign in to read this campus’s console.”
   - Source: ruling 213’s local-demo sign-in cost.
   - Do not turn this draft into an unmarked rendered promise.

The UI change follows `design/console/DESIGN.md` §§6–7 and §11-A5b: existing layout/tokens, loading materializes without a spinner or content-mimicking skeleton. The changed screen carries **“DRAFT, not locked”** and requires a design door. No member-page change is necessary.

## 4. The paths

### Product-maker allowlist

| Path under C | Why |
|---|---|
| `packages/spine/api/app.py` | Guard queue/evidence and add the existing dependency import. |
| `packages/spine/api/console_api.py` | Guard send-posture/notices; dated correction of open-read claims. |
| `web/src/console/ConsoleShell.tsx` | Extend the existing session boundary to the three formerly open panels; retire data children when signed out; correct comments and apply the design mark. |

**No planned edit to `session.py`, underlying console readers, member routes, migrations or database harness.**

### Witness-maker allowlist

| Path under C | Required work |
|---|---|
| `packages/spine/tests/test_console_route_guard.py` | Empty docket, remove three data exemptions, pin exact four bootstrap exceptions, preserve/extend census controls. |
| `packages/spine/tests/test_session.py` | Replace the explicit open-read expectation; add the guarded-read session matrix. |
| `packages/spine/tests/test_api.py` | Authenticate existing evidence/shield success assertions. |
| `packages/spine/tests/test_console_notices.py` | Authenticate flat-404 non-enumeration assertions; add distinct unauthorized refusal. |
| `packages/spine/tests/test_console_ledger.py` | Preserve the real-intake queue shield control after sign-in; separately assert anonymous refusal. |
| `packages/spine/tests/test_full_loop_rehearsal.py` | Authenticate notice-content success without weakening draft/approval/render checks. |
| `packages/spine/tests/test_journey_1_member_reports.py` | Full refusal/success journey and anonymous-route inventory correction. **BOUND.** |
| `packages/spine/tests/test_journey_3_recipient_guided.py` | Authenticate notice success/privacy assertions while preserving member-page and unauthorized-approval controls. **BOUND.** |
| `web/src/console/ConsoleShell.test.tsx` | Replace unresolved-open-read expectation; extend identity, card, loading/error/out and stale-response controls. |

### Hand-owned record/map paths

- `exchange/CHECKER_CHANGES.md`: append ordinary/bypass signatures, changed checks, digests, refusals, residuals and joint revert.
- `exchange/WORDS-TO-SEAT-2026-10-01.md`: §3 specification.
- `exchange/CAPABILITY_LEDGER.md`: add a hand-marked RED row in ruling 213’s words, under ruling 199. Proposed ID **`J-QG-1`**, class `journey`; the existing `ID_CLASS` accepts `J-`. Do not edit the bound ledger checker to admit it.
- `ARCHITECTURE.md`: hand-enacted ordinary prose under ruling 198; proposed cell in §7.
- `ARCHITECTURE_MAP.md`: regenerate from the landed candidate’s bytes using the existing generator. No generator change is needed.
- Unit evidence under `evidence/doors/qg-1/`: plan/design/ordinary/bypass/checker reports, exact candidate IDs, red/green results, sabotage diffs and reach matrix, real-clock acceptance, stranger-clone result, runtime measurements and residuals.
- `tools/stranger_sources.json`: **hand-only conditional re-binding**, exactly the changed JourneyOne/JourneyThree file digests, after act 1 and ruling 123’s conditions. This is not on either maker’s ordinary product allowlist.

### Incumbent instruments

| Instrument | Lawful treatment |
|---|---|
| `test_migrations`, including ENABLE ALWAYS/RLS anchors and weakening/widening/global-table sets | No schema change; preserve all anchors and sets. |
| `test_tenant_coherence` | No FK/RI-trigger change; preserve. |
| `test_rls_probe` | Preserve; authentication does not replace RLS. |
| `test_access_matrix`, `test_assignment_words` | Preserve existing role/surface and canon-table assertions; do not invent a new role distinction. |
| `test_console_lexicon`, DESIGN §11 | Preserve lexical discipline; record unseated words and design mark. |
| `test_human_act_actor` | No new human act; preserve actor census. |
| `test_notice_templates` | Preserve body/template/render equivalence. |
| `test_statespec` | No lifecycle/model change; preserve generated anchors. |
| `test_living_loop` | Reuse its existing fixture helpers; **do not edit this bound file**. |
| `test_archmap` | Regenerated map must pass existing drift/self-controls. |
| `test_suite_integrity` | Preserve; no skip or weakening. |
| `db/apply_harness.py` | Preserve db-apply gate; no migration needed. |
| `test_capability_ledger` | Preserve bound checker and pinned sets; use admitted row shape and evidence rules. |
| `test_console_route_guard` | Instrument change: ordinary and bypass doors, register entry. |
| Existing privacy/security witnesses | KEEP; no deletion justified by redundancy. |

No sealed-fifteen file is on the allowlist.

### Bound-source and act 1 dependency

The fourteen manifest-bound files include both journey files above. Therefore **QG-1 requires two source re-bindings**, even though the settlement’s older seven-landing act 1 list does not explicitly name QG-1.

Ruling 194 selected a permission rule for **the hand**, with ruling 123 unchanged. Its record says the rule was not physically present. Root’s current instruction confirms act 1 remains unresolved.

Required before landing:

1. Founder installs the scoped permission rule, or performs the exact approved edit himself.
2. Ordinary door signs each changed bound source’s exact bytes.
3. Independent bypass door writes **NO** to “does this bind unreviewed bytes or weaken the instrument?”
4. One computed digest per changed file.
5. Recorded refusal history first, register entry, founder digest and joint source/manifest revert.

No worker writes permission settings. No tool variation circumvents a refusal. Ruling 219 supplies no manifest permission.

Before act 1, the hand can obtain the plan/design doors, commission red witnesses and product work in authorized isolated candidates, inspect diffs, run specifically authorized targeted measurements and prepare the exact re-binding proposal. **A bound candidate is not landable with the old manifest.** No stale binding may be waived to produce a green oracle.

## 5. The witnesses, red-first

A witness maker who does not build the product writes and commits the red witnesses first. The product maker receives that signed red candidate. No database fixture failure, stale binding failure or unavailable provider counts as the intended red.

### W1. Essential journey: anonymous console refuses, authentic operator reads, stranger verifies

Extend the existing admitted E* witness:

`test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG:382`.

Reuse `_report:319`, `_beat:338`, and the existing `LivingLoop._sign_in` binding at 247. The existing first worker beat is at 493; keep the worker’s real beat, controlled fictional understanding/wire and the eventual separately processed CLI proof.

**Move the first new refusal assertion before the current anonymous-route census comparison.** After the real report and beat:

1. Clear cookies.
2. GET the real card’s notices.
3. **First expected red:** `status_code == 401`. Main serves that card’s draft notices without a session.
4. Probe all eighteen guarded GET declarations with suitable existing card/identity paths and valid parameter shapes; each must refuse without console payload.
5. Repeat the four newly guarded routes with invalid, expired, foreign-tenant and disabled/missing-seat credentials.
6. Assert refusal does not contain the fictional report words, report/card IDs, notice body/instruction, approver/reason or staff freeze data.
7. Spy on protected handler connection/read boundaries: they are not entered on refusal. Distinguish permitted authentication-directory lookup for a valid local but disabled/missing seat.
8. Earn a cookie through the real login route; whoami must identify the fictional active local seat.
9. Read queue/evidence/notices/posture successfully. Keep the existing exact queue/evidence/notice schemas, report provenance, withholding and eight-step evidence assertions.
10. Clear the cookie before the existing ledger/export refusal control.
11. Continue the original journey to its export and stranger’s CLI verification.

Update `SESSIONLESS:182` by removing precisely the four data GETs. Preserve the complete member/bootstrap inventory, opaque-mount and SPA controls. Anonymous `with_words` and `with_ids` become independently expected empty sets; do not merely stop examining the remaining public GET bodies.

**σ:** remove the new notices dependency. JourneyOne must fail at the notices 401 assertion. Additional σ for queue/evidence/posture must each redden this journey’s corresponding refusal.

No new test module or container class. No sleep or clock override. Existing worker/CLI finite bounds remain; a bound reached is failure, never skip.

### W2. Recipient privacy retains substantive authorized observations

Extend the admitted E* witness:

`test_journey_3_recipient_guided.py::RecipientGuided::test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them:233`.

Reuse existing `_report`, `_beat`, `_sign_in` bindings at 222–228.

- First notices call around 275: assert unauthorized refusal, then sign in before the substantive draft observation.
- Preserve the subsequent explicit cookie clear and unauthorized approval refusal around 280; keep real authorized approval and exact body equality.
- Preserve the anonymous member page around 322 and all its privacy assertions.
- Before `card_read = notices().text` around 341: assert anonymous 401, sign in, then inspect the **authorized notice body** for the existing recipient-reference omissions.
- Clear cookies again before the existing escalations 401 control around 350; preserve the later sign-in and complete stranger proof.

**σ:** remove notices’ guard; W2 must reject anonymous notice access. Dropping notice shielding/body equivalence must still redden the existing authorized privacy/content assertions. Do not replace those assertions with assertions about a flat 401.

### W3. Session/tenant failure matrix

Use `test_session.py::SessionSeamTest`, existing `setUp:48`, `_sign_in:54`, and existing malformed/expired/foreign-token constructions.

Replace `test_reads_stay_open_no_session_required:393`:

- No cookie: the four newly guarded data routes and existing guarded controls refuse.
- Invalid signature/malformed token: same flat refusal.
- Expired credential: construct an actually expired signed token using `mint_token(now=real_now - existing_TTL - margin)`; keep the real clock.
- Foreign tenant: refusal before authentication DB entry and before protected read.
- Disabled or absent local operator: authentication lookup permitted; data read refused.
- Authentic local seat: real login/whoami and successful reads.
- Cookie removal: subsequent reads refuse.
- Supplied body/query operator names cannot create authority.
- Existing reader/RLS scope remains intact after sign-in.

No general role matrix is invented: the existing seam distinguishes active seat and tenant, not a new operator-role field.

**σ:** four dependency removals; token-verification bypass; tenant-comparison bypass; active-seat predicate removal. Each security refusal witness is KEEP, and each σ’s E* reach is recorded.

### W4. Incumbent open-data expectations

These are the behavioral open-read expectations found by the constrained source sweep:

| Existing test | Required lawful change |
|---|---|
| `test_api.py::ApiEvidenceTest::test_the_EVIDENCE_endpoint_carries_the_shield_it_did_not_write:573` | Sign in the same client before GETs at 621/638. Keep normal/elevated withholding, claim and prompt-hash assertions. |
| `test_console_notices.py::ConsoleNoticesTest::test_the_ROUTE_refuses_FLAT_with_no_enumeration_oracle:393` | Seed a fictional active operator for this custom tenant; real login first for the two 404 comparisons. Add a separate no-cookie 401 comparison. Preserve equal details and no-ID echo. |
| `test_console_ledger.py::test_the_LEDGER_REFUSES_without_a_session_and_NAMES_NOBODY:613` | Keep real intake/fold for OPEN_TENANT. Assert anonymous queue 401; earn a real local session for the existing queue-200/no-reporter control; clear cookies before ledger 401. |
| `test_full_loop_rehearsal.py::test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE:552` | Add anonymous notices 401 after the existing unauthorized approve control; move sign-in before notice-content GET at 789. Preserve draft, render, approval and source-column assertions. |
| JourneyOne | W1. |
| JourneyThree | W2. |
| SessionSeamTest | W3. |
| ConsoleShell unresolved-open-read test | W5. |

The custom notices and OPEN_TENANT fixtures do not establish a usable login merely by naming an approval actor. Add a local fictional `spine.operators` fixture satisfying migration 0092’s constraints, with an active seat and a test password hash accepted by the existing `crypt` login comparison at `session.py:683–688`. Reuse established fictional credential construction, or copy a known fictional seeded hash under explicit fixture tenant context. **Do not edit db_util or LivingLoop to provide a global shortcut.**

Other scoped matches were POSTs, already-authenticated reads or library reads: `test_console_freeze`, `test_console_text_boundary`, `test_journey_4_maintainer_recovers`, `test_living_loop`, `test_process_export`, `test_reason_visible`, `test_verification`, and `test_sms_help` require no newly-open GET cure found in this sweep.

JourneyTwo has stale **prose**, not a discovered open-data success assertion. Do not add a third bound edit merely to rewrite historical commentary; record the stale claim and its ruling-213 correction in the unit’s words/evidence.

### W5. Browser refuses to fetch before identity is resolved

In `ConsoleShell.test.tsx`, replace the test at 1136:

- While whoami is pending, no queue/notices/posture request or data panel.
- On whoami 401, existing sign-in is accessible and no data panel request.
- On error, no stale panels or data request.
- Real/mock-seam sign-in completion followed by witnessed whoami mounts the panels and requests their data.
- On observed identity loss/change, old panels unmount; late replies cannot repopulate them.
- Card change retires CaseRoom’s context.
- Equal identity fields retain existing intended action/draft behavior.
- Keep and extend PR-34 controls around the existing sibling-read tests; do not replace them with only request counts.

**σ:** remove each new wrapper; permit signed-out children in SessionRead; remove the relevant identity/card key. Expected red is respectively a forbidden data request, retained stale facts or wrong-context response.

No fixed wait is added. Use existing deferred promises and bounded test waits; exhaustion fails.

### W6. Census teeth

First commit independently expected empty docket/four bootstrap exemptions. Main should fail because the four data reads remain nongated.

Can-it-fail controls:

1. Add a public console data route: totality red.
2. Put it in `RATIFIED_PUBLIC`: independent exact-four pin red.
3. Add it to `DOCKETED_OPEN`: empty-docket pin red.
4. Guard a former open route but retain its old exemption: stale/totality comparison red.
5. Remove a bootstrap route’s exemption: totality red.
6. Preserve mounted, inherited, unknown-shape, duplicate shadow, HEAD/OPTIONS-only and vacuity controls.

These controls remain the guard’s own witnesses under PR-17. They are not deletion candidates.

### Sabotage evidence and E* reach

At the unit door, every owned product hunk gets a minimal saved σ and a named assertion. Run each σ against the affected targeted witnesses **and the then-current complete admitted E*** list, recording:

```text
σ / exact diff / targeted red / E* reds or NONE / restoration / clean rerun
```

Do not call a fixture failure a product red. Do not remove privacy/security controls because an E* journey also catches their failure.

### Shards and cost

Static assignment derived without importing or running the partitioner:

| Module | Existing six-shard assignment |
|---|---:|
| `test_api` | 2 |
| `test_console_ledger` | 2 |
| `test_console_notices` | 4 |
| `test_console_route_guard` | 3 |
| `test_full_loop_rehearsal` | 4 |
| `test_journey_1_member_reports` | 1 |
| `test_journey_3_recipient_guided` | 3 |
| `test_session` | 1 |
| `test_session_oidc` | 2 |

Basis: five largest modules first; remaining names sorted and dealt round-robin by `statespec_shards.py::partition:268–281`. No new module is proposed; edited modules are outside that heavy five. Recompute at integration if the inventory changes.

**Added seconds are UNMEASURED.** Reusing classes avoids an additional database-class startup. The standing planning estimate is roughly 18–20 seconds per additional database class; this plan adds none. Measure targeted runtimes and all six shards before landing; retain the sealed **1,800-second cap per shard**. No cap or runner edit is authorized.

## 6. Decisions for the orchestrator

1. **Bootstrap interpretation.**
   - First recommendation: accept the exact-four semantic boundary after adversarial plan-door review.
   - Second: if the door identifies an actual unresolved promise/authority conflict, route that specific evidence to the founder while continuing nondependent witness drafting.
   - Gating start/callback is not a viable implementation alternative: it deadlocks first login.

2. **UI scope.**
   - First: reuse SessionRead, wrap the three panels, render data children only when signed in.
   - Second: backend-only landing would meet server refusal but leave a knowingly stale UI/test contract; do not call that the complete QG-1 unit.
   - Design door judges the finite screen change.

3. **Ledger evidence.**
   - First: new hand-marked `J-QG-1` RED row; state advances only on admitted landed evidence under ruling 125.
   - Second: reuse an existing row only if its literal capability already states this promise; no such exact substitute was established.
   - No floor, GREEN state or missing proof is invented.

4. **Act 1 sequencing.**
   - Prepare exact reviewed bound bytes and digests; keep landing parked until physical authority exists.
   - Do not infer permission from the new harness/model.

Named follow-ons outside this cut:

- **Session refresh lifecycle review:** `useSeat::refresh` returns cleanup that its effect uses, while a direct SignIn callback ignores the return. General overlapping-refresh generation/cancellation deserves a separately scoped review; QG-1 does not claim it fixed.
- **Continuous expiry/revocation:** exact-time cache eviction, copied-token revocation and in-flight cancellation require their own promise, mechanism and witnesses.
- **Operator role/zone authorization:** no new general role distinction exists in WitnessedOperator; a wider authorization model belongs to its own unit.
- **Existing broader authentication concerns:** retain their current qualified state; QG-1 is not an SSO deployment or security qualification.

## 7. Forks for the founder

**No new founder-value fork is established by the inspected QG-1 bytes.** The bootstrap interpretation is a challenged engineering reading, not an invented mandatory question.

Reserved acts remain:

### Act 1: physical manifest authority

Ruling 194 selected:

> “you add a rule letting the hand edit that one file in a live turn under ruling 123’s five conditions unchanged”

Its recorded verification says the rule did not exist. Current root confirms unresolved physical act 1.

- First road: founder installs the narrowly scoped permission rule.
- Second road: founder makes the exact independently reviewed two-digest edit.
- Tradeoff: recurring hand execution under the existing two-door net versus recurring founder keystrokes.
- Buildable before either: all non-manifest work, reviewed bound candidates and digest proposal.
- Not buildable to completion before either: lawful bound-source landing.

### Words

Ruling 201 permits preparation of drafts, with unseated words limited to the fictional campus and visibly DRAFT. §3 names the owed inventory. Only the founder seats them; no fresh seating is required to preserve current API bytes and existing sign-in behavior.

### Ordinary canon cell

Under ruling 198, the hand may enact this in the trust-fabric/session section after a door checks it against ruling 213:

> Console data reads require an active local witnessed operator session. The session login, logout, OIDC start and OIDC callback routes remain authentication-bootstrap/control exceptions; they grant no console-data access. Whoami remains guarded.

The second sentence rests on the explicit engineering interpretation. Mark that basis **PRESUMED with the resulting numbered record**, rather than pretending ruling 213 already spells out the exception. If the plan door refuses that interpretation as a value conflict, preserve the refusal and route it; do not narrow a promise silently.

No covenant, constitution, contract, sealed file, real provider, real recipient or new provisional number is needed.

### Mandatory challenge docket for the plan door

Challenge each supporting presumed ruling:

| Basis | Specific challenge and falsifiable consequence |
|---|---|
| PR-17 | Guard self-controls must genuinely redden the guard they certify. A decorative planted control cannot justify KEEP. |
| PR-34 | Retain identity/card ownership and stale-child cleanup; strike the superseded open-read premise. Verify equal-identity draft preservation still holds. |
| PR-192 | QG-1 first-order placement must agree with the settled current roadmap, not the old THIRD STOP sequence. |
| PR-193 | P1 must cover this whole data boundary, not only notices. A data exemption left open falsifies completeness. |
| PR-196/197, insofar as “complete smallest unit” supports this cut | Four backend guards plus truthful browser/witness/instrument treatment must actually be complete. Wider auth work must have named owners rather than disappear. |
| PR-207 | Per-hunk σ, real-clock acceptance and stranger-clone obligations must reach the actual changed paths; paperwork alone is insufficient. |
| PR-208 | Both landing checkers must have built none of the candidate; overlapping authorship invalidates independence. |
| PR-216 | Sweep closure grants sequencing/ownership, not new activation or manifest authority. Test the exact-four bootstrap interpretation against ruling 213. |

Also challenge the hand’s application of rulings 198/199/201/209: none permits weakening promises, inventing seated words, promoting unlanded evidence or assuming physical act 1.

## 8. The cut

### Order and ownership

1. **Plan door**, independent of this investigator and all makers.
   - Reads this whole plan and cited bytes.
   - Decides the bootstrap interpretation and challenge docket explicitly.
   - Records SAFE/REFUSED and all limits.

2. **Independent witness maker.**
   - Owns the nine witness paths.
   - Commits red-first refusal, browser and census witnesses.
   - Demonstrates intended reds against pinned main.
   - Keeps bound digests/re-binding proposal separate from permission.
   - No product fixes.

3. **Distinct product maker.**
   - Owns the three product paths.
   - Implements only §1 against the signed witness candidate.
   - Reports green targeted results and exact diff.
   - No witness edits without returning them to the witness maker.

4. **Design door.**
   - Checks the changed operator states against DESIGN and word status.
   - Confirms DRAFT mark, accessible sign-in and absence of stale panels.

5. **Ordinary unit door and independent bypass door.**
   - Ordinary door reads every product/witness/canon hunk, runs required σ/E* reach, and checks truthful scope.
   - Bypass door enumerates instrument teeth before/after and signs NO only if no weakening, skip, unreviewed binding or new exemption exists.
   - Hand owns register, canon, ledger, words and generated map; each receives independent review.

6. **Act 1 completion and exact two-file re-binding.**
   - Hand acts only under verified physical permission, or founder applies reviewed bytes.
   - Doors sign the resulting source/manifest pairing.
   - Shared manifest and register have one writer: hand.

7. **Integration/landing candidate.**
   - Rebase/integrate against the then-current main.
   - Re-resolve census, partition and map.
   - Full ordinary oracle, all required real-clock acceptances and stranger clone.
   - **Two independent landing checkers**, neither investigator/maker/record author for the candidate, sign the exact candidate.
   - Every cure invalidating reviewed bytes receives renewed affected review.

Witness and product work are sequential. Records/design preparation can overlap only on disjoint files. Manifest, ledger, map and register are serialized by their hand owner.

### Verification commands for the future authorized build

These are proposed future measurements, **not commands run by this investigator**:

- Run the existing unittest runner against the modified modules and `test_session_oidc`; expected successful test completion and exit 0.
- Run the two admitted journey methods by their complete IDs; expected success including their existing separately processed CLI verdicts.
- Run the web package’s existing test script for ConsoleShell and its existing type/build checks; expected exit 0.
- Run the current full oracle through the ordinary landing ceremony (`scripts/land.sh` and its existing oracle); expected all required rows/shards green, with each statespec shard within its sealed cap.
- Run the existing map generator and drift witness; expected no committed map drift.
- Run the existing bound-source/stranger verification ceremony on a fresh authorized clone; expected the exact reviewed binding and required journeys pass.

Before dispatch, the orchestrator uses the actual runner/script arguments in the candidate’s current bytes. This plan does not invent an unverified CLI flag or web test command.

### Evidence required for “done”

- Intended red-first failures, independently produced and committed before fixes.
- Four new guards; eighteen data/identity GETs guarded; exact four bootstrap/control exceptions.
- Empty docket and controls proving entry, stale removal and arbitrary public-exemption bypass are red.
- No protected projection/handler DB read on authentication refusal.
- Authentic success retains schemas, shielding, flat misses, worker journey and CLI proof.
- Browser makes no panel data requests in loading/out/error; observed loss/change retires old contexts.
- Every incumbent expectation above is lawfully regraded.
- Full σ/E* reach matrix, clean restoration and rerun.
- Design, ordinary, bypass and two landing-checker signatures on exact bytes.
- Act 1 physically complete; two changed bound-source digests correctly re-bound.
- Register, canon, map, words and ledger evidence truthful.
- Real-clock and stranger-clone landing obligations completed.
- Full oracle green; runtime limits met.
- Joint revert recorded for source, binding and related records.

No pre-landing GREEN claim. No claim that this closes every authentication concern or authorizes real use.

## 9. What I could not establish

- Runtime resolved-route totals, actual HTTP outcomes, oracle/browser results, added seconds and flake behavior: **UNMEASURED**.
- Served model/effort telemetry beyond requested Sol High.
- Physical act 1 permission or founder edit: root confirms unresolved; no settings read or edit performed.
- Fresh seated-word provenance for the existing session refusal and shell labels.
- Exact authorized success outcomes for every pre-existing guarded route’s missing-object case. The full oracle must preserve their incumbent positive fixtures; absence/refusal must not be mislabeled a universal 200.
- Continuous expiry eviction, copied-token revocation or in-flight cancellation: outside QG-1.
- General operator-role/zone distinctions beyond the inspected tenant/active-seat seam.
- Real SSO/provider behavior, real recipients, held verifier readiness or missing authoritative AC-3 material: neither inspected nor authorized.
- Future integration inventory, exact evidence commit IDs, final digests, register entry number and final ledger state: determined from reviewed built bytes.

## Closure

This is the complete recovered QG-1 plan under the existing brief. **No implementation was performed.**

- Writes, branches, worktrees, commits, pushes, tests, imports, containers, network, provider calls, paid calls, secret/vault/held-lane reads and spawned agents: **none**.
- Worktree/container cleanup: none were created.
- Harness guard refusals: **none**. Missing guessed paths and one repaired awk syntax error were ordinary read-command failures, not guard refusals.
- One output-wall slip occurred: an earlier test-source span printed **fictional phone-shaped literals** despite the brief’s prohibition. They are not repeated here; no real recipient data was printed. This limit breach is disclosed rather than erased.
- The one authorized recovery succeeded; no model switch or repeat sweep occurred.
- **Next firing:** independent plan door. Product implementation remains unauthorized by this report, and bound-source landing remains dependent on physical act 1.