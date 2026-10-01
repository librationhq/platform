*Saved by the orchestrator from investigator 4790's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# INVESTIGATOR 4790 — PLAN-ERRATA-1 for FD-1, the front door (answers plan door 4803)

Clock: `date` read Thu Oct 1 07:20:08 IST 2026 at the start of this errata and Thu Oct 1 07:32:08 IST 2026 when my last command ran.

*This document goes beside `PLAN.md`, which stays unchanged. Line numbers are those of the saved file C `exchange/session-prepared-2026-09-25/investigations/fd1-front-door-PLAN-INV-4790/PLAN.md` (435 lines, sha256 `feecb9ccceb103b5…`, its 2-line save header included). Each erratum names the plan lines it replaces, the finding it answers, and the corrected text in full. Where an erratum and `PLAN.md` differ, the erratum governs.*

## Basis

**Tips**
- `origin/main` is `e1273607aef850f73a6adba3d08d67d7eda3bcd3`: the pair landed as #318. I read it in my own detached worktree `<S>/4790/wt2`, now removed.
- `git diff --stat 85434a0e e1273607` over `web/index.html`, `web/src/SafetyLine.tsx`, `web/src/ReportPage.tsx`, `packages/spine/intake/` and `test_damper.py` prints nothing: FD-1's paths are unchanged. `app.py` moved only by the pair's routes.
- C, read only:
  - at `6b00f4e6` for the door's report (sha256 `47859212a8773385…`);
  - at `41d84ca7` for `QUESTIONS-RESERVED-2026-10-01.md` (sha256 `2948a4432d825651…`, unchanged between the two).

**Effort.** I ran as Claude Opus 5.5 at the effort my definition pins. The orchestrator says that is extra-high; the founder asked for high. Nothing I can run reads the setting.

**What I ran** (worker 4790, container `spine-intake-test-pg-4790`, run one after the other and now gone)
- `<S>/4790/drive_err1.py` → `drive_err1.out`, bound 4 s, 07:25:52–07:27:45 IST.
- `<S>/4790/drive_err1_b2.py` → `drive_err1_b2.out`, bound 2 s, 07:28:14–07:29:48 IST.
- Both are my own drives:
  - each rule is substituted in process by `mock.patch` of `damper._CLAIM_SQL` with a single statement carrying that rule's order;
  - the window is patched to 2 s;
  - waits are real `sleep(2.4)`;
  - flooding uses the real `submit_report`, draining uses `worker.drain_tick`;
  - no tracked byte changed.
- I also checked a regex against my own saved EXPLAIN (`explain_d04.out`).

**What I verified, and how**

By reading the bytes at `e1273607`:
- the two now-false `app.py` texts;
- `damper.py`'s "three places that must agree" and `drain_overflow`'s first line;
- `test_member_surface_floor`'s read of `SafetyLine.tsx`;
- `_sms_consent`'s 11 test calls (4 + 1 + 6);
- `design/ACCESSIBILITY_MATRIX.md` (rows I, E, 2.4.1, 3.2.3; "All 50 criteria are NOT VERIFIED here");
- `tools/archmap.py` listing tests by name;
- the advisory key held by both product drainers (`damper.py:805` under :783-785; `worker.py:171` under :164-168);
- 0069 and 0128's `provider_ref` (outbound);
- canon's "sustained age past the seed";
- the adapters errata's "U5 already lands after the stack" (`PLAN-V2-ERRATA-1.md:73`).

By reading door 4803's artefacts under `<S>/4803/`, not re-running them:
- the built head links the stylesheet (`probe/dist-planned/index.html`);
- `?raw` loads, and the first commit empties `#root` (`probe1.out`);
- the `region` violation, and `[]` with the mark inside the header (`probe2.out`);
- W3 red and W3b green at main (`probe3.out`);
- focus goes to BODY at the swap (`probe4.out`);
- the map gains a line (`map_tree_before/after.md`);
- its twelve drive results (`drive_*.out`).

By re-measuring myself:
- A1's regex;
- A3's σ against W4's FIFO assertion and against the second drive;
- A7's 9-versus-5.

## E-1 · corrects PLAN.md:29 (Basis 9) and :73 (§0) — answers door Charge 6 (1)
Replace ":73 No table stores a carrier message id." with:
> No column stores an **inbound** carrier message id. `provider_ref` in 0069 (`spine.deliveries` history) and in 0128 (the ride-back ask) is the outbound delivery reference. `extra="forbid"` (`SmsInboundIn`, `app.py`) is W7's first red, not the reason a migration is needed. The reason is that no store holds the id.

In :29, read "no column anywhere stores a carrier id" as "no column stores an inbound carrier id".

