*Offered copy (branch session GOAL [a03a17], 2026-09-26 01:10 IST): measured at `origin/main` `96a6c051` (25 September 2026) unless a branch is named inside; the record has since moved to `e04556f5` (journey 4 landed 01:02 IST on the 26th) — what aged is listed in `CROSSCHECK-2026-09-26.md`. 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4); nothing else differs from the report the agent wrote. Offered to the build session for its own verification, docket line and records landing; not landed by the offering hand.*

# JP-2 — Journeys 3 and 5, end to end, with their failure paths

Investigator JP-2 (Opus 5.5, xhigh). Report only: I made nothing, changed nothing in any checkout, landed nothing and spawned no agents.

- **Tip read:** `origin/main` = `96a6c05129f70a03cc4f224ec58ea096cd113305` after `git fetch -q origin` (exit 0) at 23:22:52 IST. It had not moved from the brief's `96a6c051`.
- **Where I read it:** a throwaway worktree, `~/Work/.libration-platform-worktrees/JP-2`, detached at that sha. It is removed at the end (see §7).
- **What I ran:**
  - `git` reads, and `grep`/`sed` over that worktree.
  - Read-only GitHub API calls:
    - the public verifier mirror's metadata and bytes;
    - the check runs, CI door text and shard logs of PRs #243 (J-3) and #238 (J-5).
  - **No test module and no database container.** Every "red" or "green" run below is a door's run, copied from the door's file on main. I re-ran none of them.
- **Bytes = what the doors judged.** Both journey modules on main are byte-equal to what their doors judged:
  - `packages/spine/tests/test_journey_3_recipient_guided.py`: sha256 `9809a50f0dc30c143bd91a33b7f99c0350cc32de4df0a1ea87290678494983c2`, 526 lines. That matches DOOR-4551:22.
  - `packages/spine/tests/test_journey_5_verifier_establishes.py`: sha256 `a0adb5305c2c322ed5f5499bb0f1a34ff13ea77741a97224317d5851a1eabcf9`, 351 lines. That matches DOOR-4549:298.
  - Command: `shasum -a 256` and `wc -l` on the worktree files.

**How I graded — the conservative reading, stated.**
- **PROVEN** means both of these hold:
  - a door re-drove the hop (a sabotage it applied turned it red, or it ran the hop and read the output);
  - that door's report is on main.
- **Every such proof is narrow.** It was made on the door's own machine (macOS, Python 3.14.3, OpenSSL 3.6.3: DOOR-4551:165, DOOR-4549:136). It ran on a stubbed model, fake SMS and email wires, and a local test timestamp authority that the test itself generates. I repeat that scope wherever it matters.
- **Hops whose verdict passes through the published verifier's OpenSSL path are graded BUILT, NOT PROVEN.** They are PROVEN on the door's platform only. On CI's OpenSSL 3.0.x the doors could not verify them, and the ledger keeps every such row off GREEN (§3.4). This is the conservative reading of the founder's column definitions, and I chose it deliberately.

---

## 0 · What this comes to (no further than the evidence)

**Journey 3, delivery.**
- One rehearsal on main walks a notice from start to finish: a named human's signature, the authorization fence, per-channel consent, a **fake** SMS wire and a **fake** email wire, the recipient's page, the last inch and a harm correction. It ends in an export the in-tree CLI verifies.
- Its door is DOOR-4551, verdict `SAFE`. It re-drove the maker's 40 sabotages, 40 of 40 red.
- **Every accept in that rehearsal is a fake's accept.** The docstring says so at `test_journey_3_recipient_guided.py:93-95`.
- **No real person can receive anything from this platform today.** There is no provider adapter in the product code. `worker.main()` prints `worker: wires unconfigured — sms (no provider), email (no provider)` and passes no wire (`packages/spine/worker.py:2201-2213`).

**Journey 5, verification.**
- One rehearsal on main shows what a stranger can do when the operator hands over a file, a CA and a head. From the bundle alone the stranger establishes the order of events and the approving human, and the CLI refuses a flipped byte, a rewritten tail and a planted imprint.
- Its door is DOOR-4549. It refused twice (B1, B2) and then wrote `SAFE`.
- **Every limit below comes from the bytes:**
  - **The CA is a test authority in every run on main.** No production signer exists.
  - **The head comes from the operator's own database.**
  - **The platform limit applies.** The proof holds on the door's platform. On CI's OpenSSL 3.0.x it could not be verified.
  - **The published verifier is an older program.** The copy published on GitHub (`librationhq/libration-export-verifier`, last pushed 2026-08-28) is not the CLI the tests run (§3.6, my measurement).

**The ledger.** Every J-3 and J-5 row is AMBER (`exchange/CAPABILITY_LEDGER.md:219, 221, 228, 229, 230`). None can go GREEN on the journey witnesses today, for two reasons:
- neither journey module is admitted to E\* (`exchange/TESTING_DOCTRINE.md` §8.7 admits only the loop-ends test);
- neither is in the ledger test's `HEDGED` list (§4, finding 8).

---

## 1 · Journey 3 — protective guidance reaches the person who needs it

The one witness is `tests/test_journey_3_recipient_guided.py::RecipientGuided::test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them`. Its door is `evidence/doors/m4-j3-2026-09-25/DOOR-4551.md`, which reviewed tip `24b20f02`. The door's words:
- the BLOCKING section reads "**None.**" (lines 235–237);
- its last line reads "SAFE" (line 312).

The CI door on PR #243 wrote "libration-door — records door, exit 0 → APPROVE". I read that from the GitHub API reviews of PR 243.

**The story.** Four fictional residents:
- Okafor, reached;
- Wren, high-need, whose number the carrier refuses;
- Tam, whose send is lost after the bytes left;
- Nadia, who sent STOP long ago.

### 1a · The hops

Test line numbers are those of the module on main. "S" and "D" numbers are DOOR-4551's tables (lines 85–141).

