# PHASE 3 — ADJUDICATION VERDICTS (third hand, driven against live DB/code)
# Each: driven by a fresh adjudicator seeing both records for the first time.

## ADJ-1 · THE ROLE AND THE FORGEABLE LAW (worker 245; DB stood up, 123 migrations)
X-1(i)  WHICH ROLE SHIPS — OPUS right, FABLE wrong. Driven on runtime DSN:
        current_user=postgres, is_superuser=on, rolsuper=t, rolbypassrls=t.
        spine_app = NOLOGIN/NOSUPERUSER/NOBYPASSRLS, created by 0116, granted no
        login anywhere in migrations (only apply_harness.py:471 probe). Both runtime
        connectors (worker._connect, api/console_api._conn) use SPINE_DATABASE_URL
        and their own HEAD comments say the swap to spine_app is FUTURE.
        FABLE ERROR CLASS: provisioned role read as the shipped connection.
        (OPUS cited 0116's premise clause, not the runtime comments — nuance, not error.)
X-1(ii) FORCE-RLS binds on NOTHING that ships today; binds only after the future
        spine_app switch (driven by SET ROLE: bogus GUC → 0 rows under spine_app,
        cross-tenant INSERT → InsufficientPrivilege). Tenant isolation today = convention.
X-1(iii-a) FREEZE-EPISODE FORGERY — OPUS right, fully driven. INSERT of a global,
        tenant-NULL, year-3026, actor='FORGED' frozen row SUCCEEDS (no INSERT trigger,
        no CHECK on `at`); posture.read_send_posture (ORDER BY at DESC) then shows
        thrown_by='FORGED' at=3026 OVER a genuine 2026 throw; UPDATE/DELETE/TRUNCATE
        all refused → permanent. Corrupts the DISPLAY rail, not the fence; survives
        the spine_app swap (global_episodes_visible WITH CHECK admits tenant_id IS NULL).
X-1(iii-b) CAP/WINDOW/CEILING UPDATE — FABLE right (F-14 + F-23), fully driven. With
        app.freeze_actor/reason unset, UPDATE of blast_radius_cap / ai_spend_ceiling /
        campus_window in spine.send_policy SUCCEEDS, rowcount 1, 0 episodes written, no
        attribution — while policy_key='global_send_freeze' UPDATE is REFUSED in the
        same session. F-23 mechanism confirmed: 0083's two attribution triggers carry
        WHEN(NEW.policy_key='global_send_freeze'), so a cap edit fires neither. Survives
        spine_app swap (send_policy global, no RLS; spine_app granted UPDATE).
        FABLE's only error: attaching these to "spine_app ships" — findings are
        role-INDEPENDENT and correct.
F-30    DISCHARGE/STATESPEC GUARD — OVERSTATEMENT, not a vulnerability. _guard_and_effect
        is genuinely vacuous for non-base axes (builds CardState with defaults), BUT
        commit_action on a real triaged/engaged card RAISES CheckViolation
        overlay_blocks_terminals (0003 DB CHECK) and the card does NOT move. Documented
        layering, not a hole. ERROR CLASS: stopped at the app-guard's documented vacuity,
        never drove to the DB backstop.

RECONCILIATION: not one forgery surface — TWO, independent, both role-independent,
both surviving the future spine_app swap. OPUS correct on the role, FABLE correct on
the cap forgery; neither wholly right. The one thing the spine_app swap fixes is tenant
isolation (convention today). F-14 and F-23 UPGRADE (role-independent → they bite the
day the wire is live regardless of which role ships). F-30 DOWNGRADES to disclosure.

## ADJ-3 · THE RECORD, INSTRUMENTS, BOOK V (worker 247; no DB needed) — RETURNED
F-16  UNREACHABLE ANCHOR — CONFIRMED, 3 corrections. blob fbb894ac… = 998,782 bytes,
      sha256 d8dcadd7… = DIGEST.txt; DigiCert .tsr Granted, stamped 2026-08-25 18:35 GMT.
      In cat-file --batch-all-objects but NOT rev-list --objects --all --reflog; fsck
      names it unreachable; loose at .git/objects/fb/…, mtime Aug 26. 0 of 431 reachable
      fix_plan.md blobs hash to it. CORRECTIONS: (1) TWO tokens (DigiCert + Sectigo),
      same imprint, same single blob. (2) TIME-BOX PRECISED: loose object ~6 days old,
      default gc.pruneExpire=2wk → a plain `git gc` KEEPS it until ~2026-09-09; but
      `git gc --prune=now` erases it TODAY, and after ~09-09 any auto-gc erases it.
      (3) tokens stamp the raw fix_plan.md sha, not a hash of DIGEST.txt.
F-17  FABRICATED BANNER QUOTES — CONFIRMED. fix_plan.md:17397-17399 quotes two spans as
      "the ledger claim" and grades them; both strings exist in only 3 blobs, all
      post-banner. Span 1 paraphrases two DOOR records (2026-08-30), not the ledger;
      span 2 (21 chars) was never said and is refuted by those records. ERROR CLASS:
      quotation-mark laundering — paraphrase promoted to verbatim so its words could be
      adjudicated.
F-18  QUOTES INSTRUMENT SELF-BLIND — CONFIRMED, sharpened. check_record.py::quotes skips
      record_path by design; 320 spans → 206 RESOLVED/40 PARTIAL/74 NO_SOURCE, footer
      says "NO_SOURCE is NOT a fabrication verdict." F-17 span 1 lands NO_SOURCE; span 2
      is under the 25-char floor → invisible. A forgery and an honest spoken ruling are
      byte-identical to it.
X-4   CENSUS STALE NUMBERS — F-60 (blind) RIGHT. By the file's OWN two rules at HEAD:
      190 executed assertions (0 FAIL), 126 `say` sites; headline publishes 187/123 →
      stale 3/3. BORN STALE: 125 say-sites already at introducing commit #74 vs 123
      published. The gate's 190/0 was true of the RUN. ERROR CLASS: the remembered
      number — landing verified execution, never re-ran the file's published rules
      against its own sentence. (The staleness-detector's trophy line is itself stale,
      2nd generation.)
RM-1  ORACLE SPLIT — CONFIRMED + behavioral consequence DRIVEN. CI pins 3.12
      (ai-code-gates.yml:53), image 3.14 (Dockerfile:58). Driven on both:
      tripwire_hit(chr(0x1C89)+'gas') = True on 3.12/unidata15, False on 3.14/unidata16
      — SAME code, opposite verdict; production (3.14) MISSES the emergency term CI
      grades. Safety direction inverted. Caveat: local interpreters, matching unidata,
      not the literal image/runner.
V-O01 BOOK V ROW 1 — OPUS RIGHT, FALSE at HEAD. run_command_list's FileNotFoundError
      branch sets ok=False, prints "a missing gate is a FAILURE, not a skip", returns
      (False,0); driven live. Quoted pre-amendment string occurs 0× in the file
      (amended 2026-08-19 v1.21). FABLE ERROR CLASS: trusted a sealed book's rank-1 row
      as a description of HEAD (record-mediated staleness).
DEADCITE CLASS — CONFIRMED. check_cites.py footer verbatim: "says nothing about whether
      a resolving phrase supports the claim citing it." Def (one sentence): a cite is
      dead when the text attributed to file:lines is no longer at those lines at HEAD.
      3 of 3 self-chosen cites dead at their lines, all resolving clean for check_cites.
      No total claimed.
F-15  APPEND-ONLY UNGUARDED — CONFIRMED. No git hook, no gate, no script diffs fix_plan.md
      vs parent; check_pins only asks it EXISTS; check_cites DEPENDS on append-at-top as
      an assumption it never checks. An in-place rewrite of any sealed banner passes
      every machine gate.
F-45  RECORD-INSTRUMENTS GATE NOTHING — CONFIRMED + refinement. GATES = canon-pins /
      spine-statespec / db-apply (+ wired unittest rows). No gate/workflow/land.sh/loop.sh
      invokes check_cites/census/record over the record. Refinement: test_check_record.py
      witnesses the instruments' MECHANICS every CI run; but no instrument's VERDICT over
      the live record gates a merge.
F-47  CI PIN MIRROR — CORRECTED (narrowed). Pins in 3 places (pyproject, workflow pip,
      Dockerfile), all 5 byte-equal today. Dockerfile↔pyproject leg IS witnessed
      (test_health_seam.py::test_the_Dockerfiles_pins_MATCH…, ran OK). Workflow↔pyproject
      leg witnessed by NOTHING (§22 seal freezes workflow vs CANON copy, not vs pyproject).
      pyproject claims "oracle and CI install from this file"; CI installs its own copy.
F-48  ai-review JOB — CONFIRMED echo stub. Checkout + two echoes, succeeds unconditionally
      every PR, holds unused pull-requests:write. Identical output clean vs poisoned diff.

INTERLOCK (ADJ-3's own synthesis, founder should see whole): F-16 + F-17 + F-18 + F-15
lock together — the ledger's only externally anchored state is unreachable and prune-
fragile; the ledger has begun quoting sources that don't exist; the one instrument for
that class excludes the ledger from its corpus and disclaims the bucket the forgery lands
in; and nothing machine-enforces the append-only discipline all of them assume. Each
guard's silence is indistinguishable from its success, and what could distinguish them
gates nothing.

## ADJ-2 · THE FRONT DOOR AND THE MEMBER (worker 246; DB stood up) — RETURNED
F-01  THE LOST REPORT — blind lineage RIGHT, GRAVER than written. At role spine_app
      (rolsuper=f, rolbypassrls=f) has_table_privilege DELETE=False on intake_overflow/
      reports/staging_quarantine (0116 grants DELETE only on intake_meta). Driven: a
      post-flood submit as spine_app → InsufficientPrivilege 42501, deltas reports 0 /
      overflow 0 / quarantine 0 — report WHOLLY LOST (rolled back before land OR queue),
      because the opportunistic drain in submit_report runs BEFORE the arrival persists
      and 42501 (ProgrammingError) is outside damper.WORLD so it is not re-raised into
      the dead-letter path, whose 2nd DELETE dies again and rolls back the whole txn.
      WIDER: drain_tick raises the same 42501 → worker.run_forever (catches only WORLD)
      ENDS; sweep_unchanneled dies too. NET: the instant the overflow queue is non-empty,
      that channel's intake is BRICKED — arrivals lost, worker dead, queue frozen.
      SILENCE INSTRUMENTED: test_access_matrix 6 OK / test_damper 60 OK / drain+intake
      32 OK — none SET ROLE spine_app (all connect as owner). Worse,
      test_access_matrix::test_the_RUNTIME_role_holds_exactly_its_RULE ASSERTS DELETE=False
      for every spine.* table incl. intake_overflow, green — THE INSTRUMENT CERTIFIES THE
      DEFECT. ERROR CLASS: test-role ≠ production-role oracle divergence + an instrument
      that blesses the hole as law. LATENT today (ships as superuser); ARMS the instant
      Gate A binds spine_app.
      *** INTERLOCK WITH ADJ-1: tenant isolation binds ONLY on the spine_app swap (ADJ-1),
      and the spine_app swap BREAKS the intake drain (ADJ-2). YOU CANNOT BUY RLS ISOLATION
      WITHOUT SIMULTANEOUSLY BRICKING INTAKE — unless a new migration grants DELETE on the
      three tables to spine_app AND the access-matrix rule is corrected. ***
X-2   WEB EMERGENCY CONTROL — BOTH PARTLY RIGHT, different layers. Driven: web /api/reports
      for 911/SOS/EMERGENCY/URGENT/HELP → emergency_redirect=False (no reserved-word leg);
      only real lexicon phrasings → True. SMS 911/SOS → redirect=True in REPLY, but
      priority_of('911')=='normal' and forced_redirect NEVER reaches submit_report.
      OPUS right: sealed RECORD is medium-identical. FABLE right: reply layer + reserved-word
      leg differ, and D4 (2026-08-08) is SMS-scoped — using it to dismiss web over-extends.
      REFINES FABLE: web is NOT missing its §5.1a(ii) control — SafetyLine.tsx renders an
      always-present "Is this an emergency?" link → /emergency-help (model-free §5.8),
      present in the built bundle. Real defect = it, the 911 line, and the elevation are
      ALL JS-only. ERROR CLASSES: OPUS jurisdiction over-extension; FABLE named the absence,
      under-named the present control.
F-03/F-08 JS-ONLY SAFETY — FABLE RIGHT. All five 911 strings only in the 337,376-byte
      bundle; 0 noscript, 0 authored tel: in web/. F-08: spine ships safety_line_elevated
      in ReportOut + GET /api/intake/safety-posture, but web ReportPage Result type OMITS
      it and the string is absent from the built bundle → §5.1a(iii) elevation never
      rendered to the web member even with JS.
SF-2  STARVATION — OPUS DOOR RIGHT at HEAD. drain_tick, controlled: tripwire-seeded flood →
      genuine normal report drained 0/12 windows; identical normal-worded flood → drained
      window 0. Cause: _CLAIM_SQL ORDER BY array_position([tripwire,lep,normal]) then
      enqueued_at — priority dominates age. SEC-5 leg-5 concentration real; queue growth
      is door-R3's un-alarmed condition (Q-6 parked).
CD-1  NO ENDING — CONFIRMED (agreement → verdict). No production code writes any
      toward-resolved base; resolve_pending_proof/seal_proof/close_unverified/resolve_verified
      have 0 callers in api/worker/route/triage. A card at ACTIVE cannot reach any
      resolved/closed terminal by any running process. MISS CLASS: capability-present ≠
      capability-wired ("anatomy with no heartbeat").
CD-4  outcome_ambiguous — CONFIRMED terminal + no heartbeat caller of mark_ambiguous
      (worker.py:160 says so); schema has edges in, none out.
CD-5  TRIPWIRE — CONFIRMED all three: hit False for 911/SOS/EMERGENCY/URGENT/HELP, True for
      gas/active shooter/fire (v1.5); NO self-harm or sexual-violence CATEGORY anywhere
      accessible (taxonomy = 36 facilities leaves + unknown). Could-not-drive: sealed corpus.
F-13  QUEUED REFERENCE — FABLE RIGHT. Queued response returns card_id=null/report_id=null
      while submit_report returned overflow_id one frame up and create_report discarded it.
      MISS CLASS: value existed, response DTO dropped it at the boundary.

NET: every celebrated finding real and driven; none overstated enough to reverse a verdict.
F-01 and X-2 EXCEED prior wording (F-01 = channel brick + worker kill, armed by the very
isolation migration; X-2 = web HAS the canonical affirmative-control link, the defect is
JS-only delivery).