## E-2 · corrects PLAN.md:47 (§0) and :108-109, :125 (§1.1) — answers A10
Replace :47 with:
> CSS reaches the **development** page only through the bundle (`main.tsx:4` imports `./tokens.css`). The **built** page that `mount_console` serves links the stylesheet in its head (door 4803's build: `<link rel="stylesheet" crossorigin href="/assets/index-Ddrg0xJx.css">`). So a person without scripts gets the line **styled**, in the danger band of `tokens.css`'s `.safety-line`.

Replace :108-109 with:
> - Where scripts never run, fail, are blocked, or are slow, this is the page.
> - React's **first commit empties `#root` and renders nothing** (door 4803 in jsdom: "after first commit: headers 0"). The router's own `<header>` arrives on a later commit, and the settled page has exactly one banner. So there is never a second line.
> - Not established: whether a real browser paints a frame with no line between those two commits.
> - A person who had focused a static link (for example, tabbed to "911") **loses focus to the page body at the swap** (door 4803: `activeElement` BODY after the mount). That is AC-7's named "drops focus" class, for slow scripts. It goes to the design door and to the human AT run. FD-1 does not cure it.

Replace :125 with:
> Without scripts, "Is this an emergency?" (`/emergency-help`) serves the same shell, so the same static line again. With scripts it opens `EmergencyHelp`.

## E-3 · corrects PLAN.md:106 (§1.1, the block) — answers A2 (the hand's decision)
The block, in full. The mark sits **inside** the `<header>` landmark, after the note:
```html
<header><div class="safety-line" role="note" aria-label="Emergency guidance"><strong>Emergency?</strong> Call <a href="tel:911"><strong>911</strong></a> now, or Campus Safety at <a href="tel:555-0199"><strong>555-0199 (demo)</strong></a>. This page never waits on AI for an emergency. <a href="/emergency-help">Is this an emergency?</a></div><p><small>DRAFT, not locked</small></p></header>
```
- Door 4803 measured axe at `[]` with the mark inside the header. With the mark outside every landmark, as in the plan's block, axe reports `region`.
- The design door may move the mark to a `<footer>` inside `#root`. That also measured `[]`. If it does, W1's mark assertion follows the move.

## E-4 · corrects PLAN.md:155-156 (§1.2, "Two drainers race") — answers door Charge 2
Replace the first failure case with:
> - *Two drainers race.* Every product drainer of a channel holds that channel's advisory key (`hashtext(tenant:channel)`). `submit_report` waits for it (`pg_advisory_xact_lock`) around its opportunistic drain. `drain_tick` try-locks it (`pg_try_advisory_xact_lock`) around each `drain_overflow(limit=1)`. There is no third product caller of `drain_overflow`/`_drain_locked`. So two product drainers never claim one channel at the same time.
> - `SKIP LOCKED` matters only against a caller that skips the key: a test calling `drain_overflow` directly, such as `test_two_drainers_never_double_land_door_f3`. There, if the overdue candidate is locked, the claim falls back to the law's order. The ceiling (a second overdue row is not taken on that claim) exists only there.
> - The int4 `hashtext` can make two channels share a key. They then serialise against each other, which is harmless (the damper's own ponytail note).

## E-5 · adds to PLAN.md:155-163 (§1.2) — answers A3 (the hand's decision) and A7
After the failure cases, add:
> - *A claim that never treats one lane as overdue starves that lane past the bound.*
>   - Door 4803's σ: overdue heads `k = (3, 2, 3)`, three index probes, so the tripwire lane is never overdue-claimed.
>   - It passed the plan's W4 (N claimed in window 2, inside "≤ 4") and W6 (three claim-index uses).
>   - After a normal-worded flood it claimed a genuine emergency report in **none of 12 windows** (door 4803, 37.5 s; my re-drive, `drive_err1.out`: `"rule": "s323", "scenario": "cost", "first_claimed_window": null`).
>   - W4's FIFO assertion (E-13) and W4b (E-13) refuse it.
> - *The `not_before` arm* is a Filter in each lane head. It stays correct only while `CLAIM_AGE_BOUND_SECONDS` exceeds the burst window (`BURST["window_seconds"]`, 60 s): a row deferred by a burst must not be overdue before it is claimable. A later bound of 60 s or less must re-read this (door 4803).

Replace :163 ("The cost, stated (reasoned, not measured)") with:
> - **The cost, measured (scaled) and derived (real constants).**
>   - Construction: a normal-worded flood at twice the cap, then one genuine emergency report arriving after the flood has lasted past the bound.
>   - Measured: under this rule it is claimed in **window 9**; today, in **window 5** (door 4803, `member_sms`; my re-drive, `member_web`: `main` 5, `b` 9, at bound 4 s and at bound 2 s).
>   - At real constants (bound 600 s, window 60 s, cap 20 per channel): whenever overdue rows exist at every claim, the emergency report waits **at least 10 minutes**, then behind every overdue row older than it. That wait grows with the backlog for as long as arrivals exceed the cap. Example (arithmetic, not driven): after a 30-minute flood at twice the cap, about 30 minutes, against about one minute today.
>   - The LEP lane (canon's W5-P2 protection, `ARCHITECTURE.md` §5.0(4)) shares the cost.
>   - A re-admitted report re-enters as a new queue row, so it restarts its wait.
>   - Its person was told at submit to call 911 now (the deflection or the SMS redirect). What is delayed is the desk's card.
>   - The founder's choice is B-2 (E-19).

## E-6 · corrects PLAN.md:189-197 (§1.4, FD-2) — answers A13 (the hand's decision) and A12
Replace :193-194 and :197 with:
> - **No row returned → a replay.** Read the stored disposition. Answer with **the same disposition, with the reply recomputed under today's elevation**: the keyword and the redirect are recomputed from the same body, and `_safety_line_elevated()` is read now. The reply can differ from the first only if the breaker changed between the two. Nothing is written.
> - **Otherwise** run today's branches on this connection.
>   - **`_sms_consent` keeps its signature** `(tenant_id, endpoint, *, opted_out)`. Its body moves into an inner `_sms_consent_on(conn, tenant_id, endpoint, *, opted_out)`; `_sms_consent` opens its connection and calls it. `sms_inbound` calls `_sms_consent_on(conn, …)` inside its transaction.
>   - The 11 direct test calls (`test_channel_suppressions` 4, `test_revoked_during_hold` 1, `test_stop_during_hold` 6) are untouched.
>   - `submit_report` becomes a savepoint, as psycopg nests it (door 4803). Then `UPDATE … SET disposition`.
> - **Clock.** `INBOUND_RECEIPT_SECONDS = 86400`, PROVISIONAL (E-20). `damper.sweep_expired_receipts(conn, *, tenant_id)` is called by `drain_tick` beside `sweep_expired_keys`, and its count is returned as `receipts_expired`.
>   - **Retention is the clock plus the sweep's lag.** An expired receipt that is not yet swept still answers "replay". With no beat running, nothing is swept: 0011's "the clock is exactly as real as the worker".
> - **The real route.** U5's signed Twilio route builds `SmsInboundIn(from_number=From, body=Body)` (adapters `PLAN-V2.md` §1.3 step 5). Until it also passes `message_sid=params.get("MessageSid")`, FD-2's dedupe is inert on the real route.
>   - U5 lands after the stack (`PLAN-V2-ERRATA-1.md:73`) and FD-2 is in the stack, so FD-2 lands first.
>   - The one line is owed by the adapters plan (its errata 2) and built by U5's builder.
>   - If U5 ever lands first, FD-2 carries that line. B-1 names this (E-19).

## E-7 · corrects PLAN.md:169-179 (§1.3) and :210 (§1.5) — answers A16
Add to §1.3:
> FD-3's plan must follow a dead letter's re-admission. `readmit_quarantined` re-enters through `submit_report`:
> - if that lands, the sealed `quarantine.readmitted` carries the report id;
> - if it overflows, the re-entry is a **new** queue row with a new `overflow_id`, and nothing links it back (`readmit_quarantined`'s docstring: "That branch keeps the row's account (0101) and nothing more").
>
> Without that link, a receipt over the original row reads "dead letter" forever.

Replace :210's "No 'sustain' parameter is needed: …" with:
> Canon says: "sustained age past the seed is a paged incident, per B-18's own rationale" (`ARCHITECTURE.md` §5.0(4)). My reading: "sustained" is the oldest active row's own continuous wait. That age exceeds 600 s only if one row has waited 600 s without a break, so no separate sustain window is needed. Flapping (the oldest row drains and the next is also past the seed) belongs to OV-4's episode rule. OV-4's plan quotes canon and states this reading for its door.

## E-8 · replaces PLAN.md:224-234 (§3, what a person sees) — answers A10, A7
> - **Reporter whose scripts are off, blocked or failed:**
>   - the built page, **styled** (E-2): the banner landmark with the note "Emergency guidance";
>   - the sentence "Emergency? Call 911 now, or Campus Safety at 555-0199 (demo). This page never waits on AI for an emergency." and three links: "911", "555-0199 (demo)", "Is this an emergency?";
>   - "DRAFT, not locked" inside the banner;
>   - no heading and no form;
>   - "Is this an emergency?" serves the same line again;
>   - a screen reader gets the title, the banner, the labelled note and three named links.
> - **Reporter whose scripts are slow:**
>   - the static line until React's first commit, which empties the root; the router's banner on a later commit;
>   - focus on a static link is lost to the page body (E-2);
>   - what a screen reader announces at the swap is a human run.
> - **Reporter with scripts:**
>   - the same line, with tappable numbers;
>   - if the breaker opened between page load and sending, "If someone may be in danger" returns above the form after the send;
>   - nothing announces it, and focus goes to the status region as today (A18's third question).
> - **A normal report queued in a tripwire flood:** claimed in window 3, scaled (today: never).
> - **An emergency report queued in a normal-worded flood that has lasted past the bound:**
>   - told at submit to call 911 now, as today;
>   - under the build default the card reaches the desk later: window 9 against 5, scaled; at real constants at least 10 minutes, growing with the backlog (E-5);
>   - under B-2's first option, its second unit restores about today's timing.
> - **An LEP report in the same flood:** the same cost.
> - **Texter:** nothing changes until FD-2, and on the real carrier route until U5 passes the id.
> - **Operator:** under a long flood, cards arrive oldest-first once past the bound; the backlog panel is unchanged.
> - **Verifier:** FD-1 and FD-2 change nothing sealed.
> - **Words:** FD-1 needs no new sentence. The optional no-script sentence and FD-3's drafts go to him as words (SR-5).

## E-9 · replaces PLAN.md:237-259 (§4, FD-1 paths and instruments) — answers A5, A12, A14, A17 (the hand's decisions)
*Cite by name. At `e1273607`, `app.py`'s anchors moved by 1–3 lines and `mount_console` by 66, so every `app.py` cite below is by symbol.*

**FD-1 — a maker may change exactly these:**
- `web/index.html` — the static block (E-3). Builder.
- `web/src/SafetyLine.tsx` — the two `tel:` anchors around the existing `<strong>`. Builder.
- `web/src/ReportPage.tsx` — `Result` gains `safety_line_elevated?: boolean`, and `submit` raises the elevation on an explicit `true` only. Builder.
- `web/src/FrontDoor.test.tsx` — new: W1, W3, W3b. Witness maker.
- `packages/spine/api/app.py` — **two dated corrections only, no code**, strike-and-amend. Builder.
  - `_safety_line_elevated`'s docstring sentence "It does not consume the report response's `safety_line_elevated` field."
  - `ReportOut`'s comment on `safety_line_elevated`: "The web surface does not read it: `web/src/ReportPage.tsx`'s `Result` type omits the field (G-A14-f owes the elevation, through the posture route)."
  - Each gains a dated line saying the submit response now raises the elevation (FD-1).
- `packages/spine/intake/damper.py` — builder:
  - `CLAIM_AGE_BOUND_SECONDS`, marked PROVISIONAL;
  - `_CLAIM_OVERDUE_SQL`;
  - `_drain_locked`'s two-step claim;
  - dated notes, strike-and-amend:
    - (a) the header's W5-P2 law and growth-condition paragraphs (the bound now limits the law's order);
    - (b) the paragraph above `BURST`, "It appears in three places that must agree: here, inline in `_CLAIM_SQL` below, and in 0008's index expression", now **four**: `_CLAIM_OVERDUE_SQL`'s lane heads carry a fourth copy, pinned by W6's index count, not by `test_claim_order_matches_the_law`, which reads `_CLAIM_SQL` only. Also: the index named is 0010's `intake_overflow_claim_by_channel`, since 0010 dropped 0008's;
    - (c) `drain_overflow`'s first docstring line, "Drain ONE CHANNEL in the law's own order — atomically, row by row.", becomes "Drain ONE CHANNEL in the law's own order, bounded by age (FD-1) — atomically, row by row." This is the map's line for it.
- `packages/spine/tests/test_front_door.py` — new: W4, W4b, W6. Witness maker.
- `packages/spine/tests/test_damper.py` — the incumbent edit (E-15). Builder; an **instrument change**.
- `ARCHITECTURE_MAP.md` — **regenerated, never edited**, by `python3 tools/archmap.py > ARCHITECTURE_MAP.md`:
  - at the witness maker's tip: the new module moves the tests list and its count (door 4803: "162 files → 163 … 153 → 154" and "- `test_front_door.py`");
  - at the builder's tip: `drain_overflow`'s line.
- **Not on the list:** no migration, no bound file, no sealed path, no canon.

**Instruments FD-1 meets, and the lawful move for each:**

| Instrument | Move |
|---|---|
| `test_claim_order_matches_the_law`, `test_drain_claim_is_indexed_at_flood_scale` | unchanged; `_CLAIM_SQL` is byte-identical. Door 4803 ran them under the rule: OK |
| `test_archmap` | **moves**; regenerate at both tips (above). It stays on §8's list |
| `test_member_surface_floor` | reads `SafetyLine.tsx` with comments stripped and requires "911" and "555-0199" in what it renders. Green under the change (door 4803: "Ran 4 tests … OK"). On §8's list |
| `test_tenancy_guard` | scans product SQL over `spine`/`intake_meta` for a tenant predicate. Every `FROM` in `_CLAIM_OVERDUE_SQL` carries `tenant_id = %(tenant)s`, which its regex admits (`tenant_id\s*=\s*%(?:s\|\([^)]*\)s)`). Green by construction. On §8's list. *(Named by me; the door named it for FD-2.)* |
| `test_suite_integrity` / partition | a new module (E-16) |
| pii-lint (`test_fictional_register`, `test_pii`) | green. Door 4803: `PHONE` 0 hits, `non_fictional_pii` `[]`. `DIALLING_URI` matches the `tel:` links but is read only by `addresses_a_person` |
| `a11y.test.tsx` | unchanged, must stay green (door 4803: 29 passed under its simulation) |
| `test_console_design` | scans `web/src/console` only |
| `test_damper`, `test_drain_worker`, `test_console_quarantine`, `test_sms_help` | green under the rule with the incumbent edit (door 4803: "Ran 100 tests in 110.535s OK") |
| journeys, living loop | unchanged |
| `test_migrations`, `test_access_matrix`, `test_tenant_coherence`, `test_rls_probe`, `db/apply_harness.py` | not met |
| `design/ACCESSIBILITY_MATRIX.md` | FD-1 touches rows **I** (`/`, ReportPage, shared SafetyLine), **E** (`/emergency-help`, the shared safety banner), **2.4.1 Bypass Blocks** and **3.2.3 Consistent Navigation** (both name the repeated safety banner). Name them in the landing; **nothing is promoted** ("All 50 criteria are NOT VERIFIED here") |
| design door (ruling 147) | owed, with E-18's questions |

## E-10 · corrects PLAN.md:261-272 (§4, FD-2) — answers A12, A13
- Read `api/app.py (DTO, sms_inbound, _sms_consent's signature)` as: `api/app.py` — `SmsInboundIn.message_sid`, `sms_inbound`, and the new inner `_sms_consent_on`. `_sms_consent`'s signature is unchanged.
- Add to FD-2's instruments: **`test_tenancy_guard`**. Every receipt statement (INSERT, SELECT, UPDATE, the sweep's DELETE) carries `tenant_id = %s`, and the guard reads `intake_meta`.
- Add: the 11 `_sms_consent` test calls must stay green unchanged.

## E-11 · replaces PLAN.md:282-295 (§5, W1) — answers A2, A11 (the hand's decisions)
**W1 — the page as served, without scripts, and after the mount (e2e, vitest, `web/src/FrontDoor.test.tsx`)**
- *Failure mode:* a person without working scripts sees no line and no tappable number; or the static and scripted lines drift in words, links, role or label; or the line appears twice once scripts run.
- *Construction:*
  1. `/// <reference types="vite/client" />` and `import html from '../index.html?raw'`. Door 4803 measured that it loads under vitest ("P1 raw length 326") and typechecks under `tsc -b`.
  2. Parse it with `DOMParser`. Set `document.body.innerHTML` to the parsed body's `innerHTML`; the module script is inert there.
  3. Run axe over **`document.body`**. Over the whole jsdom document it adds `document-title` and `html-has-lang` artefacts.
  4. For the comparison, mount the production router at `/` (the `at()` pattern of `a11y.test.tsx`) and read `screen.getByRole('banner')`'s `.safety-line`.
  5. For the swap, reset the body to the static markup. Then `createRoot(document.getElementById('root')!).render(<RouterProvider router={router}/>)` with memory history at `/emergency-help`, and wait for `main`.
- *Assertions, in this order:*
  1. `#root header .safety-line` exists. **First red at main**: `#root` is empty (door 4803 P2).
  2. `a[href="tel:911"]` and `a[href="tel:555-0199"]` are inside it.
  3. Static against scripted `.safety-line`:
     - whitespace-normalised text equal;
     - href lists equal (`["tel:911","tel:555-0199","/emergency-help"]`);
     - `role` equal (`note`);
     - `aria-label` equal (`Emergency guidance`).
  4. "DRAFT, not locked" is inside the static `header`.
  5. axe over `document.body` gives zero violations.
  6. After the swap: exactly one `header`, and the number of "DRAFT, not locked" marks equals what the scripted shell renders by itself (0 today). If the design door rules that the scripted `SafetyLine` owes the mark, this becomes "exactly one".
- *σ:*
  - delete the static block → 1 red;
  - drop an href → 2 and 3 red;
  - change one word → 3 red;
  - change the static `role` or `aria-label` → 3 red;
  - move the mark outside the header → 4 and 5 red;
  - move the block outside `#root` → 6 red (two headers, door 4803 P5).

## E-12 · replaces PLAN.md:302-305 (§5, W3b) — answers A4 (the hand's decision)
**W3b — a false at submit never lowers**
- *Construction:* posture `true`, response `safety_line_elevated: false`.
- *Assertion:* the region stays.
- **Green at main by construction** (door 4803 P7: "region present after submit = true"). It guards a regression the build could introduce. **Its signal is its σ at the builder's tip:** `setElevateSafetyLine(Boolean(out.safety_line_elevated))`.
- That σ also reddens the incumbent `a11y.test.tsx` "allows a report to finish while posture remains pending", because a response without the field reads as false (door 4803).

## E-13 · replaces PLAN.md:307-316 (§5, W4) and adds W4b — answers A3 (the hand's decision)
**W4 — the Book V drive through the door and the beat (e2e, DB, `test_front_door.py::FrontDoorFlood::test_a_TRIPWIRE_FLOOD_cannot_STARVE_a_normal_report_through_the_BEAT`)**
- *Construction:*
  - Patches: `mock.patch.dict(damper.ADMISSION, {"window_seconds": 2})` and `mock.patch.object(damper, "CLAIM_AGE_BOUND_SECONDS", 2, create=True)`. **The bound equals the window**, so N is overdue from window 1.
  - On `member_web`, through `submit_report`: 20 fill reports; 40 tripwire-worded reports; then N ("The east door of Loop Hall will not latch.").
  - Keep N's `overflow_id` from `submit_report`'s answer, and read its `enqueued_at` at once as `n_at`.
  - Then up to 12 windows of `time.sleep(2.4)`, `worker.drain_tick`, and 40 more tripwire-worded reports.
  - Stop when N lands (by `spine.reports.content_text`).
- *Assertions:*
  1. `assertIsNotNone(first_claimed, "0 of 12 windows …")`. **First red at main** (0 of 12, measured by me twice and by door 4803).
  2. **FIFO** when N lands: `SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s AND source_channel = 'member_web' AND drained_at IS NULL AND enqueued_at < n_at` = 0.
     - `drained_at IS NULL` is true of every present row on `main` and excludes finished rows after OV-1.
  3. `assertLessEqual(first_claimed, 4)`. Derivation: the 40 rows older than N drain at 20 per window, so N lands in window 3; one window of margin.
- *Measured (`drive_err1_b2.out`, bound 2 s):*

  | Rule | First claimed | Older rows left |
  |---|---|---|
  | the plan's rule | window 3 | 0 |
  | door 4803's σ (3, 2, 3) | window 1 | **21** — assertion 2 red |
  | main | never | — |

  - At bound 4 s the same σ left **1** older row (`drive_err1.out`). That is why the bound equals the window here (E-23 D12).
- *σ, each red:*
  - call only `_CLAIM_SQL` → assertion 1;
  - rank among overdue rows (the 09-02 SQL) → assertion 1;
  - heads (3, 2, 3) → assertion 2.
- *Finite:* at most 12 windows, 28.8 s of sleep. About 32 s at red; about 8 s green.

**W4b — an emergency report after a long normal flood is still claimed (e2e, DB, same class, `test_an_EMERGENCY_report_is_claimed_after_a_long_NORMAL_flood`)**
- *Failure mode:* the age bound starves the emergency lane, as E-5's σ does.
- *Construction:* the same patches and channel.
  - 20 fill reports.
  - 40 normal-worded reports per window ("The fictional sink in room {w}-{i} drips a little."), before window 1 and after each window.
  - After window 4's `drain_tick`, one emergency report G ("There is smoke and a fire in the fictional east stairwell.").
  - Up to 12 windows; stop when G lands.
- *Assertion:* `assertIsNotNone(first_claimed_G)` within the 12 windows. **This holds whichever rule B-2 settles on.**
- *Measured:*

  | Rule | G claimed |
  |---|---|
  | main | window 5 |
  | the plan's rule | window 9 (bound 4 s and bound 2 s) |
  | σ (3, 2, 3) | never (bound 4 s; mine and door 4803's) |
  | door 4803's per-process toggle | window 5 |

  - Derivation for the plan's rule: 80 rows are older than G at its arrival and drain at 20 per window, so G lands in window 9. That leaves three windows of margin.
- **Green at main by construction** (window 5). Its signal is its σ at the builder's tip: heads (3, 2, 3) → never.
- *Finite:* at most 12 windows. About 24 s green under the rule, about 13 s at main.

## E-14 · replaces PLAN.md:318-327 (§5, W6) — answers A1 (the hand's decision)
**W6 — the bounded claim does not scale with another channel's flood (isolated, same class)**
- *Construction:*
  - 2,000 SMS rows with `enqueued_at = now() - interval '2 hours'`, one overdue web row, `ANALYZE`.
  - EXPLAIN `damper._CLAIM_OVERDUE_SQL` on the **web** (quiet) channel through the incumbent `_plan` form: `"EXPLAIN " + sql`, with costs **on**.
  - Do not use `COSTS OFF` without ANALYZE: a Sort node line then carries no parenthesis, and the regex below would be blind.
- *Assertions:*
  1. `getattr(damper, "_CLAIM_OVERDUE_SQL", None)` is not None. **First red at main.**
  2. No `Seq Scan on intake_overflow`.
  3. **No Sort node:** `assertNotRegex(plan, r"(?m)^\s*(->\s+)?Sort\s+\(")`. A node line carries its cost parenthesis; Merge Append's `Sort Key:` line does not match.
     - Checked on my own lane-heads plan: the plan's regex 1 hit (the `Sort Key:` line), this regex 0.
     - Also `assertNotRegex(plan, r"(?m)^\s*(->\s+)?Incremental\s+Sort\s+\(")`. *(My addition; the hand's regex does not see that node.)*
  4. `using intake_overflow_claim_by_channel` exactly 3 times.
  5. `intake_overflow_age` absent.
- *Do not assert on the flooded channel itself.* After ANALYZE, the planner served one head there from `intake_overflow_age` (door 4803, 71 buffers, 0.148 ms), and that is not a defect.
- *σ:*
  - the age-index form → 4 and 5 red;
  - a lane-head literal drifted from 0010's expression → the index is not used → 4 red.
  - This is how W6 pins the fourth copy of the law's array.

## E-15 · replaces PLAN.md:244 (§4) and :329-332 (§5, incumbent guards) — answers A9 (the hand's decision)
The incumbent edit, in `test_damper.py::DamperTest::test_same_priority_drains_oldest_first`:
- Replace `"UPDATE spine.intake_overflow SET enqueued_at = enqueued_at - interval '1 hour' WHERE payload->>'content_text' LIKE %s", ("%EARLIER%",)` with `"UPDATE spine.intake_overflow SET enqueued_at = enqueued_at - make_interval(secs => %s) WHERE payload->>'content_text' LIKE %s", (damper.CLAIM_AGE_BOUND_SECONDS // 2, "%EARLIER%")`.
- Precede it with `self.assertGreaterEqual(damper.CLAIM_AGE_BOUND_SECONDS, 2, "the bound leaves no room for an older row that is not yet overdue; this witness of _CLAIM_SQL's oldest-first half would go blind")`.
- Add a dated comment: the older row must stay younger than the bound, or the overdue claim takes it and `_CLAIM_SQL`'s σ goes unwitnessed.
- An **instrument change** (ruling 64): register entry, ordinary door, bypass door.

Incumbent guards, now measured by door 4803 (no longer "reasoned"):
- bound 0 → `test_overflow_orders_tripwire_and_lep_first` FAILs ("Lists differ: ['normal', 'lep_low_confidence', 'tripwire_lexicon'] != …");
- with `'1 minute'` the σ (`enqueued_at` dropped from `_CLAIM_SQL`) FAILs, and with `'1 hour'` it passes;
- the derived form (bound ÷ 2 = 300 s at 600) was not run by anyone. It is the same relation.

## E-16 · replaces PLAN.md:334-339 (§5, modules and seconds) — answers A13
- `test_front_door` → shard **4** at `85434a0e` and at `e1273607` (door 4803): sizes [26,26,26,26,25,25], `check_complete` `[]`, 96 of 153 move.
  - It costs about 20 s of class setup plus W4 (about 8 s), W4b (about 24 s) and W6 (about 2 s): **about 54 s green**.
  - At main: W4 about 32 s, W4b about 13 s.
- `test_sms_replay` → shard **6** alone, and **shard 1 once `test_front_door` exists** (door 4803). Its maker re-runs `partition` at its own base.

## E-17 · corrects PLAN.md:341-342 (§5, W7) — answers A13
Read "both 200, equal JSON" as: both 200; equal `disposition` and `emergency_redirect`; equal `reply` because nothing changes the breaker between the two posts. The reply is recomputed under today's elevation (E-6).

## E-18 · adds to PLAN.md:352 (§6 D2) — answers A18: three questions for the design door
1. `a { color: var(--lb-accent) }` puts an accent underline under the `.safety-line strong` danger text. It shows on member pages and on the console's inherited strip (`design/console/DESIGN.md` §6; §11-A16, A17, A19).
2. Does the changed scripted `SafetyLine` owe the mark "DRAFT, not locked"? If yes, W1's assertion 6 becomes "exactly one".
3. The elevation at submit is not announced (focus goes to the status region).

Also: where the static mark sits (E-3), and the focus loss at the swap (E-2), which goes with the human AT run.

## E-19 · replaces PLAN.md:364-382 (§7 F1 and F2) — the text for Batch B's B-1 and B-2 — answers A6, A7, A8, A13 (the hand's decisions), SR-13
**B-1 — ruling 186's letter against the bytes.**
- His words: "The four arcs as one lane-M unit with red-first witnesses, doored, landed before the pair."
- **The pair has since landed** (#318 merged, `main` `e1273607`). So "landed before the pair" is out of reach under every option; nothing in the front door depended on it.
- Against the rest of the letter:
  - inbound-SMS idempotency (D-09) needs a table, so a migration, and migrations go in the stack's queue;
  - the queued reporter's reference (D-06) is true only after OV-1's link from a queue row to its report and MB-1's receipt door. Before them, a reference is the false clause MB-1 strikes ("you can ask about this report with that reference" — no route accepts one).
- **Under every option the front door is BUILT now and LANDS only after B-1 and B-2 are answered.**
- **(A) Split by what each part needs** (recommended first):
  - the no-script line and the age bound (FD-1) land in lane M once answered;
  - inbound-SMS idempotency (FD-2) takes the stack's queue, ahead of U5. U5 is the signed carrier route, the first place a carrier's retry exists, and it lands after the stack. U5's builder adds the one line that passes the carrier's message id, and the adapters plan owes it as its errata 2; if U5 ever lands first, FD-2 carries that line;
  - the queued reporter's receipt (FD-3) comes after MB-1 and OV-1;
  - four ledger rows now.
  - *Cost:* idempotency arrives with the queue — a texter gains nothing from it before U5 anyway, since only the unauthenticated sandbox route exists. A queued web reporter keeps today's honest "no reference number" banner until MB-1 and OV-1.
- **(B) The ambitious road — his letter for D-09:** the front door carries D-09's migration onto `main`, numbered at landing; the stack's queued migrations renumber at their integration (OV-1, built and doored as 0129, first).
  - *Cost:* OV-1's and every later queued unit's anchors are re-derived and re-checked; the lane rule is broken once; D-06 still waits.
- **(C) Everything waits and lands as one unit on the stack.**
  - *Cost:* the no-script line and the starvation cure wait behind the whole queue; a normal report in a tripwire flood stays unclaimable (0 of 12) until then.
- **Recommendation:** (A) first, (B) second.

**B-2 — the age bound's exact rule** (ruling 3 of 09-02: "age bounding priority in the claim query", which names no predicate).
- **(1) The ambitious road: first-come past the bound now, and a guaranteed share after it as its own unit** (recommended first).
  - *Now:* a queued report that has waited past the bound (10 minutes, provisional) is claimed before any report that has waited less, oldest first; younger reports keep today's order.
  - *Then:* a stored per-channel turn sends every other claim to the longest-waiting overdue report, and the rest follow today's order. Once a report is overdue, neither an emergency report nor an ordinary one waits on the other for more than one claim in two.
  - *Measured with door 4803's in-memory stand-in, not with the stored form:* the starved ordinary report claimed in window 3; the emergency report in window 5, today's timing.
  - *The state it needs:* one row per campus channel in `intake_meta` (a turn: overdue-next or law-next), read and flipped inside the claim's own transaction, under the channel key every product drainer already holds. A lost write only repeats a turn.
  - *Cost:*
    - until the second unit lands, (2)'s cost below;
    - the second unit is a migration in the stack's queue (anchors: one surface, one RLS table) and one write per claim on the arrival path;
    - it departs from the damper's written "NO NEW STATE" rule (a turn, not a count of the record);
    - under a tripwire flood an ordinary report gets half the drain, not all of it.
- **(2) First-come past the bound only.**
  - *Cost, measured (scaled):* an emergency report arriving after a normal-worded flood has lasted past the bound was claimed in window 9, against window 5 today.
  - *At real constants:* it waits at least 10 minutes whenever overdue reports exist at every claim, then behind every older overdue report. That is about 30 minutes after a 30-minute flood at twice the cap, against about a minute today (arithmetic, not driven).
  - LEP reports share the cost. A re-admitted report restarts its wait. Its person was already told "call 911 now".
  - *What it buys:* the ordinary report a tripwire flood starved forever (0 of 12) is claimed (window 3).
- **(3) A guaranteed share only, no interim.** D-04 waits for the share's migration in the stack's queue, and the front door lands the no-script line alone meanwhile.
  - *Cost:* the measured starvation (0 of 12) stands until then.
- **Named only, each refuted:**
  - the 2026-09-02 SQL (0 of 12, measured three times);
  - alternating by `_drain_locked`'s loop index (door 4803: either today's order or (2), depending on parity, because the beat drains one row per call);
  - an in-memory per-process toggle (protects both lanes in one process, but is not durable, separate per process, and reset by every restart; not designed).
- **Recommendation:** (1) first, (2) second. **Build default:** (2)'s rule, which is what the front door is built on. Nothing lands before he answers.

## E-20 · replaces PLAN.md:386-389 (§7 F3) — answers A15
| # | value | where it lives (at the commit named) | set by · date | reason / derivation | what would change it | brought? | ratified? |
|---|---|---|---|---|---|---|---|
| PS-NN | `CLAIM_AGE_BOUND_SECONDS = 600`, marked PROVISIONAL in place | `packages/spine/intake/damper.py` at FD-1's builder tip; read by `_drain_locked`'s overdue claim (`_CLAIM_OVERDUE_SQL`'s `%(bound)s`) | the hand (plan 4790) · 2026-10-01 | Registry row 14's ratified 10-minute queue-age seed (`GROUNDWORK.md` row 14), so the order turns first-come at the age the desk is to be paged. It must exceed `BURST["window_seconds"]` (60 s) for the `not_before` arm (E-5) | B-2's answer; a measured drain on the pinned box | Batch B-3, asked when he is back | no |
| PS-NN+1 | `INBOUND_RECEIPT_SECONDS = 86400`, marked PROVISIONAL in place | `packages/spine/intake/damper.py` at FD-2's builder tip; read by `sms_inbound`'s receipt insert, enforced by `sweep_expired_receipts` in `drain_tick` | the hand (plan 4790) · 2026-10-01 | a wide margin over Twilio's documented webhook retry defaults (R-0 record, `R0-RECORD.md:93`, quoted there; not re-read by me). Real retention is the clock plus the sweep's lag (E-6) | the replay risk he weighs; a real carrier's measured retries | Batch B-3 | no |

## E-21 · replaces PLAN.md:404-416 (§8, the cut) — answers A4, A5, A8, A12 (the hand's decisions)
1. **FD-1 witness maker** (not the builder), on `origin/main` at dispatch (`e1273607` or later).
   - Writes W1, W3, W3b, W4, W4b and W6, and regenerates `ARCHITECTURE_MAP.md` for the new module.
   - Done:
     - `npm --prefix web test`: **W1 and W3 fail** at their named first assertions; **W3b passes**, green by construction;
     - `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_front_door`: **W4 FAILs** "0 of 12", **W6 FAILs** at the None check, **W4b passes** (window 5, green by construction);
     - `python3 -m unittest packages.spine.tests.test_archmap` → OK.
2. **FD-1 builder.** The §4 FD-1 files (E-9).
   - Done: `npm --prefix web test` all passing; `npm --prefix web run build` then `grep -c 'href="tel:911"' web/dist/index.html` → 1.
   - Done: `python3 -m unittest packages.spine.tests.test_front_door packages.spine.tests.test_damper packages.spine.tests.test_drain_worker packages.spine.tests.test_sms_help packages.spine.tests.test_console packages.spine.tests.test_console_quarantine packages.spine.tests.test_triage packages.spine.tests.test_fictional_register packages.spine.tests.test_pii packages.spine.tests.test_archmap packages.spine.tests.test_member_surface_floor packages.spine.tests.test_tenancy_guard packages.spine.tests.test_journey_1_member_reports` → `OK`. `ARCHITECTURE_MAP.md` regenerated.
   - Done: each σ of W1, W3, W3b, W4, W4b and W6 is red, reported. W3b's σ also reddens the incumbent pending-posture test.
3. **Doors:** an ordinary door; a bypass door (the incumbent edit, E-15); a design door (ruling 147, with E-18's questions).
4. **FD-1 is BUILT now and NOT LANDED before B-1 and B-2 are answered.**
   - Landing a two-arc unit before B-1 forecloses his (C), and landing the rule before B-2 rules his fork. Ruling 20: the hand never "rules a fork, or acts where a finding collides with a ruling".
   - Once he answers, the landing goes in lane M: the register entry, E-20's PS entries, the ledger rows, and the accessibility-matrix rows named, none promoted.
5. **After it:**
   - FD-2 on the stack in queue order, ahead of U5: witness maker, then builder, then ordinary and bypass doors;
   - FD-3 and OV-4 each get their own plan after OV-1 and MB-1;
   - if B-2 is answered (1), the share unit gets its own plan in lane S.
   - FD-1 and FD-2 can be built beside each other. They share only `damper.py`'s disjoint hunks, and whoever lands first owns those.

## E-22 · replaces PLAN.md:418-428 (§9) — answers A14, and the door's measurements
**Now established, by the source named:**
- `?raw` loads, and React's first commit empties the root (door 4803);
- both incumbent σ claims (door 4803);
- the lane-heads statement on OV-1's 0129: the partial claim index three times in 8 of 8 cases, with active rows only (door 4803);
- the emergency report's cost under the rule, scaled (door 4803 and me).

**Corrected:** `design/ACCESSIBILITY_MATRIX.md` **exists** on `main` (109 lines, "All 50 criteria are NOT VERIFIED here"). The rows FD-1 touches are named in E-9; the plan's "no matrix document exists" was false.

**Still not established:**
- whether a real browser paints a frame with no line between React's first commit and the router's render;
- what a screen reader announces at the swap (a human AT run);
- the lane-heads statement with finished rows present under OV-1;
- the stored form of B-2 (1)'s share (not built, not driven);
- σ (3, 2, 3) on W4b at bound 2 s (I measured W4b's σ at 4 s only);
- the derived incumbent interval (bound ÷ 2), not run;
- Twilio's retry behaviour (R-0's quotes; no network);
- OV-4's episode rule and FD-3's capability format (each its own plan);
- the ledger ids (the ledger unit's).

## E-23 · adds to PLAN.md:348-361 (§6) — new decisions, each with my first and second recommendation
- **D3** confirmed by door 4803: on `main`'s schema, 14 buffers and no Sort node; on OV-1's, 47–53 buffers and the partial claim index three times.
- **D5** as E-15. First: the derived interval with the asserted relation. Second: the literal `'1 minute'` with the relation asserted.
- **D12 (new).** First: W4's patched bound equals the window (2 s), so a lane-skipping σ is caught by 21 rows (measured). Second: bound 4 s, which caught it by 1 row (measured) — fragile to timing.
- **D13 (new).** The design door takes E-18's three questions plus the mark's place (E-3) and the swap's focus loss (E-2).

## Disagreements with the door
None on any finding. I re-measured three of them myself (A1, A3, A7) and the door's figures held. Four additions the door did not make, each with its evidence:
1. **W6's regex must be read on plain `EXPLAIN`.** It is cost-on, as the incumbent `_plan` uses. With `COSTS OFF` and no ANALYZE, a Sort node line carries no parenthesis, and `Sort\s+\(` would pass a real Sort. W6 also forbids `Incremental Sort`, which the hand's regex does not see (E-14).
2. **W4's FIFO assertion caught the door's σ by only 1 row at bound 4 s** (`drive_err1.out`: "rows_enqueued_before_target_still_queued": 1), and by 21 at bound 2 s (`drive_err1_b2.out`). So W4 patches the bound to the window (E-13, D12). W4b, which catches the σ in every timing I ran, is the robust guard.
3. **FD-1 also meets `test_tenancy_guard`.** `damper.py`'s new statement is product SQL over `spine`; the door named the guard for FD-2 only (E-9).
4. **The door's flooded-channel EXPLAIN** (one head served by `intake_overflow_age`) means W6 must not be asserted on the flooded channel (E-14).

## Could not verify
- Everything in E-22's "still not established".
- The door's web probes (P1–P8), its build, its map diff and its OV-1 EXPLAINs. I read their saved outputs and did not re-run them.
- Whether `damper.py`'s "0008's index expression" wording predates 0010 by design or is simply stale. I only read that 0010 drops 0008's index.
- Owner and order for the U5 line are as E-6 states. Whether the adapters planner accepts an errata 2 is the hand's to dispatch.

## Closure
- Worktree `<S>/4790/wt2` removed (`worktree remove` exit 0; `git worktree list | grep -c /4790/` → 0).
- Container `spine-intake-test-pg-4790` gone (`docker ps -a --filter` → 0).
- Written only under `<S>/4790/`: `drive_err1.py`, `drive_err1.out`, `drive_err1_b2.py`, `drive_err1_b2.out`.
- No tracked byte changed. No agent spawned. No harness refusal.
- Cost: `total_tokens` went from 14,462,325 at this errata's first read to 14,354,524 at its last reading, which is 107,801 tokens.