| # | hop (component boundary) | what runs | witness (module leg, lines) | door · verdict as written | column | what is missing |
|---|---|---|---|---|---|---|
| 1 | report → understand → **draft; the machine stops there** | `worker.beat` organ 1 on the **stubbed model**; `notify/draft.py::assess_and_draft` → `compose.compose_notice` | ① `:243-248` | 4551 S01 "RED · 247 (①) · `AssertionError: 'approved' != 'draft'`" | PROVEN (stubbed model) | A real model in a running process: I-7 AMBER (`CAPABILITY_LEDGER.md:240`); G-I-7g WAITS-FOUNDER (`:212`) |
| 2 | seat is shown the words → **signs** → the signature binds exactly those words | `POST /api/console/notices/{id}/approve`; `compose.record_approval` seals `notice.approved` with `_actor` human (`notify/compose.py:870-876`) | ① `:249-266` | 4551 S02 (cookieless 200≠401), S03 (body-named approver 200≠422) and S04 (bound≠shown) all RED; **D1 GREEN** (A1) | PROVEN for the refusals and shown = bound. **BUILT, NOT PROVEN** for "the sealed approver is the session's own human": DOOR-4551 A1 is open | (a) A leg that fails if the route seals a constant name. D1 "`console_approve_notice` seals `approver_ref=\"dean-rivera\"` instead of `operator.handle`" stayed GREEN (DOOR-4551:137); no one has established whether another test refuses it (DOOR-4551:245). (b) G-1: "approval bound to an authenticated reviewed artifact … lands after the founder's act 10" (G-A2-a RED, `:155`) |
| 3 | **the fence**, claim → wire (approval + live tokens, state, freeze, cap, snapshot identity, graph release, expiry) | worker `_arm_approved`; `notify/dispatch.py::claim_for_send`, `proceed_to_wire`, `current_epoch` (`:240-433`) | ⑦ expiry leg `:403-423`. Elsewhere: R-S7.freeze (`:277`), R-S7.epoch (`:275`) | 4551 S31 RED at 419; D3 (expiry leg blinded) RED at 419. R-S7.freeze and R-S7.epoch are GREEN on doors 4522 / 4464 (both end `SAFE`) | PROVEN: the expiry leg in J-3; the freeze, revocation and cap legs in their own modules | (a) The type lock is not on the send path: G-A2-b RED (`:156`). (b) "No production writer of `revoked_at` exists yet" (`dispatch.py:479-481`), so the revocation leg has nothing to listen to. (c) A refusal is not sealed and never dead-letters (worker.py:197-203; G-A10-a RED `:176`). (d) The over-cap second approval is unbuilt: "that ceremony is unbuilt (named, not simulated)" (`dispatch.py:428-432`); the founder ruled cap-refuse-only for the pilot (`WIRE_GATE_CHECKLIST.md:74`) |
| 4 | **consent at the drive**: STOP withholds the channel it arrived on and no other (ruling 116); the Q-38 carve-out | `notify/send.py:941-949` (`_consent_why`); withheld → `endpoint_suppressed` plus a `delivery.endpoint_suppressed` seal (`send.py:973-1001`) | ② Nadia never on the wire `:269-273`; ⑥ Okafor's SMS STOP withholds SMS only `:358-401` | 4551 S05, S28, S29, S30 all RED. Also R-S1.sms-stop (DOOR-4455), R-S7.stop, R-S7.emergency: all GREEN | PROVEN (fake wires) | (a) The email opt-out link is owed: "no email carries an opt-out link today" (J-3 docstring `:79-80`; G-J1-b2 RED `:232`). (b) The inbound STOP route is unauthenticated in the sandbox (row 7 of §1b) |
| 5 | **worker → seam**: the signed words plus the person's own link | `send.py:952-960`: the link is appended "at the wire, OUTSIDE the signed bytes", on base `SPINE_PAGE_BASE_URL`, else `https://notice.example.edu`. Body = `f"{rendered}\n{base}/n/{page_token}"` (`:1003`). The email subject is the whole signed body (`:961-967`) | ② `:287-293` (one phone: Okafor's) | 4551 S08 (her phone carried words the human did not sign) and S09 (not her own link) both RED | PROVEN for SMS on the fake seam. **BUILT, NOT PROVEN for email content** | No J-3 leg asserts an email's subject or body. `FakeMail` keeps only the address (`test_living_loop.py:160-165`), and ⑥ asserts only `mail.sent == [MAIL[OKAFOR]]` (`:389`) |
| 6 | **seam → a real carrier or mailbox** | nothing. `SmsAdapter` and `EmailAdapter` are Protocols (`notify/sms.py:37-50`, `notify/email.py:48-60`). `main()` passes no wire (`worker.py:2201-2213`) | none | none | **NOT STARTED** (no bytes; ledger WAITS-FOUNDER: G-I-1g `:207`, G-I-3g `:209`) | See §2 |
| 7 | **the provider's answer recorded as what it is, the wire named** | `send.py:1004-1031`: `SendRefused` → `failed`; `SendAmbiguous` → `outcome_ambiguous`; an accept → the channel's own rung. Every move is sealed `delivery.state_changed` with `wire` | ② four fates `:274-280`; ⑨ `(channel, to, wire)` `:474-481` | 4551 S06, S07, S37 all RED | PROVEN on fakes | (a) No SMS delivery evidence after the accept: the only webhooks are `/webhooks/sms/inbound` and `/webhooks/email/events` (`packages/spine/api/app.py:619, 733`). (b) The email-events webhook is "[sandbox] … SES has never driven it" (I-4 `:237`) |
| 8 | **the recipient taps the link → the page** | `GET /n/{token}` (`app.py:887`); `_notice_html` (`app.py:1130-1218`) | ③ `:295-319` | 4551 S10–S19 all RED | PROVEN, through TestClient only: no deployed host | (a) **The page carries no content.** It says "The notice's own content is not published here yet." (`app.py:1188-1189`) while the ratified SMS says "Open the link in this message for what is known." (`db/migrations/0104_…sql:63-64`); DOOR-4551 A9(b). (b) A real host does not exist: the base defaults to `notice.example.edu` (`send.py:960`), and the branded domain is a founder/config act (`evidence/maps/journeys-2026-09-24.md:587`). (c) The token "DOES NOT EXPIRE, AND IT CANNOT BE ROTATED" (`app.py:932-934`) |
| 9 | the tap is counted, never a read; sealed with a band that names nobody | `app.py:1077-1082` (first counted fetch seals `delivery.page_fetched`: delivery_id, fetch_count, first_fetched_at) | ③ first tap not counted `:311`; ⑧ `:425-443`; ⑨ `:490-496` | 4551 S17, S32, S39 all RED | PROVEN | The door could not verify timing on slower hardware; per DOOR-4551:295 it would fail red, never green |
| 10 | **unreached → the seat's last-inch queue** (high-need first) → a named human closes it | worker organ 4, `notify/restore_reach.py::open_restore_reach_tasks`; `GET /api/console/escalations` (gated); `POST …/escalations/{task_id}/resolve` | ④ `:321-344` | 4551 S20–S24 all RED; D5 (high-need ordering removed) RED at 329 | **BUILT, NOT PROVEN.** The hop works as asserted, but a finding is open | (a) After a named human closes Wren's task, the next beat opens a new one. This is door 4525's A7, re-measured on the routes by DOOR-4551:208-215; its cause is `restore_reach.py:731-735`; it is docketed at `exchange/DOCKET-2026-09-25.md:128`. (b) An ordinary person whose only row is `outcome_ambiguous` is never tasked: "dropped PERMANENTLY" (`restore_reach.py:98`); pinned by ④ and S22 |
| 11 | a named human finds harm → correction → confession → apology per channel | `POST …/corrections`, `POST …/confessions`, `worker.beat` | ⑥ `:358-401` | 4551 S26–S30 all RED | PROVEN (fake wires) | (a) No cookieless refusal is asserted on corrections, confessions or escalation-resolve: DOOR-4551 A2, D2 stayed GREEN; the module claims none. (b) The apology's email content is not asserted (as in row 5) |
| 12 | **the stranger**: route export → file → the in-tree CLI in its own process, CA and head pinned → GREEN; a failure dressed as delivered → `RED [canonical]` | `_skeptic` (`test_living_loop.py:2498-2531`); `verifier/verify_libration_export.py` | ⑨ `:445-522` | 4551 S33–S40 all RED; D4 RED. Hand run, verbatim: "GREEN: 1 anchored card(s); all 47 events covered and verified against your CA bundle(s) (head pinned and reached)"; on the dressed bundle "RED [canonical]: event seq 26 — …" (DOOR-4551:155-162) | **BUILT, NOT PROVEN** (conservative: the OpenSSL hedge, §3.4). PROVEN on the door's macOS/OpenSSL 3.6.3 | (a) The CA is a local authority the test generates (`test_living_loop.py:2392-2407`). (b) The head is read from the operator's own `spine.chain_state` (`:2508-2511`). (c) What the bundle cannot tell a stranger is in §3.3 |

### 1b · The failure paths

