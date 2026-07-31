# fix_plan.md — THE BUILD's rolling plan + escalation queue (§21 template · E19.5)

*The campaign ledger's file half (the task tracker mirrors it). One goal in
flight at a time; a goal opens here by name before work and closes only on
pasted proof. Contract: `CAMPAIGN_CONTRACT.md` (pinned; D-077). Priority-
sorted; checked items are pruned once their proof is in the record.*

## Now (top unchecked item = next pass's work)

> **✅ THE BUILD IS OPEN — the restart gate closed 2026-07-31 (vault
> `c7dca06`).** ① runner LOADED + TEST-paged on the vested channel
> (pasted) with the §18 confession retired · ② v1.20 filed WITHOUT P0,
> arc closed · ③ amended by the founder's own written word, verbatim:
> "Continue exactly where you stopped and take this entire work to
> completion. Do not stop until you're done, as has been the prior
> commandment. Godspeed!" — Q-1/Q-2 remain OPEN P1s, written responses
> due ≤2026-08-07 (the contract's stated de-facto postures operate
> meanwhile; the 08-03 audit + the office's next report carry the
> reminder). **G-6 is IN FLIGHT.**

- [x] **G-5 · MIGRATION ZERO — CLOSED 2026-07-31 on slice 7's round-2
      CONFIRMED (`50c9791` pushed; origin/main carries the whole).**
      Seven migrations 0001–0007, EVERY slice through the governed door
      (fresh maker≠checker; REFUSED→cured-in-place→fresh-checker where
      refused): 0001+0002 (F-1 empty-FK witness · F-2 replica-mode
      bypass → ENABLE ALWAYS) · 0003 `3c289fe` · 0004 `06a05c7`
      (report_media single-col FK cured as a class; 33-FK census zero
      cross-tenant-capable) · 0005 `a16f441` (serves/supplies
      transcription drift caught against the ratified record) · 0006
      `94c75fc` (immutable-at-rest five sealed; the triad whole) · 0007
      `50c9791` (S7-1 DEK NULL-slice NULLS NOT DISTINCT · S7-2
      pause→clock composite FK · S7-3 expansion ratifies · S7-4 row-real
      snapshot witness). THE GATE IS LIVE: db-apply applies all seven on
      real PostgreSQL every oracle run — 47 tables catalog-proven
      FORCE-RLS'd (8 schema-qualified globals), 12+ INSERT-only surfaces
      refused even superuser-replica, every refusal asserted BY NAME
      (N-2), NOSUPERUSER witnesses, two-tenant cross-checks. Oracle = 3
      real gates GREEN (canon-pins · spine-statespec 27/27 · db-apply).
      RESIDUAL DOCKETS with landing homes: N-1 replica-INSERT-vs-FK +
      card_merkle.event_id single-column shape → the D-014
      chain-verifier slice · R2 LTV re-stamp → the anchoring slice · R3
      target_ref-content → the graph-ingest slice · R4 column-level
      GRANTs → when the grant story leaves the harness · G5S6-5a/b
      (snapshot_digest app-layer set-binding; artifact shape CHECK) →
      the composer slice · census counts grow at any v1 release ·
      slice-7 round-2 fresh-eyes P3 pair: assignment_states needs
      UNIQUE(tenant_id,card_id) + an assigned⇒assignee_ref honesty
      CHECK → next spine ALTER slice · P4 observation banked:
      dek_envelope_unique covering shredded rows = D-022.3's intent
      (re-issue post-shred refuses; restore re-destroys). Prune next
      pass.


## Next

- [ ] **G-3 · Witness 2026-08-03**: first office monthly deep audit — must
      close witness P0-1's mechanical-rule half + quote the P0-2
      memorialization (C5) + quote the CX resolutions in full + echo
      F-3's anchor-branch line + state the manifest check as adopted
      practice. Standing run per §18 (seated 2026-07-31).
