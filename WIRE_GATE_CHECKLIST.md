# WIRE-GATE CHECKLIST — the founder's one-sitting session

*Ruling 10 (card 4, 2026-08-08): every decision on the path from the
sandbox to a real phone, pre-measured, so you clear your side in one
sitting instead of piecemeal. Nothing here is a build I can do alone —
each item is a credential only you hold, an edit only your hand may make,
or a covenant call only you can rule. After you act, the line says what I
do next.*

**How to read this:** each item is `[ ] TITLE — what · why · YOUR MOVE ·
MY MOVE AFTER · my recommendation`. Do them top to bottom; the order is
dependency order. Items 1 is CI-unblocking and independent — do it first
even if you stop there.

---

## 0 · UNBLOCKS EVERYTHING TODAY (do this first, standalone)

- [ ] **1 · Raise the gate runner cap 900s → 1800s (Q-24, already ruled
  yours).**
  *What:* the oracle wraps each gate step in a 900-second timeout. The
  test suite is at **~845s uncapped and climbing** — every finished slice
  adds DB-backed witnesses (D5 piece 1 + piece 2 alone added two test
  classes), so it now sits right on the cap and flips between a real
  result and a timeout that looks identical to a failure (six+ trips on
  2026-08-08). This is no longer a nuisance — it is the tax on every
  slice's verification, and it only grows.
  *Why only you:* `evals/run_evals.py` is **materialized from an embedded
  block in the constitution** and the drift check refuses any edit I make
  to it. The master is yours.
  **YOUR MOVE:** in `~/Work/Libration Docs/1_Truth/3_Engineering.md`,
  **line 1044**, change `timeout=900` → `timeout=1800`. One character
  cluster. (This is the ONLY change; nothing else on that line moves.)
  **MY MOVE AFTER:** I rematerialize `evals/run_evals.py:144` to
  byte-match, the drift check goes green, and gates stop flapping.
  *Recommendation:* **do this first, tonight if you can.** It is the
  single thing standing between every finished slice and a clean green.

- [ ] **2 · Wire the oracle's `pii-lint` GATE_CHECK to the built guard
  (canon edit, yours).**
  *What:* D5 piece 2 built the outbound-prompt person-data guard
  (`packages/spine/pii.py` · `assert_no_person_data`, witnessed by
  `test_pii.py`). The oracle already lists a `pii-lint` gate-check —
  `("pii-lint", "<lint: no person-data in prompts, logs, or agent
  memory>")` — but its command is a `<placeholder>`, so it runs as
  "command not found — NOT counted as a pass." The LAW is enforced today
  by the statespec test; the oracle's own gate-check line is still a stub.
  *Why only you:* `GATE_CHECKS` is materialized from the constitution's
  embedded block (same as the cap); the drift check refuses my hand-edit.
  **YOUR MOVE:** in the canon's embedded `GATE_CHECKS`, replace the
  `pii-lint` placeholder with a real command (I will supply the exact
  invocation — a small `python3 -m packages.spine.pii_lint` entry that
  scans `src`/prompts, or a `-m unittest` of the pii witnesses). **MY MOVE
  AFTER:** I write that entry point to match, rematerialize, drift green.
  *Recommendation:* low urgency — the guard runs and the test proves it;
  this only lights up the oracle's own dashboard row. Bundle it with the
  cap edit since both are one embedded-block visit.

---

## 1 · THE VALUE SLATE (supplied-visibly seeds awaiting your ratification)

Every number the system needs but no one has ruled runs today as a
**seed** — a real, testable value carrying `ratified_by = "SEED AWAITING
RATIFICATION"` in its own record, never a silent default. Ratifying one is
a one-row policy update or a one-line confirmation; the mechanism is
already live either way.

- [x] **G · cascade window = 15 min** — RATIFIED as seeded 2026-08-07.
- [x] **H · quiet hours — SUPERSEDED by card 7 (2026-08-08): 22:00–07:00
  STANDS** (the D-048 §7d row-13 original re-affirmed; slate H's
  21:00–08:00 was found DOUBLE-RATIFIED against it and is WITHDRAWN by
  his ruling — recorded on the policy row itself in 0082).