| # | failure path | what happens today (bytes) | witness | door · verdict | column | what is missing |
|---|---|---|---|---|---|---|
| 1 | **distress** (a frightened recipient) | The critical, urgent and unclassified bodies carry "If this is an emergency, call 911."; the elevated and routine bodies do not (`0104:60-94`). The page always does (`app.py:1216`). A reply is **not threaded** to the notice (J-3 docstring `:85-87`; ledger J-3 `:219` "There is no reply path"). A non-keyword SMS reply becomes a **new report** through intake (`app.py:660-700`). Its reply text is only returned: "Nothing here SENDS: the reply is returned text; the outbound seam carries it at the wire gate" (`app.py:640-641`). An SMS tripwire card "can reach no terminal by any lawful path" (J-1.distress `:222`) | ③ asserts the page's 911 line (`:309`) | 4551 S16 RED | the page line PROVEN; the reply-as-report is J-1's (door 4550), not walked as a recipient's reply; **reply threading NOT STARTED** | A reply path; an outbound wire that carries replies; an SMS tripwire terminal (J-1's) |
| 2 | **ambiguity** (a send whose fate is unknown) | Recorded `outcome_ambiguous`, which has no outbound edge: "may not move outcome_ambiguous → queued". Nothing reconciles. An ordinary person gets no task. By my reading, a high-need person whose only row is ambiguous also gets none: `_CLOSED` needs `failed` or an `accepted_at` (`restore_reach.py:260-263`); I did not drive this. On a reopened card the hold reads `unreached` forever: DOOR-4551 A9(c), measured by the door's probe (DOOR-4551:221-228) | ② `:274-280`; ⑤ `:346-356`; the ④ pin | 4551 S07, S25, S22 all RED | recording PROVEN; **handling NOT STARTED** | G-A10-b RED (`:177`); `mark_ambiguous` is not run (`worker.py:192-196`) |
| 3 | **an interrupted session** | The recipient has no session: the page is a capability link (③ runs with cookies cleared). The operator's session is J-2.interrupted (AMBER, `:226`), not walked here. **The worker interrupted mid-send:** rows stay `sending`, because "`resume_send` and `mark_ambiguous` are not run" (`worker.py:192-196`), and there is no reaper (`dispatch.py:53-58`). A `sending` row "holds an ordinary person's task open-ended" (`restore_reach.py:93-98`) | isolated witnesses only (AC-10 `:141`) | none for J-3 | **NOT STARTED** (G-A10-a RED `:176`: "`resume_send` and `mark_ambiguous` wired into the beat, a claim reaper and a visible dead-letter") | the wiring, the reaper, the dead-letter |
| 4 | **unavailable staff** | Nobody signs the draft: an escalation opens "on a draft nobody signed" (`paging.py:11-15`; isolated witness `test_stale_clock.py:151`). Nobody works a high-need last inch: the page arm fires at any hour (`paging.py:23-31, 42-44`). **Every page is a row, not a message:** "no provider, credential, or network call exists behind this module … A page row therefore claims only that the LAW ran" (`paging.py:34-40`). J-3 does not walk the page: "needs a campus window and an on-call contact this campus does not configure" (docstring `:88-91`) | not in J-3; J-2.unavailable (`:227`) cites J-2's module | DOOR-4552 (J-2's; not read by me) | **BUILT, NOT PROVEN** for J-3; the pager wire is NOT STARTED (I-10 `[seam]` `:243`) | a real pager channel; the named-human paging leg is "STAGED" (`paging.py:27-29`) |
| 5 | **a stale approval** | Expiry: refused by name, and the notice stays `approved` (⑦). Freeze: refused (R-S7.freeze). Revoked or cap lowered mid-hold: refused (R-S7.epoch). **What a refusal leaves:** the item goes back to `pending` and is retried on every beat, "forever, with `attempt_count` climbing and no page" (`worker.py:197-203`); it is reported only in the beat's return (`worker.py:825-831`), and by my reading it is not sealed. An expired notice that never dispatched is never ended, because the sweeper "sweeps `notice_active`, and a notice that has never dispatched is still `approved`" (`dispatch.py:328-331`) | ⑦ `:403-423` | 4551 S31 and D3 RED | refusals PROVEN; revocation **BUILT, NOT PROVEN** (no production writer, `dispatch.py:479-481`); **G-1 IN PROGRESS** per its row: "Door 4436 found it SAFE and bypass door 4437 NO; it lands after the founder's act 10" (`:155`; I did not read those doors); dead-letter NOT STARTED | G-A2-a, G-A2-b, G-A10-a |
| 6 | **a delivery failure** | Refused → `failed` plus a last-inch task at once (② ④). Lost → path 2. Withheld by consent → `endpoint_suppressed` plus a seal plus a task (② ④ ⑥). Stopped at the fence → path 5. A channel with no seam configured → counted `unroutable`, and the row stays `queued` (`send.py:969-972`, by reading). An email bounce after the accept demotes the row (AC-3 `:134`; isolated) | ② ④ ⑥ | 4551 S06, S21–S24 RED | refused, lost and withheld PROVEN on fakes; the bounce demote is BUILT, NOT PROVEN in J-3 | every real-provider failure shape (§2.3) |
| 7 | **a privacy boundary** | Page: no other resident, and not her own ref or number (③). The card's open notices read names no resident (③). The escalation queue is gated (④). The export is gated (⑨) **but carries the whole tenant chain to any seat, with names in it** (§3.5). The inbound SMS and email webhooks are unauthenticated in the sandbox: "today anything reaching the port can claim any `From`" (`WIRE_GATE_CHECKLIST.md:119-127`; I-2 `:235`, I-4 `:237`) | ③ ④ ⑨ | 4551 S10, S11, S19, S20, S33, S39 all RED | the gates PROVEN; **the shielded export view NOT STARTED** (G-A16-c RED `:200`); **webhook signatures NOT STARTED** (G-I-2g `:208`, G-I-4g `:210`, RED) | a shielded export; signature validation (without it a STOP or START can be spoofed) |
| 8 | **an appeal** | A recipient cannot contest or appeal anything; nothing produces an appeal (J-1.appeals RED `:231`; AC-13 RED `:144`; G-A13-b RED `:185`) | none | none | **NOT STARTED** | the producer and the route |

**Legs the module itself names as not walked** (docstring `:57-91`, quoted by the door as honest):
- U11i's `never_sent`, `no_last_inch` and `correction_unreadable` holds. They are "witnessed by fixture only" (ledger `:229`).
- The ambiguous reconcile.
- The dead-letter and reaper.
- Ruling 116's email opt-out link.
- The page's content.
- A reply path and a real wire.
- The on-call page and the send freeze.

DOOR-4551 A5 adds two the docstring does not name: G-1, and the fence's revocation, cap and release legs (DOOR-4551:62, 257-260).

---

## 2 · The wires

### 2.1 · How a real person is protected today, in the bytes

1. **No provider exists behind either seam.**
   - `sms.py:5-8`: "Until then NOTHING in this repo can reach a phone: there is no provider, no credential, no network call anywhere behind this Protocol."
   - `email.py:3-5`: "NOTHING in this repo can reach a mailbox."
   - My check: `git grep -n -i -E 'twilio|boto|smtplib|import requests|import httpx|urllib\.request|http\.client|aiohttp|sesv2|sns' -- packages ':!packages/spine/tests'` prints Twilio and SES only in prose (`app.py`, `send.py`, `sms.py`, `worker.py`).
   - The only network clients are:
     - `api/oidc.py:74` (operator SSO; I-9 SCOPE-PHASE-2);
     - `proof/tsa.py:34, 131-134` (the chartered TSA act, "run by a hand");
     - `understand/client.py:80` (the model).
   - `git grep -n -E 'wire\s*=\s*"|wire: str = ' -- packages verifier ':!packages/spine/tests'` prints nothing. So no concrete adapter declares a wire in product code, and every `wire = "fake"` is a test double (`test_living_loop.py:141, 158`).