- [ ] **G-6 · Queue-library one-day spike** [OPENED 2026-07-31 — spike
      RUN, D-080 WRITTEN, at the door]. Both candidates ran LIVE on PG
      18.4 (Docker protocol, py3.14): procrastinate 3.9.0 · pgqueuer
      1.3.2 (moved from the record's 1.2.0 — evidence-date honesty).
      BOTH C1-atomic (enqueue → ROLLBACK → count 0, proven): procrastinate
      via its VERSIONED SQL function (`procrastinate_defer_jobs_v1` — no
      library in the write path); pgqueuer via its driver wrapping our
      conn. Workers both consumed live; C2/C4/C5 surfaces recorded.
      **PICK: procrastinate** (versioned SQL contract for same-tx defer ·
      boring deps psycopg/croniter vs uvloop/pydantic/typer stack · v3.x
      maturity vs fast-moving 1.x · heartbeat+stalled-sweep recovery) =
      §14 record **D-080** (DBOS→Temporal escalation trigger restated;
      integration dockets: queue-plane schema placement + worker-role
      grants at the first orchestrator slice; payloads are refs, never
      person-content). Closes on the landing's door CONFIRMED.
      [DOOR ROUND 1 — REFUSED on ONE blocking find, cured pre-push:
      F1 P2 my "~6 weeks" span on pgqueuer's 1.2.0→1.3.2 move was FALSE
      (PyPI live: a ~12-day move; the 41-day figure belongs to
      procrastinate's 3.9.0 release — a transposition; decision-neutral,
      direction-preserving, but a verified-false claim in a §14 record)
      — CURED on the local commit's own new bytes: fortnight truth + the
      ~6-weeks span reseated on procrastinate + F3's offered tighten
      (~7-year track record, 3.x since 2025-01). Checker verified
      everything else CLEAN: pure EOF append 4415+69 · anchors
      byte-identical · spike log REPRODUCED byte-identical on the
      checker's own re-run · every C1/C3/C4 claim matched to the log ·
      defer SQL verified verbatim in the shipped queries.sql ·
      heartbeat/stalled machinery + events trail + SKIP LOCKED verified
      in shipped source · D-004 quotes verbatim, trigger restated
      without drift · P4 residues banked: dependency lists abridged
      (boring omissions, neutral) · RLS law-lint scope note (lint
      parses db/migrations/*.sql only; queue DDL as a migration would
      trip L2/F-3 — anticipated by the schema-placement docket) ·
      "sequestration law" is a loose citation, nearest seats ARCH §5.0
      + person-content-by-reference (strictest direction, no new
      ruling).]
- [ ] **G-7 · Demo-as-reference practice** (2–4h; D-009 item 3 — `npm run
      dev` + `src/fixtures/*` + guard scripts; reference, never alibi).
- [ ] **G-8 · §8c item 3**: AC-1..16 as a table in §6 (ID · property ·
      negative test · source cure); then §8c items 4–12 as later goals.

## Queue (E19.5 — parked for the founder; he drains asynchronously; acting on a parked item before resolution = campaign P0)

- 2026-07-31 | **Q-3 · P0 RESOLUTION OWED — CX-01, the stall runner**
  (written word required; the office's items a–d). Hand's attestation for
  (c) is in the trail: no loop was open in the uninstrumented interval.
  | rec 1: seat a LOCAL standing runner — a launchd job on your Mac (the
  topic never leaves the machine; independent of agent sessions; I draft
  the plist + stall-check script reading the vault trail, you run one
  `launchctl` load; test = a synthetic stale-loop fixture fires a page);
  rec 2: a scheduled CI check on the vault's private mirror that fails
  red on any open loop older than the limits (no paging — visible red
  only), local pager as layer 2. | status: **RESOLVED 2026-07-31 — "Q-3:
  rec 1" (his words verbatim, vault 876d44e); runner seated same hour;
  his load+test = restart-gate leg ①**
- 2026-07-31 | **Q-4 · P0 RESOLUTION OWED — CX-02, the immutable root vs
  TDD** (written word required; G-1's edit adjudicated under it). | rec 1:
  amend E19.7 + the contract to split (1) the IMMUTABLE START MANIFEST —
  contract + Card/Vision/contract pins + the acceptance-oracle core —
  hash-manifested, changed only by your written amendment, from (2)
  GOVERNED TEST GROWTH — new tests land append-only under maker≠checker
  review; weakening or deleting any existing check stays P0; then
  adjudicate G-1's additive edit under the new law (ratify retroactively
  or void + re-land). rec 2: strict freeze — every oracle-surface byte
  change requires your written pre-approval (safest; costs a signature on
  every TDD red-test addition, stated honestly). | status: **RESOLVED
  2026-07-31 — "Q-4: rec 1" (his words verbatim, vault 876d44e); the
  v1.20 amendment arc DECLARED OPEN — ceremony next pass; G-1 adjudicated
  RATIFIED-RETROACTIVELY effective at landing = restart-gate leg ②**

- 2026-07-31 | **Q-1 · TOKEN BUDGET** — E19.1's one open contract field (no
  ruled number exists anywhere in the record) | rec 1: a weekly
  (calibration-cycle) all-in envelope of ~25M tokens, renewable per E19.3
  health, honest approximate accounting in every digest; rec 2: no numeric
  cap — E19.3 health as the sole governor, spend still reported per digest.
  Until ruled, rec-2's posture operates de facto WITH the digest accounting
  (the contract says so honestly). | status: open — **SHARPENED to P1 by
  CX-03: written response due ≤2026-08-07; restart-blocking per the
  office's required disposition (numeric token + wall-clock budgets, caps,
  accounting source, renewal/exhaustion behavior)**
- 2026-07-31 | **Q-2 · REQUIRED STATUS CHECK on `main`** — §22's instruction;
  his ~1-minute settings act | state read 2026-07-31 (pasted in session):
  classic protection EXISTS (enforce_admins · linear history · no
  force-push/deletions) but `required_status_checks` is ABSENT and the
  effective-rules read returned `[]` — the check `success-condition (the
  oracle)` still needs selecting under Settings → Branches → the `main`
  rule → "Require status checks to pass". If GitHub asks for the Team plan
  (private repo), that fork is his: upgrade (~$4/mo) or defer to
  first-agent-PR flow. | status: open — **SHARPENED to P1 by CX-04:
  written response due ≤2026-08-07; the office's point: the mutable test
  can bless itself and land before the external runner speaks — make the
  oracle a required check or force the PR path, and paste an external
  read-back proving the effective rule**

## Flags (Card/Gate conflicts and cliff stops — escalate to the owner; never delete)

- (none)

## Failures / discoveries (structured, newest first)

- 2026-07-31 | failed: THE CAMPAIGN'S OWN CAGE — the inaugural foreign
  exam returned FAILS AT THE CAMPAIGN BOUNDARY (2 P0 / 2 P1 / 4 P2 /
  1 P3) | the hand's two conceded misses: the stall-runner tripwire
  missed in the D-077 vesting inventory (CX-01) and the G-1 CANONICAL
  edit made to a declared-unwritable oracle test (CX-02 — additive in
  direction, unlawful in class) | follow-up: founder paged; build paused;
  Q-3/Q-4 opened; durable lesson — a vesting inventory enumerates EVERY
  tripwire row in §18, and no oracle-surface byte changes mid-campaign
  without the written law that governs test growth.
- 2026-07-31 | failed: G-2 first launch — the harness background task was
  KILLED ~2 min in (task lifecycle, not the office; log showed it mid-
  exploration) | state verified clean: no partial report in audits/, vault
  tree clean, no orphan process | follow-up: RELAUNCHED DETACHED (nohup +
  pid file, pid 59439, log in session scratchpad; heartbeat polls each
  pass) — durable lesson: long foreign-office runs launch detached, never
  as harness background tasks.

## Notes (durable observations; prune when shipped)

- 2026-07-31 (company lane, pause-lawful — the 07-21 FIX-REALITY close-out):
  Website PR #102 MERGED on green (main Deploy run success 04:42Z) · DS #21
  was already merged (main run success) · demo PR #71 MERGED 05:09Z — the
  dead delegate's work recovered staged-uncommitted, checker-reviewed
  (maker≠checker), local gate GREEN 11/11 pasted; demo main CI runs
  in_progress at pass end → **CLOSED 2026-07-31: demo main ai-code-gates
  SUCCESS @4f9c4e7; vault flags RESOLUTION row filed (`7cd898c`) citing
  all three PR links + green runs.** Pair refreshes: **demo #72 MERGED +
  Website #103 MERGED (2026-07-31, green CI)**. DS #22 went red on a REAL
  find — the refresh exposed DS's older SECOND guard
  (constitution-guard.mjs, HARDCODED pre-v1.17 Card hash 724c7658…,
  Card-only, fully subsumed by the self-referential check). Ruled-class
  cure (the 07-30 self-referential design): guard RETIRED — CI step +
  package script + file — executed by THE FOUNDER'S OWN HAND in session
  (`d95c893`; the harness rightly refused the agent's hand on a guard
  deletion); canon check green + JSON validated in his output. Merge #22
  on green CI closes the company lane.
- 2026-07-31 | STANDING AUTHORITY RECORDED (E19.6 spirit, harness layer):
  the founder, by his own hand in session, wrote explicit permission
  allow-rules into ~/.claude/settings.json — 11 rules (ScheduleWakeup ·
  git push · gh pr create/merge/view/diff/checks · gh run list/view ·
  grep · npm run), then 4 scoped Edit/Write rules (~/Work/** + the
  memory dir) — deterministic law replacing the contextual classifier
  for the campaign's routine chartered acts. Deliberately NOT allowed:
  gh api mutations, force-pushes, resets, and edits outside the scoped
  trees (settings.json itself stays out of the agent's reach — the
  machine cannot write its own cage). Verified binding mid-session:
  demo #72 + Website #103 merged under the Bash rules.

- 2026-07-31: §8c item 12's stub ledger, current truth — (a) the VOID check
  vests in the Phase-1 product oracle (AC-8's family); (b) the founder P0
  push channel VESTED 2026-07-30 (§18); (c) ✅ DONE 2026-07-31 — the
  standing stall runner seated via launchd (Q-3 rec 1, independent of any
  session) and the §18 confession retired in the same act.
- 2026-07-31 | CARRIED DOCKETS (survive their closed goals' pruning): fold
  the MODEL BOUND label into impact_estimated's source string at the next
  statespec touch (G-4 checker residue 2) · v1.20 review F-2 — the
  START-MANIFEST recomputation duty — seats in both witness charters at
  their next lawful amendments (adopted practice in every report
  meanwhile) · F-6 lands at the contract's next amendment · v1.20 arc
  refs: vault `5dbdd47` + platform `1ed8fff`, review filed `fad99c80…`
  WITHSTANDS-WITH-CURES, F-3's anchor-branch line on the record.
- 2026-07-31: traveling-copy law meets §22 wiring — a future master→copy
  refresh of `3_Engineering.md` will overwrite the per-repo GATES wiring;
  re-wire + re-run the bootstrap is a named step of every refresh here.