- [x] **F · the E9.2 ceremony — RULED 2026-08-09 (card 10): CAP-REFUSE-ONLY FOR THE PILOT.** Over-cap sends refuse until a named human raises the cap with a reason; the two-person ceremony is a post-pilot ladder rung. (The original ask, kept:)** the E9.2 second-approval ceremony** — a send over the
  blast-radius cap (150) requires a *distinct second* named human's
  approval. The cap and the fence exist and refuse over-cap sends today;
  the *ceremony* (who the second approver is, how they are summoned, the
  UI) is unbuilt.
  **YOUR MOVE:** rule the ceremony's shape (or confirm "cap-refuse only,
  no ceremony until pilot"). **MY MOVE:** build it to your ruling.
  *Recommendation:* for the pilot, **cap-refuse-only is honest** — an
  over-cap send simply cannot go until the cap is raised by a named human
  with a reason; the full two-person ceremony is a post-pilot ladder rung.
- [ ] **I · the live-model budget = $200/mo** — the breaker that trips the
  AI runtime when spend crosses the ceiling. **BUILT (D5 piece 1):** the
  ceiling is a `send_policy` row (`ai_spend_ceiling`, 0080), the spend is a
  SUM over the immutable `ai_runs` ledger priced by two seeded per-MTok
  rates, and a pass over the ceiling **abstains whole to a named human**
  (cause `spend_ceiling`) — never a silent stop. Three things ride this
  slate for your ratification: (a) the **$200/mo** ceiling, (b) the two
  **token→USD rates** (seeded 3.0 / 15.0 per MTok — a provider price is
  yours to confirm), and (c) the new abstain **cause word** `spend_ceiling`
  itself (deliberately distinct from `breaker_open` so a budget stop never
  reads as an unhealthy provider). **YOUR MOVE:** confirm $200 + the rates,
  and ratify the word. **MY MOVE:** your numbers land with a policy version
  bump; the word is already documented and flagged as awaiting you.
- [ ] **J · Twilio toll-free verification + SES domain** — see §2.
- [ ] **A–E · the remaining slate** — parked; none blocks the wire. I
  will surface each with a measured recommendation when its slice opens.

---

## 2 · THE REAL WIRE (credentials only you hold)

Nothing in the repo can reach a phone or a mailbox until these land. The
live Cloudflare deploy already **skips cleanly** without them and `main`
stays green — the wire never hard-fails for being unwired.

- [ ] **2a · Twilio account + a toll-free number + 10DLC/TF verification.**
  *Why:* the FCC's Higher-Education/Account-Notifications use classes and
  the branded short domain (canon §5.6a, ARCHITECTURE.md:833). The SMS
  adapter is a witnessed **seam** (`notify/sms.py`); the real Twilio
  client lands behind it.
  **YOUR MOVE:** provision the account + TF number, complete verification,
  and drop the credentials in the deploy secrets (I will name the exact
  secret keys when the adapter lands). **MY MOVE:** the real adapter,
  witnessed the understand-client way against a local fake that stalls,
  refuses, and dies mid-call — never against the live carrier.
- [ ] **2b · Twilio request-signature validation.** The inbound webhook
  (`POST /webhooks/sms/inbound`) is **unauthenticated in the sandbox and
  says so** — today anything reaching the port can claim any `From`. The
  real endpoint validates Twilio's signature.
  **YOUR MOVE:** none beyond 2a (the signing secret rides the Twilio
  creds). **MY MOVE:** the validation middleware — this is what closes the
  spoofed-STOP / spoofed-START surface the D4 door named, and it gates
  **Q-36** (a `phone_matched` tier only becomes honest once a match is
  signature-verified).
- [ ] **2c · SES domain + the campus-subdomain sending identity.** Email
  is the fallback channel; the adapter is a seam (`notify/email.py`).
  **YOUR MOVE:** verify the SES domain, set up the sending identity under
  the 2024+ bulk-sender rules. **MY MOVE:** the real SES adapter + the
  bounce/DLR webhook's request-signature validation (SNS message signing —
  the sandbox route defers it here by name) — the webhook itself landed
  2026-08-11 and made email's honesty rung real.
- [ ] **2d · the AWS runway (the deploy target for the live model + SES).**
  **YOUR MOVE:** the AWS account/role. **MY MOVE:** the runway slice, itself
  door-reviewed before anything live runs on it.

---

## 3 · COVENANT CALLS THAT MUST BE RULED BEFORE A REAL SEND

These are not credentials — they are decisions only you can make, and each
is **blocking a real wire** (a person could be wrongly reached or wrongly
missed if it ships unruled).