2. **The running process is handed no wire.** `worker.py:2201-2207`: "BOTH WIRES, UNCONFIGURED, AND SAID SO: no provider exists for either seam (ruling 71: fakes disclosed as fakes, no real wire without his word; 85: Twilio and the SES domain are his), so `run_forever` gets neither and nothing sends before a provider." `run_forever(…)` at `:2212-2214` passes no `adapter` or `email_adapter`, and a seam left unconfigured makes the dispatch organ report `unconfigured` (`worker.py:111-114`; `beat`, `:1488-1520`).
3. **The kill switch and the cap, migration 0067** (`db/migrations/0067_the_kill_switch_and_the_cap_are_stored.sql`):
   - `spine.send_policy` is seeded with `('blast_radius_cap', '{"cap": 150}', …, 'founder (E9.2 second-approval threshold, ratified 2026-08-06)')` and `('global_send_freeze', '{"frozen": false}', …)`, "seeded UNFROZEN — throwing it is the founder's POLICY" (`:11-15, 31-35`).
   - `spine.tenant_send_freeze` is per campus, under FORCE RLS (`:37-48`).
   - The fence reads both at the claim and at the wire, and refuses outright:
     - a live freeze: "no wire proceeds while it holds";
     - an over-cap signed audience: "a DISTINCT SECOND approval is required, and that ceremony is unbuilt" (`dispatch.py:377-433`).
   - A missing or malformed policy row refuses rather than defaulting (`dispatch.py:389-412`).
   - Who threw a switch is written by the schema (0083; `WIRE_GATE_CHECKLIST.md:167-191`). I did not read 0083.
   - The freeze route is `POST /api/console/send-posture/freeze` (R-S7.freeze GREEN, `:277`).
4. **The founder's rulings on the wires, cited by line:**
   - **Ruling 71** (`exchange/RULINGS_2026-09-24.md:390-423`): Phase 1 demonstrates SMS and email "on the ruled fake wires with their states disclosed as a fake's states in the export … no real wire is connected without his word (ruling 20; the never-line)" (`:414-418`).
   - **Ruling 85** (`:838-866`): "SES domain this week; Twilio when the pilot shape needs it (Recommended)"; "the domain's name enters the repository only as a configuration value he places outside the tree" (`:860-861`).
   - **Ruling 97** (`:1352-1376`): the SES adapter may send "FICTIONAL notices to his own verified recipient address and to no other … SES stays in its sandbox". It "takes effect on his word 'the SES domain is verified' (85). Twilio and every other wire stay closed." (`:1369-1373`).
   - **Ruling 111** (`exchange/RULINGS_2026-09-25.md:43`): "SES domain this week (I-3g)"; "Standing egress grant with a ceiling (I-6g)"; "Twilio account when the pilot shape needs it (I-1g)"; "Open the design-partner campus search now". Also: "the ceiling N and the authority's name are his to state (the digest asks); until then the signer is built against the local authority and named as such."
   - **Ruling 100** (`RULINGS_2026-09-25.md:6`): "anything reaching a real person, real data or money" is his.
5. **His word is not on main.** The 09:00 digest still asks for it: "then say 'the SES domain is verified'" (`exchange/digests/2026-09-25-0900.md:64`). The docket on main (`exchange/DOCKET-2026-09-25.md`, 201 lines, ending 08:37 IST) and `session/HANDOFF_LOG.md` carry no such word. `git grep -i 'domain is verified'` over those files and the digests finds only the digest's request.
6. **Recipient allowlist: none exists in the product.** `git grep -i 'allow.?list|whitelist|verified recipient'` over `packages db web verifier infra evals WIRE_GATE_CHECKLIST.md` finds only the policy and reason allowlists of migrations. Ruling 97's "his own verified recipient … and to no other" is today a ruling with no code: the SES adapter it governs does not exist. **The only thing between this platform and a real person is the absence of an adapter.**
7. **The partner lane.** No bytes. Ruling 111 opened "the design-partner campus search". The digest says "reaching anyone is yours" (`exchange/digests/2026-09-25-0900.md:67`). Every recipient in every test is fictional; I-13 (SIS membership) is SCOPE-PHASE-2 (`:246`).

### 2.2 · What a real send would require (from the bytes and the rulings)

1. **A concrete adapter behind each Protocol.**
   - A Twilio `SmsAdapter` with `wire = "twilio"` (`sms.py:40-47`): G-I-1g, WAITS-FOUNDER (`:207`); his Twilio account and toll-free verification (ruling 85).
   - An SES `EmailAdapter` with `wire = "ses"` (`email.py:49-52`): G-I-3g, WAITS-FOUNDER (`:209`), plus his word under ruling 97.
2. **`worker.main()` must pass them** to `run_forever`. Today it prints "wires unconfigured" (`worker.py:2205`).
3. **Signature validation on the inbound routes.**
   - Twilio's form-encoded body and signature: G-I-2g RED (`:208`); `WIRE_GATE_CHECKLIST.md` 2b.
   - SNS signatures on email events: G-I-4g RED (`:210`); checklist 2c.