- [x] **Q-37 · the endpoint-keyed suppression table — BUILT +
  DOOR-CONFIRMED 2026-08-08** (migration 0081 `spine.channel_suppressions`
  with all five mirrored immutability laws incl. 0071's three hardenings;
  written on every STOP/START matched or not in `api/app.py`; consulted
  at the send mint in `notify/send.py`; refuse→cure→re-door ADMIT). The
  stale text below is kept for the record of what was asked: An
  unmatched STOP (a number the SIS mirror does not yet know) has nowhere
  to record its opt-out, so a later sync could text a number that opted
  out — the one TCPA promise we must not break.
  *Recommendation:* **build `spine.channel_suppressions`** (append-only,
  endpoint-keyed, consulted at mint) as the first honesty-backlog item. I
  can build it on your "yes" — it needs your ruling only because it is a
  new table with its own immutability laws, not because it needs a
  credential.
- [x] **Q-38 · the emergency carve-out's class boundary — RULED
  2026-08-08: CONFIRMED AS BUILT.** safety_adjacent / urgent / critical
  OVERRIDE a consent opt-out; routine / elevated HONOR it. An opt-out is a
  member's affirmative act — stronger than a quiet-hours comfort — so
  `elevated` honors it (deliberately narrower than Q-32's quiet-hours
  band). No code change; the built band is now the ratified band.
- [x] **Q-25 (P2) · the kill switch keeps a named human — RULED
  2026-08-08 (card 7) and BUILT (0083).** The freeze rows recorded *what*
  and *when* and never *who*. Now: `tenant_send_freeze.thrown_by` NOT NULL
  beside a reason that may no longer be NULL, and every flip of either
  switch is an EPISODE — actor, reason, moment — in
  `spine.send_freeze_episodes`, INSERT-only and refusing UPDATE, DELETE
  and TRUNCATE by name.
  **Written by the SCHEMA, not by a caller:** 0083's triggers read the
  named human out of `app.freeze_actor` / `app.freeze_reason`, refuse the
  flip when either is unset, and write the episode themselves — a bare
  `UPDATE spine.send_policy SET value = '{"frozen": true}'` cannot throw
  it anonymously, whoever holds the connection. An EPISODE IS A
  TRANSITION on both stores: one act is one episode, and a write that
  puts a switch where it already is is REFUSED by name rather than
  swallowed — on either arm, so seating a brand-new campus OPEN (which
  the fence already reads as open) is refused too. **An unfreeze is an
  UPDATE to false — never a DELETE, a TRUNCATE, or a re-key, and that is
  now true of BOTH stores.** The platform row was the hole: its absence
  reads FROZEN, so an arriving row was judged against an absence anyone
  could MANUFACTURE (delete the ratified row, insert one saying `false`,
  and the log records a lift nobody threw). Guarded on both stores, that
  absence is unmanufacturable — which leaves the campus store as the only
  one where a row still ARRIVES, and its arrival is read the way the
  fence reads its absence (no campus row = NOT FROZEN, so only a row
  arriving FROZEN moved anything).
  *Five doors refused the way there; each refusal is named in 0083's own
  header.*
- [ ] **Q-26 · a member's withdrawal vs a human's signature** — RULED
  2026-08-07 (the member's side; as built). No action; listed so the wire
  gate's covenant ledger is complete.
- [ ] **band-aware fence design.** The §5.7 authorization epoch is
  witnessed across the multi-hour hold (Q-33). The *band-aware* refinement
  — which epoch changes bind which urgency bands — is a design you flagged
  for the wire gate.
  *Recommendation:* I will bring a measured design when D5's live model
  makes the bands load-bearing; it is not blocking until a real send runs.

---

## 4 · THE DONE BAR FOR "REALLY LIVE"

A real send is lawful only when **all of**: item 1 (green gates), §2a–2d
(the wire), Q-37 (the suppression table), Q-38 + Q-25 (the covenant
calls), and 4a–4f below are complete. Until then the system is a **provably-correct
sandbox** — every screen marked non-production, every person fictional,
no bytes leaving — which is exactly what it should be while these land.

The line numbers in 4a–4f are of commit `51288eb0f6697747e0b863a98fdacf76293cf41c`.

- [ ] **4a · Every console read must require an operator session.**
  Open with no session at that commit: `GET /api/console/queue`
  (`packages/spine/api/app.py:716-717`),
  `GET /api/console/cards/{card_id}/evidence` (`app.py:743-769`),
  `GET /api/console/cards/{card_id}/notices`
  (`packages/spine/api/console_api.py:983-984`) and
  `GET /api/console/send-posture` (`console_api.py:409-410`). Ruling 213
  is at `exchange/RULINGS_2026-09-30.md:500`. The route guard test holds
  the open set as it stands
  (`packages/spine/tests/test_console_route_guard.py:358`), so that test
  passing does not mean this item holds.
  *Reports:* `INV-GO-LIVE-GATE-DOCS-8082.md` item 1;
  `INV-GO-LIVE-GATE-DOCS-8083.md` §2 item 1.
- [ ] **4b · No notice may be left `dispatching` past its expiry with no
  end, no task and no human act.** Any notice with an expiry, not confessions
  alone. At that commit the fence refuses such a notice on every beat
  (`packages/spine/notify/dispatch.py:524-556`;
  `packages/spine/notify/send.py:1115`; `packages/spine/worker.py:975-983`),
  and no expire, resolve or withdraw act, nor the expiry sweeper, starts
  from `dispatching` (`packages/spine/notify/lifecycle.py:127-131`,
  `lifecycle.py:483-488`).
  *Reports:* `INV-GO-LIVE-GATE-DOCS-8082.md` item 2;
  `INV-GO-LIVE-GATE-DOCS-8083.md` §2 item 2.
- [ ] **4c · A caller holding only a web report id must not be able to
  seal a deflection render.** At that commit
  `POST /api/reports/{report_id}/deflection-rendered` takes no session
  (`packages/spine/api/app.py:459-461`), and a holder of the web report id
  of a `member_web` report whose card's deflection is live (`engaged` or
  `contact_attempted`) can seal `redirect.deflection_sealed` and move the
  card `engaged → contact_attempted` (`app.py:459-566`). The record then says
  the guidance was shown; the human page is not removed
  (`packages/spine/triage/handoff.py:994-1001`;
  `db/migrations/0127_governed_emergency_handoff.sql:331-366`).
  *Reports:* `INV-GO-LIVE-GATE-DOCS-8082.md` item 3;
  `INV-GO-LIVE-GATE-DOCS-8083.md` §2 item 3.
- [ ] **4d · Both provider webhooks must check the provider's signature,
  as 2b and 2c above name.** At that commit neither checks one
  (`packages/spine/api/app.py:937`, `app.py:1070`); a forged STOP from a
  member's number silences the texts to that number, routine and elevated
  among them, but not a safety-adjacent, urgent or critical notice other
  than a confession (`packages/spine/notify/send.py:393-394`,
  `send.py:416-427`; Q-38 at this file's :161-166); a confession, the
  correction owed to a person our guidance harmed, is not sent to a
  STOPped number: that send is withheld and recorded `opted_out`
  (`send.py:403-415`;
  `packages/spine/notify/confession.py:563-568`, `confession.py:897-907`;
  `packages/spine/tests/test_confession.py:2479`), and a task for a named
  human is opened in its place (`packages/spine/notify/restore_reach.py:349`,
  `restore_reach.py:430-432`; `test_confession.py:2544`); a forged START
  overrides a real STOP
  (`app.py:1157-1221`); a forged inbound text files a report under a
  member's number (`app.py:1021-1044`).
  *Reports:* `INV-GO-LIVE-GATE-DOCS-8082.md` item 4;
  `INV-GO-LIVE-GATE-DOCS-8083.md` §2 item 4.
- [ ] **4e · A zero-width character inside a held term must not let an
  appeal miss its hold, on the anchored route or the un-anchored one.**
  At that commit the key and the hit are computed apart
  (`packages/spine/appeal.py:339-340`); the anchored route collapses
  (`appeal.py:362-368`) before the engage CAS (`appeal.py:390-397`), and
  the un-anchored route joins a matching card with no engage
  (`appeal.py:369-377`). The landing of the unit bare-appeal-end,
  `116644f8ee4e3e65f35e19599694a978b2ae3b4d`, leaves open the anchored
  route, a witness driving a zero-width seed on a card no hold engaged,
  and the race at confirmation.
  *Reports:* `INV-GO-LIVE-GATE-DOCS-8083.md` §2 item 5 and its A4 and A5,
  which narrow the reading of `INV-GO-LIVE-GATE-DOCS-8082.md` item 5.
- [ ] **4f · The emergency-handoff organ must run on a campus that is not
  synthetic.** At that commit it refuses on every such campus before it
  nominates anything (`packages/spine/triage/handoff.py:1590-1592`,
  `handoff.py:201-207`), so it makes no emergency page there; lifting that
  refusal is part of going live.
  *Report:* `INV-GO-LIVE-GATE-DOCS-8083.md` A3.

*Maintained by the build loop; each ruling you make moves an item from
`[ ]` to `[x]` here and in `fix_plan.md`'s queue.*