4. **A real host for the page:** `SPINE_PAGE_BASE_URL` set to a branded domain (`send.py:960`), and a deployed API. There is no deployment: CI's `exit-drill` is waived because "There is no deployment" (CI log of PR #238, shard 3). The AWS runway is checklist 2d / ruling 85 "AWS/ECS stays Phase 2".
5. **The checklist's own bar,** `WIRE_GATE_CHECKLIST.md:208-212`: "A real send is lawful only when **all of**: item 1 (green gates), §2a–2d (the wire), Q-37 …, and Q-38 + Q-25 … are complete." Items 1 and 2a–2d are unchecked (`:19, 109, 119, 128, 135`).
6. **Before any first real email to a member:** the opt-out link ruling 116 owes. "every first email carries a working opt-out, witnessed" (RULINGS_2026-09-25.md, ruling 116's reading); G-J1-b2 RED (`:232`).
7. **A real membership source** for a real campus (I-13, Phase 2) and a design-partner campus (ruling 111). Today the audience is fixture rows.

### 2.3 · Never exercised against a real provider

This is what the tree shows: no adapter exists on main, so none of the following has run against a real carrier, mailbox or pager in any witness on main. I did not search other branches, the full history, or anything outside this repository.
- An SMS send.
- An SMS delivery report: there is no route.
- An inbound Twilio body and signature.
- An SES send.
- An SES/SNS bounce or complaint on `/webhooks/email/events`: "SES has never driven it" (I-4 `:237`).
- A page to an on-call human (`paging.py:34-40`).
- The notice page on a real domain.
- Carrier prefetch against the ten-second window. The window is ruled (Q-28); the prefetchers are real only on real phones.
- Per-carrier DLR fidelity: SC-P4.live-delivery, SCOPE-PHASE-4 (`:321`).

### 2.4 · What the recipient actually receives, and what happens on refusal, loss or a stop

**SMS.** The signed body, a newline, and `{base}/n/{page_token}` (`send.py:1003`). The body is a ratified template (`0104`, `FOUNDER_RATIFIED`, `A45-RAT 2026-08-20`) filled with `{place}` and `{campus}`. For example, `ordinary.critical` reads: "Safety notice about {place}. Someone may be in danger there right now, or cut off from where they must be. Open the link in this message for what is known. If this is an emergency, call 911. — {campus}" (`0104:60-64`). The link is "PER PERSON … appended HERE, at the wire, OUTSIDE the signed bytes" (`send.py:952-958`).

**Email.** The same body and link. The subject is the whole signed body: "No ratified subject exists" (`send.py:961-967`). There is no opt-out link.

**The page.** "Campus notice" and then:
- the owner;
- "Approved by {seat} on {time}.";
- the validity line;
- "This page carries the record of who authorized this notice. The notice's own content is not published here yet.";
- the fetch sentence;
- "If this is an emergency, call 911." (`app.py:1177-1217`).

**So a recipient who follows the SMS's instruction to open the link "for what is known" learns who authorized the notice and nothing about the incident.** DOOR-4551 A9(b) calls this "a product wording finding for the founder … not a ground against the unit" (DOOR-4551:216-220).

**The byte-equality the J-3 row claims.** The row (`CAPABILITY_LEDGER.md:219`): "the signed words and the reached recipient's own link, byte-equal to what the seat was shown (one of the four residents is reached …)". What the module asserts:
- the words the seat was shown (`source: notice_columns`) equal the words the signature binds (`source: signed_artifact`) (`:263-266`);
- the fake phone's text before its last newline equals those signed words (`:287-290`);
- the link's path is `/n/{her own page_token}` (`:291-293`).

The equality is shown → signed → wire for the **words**, on **one** fake phone. The link is not something the seat was shown: it is appended outside the signed bytes. The row's parenthesis groups "the reached recipient's own link" under "byte-equal to what the seat was shown", which is wider than the assertion (§5, item 1). No email body is asserted.

**When a send is:**
- **Refused:** the row goes `failed` with the carrier's words, and a last-inch task opens at once (② ④). That is PROVEN on a fake refusal. A real refusal has never happened.
- **Lost:** the row goes `outcome_ambiguous`, permanently. There is no reconcile and, for an ordinary person, no task (§1b row 2).
- **Stopped by the member:** the row goes `endpoint_suppressed · opted_out`, sealed, and a task opens (② ④ ⑥). Only the channel the STOP arrived on is stopped (ruling 116). Emergencies still reach a STOPped endpoint (R-S7.emergency `:280`).
- **Stopped by the fence:** nothing leaves; the item is retried every beat, unsealed, and never dead-lettered (§1b row 5).
- **Stopped by the absence of any wire (today):** "Unconfigured ⇒ nothing is claimed, nothing is driven" (`worker.py:111-114`). Authorized sends "ACCUMULATE on the rail and are claimed the day a wire is wired" (`test_living_loop.py`, the expired-apology test's docstring). The fence's expiry leg exists for exactly that day.

---

## 3 · Journey 5 — establishing what happened afterwards (a stranger verifies)

The one witness is `tests/test_journey_5_verifier_establishes.py::VerifierEstablishes::test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE`. Its door is `evidence/doors/m4-j5-2026-09-25/DOOR-4549.md`. Its verdicts as written:
- "*Verdict on `f879b495`, written 2026-09-25T07:43:39Z: REFUSED (B1).*" (`:188`);
- "*Verdict on `1119e872`, written 2026-09-25T08:04:13Z: REFUSED (B2).*" (`:280`);
- "*Verdict on `65ed4135`: B1 and B2 are both cured. …*" (`:366`), then "SAFE" (`:368`).

The CI door on PR #238 **could not judge**: "libration-door — records door, exit 2 → COMMENT … THE DOOR COULD NOT JUDGE … the harness exited 1". That is from the GitHub API reviews of PR 238. It is a could-not-judge, not a verdict.

### 3.1 · The hops

| # | hop | what runs | witness (leg, lines) | door · verdict as written | column | what is missing |
|---|---|---|---|---|---|---|
| 1 | every act sealed → fold → one genesis-rooted chain | staging in the act's own transaction; `store/fold.py` on each beat | ③ story order `:223-234` | 4549 s2 (`from_correction: []`), d5 and d7 all RED | PROVEN | — |
| 2 | **anchor**: a checkpoint signed by a timestamp authority | `store/anchor.py::checkpoint_card` with `sign` from `worker.assemble_signer` (`SPINE_LOCAL_TSA_DIR`) | every run uses the local test authority (`test_living_loop.py:2392-2407`) | DOOR-4454 (N1, `SAFE`) for the local signer | local TSA **BUILT, NOT PROVEN** (I-5 AMBER `:238`, the hedge); **a production signer NOT STARTED** | G-I-6g WAITS-FOUNDER (`:211`). I-6: "No production signer posts to either" (`:239`). "no anchor of any card outside tests" (`evidence/maps/acceptance-2026-09-24.md:98`). Ruling 111: N and the authority's name are his to state |
| 3 | the operator fetches the export | `GET /api/console/cards/{id}/export` behind `Depends(require_operator)` (`console_api.py:1422-1426`); `proof/export.py::export_card` reads **every** event of the tenant (`export.py:90-93`) | ① `:199-216` | 4549 s1 RED (`200 != 401`); s6 and s7 "were never run by me" (DOOR-4549:355). R-S8.export-gate GREEN (`:294`, DOOR-4522 `SAFE`) | PROVEN | The route serves the whole tenant chain (§3.5) |
| 4 | **file + CA + head handed to the stranger out of band** | no mechanism. The rehearsal reads the head from the operator's `spine.chain_state` (`test_living_loop.py:2508-2511`) and hands over its own authority's `ca.crt` | ② | — | **NOT STARTED** | An independent source of the head. `tsa2_ref` and `institution_push_ref` "are columns with no writer" (acceptance map `:98`); G-A12-a RED (`:182`) |
| 5 | **the stranger's CLI**: canonical → chain → merkle → timestamp → coverage → head | `verifier/verify_libration_export.py` (stdlib + `openssl`; refuses any openssl that is not 3.x, `:503-525`) | ② `:221`; ④ `:275-347` | 4549 s3, s4, s5 RED; d4a RED ("RED [truncation]: the chain head is seq 43, not the pinned head seq 44 …"); d4b RED. Hand run: "GREEN: 1 anchored card(s); all 44 events covered and verified against your CA bundle(s) (head pinned and reached)" (DOOR-4549:120-124) | **BUILT, NOT PROVEN** (conservative: the hedge, §3.4). PROVEN on the door's platform | A door-recorded run on CI's OpenSSL 3.0.x and Python 3.12. **The published copy is a different, older program** (§3.6) |
| 6 | **what the stranger establishes from the bundle alone** | the module reads the file the CLI judged | ③ `:223-273` | on `65ed4135`, d1, d2, e1, e2, e3, f1, f2 were all RED at ③ "while the stranger's pinned CLI run stays GREEN" (DOOR-4549:366) | PROVEN (on the door's platform; ③ reads only after ② has passed) | That the return was lawful: "this module does not re-derive it from the bundle" (docstring `:56-60`) |
| 7 | every rewrite refused: a flipped byte, a rewritten tail (pinned → truncation, unpinned → merkle), a planted imprint on the ESS path | the CLI | ④a/b/c | 4549 s3, s4, s5 RED | **BUILT, NOT PROVEN** (the hedge); PROVEN locally | The CLI's wording for a rewritten head misleads: "the chain head is seq 44, not the pinned head seq 44 — a trailing card may have been deleted after export" (DOOR-4549 A4; DOOR-4551 A12) |

### 3.2 · The failure paths

| # | failure path | what happens today (bytes) | column | what is missing |
|---|---|---|---|---|
| 1 | "what did the system know about card X at time T" | Nothing answers it. The CLI judges only checkpoints over a card's **current** root (`verify_libration_export.py:429-430`; DOOR-4549:59) | **NOT STARTED** | AC-9 RED (`:140`); G-A9-a RED (`:173`) |
| 2 | **an appeal** | "The table (0004), its literals (0002) and its permanence guard (0112) are the whole of it: no route, service or organ opens, routes or answers an appeal" (J-5 docstring `:43-46`). DOOR-4549:60 confirms by `git grep` | **NOT STARTED** | G-A13-b RED (`:185`); AC-13 RED (`:144`) |
| 3 | a person asks for their own record | "a FUTURE LAWFUL DOOR" (`console_api.py:32-33`) | **NOT STARTED** (ledger WAITS-FOUNDER, G-A13-a `:184`) | member authentication (Q-36, his) |
| 4 | **a stale approval, as the record shows it** | A notice the fence refused keeps its sealed `notice.approved` and gets no `notice.dispatched`. The refusal goes only into the beat's return (`worker.py:825-831`), so by my reading the bundle shows an approval that never flew and **not why**. An expired `notice_active` notice is ended by the sweeper (R-S7.expired GREEN `:281`); an expired `approved` one is never ended (`dispatch.py:328-331`) | **BUILT, NOT PROVEN.** The silence in the record is my reading, not a door's measurement | a sealed refusal, or a sealed ending, for a never-dispatched notice |
| 5 | **harm found after the card closed** | A named human corrects and reopens, the confession reaches the harmed person, and the beat returns the card. The return is the chain's last word, naming the correction (③) | PROVEN (4549 s2, d5, d7) | — |
| 6 | a deleted trailing card | Caught only with `--head` (`verifier/README.md:87-94`). Without it: "GREEN: … (HEAD NOT PINNED — a deleted trailing card is undetectable; pass --head SEQ:ROWHASH_HEX to close it)" (DOOR-4549:126). The head comes from the operator (hop 4) | locally PROVEN (d4a, s4); **BUILT, NOT PROVEN** under the hedge | an independent head |
| 7 | a content blob substituted behind an intact chain | "the export carries no content and neither verifier reads a commitment. Nothing the stranger holds could refuse it." (docstring `:52-54`) | **NOT STARTED** | G-A12-a RED (`:182`) |
| 8 | **the export's reach** | the whole tenant chain, with names (§3.5) | **NOT STARTED** | G-A16-c RED (`:200`) |
| 9 | nothing anchored | `export_card` refuses a tenant with no checkpoint (`proof/export.py:24-26`), so a running process with no `SPINE_LOCAL_TSA_DIR` can mint no export (`worker.py:2156-2158`) | as built | a production signer (hop 2) |
| 10 | **the stranger's own machine** | Stock macOS ships LibreSSL, which the CLI refuses: "UNUSABLE: this verifier requires OpenSSL 3.x …", exit 2 (`verify_libration_export.py:523-525`; `verifier/README.md:12-15`). OpenSSL 3.0.x (Ubuntu's): the doors could not verify (§3.4). Python 3.12: DOOR-4549 compiled the module only, "a syntax check, not a run" (`:173`) | **BUILT, NOT PROVEN** beyond macOS + OpenSSL 3.6.3 + Python 3.14.3 | door-recorded runs on the platforms a stranger is likely to hold |

### 3.3 · What a stranger can establish from an export alone (with the CA and head the operator hands over)

**Can establish, on the door's platform:**
- The tenant's chain from seq 1 to the pinned head is intact, in order, and unaltered.
- Each card's events roll up to a checkpoint signed by an authority whose CA the stranger chose to trust. The earliest signed time is printed per card (`README.md:33-43`).
- **Who acted,** by `actor_type`/`actor_ref`. J-5 ③ establishes this card's story in order, and that the card carries exactly two approvals, each by the named human (`:257-265`).
- **What moved.** J-3 ⑨ establishes from the bundle:
  - each delivery's move out of `sending`, with its channel and `wire: fake`;
  - each withheld leg, by person, channel and why;
  - the page-fetch count, with nothing about who fetched.
- **The correction and the return** (J-5 ③).

**Cannot establish:**
- **That any of it is true.** "Truth is the record's content; this proves the record's integrity" (`README.md:96-103`).
- **The words any recipient was sent.** The seals carry ids, not words:
  - `notice.drafted` carries `notice_id` and `audience_idx` (`compose.py:556-561`);
  - `notice.approved` carries `notice_id` and `approval_id` (`compose.py:870-876`);
  - `notice.dispatched` carries the notice id and channels (`send.py:664-675`).
  - I found no `artifact_hash` in any sealed payload; it lives on the approval row (`compose.py:835`).
- Whether anyone read anything (`app.py:889-903`).
- **An earlier state of a card** (§3.2 row 1).
- **Completeness,** without a head that only the operator supplies.
- **That the timestamp authority is independent of the operator.** In every run on main it is a local test authority the test generates, and no production signer exists (§3.1 hop 2). *The first sentence of `verifier/README.md` describes tokens "from independent time authorities"; the platform does not produce such a bundle today* (§5, item 2).
- That the return was lawful, meaning every harmed person reached (J-5 docstring `:56-60`).

### 3.4 · The OpenSSL hedge, verbatim

The ledger, `exchange/CAPABILITY_LEDGER.md:30-37`, verbatim:

> **One door's could-not-verify, applied uniformly.** Doors 4506 and 4510 could not verify the verifier path on CI's OpenSSL 3.0.x (`ubuntu-latest`). Door 4506 said "OpenSSL 3.0.x (CI's)". Door 4510 said "The gate on Linux / CI `ubuntu-latest` … A real Ubuntu binary was not run". A row is not GREEN when every witness it names drives that path:
> - the loop-ends test;
> - `test_third_party_verifier`;
> - `test_proof_verify`;
> - `test_tsa_charter`;
> - `test_worker_seams`.
>
> The test pins this list as `HEDGED`. CI runs these witnesses on `ubuntu-latest` on every landing, but no record of those runs is in this tree, so the hedge stands until a door records one.

**The doors' own sentences, which I checked against the bytes:**
- `evidence/doors/p2c-pathone-strict-2026-09-24/DOOR-4506.md:456`: "**OpenSSL 3.0.x (CI's).** I did not verify the default-directory behaviour or the new witnesses there. Only OpenSSL 3.6.3 (Homebrew) and LibreSSL 3.3.6 (`/usr/bin`) were available."
- `evidence/doors/p2d-ca-before-egress-2026-09-24/DOOR-4510.md:274`: "**The gate on Linux / CI `ubuntu-latest`.** I drove only a stub printing the Ubuntu 24.04 version shape (`OpenSSL 3.0.13 30 Jan 2024 (Library: …)`); it passed the gate. A real Ubuntu binary was not run."
- The journey doors carry the hedge forward:
  - DOOR-4551:288: "Doors 4506 and 4510's could-not-verify on CI's OpenSSL applies to this module unchanged."
  - DOOR-4549:353: "the hedge of doors 4506/4510 stands. A local green is not a CI green."

**The list the ledger test pins** is `HEDGED` at `packages/spine/tests/test_capability_ledger.py:274-281`: the loop-ends test plus four modules. **Neither journey module is on it** (§4, finding 8).

**What I measured, which is not a door's record.** GitHub reports all six `shard n of 6` check runs `success` on the heads of PR #243 (`912ad093`) and PR #238 (`7ce92fd9`). The shard logs print only `• gate: spine-statespec $ python3 evals/statespec_shards.py` then `✓ pass`. They name no module and no OpenSSL version. So I could not establish from them that the journey modules ran, or on which OpenSSL. The hedge stands.

### 3.5 · The privacy boundary of the export

**Who can get it:** any witnessed operator seat of the tenant, with any card id of the tenant (`console_api.py:1422-1426`). A caller with no session gets the flat 401, naming nobody (J-5 ①; R-S8.export-gate GREEN).

**What it carries:** the tenant's **full** chain, "every card's events and every payload, not this card's" (`console_api.py:1444-1451`; `proof/export.py:11-23`). In it:
- the `member_ref` in every `delivery.endpoint_suppressed`;
- the harmed roster in `correction.issued` (`console_api.py:1448-1450`);
- per DOOR-4550's measurement on its kept export (`evidence/doors/m4-j1-2026-09-25/DOOR-4550.md:157-164`), which I did not re-drive:
  - "the reporter's contact verbatim as `actor_ref`";
  - "`endpoint_matched` … so the file tells its holder which texting numbers belong to members";
  - "`tripwire.hit`, which says who reported an emergency".
- J-3's docstring (`:97-100`): "the stranger holding it reads every resident named in a last-inch or withheld seal — which is why the route answers only a witnessed seat".

**What it does not carry:**
- report text: "the content only as a salted commitment … No report text appears in any payload" (DOOR-4550:163);
- notice words (§3.3);
- anything about who fetched a page (`app.py:1077-1082`; J-3 ⑨ asserts the payload's keys exactly);
- a person in `delivery.state_changed`, which names a `delivery_id` "and never a person" (J-5 docstring `:60`).

I did not audit every literal's payload.

**So the file an operator hands a stranger to prove one card is the campus's whole sealed record, names included.** The shielded view is G-A16-c, RED (`:200`).

### 3.6 · The verifier a stranger can actually download is not the one the tests run (my measurement)

The ledger names this gap (G-J5-c RED, `:206`: "Sync the public verifier mirror with P-1 … P-2d"). I measured its size.

**The measurement:**
- `gh api repos/librationhq/libration-export-verifier` → `{"default_branch":"main","private":false,"pushed_at":"2026-08-28T20:26:24Z"}`. One commit: `fd8f5900`, "the verifier: a doubter's own check of a Libration sealed export".
- The mirror's `verify_libration_export.py` (fetched with `gh api …/contents/verify_libration_export.py?ref=main`, base64-decoded): sha256 `ec323f1f2fcc543bed41e50e51c270dad8c04f28e33bff072032ddc2cfe7b031`, 328 newlines.
- The in-tree CLI on main: sha256 `1be52029251ccf14c83622ec9c22d347ce6268d079273e52c5cd0fb42ce9ca43`, 539 newlines.
- Substrings present in-tree and **absent** from the mirror: `imprint != digest_hex`, `-no-CApath`, `OpenSSL 3`, `unverified:`, `anchored:`.
- The mirror's composed (ESS) path reads the **whole reply's** `openssl ts -reply -text` output and accepts when `digest_hex.lower() in hexdump.lower()`: presence, not equality. It runs `cms -verify` with `-CAfile` only (mirror lines 110-161).

**By my reading only — I did not run it:**
- The mirror has the defects that P-2/P-2b/P-2c/P-2d cured in-tree. The in-tree CLI's docstring (`:26-36`) and `README.md:77-84` describe those cures: the unsigned-status plant, presence versus equality, and OpenSSL's default CA directory.
- **J-5's ④c planted imprint is exactly the rewrite the mirror would, by that reading, accept on an ESS-wrinkle token.**

**Who owns it:** the hand dispatches the sync. The ledger says it is "a network act", and whether it needs his word under ruling 100 is the hand's to settle.

---

## 4 · Open findings (numbered; verbatim where a door wrote them) and owners

**From DOOR-4551** (verdict `SAFE`; every item below is an advisory):

1. "**A1. A forged approval under the seat's own name is invisible to this module (D1 stayed GREEN).**" (DOOR-4551:241)
   - Status: open. The module on main is the door's bytes.
   - Owner: the hand, to dispatch a maker cure. The door suggests the living loop's `OTHER_SEAT`.
   - Whether any other test refuses D1: not established, by the door or by me.
2. "**A2. No cookieless refusal on the corrections, confessions or escalation-resolve routes (D2 stayed GREEN).**" (`:246`)
   - Status: open. The door calls it "a choice for the next revision, not a defect".
   - Owner: the hand.
3. "**A5. The "not walked" list is honest but incomplete for two rows it cites.**" (`:257`)
   - Status: open in the module docstring. The ledger row (`:228`) does name G-1.
   - Owner: the hand.
4. "**A9. Three product findings, for the hand's docket, none against the unit.**" (`:272`). Its three parts:
   - "(a) Door 4525's A7 re-opens a task a named human resolved on the next beat." Docketed at `DOCKET-2026-09-25.md:128`; no cure is on main. Owner: the hand.
   - "(b) The ratified SMS words promise "what is known" behind the link, and the page says the content is not published there." Owner: **the founder**. What a recipient is told or promised is his under ruling 100, and the door names it "a product wording finding for the founder".
   - "(c) A reopened card whose harmed person's only confession row is `outcome_ambiguous` holds forever as `unreached`, a word that says the machine is still running." Owner: the hand (G-A10-b). The ambiguity threshold is "an unratified number" (`worker.py:193-196`) — settable by the hand and ratifiable by him under ruling 72.
   - (b) and (c) are not on main's docket, which ends at 08:37 IST, before this door ran (11:37Z–12:08Z).
5. "**A12. The published CLI's truncation sentence on a same-seq, wrong-hash head reads "the chain head is seq 47, not the pinned head seq 47".**" (`:281`). DOOR-4549's A4 is the same finding.
   - Owner: the hand (a verifier wording unit, and the mirror).
6. "**A13. `test_walk_join` leaves its container running.**" (`:284`). DOOR-4549's A8 is the same finding.
   - Owner: the hand.
7. Closed or informational:
   - A3 taken: ledger `:219` reads "the reached recipient's own link".
   - A4 taken: `:228` keeps "The fence is witnessed in isolation."
   - A6 informational.
   - A7 closed by the re-cut landing: PR #243 merged 2026-09-25T13:10:07Z.
   - A10 and A11 informational.
8. "**A8. The OpenSSL hedge.**" (`:268`)
   - Status: **open.** `HEDGED` (`test_capability_ledger.py:274-281`) lists neither `test_journey_3_recipient_guided.py` nor `test_journey_5_verifier_establishes.py`, so "nothing mechanical stops a future row going GREEN on it alone" (DOOR-4551:270).
   - Maker 4548 §4 proposed the same entry for J-5.
   - Owner: the hand, as a checker change. It is the hand's to settle whether this is founder-reserved under `exchange/STANDING_AUTHORITY.md:220` ("acceptance rules or thresholds") or an instrument landing; I did not settle it.

**From DOOR-4549** (REFUSED on B1 and on B2, then `SAFE`):

9. B1 and B2: "B1: closed on `1119e872`", "B2: closed here" (DOOR-4549:337-338).
10. Advisories, as the door settled them:
    - "**A1. An expired notice flying (d3) is not caught by J-5, and J-5 claims no expiry leg.**" Accepted, not taken. J-3's ⑦ now refuses the same hunk (DOOR-4551 D3 RED).
    - "**A7. Shard co-residence was not run.**" Stands as a hedge: "A shared-process run is still not established" (DOOR-4549:251).
    - A2, A3, A5 and A9 were taken; A6 was the landing.

**Makers' open concerns** (from their reports on main):

11. Maker 4546 §8.6: "R1's queue shape in ⑥ … If the founder rules the harmed-person class (the R5 note's open question), this assertion moves." Owner: the founder.
12. Maker 4546 §8.9: "The STOP reply says "opted out of routine texts … Emergency alerts may still be sent." It does not say email continues, which ruling 116 makes true." The words are at `app.py:244-247`. Owner: the founder (member-facing words).
13. Maker 4548 §8.2: "The stranger cannot verify an earlier state of a card." Owner: the as-of unit (AC-9).

**Found by me** (no door has judged these):

14. **The public verifier mirror is the 2026-08-28 program** (§3.6). Owner: the hand.
15. **A fence refusal is not sealed, and an expired never-dispatched notice is never ended** (§1b row 5; §3.2 row 4). By reading `worker.py:825-831` and `dispatch.py:328-331`; not driven. Owner: the hand. G-A10-a covers the dead-letter; the record's silence is an addition.
16. **The ledger's J-3 rows carry text seams from appended edits:**
    - `:219`: "There is no reply path There is no reply path."
    - `:228`: "G-1 is not on `main` The epoch fence re-derives …"
    - `:229`: "(AC-10) An ambiguous send is terminal …"
    - Owner: the hand (records).
17. **`session/HANDOFF_LOG.md:1466` carries a literal template instruction:** "door 4551 SAFE on 24b20f02 (EDIT if a cure followed)". Owner: the hand, as a dated correction line, append-only.

---

## 5 · Documents that claim more than the tests prove, and claims the platform does not support

**Claim more than the tests prove:**

1. **The J-3 ledger row** (`CAPABILITY_LEDGER.md:219`) groups "the signed words and the reached recipient's own link" under "byte-equal to what the seat was shown". The module shows words shown = signed = on the wire, and a link equal to her own token path (`:263-293`). The seat is never shown a person's link, because the link is added outside the signed bytes (`send.py:952-958`). So the row's words are wider than the assertion, on the link.
2. **`verifier/README.md:3-5`**: "You have been handed a file … and RFC-3161 timestamp tokens from independent time authorities." No running process on main anchors to an independent authority:
   - "No production signer posts to either" (I-6 `:239`);
   - G-I-6g WAITS-FOUNDER (`:211`);
   - every witness on main anchors to a local test authority. The only public-TSA tokens are two hand-recorded tokens over `sha256(fix_plan.md)` (acceptance map `:98`).
   - **CLAIMED, NOT SUPPORTED** for any bundle this platform can produce today.
3. **`verifier/EXPORT_FORMAT.md:14-16`**: "A bundle that follows this spec and whose record is intact verifies GREEN on anyone's machine". It does not, on two counts:
   - stock macOS (LibreSSL) gets `UNUSABLE`, exit 2, by design (`verify_libration_export.py:523-525`);
   - OpenSSL 3.0.x could not be verified by the doors (§3.4).
   - "Anyone's" is proven on macOS with OpenSSL 3.6.3 and Python 3.14.3 only.
4. **The ratified notice bodies** say "Open the link in this message for what is known" (`0104:63-64, 70-71, 78-79, 85-86, 92-93`), and the corrections say "for what changed" (`0104:101-102`, `:108-109`). **The page publishes neither** (`app.py:1188-1189`). **CLAIMED, NOT SUPPORTED:** the platform tells a recipient the link carries something it does not carry. This is the founder's (§4, 4(b)).
5. **`verifier/README.md:118`** points strangers to `github.com/librationhq/libration-export-verifier`. What is there is not the tested CLI (§3.6). A reader of the ledger or the journey docstrings, where "the published CLI" means the in-tree file, would believe the copy a stranger downloads is the one the doors drove. **CLAIMED, NOT SUPPORTED** until G-J5-c lands.
6. **`WIRE_GATE_CHECKLIST.md:106-107`**: "The live Cloudflare deploy already skips cleanly without them". I could not verify this and did not try; there is no deployment in the CI log's own words (§2.2 item 4). It is unverified, not refuted.

**Stale under-claims:** not overclaims, but a reader trusting them would under-describe the build. Owner: the hand.

7. `app.py:923-928`, in the page's docstring: "**NOT SEALED INTO THE PROOF CHAIN** … The day he does, the fetch joins the chain." The same file seals `delivery.page_fetched` (`app.py:1077-1082`, 0076 ratified it), and J-3 ⑨ asserts it.
8. `notify/dispatch.py:40-43` says the kill switch has "no storage" and the caps have "no storage, and E9.2's cap has **no ratified value**". Both are retired by the same file (`:230-236`) and by 0067.
9. `evidence/maps/journeys-2026-09-24.md` (dated 2026-09-24) is overtaken on several J3/J5 points:
   - "The worker's `_dispatch` passes only `adapter` (SMS) … never `email_adapter`" (`:427`). The beat passes both now (`worker.py:808-845`).
   - "`main()` passes none" for the signer (`:802`). It assembles a local one when `SPINE_LOCAL_TSA_DIR` is set (`worker.py:2156-2158`).
   - "No test runs the standalone tool over an export fetched from the route" (`:828-829`). The living loop, J-3 and J-5 now do.
   - "`reterminalize` … no production performer" (`:879-880`). U11i landed.
10. `A45_NOTICE_TEMPLATES.md:15-16`: "The words are not yours yet, so nothing can send them." This is superseded by 0104 (`FOUNDER_RATIFIED`, `A45-RAT 2026-08-20`). The sheet is historical; its opening reads as current.
11. `A43_PANEL_SENTENCES.md` and `A44_PANEL_SENTENCES_2.md` are console-panel sentences for operators (A43:1-12). They say nothing a recipient reads, so they bear on journey 3 only through the operator's words about recipients (e.g. "Recipient identities are withheld from this seat", A44:108).

---

## 6 · Could not verify (and who owns resolving it)

- **CI's platform.** I could not establish whether J-3/J-5 or the verifier path ran green on CI's OpenSSL 3.0.x and Python 3.12. The shard logs name no module and no OpenSSL version (§3.4). Owner: a door, which must record a run.
- **Whether any other test refuses DOOR-4551's D1** (a constant approver name) **or D2** (the confessions route without its guard). Owner: a door or maker the hand dispatches.
- **High-need + ambiguous.** Whether a high-need person whose only row is `outcome_ambiguous` is ever tasked. By reading `restore_reach.py:260-263`, no; I did not drive it. Owner: the hand, as part of the G-A10-b unit.
- **Whether a fence refusal leaves any trace in the sealed chain.** By reading, it does not (`worker.py:825-831`); I did not run a beat and read an export. Owner: a door.
- **The public mirror's behaviour under J-5's ④c plant.** By reading, it accepts; I did not run the mirror. Owner: the hand, before or with the G-J5-c sync.
- **The G-1 doors.** I did not read doors 4436 and 4437, which G-A2-a cites for G-1's standing (`:155`). Owner: the hand.
- **DOOR-4552, 4455, 4464 and 4522 beyond their verdict lines.** I read only their last lines and BLOCKING sections, and they read `SAFE` / "**None.**" as quoted. Owner: the hand, if their contents bear weight.
- **The J-4 rehearsal.** It is in flight on `origin/claude/shard3-isolation-4561` (`060969d2`, "essential journey 4 …") and not on main; I did not read it. It bears on J-3's interrupted-worker path (§1b row 3).
- **Other branches and history.** I did not search the full history or other branches for a real provider adapter. "Never exercised" (§2.3) is a statement about main.
- **What the in-flight deletion batches remove.** I checked that the four batch branches remove no test named as a witness in the ledger: `comm` of removed `def test_` names against the 138 witness names in the ledger's witness column found none. I did not judge what they remove otherwise.
- **The maker's cost figures and the doors' scratch evidence.** They sit in a volatile scratchpad, per the doors' own words, and I did not open them.
- **Walls.**
  - One of my commands, `git ls-files | grep -E 'A45_NOTICE_TEMPLATES|A43_PANEL|A44_PANEL|…'`, printed one path name under `sheets/` (a filename only). I opened nothing under `sheets/`. **This is a slip I am disclosing.**
  - No other command printed a line from a walled path.
  - I did not open the vault, `exchange/founder-lane/`, `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*` or any `.env`.
  - I met no real person-data. The only addresses and numbers are fixtures (`@example.edu`, `+1555015x`).

---

## 7 · Cost

- **Tokens:** the session counter read 14,987,913 left at my first tool result and 14,648,217 left at the last reading before this write. That is about **339,700 consumed**, by the harness's counter. The write and hand-back are not counted.
- **Tool uses:** about 122, counted by hand from this session. This is not a machine count.
- **Wall time:** 23:22:52 IST (the first `date`) to 23:46:32 IST on 2026-09-25 (the clock read by the command that stamped this line).
- **Delegation:** none. No agent was spawned, no test was run, and no container was started.
- **Throwaway worktree:** `~/Work/.libration-platform-worktrees/JP-2`, removed after this report (`git worktree remove`). Scratch copies of the mirror file and CI logs are under my session scratchpad (`…/scratchpad/JP-2/`).
